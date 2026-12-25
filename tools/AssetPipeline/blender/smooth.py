"""Turns overlapping primitives into one smooth skin.

Body parts of the same colour that touch (chest, shoulder and sleeve, for example) are united as a signed distance field.
Blender's SDF nodes round the creases, the result is reduced to a triangle budget, and bone weights and normals are copied
from the detailed surfaces, so the light mesh still shades like the heavy one.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

GROUP = "KJ Fuse"


def _nodes(voxel, fillet, relax):
    g = bpy.data.node_groups.get(GROUP)
    if not g:
        g = bpy.data.node_groups.new(GROUP, "GeometryNodeTree")
        for way in ("INPUT", "OUTPUT"):
            g.interface.new_socket("Geometry", in_out=way, socket_type="NodeSocketGeometry")
        # The first pass removes the surfaces inside the union, the second rounds what is left.
        chain = ["NodeGroupInput", "GeometryNodeMeshToSDFGrid", "GeometryNodeGridToMesh", "GeometryNodeMeshToSDFGrid",
                 "GeometryNodeSDFGridFillet", "GeometryNodeSDFGridMeanCurvature", "GeometryNodeGridToMesh", "NodeGroupOutput"]
        nodes = [g.nodes.new(t) for t in chain]
        for x, y in zip(nodes, nodes[1:]):
            g.links.new(x.outputs[0], y.inputs[0])
    for n in g.nodes:
        for key, value in (("Voxel Size", voxel), ("Threshold", 0.0), ("Iterations", fillet if n.bl_idname == "GeometryNodeSDFGridFillet" else relax)):
            if key in n.inputs:
                n.inputs[key].default_value = value
    return g


def _remesh(verts, faces, voxel, fillet, relax):
    me = bpy.data.meshes.new("fuse")
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new("fuse", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new("Fuse", "NODES").node_group = _nodes(voxel, fillet, relax)
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return out


def _decimate(me, target):
    if len(me.loop_triangles) == 0:
        me.calc_loop_triangles()
    ratio = target / max(1, len(me.loop_triangles))
    if ratio >= 1:
        return me
    ob = bpy.data.objects.new("fuse", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new("Decimate", "DECIMATE").ratio = ratio
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return out


def _folds(co, no, joints, amount):
    """Cloth creases: ripples across the limb, strongest around elbows, knees and the waist."""
    out = co.copy()
    for k in range(len(co)):
        p = Vector(co[k])
        w = 0.0
        for j, r in joints:
            w = max(w, 1 - (p - j).length / r)
        q = Vector((p.x * 7, p.y * 21, p.z * 7))
        n = noise.noise(q + Vector((noise.noise(p * 9) * 1.6, 0, 0)))
        ridge = 1 - abs(n) * 2.4
        out[k] += no[k] * amount * (0.25 + 0.75 * max(0.0, w)) * ridge
    return out


def fuse(verts, tris, weights, *, detail=1.0, folds=0.0, joints=(), size=1.0):
    """Returns (coordinates, triangles, normals, weights) of the united surface. `weights` is an array of verts x bones."""
    co = np.asarray(verts, dtype=float)
    ext = float((co.max(0) - co.min(0)).max())
    voxel = max(0.0038 * size, min(0.011 * size, ext / 105)) / math.sqrt(detail)
    hi = _remesh([tuple(v) for v in co], tris, voxel, max(2, round(0.016 * size / voxel)), 3)
    n = len(hi.vertices)
    if n < 8:
        return None
    hc, hn = np.empty(n * 3), np.empty(n * 3)
    hi.vertices.foreach_get("co", hc)
    hi.vertices.foreach_get("normal", hn)
    hc, hn = hc.reshape(-1, 3), hn.reshape(-1, 3)
    if folds:
        hc = _folds(hc, hn, joints, folds * size)
        hi.vertices.foreach_set("co", hc.ravel())
        hi.update()
        hi.vertices.foreach_get("normal", hn := np.empty(n * 3))
        hn = hn.reshape(-1, 3)
    area = sum(p.area for p in hi.polygons) / (size * size)
    lo = _decimate(hi, int(max(120, (140 + 1500 * area ** 0.75) * detail)))
    bm = bmesh.new()
    bm.from_mesh(lo)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bpy.data.meshes.remove(lo)
    bm.verts.index_update()
    out = np.array([v.co[:] for v in bm.verts])
    faces = [tuple(v.index for v in f.verts) for f in bm.faces]
    edges = np.array([(e.verts[0].index, e.verts[1].index) for e in bm.edges])
    bm.free()

    tree = KDTree(n)
    for k in range(n):
        tree.insert(hc[k], k)
    tree.balance()
    normals = np.empty_like(out)
    for k, p in enumerate(out):
        s = np.zeros(3)
        for _, j, d in tree.find_n(p, 5):
            s += hn[j] / (d + voxel * 0.3)
        normals[k] = s / (np.linalg.norm(s) or 1)

    w = np.zeros((len(out), weights.shape[1]))
    source = BVHTree.FromPolygons([tuple(v) for v in co], tris)
    for k, p in enumerate(out):
        hit = source.find_nearest(p)
        t = tris[hit[2]]
        d = [1 / ((Vector(co[j]) - hit[0]).length + 1e-5) for j in t]
        w[k] = sum(weights[j] * x for j, x in zip(t, d)) / sum(d)
    deg = np.bincount(edges.ravel(), minlength=len(out)).clip(1)[:, None]
    for _ in range(5):
        s = np.zeros_like(w)
        np.add.at(s, edges[:, 0], w[edges[:, 1]])
        np.add.at(s, edges[:, 1], w[edges[:, 0]])
        w = w * 0.5 + s / deg * 0.5
    if w.shape[1] > 4:
        w[w < np.sort(w, axis=1)[:, -4][:, None]] = 0
    w[w < 0.02] = 0
    w /= w.sum(1, keepdims=True).clip(1e-6)
    return out, faces, normals, w


def corner_normals(me, angle=40.0):
    """Area-weighted normals that stay crisp across edges sharper than `angle`, so bevelled boxes keep flat faces."""
    limit = math.cos(math.radians(angle))
    fn = np.empty(len(me.polygons) * 3)
    fa = np.empty(len(me.polygons))
    lv = np.empty(len(me.loops), dtype=int)
    me.polygons.foreach_get("normal", fn)
    me.polygons.foreach_get("area", fa)
    me.loops.foreach_get("vertex_index", lv)
    fn = fn.reshape(-1, 3)
    around = [[] for _ in me.vertices]
    for p in me.polygons:
        for v in p.vertices:
            around[v].append(p.index)
    out = np.empty((len(lv), 3))
    for p in me.polygons:
        a = fn[p.index]
        for li in p.loop_indices:
            if not p.use_smooth:
                out[li] = a
                continue
            near = np.array(around[lv[li]])
            keep = near[fn[near] @ a >= limit]
            s = (fn[keep] * fa[keep][:, None]).sum(0)
            k = np.linalg.norm(s)
            out[li] = s / k if k > 1e-9 else a
    return out
