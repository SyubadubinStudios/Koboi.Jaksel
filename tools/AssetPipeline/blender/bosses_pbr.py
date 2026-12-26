"""All 31 remaining realistic PBR bosses (Subsurf + Cycles PBR baked).

Combined with boss_raja_macet in actors_l1_pbr.py, this completes all 32 bosses in the game.
All silhouettes, heights & bone placements align with bosses.json weak points.
"""
import math

from bodies_pbr import (
    BRASS, CARBON, CHROME, GLASS_DARK, GOLD, GUNMETAL, HAIR_BLK, HAIR_GRY, IVORY,
    LEATHER_BLK, RUBBER_BLK, SIDES, SKIN_FAIR, SKIN_ID, STEEL, arm_pts, limb_weights,
    oval_ring, realistic_golem, realistic_head, realistic_human, realistic_quad,
    realistic_robe_spirit, realistic_robot, realistic_roots,
)
from enemies_pbr import (
    BATIK_GRN, BARK_DARK, ICE_CRYSTAL, KERIS_PTS, LACQUER_RED, MUD_DARK, MUD_WET,
    WOOD_DARK, WOOD_TEAK, begu, croc, entity, mask, mud, ondel, pirate, pocong,
    water_spirit, wayang, wood_statue,
)
from pbr_bake import TAU


def _gunungan(m, base_mat=WOOD_DARK, gold_mat=GOLD, accent_mat=LACQUER_RED):
    """Monumental carved Javanese Gunungan (Kayon / Tree of Life) shadow-puppet mandala."""
    o = [
        (-0.50, 0), (-0.30, 0.06), (0.30, 0.06), (0.50, 0), (0.56, 0.40),
        (0.44, 0.90), (0.20, 1.40), (0, 1.90), (-0.20, 1.40), (-0.44, 0.90), (-0.56, 0.40),
    ]
    m.profile(o, 0.048, base_mat, bevel=0.008, segs=2)
    m.profile([(x * 0.86, 0.10 + y * 0.88) for x, y in o], 0.064, gold_mat, bevel=0.006, segs=2)
    m.profile([(x * 0.74, 0.16 + y * 0.80) for x, y in o], 0.078, base_mat, bevel=0.005, segs=2)
    m.tube([(0, 0.15, 0.048), (0, 1.62, 0.048)], [0.048, 0.010], gold_mat, seg=8)
    for i in range(6):
        for x in (1, -1):
            w = 0.36 - i * 0.05
            m.tube([(0, 0.40 + i * 0.20, 0.048), (x * w * 0.6, 0.50 + i * 0.20, 0.054), (x * w, 0.44 + i * 0.20, 0.048)], [0.020, 0.016, 0.004], gold_mat, seg=6)
            m.sphere(x * w * 0.8, 0.56 + i * 0.20, 0.050, 0.034, accent_mat, s=(1, 1, 0.5), seg=10, rings=7)
    m.box(0, 0.20, 0.050, 0.24, 0.18, 0.038, accent_mat, bevel=0.010, segs=2)


# ---------------------------------------------------------------- Chapter 1-3 Bosses
def diskonator(m):
    """Diskonator 99% — Colossal magenta & gold retail mega-robot with 99% chest plaque & shopping-bag pauldrons."""
    mag = ("car_paint", "#c8285e", {"rough": 0.24, "scale": 3.5})
    yel = ("paint", "#e2b824", {"rough": 0.28, "scale": 3.5})
    realistic_robot(m, mag, yel, GUNMETAL, ("glow", "#ffffff", {"emit": 2.8}), bulk=1.48, headkind="cube", hands="claw")
    with m.on("chest"):
        m.box(0, 1.36, 0.24, 0.50, 0.30, 0.052, yel, bevel=0.024, segs=3, rz=-6)
        red = ("paint", "#b81424", {"rough": 0.32})
        for x in (1, -1):
            m.ring(x * 0.10, 1.38, 0.27, 0.044, 0.016, red, rx=90, seg=18, tube=8)
        m.box(0, 1.36, 0.27, 0.028, 0.24, 0.020, red, bevel=0.004, segs=2, rz=-32)
        for i in range(7):
            m.profile([(-0.048, 0), (0.048, 0), (0.048, -0.12), (0, -0.16), (-0.048, -0.12)], 0.014, ("paper", "#f0ece4") if i % 2 else yel, bevel=0.003, segs=2, x=-0.33 + i * 0.11, y=1.18, z=0.22, rz=(i - 3) * 6)
    with m.on("head"):
        m.profile([(-0.20, 1.76), (0.20, 1.76), (0.14, 1.98), (0, 1.84), (-0.14, 1.98)], 0.056, GOLD, bevel=0.010, segs=2)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.box(x * 0.42, 1.48, 0, 0.24, 0.26, 0.24, ("paper", "#e6e0ec"), bevel=0.022, segs=2)
            m.tube([(x * 0.37, 1.61, 0), (x * 0.42, 1.72, 0), (x * 0.47, 1.61, 0)], 0.012, ("cloth", "#b81424"), seg=8)


def kasir(m):
    """Mbak Kasir 404 — Spectral minimarket cashier fused with stainless POS register, endless receipt tape & laser scanners."""
    red_u = ("cloth", "#a61e2e", {"rough": 0.84, "scale": 5.0})
    red_d = ("cloth", "#74121e", {"rough": 0.88, "scale": 5.0})
    realistic_robe_spirit(m, red_u, red_d, ("skin", "#c8b2a2", {"scale": 6.0}), HAIR_BLK, ("glow", "#46dcff", {"emit": 2.8}), tatters=12)
    with m.on("chest"):
        m.box(0, 1.30, 0.138, 0.20, 0.29, 0.028, ("cloth", "#d4a624"), bevel=0.008, segs=2)
        m.box(0.048, 1.40, 0.158, 0.078, 0.038, 0.010, ("plastic", "#e8ecee"), bevel=0.003, segs=2)
    with m.on("head"):
        m.lathe([(0.102, 1.73), (0.105, 1.78), (0.068, 1.82)], red_u, seg=20)
        m.box(0, 1.745, 0.105, 0.16, 0.014, 0.105, red_d, bevel=0.005, segs=2)
        m.tube([(0.095, 1.67, 0), (0.098, 1.61, 0.06), (0.04, 1.59, 0.11)], 0.007, GUNMETAL, seg=8)
    with m.on("hips"):
        # Stainless & beige POS cash register desk fused at waist + glowing emerald readout + curling receipt ribbon
        m.box(0, 0.86, 0.26, 0.56, 0.25, 0.34, ("plastic", "#d8dce0", {"rough": 0.36}), bevel=0.026, segs=3)
        m.box(0, 1.02, 0.20, 0.40, 0.18, 0.048, GUNMETAL, bevel=0.010, segs=2, rx=-14)
        m.box(0, 1.03, 0.228, 0.34, 0.12, 0.016, ("glow", "#4ef5a4", {"emit": 2.4}), bevel=0.004, segs=2, rx=-14)
        m.box(0, 0.76, 0.44, 0.50, 0.068, 0.045, STEEL, bevel=0.008, segs=2)
        m.tube([(0.20, 1.00, 0.36), (0.24, 0.88, 0.52), (0.18, 0.58, 0.54), (0.26, 0.28, 0.44), (0.12, 0.06, 0.50), (-0.20, -0.04, 0.40)], [0.048] * 6, ("paper", "#f0eee4"), seg=8, steps=3, squash=(1.6, 0.16))
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            m.box(x * 0.32, 0.72, 0.12, 0.075, 0.19, 0.095, GUNMETAL, bevel=0.016, segs=2)
            m.box(x * 0.32, 0.62, 0.16, 0.065, 0.028, 0.045, ("glow", "#ff2644", {"emit": 2.8}), bevel=0.004, segs=2)


def komidi(m):
    """Raja Komidi Putar — Haunted carousel giant with 6 sculpted miniature horses, striped canopy & ringmaster clown head."""
    stripe_r = ("cloth", "#b82c4c", {"rough": 0.82, "scale": 5.0})
    stripe_w = ("cloth", "#e4d8c0", {"rough": 0.84, "scale": 5.0})
    horse_w = ("porcelain", "#e6e0e8", {"scale": 6.0})
    horse_p = ("porcelain", "#684498", {"scale": 6.0})
    with m.on("hips"):
        m.lathe([(0.50, 0.16), (0.53, 0.23), (0.50, 0.30)], GOLD, seg=30)
        m.cyl(0, 0.28, 0, 0.13, 0.72, stripe_w, seg=20, bevel=0.010)
        for i in range(6):
            a = i / 6 * TAU
            cx, cz = math.cos(a) * 0.39, math.sin(a) * 0.39
            m.cyl(cx, 0.28, cz, 0.012, 0.75, BRASS, seg=10)
            hm = horse_w if i % 2 else horse_p
            with m.at(cx, 0.55 + 0.07 * (i % 2), cz, ry=-math.degrees(a), s=0.24):
                m.tube([(0, 0, -0.35), (0, 0.05, 0), (0, 0.05, 0.30), (0, 0.40, 0.52)], [0.16, 0.20, 0.19, 0.11], hm, seg=14, steps=2)
                m.sphere(0, 0.48, 0.66, 0.13, hm, s=(0.8, 0.8, 1.55), seg=14, rings=10)
                m.sphere(0.08, 0.53, 0.68, 0.036, ("glow", "#ff2b2b", {"emit": 2.8}), seg=10, rings=8)
                for lx, lz in ((0.10, -0.25), (-0.10, -0.25), (0.10, 0.25), (-0.10, 0.25)):
                    m.tube([(lx, 0, lz), (lx, -0.35, lz + 0.10)], [0.058, 0.032], GOLD, seg=8)
    with m.on("spine"):
        for i in range(16):
            a0, a1 = i / 16 * TAU, (i + 1) / 16 * TAU
            am = (a0 + a1) / 2
            m.tube([(math.cos(am) * 0.48, 1.00, math.sin(am) * 0.48), (0, 1.28, 0)], [0.098, 0.032], stripe_r if i % 2 else stripe_w, seg=8)
            m.sphere(math.cos(a0) * 0.54, 0.99, math.sin(a0) * 0.54, 0.025, ("glow", "#fff098", {"emit": 2.4}) if i % 2 else ("glow", "#4ee0ff", {"emit": 2.4}), seg=10, rings=7)
    with m.on("chest"):
        m.sphere(0, 1.36, 0, 0.22, stripe_r, s=(1.2, 0.82, 0.92), seg=20, rings=14)
        for i in range(12):
            a = i / 12 * TAU
            m.sphere(math.cos(a) * 0.15, 1.50, math.sin(a) * 0.13, 0.048, stripe_w, s=(1, 0.45, 1), seg=10, rings=7)
    realistic_head(m, skin=("cloth", "#d6d0c6"), hair=("hair", "#9c321a"), hairstyle="clown_curly", clown_makeup=True, glow_eyes=("glow", "#ffc632", {"emit": 2.8}), y=1.67, scale=1.22)
    with m.on("head"):
        m.lathe([(0.165, 1.80), (0.185, 1.815), (0.125, 1.825), (0.128, 2.00), (0.145, 2.01)], ("cloth", "#6e162e", {"rough": 0.86}), seg=24)
        m.ring(0, 1.835, 0, 0.128, 0.014, GOLD, seg=24, tube=8)
    for s, x in SIDES:
        p = arm_pts(x, 1.15)
        ws = limb_weights(len(p), f"upperarm_{s}", f"forearm_{s}")
        m.tube(p, [0.075, 0.070, 0.062, 0.062, 0.060, 0.054], stripe_w, seg=14, steps=2, bones=ws, wrinkle=0.005)
        with m.on(f"upperarm_{s}"):
            m.sphere(x * 0.25, 1.45, 0, 0.108, GOLD, seg=16, rings=12)
        with m.on(f"forearm_{s}"):
            m.sphere(p[-1][0], 0.86, 0.04, 0.088, ("cloth", "#eae6dc"), seg=16, rings=12)
            for k in range(3):
                m.sphere(p[-1][0] + (k - 1) * 0.048, 0.77, 0.07, 0.034, ("cloth", "#eae6dc"), s=(0.8, 1.55, 0.8), seg=10, rings=7)


def pocong_sultan(m):
    """Pocong Sultan — Gilded brocade burial shroud, jeweled gold Sultan crown, royal chains & maroon cape."""
    sultan_silk = ("batik", "#dcd0a8", {"scale": 9.0, "accent": "#d8a832"})
    pocong(m, cloth_mat=sultan_silk, dirt_mat=GOLD, skin_mat=("skin", "#424036", {"scale": 6.0}), eye_glow=("glow", "#ff3428", {"emit": 3.0}), tie_mat=GOLD)
    with m.on("head"):
        m.lathe([(0.155, 1.78), (0.168, 1.84), (0.158, 1.89)], GOLD, seg=24)
        for i in range(8):
            a = i / 8 * TAU
            m.cyl(math.cos(a) * 0.152, 1.87, math.sin(a) * 0.152, 0.028, 0.13, GOLD, r2=0.003, seg=10)
            m.sphere(math.cos(a) * 0.168, 1.84, math.sin(a) * 0.168, 0.017, ("glow", "#ff2652", {"emit": 2.6}) if i % 2 else ("glow", "#46dcff", {"emit": 2.6}), seg=10, rings=7)
    with m.on("chest"):
        for r, y in ((0.20, 1.42), (0.23, 1.34)):
            m.ring(0, y, 0.05, r, 0.022, GOLD, rx=22, seg=28, tube=10)
        m.cyl(0, 1.16, 0.23, 0.074, 0.026, GOLD, rx=84, seg=22, bevel=0.005)
        m.sphere(0, 1.165, 0.260, 0.034, ("glow", "#ff2652", {"emit": 2.8}), s=(1, 1, 0.5), seg=14, rings=10)
        m.profile([(-0.34, 1.46), (0.34, 1.46), (0.46, 0.10), (0.20, 0.20), (0, 0.06), (-0.20, 0.20), (-0.46, 0.10)], 0.028, ("cloth", "#6e163a", {"rough": 0.84}), bevel=0.008, segs=2, z=-0.24)


def ondel_titan(m):
    """Ondel-Ondel Titan — Colossal ancient Betawi guardian with glowing amber mask fissures & gilded shoulder pauldrons."""
    ondel(m, LACQUER_RED, BATIK_GRN, GOLD)
    with m.on("head"):
        gl = ("glow", "#ffb52a", {"emit": 3.0})
        for crack in (
            ((0.03, 1.835, 0.140), (-0.012, 1.80, 0.156), (0.014, 1.765, 0.162), (-0.006, 1.735, 0.168)),
            ((0.17, 1.70, 0.095), (0.135, 1.672, 0.125), (0.145, 1.635, 0.120), (0.115, 1.60, 0.130)),
        ):
            m.tube(crack, [0.003, 0.008, 0.008, 0.002], gl, seg=6)
    with m.on("chest"):
        for x in (1, -1):
            m.sphere(x * 0.30, 1.475, 0, 0.155, GOLD, s=(1.05, 0.52, 1.05), seg=20, rings=12, rz=-20 * x)
            m.ring(x * 0.30, 1.462, 0, 0.156, 0.016, LACQUER_RED, seg=22, tube=8, rz=-20 * x)
            for i in range(9):
                a = math.radians(-80 + i * 20)
                px, pz = x * (0.30 + 0.15 * math.cos(a)), 0.152 * math.sin(a)
                m.tube([(px, 1.462 - 0.055 * math.cos(a), pz), (px + x * 0.012, 1.35 - 0.055 * math.cos(a), pz * 1.08)], [0.012, 0.018], LACQUER_RED, seg=8)
    with m.on("hips"):
        cols = (GOLD, LACQUER_RED, ("batik", "#266898", {"scale": 10.0, "accent": "#e0b034"}))
        for i in range(14):
            a = i / 14 * TAU
            m.box(math.cos(a) * 0.36, 0.72, math.sin(a) * 0.32, 0.10, 0.26, 0.018, cols[i % 3], bevel=0.004, segs=2, ry=-math.degrees(a) + 90)


def becek(m):
    """Raja Becek — Colossal Jakarta flood-mud titan with straw pith hat, lit kretek cigar & trophy sandal necklace."""
    mud(m, MUD_WET, MUD_DARK, ("glow", "#b8ff4a", {"emit": 2.8}))
    with m.on("head"):
        m.lathe([(0.26, 1.72), (0.25, 1.735), (0.17, 1.75), (0.15, 1.90), (0.08, 1.92)], ("cloth", "#b28d48", {"rough": 0.90}), seg=24)
        m.tube([(0.05, 1.53, 0.23), (0.12, 1.53, 0.34)], [0.020, 0.024], WOOD_DARK, seg=10)
        m.sphere(0.125, 1.53, 0.35, 0.020, ("glow", "#ff7222", {"emit": 3.0}), seg=10, rings=7)
    with m.on("chest"):
        sandals = (("rubber", "#2876c4"), ("rubber", "#b8283e"), ("rubber", "#d4a41c"), ("rubber", "#288a56"))
        for i in range(8):
            m.box(-0.28 + i * 0.08, 1.42 - 0.04 * abs(i - 3.5), 0.26 - 0.02 * abs(i - 3.5), 0.075, 0.028, 0.16, sandals[i % 4], bevel=0.010, segs=2, rz=(i - 3.5) * 14, rx=70)
    with m.on("hips"):
        for i in range(12):
            a = i / 12 * TAU
            m.rock(math.cos(a) * 0.46, 0.08, math.sin(a) * 0.46, 0.12, MUD_DARK, disp=0.22)


def kepsek(m):
    """Kepala Sekolah Hantu — Spectral civil-servant principal in khaki uniform, black peci, gold glasses, pointer & ledger."""
    khaki = ("cloth", "#a89268", {"rough": 0.86, "scale": 5.5})
    khaki_d = ("cloth", "#7c6a48", {"rough": 0.88, "scale": 5.5})
    realistic_robe_spirit(m, khaki, khaki_d, ("skin", "#98a290", {"scale": 6.0}), HAIR_GRY, ("glow", "#ffb52a", {"emit": 2.8}), tatters=10, longhair=False)
    with m.on("head"):
        m.lathe([(0.095, 1.72), (0.098, 1.81), (0.085, 1.825), (0.01, 1.828)], ("cloth", "#141418", {"rough": 0.94}), seg=24, squash=1.16)
        for x in (1, -1):
            m.ring(x * 0.036, 1.675, 0.092, 0.024, 0.005, GOLD, rx=90, seg=18, tube=6)
        m.tube([(-0.045, 1.622, 0.095), (0, 1.630, 0.106), (0.045, 1.622, 0.095)], [0.008, 0.016, 0.008], ("hair", "#d4d8d0"), seg=8)
    with m.on("chest"):
        for x in (1, -1):
            m.box(x * 0.11, 1.34, 0.136, 0.095, 0.088, 0.014, khaki_d, bevel=0.004, segs=2)
        for i, c in enumerate(("#b82028", "#d8a820", "#286cb8")):
            m.box(-0.11, 1.42 + i * 0.022, 0.132, 0.088, 0.014, 0.010, ("cloth", c), bevel=0.002, segs=2)
    with m.on("forearm_R"):
        m.tube([(-0.32, 0.85, 0.05), (-0.36, 0.08, 0.12)], [0.018, 0.012], WOOD_TEAK, seg=10)
    with m.on("forearm_L"):
        m.box(0.34, 0.74, 0.12, 0.25, 0.34, 0.048, ("leather", "#6c1c28"), bevel=0.012, segs=2, ry=20)


def wayang_boss(m):
    """Dalang Bayangan — Colossal obsidian & gold Wayang shadow lord backed by a carved Gunungan Tree of Life."""
    wayang(m, ("leather", "#141016", {"scale": 5.0}), GOLD, ("paint", "#5a1430"), ("glow", "#ff4a2a", {"emit": 3.0}))
    with m.on("chest"), m.at(0, 0.48, -0.09, s=(0.95, 0.88, 1.0)):
        _gunungan(m, ("leather", "#1a1014"), GOLD, ("glow", "#ff6828", {"emit": 2.2}))


# ---------------------------------------------------------------- Chapter 4-6 Bosses
def begu_boss(m):
    """Begu Ganjang Agung — Towering gaunt Sumatran folklore giant with branch crown & creeping roots."""
    begu(m, ("skin", "#3c423a", {"scale": 5.0}), ("cloth", "#1c201a", {"rough": 0.94}), ("glow", "#ffc632", {"emit": 3.0}))
    with m.on("head"):
        for i in range(9):
            a = math.radians(-80 + i * 20)
            m.tube([(math.sin(a) * 0.07, 1.80, -0.02), (math.sin(a) * 0.17, 1.92, -0.04), (math.sin(a) * 0.23, 2.12 + 0.05 * (i % 2), 0)], [0.022, 0.014, 0.003], BARK_DARK, seg=8)
    for s, x in SIDES:
        with m.on(f"shin_{s}"):
            for i in range(6):
                a = i / 6 * TAU
                m.tube([(x * 0.09, 0.20, 0), (x * 0.09 + math.cos(a) * 0.10, 0.06, math.sin(a) * 0.10), (x * 0.09 + math.cos(a) * 0.22, 0, math.sin(a) * 0.22)], [0.028, 0.022, 0.004], BARK_DARK, seg=8)
        with m.on(f"upperarm_{s}"):
            for i in range(4):
                m.tube([(x * 0.16, 1.44 - i * 0.05, 0), (x * 0.24, 1.34 - i * 0.06, -0.05), (x * 0.20, 1.10 - i * 0.05, -0.03)], [0.018, 0.016, 0.004], ("foliage", "#465836"), seg=8)


def naga(m, scale_mat=("scales", "#1c6c6c", {"scale": 3.5}), belly_mat=("scales", "#d8ba88", {"scale": 4.5}), fin_mat=("cloth", "#cc6a32", {"rough": 0.55}), glow_mat=None, crown_mat=GOLD):
    """Naga Danau Toba — Majestic coiling scaly Indonesian dragon serpent with golden horns, whiskers & crown."""
    gl = glow_mat or ("glow", "#ffe14a", {"emit": 2.8})
    pts = [(0.35, -0.15, -0.55), (0.10, 0.10, -0.35), (-0.18, 0.42, -0.10), (-0.06, 0.78, 0.06), (0.05, 1.06, 0.03), (0.02, 1.32, -0.03), (0, 1.50, -0.02), (0, 1.64, 0.04)]
    bones = [{"root": 1}, {"root": 1}, {"hips": 1}, {"hips": 1}, {"spine": 1}, {"chest": 1}, {"chest": 0.7, "head": 0.3}, {"head": 1}]
    m.tube(pts, [0.12, 0.20, 0.23, 0.22, 0.20, 0.18, 0.14, 0.12], scale_mat, seg=20, steps=3, bones=bones, subsurf=1)
    for i, (b, p) in enumerate((("hips", pts[3]), ("spine", pts[4]), ("chest", pts[5]), ("chest", pts[6]))):
        with m.on(b):
            for k in range(3):
                m.sphere(p[0], p[1] - 0.12 + k * 0.09, p[2] + 0.13 - i * 0.008, 0.115 - i * 0.012, belly_mat, s=(1.1, 0.42, 0.7), seg=14, rings=8)
            m.profile([(-0.14, 0), (0.12, 0), (0.0, 0.24)], 0.022, fin_mat, bevel=0.006, segs=2, x=p[0], y=p[1] - 0.05, z=p[2] - 0.22, ry=90)
    with m.on("head"):
        m.sphere(0, 1.68, 0.06, 0.15, scale_mat, s=(1.0, 0.82, 1.06), seg=20, rings=14)
        m.box(0, 1.66, 0.25, 0.17, 0.092, 0.28, scale_mat, bevel=0.036, segs=3)
        m.box(0, 1.575, 0.21, 0.15, 0.042, 0.26, belly_mat, bevel=0.014, segs=2, rx=12)
        for x in (1, -1):
            m.sphere(x * 0.08, 1.735, 0.17, 0.032, gl, s=(1.2, 0.8, 1.0), seg=12, rings=8)
            m.tube([(x * 0.07, 1.78, 0.02), (x * 0.13, 1.92, -0.08), (x * 0.10, 2.08, -0.06)], [0.032, 0.024, 0.004], IVORY, seg=10, steps=2)
            m.tube([(x * 0.06, 1.66, 0.38), (x * 0.22, 1.60, 0.44), (x * 0.32, 1.40, 0.36)], [0.014, 0.010, 0.003], crown_mat, seg=8, steps=2)
            for i in range(5):
                m.cyl(x * 0.07, 1.63, 0.20 + i * 0.045, 0.011, 0.048, IVORY, r2=0.002, rx=180, seg=8)
            for i in range(4):
                m.tube([(x * 0.12, 1.70 - i * 0.03, 0), (x * 0.24, 1.76 - i * 0.07, -0.08), (x * 0.32, 1.70 - i * 0.10, -0.14)], [0.028, 0.022, 0.003], fin_mat, seg=8)
        for i in range(5):
            m.cyl((i - 2) * 0.045, 1.78, 0.04, 0.022, 0.10 + 0.05 * (2 - abs(i - 2)), crown_mat, r2=0.003, seg=10)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.tube([(x * 0.13, 1.36, 0), (x * 0.26, 1.24, 0.02)], [0.078, 0.058], scale_mat, seg=14)
        with m.on(f"forearm_{s}"):
            for i in range(5):
                m.tube([(x * 0.25, 1.24, 0.02), (x * (0.36 + i * 0.03), 1.20 - i * 0.08, 0.02), (x * (0.48 - i * 0.02), 1.14 - i * 0.14, 0.05)], [0.048, 0.034, 0.004], fin_mat, seg=8, steps=2)


def datuk(m):
    """Datuk Harimau — Mythic Sumatran guardian tiger (QUAD rig) with ethereal cream-and-cyan spirit mane."""
    coat = ("fur", "#cc6b20", {"scale": 4.0, "stripes": True, "stripe_scale": 2.4, "accent": "#140e0c"})
    belly = ("fur", "#e4d8c0", {"scale": 5.0})
    gl = ("glow", "#4ef5d0", {"emit": 2.6})
    realistic_quad(m, coat, ("fur", "#1c1214"), belly, eye_glow=gl)
    with m.on("chest"):
        for i in range(12):
            a = i / 12 * TAU
            m.tube([(math.cos(a) * 0.17, 0.78 + math.sin(a) * 0.19, 0.46), (math.cos(a) * 0.28, 0.79 + math.sin(a) * 0.30, 0.42), (math.cos(a) * 0.34, 0.80 + math.sin(a) * 0.36, 0.30)], [0.058, 0.044, 0.004], gl if i % 3 == 0 else belly, seg=8, steps=2)
    with m.on("head"):
        for i in range(3):
            m.box(0, 0.96 - i * 0.032, 0.78 + i * 0.02, 0.13 - i * 0.028, 0.012, 0.018, gl, bevel=0.003, segs=2)


def ombak(m):
    """Ratu Ombak — Ocean wave deity with branching coral crown & arching tidal wave plumes."""
    water_spirit(m, ("ice", "#1f7cb4", {"scale": 3.5}), ("ice", "#d6f4ff", {"scale": 4.0}), ("glow", "#a8fff0", {"emit": 2.6}))
    with m.on("head"):
        for i in range(7):
            m.crystal((i - 3) * 0.045, 1.79, 0.02, 0.024, 0.14 + 0.06 * (3 - abs(i - 3)), ("stone", "#e07466") if i % 2 else ("stone", "#dec28c"), sides=5)
    with m.on("chest"):
        for i in range(9):
            a = math.radians(-90 + i * 22)
            m.tube([(math.sin(a) * 0.16, 1.45, -0.10), (math.sin(a) * 0.40, 1.45 + math.cos(a) * 0.38, -0.22), (math.sin(a) * 0.54, 1.40 + math.cos(a) * 0.56, -0.02)], [0.095, 0.080, 0.008], ("ice", "#34a4d8") if i % 2 else ("ice", "#e0f6ff"), seg=10, steps=3)
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            m.rock(x * 0.33, 0.82, 0.05, 0.135, ("ice", "#34a4d8"), disp=0.18)
            for i in range(5):
                m.sphere(x * 0.33 + (i - 2) * 0.055, 0.72, 0.10, 0.048, ("ice", "#e8fbff"), seg=10, rings=7)


def leak_boss(m):
    """Ratu Leak — Towering Balinese Rangda queen (ref_folklore_animals.png bottom-left) with flaming halo & gold finger claws."""
    brocade = ("batik", "#5e1026", {"scale": 9.0, "accent": "#d8a028"})
    realistic_robe_spirit(m, brocade, ("cloth", "#8c2614"), ("skin", "#9e6a42"), ("hair", "#e0dcd2"), ("glow", "#ffe14a", {"emit": 3.0}), tatters=14, headless=True)
    with m.on("head"):
        with m.at(0, 0.62, 0.09, s=0.80):
            mask(m, IVORY, LACQUER_RED, ("glow", "#ffe14a", {"emit": 3.0}), ("hair", "#e4e0d8"))
        m.tube([(0, 1.54, 0.20), (0.02, 1.36, 0.28), (-0.02, 1.14, 0.25), (0.03, 0.94, 0.22)], [0.044, 0.042, 0.030, 0.005], ("skin", "#a82422"), seg=10, steps=3, squash=(1.2, 0.5))
        for i in range(13):
            a = math.radians(-96 + i * 16)
            m.tube([(math.sin(a) * 0.14, 1.70 + math.cos(a) * 0.14, -0.05), (math.sin(a) * 0.32, 1.70 + math.cos(a) * 0.34, -0.12), (math.sin(a) * 0.44, 1.56 + math.cos(a) * 0.46, -0.10)], [0.048, 0.038, 0.004], ("glow", "#ffc632", {"emit": 3.0}) if i % 2 else ("glow", "#ff5218", {"emit": 3.0}), seg=8, steps=2)
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            for i in range(4):
                m.tube([(x * 0.32 + (i - 1.5) * 0.028, 0.80, 0.05), (x * 0.35 + (i - 1.5) * 0.058, 0.62, 0.10), (x * 0.34 + (i - 1.5) * 0.048, 0.42, 0.16)], [0.018, 0.014, 0.002], GOLD, seg=8, steps=2)


def gerbang(m):
    """Gerbang Dimensi — Living split Balinese Candi Bentar volcanic temple gate (ref_architecture_regions.png top-left) with portal rift."""
    st = ("stone", "#5e5a56", {"scale": 3.0, "moss": 0.35})
    dk = ("stone", "#3e3b38", {"scale": 3.0, "moss": 0.20})
    brick = ("terracotta", "#9c523a", {"scale": 4.0})
    gl = ("glow", "#4ef0d8", {"emit": 2.8})
    for s, x in SIDES:
        for i in range(9):
            w, y = 0.42 - i * 0.036, 0.05 + i * 0.20
            bone = f"thigh_{s}" if i < 2 else ("hips" if i < 4 else f"upperarm_{s}")
            with m.on(bone):
                m.box(x * (0.14 + w / 2), y, 0, w, 0.18, 0.44 - i * 0.03, st if i % 2 else dk, bevel=0.020, segs=2)
                m.box(x * (0.14 + w), y + 0.07, 0, 0.09, 0.09, 0.30 - i * 0.02, brick, bevel=0.018, segs=2, rz=30 * x)
                m.box(x * (0.14 + w * 0.5), y, 0.23 - i * 0.015, w * 0.45, 0.068, 0.028, gl if i % 3 == 1 else GOLD, bevel=0.006, segs=2)
        with m.on(f"upperarm_{s}"):
            m.sphere(x * 0.24, 1.42, 0.20, 0.080, ("glow", "#ffc632", {"emit": 2.8}), s=(1.1, 0.8, 0.5), seg=14, rings=10)
    with m.on("chest"):
        m.sphere(0, 1.20, 0, 0.13, gl, s=(0.8, 3.2, 0.45), seg=18, rings=12)
        for i in range(4):
            m.ring(0, 1.26, 0, 0.17 + i * 0.052, 0.012, ("glow", "#ff4fa0", {"emit": 2.6}) if i % 2 else ("glow", "#dcd0ff", {"emit": 2.6}), rx=90, seg=28, tube=8)


# ---------------------------------------------------------------- Chapter 6-8 Bosses (Matching ref_bosses_2.png!)
def mecha_orangutan(m):
    """Mecha Orangutan — Weathered bronze/rust industrial ape mecha (ref_bosses_2.png top-right)."""
    bronze = ("paint", "#964a22", {"rough": 0.36, "metal": 0.55, "scale": 3.0, "wear": 0.50, "rust": 0.22})
    copper = ("copper", "#b87434", {"rough": 0.30, "scale": 4.0})
    fur_ruff = ("fur", "#8a3a18", {"scale": 5.5})
    realistic_robot(m, bronze, copper, GUNMETAL, ("glow", "#ff4620", {"emit": 3.0}), bulk=1.46, headkind="dome", hands="claw")
    with m.on("head"):
        # Armored robotic ape muzzle, broad flanged metal cheek shields & shaggy auburn collar ruff
        m.sphere(0, 1.62, 0.095, 0.118, GUNMETAL, s=(1.45, 0.88, 0.72), seg=18, rings=12)
        for x in (1, -1):
            m.sphere(x * 0.165, 1.64, 0.03, 0.098, GUNMETAL, s=(0.52, 1.38, 1.0), seg=16, rings=10)
        for i in range(11):
            a = math.radians(-85 + i * 17)
            m.tube([(math.sin(a) * 0.12, 1.74 + math.cos(a) * 0.08, -0.02), (math.sin(a) * 0.20, 1.70 + math.cos(a) * 0.12, -0.06), (math.sin(a) * 0.22, 1.56, -0.08)], [0.044, 0.036, 0.008], fur_ruff, seg=8)
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            m.box(x * 0.45, 0.86, 0.06, 0.25, 0.30, 0.27, bronze, bevel=0.048, segs=3)
            m.cyl(x * 0.45, 0.67, 0.06, 0.12, 0.06, copper, seg=20, bevel=0.010)
        with m.on(f"upperarm_{s}"):
            for i in range(5):
                m.tube([(x * 0.30, 1.52 - i * 0.05, -0.06), (x * 0.44, 1.40 - i * 0.06, -0.12), (x * 0.42, 1.22 - i * 0.05, -0.14)], [0.028, 0.022, 0.005], RUBBER_BLK, seg=8)


def buaya(m):
    """Buaya Besi — Colossal cybernetic armored saltwater crocodile (QUAD rig) with dorsal thrusters & cannons."""
    croc(m, ("scales", "#3d4652", {"scale": 3.5}), ("steel", "#96a2ae", {"rough": 0.28}), ("glow", "#ff3428", {"emit": 3.0}), GUNMETAL)
    with m.on("chest"):
        for x in (1, -1):
            m.cyl(x * 0.30, 0.80, 0.10, 0.072, 0.34, ("paint", "#d46a18", {"wear": 0.45}), rz=-24 * x, seg=18, bevel=0.008)
            m.sphere(x * 0.30, 0.66, 0.45, 0.095, ("glow", "#ffc632", {"emit": 2.8}), s=(0.6, 1.0, 1.0), seg=14, rings=10)
            m.cyl(x * 0.17, 0.88, 0.20, 0.048, 0.42, GUNMETAL, rx=84, seg=16, bevel=0.006)
            m.cyl(x * 0.17, 0.92, 0.61, 0.032, 0.03, ("glow", "#ff4a28", {"emit": 2.6}), rx=84, seg=12)


def excavator(m):
    """Excavator Titan — Colossal tracked yellow industrial excavator mecha (ref_bosses_2.png top-left)."""
    yel = ("paint", "#d4961a", {"rough": 0.36, "scale": 2.8, "wear": 0.55, "rust": 0.22})
    realistic_robot(m, yel, GUNMETAL, GUNMETAL, ("glow", "#ff3428", {"emit": 3.0}), bulk=1.55, headkind="cube", hands="claw", tread=True)
    # Right arm: Massive jagged steel excavation digging bucket claw!
    with m.on("forearm_R"):
        m.box(-0.52, 0.82, 0.10, 0.38, 0.30, 0.36, STEEL, bevel=0.042, segs=3, taper=0.80)
        for i in range(5):
            m.cyl(-0.66 + i * 0.070, 0.69, 0.26, 0.032, 0.17, CHROME, r2=0.004, rx=138, seg=10)
    # Left arm: Colossal spiked tungsten rotary tunnel-boring drill!
    with m.on("forearm_L"), m.at(0.50, 0.94, 0.06, rx=176):
        m.cyl(0, 0, 0, 0.16, 0.10, GUNMETAL, seg=20, bevel=0.012)
        m.cyl(0, 0.08, 0, 0.145, 0.54, STEEL, r2=0.008, seg=18)
        for i in range(6):
            r_ring = 0.138 - i * 0.021
            y_ring = 0.14 + i * 0.074
            m.ring(0, y_ring, 0, r_ring, 0.016, ("paint", "#cc6418"), seg=18, tube=6, rx=12)
            for k in range(4):
                a = k / 4 * TAU + i * 0.5
                m.cyl(math.cos(a) * r_ring, y_ring, math.sin(a) * r_ring, 0.014, 0.042, CHROME, r2=0.003, rz=-70 * math.cos(a), rx=70 * math.sin(a), seg=6)
    with m.on("spine"):
        m.sphere(0, 0.98, 0.22, 0.105, ("glow", "#ff5424", {"emit": 3.0}), s=(1, 1, 0.58), seg=16, rings=10)
        m.ring(0, 0.98, 0.23, 0.135, 0.026, GUNMETAL, rx=90, seg=22, tube=8)
    with m.on("chest"):
        for x in (1, -1):
            m.cyl(x * 0.22, 1.50, -0.26, 0.052, 0.42, GUNMETAL, seg=16, bevel=0.006)


def kapten(m):
    """Kapten Hantu — Spectral naval admiral pirate with gilded brass epaulettes, crimson cape & arm-mounted iron cannon."""
    pirate(m, ("cloth", "#181e36", {"rough": 0.84, "scale": 5.0}), ("skin", "#629e92", {"scale": 5.5}), ("glow", "#ff8424", {"emit": 2.8}))
    with m.on("chest"):
        for x in (1, -1):
            m.box(x * 0.25, 1.49, 0, 0.20, 0.048, 0.22, GOLD, bevel=0.016, segs=2, rz=-14 * x)
            for i in range(5):
                m.cyl(x * 0.25 + (i - 2) * 0.035, 1.40, 0.06, 0.011, 0.09, GOLD, seg=8)
        m.profile([(-0.22, 1.50), (0.22, 1.50), (0.42, 0.25), (0.15, 0.40), (0, 0.22), (-0.15, 0.40), (-0.42, 0.25)], 0.028, ("cloth", "#6e1022", {"rough": 0.88}), bevel=0.008, segs=2, z=-0.20)
    with m.on("forearm_L"), m.at(0.31, 0.90, 0.03, rx=180):
        m.cyl(0, -0.05, 0, 0.105, 0.36, GUNMETAL, r2=0.088, seg=20, bevel=0.010)
        m.ring(0, 0.28, 0, 0.092, 0.016, BRASS, seg=20, tube=8)
        m.cyl(0, 0.30, 0, 0.068, 0.025, ("glow", "#ff8424", {"emit": 3.0}), seg=16)


def lembah(m):
    """Penjaga Lembah — Monumental moss-draped carved hardwood Toraja guardian with sweeping buffalo horns."""
    wood_statue(m, ("teak", "#684a2c", {"scale": 3.5}), ("walnut", "#3e2a18", {"scale": 3.5}), ("paint", "#a6242c"))
    moss_l = ("foliage", "#467038", {"scale": 5.0})
    moss_d = ("foliage", "#2e5226", {"scale": 5.0})
    for i in range(18):
        b = ("chest", "upperarm_L", "upperarm_R")[i % 3]
        x = {"chest": 0, "upperarm_L": 0.30, "upperarm_R": -0.30}[b]
        with m.on(b):
            a = i * 1.7
            m.rock(x + math.cos(a) * 0.13, 1.55 + 0.05 * math.sin(i), math.sin(a) * 0.12 - 0.05, 0.10, moss_l if i % 2 else moss_d, s=(1.2, 0.62, 1.2), disp=0.22)
    with m.on("head"):
        for x in (1, -1):
            m.tube([(x * 0.12, 1.86, 0), (x * 0.36, 1.98, 0), (x * 0.52, 2.28, 0.02)], [0.052, 0.040, 0.005], IVORY, seg=12, steps=3)


def leviathan(m):
    """Leviathan Karang — Colossal coral-encrusted reef dragon serpent."""
    naga(m, ("scales", "#a83e58", {"scale": 3.5}), ("scales", "#e4d0bc", {"scale": 4.5}), ("cloth", "#dc943c"), ("glow", "#68ffe4", {"emit": 2.8}), ("stone", "#9050c4"))
    r = m.rng
    corals = (("stone", "#dc5878"), ("stone", "#de9a40"), ("stone", "#9858c8"), ("stone", "#46c8c0"))
    for i in range(22):
        b, y, z = (("hips", 0.75, -0.16), ("spine", 1.05, -0.15), ("chest", 1.35, -0.18), ("head", 1.76, -0.06))[i % 4]
        with m.on(b):
            x = r.uniform(-0.16, 0.16)
            m.tube([(x, y, z), (x * 1.6, y + 0.10, z - 0.10), (x * 1.8, y + 0.25, z - 0.12)], [0.034, 0.026, 0.016], corals[i % 4], seg=8, steps=2)


def akar(m):
    """Raja Akar — Colossal rainforest banyan root titan with sprawling canopy crown & blooming vines."""
    realistic_roots(m, ("bark", "#442e1c", {"scale": 3.0}), ("bark", "#281a0e", {"scale": 3.0}), ("glow", "#ff4678", {"emit": 2.8}), ("foliage", "#36682c"))
    r = m.rng
    fols = (("foliage", "#36682c"), ("foliage", "#528c3a"), ("cloth", "#c4386e"))
    with m.on("chest"):
        for i in range(12):
            a = i / 12 * TAU
            m.tube([(math.cos(a) * 0.16, 1.45, math.sin(a) * 0.12), (math.cos(a) * 0.40, 1.65 + r.uniform(-0.05, 0.10), math.sin(a) * 0.30 - 0.08), (math.cos(a) * 0.54, 1.96 + r.uniform(-0.10, 0.12), math.sin(a) * 0.34 - 0.08)], [0.048, 0.034, 0.004], ("bark", "#442e1c"), seg=8, steps=2)
            m.sphere(math.cos(a) * 0.52, 1.92, math.sin(a) * 0.33 - 0.08, 0.105, fols[i % 3], seg=12, rings=8, disp=0.22)
    with m.on("head"):
        for i in range(7):
            m.crystal((i - 3) * 0.04, 1.78, 0.03, 0.024, 0.18 + 0.06 * (3 - abs(i - 3)), GOLD, rz=(3 - i) * 7, sides=5)


def titan_es(m):
    """Titan Es Papua — Monumental glacial crystal & frosted volcanic stone titan (ref_bosses_2.png bottom-left)."""
    def bits(mm):
        for i in range(20):
            a = i / 20 * TAU
            with mm.on(("chest", "upperarm_L", "upperarm_R", "chest")[i % 4]):
                x = {1: 0.36, 2: -0.36}.get(i % 4, math.cos(a) * 0.25)
                mm.crystal(x, 1.52, math.sin(a) * 0.13 - 0.05, 0.056, 0.36 + 0.14 * (i % 3), ICE_CRYSTAL, rz=-30 * (1 if x > 0 else -1) * min(1, abs(x) * 4), rx=20 * math.sin(a))
        with mm.on("head"):
            for i in range(7):
                mm.crystal((i - 3) * 0.048, 1.79, 0, 0.032, 0.22 + 0.09 * (3 - abs(i - 3)), ICE_CRYSTAL, rz=(3 - i) * 8)
            for i in range(6):
                mm.crystal((i - 2.5) * 0.038, 1.56, 0.135, 0.020, 0.22 - 0.03 * abs(i - 2.5), ("ice", "#d6f6ff"), rx=180)

    realistic_golem(m, ("stone", "#4c6278", {"scale": 3.5}), ("stone", "#283848", {"scale": 3.5}), ("glow", "#7eeeff", {"emit": 3.0}), disp=0.22, angular=True, extras=bits)


def pulau(m):
    """Benteng Pulau — Colossal living coastal island fortress titan with radar tower, shoulder palms & chest turrets."""
    def bits(mm):
        with mm.on("chest"):
            mm.cyl(0, 1.52, -0.12, 0.034, 0.50, STEEL, seg=12)
            mm.lathe([(0.02, 1.98), (0.20, 2.06), (0.24, 2.14)], ("paint", "#d8dce0"), seg=22, cap=False)
            mm.sphere(0, 2.16, 0, 0.034, ("glow", "#ff3428", {"emit": 2.8}), seg=12, rings=8)
            for x in (1, -1):
                mm.tube([(x * 0.26, 1.66, -0.02), (x * 0.30, 1.90, 0.02), (x * 0.40, 2.00, 0.06)], [0.030, 0.024, 0.020], ("bark", "#6e5234"), seg=8)
                for i in range(6):
                    a = i / 6 * TAU
                    mm.tube([(x * 0.40, 2.00, 0.06), (x * 0.40 + math.cos(a) * 0.14, 2.04, 0.06 + math.sin(a) * 0.14), (x * 0.40 + math.cos(a) * 0.25, 1.93, 0.06 + math.sin(a) * 0.25)], [0.020, 0.026, 0.003], ("foliage", "#3f7e38"), seg=6)
                mm.box(x * 0.24, 1.42, 0.18, 0.10, 0.12, 0.085, GUNMETAL, bevel=0.018, segs=2)
                mm.sphere(x * 0.24, 1.42, 0.228, 0.034, ("glow", "#4ef5a8", {"emit": 2.6}), s=(1, 1, 0.5), seg=12, rings=8)

    realistic_golem(m, ("stone", "#7e7256", {"scale": 3.5, "moss": 0.45}), ("stone", "#4a5838", {"scale": 3.5}), ("glow", "#4ef5a8", {"emit": 2.8}), disp=0.20, angular=True, extras=bits)


# ---------------------------------------------------------------- Chapter 9-10 Finale Bosses (Jakarta)
def angkot_robot(m):
    """Robot Angkot — Colossal transforming Jakarta green angkot bus-bot with headlights, door wings & rubber tires."""
    grn = ("car_paint", "#22803e", {"rough": 0.28, "scale": 3.0})
    yel = ("paint", "#daa820", {"rough": 0.32, "scale": 3.5})
    realistic_robot(m, grn, yel, GUNMETAL, ("glow", "#fff0bc", {"emit": 2.8}), bulk=1.50, headkind="visor", hands="claw")
    with m.on("chest"):
        m.box(0, 1.42, 0.24, 0.50, 0.17, 0.052, GLASS_DARK, bevel=0.018, segs=2)
        for x in (1, -1):
            m.sphere(x * 0.21, 1.22, 0.235, 0.052, ("glow", "#fff0bc", {"emit": 3.0}), s=(1, 1, 0.5), seg=14, rings=10)
            m.profile([(0, 0), (0.34 * x, 0.06), (0.38 * x, 0.60), (0.04 * x, 0.55)], 0.048, grn, bevel=0.012, segs=2, x=x * 0.26, y=1.30, z=-0.26, ry=-20 * x)
        m.box(0, 1.30, 0.245, 0.26, 0.048, 0.028, ("paint", "#e6e6e2"), bevel=0.006, segs=2)
    with m.on("spine"):
        m.box(0, 1.00, 0.16, 0.34, 0.10, 0.06, CHROME, bevel=0.016, segs=2)
        m.sphere(0, 0.92, 0.205, 0.068, ("glow", "#ff5424", {"emit": 2.8}), seg=14, rings=10)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.wheel(x * 0.45, 1.46, 0, 0.165, 0.10, spokes=5, rim_mat=STEEL, tire_mat=RUBBER_BLK)
        with m.on(f"shin_{s}"):
            m.wheel(x * 0.28, 0.22, -0.12, 0.145, 0.09, spokes=5, rim_mat=STEEL, tire_mat=RUBBER_BLK)


def kontainer(m):
    """Titan Kontainer — Towering weathered corrugated intermodal shipping-container golem with crane boom & claws."""
    cs = (
        ("corrugated", "#b03220", {"scale": 3.5}),
        ("corrugated", "#245488", {"scale": 3.5}),
        ("corrugated", "#247c4c", {"scale": 3.5}),
        ("corrugated", "#cc8c1e", {"scale": 3.5}),
        ("corrugated", "#6c429c", {"scale": 3.5}),
    )

    def cbox(b, x, y, z, sx, sy, sz, cm):
        with m.on(b):
            m.box(x, y, z, sx, sy, sz, cm, bevel=0.018, segs=2)
            for sx2 in (1, -1):
                for sy2 in (1, -1):
                    m.box(x + sx2 * (sx * 0.46), y + sy2 * (sy * 0.46), z, sx * 0.12, sy * 0.14, sz * 1.04, GUNMETAL, bevel=0.006, segs=2)
            m.box(x, y - sy * 0.28, z + sz / 2 + 0.010, sx * 0.32, sy * 0.10, 0.010, ("paint", "#dad6cc"), bevel=0.002, segs=2)

    cbox("hips", 0, 0.94, 0, 0.50, 0.18, 0.28, cs[1])
    cbox("spine", 0, 1.13, 0, 0.42, 0.17, 0.26, cs[3])
    cbox("chest", 0, 1.32, 0, 0.62, 0.20, 0.30, cs[0])
    cbox("chest", 0, 1.51, -0.02, 0.56, 0.17, 0.30, cs[2])
    cbox("head", 0, 1.71, 0.02, 0.30, 0.20, 0.24, cs[3])
    with m.on("head"):
        for x in (1, -1):
            m.box(x * 0.075, 1.73, 0.155, 0.078, 0.034, 0.018, ("glow", "#ff3418", {"emit": 3.0}), bevel=0.004, segs=2, rz=14 * x)
        m.cyl(0, 1.80, -0.05, 0.020, 0.30, ("paint", "#d4981e"), seg=10)
        m.tube([(0, 2.10, -0.05), (0.30, 2.06, 0.05)], 0.018, ("paint", "#d4981e"), seg=8)
    with m.on("chest"):
        m.sphere(0, 1.27, 0.18, 0.078, ("glow", "#ff841a", {"emit": 3.0}), s=(1, 1, 0.6), seg=16, rings=10)
    for i, (s, x) in enumerate(SIDES):
        cbox(f"upperarm_{s}", x * 0.42, 1.40, 0, 0.20, 0.36, 0.22, cs[1 + i * 3])
        cbox(f"forearm_{s}", x * 0.46, 1.02, 0.02, 0.24, 0.36, 0.26, cs[3 - i * 3])
        with m.on(f"forearm_{s}"):
            for k in range(3):
                m.tube([(x * 0.46 + (k - 1) * 0.08, 0.84, 0.04), (x * 0.46 + (k - 1) * 0.10, 0.72, 0.10), (x * 0.46 + (k - 1) * 0.06, 0.61, 0.08)], [0.030, 0.026, 0.010], STEEL, seg=8)
        cbox(f"thigh_{s}", x * 0.17, 0.68, 0, 0.21, 0.34, 0.22, cs[2 - i])
        cbox(f"shin_{s}", x * 0.19, 0.27, 0.01, 0.25, 0.44, 0.28, cs[i * 4])


def bayangan(m):
    """Raja Bayangan — Sovereign of Shadows in royal violet-obsidian robes, golden Kuluk crown, Gunungan halo & glowing Keris."""
    realistic_robe_spirit(
        m,
        robe_mat=("batik", "#18102c", {"scale": 9.0, "accent": "#8c6828"}),
        lining_mat=("cloth", "#0c0818", {"rough": 0.92}),
        skin_mat=("cloth", "#261a42", {"rough": 0.86}),
        hair_mat=("hair", "#0a0614"),
        eye_glow=("glow", "#ffc158", {"emit": 3.0}),
        tatters=16,
    )
    with m.on("head"):
        m.lathe([(0.135, 1.75), (0.150, 1.82), (0.088, 1.96), (0.028, 2.14), (0.004, 2.22)], GOLD, seg=22)
        for x in (1, -1):
            m.profile([(0, 0), (0.17 * x, 0.06), (0.28 * x, 0.28), (0.11 * x, 0.21), (0.02 * x, 0.19)], 0.028, GOLD, bevel=0.006, segs=2, x=x * 0.11, y=1.71, z=-0.02)
    with m.on("chest"):
        with m.at(0, 0.60, -0.17, s=(0.70, 0.72, 1.0)):
            _gunungan(m, ("cloth", "#0e081c"), ("gold", "#7a52c8"), ("glow", "#ffc158", {"emit": 2.4}))
        m.sphere(0, 1.27, 0.15, 0.058, ("glow", "#ffc158", {"emit": 2.8}), s=(1, 1.2, 0.5), seg=14, rings=10)
    with m.on("forearm_R"), m.at(-0.32, 0.88, 0.05, rz=180, s=0.62):
        m.profile(KERIS_PTS, 0.036, ("glow", "#ffc158", {"emit": 2.8}), bevel=0.006, segs=2)


def security(m):
    """Sistem Keamanan Utama — Hovering pearl-white & gunmetal spherical defense core with twin quad-gatling pods."""
    pearl = ("car_paint", "#dde2ea", {"rough": 0.18, "scale": 3.5})
    with m.on("chest"):
        m.sphere(0, 1.30, 0, 0.34, pearl, s=(1.15, 0.95, 0.90), seg=28, rings=18)
        m.ring(0, 1.30, 0, 0.40, 0.044, GUNMETAL, seg=32, tube=12)
        m.box(0, 1.03, 0.10, 0.30, 0.12, 0.30, GUNMETAL, bevel=0.032, segs=3)
        for i in range(8):
            a = i / 8 * TAU
            m.box(math.cos(a) * 0.42, 1.30, math.sin(a) * 0.42, 0.068, 0.048, 0.068, ("glow", "#ffd23a", {"emit": 2.6}) if i % 2 else ("glow", "#ff3452", {"emit": 2.6}), bevel=0.010, segs=2, ry=-math.degrees(a))
    with m.on("head"):
        m.sphere(0, 1.66, 0.05, 0.19, GUNMETAL, seg=24, rings=16)
        m.sphere(0, 1.66, 0.195, 0.102, ("glow", "#ff2638", {"emit": 3.2}), s=(1, 1, 0.48), seg=20, rings=12)
        m.ring(0, 1.66, 0.192, 0.130, 0.022, pearl, rx=90, seg=26, tube=10)
        m.box(0, 1.84, 0.02, 0.30, 0.040, 0.20, pearl, bevel=0.014, segs=2)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.tube([(x * 0.33, 1.38, 0), (x * 0.50, 1.40, 0.02)], 0.052, GUNMETAL, seg=14)
            m.sphere(x * 0.44, 1.41, 0.12, 0.072, ("glow", "#ff3452", {"emit": 2.8}), s=(1, 1, 0.58), seg=14, rings=10)
        with m.on(f"forearm_{s}"):
            m.box(x * 0.52, 1.18, 0.02, 0.20, 0.42, 0.22, pearl, bevel=0.036, segs=3)
            for k in range(4):
                m.cyl(x * 0.52 + (k % 2 - 0.5) * 0.09, 0.99, 0.02 + (k // 2 - 0.5) * 0.09, 0.030, 0.24, GUNMETAL, rx=180, seg=14, bevel=0.004)
    with m.on("hips"):
        m.lathe([(0.02, 0.35), (0.12, 0.60), (0.22, 0.85), (0.26, 0.95)], GUNMETAL, seg=24)
        for i in range(3):
            m.ring(0, 0.45 + i * 0.16, 0, 0.12 + i * 0.05, 0.012, ("glow", "#4ee0ff", {"emit": 2.6}), seg=24, tube=8)


def direktur(m):
    """Direktur Korporat — Imposing executive in plum power suit, chrome cyber-gauntlets & orbiting holographic chart screens."""
    suit = ("cloth", "#3e224e", {"rough": 0.76, "scale": 6.0})
    pants = ("cloth", "#241430", {"rough": 0.80, "scale": 6.0})
    realistic_human(
        m, skin=SKIN_ID, top_mat=suit, bottom_mat=pants, shoe_mat=LEATHER_BLK, sole_mat=RUBBER_BLK,
        sleeve=0.96, bulk=1.20, belly=0.18, hair=HAIR_GRY, hairstyle="slick", glow_eyes=("glow", "#4ee0ff", {"emit": 2.8}),
    )
    with m.on("chest"):
        m.profile([(-0.075, 1.49), (0.075, 1.49), (0.0, 1.08)], 0.020, ("cloth", "#eceae4"), bevel=0.004, segs=2, z=0.170, rx=3)
        m.profile([(-0.020, 1.47), (0.020, 1.47), (0.034, 1.18), (0, 1.10), (-0.034, 1.18)], 0.020, GOLD, bevel=0.004, segs=2, z=0.182, rx=3)
        m.sphere(0, 1.27, 0.188, 0.042, ("glow", "#4ee0ff", {"emit": 2.8}), s=(1, 1, 0.5), seg=14, rings=10)
        for i in range(5):
            a = math.radians(-60 + i * 30)
            m.box(math.sin(a) * 0.62, 1.42 + math.cos(a) * 0.36, -0.20, 0.28, 0.19, 0.012, ("holo", "#4ee0ff", {"emit": 2.0}) if i % 2 else ("holo", "#ff4fa0", {"emit": 2.0}), bevel=0.004, segs=2, rz=-math.degrees(a) * 0.5)
            m.box(math.sin(a) * 0.62, 1.42 + math.cos(a) * 0.36, -0.19, 0.23, 0.145, 0.014, GLASS_DARK, bevel=0.003, segs=2, rz=-math.degrees(a) * 0.5)
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            m.box(x * 0.37, 0.98, 0.02, 0.17, 0.26, 0.17, CHROME, bevel=0.030, segs=3)
            m.cyl(x * 0.38, 0.82, 0.03, 0.048, 0.05, ("glow", "#4ee0ff", {"emit": 2.8}), rx=180, seg=16)


def ceo1(m):
    """CEO Kacau Abadi Phase 1 — Executive armored exosuit harness in dark carbon & brushed gold."""
    realistic_human(
        m, skin=SKIN_FAIR, top_mat=("cloth", "#e6e2da"), bottom_mat=("cloth", "#1c1f2e"), shoe_mat=LEATHER_BLK, sole_mat=RUBBER_BLK,
        sleeve=0.95, bulk=1.06, hair=HAIR_BLK, hairstyle="slick", glow_eyes=("glow", "#ff4fa0", {"emit": 3.0}),
    )
    with m.on("chest"):
        m.box(0, 1.34, 0.02, 0.50, 0.34, 0.34, CARBON, bevel=0.052, segs=3)
        m.sphere(0, 1.27, 0.205, 0.078, ("glow", "#ff4fa0", {"emit": 3.2}), s=(1, 1, 0.5), seg=18, rings=12)
        m.ring(0, 1.27, 0.195, 0.108, 0.020, GOLD, rx=90, seg=24, tube=8)
        for x in (1, -1):
            m.box(x * 0.34, 1.56, -0.02, 0.26, 0.14, 0.32, GOLD, bevel=0.044, segs=3, rz=-14 * x)
            m.cyl(x * 0.20, 1.50, -0.22, 0.068, 0.36, GUNMETAL, seg=18, bevel=0.010)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.tube([(x * 0.32, 1.50, 0), (x * 0.36, 1.18, 0)], 0.072, GUNMETAL, seg=16)
        with m.on(f"forearm_{s}"):
            m.box(x * 0.38, 1.00, 0.03, 0.22, 0.34, 0.24, CARBON, bevel=0.042, segs=3)
            m.box(x * 0.38, 1.00, 0.16, 0.12, 0.20, 0.030, GOLD, bevel=0.008, segs=2)
            m.sphere(x * 0.38, 0.80, 0.06, 0.098, GUNMETAL, seg=16, rings=10)
        with m.on(f"thigh_{s}"):
            m.tube([(x * 0.15, 0.90, 0), (x * 0.16, 0.54, 0.0)], 0.102, CARBON, seg=16)
        with m.on(f"shin_{s}"):
            m.box(x * 0.16, 0.28, 0.02, 0.20, 0.42, 0.24, CARBON, bevel=0.042, segs=3)
            m.box(x * 0.16, 0.06, 0.07, 0.22, 0.12, 0.36, GOLD, bevel=0.028, segs=3)


def ceo2(m):
    """CEO Kacau Abadi Phase 2 — Winged dark carbon & gold mecha sovereign (ref_bosses_2.png bottom-right)."""
    mag = ("glow", "#e83cff", {"emit": 3.4})
    realistic_robot(m, CARBON, GOLD, GUNMETAL, mag, bulk=1.66, headkind="visor", hands="cannon")
    with m.on("head"):
        # Swept golden sovereign crown crest
        for i in range(5):
            m.cyl((i - 2) * 0.052, 1.76, 0, 0.024, 0.15 + 0.055 * (2 - abs(i - 2)), GOLD, r2=0.004, seg=10)
    with m.on("chest"):
        # 8 swept carbon-and-gold feathered jetpack wings with glowing violet plasma thruster nozzles!
        for x in (1, -1):
            for i in range(4):
                wy = 1.32 + i * 0.08
                wz = -0.28 - i * 0.03
                m.profile([(0, 0), (0.58 * x, 0.22), (0.72 * x, 0.40), (0.06 * x, 0.13)], 0.038, GOLD if i % 2 else CARBON, bevel=0.010, segs=2, x=x * 0.20, y=wy, z=wz, rz=(i * 14 - 24) * x)
                m.cyl(x * (0.48 + i * 0.05), wy + 0.08, wz - 0.04, 0.028, 0.14, mag, rx=-72, ry=18 * x, seg=12)
        # Armored carbon & gold flared coattails
        for x in (1, -1):
            m.profile([(0, 0), (0.28 * x, -0.08), (0.46 * x, -0.78), (0.14 * x, -0.72)], 0.028, CARBON, bevel=0.008, segs=2, x=x * 0.14, y=1.02, z=-0.16, ry=-18 * x)


def ceo3(m):
    """CEO Kacau Abadi Phase 3 — Ascended cosmic glitch deity with orbiting neon data cubes & shadowed cowboy crown."""
    entity(m)
    with m.on("chest"):
        mats = (("holo", "#ff4fa0", {"emit": 2.4}), ("holo", "#ffd23a", {"emit": 2.4}), ("holo", "#54f0d8", {"emit": 2.4}), ("holo", "#ff7a2a", {"emit": 2.4}))
        for i in range(12):
            a = i / 12 * TAU
            m.box(math.cos(a) * 0.54, 1.30 + math.sin(a) * 0.54, -0.16, 0.13, 0.13, 0.13, mats[i % 4], bevel=0.014, segs=2, rx=i * 25, ry=i * 40)
        m.sphere(0, 1.26, 0.135, 0.088, ("glow", "#ff4fa0", {"emit": 3.4}), s=(1, 1.2, 0.6), seg=16, rings=10)
    with m.on("head"):
        for x in (1, -1):
            m.sphere(x * 0.055, 1.72, 0.125, 0.028, ("glow", "#ffffff", {"emit": 3.4}), s=(1.6, 0.6, 0.6), seg=12, rings=8)
        with m.at(0, 1.90, 0):
            m.lathe([(0.30, 0.0), (0.29, 0.02), (0.17, 0.03), (0.15, 0.16), (0.08, 0.18)], ("leather", "#18102c"), seg=28)
            m.ring(0, 0.05, 0, 0.165, 0.014, GOLD, seg=24, tube=8)


BOSSES_PBR_REST = {
    "boss_diskonator": (diskonator, "humanoid", 5.2),
    "boss_kasir": (kasir, "humanoid", 4.6),
    "boss_komidi": (komidi, "humanoid", 5.6),
    "boss_pocong_sultan": (pocong_sultan, "humanoid", 4.8),
    "boss_ondel_titan": (ondel_titan, "humanoid", 7.0),
    "boss_becek": (becek, "humanoid", 5.4),
    "boss_kepsek": (kepsek, "humanoid", 5.0),
    "boss_wayang": (wayang_boss, "humanoid", 6.0),
    "boss_begu": (begu_boss, "humanoid", 7.6),
    "boss_naga": (naga, "humanoid", 7.0),
    "boss_datuk": (datuk, "quad", 3.4),
    "boss_ombak": (ombak, "humanoid", 6.4),
    "boss_leak": (leak_boss, "humanoid", 5.6),
    "boss_gerbang": (gerbang, "humanoid", 7.2),
    "boss_mecha_orangutan": (mecha_orangutan, "humanoid", 5.6),
    "boss_buaya": (buaya, "quad", 3.2),
    "boss_excavator": (excavator, "humanoid", 6.8),
    "boss_kapten": (kapten, "humanoid", 5.4),
    "boss_lembah": (lembah, "humanoid", 6.6),
    "boss_leviathan": (leviathan, "humanoid", 7.2),
    "boss_akar": (akar, "humanoid", 6.8),
    "boss_titan_es": (titan_es, "humanoid", 7.2),
    "boss_pulau": (pulau, "humanoid", 6.8),
    "boss_angkot": (angkot_robot, "humanoid", 6.0),
    "boss_kontainer": (kontainer, "humanoid", 7.4),
    "boss_bayangan": (bayangan, "humanoid", 6.2),
    "boss_security": (security, "humanoid", 5.8),
    "boss_direktur": (direktur, "humanoid", 5.2),
    "boss_ceo_1": (ceo1, "humanoid", 6.4),
    "boss_ceo_2": (ceo2, "humanoid", 6.4),
    "boss_ceo_3": (ceo3, "humanoid", 6.4),
}

HERO_BOSSES = {"boss_raja_macet", "boss_ondel_titan", "boss_excavator", "boss_titan_es", "boss_ceo_1", "boss_ceo_2", "boss_ceo_3"}
