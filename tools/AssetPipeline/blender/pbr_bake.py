"""Realistic Subsurf geometry builder + procedural Cycles PBR material & texture baking for Blender 5.2+.

Models are authored in game space (+X left, +Y up, +Z front, metres) and converted to Blender space via CONV.
Instead of flat vertex-coloured blocks, each part uses smooth Catmull-Clark subdivision / multi-segment bevels
and rich 3D procedural Cycles PBR shaders, then bakes clean glTF 2.0 BaseColor, Normal, ORM (AO/Roughness/Metallic)
and optional Emissive textures packed straight into the GLB.
"""
import math
import random
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector, noise

from kjlib import CONV, TAU, _pack_weights, resample
import smooth

# ---------------------------------------------------------------- helpers
def srgb_lin(h):
    if isinstance(h, (tuple, list)):
        return tuple(h[:3])
    h = h.lstrip("#")
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))


def _ensure_cycles(samples=4):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 2
    sc.cycles.diffuse_bounces = 1
    sc.cycles.glossy_bounces = 1
    sc.render.bake.margin = 6
    sc.render.bake.margin_type = "EXTEND"
    sc.render.bake.use_clear = True


# ---------------------------------------------------------------- procedural Cycles PBR shader library
def _new_node_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    return m, nt, bsdf, out, tc


def _add_noise(nt, coord, scale=18.0, detail=6.0, rough=0.6):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    nt.links.new(coord, n.inputs["Vector"])
    return n


def _add_mapping(nt, coord, scale=(1, 1, 1), rot=(0, 0, 0)):
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    mp.inputs["Rotation"].default_value = rot
    nt.links.new(coord, mp.inputs["Vector"])
    return mp.outputs["Vector"]


def _mix_rgb(nt, fac, c1, c2, mode="MIX"):
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = mode
    mx.clamp_factor = True
    if isinstance(fac, (int, float)):
        mx.inputs["Factor"].default_value = fac
    else:
        nt.links.new(fac, mx.inputs["Factor"])
    if isinstance(c1, tuple):
        mx.inputs[6].default_value = (*c1[:3], 1.0)
    else:
        nt.links.new(c1, mx.inputs[6])
    if isinstance(c2, tuple):
        mx.inputs[7].default_value = (*c2[:3], 1.0)
    else:
        nt.links.new(c2, mx.inputs[7])
    return mx.outputs[2]


def _map_range(nt, val, fmin, fmax, tmin, tmax, clamp=True):
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = clamp
    mr.inputs["From Min"].default_value = fmin
    mr.inputs["From Max"].default_value = fmax
    mr.inputs["To Min"].default_value = tmin
    mr.inputs["To Max"].default_value = tmax
    nt.links.new(val, mr.inputs["Value"])
    return mr.outputs["Result"]


def _add_bump(nt, bsdf, height, strength=0.15, dist=0.004):
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = dist
    nt.links.new(height, b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return b


def make_pbr_material(spec):
    """Build a rich 3D-object-space procedural Cycles PBR material from a tuple or dict spec.

    spec format: (kind, hex_or_rgb, ...) or dict with keys: kind, color, rough, metal, wear, rust, scale, emit, accent.
    """
    if isinstance(spec, str):
        spec = {"kind": "paint", "color": spec}
    elif isinstance(spec, tuple):
        kind = spec[0]
        color = spec[1] if len(spec) > 1 else "#808080"
        extra = spec[2] if len(spec) > 2 and isinstance(spec[2], dict) else {}
        spec = {"kind": kind, "color": color, **extra}

    kind = spec.get("kind", "paint")
    base = srgb_lin(spec.get("color", "#808080"))
    scale = float(spec.get("scale", 1.0))
    wear = float(spec.get("wear", 0.35))
    rust = float(spec.get("rust", 0.0))
    accent = srgb_lin(spec["accent"]) if "accent" in spec else None

    key = f"kj_proc_{hash(repr(sorted(spec.items()))) & 0xFFFFFFFF:08x}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]

    m, nt, bsdf, out, tc = _new_node_mat(key)
    obj_co = _add_mapping(nt, tc.outputs["Object"], (scale, scale, scale))
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    ao_node = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao_node.samples = 4
    ao_node.inputs["Distance"].default_value = 0.25 / max(0.05, scale)

    dark = tuple(c * 0.42 for c in base)
    light = tuple(min(1.0, c * 1.28 + 0.03) for c in base)

    if kind == "glow":
        strength = float(spec.get("emit", 2.6))
        bsdf.inputs["Base Color"].default_value = (*base, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.18
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Emission Color"].default_value = (*base, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
        m["kj_emissive"] = True
        return m

    if kind in ("steel", "gunmetal", "chrome", "brass", "copper", "gold"):
        defaults = {
            "steel": (0.28, 0.94, 0.14),
            "gunmetal": (0.34, 0.90, 0.16),
            "chrome": (0.10, 0.98, 0.04),
            "brass": (0.30, 0.94, 0.16),
            "copper": (0.28, 0.95, 0.15),
            "gold": (0.22, 0.96, 0.10),
        }
        r0, met, bstr = defaults[kind]
        r0 = float(spec.get("rough", r0))
        met = float(spec.get("metal", met))
        brush_co = _add_mapping(nt, obj_co, (4.0, 26.0, 4.0))
        n_brush = _add_noise(nt, brush_co, 14.0, 6.0, 0.65)
        n_macro = _add_noise(nt, obj_co, 7.0, 5.0, 0.55)
        edge = _map_range(nt, geom.outputs["Pointiness"], 0.505, 0.57, 0.0, wear)
        c_var = _mix_rgb(nt, n_macro.outputs["Fac"], dark, base)
        c_var = _mix_rgb(nt, n_brush.outputs["Fac"], c_var, light)
        # Tarnish in AO crevices, bright polished bevel edges
        c_var = _mix_rgb(nt, ao_node.outputs["AO"], dark, c_var)
        c_var = _mix_rgb(nt, edge, c_var, (0.78, 0.80, 0.84) if kind == "gunmetal" else light)
        nt.links.new(c_var, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = met
        r_var = _map_range(nt, n_brush.outputs["Fac"], 0.25, 0.75, max(0.06, r0 - 0.1), min(0.75, r0 + 0.14))
        r_var = _map_range(nt, ao_node.outputs["AO"], 0.0, 1.0, min(0.85, r0 + 0.22), r0)
        # Blend brush + crevice roughness
        r_mix = nt.nodes.new("ShaderNodeMix")
        r_mix.data_type = "FLOAT"
        r_mix.inputs["Factor"].default_value = 0.55
        nt.links.new(r_var, r_mix.inputs[2])
        nt.links.new(_map_range(nt, n_brush.outputs["Fac"], 0.2, 0.8, max(0.06, r0 - 0.09), min(0.8, r0 + 0.12)), r_mix.inputs[3])
        nt.links.new(r_mix.outputs[0], bsdf.inputs["Roughness"])
        _add_bump(nt, bsdf, n_brush.outputs["Fac"], bstr, 0.0018)
        return m

    if kind == "damascus":
        # Folded Javanese pamor watered steel
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = "Y"
        wave.wave_profile = "SIN"
        wave.inputs["Scale"].default_value = 18.0
        wave.inputs["Distortion"].default_value = 9.5
        wave.inputs["Detail"].default_value = 6.0
        wave.inputs["Detail Scale"].default_value = 2.0
        nt.links.new(obj_co, wave.inputs["Vector"])
        hi_col = accent or (0.76, 0.82, 0.88)
        lo_col = (0.14, 0.17, 0.21)
        col = _mix_rgb(nt, wave.outputs["Fac"], lo_col, hi_col)
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.94
        nt.links.new(_map_range(nt, wave.outputs["Fac"], 0.0, 1.0, 0.36, 0.16), bsdf.inputs["Roughness"])
        _add_bump(nt, bsdf, wave.outputs["Fac"], 0.22, 0.002)
        return m

    if kind in ("walnut", "teak", "wood", "checkered_wood", "ivory"):
        stretch = (14.0, 2.2, 14.0) if kind != "ivory" else (24.0, 3.0, 24.0)
        wco = _add_mapping(nt, obj_co, stretch)
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "RINGS" if kind != "ivory" else "BANDS"
        wave.inputs["Scale"].default_value = 6.5 if kind != "ivory" else 14.0
        wave.inputs["Distortion"].default_value = 6.0 if kind != "ivory" else 2.2
        wave.inputs["Detail"].default_value = 5.0
        nt.links.new(wco, wave.inputs["Vector"])
        n_pore = _add_noise(nt, _add_mapping(nt, obj_co, (35.0, 5.0, 35.0)), 12.0, 5.0, 0.7)
        c1 = tuple(c * 0.52 for c in base)
        c2 = tuple(min(1.0, c * 1.18) for c in base)
        col = _mix_rgb(nt, wave.outputs["Fac"], c1, c2)
        col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.4 for c in base), col)
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.0
        r0 = float(spec.get("rough", 0.26 if kind == "ivory" else 0.46))
        nt.links.new(_map_range(nt, wave.outputs["Fac"], 0.0, 1.0, min(0.85, r0 + 0.14), max(0.16, r0 - 0.08)), bsdf.inputs["Roughness"])
        if kind == "checkered_wood":
            # Crisp diamond checkering for pistol/shotgun grip panels
            chk_co = _add_mapping(nt, obj_co, (95.0, 95.0, 95.0), (0.785, 0.0, 0.785))
            vor = nt.nodes.new("ShaderNodeTexVoronoi")
            vor.feature = "F1"
            vor.distance = "MANHATTAN"
            vor.inputs["Randomness"].default_value = 0.0
            vor.inputs["Scale"].default_value = 1.0
            nt.links.new(chk_co, vor.inputs["Vector"])
            _add_bump(nt, bsdf, vor.outputs["Distance"], 0.55, 0.0025)
        else:
            _add_bump(nt, bsdf, n_pore.outputs["Fac"], 0.18 if kind != "ivory" else 0.04, 0.002)
        return m

    if kind in ("paint", "car_paint", "plastic"):
        is_car = kind == "car_paint"
        r0 = float(spec.get("rough", 0.18 if is_car else (0.42 if kind == "plastic" else 0.34)))
        met = float(spec.get("metal", 0.38 if is_car else (0.04 if kind == "plastic" else 0.22)))
        n_fine = _add_noise(nt, obj_co, 32.0 if is_car else 18.0, 6.0, 0.62)
        n_grime = _add_noise(nt, obj_co, 4.5, 5.0, 0.65)
        edge = _map_range(nt, geom.outputs["Pointiness"], 0.515, 0.59, 0.0, wear)
        col = _mix_rgb(nt, n_grime.outputs["Fac"], tuple(c * 0.78 for c in base), base)
        col = _mix_rgb(nt, ao_node.outputs["AO"], dark, col)
        if wear > 0.05 and not is_car:
            col = _mix_rgb(nt, edge, col, (0.38, 0.40, 0.44))
        if rust > 0.01:
            n_rust = _add_noise(nt, obj_co, 6.5, 7.0, 0.72)
            r_mask = _map_range(nt, n_rust.outputs["Fac"], 0.56 - rust * 0.22, 0.68 - rust * 0.12, 0.0, 1.0)
            col = _mix_rgb(nt, r_mask, col, (0.24, 0.09, 0.035))
            nt.links.new(_map_range(nt, r_mask, 0.0, 1.0, r0, 0.86), bsdf.inputs["Roughness"])
            nt.links.new(_map_range(nt, r_mask, 0.0, 1.0, met, 0.08), bsdf.inputs["Metallic"])
            _add_bump(nt, bsdf, n_rust.outputs["Fac"], 0.32 * rust + 0.08, 0.004)
        else:
            nt.links.new(_map_range(nt, n_fine.outputs["Fac"], 0.2, 0.8, max(0.08, r0 - 0.07), min(0.85, r0 + 0.14)), bsdf.inputs["Roughness"])
            bsdf.inputs["Metallic"].default_value = met
            _add_bump(nt, bsdf, n_fine.outputs["Fac"], 0.035 if is_car else 0.11, 0.002)
        nt.links.new(col, bsdf.inputs["Base Color"])
        return m

    if kind == "rubber":
        n1 = _add_noise(nt, obj_co, 65.0, 6.0, 0.7)
        n2 = _add_noise(nt, obj_co, 8.0, 4.0, 0.6)
        col = _mix_rgb(nt, n2.outputs["Fac"], tuple(c * 0.75 for c in base), tuple(min(1.0, c * 1.45 + 0.015) for c in base))
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.0
        nt.links.new(_map_range(nt, n1.outputs["Fac"], 0.2, 0.8, 0.76, 0.94), bsdf.inputs["Roughness"])
        _add_bump(nt, bsdf, n1.outputs["Fac"], 0.26, 0.0025)
        return m

    if kind == "skin":
        # Realistic human skin: subtle warm undertone mottled variation + pore micro-normal
        n_pore = _add_noise(nt, obj_co, 160.0, 5.0, 0.6)
        n_tone = _add_noise(nt, obj_co, 12.0, 4.0, 0.55)
        warm = (min(1.0, base[0] * 1.12), base[1] * 0.93, base[2] * 0.88)
        cool = (base[0] * 0.9, base[1] * 0.92, base[2] * 0.94)
        col = _mix_rgb(nt, n_tone.outputs["Fac"], cool, warm)
        col = _mix_rgb(nt, ao_node.outputs["AO"], (base[0] * 0.52, base[1] * 0.36, base[2] * 0.3), col)
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.0
        nt.links.new(_map_range(nt, n_pore.outputs["Fac"], 0.2, 0.8, 0.44, 0.60), bsdf.inputs["Roughness"])
        _add_bump(nt, bsdf, n_pore.outputs["Fac"], 0.075, 0.0012)
        return m

    if kind in ("denim", "cloth", "leather", "batik", "hair"):
        if kind == "leather":
            vor = nt.nodes.new("ShaderNodeTexVoronoi")
            vor.inputs["Scale"].default_value = 110.0
            nt.links.new(obj_co, vor.inputs["Vector"])
            n_cr = _add_noise(nt, obj_co, 10.0, 6.0, 0.65)
            edge = _map_range(nt, geom.outputs["Pointiness"], 0.51, 0.58, 0.0, wear)
            col = _mix_rgb(nt, n_cr.outputs["Fac"], dark, base)
            col = _mix_rgb(nt, edge, col, light)
            col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.38 for c in base), col)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.04
            nt.links.new(_map_range(nt, n_cr.outputs["Fac"], 0.2, 0.8, 0.36, 0.58), bsdf.inputs["Roughness"])
            _add_bump(nt, bsdf, vor.outputs["Distance"], 0.24, 0.002)
            return m

        if kind == "hair":
            hco = _add_mapping(nt, obj_co, (22.0, 2.5, 22.0))
            n_str = _add_noise(nt, hco, 18.0, 6.0, 0.6)
            col = _mix_rgb(nt, n_str.outputs["Fac"], dark, light)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.05
            nt.links.new(_map_range(nt, n_str.outputs["Fac"], 0.2, 0.8, 0.36, 0.58), bsdf.inputs["Roughness"])
            _add_bump(nt, bsdf, n_str.outputs["Fac"], 0.35, 0.003)
            return m

        # Woven cloth / denim / batik
        wco = _add_mapping(nt, obj_co, (95.0, 95.0, 95.0), (0.55 if kind == "denim" else 0.0, 0.0, 0.55 if kind == "denim" else 0.0))
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = 4.0
        wave.inputs["Distortion"].default_value = 0.6
        nt.links.new(wco, wave.inputs["Vector"])
        n_fold = _add_noise(nt, obj_co, 6.0, 5.0, 0.6)
        col = _mix_rgb(nt, n_fold.outputs["Fac"], tuple(c * 0.74 for c in base), tuple(min(1.0, c * 1.12) for c in base))
        if kind == "batik":
            vor = nt.nodes.new("ShaderNodeTexVoronoi")
            vor.feature = "DISTANCE_TO_EDGE"
            vor.inputs["Randomness"].default_value = 0.12
            vor.inputs["Scale"].default_value = 28.0
            nt.links.new(obj_co, vor.inputs["Vector"])
            pat = _map_range(nt, vor.outputs["Distance"], 0.06, 0.16, 1.0, 0.0)
            col = _mix_rgb(nt, pat, col, accent or srgb_lin("#c8983c"))
        col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.45 for c in base), col)
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.0
        r0 = float(spec.get("rough", 0.84))
        nt.links.new(_map_range(nt, n_fold.outputs["Fac"], 0.2, 0.8, max(0.65, r0 - 0.08), min(0.96, r0 + 0.08)), bsdf.inputs["Roughness"])
        _add_bump(nt, bsdf, wave.outputs["Fac"], 0.22 if kind == "denim" else 0.16, 0.002)
        return m

    if kind in ("concrete", "marble", "corrugated", "bark", "foliage"):
        if kind == "corrugated":
            wave = nt.nodes.new("ShaderNodeTexWave")
            wave.wave_type = "BANDS"
            wave.bands_direction = "Z"
            wave.inputs["Scale"].default_value = 4.2
            nt.links.new(obj_co, wave.inputs["Vector"])
            n_w = _add_noise(nt, obj_co, 3.5, 5.0, 0.65)
            col = _mix_rgb(nt, n_w.outputs["Fac"], tuple(c * 0.72 for c in base), base)
            col = _mix_rgb(nt, ao_node.outputs["AO"], dark, col)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.52
            nt.links.new(_map_range(nt, n_w.outputs["Fac"], 0.2, 0.8, 0.36, 0.60), bsdf.inputs["Roughness"])
            _add_bump(nt, bsdf, wave.outputs["Fac"], 0.28, 0.010)
            return m

        if kind == "marble":
            wave = nt.nodes.new("ShaderNodeTexWave")
            wave.inputs["Scale"].default_value = 2.6
            wave.inputs["Distortion"].default_value = 7.5
            wave.inputs["Detail"].default_value = 6.0
            nt.links.new(obj_co, wave.inputs["Vector"])
            col = _mix_rgb(nt, wave.outputs["Fac"], tuple(c * 0.78 for c in base), light)
            col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.55 for c in base), col)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.0
            nt.links.new(_map_range(nt, wave.outputs["Fac"], 0.0, 1.0, 0.24, 0.42), bsdf.inputs["Roughness"])
            _add_bump(nt, bsdf, wave.outputs["Fac"], 0.08, 0.005)
            return m

        if kind == "bark":
            bco = _add_mapping(nt, obj_co, (3.5, 3.5, 0.7))
            n_b = _add_noise(nt, bco, 6.0, 8.0, 0.72)
            col = _mix_rgb(nt, n_b.outputs["Fac"], dark, light)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.0
            bsdf.inputs["Roughness"].default_value = 0.88
            _add_bump(nt, bsdf, n_b.outputs["Fac"], 0.55, 0.025)
            return m

        if kind == "foliage":
            n_f = _add_noise(nt, obj_co, 4.5, 5.0, 0.6)
            col = _mix_rgb(nt, n_f.outputs["Fac"], dark, light)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.0
            nt.links.new(_map_range(nt, n_f.outputs["Fac"], 0.2, 0.8, 0.48, 0.74), bsdf.inputs["Roughness"])
            _add_bump(nt, bsdf, n_f.outputs["Fac"], 0.22, 0.01)
            return m

        # Weathered concrete
        n_agg = _add_noise(nt, obj_co, 26.0, 7.0, 0.72)
        n_st = _add_noise(nt, _add_mapping(nt, obj_co, (2.2, 2.2, 0.45)), 3.0, 5.0, 0.65)
        col = _mix_rgb(nt, n_st.outputs["Fac"], tuple(c * 0.66 for c in base), base)
        col = _mix_rgb(nt, ao_node.outputs["AO"], dark, col)
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.0
        nt.links.new(_map_range(nt, n_agg.outputs["Fac"], 0.2, 0.8, 0.74, 0.94), bsdf.inputs["Roughness"])
        _add_bump(nt, bsdf, n_agg.outputs["Fac"], 0.30, 0.008)
        return m

    if kind in ("glass", "cryo_glass"):
        n_g = _add_noise(nt, obj_co, 18.0 if kind == "cryo_glass" else 4.0, 5.0, 0.6)
        col = _mix_rgb(nt, n_g.outputs["Fac"], dark, light if kind == "cryo_glass" else base)
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.15 if kind == "cryo_glass" else 0.35
        bsdf.inputs["Roughness"].default_value = 0.32 if kind == "cryo_glass" else 0.09
        if kind == "cryo_glass":
            _add_bump(nt, bsdf, n_g.outputs["Fac"], 0.28, 0.004)
        return m

    if kind == "stone":
        # Carved volcanic andesite / temple stone / granite with fracture veins & optional moss
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "DISTANCE_TO_EDGE"
        vor.inputs["Scale"].default_value = 7.5
        nt.links.new(obj_co, vor.inputs["Vector"])
        n_grain = _add_noise(nt, obj_co, 28.0, 8.0, 0.75)
        n_macro = _add_noise(nt, obj_co, 3.8, 5.0, 0.62)
        crack = _map_range(nt, vor.outputs["Distance"], 0.0, 0.09, 0.0, 1.0)
        col = _mix_rgb(nt, n_macro.outputs["Fac"], dark, light)
        col = _mix_rgb(nt, crack, tuple(c * 0.35 for c in base), col)
        moss = float(spec.get("moss", 0.0))
        if moss > 0.01:
            n_m = _add_noise(nt, obj_co, 4.2, 6.0, 0.68)
            m_mask = _map_range(nt, n_m.outputs["Fac"], 0.62 - moss * 0.26, 0.72 - moss * 0.16, 0.0, 1.0)
            col = _mix_rgb(nt, m_mask, col, accent or srgb_lin("#385426"))
        col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.35 for c in base), col)
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.02
        nt.links.new(_map_range(nt, n_grain.outputs["Fac"], 0.2, 0.8, 0.68, 0.92), bsdf.inputs["Roughness"])
        _add_bump(nt, bsdf, n_grain.outputs["Fac"], 0.42, 0.014)
        return m

    if kind == "ice":
        # Glacial translucent-look crystal: icy blue core with bright specular ridges & internal frost veins
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "DISTANCE_TO_EDGE"
        vor.inputs["Scale"].default_value = 9.0
        nt.links.new(obj_co, vor.inputs["Vector"])
        n_frost = _add_noise(nt, obj_co, 16.0, 6.0, 0.65)
        edge = _map_range(nt, geom.outputs["Pointiness"], 0.50, 0.57, 0.0, 1.0)
        frost = _map_range(nt, vor.outputs["Distance"], 0.0, 0.12, 1.0, 0.0)
        col = _mix_rgb(nt, n_frost.outputs["Fac"], dark, base)
        col = _mix_rgb(nt, frost, col, (0.86, 0.96, 1.0))
        col = _mix_rgb(nt, edge, col, (0.94, 0.99, 1.0))
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.18
        nt.links.new(_map_range(nt, n_frost.outputs["Fac"], 0.2, 0.8, 0.07, 0.26), bsdf.inputs["Roughness"])
        _add_bump(nt, bsdf, vor.outputs["Distance"], 0.26, 0.008)
        return m

    if kind == "fur":
        # Directional shaggy fur / pelt with optional natural dark tiger stripes
        fco = _add_mapping(nt, obj_co, (24.0, 3.2, 24.0))
        n_str = _add_noise(nt, fco, 16.0, 7.0, 0.68)
        n_cl = _add_noise(nt, obj_co, 5.5, 5.0, 0.6)
        col = _mix_rgb(nt, n_str.outputs["Fac"], dark, light)
        col = _mix_rgb(nt, n_cl.outputs["Fac"], tuple(c * 0.78 for c in base), col)
        if spec.get("stripes"):
            sw = nt.nodes.new("ShaderNodeTexWave")
            sw.wave_type = "BANDS"
            sw.bands_direction = "Y"
            sw.inputs["Scale"].default_value = float(spec.get("stripe_scale", 1.8))
            sw.inputs["Distortion"].default_value = 3.2
            sw.inputs["Detail"].default_value = 3.0
            nt.links.new(tc.outputs["Object"], sw.inputs["Vector"])
            smask = _map_range(nt, sw.outputs["Fac"], 0.36, 0.56, 0.0, 1.0)
            col = _mix_rgb(nt, smask, col, accent or srgb_lin("#120e0c"))
        col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.38 for c in base), col)
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.0
        nt.links.new(_map_range(nt, n_str.outputs["Fac"], 0.2, 0.8, 0.64, 0.88), bsdf.inputs["Roughness"])
        _add_bump(nt, bsdf, n_str.outputs["Fac"], 0.48, 0.006)
        return m

    if kind == "scales":
        # Reptilian / dragon / crocodilian osteoderm scales
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "F1"
        vor.inputs["Scale"].default_value = 34.0
        vor.inputs["Randomness"].default_value = 0.45
        nt.links.new(obj_co, vor.inputs["Vector"])
        n_m = _add_noise(nt, obj_co, 5.0, 5.0, 0.6)
        col = _mix_rgb(nt, vor.outputs["Distance"], light, dark)
        col = _mix_rgb(nt, n_m.outputs["Fac"], tuple(c * 0.75 for c in base), col)
        col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.36 for c in base), col)
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.06
        nt.links.new(_map_range(nt, vor.outputs["Distance"], 0.0, 0.8, 0.32, 0.66), bsdf.inputs["Roughness"])
        _add_bump(nt, bsdf, vor.outputs["Distance"], 0.52, 0.007)
        return m

    if kind in ("terracotta", "thatch", "bamboo", "porcelain", "paper", "mud", "holo"):
        if kind == "terracotta":
            # Overlapping Indonesian clay roof tiles / warm kiln-fired brick
            tco = _add_mapping(nt, obj_co, (3.2, 3.2, 3.2))
            wave = nt.nodes.new("ShaderNodeTexWave")
            wave.wave_type = "BANDS"
            wave.bands_direction = "X"
            wave.inputs["Scale"].default_value = 8.0
            wave.inputs["Distortion"].default_value = 0.45
            nt.links.new(tco, wave.inputs["Vector"])
            n_clay = _add_noise(nt, obj_co, 7.0, 6.0, 0.68)
            col = _mix_rgb(nt, n_clay.outputs["Fac"], dark, light)
            col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.42 for c in base), col)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.0
            nt.links.new(_map_range(nt, n_clay.outputs["Fac"], 0.2, 0.8, 0.68, 0.88), bsdf.inputs["Roughness"])
            _add_bump(nt, bsdf, wave.outputs["Fac"], 0.45, 0.016)
            return m
        if kind == "thatch":
            # Layered woven ijuk / alang-alang roof fibers
            tco = _add_mapping(nt, obj_co, (18.0, 2.0, 18.0))
            n_t = _add_noise(nt, tco, 12.0, 8.0, 0.75)
            col = _mix_rgb(nt, n_t.outputs["Fac"], dark, light)
            col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.35 for c in base), col)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.0
            bsdf.inputs["Roughness"].default_value = 0.92
            _add_bump(nt, bsdf, n_t.outputs["Fac"], 0.62, 0.018)
            return m
        if kind == "bamboo":
            bco = _add_mapping(nt, obj_co, (14.0, 1.8, 14.0))
            n_f = _add_noise(nt, bco, 12.0, 5.0, 0.6)
            rings = nt.nodes.new("ShaderNodeTexWave")
            rings.wave_type = "BANDS"
            rings.bands_direction = "Z"
            rings.inputs["Scale"].default_value = 3.2
            rings.inputs["Distortion"].default_value = 0.3
            nt.links.new(obj_co, rings.inputs["Vector"])
            col = _mix_rgb(nt, n_f.outputs["Fac"], tuple(c * 0.78 for c in base), light)
            col = _mix_rgb(nt, _map_range(nt, rings.outputs["Fac"], 0.88, 0.98, 0.0, 1.0), col, dark)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.02
            nt.links.new(_map_range(nt, n_f.outputs["Fac"], 0.2, 0.8, 0.28, 0.48), bsdf.inputs["Roughness"])
            _add_bump(nt, bsdf, n_f.outputs["Fac"], 0.16, 0.004)
            return m
        if kind == "porcelain":
            n_p = _add_noise(nt, obj_co, 10.0, 4.0, 0.5)
            col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.68 for c in base), base)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.04
            nt.links.new(_map_range(nt, n_p.outputs["Fac"], 0.2, 0.8, 0.12, 0.22), bsdf.inputs["Roughness"])
            _add_bump(nt, bsdf, n_p.outputs["Fac"], 0.03, 0.001)
            return m
        if kind == "paper":
            n_p = _add_noise(nt, obj_co, 36.0, 6.0, 0.72)
            col = _mix_rgb(nt, n_p.outputs["Fac"], tuple(c * 0.82 for c in base), light)
            col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.55 for c in base), col)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.0
            bsdf.inputs["Roughness"].default_value = 0.86
            _add_bump(nt, bsdf, n_p.outputs["Fac"], 0.14, 0.002)
            return m
        if kind == "mud":
            n_m = _add_noise(nt, obj_co, 9.0, 7.0, 0.72)
            n_wet = _add_noise(nt, obj_co, 3.2, 4.0, 0.55)
            col = _mix_rgb(nt, n_m.outputs["Fac"], dark, base)
            col = _mix_rgb(nt, ao_node.outputs["AO"], tuple(c * 0.32 for c in base), col)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.04
            nt.links.new(_map_range(nt, n_wet.outputs["Fac"], 0.25, 0.75, 0.18, 0.62), bsdf.inputs["Roughness"])
            _add_bump(nt, bsdf, n_m.outputs["Fac"], 0.42, 0.012)
            return m
        if kind == "holo":
            # Cyberpunk holographic scanline material
            wave = nt.nodes.new("ShaderNodeTexWave")
            wave.wave_type = "BANDS"
            wave.bands_direction = "Z"
            wave.inputs["Scale"].default_value = 28.0
            nt.links.new(obj_co, wave.inputs["Vector"])
            col = _mix_rgb(nt, wave.outputs["Fac"], dark, light)
            nt.links.new(col, bsdf.inputs["Base Color"])
            bsdf.inputs["Metallic"].default_value = 0.25
            bsdf.inputs["Roughness"].default_value = 0.14
            nt.links.new(col, bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = float(spec.get("emit", 1.5))
            m["kj_emissive"] = True
            return m

    # Fallback matte
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Roughness"].default_value = float(spec.get("rough", 0.65))
    return m


# ---------------------------------------------------------------- Cycles PBR Baker
def _bake_image(obj, name, size, bake_type, colorspace="sRGB", samples=2, margin=6):
    img = bpy.data.images.new(name, width=size, height=size, alpha=False)
    img.colorspace_settings.name = colorspace
    # Add an active Image Texture node in every material on obj
    temp_nodes = []
    for slot in obj.material_slots:
        mat = slot.material
        if not mat or not mat.use_nodes:
            continue
        nt = mat.node_tree
        imn = nt.nodes.new("ShaderNodeTexImage")
        imn.image = img
        for n in nt.nodes:
            n.select = False
        imn.select = True
        nt.nodes.active = imn
        temp_nodes.append((nt, imn))
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.render.bake.margin = margin
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(type=bake_type)
    for nt, imn in temp_nodes:
        nt.nodes.remove(imn)
    arr = np.empty(size * size * 4, dtype=np.float32)
    img.pixels.foreach_get(arr)
    bpy.data.images.remove(img)
    return arr.reshape((size, size, 4))


def _reroute_input_to_emit(obj, input_name, default_val=None):
    """Temporarily wire Principled BSDF.<input_name> into an Emission shader for exact metallic-safe baking."""
    saved = []
    for slot in obj.material_slots:
        mat = slot.material
        if not mat or not mat.use_nodes:
            continue
        nt = mat.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not out or not bsdf:
            continue
        orig_links = [(l.from_socket, l.to_socket) for l in out.inputs["Surface"].links]
        for l in list(out.inputs["Surface"].links):
            nt.links.remove(l)
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 1.0
        inp = bsdf.inputs[input_name]
        if inp.is_linked:
            nt.links.new(inp.links[0].from_socket, em.inputs["Color"])
        else:
            v = inp.default_value
            if isinstance(v, (int, float)):
                em.inputs["Color"].default_value = (v, v, v, 1.0)
            else:
                em.inputs["Color"].default_value = (*v[:3], 1.0)
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        saved.append((nt, em, orig_links))
    return saved


def _restore_emit(saved):
    for nt, em, orig_links in saved:
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if out:
            for l in list(out.inputs["Surface"].links):
                nt.links.remove(l)
            for src, dst in orig_links:
                nt.links.new(src, dst)
        nt.nodes.remove(em)


def _pack_image(name, pixels_rgba, size, colorspace="sRGB", fmt="JPEG", quality=90):
    img = bpy.data.images.new(name, width=size, height=size, alpha=False)
    img.colorspace_settings.name = colorspace
    img.pixels.foreach_set(np.clip(pixels_rgba, 0.0, 1.0).astype(np.float32).ravel())
    img.pack()
    return img


def _make_baked_gltf_material(mat_name, albedo_img, normal_img, orm_img, emit_img=None, double_sided=False):
    m = bpy.data.materials.new(mat_name)
    m.use_nodes = True
    m.use_backface_culling = not double_sided
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Albedo
    t_col = nt.nodes.new("ShaderNodeTexImage")
    t_col.image = albedo_img
    nt.links.new(t_col.outputs["Color"], bsdf.inputs["Base Color"])

    # ORM (R=AO, G=Roughness, B=Metallic)
    t_orm = nt.nodes.new("ShaderNodeTexImage")
    t_orm.image = orm_img
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(t_orm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

    # glTF AO socket via node group (standard Blender glTF exporter hook)
    grp = bpy.data.node_groups.get("glTF Material Output")
    if not grp:
        grp = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        grp.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    ao_out = nt.nodes.new("ShaderNodeGroup")
    ao_out.node_tree = grp
    nt.links.new(sep.outputs["Red"], ao_out.inputs["Occlusion"])

    # Normal map
    t_nrm = nt.nodes.new("ShaderNodeTexImage")
    t_nrm.image = normal_img
    nrm = nt.nodes.new("ShaderNodeNormalMap")
    nrm.inputs["Strength"].default_value = 1.0
    nt.links.new(t_nrm.outputs["Color"], nrm.inputs["Color"])
    nt.links.new(nrm.outputs["Normal"], bsdf.inputs["Normal"])

    # Optional Emissive
    if emit_img is not None:
        t_em = nt.nodes.new("ShaderNodeTexImage")
        t_em.image = emit_img
        nt.links.new(t_em.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.0
    return m


def _bake_subset(obj, mat_name, tex_size=512, ao_samples=10):
    """UV-unwrap and bake all procedural materials currently on `obj` into one clean glTF PBR material."""
    _ensure_cycles(samples=2)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    if not obj.data.uv_layers:
        obj.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(58.0), island_margin=0.008, scale_to_bounds=True)
    bpy.ops.object.mode_set(mode="OBJECT")

    has_emit = any(s.material and s.material.get("kj_emissive") for s in obj.material_slots)

    # 1) Real Emission pass (before rerouting)
    emit_arr = None
    if has_emit:
        emit_arr = _bake_image(obj, f"{mat_name}_em", tex_size, "EMIT", colorspace="sRGB", samples=1)
        if emit_arr[..., :3].max() < 0.01:
            emit_arr = None

    # 2) BaseColor via EMIT reroute (exact for metals + dielectrics!)
    sv = _reroute_input_to_emit(obj, "Base Color")
    col_arr = _bake_image(obj, f"{mat_name}_bc", tex_size, "EMIT", colorspace="sRGB", samples=2)
    _restore_emit(sv)

    # 3) Roughness via EMIT reroute (Non-Color linear)
    sv = _reroute_input_to_emit(obj, "Roughness")
    rough_arr = _bake_image(obj, f"{mat_name}_rg", tex_size, "EMIT", colorspace="Non-Color", samples=1)
    _restore_emit(sv)

    # 4) Metallic via EMIT reroute (Non-Color linear)
    sv = _reroute_input_to_emit(obj, "Metallic")
    met_arr = _bake_image(obj, f"{mat_name}_mt", tex_size, "EMIT", colorspace="Non-Color", samples=1)
    _restore_emit(sv)

    # 5) AO bake (linear)
    ao_arr = _bake_image(obj, f"{mat_name}_ao", tex_size, "AO", colorspace="Non-Color", samples=ao_samples)

    # 6) Tangent-Space Normal bake (captures all procedural micro-bump!)
    nrm_arr = _bake_image(obj, f"{mat_name}_nm", tex_size, "NORMAL", colorspace="Non-Color", samples=2)

    # Pack ORM: R=AO, G=Roughness, B=Metallic
    orm_arr = np.ones((tex_size, tex_size, 4), dtype=np.float32)
    orm_arr[..., 0] = np.clip(ao_arr[..., 0], 0.15, 1.0)
    orm_arr[..., 1] = np.clip(rough_arr[..., 0], 0.06, 1.0)
    orm_arr[..., 2] = np.clip(met_arr[..., 0], 0.0, 1.0)

    albedo_img = _pack_image(f"{mat_name}_albedo", col_arr, tex_size, "sRGB")
    orm_img = _pack_image(f"{mat_name}_orm", orm_arr, tex_size, "Non-Color")
    nrm_img = _pack_image(f"{mat_name}_normal", nrm_arr, tex_size, "Non-Color")
    emit_img = _pack_image(f"{mat_name}_emissive", emit_arr, tex_size, "sRGB") if emit_arr is not None else None

    baked_mat = _make_baked_gltf_material(mat_name, albedo_img, nrm_img, orm_img, emit_img)
    obj.data.materials.clear()
    obj.data.materials.append(baked_mat)
    for p in obj.data.polygons:
        p.material_index = 0
    return baked_mat


# ---------------------------------------------------------------- RModel smooth geometry builder
class RModel:
    """Realistic smooth PBR model builder in game space (+X left, +Y up, +Z front).

    Supports multi-segment bevels, Catmull-Clark Subdivision Surface, organic cloth wrinkles,
    bone-weighted lofts/tubes, and automatic Cycles PBR texture baking on finish().
    """

    def __init__(self, name, seed=1, size=1.0, tex_size=512, ao_samples=10, slot_prefix="body"):
        self.name = name
        self.size = size
        self.tex_size = tex_size
        self.ao_samples = ao_samples
        self.slot_prefix = slot_prefix
        self.bm = bmesh.new()
        self.dl = self.bm.verts.layers.deform.verify()
        self.nl = self.bm.verts.layers.float_vector.new("kj_normal")
        self.sl = self.bm.faces.layers.int.new("slot_grp")  # 0=default, 1=metal/trim, 2=window
        self.groups = {}
        self.mats = []
        self.mat_idx = {}
        self.stack = [Matrix.Identity(4)]
        self.bone = None
        self.cur_mat = ("paint", "#808080")
        self.cur_slot = 0
        self.rng = random.Random(seed)

    def at(self, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
        sv = (s, s, s) if isinstance(s, (int, float)) else s
        m = Matrix.Translation((x, y, z)) @ Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix().to_4x4() @ Matrix.Diagonal((*sv, 1))
        return _RFrame(self, m)

    def on(self, bone):
        return _RBone(self, bone)

    def use(self, mat_spec, slot_grp=None):
        return _RMat(self, mat_spec, slot_grp)

    def _group(self, bone):
        return self.groups.setdefault(bone, len(self.groups))

    def _mat_index(self, spec):
        spec = self.cur_mat if spec is None else spec
        key = repr(spec)
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mats)
            self.mats.append(spec)
        return self.mat_idx[key]

    @staticmethod
    def _volume(faces):
        o, total = faces[0].verts[0].co if faces else None, 0.0
        for f in faces:
            v = [x.co - o for x in f.verts]
            total += sum(v[0].dot(v[i].cross(v[i + 1])) for i in range(1, len(v) - 1))
        return total

    def _commit(self, verts, faces, mat=None, smooth_shade=True, slot_grp=None, weights=None):
        m = self.stack[-1]
        flip = m.determinant() < 0
        mi = self._mat_index(mat)
        sg = self.cur_slot if slot_grp is None else slot_grp
        for idx, v in enumerate(verts):
            v.co = m @ v.co
            if weights is not None:
                d = v[self.dl]
                d.clear()
                for b, w in weights[idx].items():
                    if w > 1e-4:
                        d[self._group(b)] = w
            elif self.bone:
                v[self.dl][self._group(self.bone)] = 1.0
        for f in faces:
            f.material_index = mi
            f.smooth = smooth_shade
            f[self.sl] = sg
            if flip:
                f.normal_flip()
        if faces and all(len(e.link_faces) == 2 for f in faces for e in f.edges) and self._volume(faces) < 0:
            for f in faces:
                f.normal_flip()
        return verts

    def _merge(self, tmp, mat=None, smooth_shade=True, subsurf=0, slot_grp=None, vert_weights=None):
        """Merge a temporary bmesh into self.bm, optionally running Catmull-Clark subsurf first."""
        if subsurf > 0:
            tmp, vert_weights = self._subdivide_catmull(tmp, subsurf, vert_weights)
        tmp.verts.ensure_lookup_table()
        tmp.verts.index_update()
        nv, nf = len(self.bm.verts), len(self.bm.faces)
        vs = [self.bm.verts.new(v.co) for v in tmp.verts]
        self.bm.verts.ensure_lookup_table()
        for f in tmp.faces:
            try:
                self.bm.faces.new([vs[v.index] for v in f.verts])
            except ValueError:
                pass
        self.bm.verts.ensure_lookup_table()
        self.bm.faces.ensure_lookup_table()
        out = self._commit(self.bm.verts[nv:], self.bm.faces[nf:], mat, smooth_shade, slot_grp, vert_weights)
        tmp.free()
        return out

    def _subdivide_catmull(self, tmp, levels, vert_weights=None):
        """Run real Blender Catmull-Clark Subdivision Surface modifier on `tmp`, preserving weights."""
        me = bpy.data.meshes.new("_kj_sub")
        tmp.to_mesh(me)
        ob = bpy.data.objects.new("_kj_sub", me)
        bpy.context.scene.collection.objects.link(ob)
        vg_names = []
        if vert_weights:
            all_b = sorted({b for w in vert_weights for b in w})
            for b in all_b:
                ob.vertex_groups.new(name=b)
                vg_names.append(b)
            for vi, wdict in enumerate(vert_weights):
                for b, w in wdict.items():
                    if w > 1e-4:
                        ob.vertex_groups[b].add([vi], w, "REPLACE")
        mod = ob.modifiers.new("Sub", "SUBSURF")
        mod.levels = levels
        mod.render_levels = levels
        mod.uv_smooth = "PRESERVE_BOUNDARIES"
        deps = bpy.context.evaluated_depsgraph_get()
        eval_ob = ob.evaluated_get(deps)
        new_me = bpy.data.meshes.new_from_object(eval_ob)
        res = bmesh.new()
        res.from_mesh(new_me)
        w_out = None
        if vg_names:
            w_out = []
            for v in new_me.vertices:
                wd = {}
                for g in v.groups:
                    if g.group < len(vg_names) and g.weight > 1e-4:
                        wd[vg_names[g.group]] = g.weight
                s = sum(wd.values())
                if s > 0:
                    wd = {k: val / s for k, val in wd.items()}
                w_out.append(wd)
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(me)
        bpy.data.meshes.remove(new_me)
        tmp.free()
        return res, w_out

    # ------------------------------------------------------------ smooth primitives
    def box(self, x, y, z, sx, sy, sz, mat=None, bevel=None, segs=3, rx=0, ry=0, rz=0, taper=1.0, taper_z=1.0, subsurf=0, slot_grp=None):
        with self.at(x, y, z, rx, ry, rz):
            tmp = bmesh.new()
            bmesh.ops.create_cube(tmp, size=1)
            for v in tmp.verts:
                kx = taper if v.co.y > 0 else 1.0
                kz = taper_z if v.co.y > 0 else 1.0
                v.co = Vector((v.co.x * sx * kx, v.co.y * sy, v.co.z * sz * kz))
            least = min(sx, sy, sz)
            b = min(least * 0.14, 0.012) if bevel is None else min(bevel, least * 0.44)
            if b > 1e-4:
                bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=b, segments=segs, profile=0.58, affect="EDGES", clamp_overlap=True)
            self._merge(tmp, mat, True, subsurf=subsurf, slot_grp=slot_grp)

    def profile(self, outline, depth, mat=None, bevel=None, segs=3, x=0, y=0, z=0, rx=0, ry=0, rz=0, subsurf=0, slot_grp=None):
        """Extruded 2D profile in XY plane (centred on Z) with multi-segment smooth machined chamfers."""
        with self.at(x, y, z, rx, ry, rz):
            tmp = bmesh.new()
            f = [tmp.verts.new((p[0], p[1], depth / 2)) for p in outline]
            b = [tmp.verts.new((p[0], p[1], -depth / 2)) for p in outline]
            area = sum(outline[i][0] * outline[(i + 1) % len(outline)][1] - outline[(i + 1) % len(outline)][0] * outline[i][1] for i in range(len(outline)))
            if area < 0:
                f.reverse()
                b.reverse()
            tmp.faces.new(f)
            tmp.faces.new(b[::-1])
            for i in range(len(f)):
                j = (i + 1) % len(f)
                tmp.faces.new((f[i], b[i], b[j], f[j]))
            bv = depth * 0.14 if bevel is None else min(bevel, depth * 0.42)
            if bv > 1e-4:
                bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=bv, segments=segs, profile=0.58, affect="EDGES", clamp_overlap=True)
            self._merge(tmp, mat, True, subsurf=subsurf, slot_grp=slot_grp)

    def side_profile(self, outline, width, mat=None, bevel=None, segs=3, x=0, y=0, z=0, subsurf=0, slot_grp=None):
        """Side silhouette where points are (forward=-Z, up=+Y), extruded along X."""
        self.profile(outline, width, mat, bevel=bevel, segs=segs, x=x, y=y, z=z, ry=90, subsurf=subsurf, slot_grp=slot_grp)

    def sphere(self, x, y, z, r, mat=None, s=(1, 1, 1), seg=24, rings=16, rx=0, ry=0, rz=0, disp=0.0, disp_freq=4.0, slot_grp=None):
        with self.at(x, y, z, rx, ry, rz, s):
            tmp = bmesh.new()
            bmesh.ops.create_uvsphere(tmp, u_segments=seg, v_segments=rings, radius=r)
            off = Vector([self.rng.uniform(0, 50) for _ in range(3)])
            for v in tmp.verts:
                v.co = Vector((v.co.x, v.co.z, -v.co.y))
                if disp > 0:
                    n = noise.noise(v.co.normalized() * disp_freq + off)
                    v.co *= 1.0 + n * disp
            self._merge(tmp, mat, True, slot_grp=slot_grp)

    def cyl(self, x, y, z, r, h, mat=None, r2=None, seg=28, rx=0, ry=0, rz=0, cap=True, bevel=0.0, slot_grp=None):
        r2 = r if r2 is None else r2
        if bevel > 0 and cap:
            b = min(bevel, min(r, r2) * 0.35, abs(h) * 0.25)
            prof = [(max(1e-4, r - b), 0), (r, b), (r2, h - b), (max(1e-4, r2 - b), h)]
        else:
            prof = [(r, 0), (r2, h)]
        with self.at(x, y, z, rx, ry, rz):
            self.lathe(prof, mat, seg=seg, cap=cap, slot_grp=slot_grp)

    def lathe(self, profile, mat=None, seg=32, cap=True, squash=1.0, x=0, y=0, z=0, rx=0, ry=0, rz=0, subsurf=0, slot_grp=None, bones=None):
        with self.at(x, y, z, rx, ry, rz):
            tmp = bmesh.new()
            rings = []
            w_list = [] if bones else None
            for ri, (r, py) in enumerate(profile):
                r = max(r, 1e-4)
                ring = [tmp.verts.new((math.cos(i / seg * TAU) * r, py, -math.sin(i / seg * TAU) * r * squash)) for i in range(seg)]
                rings.append(ring)
                if bones:
                    w_list.extend([bones[ri]] * seg)
            for a, b in zip(rings, rings[1:]):
                for i in range(seg):
                    j = (i + 1) % seg
                    tmp.faces.new((a[i], a[j], b[j], b[i]))
            if cap:
                if profile[0][0] > 1e-3:
                    tmp.faces.new(rings[0][::-1])
                if profile[-1][0] > 1e-3:
                    tmp.faces.new(rings[-1])
            self._merge(tmp, mat, True, subsurf=subsurf, slot_grp=slot_grp, vert_weights=w_list)

    def ring(self, x, y, z, R, r, mat=None, seg=32, tube=12, rx=0, ry=0, rz=0, arc=1.0, slot_grp=None):
        with self.at(x, y, z, rx, ry, rz):
            n = max(4, int(seg * arc))
            pts = [(math.cos(i / n * TAU * arc) * R, 0, math.sin(i / n * TAU * arc) * R) for i in range(n + (0 if arc >= 1 else 1))]
            self.tube(pts, r, mat, seg=tube, closed=arc >= 1, steps=1, slot_grp=slot_grp)

    def tube(self, pts, r, mat=None, seg=20, closed=False, bones=None, steps=3, cap=True, squash=(1.0, 1.0), subsurf=0, wrinkle=0.0, slot_grp=None):
        pts = [Vector(p) for p in pts]
        n = len(pts)
        rad = r if isinstance(r, (list, tuple)) else [r] * n
        if steps > 1 and not closed and n > 2:
            pts, rad, bones = resample(pts, rad, bones, steps)
            n = len(pts)
        tmp = bmesh.new()
        rings = []
        w_list = [] if bones else None
        up = Vector((0, 0, 1))
        off = Vector([self.rng.uniform(0, 40) for _ in range(3)])
        for i, p in enumerate(pts):
            a = pts[(i - 1) % n] if closed or i > 0 else p
            b = pts[(i + 1) % n] if closed or i < n - 1 else p
            d = (b - a).normalized()
            if abs(d.dot(up)) > 0.95:
                up = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
            side = d.cross(up).normalized()
            up = side.cross(d).normalized()
            ring = []
            for k in range(seg):
                ang = k / seg * TAU
                radial = side * (math.cos(ang) * squash[0]) + up * (math.sin(ang) * squash[1])
                rr = max(rad[i], 1e-4)
                if wrinkle > 0 and 0 < i < n - 1:
                    q = p * 9.0 + radial * 4.0 + off
                    rr += wrinkle * (0.65 * noise.noise(q) + 0.35 * math.sin(p.y * 38.0 + ang * 2.0))
                ring.append(tmp.verts.new(p + radial * rr))
            rings.append(ring)
            if bones:
                w_list.extend([bones[i]] * seg)
        for i in range(n if closed else n - 1):
            a, b = rings[i], rings[(i + 1) % n]
            for k in range(seg):
                j = (k + 1) % seg
                tmp.faces.new((a[k], a[j], b[j], b[k]))
        if not closed and cap:
            tmp.faces.new(rings[0][::-1])
            tmp.faces.new(rings[-1])
        self._merge(tmp, mat, True, subsurf=subsurf, slot_grp=slot_grp, vert_weights=w_list)

    def loft(self, rings_pts, mat=None, cap=True, subsurf=1, bones=None, wrinkle=0.0, slot_grp=None):
        """Smooth quad loft over closed cross-section rings, with optional Catmull-Clark subsurf & bone weights."""
        tmp = bmesh.new()
        n = len(rings_pts[0])
        vs = []
        w_list = [] if bones else None
        off = Vector([self.rng.uniform(0, 40) for _ in range(3)])
        for ri, rpts in enumerate(rings_pts):
            center = sum((Vector(p) for p in rpts), Vector()) / n
            ring = []
            for p in rpts:
                co = Vector(p)
                if wrinkle > 0 and 0 < ri < len(rings_pts) - 1:
                    d = co - center
                    if d.length > 1e-4:
                        co += d.normalized() * wrinkle * noise.noise(Vector((co.x * 11, co.y * 24, co.z * 11)) + off)
                ring.append(tmp.verts.new(co))
            vs.append(ring)
            if bones:
                w_list.extend([bones[ri]] * n)
        for a, b in zip(vs, vs[1:]):
            for i in range(n):
                j = (i + 1) % n
                tmp.faces.new((a[i], a[j], b[j], b[i]))
        if cap:
            tmp.faces.new(vs[0][::-1])
            tmp.faces.new(vs[-1])
        self._merge(tmp, mat, True, subsurf=subsurf, slot_grp=slot_grp, vert_weights=w_list)

    def wheel(self, x, y, z, r, w, spokes=5, rim_mat=None, tire_mat=None, brake_mat=None, slot_grp=None, both_sides=False):
        """Photorealistic contoured automotive/motorcycle tire + alloy rim + vented brake disc + lug nuts."""
        s = 1 if x >= 0 else -1
        tm = tire_mat or ("rubber", "#16171b")
        rm = rim_mat or ("steel", "#c2c8d0", {"rough": 0.22})
        # Contoured tire with realistic sidewall bulge and shoulder bevel
        prof = [
            (r * 0.58, 0.0), (r * 0.64, w * 0.02), (r * 0.88, w * 0.04), (r * 0.98, w * 0.14),
            (r, w * 0.28), (r, w * 0.72), (r * 0.98, w * 0.86), (r * 0.88, w * 0.96),
            (r * 0.64, w * 0.98), (r * 0.58, w),
        ]
        self.lathe(prof, tm, seg=32, cap=False, x=x - s * w, y=y, z=z, rz=-90 * s, slot_grp=slot_grp)
        for k in (0.34, 0.50, 0.66):
            self.ring(x - s * w * k, y, z, r * 0.996, r * 0.018, ("rubber", "#0d0e11"), seg=28, tube=6, rz=90, slot_grp=slot_grp)
        # Inner wheel barrel & brake rotor
        self.cyl(x - s * (w * 0.76), y, z, r * 0.56, w * 0.52, ("gunmetal", "#1c1f24"), seg=24, rz=-90 * s, slot_grp=slot_grp)
        self.cyl(x - s * (w * 0.56), y, z, r * 0.44, w * 0.12, ("steel", "#7e858e", {"rough": 0.36}), seg=24, rz=-90 * s, slot_grp=slot_grp)
        faces = ((x, s), (x - s * w, -s)) if both_sides else ((x, s),)
        for fx, fs in faces:
            self.ring(fx - fs * 0.012, y, z, r * 0.59, r * 0.048, rm, seg=28, tube=10, rz=90, slot_grp=slot_grp)
            self.cyl(fx - fs * 0.036, y, z, r * 0.16, 0.042, rm, seg=18, rz=-90 * fs, bevel=0.008, slot_grp=slot_grp)
            for i in range(spokes):
                a = i / spokes * TAU
                ca, sa = math.cos(a), math.sin(a)
                self.tube(
                    [(fx - fs * 0.012, y + ca * r * 0.14, z + sa * r * 0.14),
                     (fx - fs * 0.008, y + ca * r * 0.38, z + sa * r * 0.38),
                     (fx - fs * 0.018, y + ca * r * 0.58, z + sa * r * 0.58)],
                    [r * 0.068, r * 0.052, r * 0.060], rm, seg=8, steps=2, squash=(0.55, 1.0), slot_grp=slot_grp
                )
                self.cyl(fx - fs * 0.002, y + ca * r * 0.10, z + sa * r * 0.10, r * 0.020, 0.014, ("chrome", "#d8dde4"), seg=8, rz=-90 * fs, slot_grp=slot_grp)

    def canopy(self, x, y, z, r, mat_leaf, s=(1, 0.85, 1), clusters=95, slot_grp=None):
        """Realistic layered botanical tree crown: irregular leafy fronds with spherical soft shading normals."""
        with self.at(x, y, z, s=s):
            off = Vector([self.rng.uniform(0, 90) for _ in range(3)])
            lump = lambda d: 1.0 + 0.22 * noise.noise(d * 1.8 + off) + 0.10 * noise.noise(d * 4.2 + off)
            # Inner shadowed crown core
            self.sphere(0, 0, 0, r * 0.78, ("foliage", "#1e3a1c", {"scale": 2.2}), seg=16, rings=12, disp=0.18, disp_freq=2.2, slot_grp=slot_grp)
            turn = self.stack[-1].to_3x3().inverted().transposed()
            for i in range(clusters):
                h = 1.0 - 2.0 * (i + 0.5) / clusters
                a = i * 2.399963 + self.rng.uniform(-0.28, 0.28)
                q = math.sqrt(max(0.0, 1.0 - h * h))
                d = Vector((math.cos(a) * q, h, math.sin(a) * q))
                side = d.cross(Vector((0.11, 1.0, 0.09))).normalized()
                up = side.cross(d)
                t = self.rng.uniform(0, TAU)
                u = side * math.cos(t) + up * math.sin(t)
                w = up * math.cos(t) - side * math.sin(t)
                sz = r * self.rng.uniform(0.22, 0.36)
                p = d * r * 0.88 * lump(d) * self.rng.uniform(0.92, 1.08)
                # Slightly cupped diamond leaf cluster (two angled quads per frond)
                tmp = bmesh.new()
                v0 = tmp.verts.new(p - u * sz * 0.9 - d * sz * 0.08)
                v1 = tmp.verts.new(p + w * sz * 0.55 + d * sz * 0.10)
                v2 = tmp.verts.new(p + u * sz * 0.95 + d * sz * 0.04)
                v3 = tmp.verts.new(p - w * sz * 0.55 + d * sz * 0.10)
                v4 = tmp.verts.new(p + d * sz * 0.14)
                for tri in ((v0, v1, v4), (v1, v2, v4), (v2, v3, v4), (v3, v0, v4)):
                    f = tmp.faces.new(tri)
                    f.normal_update()
                    if f.normal.dot(d) < 0:
                        f.normal_flip()
                vs = self._merge(tmp, mat_leaf, True, slot_grp=slot_grp)
                sn = (turn @ (d * 0.82 + Vector((0, 0.24, 0)))).normalized()
                for v in vs:
                    v[self.nl] = sn

    def rock(self, x, y, z, r, mat=None, s=(1, 1, 1), disp=0.22, seg=20, rings=14, rx=0, ry=0, rz=0, angular=False, slot_grp=None):
        """High-detail sculpted organic stone, volcanic crag, or faceted boulder (never a blocky cube)."""
        with self.at(x, y, z, rx, ry, rz, s):
            tmp = bmesh.new()
            off = Vector([self.rng.uniform(0, 60) for _ in range(3)])
            if angular:
                # Faceted volcanic / crystal boulder: convex hull of jittered points + crisp multi-segment bevels
                n = 26
                for i in range(n):
                    h = 1.0 - 2.0 * (i + 0.5) / n
                    a = i * 2.399963 + self.rng.uniform(-0.35, 0.35)
                    q = math.sqrt(max(0.0, 1.0 - h * h))
                    d = Vector((math.cos(a) * q, h, math.sin(a) * q))
                    tmp.verts.new(d * r * (1.0 + disp * noise.noise(d * 2.4 + off)))
                inner = bmesh.ops.convex_hull(tmp, input=tmp.verts[:])
                bmesh.ops.delete(
                    tmp,
                    geom=list({g for g in inner["geom_interior"] + inner["geom_unused"] if isinstance(g, bmesh.types.BMVert)}),
                    context="VERTS",
                )
                bmesh.ops.dissolve_limit(tmp, angle_limit=math.radians(12), verts=tmp.verts[:], edges=tmp.edges[:])
                bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=r * 0.045, segments=2, profile=0.58, affect="EDGES", clamp_overlap=True)
            else:
                bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=r)
                for v in tmp.verts:
                    d = v.co.normalized()
                    n1 = noise.noise(d * 2.1 + off)
                    n2 = noise.noise(d * 4.8 + off * 1.7)
                    # Ridged crag displacement
                    v.co *= 1.0 + disp * (0.72 * n1 - 0.28 * abs(n2))
            self._merge(tmp, mat, True, slot_grp=slot_grp)

    def crystal(self, x, y, z, r, h, mat=None, rx=0, ry=0, rz=0, sides=6, taper=0.72, slot_grp=None):
        """Realistic faceted hexagonal crystal prism with sharp pyramidal apex and machined bevels."""
        with self.at(x, y, z, rx, ry, rz):
            tmp = bmesh.new()
            h_body = h * 0.72
            r_top = r * taper
            bot = [tmp.verts.new((math.cos(i / sides * TAU) * r, 0.0, math.sin(i / sides * TAU) * r)) for i in range(sides)]
            mid = [tmp.verts.new((math.cos(i / sides * TAU) * r_top, h_body, math.sin(i / sides * TAU) * r_top)) for i in range(sides)]
            tip = tmp.verts.new((0.0, h, 0.0))
            tmp.faces.new(bot[::-1])
            for i in range(sides):
                j = (i + 1) % sides
                tmp.faces.new((bot[i], bot[j], mid[j], mid[i]))
                tmp.faces.new((mid[i], mid[j], tip))
            bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=min(r * 0.08, 0.012), segments=2, profile=0.58, affect="EDGES", clamp_overlap=True)
            self._merge(tmp, mat, True, slot_grp=slot_grp)

    def pistol_prop(self, color_mat=None, glow_mat=None, s=1.0, long=0.0):
        """Detailed realistic handgun/carbine prop mounted cleanly in forearm_R."""
        gm = color_mat or ("gunmetal", "#252930", {"rough": 0.34, "scale": 4.0})
        grip = ("rubber", "#18191e", {"scale": 6.0})
        gl = glow_mat or ("glow", "#ff5a3a", {"emit": 2.6})
        with self.on("forearm_R"), self.at(-0.305, 0.85, 0.045, s=s):
            ln = 0.21 + long
            self.box(0, -ln * 0.52, 0.036, 0.034, ln, 0.046, gm, bevel=0.006, segs=2)
            self.box(0, -0.02, -0.012, 0.030, 0.052, 0.098, grip, bevel=0.007, segs=2)
            self.box(0, -ln * 0.45, 0.062, 0.014, ln * 0.65, 0.012, ("steel", "#9ea6b0"), bevel=0.003, segs=2)
            self.cyl(0, -ln - 0.012, 0.038, 0.011, 0.022, ("chrome", "#cdd4dc"), seg=14)
            self.cyl(0, -ln - 0.020, 0.038, 0.008, 0.010, gl, seg=12)

    # ------------------------------------------------------------ finish & bake
    def finish(self, armature=None, split_slots=False, normal_angle=44.0, double_sided=False):
        """Convert to Blender space, compute smooth/weighted normals, bake Cycles PBR maps, and link object(s)."""
        bmesh.ops.triangulate(self.bm, faces=[f for f in self.bm.faces if len(f.verts) > 4])
        self.bm.normal_update()
        self.bm.transform(CONV)

        slot_groups = sorted({f[self.sl] for f in self.bm.faces}) if split_slots else [0]
        if not split_slots or len(slot_groups) == 1:
            ob = self._build_and_bake_bm(self.bm, self.name, f"{self.slot_prefix}_{self.name}", armature, normal_angle, double_sided)
            self.bm.free()
            return ob

        # Split by slot_grp (e.g., car body paint vs untinted car trim/glass) under one parent Empty/Mesh!
        # Keep the primary object named self.name and child sub-meshes under it so Assets.addKit traverses both!
        SLOT_NAMES = {0: "body", 1: "metal", 2: "window", 3: "glow"}
        parent_ob = None
        for idx, sg in enumerate(slot_groups):
            sub = bmesh.new()
            sub_dl = sub.verts.layers.deform.verify()
            sub_nl = sub.verts.layers.float_vector.new("kj_normal")
            vmap = {}
            for f in self.bm.faces:
                if f[self.sl] != sg:
                    continue
                nv = []
                for v in f.verts:
                    if v not in vmap:
                        vv = sub.verts.new(v.co)
                        vv[sub_nl] = v[self.nl]
                        for g, wt in v[self.dl].items():
                            vv[sub_dl][g] = wt
                        vmap[v] = vv
                    nv.append(vmap[v])
                nf = sub.faces.new(nv)
                nf.material_index = f.material_index
                nf.smooth = f.smooth
            sub_name = self.name if idx == 0 else f"{self.name}_{SLOT_NAMES.get(sg, 'part')}"
            mat_prefix = SLOT_NAMES.get(sg, "body")
            ob = self._build_and_bake_bm(sub, sub_name, f"{mat_prefix}_{self.name}", armature, normal_angle, double_sided)
            sub.free()
            if idx == 0:
                parent_ob = ob
            else:
                ob.parent = parent_ob
        self.bm.free()
        return parent_ob

    def _build_and_bake_bm(self, bm, obj_name, mat_name, armature, normal_angle, double_sided=False):
        me = bpy.data.meshes.new(obj_name)
        bm.to_mesh(me)
        used = sorted({p.material_index for p in me.polygons})
        remap = {o: n for n, o in enumerate(used)}
        me.polygons.foreach_set("material_index", [remap[p.material_index] for p in me.polygons])
        for o in used:
            me.materials.append(make_pbr_material(self.mats[o]))

        # Smooth area-weighted normals respecting crisp bevels, plus custom canopy normals
        normals = smooth.corner_normals(me, angle=normal_angle)
        if "kj_normal" in me.attributes:
            own = np.empty(len(me.vertices) * 3)
            me.attributes["kj_normal"].data.foreach_get("vector", own)
            own = own.reshape(-1, 3) @ np.array(CONV.to_3x3()).T
            at = np.empty(len(me.loops), dtype=int)
            me.loops.foreach_get("vertex_index", at)
            has = np.linalg.norm(own, axis=1) > 0.5
            normals[has[at]] = own[at][has[at]]
            me.attributes.remove(me.attributes["kj_normal"])
        if "slot_grp" in me.attributes:
            me.attributes.remove(me.attributes["slot_grp"])
        me.normals_split_custom_set(normals.tolist())

        ob = bpy.data.objects.new(obj_name, me)
        bpy.context.scene.collection.objects.link(ob)
        for g in sorted(self.groups, key=self.groups.get):
            ob.vertex_groups.new(name=g)

        # Bake Cycles procedural PBR maps -> single packed glTF material!
        baked = _bake_subset(ob, mat_name, tex_size=self.tex_size, ao_samples=self.ao_samples)
        if double_sided:
            baked.use_backface_culling = False

        if armature:
            ob.parent = armature
            ob.modifiers.new("Armature", "ARMATURE").object = armature
        return ob


class _RFrame:
    def __init__(self, m, mat):
        self.m, self.mat = m, mat

    def __enter__(self):
        self.m.stack.append(self.m.stack[-1] @ self.mat)
        return self.m

    def __exit__(self, *_):
        self.m.stack.pop()


class _RBone:
    def __init__(self, m, bone):
        self.m, self.bone = m, bone

    def __enter__(self):
        self.prev, self.m.bone = self.m.bone, self.bone
        return self.m

    def __exit__(self, *_):
        self.m.bone = self.prev


class _RMat:
    def __init__(self, m, spec, slot_grp):
        self.m, self.spec, self.slot_grp = m, spec, slot_grp

    def __enter__(self):
        self.prev_m, self.prev_s = self.m.cur_mat, self.m.cur_slot
        self.m.cur_mat = self.spec
        if self.slot_grp is not None:
            self.m.cur_slot = self.slot_grp
        return self.m

    def __exit__(self, *_):
        self.m.cur_mat, self.m.cur_slot = self.prev_m, self.prev_s


def export_pbr(path, objects, jpeg_quality=90):
    """Export GLB supporting BOTH baked PBR UV textures and legacy vertex-coloured objects."""
    # Purge unused procedural materials so GLB only packs the baked textures
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
        for c in o.children_recursive:
            c.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_vertex_color="ACTIVE",
        export_normals=True,
        export_texcoords=True,
        export_tangents=False,
        export_materials="EXPORT",
        export_image_format="JPEG",
        export_jpeg_quality=jpeg_quality,
        export_animations=False,
        export_skins=True,
        export_morph=False,
        export_cameras=False,
        export_lights=False,
    )
    _pack_weights(path)
