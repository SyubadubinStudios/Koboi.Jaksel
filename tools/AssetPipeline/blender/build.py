"""Build every GLB. Usage: blender --background --python build.py -- <out dir> <part> [filter]
part: anims | enemies | bosses | weapons | kits | all. The filter is a comma-separated list for enemies and bosses. An optional shard "i/n" lets several processes share the work."""
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy  # noqa: E402

from kjlib import Model, export, reset, rig  # noqa: E402
from pbr_bake import RModel, export_pbr  # noqa: E402


def pbr_static(table, path, tex_size=512, ao_samples=10, split_map=None, tex_map=None):
    """Build multi-object static GLB with Subsurf + baked Cycles PBR textures."""
    reset()
    obs = []
    split_map = split_map or {}
    tex_map = tex_map or {}
    for name, fn in table.items():
        t = time.time()
        ts = tex_map.get(name, tex_size)
        m = RModel(name, seed=len(name) * 17 + 3, tex_size=ts, ao_samples=ao_samples)
        fn(m)
        ob = m.finish(split_slots=split_map.get(name, False))
        obs.append(ob)
        meshes = [o for o in ([ob] + list(ob.children_recursive)) if o.type == "MESH"]
        tris = sum(len(p.vertices) - 2 for x in meshes for p in x.data.polygons)
        print(f"KJ-PBR {path.stem}/{name} tris={tris} tex={ts} {time.time() - t:.1f}s", flush=True)
    export_pbr(path, obs)


def pbr_skinned(table, out, folder, only, shard, tex_size=512, ao_samples=10, tex_map=None):
    (out / folder).mkdir(parents=True, exist_ok=True)
    tex_map = tex_map or {}
    for i, (name, (fn, kind, height)) in enumerate(table.items()):
        if (only and name not in only) or i % shard[1] != shard[0]:
            continue
        t = time.time()
        reset()
        scale = height / 1.8 if kind == "humanoid" else height
        ts = tex_map.get(name, tex_size)
        m = RModel(name, seed=len(name) * 31 + 7, size=scale, tex_size=ts, ao_samples=ao_samples)
        with m.at(s=scale):
            fn(m)
        arm = rig(kind, scale)
        ob = m.finish(armature=arm)
        export_pbr(out / folder / f"{name}.glb", [arm])
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        print(f"KJ-PBR {folder}/{name} tris={tris} tex={ts} {time.time() - t:.1f}s", flush=True)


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
        from actors_l1_pbr import ENEMIES_L1_PBR
        from enemies_pbr import ENEMIES_PBR_REST
        all_enemies = {**ENEMIES_L1_PBR, **ENEMIES_PBR_REST}
        pbr_skinned(all_enemies, out, "enemies", only, shard, tex_size=512, ao_samples=10)
    if part in ("bosses", "all"):
        from actors_l1_pbr import BOSSES_L1_PBR
        from bosses_pbr import BOSSES_PBR_REST, HERO_BOSSES
        all_bosses = {**BOSSES_L1_PBR, **BOSSES_PBR_REST}
        tex_map = {k: 1024 for k in HERO_BOSSES}
        pbr_skinned(all_bosses, out, "bosses", only, shard, tex_size=768, ao_samples=10, tex_map=tex_map)
    if part in ("weapons", "all"):
        from weapons_pbr import WEAPONS_PBR
        pbr_static(WEAPONS_PBR, out / "weapons.glb", tex_size=512, ao_samples=10)
    if part in ("items", "weapons", "all"):
        from items_pbr import ITEMS_PBR, ITEM_TEX_TIERS
        pbr_static(ITEMS_PBR, out / "items.glb", tex_size=256, ao_samples=8, tex_map=ITEM_TEX_TIERS)
    if part in ("kits", "all"):
        from kits import NAMES
        from kits_city_interior_pbr import KITS_CITY_INT_PBR
        from kits_l1_pbr import KITS_L1_PBR, SPLIT_SLOTS_L1
        from kits_regions_nature_pbr import KITS_REG_NAT_PBR, SPLIT_SLOTS_REG
        all_kits = {**KITS_L1_PBR, **KITS_CITY_INT_PBR, **KITS_REG_NAT_PBR}
        split_slots = {**SPLIT_SLOTS_L1, **SPLIT_SLOTS_REG}
        HERO_KITS = {
            "tower_a", "tower_b", "ruko", "braga", "bus_tj", "monas", "jpo", "gedung_sate",
            "tugu_jogja", "suro_boyo", "ferris_wheel", "carousel", "ghost_house", "joglo",
            "rumah_bolon", "tongkonan", "candi_bentar", "meru", "phinisi", "mrt_train",
            "store_front", "shipwreck", "crane", "car", "angkot", "truck", "mine_truck", "container",
        }
        MED_KITS = {
            "warung", "stall", "becak", "gerobak_bakso", "billboard", "gapura", "beringin",
            "ondel_statue", "jungle_tree", "palm", "stilt_house", "honai", "bali_wall",
            "bali_statue", "fort_wall", "drill_rig", "conveyor", "reactor", "radar", "cashier",
            "freezer", "shelf", "vending", "escalator", "office_desk", "server_rack",
            "holo_panel", "tomb", "gamelan", "gunungan", "boat", "jukung", "tree", "mannequin_stand",
        }
        reset()
        obs = []
        for name in NAMES:
            t = time.time()
            ts = 512 if name in HERO_KITS else (384 if name in MED_KITS else 256)
            m = RModel(name, seed=len(name) * 17 + 3, tex_size=ts, ao_samples=8)
            all_kits[name](m)
            ob = m.finish(split_slots=split_slots.get(name, False))
            obs.append(ob)
            meshes = [o for o in ([ob] + list(ob.children_recursive)) if o.type == "MESH"]
            tris = sum(len(p.vertices) - 2 for x in meshes for p in x.data.polygons)
            print(f"KJ-PBR kits/{name} tris={tris} tex={ts} {time.time() - t:.1f}s", flush=True)
        export_pbr(out / "kits.glb", obs, jpeg_quality=86)


main()
