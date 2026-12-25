"""Koboi Jaksel modelling library for Blender 5.x (bpy).

Models are authored in game space: +X left, +Y up, +Z towards the player, metres. Everything is converted to Blender
space on finish. Colours live in vertex colours (alpha stores gloss), so a whole character needs two or three draw calls.
"""
import json
import math
import random
import struct

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

import smooth

TAU = math.tau
MATERIALS = ("body", "metal", "glow", "window")
CONV = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # game -> Blender


def srgb(h, gloss=0.25):
    h = h.lstrip("#")
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (*[f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)], gloss)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _monotone(y, i, t):
    """Cubic through y without overshoot, so a resampled limb never bulges past its given radii."""
    n = len(y)
    d = [y[k + 1] - y[k] for k in range(n - 1)]

    def slope(k):
        if k in (0, n - 1):
            return d[0 if k == 0 else -1]
        a, b = d[k - 1], d[k]
        return 0.0 if a * b <= 0 else 2 * a * b / (a + b)
    a, b, m0, m1 = y[i], y[i + 1], slope(i), slope(i + 1)
    return (2 * t ** 3 - 3 * t * t + 1) * a + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * b + (t ** 3 - t * t) * m1


def resample(pts, rad, bones, steps):
    """Catmull-Rom path with smooth radii and linear weights: `steps` rings for every given one."""
    P, R, B = [], [], []
    n = len(pts)
    for i in range(n - 1):
        a, b = pts[i], pts[i + 1]
        p, q = pts[i - 1] if i else a * 2 - b, pts[i + 2] if i + 2 < n else b * 2 - a
        for j in range(steps + (i == n - 2)):
            t = j / steps
            P.append(0.5 * (2 * a + (b - p) * t + (2 * p - 5 * a + 4 * b - q) * t * t + (3 * a - p - 3 * b + q) * t ** 3))
            R.append(_monotone(rad, i, t))
            if bones:
                w = {k: v * (1 - t) for k, v in bones[i].items()}
                for k, v in bones[i + 1].items():
                    w[k] = w.get(k, 0) + v * t
                B.append({k: v for k, v in w.items() if v > 1e-4})
    return P, R, B or None


def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    vc = m.node_tree.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Color"
    m.node_tree.links.new(vc.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Metallic"].default_value = 0.85 if name == "metal" else 0.0
    p.inputs["Roughness"].default_value = {"metal": 0.35, "window": 0.2}.get(name, 0.7)
    if name == "glow":
        m.node_tree.links.new(vc.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = 3
    return m


class Model:
    """Accumulates coloured, weighted primitives into one mesh.

    `fine` adds segments and bevels for models seen up close. `fused` unites touching soft parts of one colour into a
    single skin when the model is finished (see smooth.py). `size` is the model's scale, which those details follow.
    """

    def __init__(self, name, seed=1, size=1.0, fine=False, fused=False):
        self.name = name
        self.size, self.fine, self.fused = size, fine, fused
        self.is_hard = False
        self.parts = []
        self.cloth = {}
        self.joints = []
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("Color")
        self.dl = self.bm.verts.layers.deform.verify()
        self.pl = self.bm.faces.layers.int.new("part")
        self.nl = self.bm.verts.layers.float_vector.new("kj_normal")
        self.groups = {}
        self.stack = [Matrix.Identity(4)]
        self.bone = None
        self.rng = random.Random(seed)

    # ------------------------------------------------------------ placement
    def at(self, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
        """Context manager: nested local frame (degrees)."""
        sv = (s, s, s) if isinstance(s, (int, float)) else s
        m = Matrix.Translation((x, y, z)) @ Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix().to_4x4() @ Matrix.Diagonal((*sv, 1))
        return _Frame(self, m)

    def on(self, bone):
        return _Bone(self, bone)

    def hard(self):
        """Context manager: parts made inside keep their own surface and are never fused."""
        return _Hard(self)

    def folds(self, color, amount=0.004):
        """Gives the fused cloth of this colour creases."""
        self.cloth[srgb(color)] = amount

    def joint(self, x, y, z, r):
        """Marks a place where cloth creases most."""
        self.joints.append((self.stack[-1] @ Vector((x, y, z)), r * self.size))

    def _segs(self, seg, r, most=22):
        """Enough segments for a round silhouette at this radius. Never fewer than asked for."""
        if not self.fine:
            return seg
        r *= abs(self.stack[-1].determinant()) ** (1 / 3) / self.size
        return max(seg, most if r > 0.06 else 16 if r > 0.036 else 12 if r > 0.022 else 8 if r > 0.012 else 0)

    def _group(self, bone):
        return self.groups.setdefault(bone, len(self.groups))

    def _commit(self, verts, faces, color, mat, smooth, feature=0.0):
        """`feature` is the thickness of a soft part; zero keeps the part out of fusing."""
        m = self.stack[-1]
        c = srgb(color) if isinstance(color, str) else color
        feature *= abs(m.determinant()) ** (1 / 3)
        part = len(self.parts)
        self.parts.append((c, 0.0 if self.is_hard or mat != "body" or not smooth else feature))
        flip = m.determinant() < 0
        mi = MATERIALS.index(mat)
        for v in verts:
            v.co = m @ v.co
            if self.bone:
                v[self.dl][self._group(self.bone)] = 1.0
        for f in faces:
            f.material_index = mi
            f.smooth = smooth
            f[self.pl] = part
            if flip:
                f.normal_flip()
            for l in f.loops:
                l[self.col] = c
        # The game draws front faces only, so a closed part must never be inside out.
        if all(len(e.link_faces) == 2 for f in faces for e in f.edges) and self._volume(faces) < 0:
            for f in faces:
                f.normal_flip()
        return verts

    @staticmethod
    def _volume(faces):
        o, total = faces[0].verts[0].co if faces else None, 0.0
        for f in faces:
            v = [x.co - o for x in f.verts]
            total += sum(v[0].dot(v[i].cross(v[i + 1])) for i in range(1, len(v) - 1))
        return total

    def _new(self, fn, color, mat, smooth, feature=0.0):
        nv, nf = len(self.bm.verts), len(self.bm.faces)
        fn()
        self.bm.verts.ensure_lookup_table()
        self.bm.faces.ensure_lookup_table()
        return self._commit(self.bm.verts[nv:], self.bm.faces[nf:], color, mat, smooth, feature)

    # ------------------------------------------------------------ primitives
    def box(self, x, y, z, sx, sy, sz, color, mat="body", bevel=0.0, rx=0, ry=0, rz=0, taper=1.0):
        with self.at(x, y, z, rx, ry, rz):
            tmp = bmesh.new()
            bmesh.ops.create_cube(tmp, size=1)
            for v in tmp.verts:
                k = taper if v.co.y > 0 else 1
                v.co = Vector((v.co.x * sx * k, v.co.y * sy, v.co.z * sz * k))
            least = min(sx, sy, sz)
            if bevel > 0:
                b = min(bevel, least * 0.45)
                bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=b, segments=3 if self.fine and b > 0.018 else 2, profile=0.6, affect="EDGES")
            elif self.fine and least > 0.008:
                bevel = least * 0.14
                bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=bevel, segments=1, affect="EDGES")
            self._merge(tmp, color, mat, bevel > 0)

    def _merge(self, tmp, color, mat, smooth, feature=0.0):
        def add():
            tmp.verts.ensure_lookup_table()
            vs = [self.bm.verts.new(v.co) for v in tmp.verts]
            self.bm.verts.ensure_lookup_table()
            for f in tmp.faces:
                self.bm.faces.new([vs[v.index] for v in f.verts])
        tmp.verts.index_update()
        self._new(add, color, mat, smooth, feature)
        tmp.free()

    def ball(self, x, y, z, r, color, mat="body", s=(1, 1, 1), seg=14, rings=10, rx=0, ry=0, rz=0, noise=0.0):
        rough = noise
        if self.fused and rough < 0.12:
            rough = 0.0  # small bumps would only roughen a surface that gets fused
        with self.at(x, y, z, rx, ry, rz, s):
            if not rough:
                fat = self._segs(0, r)
                seg, rings = max(seg, fat), max(rings, round(fat * 0.65))
            tmp = bmesh.new()
            bmesh.ops.create_uvsphere(tmp, u_segments=seg, v_segments=rings, radius=r)
            for v in tmp.verts:
                v.co = Vector((v.co.x, v.co.z, -v.co.y))
                if rough:
                    v.co *= 1 + self.rng.uniform(-rough, rough)
            self._merge(tmp, color, mat, rough < 0.12, 0 if rough else r * min(s) / (s[0] * s[1] * s[2]) ** (1 / 3))

    def rockball(self, x, y, z, r, color, s=(1, 1, 1), noise=0.18, sub=2, mat="body"):
        """Chiselled stone: the hull of scattered points with worn edges. `sub` sets how many facets it has."""
        with self.at(x, y, z, 0, self.rng.uniform(0, 360), 0, s):
            tmp = bmesh.new()
            n = 14 + 8 * sub
            for i in range(n):
                h = 1 - 2 * (i + 0.5) / n
                a, q = i * 2.399963 + self.rng.uniform(-0.35, 0.35), math.sqrt(1 - h * h)
                tmp.verts.new(Vector((math.cos(a) * q, h, math.sin(a) * q)) * r * (1.03 + self.rng.uniform(-noise, noise)))
            inner = bmesh.ops.convex_hull(tmp, input=tmp.verts[:])
            bmesh.ops.delete(tmp, geom=list({g for g in inner["geom_interior"] + inner["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
            bmesh.ops.dissolve_limit(tmp, angle_limit=math.radians(14), verts=tmp.verts[:], edges=tmp.edges[:])
            bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=r * 0.05, segments=2 if self.fine else 1, profile=0.6, affect="EDGES", clamp_overlap=True)
            self._merge(tmp, color, mat, True)

    def cyl(self, x, y, z, r, h, color, mat="body", r2=None, seg=14, rx=0, ry=0, rz=0, smooth=True, cap=True):
        """Cylinder or cone with its base at (x, y, z), axis +Y."""
        r2 = r if r2 is None else r2
        with self.at(x, y, z, rx, ry, rz):
            self.lathe([(r, 0), (r2, h)], color, mat, seg, smooth, cap)

    def lathe(self, profile, color, mat="body", seg=16, smooth=True, cap=True, squash=1.0):
        wide = max(r for r, _ in profile)
        if smooth:
            seg = self._segs(seg, wide)
        def add():
            rings = []
            for r, y in profile:
                r = max(r, 1e-4)
                rings.append([self.bm.verts.new((math.cos(i / seg * TAU) * r, y, -math.sin(i / seg * TAU) * r * squash)) for i in range(seg)])
            for a, b in zip(rings, rings[1:]):
                for i in range(seg):
                    j = (i + 1) % seg
                    self.bm.faces.new((a[i], a[j], b[j], b[i]))
            if cap:
                if profile[0][0] > 1e-3:
                    self.bm.faces.new(rings[0][::-1])
                if profile[-1][0] > 1e-3:
                    self.bm.faces.new(rings[-1])
        self._new(add, color, mat, smooth, min(wide, abs(profile[-1][1] - profile[0][1]) / 2) if cap else 0)

    def lathe_at(self, x, y, z, profile, color, mat="body", rx=0, ry=0, rz=0, **kw):
        with self.at(x, y, z, rx, ry, rz):
            self.lathe(profile, color, mat, **kw)

    def ring(self, x, y, z, R, r, color, mat="body", seg=20, tube=8, rx=0, ry=0, rz=0, arc=1.0):
        with self.at(x, y, z, rx, ry, rz):
            n = max(3, int(seg * arc))
            pts = [(math.cos(i / n * TAU * arc) * R, 0, math.sin(i / n * TAU * arc) * R) for i in range(n + (0 if arc >= 1 else 1))]
            self.tube(pts, r, color, mat, tube, closed=arc >= 1)

    def tube(self, pts, r, color, mat="body", seg=8, closed=False, bones=None, smooth=True):
        """Swept tube. `r` is a radius or list. `bones` is a list of {bone: weight} per point."""
        pts = [Vector(p) for p in pts]
        n = len(pts)
        rad = r if isinstance(r, (list, tuple)) else [r] * n
        if self.fine and smooth and not closed and n > 2:
            pts, rad, bones = resample(pts, rad, bones, 3 if max(rad) > 0.02 else 2)
            n = len(pts)
        if smooth:
            seg = self._segs(seg, max(rad), 20)
        start = len(self.bm.verts)

        def add():
            rings = []
            up = Vector((0, 0, 1))
            for i, p in enumerate(pts):
                a = pts[(i - 1) % n] if closed or i > 0 else p
                b = pts[(i + 1) % n] if closed or i < n - 1 else p
                d = (b - a).normalized()
                if abs(d.dot(up)) > 0.95:
                    up = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
                side = d.cross(up).normalized()
                up = side.cross(d).normalized()
                rings.append([self.bm.verts.new(p + (side * math.cos(k / seg * TAU) + up * math.sin(k / seg * TAU)) * max(rad[i], 1e-4)) for k in range(seg)])
            for i in range(n if closed else n - 1):
                a, b = rings[i], rings[(i + 1) % n]
                for k in range(seg):
                    j = (k + 1) % seg
                    self.bm.faces.new((a[k], a[j], b[j], b[k]))
            if not closed:
                self.bm.faces.new(rings[0][::-1])
                self.bm.faces.new(rings[-1])
        self._new(add, color, mat, smooth, max(rad))
        if bones:
            self.bm.verts.ensure_lookup_table()
            for i, w in enumerate(bones):
                for k in range(seg):
                    d = self.bm.verts[start + i * seg + k][self.dl]
                    d.clear()
                    for bone, x in w.items():
                        d[self._group(bone)] = x

    def loft(self, rings, color, mat="body"):
        """Skin over closed cross-sections with the same number of points, listed from back to front."""
        def add():
            vs = [[self.bm.verts.new(p) for p in r] for r in rings]
            n = len(vs[0])
            for a, b in zip(vs, vs[1:]):
                for i in range(n):
                    j = (i + 1) % n
                    self.bm.faces.new((a[i], a[j], b[j], b[i]))
            self.bm.faces.new(vs[0][::-1])
            self.bm.faces.new(vs[-1])
        self._new(add, color, mat, True)

    def foliage(self, x, y, z, r, color, s=(1, 0.8, 1), leaves=80):
        """Leafy clump: a lumpy core under a shell of leaves that all shade like one soft ball."""
        base = srgb(color)
        tint = lambda k: (min(1, base[0] * k * self.rng.uniform(0.85, 1.25)), min(1, base[1] * k), min(1, base[2] * k), 0.12)
        off = Vector([self.rng.uniform(0, 90) for _ in range(3)])
        lump = lambda d: 1 + 0.2 * noise.noise(d * 1.7 + off) + 0.09 * noise.noise(d * 4.1 + off)
        with self.at(x, y, z, s=s):
            tmp = bmesh.new()
            bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=1)
            for v in tmp.verts:
                v.co *= r * 0.9 * lump(v.co)
            self._merge(tmp, tint(0.5), "body", True)
            turn = self.stack[-1].to_3x3().inverted().transposed()
            for i in range(leaves):
                h = 1 - 2 * (i + 0.5) / leaves
                a, q = i * 2.399963 + self.rng.uniform(-0.3, 0.3), math.sqrt(1 - h * h)
                d = Vector((math.cos(a) * q, h, math.sin(a) * q))
                side = d.cross(Vector((0.13, 1, 0.07))).normalized()
                up = side.cross(d)
                t = self.rng.uniform(0, math.tau)
                u, w = side * math.cos(t) + up * math.sin(t), up * math.cos(t) - side * math.sin(t)
                size = r * self.rng.uniform(0.2, 0.32)
                p = d * r * 0.9 * lump(d) * self.rng.uniform(0.97, 1.05)

                def add(p=p, u=u, w=w, d=d, size=size):
                    pts = [p - u * size - d * size * 0.12, p + w * size * 0.5 + d * size * 0.12, p + u * size + d * size * 0.02, p - w * size * 0.5 + d * size * 0.12]
                    f = self.bm.faces.new([self.bm.verts.new(c) for c in pts])
                    f.normal_update()
                    if f.normal.dot(d) < 0:
                        f.normal_flip()
                vs = self._new(add, tint(0.85 + 0.35 * max(0, d.y)), "body", True)
                for v in vs:
                    v[self.nl] = (turn @ (d * 0.8 + Vector((0, 0.25, 0)))).normalized()

    def slab(self, outline, depth, color, mat="body", x=0, y=0, z=0, rx=0, ry=0, rz=0):
        """Extruded 2D silhouette in the XY plane, centred on Z."""
        with self.at(x, y, z, rx, ry, rz):
            def add():
                f = [self.bm.verts.new((p[0], p[1], depth / 2)) for p in outline]
                b = [self.bm.verts.new((p[0], p[1], -depth / 2)) for p in outline]
                area = sum(outline[i][0] * outline[(i + 1) % len(outline)][1] - outline[(i + 1) % len(outline)][0] * outline[i][1] for i in range(len(outline)))
                if area < 0:
                    f.reverse(); b.reverse()
                self.bm.faces.new(f)
                self.bm.faces.new(b[::-1])
                for i in range(len(f)):
                    j = (i + 1) % len(f)
                    self.bm.faces.new((f[i], b[i], b[j], f[j]))
            if self.fine and depth > 0.01:
                tmp, self.bm = self.bm, bmesh.new()
                add()
                part, self.bm = self.bm, tmp
                bmesh.ops.bevel(part, geom=part.edges[:], offset=depth * 0.16, segments=1, affect="EDGES")
                self._merge(part, color, mat, True)
            else:
                self._new(add, color, mat, False)

    # ------------------------------------------------------------ output
    def finish(self, armature=None, ao=True, ao_dist=None, ground=True):
        if self.fused:
            self._fuse()
        bmesh.ops.triangulate(self.bm, faces=[f for f in self.bm.faces if len(f.verts) > 4])
        self.bm.normal_update()
        if ao:
            self._bake_ao(ao_dist, ground)
        self.bm.transform(CONV)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        used = sorted({p.material_index for p in me.polygons})
        remap = {o: n for n, o in enumerate(used)}
        idx = [remap[p.material_index] for p in me.polygons]
        for o in used:
            me.materials.append(material(MATERIALS[o]))
        me.polygons.foreach_set("material_index", idx)
        normals = smooth.corner_normals(me)
        own = np.empty(len(me.vertices) * 3)
        me.attributes["kj_normal"].data.foreach_get("vector", own)
        own = own.reshape(-1, 3) @ np.array(CONV.to_3x3()).T
        at = np.empty(len(me.loops), dtype=int)
        me.loops.foreach_get("vertex_index", at)
        has = np.linalg.norm(own, axis=1) > 0.5
        normals[has[at]] = own[at][has[at]]
        for a in ("kj_normal", "part"):
            me.attributes.remove(me.attributes[a])
        me.normals_split_custom_set(normals.tolist())
        me.color_attributes.active_color = me.color_attributes["Color"]
        me.color_attributes.render_color_index = 0
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        for g in sorted(self.groups, key=self.groups.get):
            ob.vertex_groups.new(name=g)
        if armature:
            ob.parent = armature
            ob.modifiers.new("Armature", "ARMATURE").object = armature
        return ob

    def _fuse(self):
        bm, floor = self.bm, 0.0065 * self.size
        bm.verts.index_update()
        faces = {}
        for f in bm.faces:
            p = f[self.pl]
            if self.parts[p][1] > floor:
                faces.setdefault(p, []).append(f)
        trees = {}
        for p, fs in faces.items():
            ids = {}
            polys = [[ids.setdefault(v, len(ids)) for v in f.verts] for f in fs]
            trees[p] = BVHTree.FromPolygons([v.co for v in ids], polys, epsilon=0.0)
        lead = {p: p for p in faces}

        def find(p):
            while lead[p] != p:
                p = lead[p]
            return p
        order = sorted(faces)
        for i, a in enumerate(order):
            for b in order[i + 1:]:
                if self.parts[a][0] == self.parts[b][0] and find(a) != find(b) and trees[a].overlap(trees[b]):
                    lead[find(b)] = find(a)
        clusters = {}
        for p in order:
            clusters.setdefault(find(p), []).append(p)
        names = sorted(self.groups, key=self.groups.get)
        for ps in clusters.values():
            if len(ps) < 2:
                continue
            old, tris = {}, []
            for p in ps:
                for f in faces[p]:
                    v = [old.setdefault(v, len(old)) for v in f.verts]
                    tris += [(v[0], v[i], v[i + 1]) for i in range(1, len(v) - 1)]
            w = np.zeros((len(old), len(names)))
            for v, i in old.items():
                for g, x in v[self.dl].items():
                    w[i, g] = x
            color = self.parts[ps[0]][0]
            r = smooth.fuse([v.co for v in old], tris, w, size=self.size, folds=self.cloth.get(color, 0), joints=self.joints)
            if r is None:
                continue
            bmesh.ops.delete(bm, geom=list(old), context="VERTS")
            new = []
            for co, n, row in zip(r[0], r[2], r[3]):
                v = bm.verts.new(co)
                v[self.nl] = n
                for g in np.nonzero(row)[0]:
                    v[self.dl][int(g)] = float(row[g])
                new.append(v)
            seen = set()
            for t in r[1]:
                key = frozenset(t)
                if len(key) < 3 or key in seen:
                    continue
                seen.add(key)
                f = bm.faces.new([new[i] for i in t])
                f.smooth = True
                f.material_index = MATERIALS.index("body")
                f[self.pl] = ps[0]
                for l in f.loops:
                    l[self.col] = color

    def _bake_ao(self, dist, ground):
        """Cheap ambient occlusion: cosine-weighted rays per vertex, multiplied into the vertex colour."""
        bm = self.bm
        tree = BVHTree.FromBMesh(bm)
        zs = [v.co for v in bm.verts]
        if not zs:
            return
        size = max((max(c[i] for c in zs) - min(c[i] for c in zs)) for i in range(3))
        dist = dist or max(0.12, size * 0.22)
        rng = random.Random(7)
        dirs = []
        rays = 40 if self.fine else 14
        for i in range(rays):
            u, w = ((i + 0.5) / rays, i * 2.399963) if self.fine else (rng.random(), rng.random() * TAU)
            r = math.sqrt(u)
            dirs.append(Vector((r * math.cos(w), r * math.sin(w), math.sqrt(1 - u))))
        low = min(c.y for c in zs)
        occ = []
        for v in bm.verts:
            n = v.normal if v.normal.length > 0.1 else Vector((0, 1, 0))
            q = Vector((0, 0, 1)).rotation_difference(n)
            o = v.co + n * dist * 0.02
            hit = 0.0
            for d in dirs:
                w = q @ d
                h = tree.ray_cast(o, w, dist)
                if h[0] is not None:
                    hit += 1 - h[3] / dist
                elif ground and w.y < -0.05 and (v.co.y - low) < dist * -w.y:
                    hit += 0.8 * (1 - (v.co.y - low) / (dist * -w.y))
            occ.append(1 - 0.72 * hit / len(dirs))
        bm.verts.index_update()
        for _ in range(2 if self.fine else 0):
            occ = [o * 0.4 + 0.6 * sum(occ[e.other_vert(v).index] for e in v.link_edges) / len(v.link_edges) if v.link_edges else o for v, o in zip(bm.verts, occ)]
        glow = MATERIALS.index("glow")
        for f in bm.faces:
            if f.material_index == glow:
                continue
            for l in f.loops:
                k = occ[l.vert.index]
                c = l[self.col]
                l[self.col] = (c[0] * k, c[1] * k, c[2] * k, c[3])


class _Frame:
    def __init__(self, m, mat):
        self.m, self.mat = m, mat

    def __enter__(self):
        self.m.stack.append(self.m.stack[-1] @ self.mat)
        return self.m

    def __exit__(self, *_):
        self.m.stack.pop()


class _Hard:
    def __init__(self, m):
        self.m = m

    def __enter__(self):
        self.prev, self.m.is_hard = self.m.is_hard, True
        return self.m

    def __exit__(self, *_):
        self.m.is_hard = self.prev


class _Bone:
    def __init__(self, m, bone):
        self.m, self.bone = m, bone

    def __enter__(self):
        self.prev, self.m.bone = self.m.bone, self.bone
        return self.m

    def __exit__(self, *_):
        self.m.bone = self.prev


# ---------------------------------------------------------------- rigs
HUMANOID = {  # bone: (parent, head, tail) at 1.8 m
    "root": (None, (0, 0, 0), (0, 0.12, 0)), "hips": ("root", (0, 0.95, 0), (0, 1.08, 0)), "spine": ("hips", (0, 1.08, 0), (0, 1.26, 0)),
    "chest": ("spine", (0, 1.26, 0), (0, 1.5, 0)), "head": ("chest", (0, 1.53, 0), (0, 1.8, 0)),
    **{f"{n}_{s}": (p.replace("#", s) if p else None, (x * h[0], h[1], h[2]), (x * t[0], t[1], t[2]))
       for s, x in (("L", 1), ("R", -1)) for n, p, h, t in (
           ("upperarm", "chest", (0.21, 1.44, 0), (0.27, 1.17, 0)), ("forearm", "upperarm_#", (0.27, 1.17, 0), (0.31, 0.92, 0.02)),
           ("thigh", "hips", (0.1, 0.93, 0), (0.115, 0.5, 0)), ("shin", "thigh_#", (0.115, 0.5, 0), (0.12, 0.08, 0)))},
}
QUAD = {  # at 1.0 m shoulder height, body along Z
    "root": (None, (0, 0, 0), (0, 0.1, 0)), "hips": ("root", (0, 0.66, -0.45), (0, 0.66, -0.1)), "chest": ("hips", (0, 0.66, -0.1), (0, 0.68, 0.4)),
    "head": ("chest", (0, 0.76, 0.45), (0, 0.8, 0.95)), "tail": ("hips", (0, 0.7, -0.55), (0, 0.76, -1.1)),
    **{f"{n}_{s}": (p, (x * 0.2, 0.6, z), (x * 0.2, 0.02, z)) for s, x in (("L", 1), ("R", -1)) for n, p, z in (("foreleg", "chest", 0.32), ("hindleg", "hips", -0.5))},
}


def rig(kind, scale, name="Rig"):
    table = HUMANOID if kind == "humanoid" else QUAD
    arm = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for b, (parent, h, t) in table.items():
        e = arm.edit_bones.new(b)
        e.head, e.tail = CONV @ (Vector(h) * scale), CONV @ (Vector(t) * scale)
        e.roll = 0
        if parent:
            e.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def pose(ob, frame, bones, hip=None):
    """Key a pose. Rotations are degrees about game-space axes, relative to the rest pose."""
    for pb in ob.pose.bones:
        rx, ry, rz = bones.get(pb.name, (0, 0, 0))
        r = Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix()
        c = CONV.to_3x3()
        r = c @ r @ c.inverted()
        rest = pb.bone.matrix_local.to_3x3()
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (rest.inverted() @ r @ rest).to_quaternion()
        pb.keyframe_insert("rotation_quaternion", frame=frame)
    pb = ob.pose.bones["hips"]
    rest = pb.bone.matrix_local.to_3x3()
    pb.location = rest.inverted() @ (CONV.to_3x3() @ Vector(hip or (0, 0, 0)))
    pb.keyframe_insert("location", frame=frame)


def export(path, objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
        for c in o.children_recursive:
            c.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
        export_vertex_color="ACTIVE", export_normals=True, export_texcoords=False, export_tangents=False,
        export_materials="EXPORT", export_animations=False, export_skins=True, export_morph=False, export_cameras=False, export_lights=False,
    )
    _pack_weights(path)


def _pack_weights(path):
    """Stores bone weights as bytes instead of floats: a fifth less to download, with no visible difference."""
    raw = open(path, "rb").read()
    n = struct.unpack_from("<I", raw, 12)[0]
    doc, blob = json.loads(raw[20:20 + n]), raw[28 + n:]
    weights = {p["attributes"]["WEIGHTS_0"] for m in doc.get("meshes", []) for p in m["primitives"] if "WEIGHTS_0" in p["attributes"]}
    if not weights:
        return
    out = bytearray()
    owner = {a["bufferView"]: i for i, a in enumerate(doc["accessors"]) if "bufferView" in a}
    for i, v in enumerate(doc["bufferViews"]):
        data = blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
        a = owner.get(i)
        if a in weights and doc["accessors"][a]["componentType"] == 5126:
            w = np.frombuffer(data, dtype="<f4").reshape(-1, 4)
            q = np.round(w * 255).astype(int)
            q[np.arange(len(q)), q.argmax(1)] += 255 - q.sum(1)  # three expects weights that add up to one
            data = q.astype(np.uint8).tobytes()
            doc["accessors"][a].update(componentType=5121, normalized=True)
        out += b"\0" * (-len(out) % 4)
        v["byteOffset"], v["byteLength"] = len(out), len(data)
        out += data
    out += b"\0" * (-len(out) % 4)
    doc["buffers"][0]["byteLength"] = len(out)
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(out)) + struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(out), 0x004E4942) + out)
