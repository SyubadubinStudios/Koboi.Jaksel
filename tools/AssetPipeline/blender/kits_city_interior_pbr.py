"""47 realistic PBR environment kits: City/Landmarks/Vehicles (8), Interiors (20), Fair/Cemetery/Java (19).

Every model sits on y=0, faces +Z, uses smooth beveled/Subsurf geometry and procedural Cycles PBR materials.
"""
import math

from bodies_pbr import (
    BRASS, CHROME, GLASS_DARK, GOLD, GUNMETAL, IVORY, LEATHER_BLK, RUBBER_BLK,
    STEEL, realistic_human,
)
from bosses_pbr import _gunungan
from enemies_pbr import BATIK_GRN, LACQUER_RED, PORCELAIN, WOOD_DARK, WOOD_TEAK, ondel
from pbr_bake import TAU

# Architectural PBR palette
CONCRETE = ("concrete", "#96928a", {"scale": 2.2})
CONCRETE_LT = ("concrete", "#c8c2b6", {"scale": 2.2})
CONCRETE_DK = ("concrete", "#5c5a56", {"scale": 2.5})
STUCCO_CREAM = ("concrete", "#dfd7c4", {"scale": 3.0})
STUCCO_WHT = ("concrete", "#ebe6da", {"scale": 3.0})
TERRACOTTA = ("terracotta", "#8f3f26", {"scale": 2.4})
BRICK_BALI = ("terracotta", "#a85438", {"scale": 3.0})
STONE_ANDES = ("stone", "#6a665e", {"scale": 2.5, "moss": 0.25})
STONE_MOSS = ("stone", "#5e6056", {"scale": 2.5, "moss": 0.55})
MARBLE_WHT = ("marble", "#e6e0d4", {"scale": 2.2})
WOOD_PINE = ("wood", "#9e7242", {"scale": 3.5})
BARK = ("bark", "#4e3c2c", {"scale": 2.8})
BARK_DEAD = ("bark", "#342d26", {"scale": 3.0})
BAMBOO = ("bamboo", "#b89e5a", {"scale": 4.0})
GLASS_WIN = ("glass", "#94c4da", {"scale": 3.0})
GLASS_BLU = ("glass", "#243c54", {"scale": 2.5})
WARM_GLOW = ("glow", "#ffd88a", {"emit": 1.6})
COOL_GLOW = ("glow", "#8ceeff", {"emit": 1.8})
LEAF_1 = ("foliage", "#386e2e", {"scale": 3.0})
LEAF_2 = ("foliage", "#2a5426", {"scale": 3.0})
LEAF_3 = ("foliage", "#548a3a", {"scale": 3.0})
PACK_MATS = (
    ("paint", "#c8462c"), ("paint", "#d8a822"), ("paint", "#2e9654"), ("paint", "#2b6eb2"),
    ("paint", "#c43c78"), ("paint", "#e2dfd8"), ("paint", "#d87024"), ("paint", "#6e46a8"),
)


def _rnd(m, a, b):
    return m.rng.uniform(a, b)


def _branchy(m, h, bark_mat, spread, n, r0, seed_dir=0.0):
    m.tube([(0, 0, 0), (0.12 * h * 0.1, h * 0.35, 0.04), (-0.05 * h * 0.3, h * 0.7, 0), (0, h, 0.05)], [r0, r0 * 0.75, r0 * 0.55, r0 * 0.25], bark_mat, seg=12, steps=2)
    tips = []
    for i in range(n):
        a = i / n * TAU + _rnd(m, -0.3, 0.3) + seed_dir
        y = h * _rnd(m, 0.5, 0.95)
        ln = spread * _rnd(m, 0.7, 1.1)
        t = (math.cos(a) * ln, y + ln * _rnd(m, 0.25, 0.6), math.sin(a) * ln)
        m.tube([(0, y, 0), (t[0] * 0.5, y + ln * 0.14, t[2] * 0.5), t], [r0 * 0.42, r0 * 0.26, r0 * 0.06], bark_mat, seg=8, steps=2)
        tips.append(t)
    return tips


# ------------------------------------------------------------ City / Landmarks / Vehicles (8)
def braga(m):
    """Bandung Jalan Braga Dutch-Indies colonial art-deco shophouses with fluted pilasters & warm arched cafes."""
    facades = (STUCCO_CREAM, ("concrete", "#ceb098", {"scale": 3.0}), ("concrete", "#b4c4c8", {"scale": 3.0}))
    awnings = (("cloth", "#7c1e2a"), ("cloth", "#1f5a4a"), ("cloth", "#b07424"))
    for i, wall in enumerate(facades):
        x = (i - 1) * 4.3
        m.box(x, 4.2, -2.2, 4.2, 8.4, 6.0, wall, bevel=0.06, segs=2)
        m.box(x, 8.65, -1.9, 4.5, 0.44, 6.6, STUCCO_WHT, bevel=0.05, segs=2)
        m.cyl(x, 8.8, 0.2, 1.32, 0.55, wall, r2=0.88, seg=18, bevel=0.04)
        for s in (1, -1):
            m.cyl(x + s * 1.9, 0, 1.0, 0.19, 7.8, STUCCO_WHT, seg=14, bevel=0.02)
            m.box(x + s * 0.85, 5.7, 0.85, 0.96, 2.0, 0.10, WARM_GLOW, bevel=0.02, segs=2)
            m.box(x + s * 0.85, 5.7, 0.92, 0.08, 2.05, 0.06, WOOD_DARK)
            m.box(x + s * 0.85, 5.7, 0.92, 0.98, 0.08, 0.06, WOOD_DARK)
        m.box(x, 1.5, 0.87, 3.2, 2.7, 0.10, WARM_GLOW, bevel=0.02, segs=2)
        for k in range(4):
            m.box(x - 1.2 + k * 0.8, 1.5, 0.95, 0.08, 2.75, 0.07, WOOD_DARK)
        m.box(x, 3.3, 1.5, 3.9, 0.12, 1.45, awnings[i], bevel=0.02, segs=2, rx=15)


def warung(m):
    """Authentic Indonesian street Warung Tenda: bamboo poles, blue tarpaulin roof, colorful banner & wooden bench."""
    for x in (1, -1):
        for z in (1.4, -1.4):
            m.cyl(x * 2.0, 0, z, 0.052, 2.55, BAMBOO, seg=10)
    m.box(0, 2.60, 0, 4.6, 0.08, 3.6, ("cloth", "#265ea0", {"rough": 0.72}), bevel=0.02, segs=2, rx=9)
    m.box(0, 1.65, 1.62, 4.3, 1.15, 0.04, ("cloth", "#ece8dc", {"rough": 0.84}), bevel=0.01, segs=2)
    for i, c in enumerate(("#c82666", "#16844c", "#daa61a", "#1e4aa4", "#d64e18")):
        m.box(-1.55 + i * 0.78, 1.72, 1.66, 0.62, 0.42, 0.025, ("paint", c), bevel=0.005, segs=2, rz=(i % 2) * 5 - 2)
        m.box(-1.55 + i * 0.78, 1.30, 1.66, 0.50, 0.12, 0.025, ("paint", "#181a38"))
    m.box(0, 0.45, 0.5, 3.6, 0.08, 0.9, WOOD_TEAK, bevel=0.015, segs=2)
    m.box(0, 0.24, 0.5, 3.4, 0.40, 0.7, WOOD_DARK, bevel=0.015, segs=2)
    m.box(0, 0.30, 1.5, 3.6, 0.08, 0.34, WOOD_TEAK, bevel=0.015, segs=2)
    m.sphere(0, 2.30, 0.4, 0.12, ("glow", "#fff0bc", {"emit": 2.2}), seg=14, rings=10)
    for i in range(5):
        m.cyl(-1.3 + i * 0.6, 0.49, 0.4, 0.13, 0.26, (("paint", "#b82028"), ("porcelain", "#e6eaec"), ("paint", "#daa820"))[i % 3], seg=16, bevel=0.012)


def stall(m):
    """Indonesian night-market striped-canopy fruit & snack stall with warm fairy bulbs."""
    for x in (1, -1):
        for z in (0.9, -0.9):
            m.cyl(x * 1.5, 0, z, 0.045, 2.55, STEEL, seg=10)
    for i in range(8):
        cm = ("cloth", "#c82c48") if i % 2 else ("cloth", "#ece4d4")
        m.box(-1.6 + (i + 0.5) * 0.4, 2.72, 0, 0.40, 0.07, 2.4, cm, bevel=0.01, segs=2, rx=8)
        m.box(-1.6 + (i + 0.5) * 0.4, 2.42, 1.2, 0.38, 0.32, 0.04, cm, bevel=0.008, segs=2)
    m.box(0, 0.50, 0.35, 3.1, 1.0, 1.0, ("paint", "#266ea4", {"wear": 0.4}), bevel=0.03, segs=2)
    fruits = (("paint", "#d87020"), ("foliage", "#529a3a"), ("paint", "#b82830"), ("paint", "#daa822"))
    for i in range(12):
        m.sphere(-1.3 + (i % 6) * 0.52, 1.10, 0.12 + (i // 6) * 0.44, 0.155, fruits[i % 4], seg=12, rings=8)
    for i in range(5):
        m.sphere(-1.4 + i * 0.7, 2.32, 0.9, 0.075, WARM_GLOW, seg=10, rings=7)


def truck(m):
    """Indonesian yellow-cab cargo box truck (Truk Engkel) with steel chassis, ribbed red cargo bed & real spoked wheels."""
    cab = ("car_paint", "#d8981c", {"rough": 0.28, "scale": 2.5})
    bed = ("corrugated", "#9c3826", {"scale": 2.8})
    m.box(0, 1.38, 3.0, 2.2, 1.92, 1.72, cab, bevel=0.14, segs=3)
    m.box(0, 1.78, 3.87, 1.92, 0.76, 0.06, GLASS_DARK, bevel=0.02, segs=2)
    m.box(0, 1.78, -0.9, 2.42, 2.12, 5.6, bed, bevel=0.05, segs=2)
    m.box(0, 1.75, -3.72, 2.0, 1.5, 0.05, ("paint", "#28849e"), bevel=0.02, segs=2)
    m.box(0, 1.92, -3.76, 1.3, 0.40, 0.03, ("paint", "#e2be28"))
    m.box(0, 0.62, -0.3, 1.8, 0.26, 7.4, GUNMETAL, bevel=0.04, segs=2)
    m.box(0, 0.68, 3.92, 2.1, 0.24, 0.16, CHROME, bevel=0.04, segs=2)
    for x in (1, -1):
        m.box(x * 0.80, 0.90, 3.89, 0.34, 0.20, 0.06, ("glow", "#fff0c4", {"emit": 2.0}), bevel=0.02, segs=2)
        for z in (2.9, -1.6, -2.7):
            m.wheel(x * 1.15, 0.48, z, 0.48, 0.30, spokes=6, rim_mat=STEEL, tire_mat=RUBBER_BLK)


def becak(m):
    """Authentic Indonesian Becak cycle rickshaw: crimson cushioned seat, blue curved fenders, yellow folding hood & spoked wheels."""
    red_lth = ("leather", "#a61e26", {"scale": 5.0})
    blue_p = ("car_paint", "#265aa8", {"rough": 0.28, "scale": 4.0})
    hood = ("cloth", "#d8a822", {"rough": 0.78, "scale": 5.0})
    m.box(0, 0.75, 0.55, 1.05, 0.13, 0.70, red_lth, bevel=0.04, segs=2)
    m.box(0, 1.10, 0.20, 1.05, 0.70, 0.11, red_lth, bevel=0.04, segs=2, rx=-10)
    m.box(0, 0.50, 0.75, 1.10, 0.40, 0.52, blue_p, bevel=0.05, segs=3)
    m.tube([(0.52, 0.90, 0.0), (0.50, 1.85, 0.0), (0, 2.05, 0.10), (-0.50, 1.85, 0.0), (-0.52, 0.90, 0.0)], 0.028, CHROME, seg=10)
    m.box(0, 1.98, 0.35, 1.16, 0.055, 1.02, hood, bevel=0.02, segs=2, rx=12)
    for x, z in ((0.55, 0.50), (-0.55, 0.50), (0, -1.0)):
        m.ring(x, 0.36, z, 0.33, 0.032, RUBBER_BLK, rz=90, seg=24, tube=8)
        m.ring(x, 0.36, z, 0.295, 0.012, CHROME, rz=90, seg=24, tube=6)
        for i in range(6):
            a = i / 6 * math.pi
            m.tube([(x, 0.36 + math.sin(a) * 0.29, z + math.cos(a) * 0.29), (x, 0.36 - math.sin(a) * 0.29, z - math.cos(a) * 0.29)], 0.006, STEEL, seg=6)
    m.tube([(0, 0.70, 0.10), (0, 0.60, -0.50), (0, 0.36, -1.0)], 0.028, blue_p, seg=10)
    m.tube([(0, 0.60, -0.55), (0, 1.05, -0.65)], 0.024, CHROME, seg=8)
    m.box(0, 1.08, -0.67, 0.16, 0.06, 0.26, LEATHER_BLK, bevel=0.02, segs=2)


def gedung_sate(m):
    """Bandung's iconic Gedung Sate (ref_architecture_regions.png bottom-left): cream colonial arches, tiered clay roofs & 6-satay spire."""
    m.box(0, 3.2, 0, 34.0, 6.4, 9.0, STUCCO_WHT, bevel=0.10, segs=2)
    m.box(0, 0.45, 0, 34.8, 0.90, 9.6, STONE_ANDES, bevel=0.08, segs=2)
    for i in range(15):
        m.box(-15.4 + i * 2.2, 3.2, 4.54, 1.12, 3.4, 0.12, WARM_GLOW, bevel=0.03, segs=2)
        m.box(-15.4 + i * 2.2 + 1.1, 3.2, 4.66, 0.32, 5.9, 0.28, STUCCO_CREAM, bevel=0.03, segs=2)
    # Tiered Indonesian terracotta clay-tile hipped roofs & central Indo-European pagoda tower
    m.box(0, 7.0, 0, 35.4, 1.3, 10.4, TERRACOTTA, bevel=0.08, segs=2, taper=0.86)
    m.box(0, 9.2, 0, 11.2, 6.0, 10.2, STUCCO_WHT, bevel=0.10, segs=2)
    for i in range(4):
        m.box(-3.3 + i * 2.2, 9.6, 5.14, 1.2, 2.2, 0.10, WARM_GLOW, bevel=0.03, segs=2)
    m.box(0, 12.7, 0, 12.8, 1.5, 11.8, TERRACOTTA, bevel=0.08, segs=2, taper=0.58)
    m.box(0, 14.6, 0, 6.2, 2.6, 6.2, STUCCO_WHT, bevel=0.08, segs=2)
    for i in range(5):
        m.box(-2.0 + i * 1.0, 14.7, 3.14, 0.55, 1.2, 0.08, GLASS_DARK, bevel=0.02, segs=2)
    m.box(0, 16.4, 0, 7.6, 1.4, 7.6, TERRACOTTA, bevel=0.06, segs=2, taper=0.38)
    # Iconic stainless steel skewer & 6 gleaming gilded satay orbs!
    m.cyl(0, 17.0, 0, 0.13, 6.2, STEEL, seg=14)
    for i in range(6):
        m.sphere(0, 18.2 + i * 0.75, 0, 0.34, GOLD, seg=16, rings=10)


def tugu_jogja(m):
    """Yogyakarta's Tugu Pal Putih monument (ref_architecture_regions.png bottom-left): white marble obelisk with gold bands & finial."""
    m.box(0, 0.60, 0, 6.0, 1.2, 6.0, STONE_ANDES, bevel=0.08, segs=2)
    m.box(0, 2.80, 0, 3.4, 3.2, 3.4, MARBLE_WHT, bevel=0.10, segs=2)
    for a in range(4):
        with m.at(0, 2.8, 0, ry=a * 90):
            m.box(0, 0, 1.74, 1.6, 1.8, 0.08, GOLD, bevel=0.02, segs=2)
    m.box(0, 4.60, 0, 3.9, 0.52, 3.9, GOLD, bevel=0.06, segs=2)
    m.box(0, 7.00, 0, 2.3, 4.4, 2.3, MARBLE_WHT, bevel=0.08, segs=2, taper=0.86)
    m.box(0, 9.40, 0, 2.6, 0.42, 2.6, GOLD, bevel=0.05, segs=2)
    m.lathe([(1.0, 9.6), (0.76, 14.0), (1.02, 14.35), (0.32, 16.0), (0.04, 17.4)], MARBLE_WHT, seg=12)
    m.sphere(0, 14.35, 0, 0.82, GOLD, s=(1.2, 0.42, 1.2), seg=20, rings=12)
    m.sphere(0, 17.45, 0, 0.24, GOLD, s=(1.0, 1.6, 1.0), seg=14, rings=10)


def suro_boyo(m):
    """Surabaya's Sura & Baya monument: sculpted bronze-patina shark and saltwater crocodile locked in spiral combat on stone plinth."""
    m.cyl(0, 0, 0, 3.2, 1.25, STONE_ANDES, seg=28, bevel=0.08)
    shark = ("paint", "#4b748e", {"rough": 0.36, "metal": 0.42, "scale": 2.5})
    shark_d = ("paint", "#385a72", {"rough": 0.38, "metal": 0.45})
    croc_m = ("scales", "#44683a", {"scale": 2.8})
    m.tube([(1.6, 1.0, 0), (2.4, 3.0, 0), (1.5, 5.6, 0), (0.3, 7.8, 0), (-0.6, 8.8, 0)], [0.70, 1.05, 1.0, 0.80, 0.14], shark, seg=18, steps=3, subsurf=1)
    m.profile([(0, 0), (1.3, 0.5), (0.2, 1.2)], 0.14, shark_d, bevel=0.03, segs=2, x=2.6, y=4.0)
    m.tube([(1.2, 1.0, 0.4), (3.1, 1.8, 0.4), (3.6, 3.2, 0.5)], [0.30, 0.20, 0.04], shark_d, seg=10)
    m.tube([(-1.6, 1.0, 0), (-2.4, 2.6, 0.2), (-1.6, 4.8, 0.3), (-0.3, 6.6, 0.4), (0.9, 7.3, 0.5)], [0.55, 0.85, 0.80, 0.55, 0.14], croc_m, seg=18, steps=3, subsurf=1)
    for i in range(7):
        m.cyl(-2.9 + i * 0.35, 2.2 + i * 0.72, 0.1, 0.15, 0.48, croc_m, r2=0.02, rz=60 - i * 8, seg=8)
    m.sphere(-0.1, 8.15, 0.55, 0.12, ("glow", "#ffffff", {"emit": 2.0}), seg=10, rings=8)


# ------------------------------------------------------------ Interiors (20)
def store_front(m):
    """Upscale Jakarta mall two-story boutique facade with illuminated window display, glass mezzanine & mannequins."""
    m.box(0, 2.1, -0.3, 7.6, 4.2, 0.32, MARBLE_WHT, bevel=0.04, segs=2)
    m.box(0, 1.65, -0.1, 6.4, 2.9, 0.08, WARM_GLOW, bevel=0.02, segs=2)
    for i in range(3):
        m.box(-2.1 + i * 2.1, 1.65, 0.0, 0.10, 3.0, 0.14, GUNMETAL, bevel=0.015, segs=2)
    m.box(0, 3.65, 0.06, 6.6, 0.85, 0.20, ("paint", "#b83666"), bevel=0.03, segs=2)
    m.box(0, 3.65, 0.18, 4.2, 0.38, 0.05, ("glow", "#ffffff", {"emit": 1.8}), bevel=0.01, segs=2)
    for i, c in enumerate((("cloth", "#2c9888"), ("cloth", "#d4a41c"), ("cloth", "#6e46a8"))):
        with m.at(-2.0 + i * 2.0, 0.15, 0.15):
            m.lathe([(0.24, 0.55), (0.20, 0.95), (0.27, 1.30), (0.08, 1.45)], c, seg=16)
            m.cyl(0, 0, 0, 0.03, 0.60, STEEL, seg=10)
            m.sphere(0, 1.60, 0, 0.12, PORCELAIN, s=(0.9, 1.2, 1.0), seg=14, rings=10)
    m.box(0, 5.8, -0.3, 7.6, 3.2, 0.32, MARBLE_WHT, bevel=0.04, segs=2)
    m.box(0, 5.9, -0.1, 5.2, 1.9, 0.06, ("glow", "#ffe064", {"emit": 1.5}), bevel=0.02, segs=2)
    m.box(0, 5.9, -0.04, 3.4, 0.70, 0.05, ("paint", "#b82028"), bevel=0.01, segs=2)
    m.box(0, 7.3, 0.6, 7.6, 0.14, 1.8, CONCRETE_LT, bevel=0.03, segs=2)
    m.box(0, 7.9, 1.45, 7.6, 1.0, 0.05, GLASS_WIN, bevel=0.01, segs=2)


def pillar(m):
    m.cyl(0, 0, 0, 0.62, 0.35, STONE_ANDES, seg=24, bevel=0.03)
    m.cyl(0, 0.35, 0, 0.46, 9.2, MARBLE_WHT, seg=24, bevel=0.02)
    m.ring(0, 1.0, 0, 0.47, 0.04, ("glow", "#e85488", {"emit": 2.0}), seg=26, tube=8)


def mannequin_stand(m):
    m.cyl(0, 0, 0, 0.55, 0.18, MARBLE_WHT, seg=24, bevel=0.02)
    m.cyl(0, 0.18, 0, 0.50, 0.03, ("glow", "#ff84b2", {"emit": 2.0}), seg=24)
    with m.at(0, 0.20, 0):
        realistic_human(m, skin=PORCELAIN, top_mat=("cloth", "#32385c"), bottom_mat=("cloth", "#bfb09e"), sleeve=0.6, face=False, shoes=False, belt=False)
        m.sphere(0, 1.665, 0, 0.115, PORCELAIN, s=(0.85, 1.12, 0.95), seg=18, rings=12)


def food_table(m):
    m.cyl(0, 0, 0, 0.32, 0.06, STEEL, seg=20, bevel=0.01)
    m.cyl(0, 0.05, 0, 0.05, 0.75, CHROME, seg=14)
    m.cyl(0, 0.80, 0, 0.75, 0.06, WOOD_TEAK, seg=28, bevel=0.015)
    chair = ("plastic", "#b83666", {"rough": 0.35})
    for i in range(3):
        a = i / 3 * TAU
        x, z = math.cos(a) * 1.05, math.sin(a) * 1.05
        m.cyl(x, 0, z, 0.03, 0.45, CHROME, seg=10)
        m.box(x, 0.47, z, 0.42, 0.06, 0.42, chair, bevel=0.02, segs=2, ry=-math.degrees(a))
        m.box(x * 1.17, 0.78, z * 1.17, 0.05, 0.50, 0.42, chair, bevel=0.02, segs=2, ry=-math.degrees(a))
    m.box(0.20, 0.87, 0.10, 0.40, 0.03, 0.30, ("plastic", "#b82028"), bevel=0.008, segs=2)
    m.cyl(-0.20, 0.86, 0.10, 0.06, 0.20, ("paper", "#e6e4dc"), r2=0.075, seg=14)


def vending(m):
    m.box(0, 1.0, 0, 1.12, 2.0, 0.82, ("car_paint", "#b81e28", {"rough": 0.24}), bevel=0.05, segs=3)
    m.box(-0.12, 1.2, 0.41, 0.72, 1.25, 0.04, ("glow", "#fff4dc", {"emit": 1.6}), bevel=0.01, segs=2)
    for r in range(4):
        for c in range(4):
            m.cyl(-0.39 + c * 0.18, 0.68 + r * 0.30, 0.45, 0.055, 0.19, PACK_MATS[(r + c) % 8], seg=12, bevel=0.008)
    m.box(0.40, 1.25, 0.41, 0.20, 0.50, 0.03, GUNMETAL, bevel=0.006, segs=2)
    m.box(0.40, 1.40, 0.43, 0.13, 0.08, 0.02, ("glow", "#4ef5a4", {"emit": 2.2}))
    m.box(-0.10, 0.30, 0.41, 0.60, 0.20, 0.03, GUNMETAL, bevel=0.008, segs=2)


def planter(m):
    m.box(0, 0.30, 0, 1.42, 0.60, 0.62, CONCRETE_LT, bevel=0.05, segs=2)
    m.box(0, 0.55, 0, 1.28, 0.12, 0.48, ("mud", "#3e2e1e"))
    for i in range(12):
        m.tube([(_rnd(m, -0.5, 0.5), 0.55, _rnd(m, -0.15, 0.15)), (_rnd(m, -0.7, 0.7), 1.10, _rnd(m, -0.3, 0.3)), (_rnd(m, -0.9, 0.9), 1.32, _rnd(m, -0.45, 0.45))], [0.05, 0.07, 0.006], LEAF_1 if i % 2 else LEAF_3, seg=6)


def escalator(m):
    m.box(0, 2.6, -1.0, 2.0, 0.60, 9.6, STEEL, bevel=0.04, segs=2, rx=32)
    for i in range(16):
        m.box(0, 0.35 + i * 0.33, 2.9 - i * 0.53, 1.4, 0.12, 0.50, GUNMETAL, bevel=0.015, segs=2)
    for x in (1, -1):
        m.box(x * 0.95, 3.4, -1.0, 0.06, 1.0, 9.6, GLASS_WIN, bevel=0.01, segs=2, rx=32)
        m.box(x * 0.95, 3.95, -1.0, 0.14, 0.10, 9.8, RUBBER_BLK, bevel=0.03, segs=2, rx=32)


def shelf(m):
    m.box(0, 0.95, 0, 2.6, 1.9, 0.12, ("paint", "#dcdde0"), bevel=0.02, segs=2)
    for s in (1, -1):
        for r in range(4):
            y = 0.20 + r * 0.46
            m.box(0, y, s * 0.26, 2.6, 0.05, 0.42, STEEL, bevel=0.008, segs=2)
            m.box(0, y, s * 0.475, 2.6, 0.07, 0.02, ("paint", "#b82032") if r % 2 else ("paint", "#daa820"))
            for c in range(11):
                h = 0.22 + 0.10 * ((c * 7 + r * 3) % 3) / 2
                m.box(-1.17 + c * 0.234, y + 0.03 + h / 2, s * 0.30, 0.19, h, 0.26, PACK_MATS[(c // 2 + r * 3 + (s > 0)) % 8], bevel=0.01, segs=2)
    m.box(0, 2.0, 0, 2.6, 0.22, 0.20, ("paint", "#b82032"), bevel=0.02, segs=2)
    m.box(0, 2.0, 0.11, 1.4, 0.10, 0.02, ("glow", "#ffffff", {"emit": 1.6}))


def freezer(m):
    m.box(0, 1.1, 0, 3.0, 2.2, 0.80, ("paint", "#dce4e8", {"rough": 0.26}), bevel=0.04, segs=3)
    for i in range(3):
        m.box(-0.98 + i * 0.98, 1.12, 0.41, 0.88, 1.80, 0.04, ("glow", "#94e8ff", {"emit": 1.4}), bevel=0.01, segs=2)
        for r in range(4):
            for c in range(4):
                m.box(-1.28 + i * 0.98 + c * 0.20, 0.50 + r * 0.42, 0.45, 0.13, 0.27, 0.06, PACK_MATS[(c + r * 3 + i) % 8], bevel=0.008, segs=2)
        m.box(-0.58 + i * 0.98, 1.10, 0.50, 0.04, 0.70, 0.05, CHROME, bevel=0.01, segs=2)
    m.box(0, 2.35, 0.05, 3.0, 0.30, 0.70, ("paint", "#266eb2"), bevel=0.03, segs=2)


def cashier(m):
    m.box(0, 0.50, 0, 3.4, 1.0, 0.90, ("paint", "#b82032"), bevel=0.04, segs=2)
    m.box(0, 1.04, 0, 3.6, 0.08, 1.05, MARBLE_WHT, bevel=0.02, segs=2)
    m.box(-0.70, 1.35, 0, 0.60, 0.45, 0.10, GUNMETAL, bevel=0.02, segs=2, rx=-12)
    m.box(-0.70, 1.35, 0.06, 0.50, 0.35, 0.02, ("glow", "#4ef5a4", {"emit": 2.0}), rx=-12)
    for i in range(8):
        m.box(0.30 + (i % 4) * 0.28, 1.20 + (i // 4) * 0.20, 0.28, 0.20, 0.16, 0.12, PACK_MATS[i], bevel=0.01, segs=2)
    m.box(0, 2.90, -0.60, 3.6, 0.70, 0.14, ("paint", "#daa820"), bevel=0.02, segs=2)
    m.box(0, 2.90, -0.50, 2.2, 0.30, 0.04, ("paint", "#b82032"))


def locker(m):
    l1 = ("paint", "#5a7268", {"rough": 0.42, "wear": 0.45})
    l2 = ("paint", "#4c625a", {"rough": 0.44, "wear": 0.45})
    for i in range(4):
        m.box(-1.05 + i * 0.70, 1.05, 0, 0.67, 2.10, 0.50, l1 if i % 2 else l2, bevel=0.02, segs=2)
        for k in range(4):
            m.box(-1.05 + i * 0.70, 1.72 - k * 0.07, 0.26, 0.36, 0.025, 0.02, GUNMETAL)
        m.box(-0.82 + i * 0.70, 1.05, 0.27, 0.04, 0.14, 0.04, CHROME, bevel=0.006, segs=2)
    m.box(-0.35, 1.05, 0.42, 0.62, 2.0, 0.03, l2, bevel=0.008, segs=2, ry=30)


def school_desk(m):
    m.box(0, 0.76, 0, 1.25, 0.06, 0.60, WOOD_PINE, bevel=0.015, segs=2)
    m.box(0, 0.62, 0, 1.15, 0.16, 0.50, WOOD_TEAK, bevel=0.01, segs=2)
    for x in (1, -1):
        for z in (0.24, -0.24):
            m.box(x * 0.56, 0.36, z, 0.05, 0.74, 0.05, WOOD_DARK, bevel=0.008, segs=2)
    m.box(0, 0.45, -0.75, 1.10, 0.05, 0.34, WOOD_PINE, bevel=0.012, segs=2)
    m.box(0, 0.78, -0.92, 1.10, 0.36, 0.04, WOOD_PINE, bevel=0.012, segs=2)
    for x in (1, -1):
        m.box(x * 0.48, 0.40, -0.75, 0.05, 0.80, 0.36, WOOD_DARK, bevel=0.008, segs=2)
    m.box(0.25, 0.81, 0.02, 0.24, 0.04, 0.30, ("leather", "#a6242c"), bevel=0.006, segs=2, ry=14)


def blackboard(m):
    m.box(0, 1.9, 0, 4.4, 1.9, 0.08, ("stone", "#224236", {"scale": 4.0}), bevel=0.01, segs=2)
    for s in (1, -1):
        m.box(0, 1.9 + s * 0.98, 0.02, 4.6, 0.10, 0.14, WOOD_TEAK, bevel=0.015, segs=2)
        m.box(s * 2.25, 1.9, 0.02, 0.10, 2.0, 0.14, WOOD_TEAK, bevel=0.015, segs=2)
    for i in range(4):
        m.box(_rnd(m, -0.6, -0.3), 2.5 - i * 0.36, 0.05, _rnd(m, 1.8, 3.0), 0.045, 0.01, ("paper", "#e0ece0"), rz=_rnd(m, -1, 1))


def bookshelf(m):
    m.box(0, 1.2, -0.18, 2.2, 2.4, 0.05, WOOD_DARK, bevel=0.01, segs=2)
    for x in (1, -1):
        m.box(x * 1.1, 1.2, 0, 0.07, 2.4, 0.42, WOOD_TEAK, bevel=0.012, segs=2)
    books = (("leather", "#7c2626"), ("leather", "#284c78"), ("leather", "#325c32"), ("leather", "#a8883c"), ("leather", "#4e325c"))
    for r in range(5):
        m.box(0, 0.05 + r * 0.57, 0, 2.2, 0.06, 0.42, WOOD_TEAK, bevel=0.01, segs=2)
        if r < 4:
            x = -1.0
            while x < 0.95:
                w, h = _rnd(m, 0.06, 0.11), _rnd(m, 0.32, 0.46)
                m.box(x + w / 2, 0.08 + r * 0.57 + h / 2, 0.02, w * 0.92, h, 0.28, m.rng.choice(books), bevel=0.008, segs=2)
                x += w


def office_desk(m):
    m.box(0, 0.76, 0, 2.2, 0.07, 1.0, ("marble", "#e4e0ea"), bevel=0.02, segs=2)
    for x in (1, -1):
        m.box(x * 1.02, 0.38, 0, 0.06, 0.76, 0.90, GUNMETAL, bevel=0.01, segs=2)
    m.box(0, 0.50, 0.42, 2.0, 0.50, 0.05, ("paint", "#3c4260"), bevel=0.01, segs=2)
    for x in (-0.45, 0.45):
        m.box(x, 1.20, 0.10, 0.80, 0.48, 0.05, GUNMETAL, bevel=0.012, segs=2)
        m.box(x, 1.20, 0.13, 0.74, 0.42, 0.02, COOL_GLOW if x > 0 else ("glow", "#ff5874", {"emit": 1.8}))
        m.cyl(x, 0.80, 0.08, 0.03, 0.20, STEEL, seg=10)
    m.cyl(0.95, 0.80, -0.20, 0.05, 0.13, PORCELAIN, seg=14)
    m.box(0, 1.00, -0.95, 0.60, 0.70, 0.08, LEATHER_BLK, bevel=0.03, segs=2)
    m.box(0, 0.55, -0.75, 0.60, 0.08, 0.55, LEATHER_BLK, bevel=0.03, segs=2)


def server_rack(m):
    m.box(0, 1.25, 0, 1.20, 2.50, 0.90, GUNMETAL, bevel=0.03, segs=2)
    leds = (("glow", "#4ef5a4", {"emit": 2.2}), ("glow", "#ff526e", {"emit": 2.2}), ("glow", "#4ee0ff", {"emit": 2.2}))
    for i in range(10):
        m.box(0, 0.30 + i * 0.22, 0.46, 1.05, 0.17, 0.03, ("gunmetal", "#2c3248"), bevel=0.006, segs=2)
        for k in range(5):
            m.box(-0.40 + k * 0.10, 0.30 + i * 0.22, 0.485, 0.05, 0.04, 0.012, leds[(i * 3 + k) % 3])


def holo_panel(m):
    m.box(0, 0.90, 0, 2.6, 1.5, 0.03, ("holo", "#2478b8", {"emit": 1.2}), bevel=0.01, segs=2)
    m.box(0, 1.68, 0, 2.7, 0.06, 0.05, COOL_GLOW, bevel=0.01, segs=2)
    m.box(0, 0.12, 0, 2.7, 0.06, 0.05, COOL_GLOW, bevel=0.01, segs=2)
    for i in range(6):
        h = 0.20 + 0.70 * ((i * 5) % 7) / 7
        m.box(-0.95 + i * 0.26, 0.25 + h / 2, 0.03, 0.17, h, 0.02, ("glow", "#ff4fa0", {"emit": 2.0}) if i % 2 else COOL_GLOW)
    m.ring(0.85, 1.0, 0.03, 0.30, 0.035, ("glow", "#ffd23a", {"emit": 2.0}), rx=90, arc=0.75, seg=24, tube=8)


def turnstile(m):
    for x in (-0.90, 0.90):
        m.box(x, 0.55, 0, 0.32, 1.10, 1.70, STEEL, bevel=0.06, segs=3)
        m.box(x, 1.12, 0.20, 0.26, 0.04, 0.90, GLASS_DARK, bevel=0.01, segs=2)
        m.box(x, 1.15, 0.45, 0.17, 0.02, 0.20, COOL_GLOW)
        m.box(x, 0.80, 0.86, 0.18, 0.18, 0.02, ("glow", "#ff3434", {"emit": 2.2}))
    m.box(0, 0.75, 0, 1.4, 0.60, 0.04, ("glass", "#e88890"), bevel=0.01, segs=2)


def mrt_train(m):
    """Sleek Jakarta MRT Ratangga stainless & blue metro car with illuminated passenger windows."""
    body = ("car_paint", "#dce2e8", {"rough": 0.20, "metal": 0.48, "scale": 2.0})
    m.box(0, 2.0, 0, 2.7, 3.1, 19.0, body, bevel=0.26, segs=3)
    for x in (1, -1):
        m.box(x * 1.37, 2.4, 0, 0.05, 0.90, 18.0, GLASS_DARK, bevel=0.02, segs=2)
        m.box(x * 1.38, 1.3, 0, 0.04, 0.26, 18.4, ("car_paint", "#225ab0"))
        m.box(x * 1.38, 1.08, 0, 0.04, 0.10, 18.4, COOL_GLOW)
        for i in range(5):
            m.box(x * 1.39, 1.9, -7.4 + i * 3.7, 0.04, 2.3, 1.4, WARM_GLOW, bevel=0.02, segs=2)
            m.box(x * 1.41, 1.9, -7.4 + i * 3.7, 0.04, 2.3, 0.08, GUNMETAL)
    m.box(0, 2.5, 9.50, 2.2, 1.1, 0.12, GLASS_DARK, bevel=0.04, segs=2)
    for x in (1, -1):
        m.box(x * 0.85, 1.0, 9.52, 0.50, 0.14, 0.06, ("glow", "#fff4dc", {"emit": 2.2}), bevel=0.02, segs=2)


def reactor(m):
    """Corporate headquarters plasma containment reactor column with metallic stabilizer rings & support struts."""
    m.cyl(0, 0, 0, 3.4, 0.70, GUNMETAL, seg=28, bevel=0.08)
    m.cyl(0, 0.70, 0, 1.2, 7.6, ("glow", "#ff4898", {"emit": 2.6}), seg=24)
    for i in range(4):
        m.ring(0, 1.6 + i * 1.9, 0, 2.2 + 0.4 * (i % 2), 0.20, CHROME, seg=32, tube=10)
    for i in range(6):
        a = i / 6 * TAU
        m.tube([(math.cos(a) * 3.1, 0.5, math.sin(a) * 3.1), (math.cos(a) * 3.3, 4.0, math.sin(a) * 3.3), (math.cos(a) * 1.4, 8.6, math.sin(a) * 1.4)], 0.19, STEEL, seg=10)
    m.cyl(0, 8.2, 0, 1.8, 0.80, GUNMETAL, seg=28, bevel=0.08)


# ------------------------------------------------------------ Fair / Cemetery / Java (19)
def balloon_booth(m):
    m.box(0, 1.4, -0.9, 3.6, 2.8, 0.12, ("paint", "#2644b4"), bevel=0.02, segs=2)
    m.box(0, 0.5, 0.6, 3.6, 1.0, 0.50, ("paint", "#c82c48"), bevel=0.03, segs=2)
    for r in range(4):
        for c in range(7):
            m.sphere(-1.44 + c * 0.48, 0.9 + r * 0.5, -0.75, 0.19, PACK_MATS[(r * 2 + c) % 8], s=(0.9, 1.1, 0.9), seg=12, rings=8)
    m.box(0, 3.0, 0, 4.0, 0.10, 2.4, ("cloth", "#daa822"), bevel=0.02, segs=2, rx=10)
    for i in range(9):
        m.sphere(-1.8 + i * 0.45, 2.85, 1.2, 0.07, WARM_GLOW if i % 2 else ("glow", "#ff4fa0", {"emit": 2.0}), seg=10, rings=7)


def lampion_pole(m):
    m.cyl(0, 0, 0, 0.07, 4.6, WOOD_DARK, seg=12)
    m.tube([(-1.5, 4.2, 0), (0, 4.4, 0), (1.5, 4.2, 0)], 0.04, WOOD_DARK, seg=10)
    for x, c in ((-1.4, "#ff3b3b"), (0, "#ffcf3a"), (1.4, "#ff4fa0")):
        y = 3.75 + (0.10 if x == 0 else 0)
        m.sphere(x, y, 0.05, 0.30, ("glow", c, {"emit": 2.0}), s=(1, 0.85, 1), seg=16, rings=10)
        m.cyl(x, y + 0.23, 0.05, 0.12, 0.07, GOLD, seg=12)
        m.cyl(x, y - 0.45, 0.05, 0.015, 0.20, GOLD, r2=0.03, seg=8)


def ferris_wheel(m):
    """Illuminated Pasar Malam Ferris Wheel with glowing pink/gold rim trusses & 12 pastel passenger gondolas."""
    for z in (1.2, -1.2):
        m.ring(0, 11, z, 9.0, 0.16, ("glow", "#ff4fa0", {"emit": 2.0}), rx=90, seg=48, tube=8)
        m.ring(0, 11, z, 5.0, 0.10, ("glow", "#ffd23a", {"emit": 1.8}), rx=90, seg=36, tube=6)
        for i in range(12):
            a = i / 12 * TAU
            m.tube([(0, 11, z), (math.cos(a) * 9.0, 11 + math.sin(a) * 9.0, z)], 0.09, STEEL, seg=8)
        for x in (1, -1):
            m.tube([(x * 5.0, 0, z * 2.0), (0, 11, z)], 0.30, ("paint", "#30407a"), seg=10)
    m.cyl(0, 11, -1.8, 0.80, 3.6, GOLD, rx=90, seg=22, bevel=0.06)
    for i in range(12):
        a = i / 12 * TAU
        x, y = math.cos(a) * 9.0, 11 + math.sin(a) * 9.0
        m.box(x, y - 1.1, 0, 1.3, 1.1, 1.7, PACK_MATS[i % 5], bevel=0.12, segs=2)
        m.box(x, y - 0.1, 0, 1.5, 0.16, 1.9, STUCCO_WHT, bevel=0.04, segs=2)


def carousel(m):
    """Night-market Komidi Putar carousel with striped canvas tent roof, brass poles & sculpted porcelain horses."""
    m.cyl(0, 0, 0, 4.2, 0.45, GOLD, seg=32, bevel=0.04)
    m.cyl(0, 0.45, 0, 1.0, 3.6, STUCCO_WHT, seg=20)
    for i in range(16):
        a = (i + 0.5) / 16 * TAU
        m.tube([(math.cos(a) * 4.3, 3.9, math.sin(a) * 4.3), (0, 6.0, 0)], [0.86, 0.12], ("cloth", "#c83258") if i % 2 else STUCCO_WHT, seg=8)
        m.sphere(math.cos(a) * 4.5, 3.6, math.sin(a) * 4.5, 0.14, WARM_GLOW if i % 2 else COOL_GLOW, seg=10, rings=7)
    for i in range(8):
        a = i / 8 * TAU
        x, z = math.cos(a) * 3.0, math.sin(a) * 3.0
        m.cyl(x, 0.45, z, 0.05, 3.5, BRASS, seg=10)
        hm = PORCELAIN if i % 2 else ("porcelain", "#5c3c8a")
        with m.at(x, 1.5 + 0.3 * (i % 2), z, ry=-math.degrees(a)):
            m.tube([(0, 0, -0.6), (0, 0.08, 0), (0, 0.08, 0.5), (0, 0.70, 0.85)], [0.25, 0.33, 0.30, 0.17], hm, seg=12, steps=2)
            m.sphere(0, 0.80, 1.05, 0.20, hm, s=(0.8, 0.8, 1.6), seg=12, rings=8)
            for lx, lz in ((0.16, -0.45), (-0.16, -0.45), (0.16, 0.42), (-0.16, 0.42)):
                m.tube([(lx, 0, lz), (lx, -0.75, lz + 0.15)], [0.09, 0.05], hm, seg=8)
            m.box(0, 0.36, 0, 0.42, 0.14, 0.50, ("leather", "#c42c48"), bevel=0.04, segs=2)


def ghost_house(m):
    """Pasar Malam Rumah Hantu (Haunted House) facade with sculpted giant skull entrance & eerie emerald windows."""
    m.box(0, 3.4, -2.0, 11.0, 6.8, 5.0, ("wood", "#342442"), bevel=0.08, segs=2)
    m.profile([(-6.0, 6.6), (6.0, 6.6), (4.0, 9.0), (1.0, 8.0), (0, 10.4), (-1.6, 8.2), (-4.0, 9.4)], 5.4, ("wood", "#1c1226"), bevel=0.06, segs=2, z=-2.0)
    m.sphere(0, 5.4, 0.60, 1.70, IVORY, s=(1.0, 1.1, 0.62), seg=22, rings=14)
    for x in (1, -1):
        m.sphere(x * 0.65, 5.7, 1.50, 0.42, ("glow", "#ff3428", {"emit": 2.6}), s=(1, 1, 0.4), seg=14, rings=10)
        for y in (2.2, 5.0):
            m.box(x * 4.0, y, 0.55, 1.5, 1.6, 0.10, ("glow", "#68ffa4", {"emit": 1.6}), bevel=0.02, segs=2)
            m.box(x * 4.0, y, 0.62, 0.12, 1.7, 0.08, GUNMETAL)
            m.box(x * 4.0, y, 0.62, 1.6, 0.12, 0.08, GUNMETAL)
    m.box(0, 1.7, 0.60, 2.6, 3.4, 0.12, ("stone", "#0e0a12"))
    for i in range(7):
        m.cyl(-1.1 + i * 0.37, 3.4, 0.70, 0.16, 0.65, IVORY, r2=0.015, rx=180, seg=8)


def gravestone(m):
    """Weathered mossy Indonesian Nisan gravestone & stone tomb border."""
    m.box(0, 0.08, -0.60, 1.0, 0.16, 2.1, STONE_MOSS, bevel=0.03, segs=2)
    m.box(0, 0.20, -0.60, 0.62, 0.12, 1.7, ("mud", "#4a3e30"))
    m.profile([(-0.36, 0), (0.36, 0), (0.36, 0.80), (0.20, 1.06), (0, 1.16), (-0.20, 1.06), (-0.36, 0.80)], 0.15, ("stone", "#989a8e", {"moss": 0.4}), bevel=0.02, segs=2, y=0.05, z=0.35, rz=_rnd(m, -4, 4))
    m.box(0, 0.75, 0.44, 0.42, 0.04, 0.015, STONE_ANDES)
    m.box(0, 0.62, 0.44, 0.34, 0.04, 0.015, STONE_ANDES)


def tomb(m):
    """Tiered Javanese heritage mausoleum pavilion with clay roof & carved stone nisan."""
    for i, (w, h) in enumerate(((3.0, 0.30), (2.5, 0.35), (2.0, 0.40))):
        m.box(0, (0.15, 0.47, 0.85)[i], 0, w, h, w * 1.35, (STONE_ANDES, STONE_MOSS, CONCRETE_LT)[i], bevel=0.03, segs=2)
    for x in (1, -1):
        for z in (1.7, -1.7):
            m.cyl(x * 1.35, 0, z, 0.10, 2.7, CONCRETE_LT, seg=12, bevel=0.015)
    m.box(0, 2.95, 0, 3.4, 0.65, 4.2, TERRACOTTA, bevel=0.05, segs=2, taper=0.30)
    m.profile([(-0.26, 0), (0.26, 0), (0.30, 0.60), (0, 0.90), (-0.30, 0.60)], 0.13, MARBLE_WHT, bevel=0.02, segs=2, y=1.0, z=1.0)


def kamboja(m):
    """Twisted cemetery Frangipani (Kamboja) tree with pale grey branches, dark leaves & white-gold blossoms."""
    for t in _branchy(m, 2.4, ("bark", "#7e786c", {"scale": 3.5}), 1.3, 8, 0.20):
        for k in range(5):
            m.tube([t, (t[0] + _rnd(m, -0.45, 0.45), t[1] + _rnd(m, 0, 0.40), t[2] + _rnd(m, -0.45, 0.45))], [0.085, 0.012], LEAF_2, seg=6)
        for k in range(3):
            m.sphere(t[0] + _rnd(m, -0.25, 0.25), t[1] + _rnd(m, 0.10, 0.35), t[2] + _rnd(m, -0.25, 0.25), 0.085, ("paper", "#f4ecd4") if k else ("paint", "#e8be4a"), s=(1, 0.6, 1), seg=8, rings=6)


def dead_tree(m):
    for t in _branchy(m, 4.6, BARK_DEAD, 2.0, 9, 0.32):
        for k in range(3):
            m.tube([t, (t[0] * 1.2 + _rnd(m, -0.5, 0.5), t[1] + _rnd(m, 0.2, 0.9), t[2] * 1.2 + _rnd(m, -0.5, 0.5))], [0.032, 0.005], BARK_DEAD, seg=6)


def iron_fence(m):
    for i in range(13):
        m.cyl(-3.0 + i * 0.5, 0, 0, 0.028, 1.9, GUNMETAL, seg=8)
        m.cyl(-3.0 + i * 0.5, 1.9, 0, 0.055, 0.22, GUNMETAL, r2=0.004, seg=8)
    for y in (0.35, 1.60):
        m.box(0, y, 0, 6.2, 0.06, 0.06, GUNMETAL, bevel=0.01, segs=2)


def gapura(m):
    """Grand Indonesian neighborhood/festival Gapura archway with brick columns, gold relief & curving clay roof."""
    for x in (1, -1):
        m.box(x * 5.4, 0.40, 0, 2.2, 0.80, 2.0, STONE_ANDES, bevel=0.05, segs=2)
        m.box(x * 5.4, 3.00, 0, 1.4, 4.6, 1.3, BRICK_BALI, bevel=0.04, segs=2)
        for i in range(3):
            m.box(x * 5.4, 1.6 + i * 1.3, 0.67, 1.0, 0.70, 0.06, GOLD, bevel=0.02, segs=2)
        m.box(x * 5.4, 5.60, 0, 2.0, 0.50, 1.8, STUCCO_CREAM, bevel=0.04, segs=2)
        m.cyl(x * 5.4, 5.85, 0, 0.70, 1.5, TERRACOTTA, r2=0.06, seg=6)
    m.box(0, 6.40, 0, 9.6, 1.1, 0.60, ("paint", "#145e42"), bevel=0.05, segs=2)
    m.box(0, 6.40, 0.33, 7.0, 0.42, 0.04, ("glow", "#ffe490", {"emit": 1.8}))
    m.profile([(-5.6, 0), (5.6, 0), (4.4, 0.8), (1.4, 1.2), (0, 2.0), (-1.4, 1.2), (-4.4, 0.8)], 1.0, TERRACOTTA, bevel=0.06, segs=2, y=7.0)


def beringin(m):
    """Sacred monumental Indonesian Banyan (Pohon Beringin) with buttress trunk, broad layered canopy & hanging aerial roots."""
    m.tube([(0, 0, 0), (0.2, 2.0, 0), (0, 4.4, 0.1)], [1.5, 1.1, 1.0], BARK, seg=14, steps=2)
    for i in range(14):
        a = i / 14 * TAU
        r = _rnd(m, 0.9, 1.5)
        m.tube([(math.cos(a) * r * 1.3, 0, math.sin(a) * r * 1.3), (math.cos(a) * r * 0.8, 2.2, math.sin(a) * r * 0.8), (math.cos(a) * 0.7, 4.6, math.sin(a) * 0.7)], [0.28, 0.16, 0.22], BARK, seg=8)
    for i in range(14):
        a, r = i * 2.399, 0.8 + 3.4 * math.sqrt(i / 14)
        m.canopy(math.cos(a) * r, 6.2 + _rnd(m, -0.4, 1.2) - r * 0.18, math.sin(a) * r, _rnd(m, 1.6, 2.2), (LEAF_2, LEAF_1, LEAF_3)[i % 3], s=(1.0, 0.70, 1.0), clusters=28)
    for i in range(26):
        a, r = i * 1.7, _rnd(m, 1.6, 4.4)
        y = 5.6 - r * 0.15
        m.tube([(math.cos(a) * r, y, math.sin(a) * r), (math.cos(a) * r * 1.02, y - _rnd(m, 1.4, 4.6), math.sin(a) * r)], [0.036, 0.012], ("bark", "#5e4e38"), seg=6)


def umbul(m):
    """Curved bamboo Indonesian festival pennant banner (Umbul-Umbul)."""
    m.tube([(0, 0, 0), (0.05, 3.0, 0), (0.30, 5.4, 0), (0.95, 6.3, 0)], [0.05, 0.045, 0.035, 0.015], BAMBOO, seg=8, steps=2)
    cm = m.rng.choice((("cloth", "#c82c48"), ("cloth", "#daa822"), ("cloth", "#2684b4")))
    m.profile([(0.08, 1.7), (0.75, 1.9), (0.85, 3.4), (1.10, 4.8), (0.95, 6.1), (0.36, 5.4), (0.12, 3.2)], 0.03, cm, bevel=0.006, segs=2)
    m.profile([(0.20, 2.2), (0.55, 2.3), (0.68, 3.5), (0.85, 4.7), (0.50, 4.8), (0.28, 3.3)], 0.045, ("cloth", "#ece4d4"), bevel=0.005, segs=2)


def ondel_statue(m):
    """Festive white-masked Betawi Ondel-Ondel street monument on carved stone pedestal."""
    m.box(0, 0.25, 0, 2.2, 0.50, 1.8, STONE_ANDES, bevel=0.05, segs=2)
    with m.at(0, 0.40, 0, s=2.0):
        ondel(m, PORCELAIN, ("batik", "#a81e54", {"scale": 10.0, "accent": "#e0b034"}), GOLD)


def pillar_java(m):
    """Carved Javanese Pendopo teak column with gilded gold relief collars & stepped stone base."""
    m.box(0, 0.25, 0, 1.0, 0.50, 1.0, STONE_ANDES, bevel=0.05, segs=2)
    m.box(0, 2.50, 0, 0.42, 4.2, 0.42, WOOD_TEAK, bevel=0.05, segs=2)
    for y in (0.75, 2.60, 4.30):
        m.box(0, y, 0, 0.52, 0.34, 0.52, GOLD, bevel=0.04, segs=2)
    m.box(0, 4.75, 0, 1.3, 0.24, 1.3, WOOD_DARK, bevel=0.04, segs=2)
    m.box(0, 5.00, 0, 1.8, 0.20, 1.8, GOLD, bevel=0.03, segs=2)


def joglo(m):
    """Traditional Javanese Joglo pavilion (ref_architecture_regions.png bottom-right): carved teak columns, terracotta tajug roof & warm screen."""
    m.box(0, 0.35, 0, 13.0, 0.70, 11.0, STONE_ANDES, bevel=0.08, segs=2)
    for x in (-5.0, -1.8, 1.8, 5.0):
        for z in (-4.0, 4.0):
            m.cyl(x, 0.70, z, 0.17, 3.6, WOOD_TEAK, seg=14, bevel=0.02)
            m.cyl(x, 0.70, z, 0.27, 0.32, GOLD, seg=14, bevel=0.02)
    m.box(0, 4.80, 0, 14.4, 1.15, 12.2, TERRACOTTA, bevel=0.08, segs=2, taper=0.62)
    m.box(0, 6.60, 0, 8.4, 2.65, 6.8, TERRACOTTA, bevel=0.08, segs=2, taper=0.36)
    m.box(0, 8.05, 0, 3.6, 0.32, 0.52, GOLD, bevel=0.05, segs=2)
    m.box(0, 2.30, -3.9, 9.4, 3.2, 0.14, WOOD_DARK, bevel=0.02, segs=2)
    for i in range(5):
        m.box(-3.6 + i * 1.8, 2.4, -3.80, 1.3, 2.4, 0.05, WARM_GLOW, bevel=0.01, segs=2)
        m.box(-3.6 + i * 1.8, 2.4, -3.76, 0.10, 2.4, 0.05, WOOD_DARK)


def lantern_java(m):
    """Javanese Kraton hexagonal teak-and-brass street lantern."""
    m.box(0, 0.20, 0, 0.60, 0.40, 0.60, STONE_ANDES, bevel=0.04, segs=2)
    m.cyl(0, 0.40, 0, 0.07, 1.50, WOOD_DARK, seg=12)
    m.cyl(0, 1.90, 0, 0.24, 0.50, WARM_GLOW, seg=6)
    for i in range(6):
        a = i / 6 * TAU
        m.box(math.cos(a) * 0.25, 2.15, math.sin(a) * 0.25, 0.036, 0.54, 0.036, WOOD_DARK)
    m.cyl(0, 2.42, 0, 0.44, 0.32, TERRACOTTA, r2=0.05, seg=6)
    m.sphere(0, 2.76, 0, 0.065, GOLD, seg=10, rings=7)


def gunungan(m):
    """Standing monument Javanese Gunungan mandala on carved volcanic stone base."""
    m.box(0, 0.15, 0, 1.2, 0.30, 0.70, STONE_ANDES, bevel=0.04, segs=2)
    with m.at(0, 0.30, 0, s=(1.5, 1.5, 1.8)):
        _gunungan(m, WOOD_DARK, GOLD, LACQUER_RED)


def gamelan(m):
    """Carved teak & hammered-bronze Javanese Gamelan gong rack and Bonang kettle row."""
    m.box(0, 0.34, 0.10, 2.3, 0.50, 0.62, WOOD_TEAK, bevel=0.05, segs=2)
    m.box(0, 0.34, 0.43, 1.9, 0.26, 0.03, GOLD, bevel=0.01, segs=2)
    for i in range(6):
        x = -0.92 + i * 0.37
        with m.at(x, 0, 0.10):
            m.lathe([(0.13, 0.58), (0.17, 0.60), (0.16, 0.74), (0.07, 0.77), (0.05, 0.83), (0.005, 0.84)], BRASS, seg=18)
    for x in (1, -1):
        m.box(x * 1.05, 0.72, -0.32, 0.12, 1.44, 0.14, WOOD_TEAK, bevel=0.03, segs=2)
        m.sphere(x * 1.05, 1.50, -0.32, 0.09, GOLD, seg=12, rings=8)
    m.box(0, 1.40, -0.32, 2.3, 0.12, 0.14, WOOD_TEAK, bevel=0.03, segs=2)
    for x, r in ((-0.50, 0.40), (0.48, 0.33)):
        m.cyl(x, 0.88, -0.36, r, 0.09, BRASS, rx=90, seg=24, bevel=0.015)
        m.sphere(x, 0.88, -0.26, r * 0.26, GOLD, s=(1, 1, 0.6), seg=14, rings=10)


KITS_CITY_INT_PBR = {
    "braga": braga, "warung": warung, "stall": stall, "truck": truck, "becak": becak,
    "gedung_sate": gedung_sate, "tugu_jogja": tugu_jogja, "suro_boyo": suro_boyo,
    "store_front": store_front, "pillar": pillar, "mannequin_stand": mannequin_stand,
    "food_table": food_table, "vending": vending, "planter": planter, "escalator": escalator,
    "shelf": shelf, "freezer": freezer, "cashier": cashier, "locker": locker,
    "school_desk": school_desk, "blackboard": blackboard, "bookshelf": bookshelf,
    "office_desk": office_desk, "server_rack": server_rack, "holo_panel": holo_panel,
    "turnstile": turnstile, "mrt_train": mrt_train, "reactor": reactor,
    "balloon_booth": balloon_booth, "lampion_pole": lampion_pole, "ferris_wheel": ferris_wheel,
    "carousel": carousel, "ghost_house": ghost_house, "gravestone": gravestone, "tomb": tomb,
    "kamboja": kamboja, "dead_tree": dead_tree, "iron_fence": iron_fence, "gapura": gapura,
    "beringin": beringin, "umbul": umbul, "ondel_statue": ondel_statue,
    "pillar_java": pillar_java, "joglo": joglo, "lantern_java": lantern_java,
    "gunungan": gunungan, "gamelan": gamelan,
}
