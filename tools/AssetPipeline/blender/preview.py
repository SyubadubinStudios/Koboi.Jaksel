"""Contact sheet of GLB files: blender -b --python preview.py -- out.png cols file.glb[#object] ..."""
import math
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
out, cols, files = a[0], int(a[1]), a[2:]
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
        names = only.split("+")
        for o in meshes:
            o.hide_render = o.name not in names
        meshes = [o for o in meshes if o.name in names]
        cells += [([o], o) for o in meshes]
    elif len(meshes) > 1 and not any(o.type == "ARMATURE" for o in new):
        cells += [([o], o) for o in meshes]
    else:
        cells.append((meshes, next((o for o in new if o.parent is None and o.type != "MESH"), meshes[0])))
bpy.context.view_layer.update()
for i, (ms, root) in enumerate(cells):
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    lo = Vector([min(p[k] for p in pts) for k in range(3)]); hi = Vector([max(p[k] for p in pts) for k in range(3)])
    s = 1.75 / max(hi - lo)
    root.scale = [v * s for v in root.scale]
    c = (lo + hi) / 2 * s
    root.location = Vector(((i % cols) * 2, 0, -(i // cols) * 2)) - c + root.location * s
rows = math.ceil(len(cells) / cols)
for name in ("body", "metal", "glow", "window"):
    for m in bpy.data.materials:
        if m.name.startswith(name):
            p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            vc = m.node_tree.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "Color"
            m.node_tree.links.new(vc.outputs["Color"], p.inputs["Emission Color" if name == "glow" else "Base Color"])
            if name == "glow":
                p.inputs["Emission Strength"].default_value = 2.5
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = max(cols, rows) * 2
yaw = math.radians(28)
c = Vector((cols - 1, 0, -(rows - 1)))
for ms, root in cells:
    root.rotation_mode = "XYZ"
    root.rotation_euler.z += yaw
cam.location = c + Vector((0, -30, 7)); cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
for loc, e, col in (((-8, -14, 14), 900, (1, .93, .85)), ((16, -10, 4), 500, (.7, .8, 1)), ((4, 12, 10), 900, (1, .7, .9))):
    l = bpy.data.objects.new("L", bpy.data.lights.new("L", "SUN")); sc.collection.objects.link(l)
    l.data.energy = e / 300; l.data.color = col; l.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.12, .13, .2, 1)
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "VERTEX"; sh.show_cavity = True; sh.show_shadows = True
sc.render.resolution_x, sc.render.resolution_y = 320 * cols, 320 * rows
sc.view_settings.view_transform = "Standard"
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
