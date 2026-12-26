"""Photorealistic Cycles studio preview contact sheet for PBR GLB files.
Usage: blender --background --python preview_pbr.py -- out.png cols file.glb[#obj1+obj2] ...
"""
import math
import os
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
out, cols, files = os.path.abspath(a[0]), int(a[1]), a[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

cells = []
for f in files:
    path, _, only = f.partition("#")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH" and not o.name.startswith("Icosphere")]
    for o in new:
        if o.name.startswith("Icosphere"):
            o.hide_render = True
    if only:
        names = set(only.split("+"))
        keep_roots = [o for o in new if o.name in names]
        keep_all = set()
        for r in keep_roots:
            keep_all.add(r)
            keep_all.update(r.children_recursive)
        for o in new:
            if o not in keep_all and o.type == "MESH":
                o.hide_render = True
        for r in keep_roots:
            ms = [o for o in ([r] + list(r.children_recursive)) if o.type == "MESH"]
            if ms:
                cells.append((ms, r))
    elif len([o for o in new if o.parent is None and o.type == "MESH"]) > 1 and not any(o.type == "ARMATURE" for o in new):
        for r in [o for o in new if o.parent is None]:
            ms = [o for o in ([r] + list(r.children_recursive)) if o.type == "MESH"]
            if ms:
                cells.append((ms, r))
    else:
        root = next((o for o in new if o.parent is None and o.type != "MESH"), meshes[0])
        cells.append((meshes, root))

bpy.context.view_layer.update()
spacing = 2.2
for i, (ms, root) in enumerate(cells):
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    lo = Vector([min(p[k] for p in pts) for k in range(3)])
    hi = Vector([max(p[k] for p in pts) for k in range(3)])
    s = 1.75 / max(1e-4, max(hi - lo))
    root.scale = [v * s for v in root.scale]
    c = (lo + hi) / 2 * s
    root.location = Vector(((i % cols) * spacing, 0, -(i // cols) * spacing)) - c + root.location * s
    root.rotation_mode = "XYZ"
    # Side view for weapons (long along Y in Blender), 3/4 view for characters/buildings
    ext = hi - lo
    if ext.y > ext.x * 1.45 and ext.y > ext.z * 1.15 and "boss" not in root.name:
        root.rotation_euler.z += math.radians(72)
    else:
        root.rotation_euler.z += math.radians(28)

rows = max(1, math.ceil(len(cells) / cols))
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = max(cols, rows) * spacing * 1.05
center = Vector(((cols - 1) * spacing / 2, 0, -(rows - 1) * spacing / 2))
cam.location = center + Vector((0, -24, 4.5))
cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()

# Three-point studio Cycles lighting + subtle gradient studio world
for loc, energy, col, size in (
    ((-10, -14, 14), 5.5, (1.0, 0.96, 0.90), 0.12),
    ((14, -10, 6), 2.2, (0.72, 0.86, 1.0), 0.25),
    ((4, 14, 10), 3.4, (1.0, 0.88, 0.96), 0.18),
):
    ld = bpy.data.lights.new("L", "SUN")
    ld.energy = energy
    ld.color = col
    ld.angle = size
    lo = bpy.data.objects.new("L", ld)
    sc.collection.objects.link(lo)
    lo.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()

w = bpy.data.worlds.new("StudioW")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.14, 0.15, 0.18, 1.0)
bg.inputs[1].default_value = 0.85

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 24
sc.cycles.use_denoising = True
sc.render.resolution_x = 420 * cols
sc.render.resolution_y = 420 * rows
sc.view_settings.view_transform = "AgX"
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
