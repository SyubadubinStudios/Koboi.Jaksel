"""Build every GLB. Usage: blender --background --python build.py -- <out dir> <part> [filter]
part: anims | enemies | bosses | weapons | kits | all. The filter is a comma-separated list for enemies and bosses. An optional shard "i/n" lets several processes share the work."""
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy  # noqa: E402

from kjlib import Model, export, reset, rig  # noqa: E402


def skinned(table, out, folder, only, shard):
    (out / folder).mkdir(parents=True, exist_ok=True)
    for i, (name, (fn, kind, height)) in enumerate(table.items()):
        if (only and name not in only) or i % shard[1] != shard[0]:
            continue
        t = time.time()
        reset()
        scale = height / 1.8 if kind == "humanoid" else height
        m = Model(name, seed=len(name) * 31 + 7, size=scale, fine=True, fused=True)
        with m.at(s=scale):
            fn(m)
        arm = rig(kind, scale)
        ob = m.finish(arm)
        export(out / folder / f"{name}.glb", [arm])
        print(f"KJ {folder}/{name} tris={sum(len(p.vertices) - 2 for p in ob.data.polygons)} {time.time() - t:.1f}s", flush=True)


def static(table, path, ground=True, fine=False, size=1.0):
    """All small models share one file, so they are always built together."""
    reset()
    obs = []
    for name, fn in table.items():
        m = Model(name, seed=len(name) * 17 + 3, fine=fine, fused=fine, size=size)
        fn(m)
        obs.append(m.finish(ground=ground))
        print(f"KJ {path.stem}/{name} tris={sum(len(p.vertices) - 2 for p in obs[-1].data.polygons)}", flush=True)
    export(path, obs)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    out, part = pathlib.Path(a[0]).resolve(), a[1]
    only, shard = None, (0, 1)
    for x in a[2:]:
        if "/" in x:
            shard = tuple(int(v) for v in x.split("/"))
        else:
            only = set(x.split(","))
    out.mkdir(parents=True, exist_ok=True)
    if part in ("anims", "all"):
        import anims
        anims.build(out)
    if part in ("enemies", "all"):
        from enemies import ENEMIES
        skinned(ENEMIES, out, "enemies", only, shard)
    if part in ("bosses", "all"):
        from bosses import BOSSES
        skinned(BOSSES, out, "bosses", only, shard)
    if part in ("weapons", "all"):
        from weapons import ITEMS, WEAPONS
        static(WEAPONS, out / "weapons.glb", ground=False, fine=True, size=0.3)
        static(ITEMS, out / "items.glb", ground=False, fine=True)
    if part in ("kits", "all"):
        from kits import KITS
        static(KITS, out / "kits.glb")


main()
