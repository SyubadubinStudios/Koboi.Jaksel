"""47 realistic PBR environment kits: Nature & Regional Houses (20) + Bali/Port/Mining/Sea/Ice/Ruins/Utility (27).

Combined with kits_l1_pbr.py (14) and kits_city_interior_pbr.py (47), this completes all 108 environment kits.
"""
import math

from bodies_pbr import BRASS, CHROME, GLASS_DARK, GOLD, GUNMETAL, IVORY, RUBBER_BLK, STEEL
from enemies_pbr import ICE_CRYSTAL, WOOD_DARK, WOOD_TEAK
from kits_city_interior_pbr import (
    BAMBOO, BARK, BRICK_BALI, CONCRETE, CONCRETE_LT, COOL_GLOW, LEAF_1, LEAF_2, LEAF_3,
    MARBLE_WHT, STONE_ANDES, STONE_MOSS, STUCCO_CREAM, STUCCO_WHT, TERRACOTTA, WARM_GLOW,
    WOOD_PINE, _branchy, _rnd,
)
from pbr_bake import TAU

THATCH_DARK = ("thatch", "#282018", {"scale": 3.5})
THATCH_PALM = ("thatch", "#4d3e2e", {"scale": 3.5})
THATCH_GOLD = ("thatch", "#a8884c", {"scale": 3.5})
CANVAS_SAIL = ("cloth", "#e4dac4", {"rough": 0.86, "scale": 3.5})
RUST_IRON = ("paint", "#48423e", {"rough": 0.50, "metal": 0.55, "scale": 3.0, "rust": 0.35})
ORE_DARK = ("stone", "#4a3c32", {"scale": 4.0})
ORE_MID = ("stone", "#624b38", {"scale": 4.0})
ICE_SNOW = ("ice", "#d4eefc", {"scale": 4.5})


# ------------------------------------------------------------ Nature & Regional Houses (20)
def jungle_tree(m):
    """Towering Sumatran/Kalimantan emergent rainforest tree with sweeping buttress roots, broad canopy & hanging lianas."""
    h = 9.5
    m.tube([(0, 0, 0), (0.15, h * 0.4, 0.1), (-0.1, h, 0)], [0.64, 0.44, 0.28], BARK, seg=14, steps=2)
    for i in range(5):
        a = i / 5 * TAU
        m.tube([(math.cos(a) * 1.35, -0.05, math.sin(a) * 1.35), (math.cos(a) * 0.52, 0.72, math.sin(a) * 0.52), (0, 2.3, 0)], [0.12, 0.26, 0.32], BARK, seg=8)
    for i in range(9):
        a, r = i * 2.4, 0.5 + 2.4 * math.sqrt(i / 9)
        m.canopy(math.cos(a) * r, h + 0.9 - r * 0.30, math.sin(a) * r, _rnd(m, 1.4, 2.0), (LEAF_1, LEAF_2, LEAF_3)[i % 3], s=(1.0, 0.65, 1.0), clusters=30)
    for i in range(5):
        a = i * 1.4
        m.tube([(math.cos(a) * 1.6, h, math.sin(a) * 1.6), (math.cos(a) * 1.2, h * 0.6, math.sin(a) * 1.2), (math.cos(a) * 0.5, h * 0.34, math.sin(a) * 0.5)], 0.036, ("foliage", "#4e6e32"), seg=6)


def palm(m):
    """Curving tropical Indonesian coconut palm tree with ringed trunk, feathered fronds & clustered green coconuts."""
    trunk = ("bark", "#7d684c", {"scale": 3.5})
    m.tube([(0, 0, 0), (0.25, 2.0, 0), (0.70, 4.4, 0.10), (1.30, 6.4, 0.20)], [0.26, 0.19, 0.16, 0.13], trunk, seg=12, steps=3)
    for i in range(10):
        m.ring(0.03 + i * i * 0.0125, 0.5 + i * 0.6, 0.02 * i, 0.20 - i * 0.006, 0.022, ("bark", "#5d4c36"), seg=14, tube=6)
    for i in range(11):
        a = i / 11 * TAU
        dx, dz = math.cos(a), math.sin(a)
        pts = [(1.3 + dx * 2.6 * t, 6.45 + 0.75 * math.sin(t * 2.4) - 1.5 * t * t, 0.2 + dz * 2.6 * t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        for p, q, w in zip(pts, pts[1:], (0.34, 0.42, 0.36, 0.16)):
            px, pz = -dz * w, dx * w
            m.tube([p, ((p[0] + q[0]) / 2 + px, (p[1] + q[1]) / 2 - 0.18, (p[2] + q[2]) / 2 + pz)], [0.055, 0.005], LEAF_1, seg=5)
            m.tube([p, ((p[0] + q[0]) / 2 - px, (p[1] + q[1]) / 2 - 0.18, (p[2] + q[2]) / 2 - pz)], [0.055, 0.005], LEAF_2, seg=5)
        m.tube(pts, [0.05, 0.11, 0.12, 0.08, 0.006], LEAF_3 if i % 2 else LEAF_1, seg=6)
    for i in range(4):
        m.sphere(1.3 + math.cos(i * 1.6) * 0.22, 6.22, 0.2 + math.sin(i * 1.6) * 0.22, 0.16, ("foliage", "#52762e"), seg=10, rings=7)


def banana(m):
    """Tropical Indonesian Pisang banana plant with fibrous pseudostem & arching broad ribbed leaves."""
    m.tube([(0, 0, 0), (0.05, 1.3, 0), (0, 2.3, 0)], [0.20, 0.16, 0.10], ("foliage", "#6f8a48"), seg=12, steps=2)
    for i in range(8):
        a = i * 0.8
        with m.at(0, 2.2, 0, ry=-math.degrees(a)):
            m.profile([(0, 0), (0.6, 0.34), (1.5, 0.36), (2.1, 0.02), (1.5, -0.32), (0.6, -0.26)], 0.032, LEAF_3 if i % 2 else LEAF_1, bevel=0.008, segs=2, rx=70, rz=28 - (i % 3) * 20)


def bamboo(m):
    """Clustered grove of segmented green & golden Indonesian bamboo culms with delicate leaf sprays."""
    b1 = ("bamboo", "#6e943c", {"scale": 3.5})
    b2 = ("bamboo", "#92a44a", {"scale": 3.5})
    for i in range(9):
        a, r = i * 2.4, 0.13 * math.sqrt(i) + 0.08
        x, z = math.cos(a) * r * 2.0, math.sin(a) * r * 2.0
        h = _rnd(m, 4.6, 7.4)
        lx, lz = _rnd(m, -0.7, 0.7), _rnd(m, -0.7, 0.7)
        m.tube([(x, 0, z), (x + lx * 0.3, h * 0.5, z + lz * 0.3), (x + lx, h, z + lz)], [0.072, 0.060, 0.026], b1 if i % 2 else b2, seg=10, steps=2)
        for k in range(5):
            t = 0.55 + k * 0.10
            m.tube([(x + lx * t, h * t, z + lz * t), (x + lx * t + _rnd(m, -0.6, 0.6), h * t + _rnd(m, -0.25, 0.20), z + lz * t + _rnd(m, -0.6, 0.6))], [0.065, 0.005], LEAF_3, seg=5)


def fern(m):
    for i in range(10):
        a = i / 10 * TAU + _rnd(m, -0.2, 0.2)
        ln = _rnd(m, 0.55, 0.95)
        dx, dz = math.cos(a) * ln, math.sin(a) * ln
        m.tube([(0, 0, 0), (dx * 0.45, ln * 0.62, dz * 0.45), (dx, ln * 0.38, dz)], [0.032, 0.085, 0.006], (LEAF_1, LEAF_3, LEAF_2)[i % 3], seg=6, squash=(1.5, 0.3))


def rock(m):
    m.rock(0, 0.42, 0, 0.95, STONE_ANDES, s=(1.2, 0.80, 1.0), disp=0.22, angular=True)
    m.rock(0.90, 0.20, 0.30, 0.45, ("stone", "#524e48", {"scale": 3.0}), disp=0.22, angular=True)


def mossy_rock(m):
    m.rock(0, 0.44, 0, 0.92, STONE_MOSS, s=(1.2, 0.78, 1.0), disp=0.22, angular=True)
    m.canopy(0, 0.80, 0, 0.68, LEAF_3, s=(1.2, 0.42, 1.0), clusters=32)
    m.rock(-0.95, 0.20, 0.30, 0.42, STONE_MOSS, disp=0.20, angular=True)


def mushroom(m):
    stem = ("cloth", "#dce6d4", {"rough": 0.76})
    cap = ("glow", "#4ef5be", {"emit": 2.0})
    for x, z, h, r in ((0, 0, 0.75, 0.42), (0.42, 0.20, 0.45, 0.25), (-0.35, 0.28, 0.36, 0.20)):
        m.cyl(x, 0, z, 0.075 * h * 2.0, h, stem, r2=0.05, seg=12)
        m.sphere(x, h, z, r, cap, s=(1.0, 0.50, 1.0), seg=16, rings=10)


def mangrove(m):
    for t in _branchy(m, 3.2, ("bark", "#4c3e2e"), 1.5, 7, 0.18):
        m.canopy(*t, _rnd(m, 0.8, 1.15), LEAF_1, s=(1.0, 0.65, 1.0), clusters=28)
    for i in range(10):
        a = i / 10 * TAU
        r = _rnd(m, 0.9, 1.6)
        m.tube([(math.cos(a) * r, -0.6, math.sin(a) * r), (math.cos(a) * r * 0.7, 0.7, math.sin(a) * r * 0.7), (0, 1.3, 0)], [0.05, 0.06, 0.09], ("bark", "#4c3e2e"), seg=8)


def hill(m):
    h1 = ("stone", "#465e3e", {"scale": 1.2, "moss": 0.75})
    h2 = ("stone", "#3c5436", {"scale": 1.2, "moss": 0.80})
    m.rock(0, 2.0, 0, 13.0, h1, s=(1.4, 1.15, 1.0), disp=0.14)
    m.rock(9.0, 0.0, 3.0, 8.0, h2, s=(1.3, 1.20, 1.0), disp=0.14)


def log_pile(m):
    for x, y in ((-0.62, 0.30), (0, 0.30), (0.62, 0.30), (-0.31, 0.83), (0.31, 0.83)):
        m.cyl(x, y, -1.3, 0.30, 2.6, BARK, rx=90, seg=16, bevel=0.02)
        for z in (1.31, -1.32):
            m.cyl(x, y, z, 0.25, 0.014, WOOD_PINE, rx=90, seg=16)


def crystal(m):
    c1 = ("glow", "#4ef0d8", {"emit": 2.2})
    c2 = ("ice", "#9a74f0", {"scale": 4.0})
    for i in range(6):
        a = i * 1.1
        m.crystal(math.cos(a) * 0.32 * (i > 0), 0, math.sin(a) * 0.32 * (i > 0), 0.22 - i * 0.015, 1.85 - i * 0.20, c1 if i % 2 else c2, rz=_rnd(m, -24, 24), rx=_rnd(m, -24, 24))


def float_rock(m):
    m.rock(0, 0, 0, 1.1, ("stone", "#4c3e68", {"scale": 2.5}), s=(1.3, 0.60, 1.1), disp=0.20, angular=True)
    m.crystal(0, 0, 0, 0.92, 1.9, ("stone", "#3c2e58", {"scale": 2.5}), rx=180, sides=7)
    m.canopy(0, 0.42, 0, 0.88, ("foliage", "#46866a"), s=(1.25, 0.36, 1.05), clusters=30)


def _curved_house(m, wall_mat, roof_mat, trims, w=5.2, d=9.0, lift=3.2, stilts=1.6):
    """Authentic sweeping saddle-roofed Indonesian stilt house (Toraja Tongkonan & Batak Rumah Bolon, ref_architecture_regions.png top-right)."""
    for x in (1, -1):
        for z in (-3, -1, 1, 3):
            m.cyl(x * w * 0.42, 0, z * d / 9.0, 0.16, stilts + 0.25, WOOD_DARK, seg=12, bevel=0.02)
    m.box(0, stilts + 1.2, 0, w, 2.4, d * 0.78, wall_mat, bevel=0.05, segs=2)
    for i in range(5):
        m.box(0, stilts + 0.4 + i * 0.44, d * 0.395, w * 0.96, 0.12, 0.05, trims[i % len(trims)], bevel=0.01, segs=2)
    m.box(0, stilts + 0.95, d * 0.402, 1.0, 1.6, 0.06, ("wood", "#1c120c"), bevel=0.015, segs=2)

    # Smooth lofted sweeping saddle roof (Subsurf=1 on twin sloped roof shells!)
    n = 12
    for x in (1, -1):
        roof_rings = []
        for i in range(n + 1):
            t = i / n * 2.0 - 1.0
            z = t * d * 0.80
            y = stilts + 5.0 + lift * t * t
            k = 1.0 - 0.40 * t * t
            p_eave = (x * w * 0.68 * k, y - 2.9 * k, z)
            p_mid = (x * w * 0.34 * k, y - 1.35 * k, z)
            p_ridge = (0.0, y, z)
            roof_rings.append([
                p_eave, p_mid, p_ridge,
                (p_ridge[0], p_ridge[1] - 0.18, z),
                (p_mid[0], p_mid[1] - 0.18, z),
                (p_eave[0], p_eave[1] - 0.18, z),
            ])
        m.loft(roof_rings, roof_mat, cap=True, subsurf=0)
    # Curved ridge crest beam
    ridge_pts = [(0.0, stilts + 5.08 + lift * (i / 10 * 2 - 1) ** 2, (i / 10 * 2 - 1) * d * 0.80) for i in range(11)]
    m.tube(ridge_pts, 0.14, trims[0], seg=10)
    # Carved triangular front & back gables
    for s in (1, -1):
        m.profile([(-w * 0.36, 0), (w * 0.36, 0), (0, 2.7)], 0.15, trims[1], bevel=0.02, segs=2, y=stilts + 2.4, z=s * d * 0.42)
        m.profile([(-w * 0.20, 0.2), (w * 0.20, 0.2), (0, 1.7)], 0.18, trims[0], bevel=0.02, segs=2, y=stilts + 2.4, z=s * d * 0.42)


def rumah_bolon(m):
    """Batak Toba Rumah Bolon stilt house (ref_architecture_regions.png top-right)."""
    _curved_house(m, WOOD_TEAK, THATCH_DARK, (("paint", "#b82830"), IVORY, WOOD_DARK), lift=2.6)


def tongkonan(m):
    """Toraja Tongkonan towering saddle-roof clan house (ref_architecture_regions.png top-right)."""
    _curved_house(m, WOOD_DARK, THATCH_PALM, (("paint", "#c87622"), ("paint", "#84261c"), IVORY), w=4.4, lift=4.4, stilts=2.0)


def totem(m):
    m.box(0, 0.15, 0, 0.80, 0.30, 0.80, STONE_ANDES, bevel=0.05, segs=2)
    m.cyl(0, 0.30, 0, 0.30, 2.6, WOOD_TEAK, r2=0.24, seg=14, bevel=0.02)
    for i in range(3):
        y = 0.80 + i * 0.80
        m.sphere(0, y, 0.12, 0.33, WOOD_PINE if i % 2 else WOOD_DARK, s=(1, 1, 0.82), seg=14, rings=10)
        for x in (1, -1):
            m.sphere(x * 0.12, y + 0.08, 0.36, 0.065, IVORY, s=(1, 1, 0.5), seg=10, rings=7)
            m.sphere(x * 0.12, y + 0.08, 0.39, 0.026, ("paint", "#b82830"), seg=8, rings=6)
        m.box(0, y - 0.13, 0.36, 0.20, 0.05, 0.05, ("wood", "#1c120c"))


def boat(m):
    """Traditional Indonesian painted wooden perahu fishing skiff."""
    m.tube([(0, 0.75, -2.7), (0, 0.32, -1.8), (0, 0.20, 0), (0, 0.32, 1.8), (0, 0.85, 2.8)], [0.06, 0.42, 0.55, 0.42, 0.06], WOOD_PINE, seg=14, steps=3, subsurf=1)
    m.box(0, 0.62, 0, 0.80, 0.06, 3.0, WOOD_DARK, bevel=0.015, segs=2)
    for s in (1, -1):
        m.tube([(s * 0.03, 0.90, -2.7), (s * 0.45, 0.66, -1.5), (s * 0.57, 0.60, 0), (s * 0.45, 0.66, 1.5), (s * 0.03, 1.0, 2.8)], 0.06, ("paint", "#266eb4"), seg=10)
    for z in (-0.9, 0.9):
        m.box(0, 0.75, z, 0.95, 0.05, 0.25, WOOD_TEAK, bevel=0.01, segs=2)


def jukung(m):
    """Balinese double-outrigger Jukung sailboat with bamboo ama floats & triangular crimson sail."""
    boat(m)
    for z in (0.9, -0.9):
        m.tube([(-2.0, 0.35, z), (-1.0, 0.95, z), (0, 0.85, z), (1.0, 0.95, z), (2.0, 0.35, z)], 0.045, BAMBOO, seg=8)
    for x in (2.0, -2.0):
        m.tube([(x, 0.35, -2.0), (x, 0.28, 0), (x, 0.42, 2.1)], 0.075, ("paint", "#daa822"), seg=10)
    m.cyl(0, 0.70, 0.30, 0.045, 3.4, BAMBOO, seg=10)
    m.profile([(0, 0), (0.10, 2.8), (1.8, 2.3), (1.4, 0.4)], 0.032, ("cloth", "#c83852"), bevel=0.008, segs=2, y=1.2, z=0.30, ry=80)


def stilt_house(m):
    """Kalimantan river-bank wooden stilt house (Rumah Panggung) with timber walkway & warm glowing window."""
    for x in (-2.4, 0, 2.4):
        for z in (-1.8, 1.8):
            m.cyl(x, -1.0, z, 0.13, 3.2, WOOD_DARK, seg=10)
    m.box(0, 2.1, 0, 6.0, 0.18, 4.6, WOOD_TEAK, bevel=0.03, segs=2)
    m.box(0, 3.4, -0.4, 4.6, 2.5, 3.2, WOOD_PINE, bevel=0.04, segs=2)
    m.box(0, 5.2, -0.2, 6.2, 1.5, 4.8, THATCH_PALM, bevel=0.06, segs=2, taper=0.24)
    m.box(-1.2, 3.4, 1.22, 0.90, 0.90, 0.06, WARM_GLOW, bevel=0.015, segs=2)
    m.box(0.9, 3.1, 1.22, 0.90, 1.90, 0.06, WOOD_DARK, bevel=0.015, segs=2)
    for i in range(6):
        m.box(1.6, 0.3 + i * 0.34, 2.6 - i * 0.12, 0.90, 0.07, 0.12, WOOD_TEAK, bevel=0.01, segs=2)


def honai(m):
    """Traditional Papuan Baliem Valley Honai round timber-post dwelling with domed grass-thatch roof & hearth glow."""
    m.cyl(0, 0, 0, 2.3, 1.7, WOOD_PINE, seg=24)
    for i in range(20):
        a = i / 20 * TAU
        m.cyl(math.cos(a) * 2.32, 0, math.sin(a) * 2.32, 0.08, 1.75, WOOD_TEAK, seg=8)
    m.lathe([(3.1, 1.45), (2.9, 1.95), (2.2, 2.9), (1.1, 3.6), (0.05, 3.9)], THATCH_GOLD, seg=26)
    m.box(0, 0.75, 2.3, 0.85, 1.4, 0.22, ("wood", "#1c120a"), bevel=0.03, segs=2)
    m.sphere(0, 0.50, 2.25, 0.20, ("glow", "#ff8e2c", {"emit": 2.2}), seg=12, rings=8)


# ------------------------------------------------------------ Bali / Port / Mining / Sea / Ice / Ruins / Utility (27)
def bali_wall(m):
    m.box(0, 0.25, 0, 7.8, 0.50, 0.90, STONE_ANDES, bevel=0.04, segs=2)
    m.box(0, 1.20, 0, 7.6, 1.5, 0.50, BRICK_BALI, bevel=0.03, segs=2)
    for i in range(6):
        m.box(-3.1 + i * 1.24, 1.20, 0.26, 0.70, 0.80, 0.06, STONE_MOSS, bevel=0.02, segs=2)
    m.box(0, 2.05, 0, 7.9, 0.24, 0.80, STONE_ANDES, bevel=0.04, segs=2)
    for x in (-3.8, 3.8):
        m.box(x, 1.50, 0, 0.90, 3.0, 0.90, BRICK_BALI, bevel=0.04, segs=2)
        for i in range(3):
            m.box(x, 3.0 + i * 0.30, 0, 1.2 - i * 0.30, 0.30, 1.2 - i * 0.30, STONE_ANDES, bevel=0.03, segs=2)


def penjor(m):
    """Gracefully arched Balinese festival bamboo Penjor pole (ref_architecture_regions.png top-left)."""
    pts = [(0, 0, 0), (0, 3.0, 0), (0.15, 5.6, 0), (0.80, 7.4, 0), (1.9, 8.1, 0), (2.7, 7.5, 0)]
    m.tube(pts, [0.072, 0.065, 0.050, 0.035, 0.020, 0.010], BAMBOO, seg=10, steps=3)
    janur = ("cloth", "#e4c468", {"rough": 0.78})
    janur_l = ("cloth", "#efe0a8", {"rough": 0.76})
    for i in range(16):
        t = 0.20 + i * 0.048
        y = 8.0 * t * 0.92
        x = max(0, (y - 4.5)) ** 1.6 * 0.11
        s = 1 if i % 2 else -1
        m.tube([(x, y, 0), (x + s * 0.32, y + 0.05, 0.05), (x + s * 0.40, y - 0.38, 0.05)], [0.02, 0.06, 0.005], janur if i % 3 else janur_l, seg=6)
    m.tube([(2.7, 7.5, 0), (2.72, 6.6, 0), (2.7, 6.0, 0)], [0.02, 0.14, 0.02], janur, seg=10)
    m.sphere(2.7, 5.9, 0, 0.13, GOLD, seg=12, rings=8)
    m.box(0.20, 1.8, 0.10, 0.60, 0.70, 0.40, janur_l, bevel=0.03, segs=2)


def meru(m):
    """Balinese 7-tiered black-ijuk thatched Meru temple pagoda tower (ref_architecture_regions.png top-left)."""
    m.box(0, 0.60, 0, 4.2, 1.2, 4.2, STONE_MOSS, bevel=0.06, segs=2)
    m.box(0, 2.10, 0, 2.5, 1.8, 2.5, BRICK_BALI, bevel=0.04, segs=2)
    m.box(0, 2.10, 1.27, 1.1, 1.4, 0.06, WARM_GLOW, bevel=0.02, segs=2)
    for i in range(7):
        w = 4.4 - i * 0.48
        m.box(0, 3.4 + i * 1.02, 0, w, 0.64, w, THATCH_DARK, bevel=0.05, segs=2, taper=0.48)
        m.box(0, 3.9 + i * 1.02, 0, w * 0.32, 0.44, w * 0.32, GOLD if i % 2 else WOOD_TEAK, bevel=0.02, segs=2)
    m.cyl(0, 10.3, 0, 0.22, 0.92, GOLD, r2=0.02, seg=12)


def bali_statue(m):
    """Mossy volcanic-stone Balinese Dwarapala guardian statue wrapped in black-and-white Poleng cloth."""
    m.box(0, 0.35, 0, 1.0, 0.70, 1.0, STONE_ANDES, bevel=0.05, segs=2)
    m.sphere(0, 1.15, 0, 0.45, STONE_MOSS, s=(1.0, 1.05, 0.85), seg=18, rings=12, disp=0.04)
    m.sphere(0, 1.83, 0.05, 0.31, STONE_MOSS, s=(1.0, 1.0, 0.95), seg=18, rings=12, disp=0.04)
    m.lathe([(0.32, 2.0), (0.26, 2.15), (0.30, 2.22), (0.16, 2.42), (0.03, 2.62)], STONE_ANDES, seg=16)
    for x in (1, -1):
        m.sphere(x * 0.12, 1.90, 0.31, 0.064, IVORY, seg=10, rings=7)
        m.sphere(x * 0.32, 1.83, 0, 0.12, STONE_ANDES, s=(0.4, 1.4, 1.0), seg=10, rings=7)
        m.cyl(x * 0.09, 1.67, 0.30, 0.025, 0.12, IVORY, r2=0.003, seg=8)
        m.tube([(x * 0.40, 1.40, 0), (x * 0.62, 1.10, 0.16), (x * 0.35, 0.95, 0.40)], [0.16, 0.13, 0.10], STONE_MOSS, seg=12)
        m.sphere(x * 0.30, 0.80, 0.26, 0.21, STONE_MOSS, s=(1.0, 0.8, 1.3), seg=12, rings=8)
    m.tube([(0.36, 0.70, 0.46), (0.36, 1.90, 0.46)], [0.10, 0.15], STONE_ANDES, seg=12)
    for i in range(8):
        m.ring(0, 0.76 + i * 0.045, 0, 0.45, 0.026, ("cloth", "#1a1a20") if i % 2 else ("cloth", "#e6e4dc"), seg=22, tube=6)
    m.sphere(0.36, 1.93, 0.18, 0.08, ("cloth", "#d83862"), seg=10, rings=7)


def torch(m):
    m.cyl(0, 0, 0, 0.06, 1.8, BAMBOO, seg=10)
    m.lathe([(0.08, 1.7), (0.20, 1.95), (0.18, 2.02)], GUNMETAL, seg=16)
    m.tube([(0, 1.95, 0), (0.03, 2.25, 0), (-0.02, 2.60, 0)], [0.16, 0.13, 0.005], ("glow", "#ff8e24", {"emit": 2.6}), seg=10, steps=2)
    m.tube([(0, 1.95, 0.03), (0, 2.12, 0.03), (0.02, 2.34, 0.03)], [0.10, 0.08, 0.005], ("glow", "#ffec98", {"emit": 2.8}), seg=8, steps=2)


def candi_bentar(m):
    """Monumental carved mossy volcanic-stone Balinese Candi Bentar split gate (ref_architecture_regions.png top-left)."""
    for x in (1, -1):
        for i in range(10):
            w = 3.0 - i * 0.25
            m.box(x * (2.7 + w / 2), 0.40 + i * 0.78, 0, w, 0.74, 2.4 - i * 0.15, STONE_MOSS if i % 2 else STONE_ANDES, bevel=0.05, segs=2)
            m.box(x * (2.7 + w), 0.74 + i * 0.78, 0, 0.50, 0.42, 1.6 - i * 0.10, BRICK_BALI, bevel=0.05, segs=2, rz=24 * x)
            if i % 2:
                m.box(x * (2.7 + w * 0.5), 0.40 + i * 0.78, 1.22 - i * 0.075, w * 0.50, 0.36, 0.08, ("stone", "#988268"), bevel=0.02, segs=2)
        m.cyl(x * 2.95, 8.1, 0, 0.32, 1.0, STONE_ANDES, r2=0.04, seg=10)


def parasol(m):
    """Tropical Bali beach striped sun umbrella & twin cushioned teak loungers."""
    m.cyl(0, 0, 0, 0.035, 2.45, WOOD_PINE, seg=10)
    for i in range(10):
        a = (i + 0.5) / 10 * TAU
        cm = ("cloth", "#c83258") if i % 2 else CANVAS_SAIL
        m.tube([(0, 2.60, 0), (math.cos(a) * 1.5, 2.02, -math.sin(a) * 1.5)], [0.06, 0.46], cm, seg=6, squash=(1.0, 0.14))
    for x in (0.95, -0.95):
        m.box(x, 0.32, 0.20, 0.62, 0.08, 1.70, ("cloth", "#2c98b8"), bevel=0.03, segs=2)
        m.box(x, 0.62, -0.72, 0.62, 0.62, 0.08, ("cloth", "#2c98b8"), bevel=0.03, segs=2, rx=-32)
        m.box(x, 0.15, 0.20, 0.50, 0.30, 1.40, WOOD_TEAK, bevel=0.02, segs=2)


def shipwreck(m):
    """Weathered broken wooden coastal shipwreck ribs, planked hull strakes & tilted mast with tattered sail."""
    for i in range(9):
        z = -6.0 + i * 1.5
        w = 2.4 * (1 - (abs(i - 4) / 5) ** 2)
        m.tube([(-w - 0.4, 3.4 - i * 0.12, z), (-w, 1.2, z), (0, -0.2, z), (w, 1.0, z), (w + 0.3, 2.8 - i * 0.18, z)], 0.17, WOOD_DARK, seg=8)
    for y, s in ((0.5, 0.7), (1.3, 0.95), (2.1, 1.05)):
        for x in (1, -1):
            m.tube([(x * 0.4, y + 0.6, -6.6), (x * 2.2 * s, y, -3.0), (x * 2.4 * s, y - 0.1, 0), (x * 2.0 * s, y - 0.2, 3.0), (x * 0.5, y + 0.3, 6.4)], 0.20, WOOD_TEAK, seg=6)
    m.tube([(0, 0, 0.5), (1.4, 6.0, 0.2), (2.6, 10.0, 0)], [0.27, 0.20, 0.08], WOOD_DARK, seg=10)
    m.profile([(0, 0), (2.8, 0.3), (2.3, 2.6), (0.3, 3.4)], 0.05, ("cloth", "#7c7666", {"rough": 0.92}), bevel=0.01, segs=2, x=1.3, y=5.2, z=0.3, ry=20)


def ore_pile(m):
    for i in range(9):
        a, r = i * 2.4, 0.42 * math.sqrt(i)
        m.rock(math.cos(a) * r, 0.75 - r * 0.42, math.sin(a) * r, _rnd(m, 0.42, 0.68), (ORE_DARK, STONE_ANDES, ORE_MID)[i % 3], disp=0.22, angular=True)
    for i in range(4):
        m.crystal(_rnd(m, -0.8, 0.8), _rnd(m, 0.6, 1.0), _rnd(m, 0.3, 0.7), 0.10, 0.24, ("glow", "#ffb52a", {"emit": 2.2}))


def mine_truck(m):
    """Colossal yellow open-pit haul dump truck with colossal rubber tires & heaped ore bed."""
    yel = ("paint", "#d49218", {"rough": 0.38, "scale": 2.2, "wear": 0.55, "rust": 0.22})
    m.box(0, 1.6, 0, 3.0, 0.60, 6.4, GUNMETAL, bevel=0.06, segs=2)
    m.box(0, 3.1, -0.9, 3.8, 1.9, 4.9, yel, bevel=0.10, segs=2, taper=1.18)
    m.box(-0.8, 3.0, 2.6, 1.5, 1.6, 1.4, yel, bevel=0.08, segs=2)
    m.box(-0.8, 3.3, 3.32, 1.2, 0.70, 0.06, GLASS_DARK, bevel=0.02, segs=2)
    m.box(0, 4.3, 1.9, 3.7, 0.22, 1.8, yel, bevel=0.05, segs=2)
    for x in (1, -1):
        m.box(x * 1.1, 1.7, 3.3, 0.40, 0.30, 0.08, ("glow", "#fff0c4", {"emit": 2.2}), bevel=0.02, segs=2)
        for z in (2.1, -1.9):
            m.wheel(x * 2.0, 1.1, z, 1.1, 0.75, spokes=6, rim_mat=yel, tire_mat=RUBBER_BLK)
    m.rock(0, 3.9, -1.2, 1.4, ORE_DARK, s=(1.1, 0.52, 1.4), disp=0.20, angular=True)


def drill_rig(m):
    """Industrial steel mining drill derrick tower with lattice cross-braces & warning beacon."""
    yel = ("paint", "#d49218", {"rough": 0.40, "wear": 0.50, "rust": 0.18})
    m.box(0, 0.50, 0, 5.4, 1.0, 5.4, GUNMETAL, bevel=0.10, segs=2)
    for x in (1, -1):
        for z in (1, -1):
            m.tube([(x * 2.0, 1.0, z * 2.0), (x * 0.6, 13.0, z * 0.6)], 0.17, yel, seg=8)
    for i in range(6):
        y, r = 2.4 + i * 1.8, 1.84 - i * 0.21
        for a in range(4):
            c, s = ((1, 1), (-1, 1), (-1, -1), (1, -1))[a], ((-1, 1), (-1, -1), (1, -1), (1, 1))[a]
            m.tube([(c[0] * r, y, c[1] * r), (s[0] * (r - 0.21), y + 1.8, s[1] * (r - 0.21))], 0.07, STEEL, seg=6)
    m.cyl(0, 1.0, 0, 0.27, 12.4, CHROME, seg=14)
    m.box(0, 13.3, 0, 1.7, 0.70, 1.7, yel, bevel=0.06, segs=2)
    m.sphere(0, 13.9, 0, 0.25, ("glow", "#ff3428", {"emit": 2.4}), seg=12, rings=8)


def conveyor(m):
    m.box(0, 3.2, 0, 1.5, 0.30, 12.0, RUBBER_BLK, bevel=0.04, segs=2, rx=18)
    for s in (1, -1):
        m.box(s * 0.80, 3.35, 0, 0.12, 0.50, 12.0, ("paint", "#d49218", {"wear": 0.45}), bevel=0.02, segs=2, rx=18)
        for z, h in ((-4.5, 4.6), (0, 3.1), (4.4, 1.7)):
            m.cyl(s * 0.70, 0, z, 0.11, h, STEEL, seg=8)
    for i in range(8):
        m.rock(_rnd(m, -0.3, 0.3), 3.55 - (i - 3.5) * 0.45, (i - 3.5) * 1.45, 0.36, ORE_DARK, disp=0.20, angular=True)


def container(m):
    """Intermodal 20ft corrugated steel shipping container (split_slots=True: tinted corrugated body on slot 0, steel door lock bars on slot 1)."""
    # Neutral light corrugated shell on slot 0 so instanceColor tints it cleanly into white/blue/green/amber!
    shell = ("corrugated", "#d8dad6", {"scale": 2.4})
    m.box(0, 1.30, 0, 2.45, 2.60, 6.10, shell, bevel=0.04, segs=2, slot_grp=0)
    for i in range(16):
        for x in (1, -1):
            m.box(x * 1.235, 1.30, -2.85 + i * 0.38, 0.045, 2.30, 0.17, shell, bevel=0.01, segs=2, slot_grp=0)
    for x in (1, -1):
        m.box(x * 0.60, 1.30, 3.07, 1.12, 2.40, 0.05, shell, bevel=0.015, segs=2, slot_grp=0)
        # Untinted steel door lock bars & corner castings on slot 1!
        m.cyl(x * 0.20, 0.15, 3.12, 0.025, 2.30, STEEL, seg=10, slot_grp=1)
        m.cyl(x * 0.90, 0.15, 3.12, 0.025, 2.30, STEEL, seg=10, slot_grp=1)
        for y in (0.08, 2.52):
            for z in (2.98, -2.98):
                m.box(x * 1.18, y, z, 0.22, 0.22, 0.22, GUNMETAL, bevel=0.02, segs=2, slot_grp=1)
    m.box(1.265, 1.70, 0.60, 0.03, 0.50, 2.60, ("paint", "#ece8dc"), slot_grp=1)


def crane(m):
    """Port gantry container crane with cobalt-blue legs, safety-yellow boom & suspended emerald container."""
    blue = ("paint", "#265a9e", {"rough": 0.40, "wear": 0.45})
    yel = ("paint", "#daa01e", {"rough": 0.38, "wear": 0.45})
    for x in (1, -1):
        for z in (1, -1):
            m.box(x * 4.5, 9.0, z * 3.0, 0.80, 18.0, 0.80, blue, bevel=0.06, segs=2)
        m.box(x * 4.5, 7.0, 0, 0.60, 0.60, 6.0, blue, bevel=0.04, segs=2)
        m.tube([(x * 4.5, 1.0, 3.0), (x * 4.5, 16.0, -3.0)], 0.17, blue, seg=8)
    m.box(0, 18.4, 0, 10.6, 1.0, 1.4, yel, bevel=0.06, segs=2)
    m.box(0, 19.4, 6.0, 1.6, 1.2, 28.0, yel, bevel=0.06, segs=2)
    m.tube([(0, 26.0, 0), (0, 20.0, 18.0)], 0.10, STEEL, seg=8)
    m.tube([(0, 26.0, 0), (0, 20.0, -7.0)], 0.10, STEEL, seg=8)
    m.box(0, 23.0, 0, 0.70, 7.0, 0.70, yel, bevel=0.05, segs=2)
    m.box(0, 13.6, 13.0, 2.5, 2.4, 5.4, ("corrugated", "#248052"), bevel=0.04, segs=2)
    for x in (1, -1):
        m.tube([(x, 14.8, 13.0), (x * 0.4, 18.8, 13.0)], 0.05, GUNMETAL, seg=6)
    m.sphere(0, 26.8, 0, 0.35, ("glow", "#ff3428", {"emit": 2.4}), seg=12, rings=8)


def crate_stack(m):
    """Stacked weathered timber cargo crates with reinforced battens & diagonal braces."""
    for x, y, z, s, r in ((-0.42, 0.42, 0, 0.84, 4), (0.46, 0.38, 0.05, 0.76, -8), (0.0, 1.16, 0.0, 0.70, 14)):
        with m.at(x, y, z, ry=r):
            m.box(0, 0, 0, s, s, s, WOOD_PINE, bevel=0.015, segs=2)
            for a in range(4):
                with m.at(ry=a * 90):
                    for k in (1, -1):
                        m.box(0, k * s * 0.42, s * 0.50, s * 1.02, s * 0.14, 0.048, WOOD_DARK, bevel=0.01, segs=2)
                    m.box(0, 0, s * 0.50, s * 0.12, s * 1.05, 0.04, WOOD_DARK, bevel=0.008, segs=2, rz=45)


def fort_wall(m):
    """Weathered colonial/Makassar Fort Rotterdam stone rampart wall with crenellations & cast-iron naval cannon."""
    m.box(0, 2.6, -1.0, 10.0, 5.2, 2.4, STONE_ANDES, bevel=0.06, segs=2, taper=0.96)
    stones = (STONE_ANDES, STONE_MOSS, ("stone", "#867c6c", {"scale": 2.5}))
    for i in range(22):
        m.box(-4.6 + (i % 8) * 1.3 + (i // 8) * 0.5, 0.7 + (i // 8) * 1.55, 0.22 - (i // 8) * 0.05, 1.1, 0.70, 0.14, stones[i % 3], bevel=0.04, segs=2)
    for i in range(5):
        m.box(-4.0 + i * 2.0, 5.7, -0.4, 1.1, 1.0, 1.0, STONE_ANDES, bevel=0.05, segs=2)
    m.cyl(0, 5.0, 0.2, 0.26, 1.75, RUST_IRON, rx=78, r2=0.20, seg=16, bevel=0.02)
    m.ring(0, 5.34, 1.82, 0.21, 0.03, BRASS, rx=78, seg=16, tube=6)


def phinisi(m):
    """Iconic South Sulawesi wooden two-masted Pinisi schooner (ref_architecture_regions.png bottom-right)."""
    # Smooth planked teak hull lofted/swept cleanly with raised cream stern cabin & sweeping bowsprit
    m.tube([(0, 4.4, -11.0), (0, 2.0, -8.0), (0, 1.4, 0), (0, 2.0, 7.0), (0, 4.8, 11.6)], [0.30, 2.0, 2.6, 1.9, 0.14], WOOD_DARK, seg=18, steps=3, subsurf=1)
    m.box(0, 3.2, -0.5, 4.0, 0.26, 15.0, WOOD_PINE, bevel=0.04, segs=2)
    m.box(0, 4.3, -6.0, 3.2, 2.0, 4.0, STUCCO_CREAM, bevel=0.06, segs=2)
    for x in (1, -1):
        m.tube([(x * 0.3, 5.0, -10.8), (x * 2.4, 3.7, -6.0), (x * 2.7, 3.5, 0), (x * 1.9, 3.8, 7.0), (x * 0.1, 5.4, 11.6)], 0.17, STUCCO_WHT, seg=10)
    # Twin tall teak masts & billowing gaff sails + 3 bowsprit jibs
    for z, h in ((3.0, 17.0), (-4.0, 14.5)):
        m.cyl(0, 3.0, z, 0.24, h, WOOD_TEAK, r2=0.10, seg=14)
        sail = ("cloth", "#b8382c", {"rough": 0.86}) if z > 0 else CANVAS_SAIL
        m.profile([(0, 0), (0, h * 0.72), (5.6, h * 0.50), (6.2, 0.40)], 0.07, sail, bevel=0.02, segs=2, y=4.6, z=z - 0.2, ry=90)
    m.tube([(0, 5.0, 11.0), (0, 7.0, 16.0)], [0.17, 0.06], WOOD_TEAK, seg=10)
    for i in range(3):
        m.profile([(0, 0), (0.2, 6.5 - i), (3.6, 0.6)], 0.05, CANVAS_SAIL, bevel=0.015, segs=2, y=5.2 + i * 0.6, z=10.5 + i * 1.4, ry=90)


def coral_a(m):
    c1 = ("stone", "#d85a76", {"scale": 5.0})
    c2 = ("stone", "#e4849a", {"scale": 5.0})
    for i in range(12):
        a = i * 2.4
        m.tube([(0, 0, 0), (math.cos(a) * 0.30, 0.50, math.sin(a) * 0.30), (math.cos(a) * 0.60, 1.0 + _rnd(m, -0.2, 0.4), math.sin(a) * 0.60)], [0.13, 0.10, 0.05], c1 if i % 3 else c2, seg=10, steps=2)


def coral_b(m):
    m.rock(0, 0.40, 0, 0.75, ("stone", "#de9640", {"scale": 5.0}), s=(1.2, 0.75, 1.0), disp=0.18)
    for i in range(5):
        m.cyl(0.80 * math.cos(i * 1.3), 0, 0.70 * math.sin(i * 1.3), 0.10, 0.50 + 0.15 * i, ("stone", "#8e58c8"), r2=0.15, seg=12, bevel=0.015)
    m.lathe([(0.10, 0), (0.12, 0.70), (0.70, 1.05), (0.75, 1.10)], ("stone", "#32a4a4"), seg=20)


def seaweed(m):
    s1 = ("foliage", "#38a468", {"scale": 5.0})
    s2 = ("foliage", "#267e56", {"scale": 5.0})
    for i in range(7):
        a, r = i * 2.4, 0.13 * (i ** 0.5)
        x, z = math.cos(a) * r, math.sin(a) * r
        h = _rnd(m, 1.2, 2.6)
        m.tube([(x, 0, z), (x + 0.16, h * 0.33, z + 0.05), (x - 0.14, h * 0.66, z), (x + 0.10, h, z)], [0.05, 0.09, 0.07, 0.006], s1 if i % 2 else s2, seg=6, squash=(1.6, 0.3))


def ice_spike(m):
    for i in range(7):
        a = i * 0.9
        k = 0 if i == 0 else 1
        m.crystal(math.cos(a) * 0.6 * k, -0.1, math.sin(a) * 0.6 * k, 0.48 - i * 0.03, 3.6 - i * 0.36, ICE_CRYSTAL if i % 2 else ICE_SNOW, rz=-math.cos(a) * 17 * k, rx=math.sin(a) * 17 * k)


def ice_rock(m):
    m.rock(0, 0.44, 0, 0.92, ICE_CRYSTAL, s=(1.2, 0.85, 1.0), disp=0.22, angular=True)
    m.rock(0.85, 0.22, 0.30, 0.46, ICE_SNOW, disp=0.22, angular=True)


def ruin_pillar(m):
    m.box(0, 0.25, 0, 1.5, 0.50, 1.5, STONE_MOSS, bevel=0.06, segs=2)
    m.cyl(0, 0.50, 0, 0.52, 2.8, ("stone", "#8e886e", {"scale": 2.8, "moss": 0.4}), r2=0.46, seg=16)
    for y in (1.1, 1.9, 2.7):
        m.ring(0, y, 0, 0.52, 0.05, STONE_MOSS, seg=18, tube=6)
    m.rock(0.10, 3.35, 0, 0.48, STONE_MOSS, s=(1.0, 0.50, 1.0), disp=0.22, angular=True)
    for i in range(5):
        a = i * 1.4
        m.tube([(math.cos(a) * 0.5, 3.4, math.sin(a) * 0.5), (math.cos(a + 0.4) * 0.6, 2.2, math.sin(a + 0.4) * 0.6), (math.cos(a + 0.2) * 0.62, 1.0, math.sin(a + 0.2) * 0.62)], [0.06, 0.05, 0.012], LEAF_1, seg=6)
    m.sphere(0, 1.50, 0.48, 0.12, ("glow", "#4ef5a4", {"emit": 2.2}), s=(1, 1.4, 0.4), seg=12, rings=8)


def radar(m):
    m.box(0, 1.2, 0, 4.0, 2.4, 4.0, CONCRETE, bevel=0.06, segs=2)
    m.cyl(0, 2.4, 0, 0.50, 3.2, STEEL, seg=18)
    with m.at(0, 6.4, 0.4, rx=48):
        m.lathe([(0.20, 0), (2.0, 0.5), (3.4, 1.5), (3.5, 1.6), (3.35, 1.62), (1.9, 0.66), (0.20, 0.18)], ("paint", "#dce0d8"), seg=28)
        m.cyl(0, 0.2, 0, 0.06, 2.4, STEEL, seg=10)
        m.sphere(0, 2.6, 0, 0.20, ("glow", "#ff3428", {"emit": 2.6}), seg=12, rings=8)


def glitch_cube(m):
    m.box(0, 0, 0, 1.0, 1.0, 1.0, ("holo", "#2c1a60", {"emit": 1.0}), bevel=0.02, segs=2)
    g1 = ("glow", "#ff4fa0", {"emit": 2.4})
    g2 = ("glow", "#4ef0d8", {"emit": 2.4})
    for a in range(4):
        with m.at(ry=a * 90):
            gm = g1 if a % 2 else g2
            for x in (1, -1):
                m.box(x * 0.5, 0, 0.5, 0.06, 1.06, 0.06, gm)
            for y in (1, -1):
                m.box(0, y * 0.5, 0.5, 1.06, 0.06, 0.06, gm)


def platform(m):
    """Steel construction scaffold platform under rooftop enemy spawn points."""
    m.box(0, 3.3, 0, 2.4, 0.14, 1.8, WOOD_PINE, bevel=0.02, segs=2)
    for x in (1, -1):
        for z in (0.8, -0.8):
            m.cyl(x * 1.1, 0, z, 0.05, 4.3, STEEL, seg=10)
        m.tube([(x * 1.1, 0.2, 0.8), (x * 1.1, 3.2, -0.8)], 0.03, STEEL, seg=8)
    m.tube([(-1.1, 0.3, 0.8), (1.1, 3.1, 0.8)], 0.03, STEEL, seg=8)
    m.box(0, 4.0, 0.8, 2.3, 0.06, 0.06, ("paint", "#daa822"), bevel=0.01, segs=2)


def branch_sign(m):
    """Indonesian emerald-green highway directional gantry sign with glowing golden arrow."""
    m.cyl(0, 0, 0, 0.09, 1.9, STEEL, seg=12)
    m.box(0, 2.4, 0, 2.6, 1.3, 0.12, ("paint", "#127440"), bevel=0.06, segs=2)
    m.box(0, 2.4, 0.065, 2.45, 1.15, 0.02, ("paint", "#eceae4"))
    m.box(0, 2.4, 0.075, 2.35, 1.05, 0.02, ("paint", "#127440"))
    m.profile([(-0.75, 0.12), (0.10, 0.12), (0.10, 0.36), (0.75, 0), (0.10, -0.36), (0.10, -0.12), (-0.75, -0.12)], 0.05, ("glow", "#ffe048", {"emit": 2.2}), bevel=0.01, segs=2, y=2.4, z=0.09)


KITS_REG_NAT_PBR = {
    "jungle_tree": jungle_tree, "palm": palm, "banana": banana, "bamboo": bamboo,
    "fern": fern, "rock": rock, "mossy_rock": mossy_rock, "mushroom": mushroom,
    "mangrove": mangrove, "hill": hill, "log_pile": log_pile, "crystal": crystal,
    "float_rock": float_rock, "rumah_bolon": rumah_bolon, "tongkonan": tongkonan,
    "totem": totem, "boat": boat, "jukung": jukung, "stilt_house": stilt_house, "honai": honai,
    "bali_wall": bali_wall, "penjor": penjor, "meru": meru, "bali_statue": bali_statue,
    "torch": torch, "candi_bentar": candi_bentar, "parasol": parasol, "shipwreck": shipwreck,
    "ore_pile": ore_pile, "mine_truck": mine_truck, "drill_rig": drill_rig,
    "conveyor": conveyor, "container": container, "crane": crane, "crate_stack": crate_stack,
    "fort_wall": fort_wall, "phinisi": phinisi, "coral_a": coral_a, "coral_b": coral_b,
    "seaweed": seaweed, "ice_spike": ice_spike, "ice_rock": ice_rock,
    "ruin_pillar": ruin_pillar, "radar": radar, "glitch_cube": glitch_cube,
    "platform": platform, "branch_sign": branch_sign,
}

SPLIT_SLOTS_REG = {"container": True}
