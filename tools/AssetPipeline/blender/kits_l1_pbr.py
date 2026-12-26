"""Realistic PBR Level 1 Sudirman environment architecture, vehicles, Monas, JPO, trees & street props.

Every kit matches kits.py bounding footprints and +Z road-facing orientation while replacing low-poly boxes
with Subsurf sculpted geometry and baked Cycles PBR textures (albedo, normal, ORM, emissive).
"""
import math

from pbr_bake import RModel, TAU

# Grounded realistic architectural & automotive PBR material presets
CONCRETE = ("concrete", "#8d8880", {"scale": 0.45})
CONCRETE_DK = ("concrete", "#4e4d4b", {"scale": 0.55})
CONCRETE_LT = ("concrete", "#b4aea4", {"scale": 0.45})
GRANITE_DK = ("concrete", "#36383d", {"scale": 0.65})
MARBLE = ("marble", "#dfd8cb", {"scale": 0.25})
MARBLE_LT = ("marble", "#e9e3d8", {"scale": 0.22})
ALUM = ("steel", "#9fa7b0", {"rough": 0.28, "scale": 0.8})
STEEL_DK = ("gunmetal", "#2a2e35", {"rough": 0.36, "scale": 1.2, "wear": 0.35})
CHROME = ("chrome", "#d4dae2", {"rough": 0.12, "scale": 2.0})
GOLD_FLAME = ("gold", "#d8a428", {"rough": 0.18, "scale": 1.5})
GOLD_GLOW = ("glow", "#ffc846", {"emit": 1.8})
CORR_STEEL = ("corrugated", "#767b82", {"scale": 1.4})
CORR_BLUE = ("corrugated", "#3c5468", {"scale": 1.4})
CORR_RED = ("corrugated", "#7c2e28", {"scale": 1.4})
GLASS_TWR = ("glass", "#182838", {"scale": 0.35})
GLASS_CAR = ("glass", "#0f1720", {"scale": 1.8})
RUBBER = ("rubber", "#17181c", {"scale": 2.5})
WOOD_CART = ("walnut", "#5a3a22", {"scale": 1.5})
BARK = ("bark", "#3d3024", {"scale": 0.7})
LEAF_MAIN = ("foliage", "#2d5228", {"scale": 1.2})
LEAF_BRIGHT = ("foliage", "#3f6a32", {"scale": 1.2})

WIN_WARM = ("glow", "#ffcf82", {"emit": 1.9})
WIN_COOL = ("glow", "#9fd0f0", {"emit": 1.5})
HEADLIGHT = ("glow", "#fff2d2", {"emit": 3.0})
TAILLIGHT = ("glow", "#ff2620", {"emit": 2.8})
AMBER_LT = ("glow", "#ff981e", {"emit": 2.8})
RED_BEACON = ("glow", "#ff2c24", {"emit": 3.2})
CYAN_NEON = ("glow", "#48d8f0", {"emit": 2.2})


def _oval_xz(z, half_x, y0, y1, power=4.5, k=20):
    """Smooth super-ellipse cross-section perpendicular to Z for sculpted vehicles."""
    out = []
    ym, yh = (y0 + y1) / 2, (y1 - y0) / 2
    for i in range(k):
        a = i / k * TAU
        c, d = math.cos(a), math.sin(a)
        out.append((half_x * math.copysign(abs(c) ** (2 / power), c), ym + yh * math.copysign(abs(d) ** (2 / power), d), z))
    return out


# ---------------------------------------------------------------- Skyscrapers & Ruko
def tower_a(m):
    """Realistic Jakarta Sudirman curved-glass skyscraper tower with granite podium, fins & spire (ref_sudirman_kits.png)."""
    # 1) Grounded granite podium base with recessed glass lobby & entrance canopy
    m.box(0, 2.2, 0, 16.8, 4.4, 16.8, GRANITE_DK, bevel=0.14, segs=2)
    m.box(0, 4.6, 0, 17.2, 0.55, 17.2, CONCRETE_LT, bevel=0.08, segs=2)
    m.box(0, 2.0, 8.25, 9.6, 3.6, 0.5, WIN_WARM, bevel=0.04, segs=2)
    for i in range(5):
        m.box(-4.8 + i * 2.4, 2.1, 8.5, 0.45, 4.0, 0.55, GRANITE_DK, bevel=0.05, segs=2)
    # Cantilevered glass-and-aluminum lobby canopy
    m.box(0, 3.9, 9.6, 10.6, 0.25, 2.4, ALUM, bevel=0.05, segs=2)
    m.box(0, 3.74, 9.4, 9.8, 0.10, 1.8, WIN_WARM, bevel=0.02, segs=2)

    # 2) Sculpted curved-bow glass curtain wall main shaft (4.5m -> 52m)
    def tower_ring(y, rx, rz):
        pts = []
        for i in range(20):
            a = i / 20 * TAU
            c, s = math.cos(a), math.sin(a)
            # Architectural rounded-square / bow-front floorplate
            px = rx * math.copysign(abs(c) ** 0.45, c)
            pz = rz * math.copysign(abs(s) ** 0.55, s)
            pts.append((px, y, pz))
        return pts

    m.loft([tower_ring(4.5, 7.6, 7.6), tower_ring(52.0, 7.5, 7.5)], GLASS_TWR, subsurf=0)

    # Horizontal aluminum spandrel floor bands & scattered realistically lit office strips (12 stories)
    rng = m.rng
    for fl in range(12):
        y = 7.6 + fl * 3.7
        m.box(0, y, 0, 15.6, 0.48, 15.6, ALUM, bevel=0.06, segs=2)
        # Scattered illuminated office bays recessed cleanly between mullions on all 4 facades
        for face_rot in (0, 90, 180, 270):
            with m.at(0, 0, 0, ry=face_rot):
                for bay in range(-2, 3):
                    if rng.random() < 0.44:
                        mat_w = WIN_WARM if rng.random() < 0.72 else WIN_COOL
                        m.box(bay * 2.55, y + 1.85, 7.56, 2.05, 2.45, 0.14, mat_w, bevel=0.03, segs=2)

    # Vertical sculpted stone & brushed-aluminum structural pilasters framing corners & center ribs
    for x in (-7.65, -4.2, 4.2, 7.65):
        for z in (-7.65, 7.65):
            m.box(x, 28.5, z, 0.75, 48.0, 0.75, CONCRETE_LT, bevel=0.08, segs=2)
    for z in (-4.2, 4.2):
        for x in (-7.65, 7.65):
            m.box(x, 28.5, z, 0.75, 48.0, 0.75, CONCRETE_LT, bevel=0.08, segs=2)

    # 3) Architectural stepped mechanical crown, rooftop fin louvers & spire
    m.box(0, 53.2, 0, 14.2, 2.4, 14.2, ALUM, bevel=0.14, segs=2)
    m.box(0, 56.2, 0, 10.6, 4.2, 10.6, GLASS_TWR, bevel=0.14, segs=2)
    for i in range(6):
        m.box(-4.2 + i * 1.68, 56.4, 5.42, 0.25, 4.4, 0.25, ALUM, bevel=0.03, segs=2)
    for x in (1, -1):
        m.sphere(x * 5.2, 58.6, 5.2, 0.28, RED_BEACON, seg=12, rings=8)
    m.cyl(0, 58.3, 0, 0.35, 11.0, ALUM, r2=0.06, seg=16)
    m.sphere(0, 69.4, 0, 0.40, RED_BEACON, seg=14, rings=10)


def tower_b(m):
    """Stepped modern Sudirman corporate high-rise with setback terraces, vertical mullions & lit office floors."""
    m.box(0, 2.2, 0, 16.0, 4.4, 13.0, GRANITE_DK, bevel=0.14, segs=2)
    m.box(0, 4.6, 0, 16.4, 0.5, 13.4, ALUM, bevel=0.08, segs=2)
    rng = m.rng
    tiers = ((4.8, 25.0, 14.8, 11.8), (25.0, 46.5, 12.2, 9.8), (46.5, 65.0, 9.4, 7.6))
    for ti, (y0, y1, w, d) in enumerate(tiers):
        h = y1 - y0
        yc = (y0 + y1) / 2
        m.box(0, yc, 0, w, h, d, GLASS_TWR, bevel=0.45, segs=3)
        # Vertical aluminum curtain mullions
        n_m = 5 - ti
        for i in range(n_m):
            mx = -w * 0.44 + i * (w * 0.88 / max(1, n_m - 1))
            m.box(mx, yc, d / 2 + 0.04, 0.32, h, 0.28, ALUM, bevel=0.04, segs=2)
            m.box(mx, yc, -d / 2 - 0.04, 0.32, h, 0.28, ALUM, bevel=0.04, segs=2)
        # Story spandrel bands + illuminated office windows
        floors = max(3, int(h / 3.8))
        for fl in range(floors):
            fy = y0 + 1.8 + fl * (h / floors)
            m.box(0, fy - 1.5, 0, w + 0.28, 0.36, d + 0.28, CONCRETE_DK, bevel=0.05, segs=2)
            for bx in range(n_m - 1):
                if rng.random() < 0.42:
                    x0 = -w * 0.44 + (bx + 0.5) * (w * 0.88 / max(1, n_m - 1))
                    mat_w = WIN_COOL if (ti == 2 and rng.random() < 0.5) else WIN_WARM
                    m.box(x0, fy, d / 2 + 0.02, (w * 0.72) / max(1, n_m - 1), 2.1, 0.14, mat_w, bevel=0.02, segs=2)
        # Architectural parapet cornice + subtle night accent strip
        m.box(0, y1, 0, w + 0.45, 0.55, d + 0.45, ALUM, bevel=0.08, segs=2)
        m.box(0, y1 + 0.32, 0, w + 0.52, 0.18, d + 0.52, CYAN_NEON if ti != 1 else WIN_WARM, bevel=0.03, segs=2)
    # Tapered rooftop communications mast
    m.cyl(0, 65.2, 0, 1.3, 7.5, ALUM, r2=0.14, seg=18)
    m.sphere(0, 72.8, 0, 0.36, RED_BEACON, seg=12, rings=8)


def ruko(m):
    """Realistic 3-bay Indonesian Jakarta Ruko shophouse row (ref_sudirman_kits.png top-right)."""
    bays = [
        (-4.0, 9.2, ("concrete", "#c6beb0", {"scale": 0.7}), CORR_BLUE, ("paint", "#9e5c36", {"rough": 0.75})),
        (0.0, 9.6, ("concrete", "#c2a87a", {"scale": 0.7}), CORR_BLUE, ("paint", "#a66432", {"rough": 0.75})),
        (4.0, 9.2, ("concrete", "#cbc6bc", {"scale": 0.7}), CORR_BLUE, ("paint", "#7c6858", {"rough": 0.75})),
    ]
    for bi, (x, h, wall_m, awn_m, pil_m) in enumerate(bays):
        # Main concrete volume + structural framing pilasters + roof parapet
        m.box(x, h / 2, -2.1, 3.94, h, 5.8, wall_m, bevel=0.06, segs=2)
        m.box(x, h + 0.25, -2.0, 4.02, 0.55, 6.1, CONCRETE_DK, bevel=0.06, segs=2)
        for sx in (-1.88, 1.88):
            m.box(x + sx, h / 2, 0.92, 0.26, h, 0.38, pil_m, bevel=0.04, segs=2)
        # Ground floor: recessed corrugated steel rolling shutter + hood box
        m.box(x, 1.50, 0.88, 3.32, 2.85, 0.22, CORR_STEEL, bevel=0.03, segs=2)
        m.box(x, 2.98, 0.96, 3.44, 0.32, 0.28, STEEL_DK, bevel=0.04, segs=2)
        # Sloped corrugated-metal rain awning on steel brackets
        m.box(x, 3.22, 1.62, 3.74, 0.12, 1.48, awn_m, bevel=0.03, segs=2, rx=16)
        for sx in (-1.65, 1.65):
            m.tube([(x + sx, 2.72, 0.95), (x + sx, 3.06, 2.15)], 0.032, STEEL_DK, seg=8)
        # Shop signboard band above awning (tasteful backlit sign panel)
        m.box(x, 3.84, 0.96, 3.38, 0.72, 0.16, STEEL_DK, bevel=0.03, segs=2)
        m.box(x, 3.84, 1.05, 3.16, 0.56, 0.05, (WIN_WARM if bi % 2 == 0 else WIN_COOL), bevel=0.02, segs=2)
        # 2nd & 3rd floor deeply recessed dark-framed aluminum windows + concrete sills + AC condenser units!
        for fl in range(2):
            fy = 5.45 + fl * 2.35
            # Concrete horizontal floor slab ledge
            m.box(x, fy - 0.92, 0.96, 3.64, 0.18, 0.36, CONCRETE_LT, bevel=0.03, segs=2)
            # Recessed aluminum window frame + 3 glass panes (deep dark tinted glass or warm lit interior)
            m.box(x, fy, 0.86, 3.15, 1.42, 0.22, STEEL_DK, bevel=0.03, segs=2)
            lit = (fl + bi) % 2 == 0
            m.box(x, fy, 0.94, 2.94, 1.22, 0.10, WIN_WARM if lit else GLASS_CAR, bevel=0.02, segs=2)
            for mx in (-0.98, 0.0, 0.98):
                m.box(x + mx, fy, 0.99, 0.07, 1.32, 0.08, STEEL_DK, bevel=0.01, segs=2)
            # Authentic outdoor AC condenser unit mounted on ledge with circular dark fan grille
            ac_x = x + (1.28 if fl == 0 else -1.28)
            m.box(ac_x, fy - 0.56, 1.18, 0.78, 0.52, 0.34, ("paint", "#d0cec8", {"rough": 0.45}), bevel=0.04, segs=2)
            m.cyl(ac_x - 0.12, fy - 0.56, 1.35, 0.18, 0.025, STEEL_DK, seg=18, rx=90)
        # Rooftop Indonesian cylindrical water tank (toren air) on steel frame!
        if bi in (0, 2):
            tx = x + (-0.9 if bi == 0 else 0.9)
            tank_m = ("plastic", "#245488" if bi == 0 else "#b84e24", {"rough": 0.38})
            m.box(tx, h + 0.85, -2.0, 1.1, 0.65, 1.1, STEEL_DK, bevel=0.03, segs=2)
            m.lathe([
                (0.54, 0.0), (0.58, 0.10), (0.58, 1.15), (0.50, 1.32), (0.24, 1.38), (0.22, 1.48),
            ], tank_m, seg=24, x=tx, y=h + 1.18, z=-2.0)


# ---------------------------------------------------------------- Vehicles (Sudirman Traffic)
def car(m):
    """Realistic sculpted Indonesian Jakarta commuter sedan (ref_sudirman_kits.png bottom-left).

    Uses split_slots=True:
      - slot_grp=0 (body): white automotive clearcoat body panels -> instanceColor tints into 8 Jakarta car colors!
      - slot_grp=1 (metal): dark tinted windows, chrome grille, alloy rims, rubber tires & glowing lights -> untinted!
    """
    PAINT = ("car_paint", "#e8e8e6", {"scale": 1.4})
    TRIM = ("plastic", "#191b20", {"rough": 0.48, "scale": 2.5})

    # 1) Sculpted aerodynamic lower sedan body (slot_grp=0: painted clearcoat!)
    with m.use(PAINT, slot_grp=0):
        lower = [
            (-2.18, 0.64, 0.44, 0.78), (-2.10, 0.78, 0.34, 0.92), (-1.72, 0.86, 0.26, 0.99),
            (-0.90, 0.88, 0.25, 0.99), (0.30, 0.89, 0.25, 0.95), (1.12, 0.88, 0.26, 0.91),
            (1.76, 0.84, 0.27, 0.80), (2.08, 0.74, 0.32, 0.68), (2.18, 0.58, 0.40, 0.58),
        ]
        m.loft([_oval_xz(z, w, a, b, 4.5, 22) for z, w, a, b in lower], PAINT, subsurf=1)
        # Sculpted sleek arched roof panel & painted A/B/C pillars + wing mirrors
        roof = [
            (-1.02, 0.56, 1.34, 1.38), (-0.84, 0.65, 1.36, 1.43), (-0.35, 0.66, 1.37, 1.46),
            (0.14, 0.65, 1.36, 1.44), (0.42, 0.57, 1.31, 1.37),
        ]
        m.loft([_oval_xz(z, w, a, b, 4.5, 20) for z, w, a, b in roof], PAINT, subsurf=1)
        for s in (1, -1):
            m.tube([(s * 0.68, 0.93, 1.06), (s * 0.65, 1.15, 0.72), (s * 0.61, 1.38, 0.36)], 0.036, PAINT, seg=10)
            m.tube([(s * 0.68, 0.93, -1.52), (s * 0.65, 1.15, -1.24), (s * 0.61, 1.38, -0.92)], 0.048, PAINT, seg=10)
            m.sphere(s * 0.97, 0.98, 0.78, 0.095, PAINT, s=(1.05, 0.70, 0.58), seg=14, rings=10)

    # 2) Untinted glass cabin, chrome grille, dark bumpers, headlights, taillights & 4 realistic alloy wheels (slot_grp=1!)
    with m.use(GLASS_CAR, slot_grp=1):
        cabin = [
            (-1.60, 0.68, 0.90, 0.96), (-1.34, 0.68, 0.90, 1.13), (-0.94, 0.655, 0.90, 1.36),
            (-0.45, 0.64, 0.90, 1.41), (0.12, 0.64, 0.90, 1.40), (0.42, 0.655, 0.90, 1.33),
            (0.84, 0.68, 0.90, 1.09), (1.12, 0.69, 0.89, 0.94),
        ]
        m.loft([_oval_xz(z, w, a, b, 4.5, 20) for z, w, a, b in cabin], GLASS_CAR, subsurf=1)
        # Front & rear bumper valances, chrome multi-slat grille & license plates
        m.box(0, 0.37, 2.10, 1.34, 0.16, 0.14, TRIM, bevel=0.045, segs=3)
        m.box(0, 0.57, 2.13, 0.74, 0.14, 0.06, TRIM, bevel=0.025, segs=2)
        for i in range(3):
            m.box(0, 0.54 + i * 0.036, 2.16, 0.68, 0.015, 0.025, CHROME, bevel=0.004, segs=2)
        m.box(0, 0.37, -2.14, 1.36, 0.16, 0.14, TRIM, bevel=0.045, segs=3)
        m.box(0, 0.42, 2.18, 0.42, 0.10, 0.02, ("paint", "#181a1f"), bevel=0.006, segs=2)
        m.box(0, 0.60, -2.16, 0.42, 0.10, 0.02, ("paint", "#dedad0"), bevel=0.006, segs=2)
        for s in (1, -1):
            # Door handles, B-pillar trim, side skirts, headlights & wraparound taillights
            m.box(s * 0.655, 1.15, -0.32, 0.04, 0.48, 0.075, TRIM, bevel=0.008, segs=2, rz=6 * s)
            m.box(s * 0.895, 0.82, -0.18, 0.024, 0.032, 0.14, CHROME, bevel=0.008, segs=2)
            m.box(s * 0.895, 0.82, -0.68, 0.024, 0.032, 0.14, CHROME, bevel=0.008, segs=2)
            m.box(s * 0.87, 0.31, 0.0, 0.05, 0.09, 1.92, TRIM, bevel=0.02, segs=2)
            m.box(s * 0.58, 0.64, 2.02, 0.36, 0.12, 0.16, HEADLIGHT, bevel=0.04, segs=2, ry=16 * s)
            m.box(s * 0.60, 0.77, -2.06, 0.34, 0.11, 0.12, TAILLIGHT, bevel=0.035, segs=2, ry=-12 * s)
            # Dark wheel wells + 4 realistic alloy wheels
            for z in (1.30, -1.32):
                m.cyl(s * 0.62, 0.35, z, 0.41, 0.27, ("rubber", "#0c0d10"), seg=24, rz=-90 * s)
                m.wheel(s * 0.91, 0.34, z, 0.34, 0.23, spokes=5, rim_mat=ALUM, tire_mat=RUBBER, slot_grp=1)


def angkot(m):
    """Realistic green Indonesian Suzuki Carry Angkot minivan (ref_sudirman_kits.png bottom-left)."""
    GREEN_VAN = ("car_paint", "#22743c", {"scale": 1.4})
    STRIPE_WHT = ("car_paint", "#e2dfd6", {"scale": 1.8})
    TRIM = ("plastic", "#1a1c20", {"rough": 0.50, "scale": 2.5})

    # Smooth rounded cab-over minivan body lofted with Catmull-Clark Subsurf
    shell = [
        (-1.98, 0.74, 0.48, 1.62), (-1.92, 0.83, 0.38, 1.76), (-1.58, 0.86, 0.32, 1.82),
        (0.45, 0.86, 0.32, 1.83), (1.22, 0.855, 0.32, 1.79), (1.56, 0.845, 0.33, 1.54),
        (1.85, 0.835, 0.33, 1.13), (2.04, 0.79, 0.35, 0.94), (2.10, 0.66, 0.42, 0.82),
    ]
    m.loft([_oval_xz(z, w, a, b, 6.0, 22) for z, w, a, b in shell], GREEN_VAN, subsurf=1)
    # Iconic Jakarta white/amber livery waist band
    m.box(0, 0.84, -0.05, 1.74, 0.14, 3.64, STRIPE_WHT, bevel=0.02, segs=2)
    # Recessed sloped windshield + twin wipers + black front grille with rectangular headlamps
    m.box(0, 1.38, 1.71, 1.44, 0.52, 0.06, GLASS_CAR, bevel=0.025, segs=2, rx=-33)
    for i in (-1, 1):
        m.tube([(i * 0.32 - 0.24, 1.18, 1.89), (i * 0.32 + 0.18, 1.37, 1.76)], 0.012, TRIM, seg=6)
    m.box(0, 0.74, 2.08, 1.44, 0.24, 0.06, TRIM, bevel=0.02, segs=2)
    m.box(0, 0.74, 2.11, 0.72, 0.03, 0.02, CHROME, bevel=0.005, segs=2)
    m.box(0, 0.42, 2.09, 1.52, 0.18, 0.12, TRIM, bevel=0.04, segs=3)
    m.box(0, 0.42, -2.01, 1.50, 0.17, 0.12, TRIM, bevel=0.04, segs=3)
    m.box(0, 1.40, -1.97, 1.26, 0.50, 0.05, GLASS_CAR, bevel=0.02, segs=2)
    # Rooftop route signboard + steel luggage rack
    m.box(0, 1.92, 0.98, 0.96, 0.18, 0.14, ("paint", "#e4e2dc"), bevel=0.035, segs=2)
    m.box(0, 1.92, 1.055, 0.78, 0.08, 0.02, ("paint", "#b42224"), bevel=0.005, segs=2)
    for x in (0.45, -0.45):
        m.box(x, 1.86, -0.60, 0.04, 0.05, 1.70, ALUM, bevel=0.01, segs=2)
    for z in (-1.30, -0.60, 0.10):
        m.box(0, 1.89, z, 0.98, 0.03, 0.045, ALUM, bevel=0.008, segs=2)
    # Side windows, door handles, mirrors, headlights, taillights & 4 realistic wheels
    for s in (1, -1):
        for i in range(3):
            m.box(s * 0.855, 1.37, 0.76 - i * 0.92, 0.032, 0.47, 0.78, GLASS_CAR, bevel=0.014, segs=2)
            m.box(s * 0.868, 1.37, 0.76 - i * 0.92, 0.014, 0.47, 0.025, GREEN_VAN, bevel=0.003, segs=2)
        m.box(s * 0.875, 0.96, 0.52, 0.022, 0.032, 0.14, CHROME, bevel=0.006, segs=2)
        m.box(s * 0.56, 0.74, 2.09, 0.28, 0.16, 0.05, HEADLIGHT, bevel=0.02, segs=2)
        m.box(s * 0.56, 0.54, 2.09, 0.18, 0.06, 0.04, AMBER_LT, bevel=0.01, segs=2)
        m.box(s * 0.68, 0.84, -1.98, 0.16, 0.34, 0.05, TAILLIGHT, bevel=0.015, segs=2)
        m.tube([(s * 0.84, 1.15, 1.58), (s * 0.98, 1.20, 1.72)], 0.015, TRIM, seg=8)
        m.box(s * 1.00, 1.22, 1.72, 0.06, 0.22, 0.12, TRIM, bevel=0.022, segs=2)
        for z in (1.28, -1.20):
            m.cyl(s * 0.60, 0.34, z, 0.39, 0.25, ("rubber", "#0c0d10"), seg=22, rz=-90 * s)
            m.wheel(s * 0.88, 0.32, z, 0.32, 0.23, spokes=5, rim_mat=ALUM, tire_mat=RUBBER)


def bus_tj(m):
    """Realistic Jakarta TransJakarta BRT transit bus (11.6m, smooth curved front, LED destination board, HVAC pod)."""
    TJ_BLUE = ("car_paint", "#1e4f8a", {"scale": 1.0})
    TJ_WHT = ("car_paint", "#e2e6ec", {"scale": 1.0})
    TJ_ORG = ("car_paint", "#cc641e", {"scale": 1.2})
    TRIM = ("plastic", "#191c22", {"rough": 0.45, "scale": 2.0})

    shell = [
        (-5.82, 1.12, 0.68, 2.92), (-5.72, 1.23, 0.48, 3.06), (-5.35, 1.26, 0.42, 3.12),
        (5.25, 1.26, 0.42, 3.12), (5.64, 1.23, 0.45, 3.04), (5.84, 1.10, 0.58, 2.86),
    ]
    m.loft([_oval_xz(z, w, a, b, 8.0, 22) for z, w, a, b in shell], TJ_BLUE, subsurf=1)
    m.box(0, 1.06, 0, 2.54, 0.44, 11.0, TJ_WHT, bevel=0.025, segs=2)
    m.box(0, 0.76, 0, 2.53, 0.12, 11.0, TJ_ORG, bevel=0.02, segs=2)
    # Panoramic front windshield, LED destination board & heavy bumper
    m.box(0, 2.02, 5.78, 2.18, 1.32, 0.12, GLASS_CAR, bevel=0.045, segs=3)
    m.box(0, 2.84, 5.82, 1.72, 0.28, 0.08, TRIM, bevel=0.025, segs=2)
    m.box(0, 2.84, 5.87, 1.48, 0.14, 0.025, AMBER_LT, bevel=0.01, segs=2)
    m.box(0, 0.60, 5.80, 2.26, 0.24, 0.16, TRIM, bevel=0.05, segs=3)
    # Rooftop aerodynamic HVAC pod with louvered vents
    m.box(0, 3.18, -1.0, 1.72, 0.24, 3.1, TJ_WHT, bevel=0.09, segs=3)
    for i in range(6):
        m.box(0, 3.30, -2.2 + i * 0.48, 1.38, 0.03, 0.12, STEEL_DK, bevel=0.008, segs=2)
    # Side flush windows, BRT sliding doors, swept bus mirrors, lights & commercial bus wheels
    for s in (1, -1):
        for i in range(7):
            lit = i in (1, 4)
            m.box(s * 1.26, 2.10, 4.6 - i * 1.5, 0.05, 1.06, 1.34, WIN_WARM if lit else GLASS_CAR, bevel=0.02, segs=2)
            m.box(s * 1.27, 2.10, 3.85 - i * 1.5, 0.055, 1.14, 0.10, TRIM, bevel=0.01, segs=2)
        for z in (0.55, 1.30):
            m.box(s * 1.275, 1.72, z, 0.035, 1.94, 0.68, GLASS_CAR, bevel=0.015, segs=2)
        m.box(s * 0.86, 0.90, 5.84, 0.42, 0.16, 0.08, HEADLIGHT, bevel=0.035, segs=2)
        m.box(s * 0.96, 1.18, -5.84, 0.18, 0.52, 0.06, TAILLIGHT, bevel=0.02, segs=2)
        m.tube([(s * 1.20, 2.70, 5.68), (s * 1.46, 2.72, 5.96), (s * 1.47, 2.50, 6.00)], 0.028, TRIM, seg=8)
        m.box(s * 1.47, 2.30, 6.00, 0.11, 0.42, 0.18, TRIM, bevel=0.035, segs=2)
        for z in (3.8, -3.4):
            m.cyl(s * 0.94, 0.50, z, 0.58, 0.32, ("rubber", "#0c0d10"), seg=24, rz=-90 * s)
            m.wheel(s * 1.28, 0.48, z, 0.48, 0.30, spokes=6, rim_mat=ALUM, tire_mat=RUBBER)


# ---------------------------------------------------------------- Landmarks & Street Hardware
def monas(m):
    """Authentic Jakarta National Monument (Monas) with travertine marble chalice, obelisk & sculpted gold flame."""
    # Stepped granite & marble radial terrace podium
    m.box(0, 0.55, 0, 18.0, 1.1, 18.0, CONCRETE_LT, bevel=0.14, segs=2)
    m.box(0, 1.45, 0, 12.6, 0.9, 12.6, MARBLE, bevel=0.14, segs=2)
    # Iconic flared square chalice (Pelataran Cawan) with crisp beveled architectural chamfer
    cawan = [
        (4.4, 1.8), (4.6, 3.0), (5.8, 5.4), (7.9, 7.2), (8.2, 8.1), (7.6, 8.3), (3.8, 8.2),
    ]
    with m.at(0, 0, 0, ry=45):
        m.lathe(cawan, MARBLE, seg=4, cap=True)
        # Perimeter parapet cornice around chalice deck
        m.box(0, 8.25, 0, 11.4, 0.55, 11.4, MARBLE_LT, bevel=0.12, segs=2)
        # Sleek tapered travertine marble obelisk shaft (8m -> 44.5m)
        m.lathe([(2.25, 8.0), (1.92, 16.0), (1.42, 32.0), (1.02, 44.6)], MARBLE_LT, seg=4, cap=True)
    # Upper viewing platform gallery + recessed dark observation glass + balustrade
    m.box(0, 44.6, 0, 3.8, 0.65, 3.8, MARBLE, bevel=0.14, segs=2)
    m.box(0, 45.4, 0, 3.1, 1.05, 3.1, GLASS_TWR, bevel=0.10, segs=2)
    m.box(0, 46.15, 0, 3.6, 0.48, 3.6, MARBLE_LT, bevel=0.12, segs=2)
    # Sculpted gleaming 24k Gold Independence Flame (Lidah Api — multiple smooth undulating golden flame tongues!)
    m.lathe([
        (0.95, 46.3), (1.35, 47.0), (1.42, 48.0), (1.10, 49.4),
        (0.65, 51.0), (0.28, 52.4), (0.04, 53.5),
    ], GOLD_FLAME, seg=24, subsurf=1)
    for i in range(6):
        a = i / 6 * TAU
        ca, sa = math.cos(a), math.sin(a)
        m.tube([
            (ca * 0.95, 46.9, sa * 0.95),
            (ca * 1.15 - sa * 0.22, 48.4, sa * 1.15 + ca * 0.22),
            (ca * 0.62 - sa * 0.30, 50.4, sa * 0.62 + ca * 0.30),
            (ca * 0.14, 52.2 + (i % 2) * 0.8, sa * 0.14),
        ], [0.42, 0.34, 0.18, 0.03], GOLD_GLOW if i % 2 == 0 else GOLD_FLAME, seg=10, steps=3)


def jpo(m):
    """Modern Jakarta Sudirman architectural steel-arch pedestrian skybridge (30m span)."""
    # Concrete deck slab + textured asphalt walkway + sleek steel edge fascia
    m.box(0, 5.85, 0, 30.0, 0.42, 3.1, CONCRETE_DK, bevel=0.06, segs=2)
    for z in (1.48, -1.48):
        m.box(0, 6.45, z, 30.0, 0.88, 0.08, GLASS_TWR, bevel=0.02, segs=2)
        m.box(0, 6.92, z, 30.0, 0.08, 0.10, ALUM, bevel=0.02, segs=2)
    # Iconic modern Sudirman curved structural steel rib hoops along the span!
    for i in range(11):
        rx = -12.5 + i * 2.5
        m.tube([
            (rx, 5.9, -1.55), (rx, 7.6, -1.78), (rx, 8.75, -0.95),
            (rx, 9.05, 0.0), (rx, 8.75, 0.95), (rx, 7.6, 1.78), (rx, 5.9, 1.55),
        ], 0.11, ALUM, seg=12, steps=2)
    # Translucent tinted curved roof canopy + subtle cyan architectural accent strip
    m.box(0, 8.85, 0, 29.6, 0.12, 2.8, ("glass", "#24485a"), bevel=0.04, segs=2)
    m.box(0, 5.62, 1.58, 29.6, 0.08, 0.06, CYAN_NEON, bevel=0.015, segs=2)
    # Tapered sculptural concrete support piers on both road edges
    for x in (13.4, -13.4):
        for z in (1.05, -1.05):
            m.cyl(x, 0.0, z, 0.42, 5.8, CONCRETE, r2=0.32, seg=20, bevel=0.04)
        m.box(x, 0.35, 0, 1.3, 0.7, 3.2, CONCRETE_DK, bevel=0.08, segs=2)
    # Illuminated Jakarta green directional road sign mounted on bridge front
    m.box(0, 5.55, 1.62, 10.6, 1.15, 0.12, ("paint", "#126b3c", {"rough": 0.35}), bevel=0.04, segs=2)
    m.box(0, 5.55, 1.70, 9.4, 0.22, 0.03, WIN_WARM, bevel=0.01, segs=2)
    m.box(0, 5.84, 1.70, 5.8, 0.14, 0.03, WIN_COOL, bevel=0.01, segs=2)


def tree(m):
    """Realistic tropical Jakarta boulevard shade tree (Angsana/Trembesi): sculpted bark trunk, boughs & botanical canopy."""
    # Flared root buttresses & slightly sinuous furrowed-bark main trunk
    for i in range(5):
        a = i / 5 * TAU + 0.3
        m.tube([
            (math.cos(a) * 0.42, 0.0, math.sin(a) * 0.42),
            (math.cos(a) * 0.24, 0.45, math.sin(a) * 0.24),
            (math.cos(a) * 0.10, 1.15, math.sin(a) * 0.10),
        ], [0.14, 0.11, 0.08], BARK, seg=10, steps=2)
    m.tube([
        (0, 0.0, 0), (0.04, 1.2, -0.02), (-0.03, 2.3, 0.03), (0.02, 3.3, 0.0),
    ], [0.27, 0.22, 0.18, 0.14], BARK, seg=16, steps=3)
    # 5 organic diverging primary boughs supporting dense multi-layered botanical leaf clusters
    crown_spots = [
        (0.0, 5.05, 0.0, 1.65, LEAF_BRIGHT),
        (1.15, 4.45, 0.55, 1.28, LEAF_MAIN),
        (-1.18, 4.55, 0.42, 1.30, LEAF_MAIN),
        (0.45, 4.35, -1.12, 1.25, LEAF_MAIN),
        (-0.62, 4.40, -0.95, 1.22, LEAF_BRIGHT),
    ]
    for bx, by, bz, br, lmat in crown_spots:
        m.tube([(0.02, 3.0, 0.0), (bx * 0.55, 3.65, bz * 0.55), (bx * 0.9, by - 0.35, bz * 0.9)], [0.11, 0.075, 0.04], BARK, seg=10, steps=2)
        m.canopy(bx, by, bz, br, lmat, s=(1.08, 0.78, 1.08), clusters=68)


def billboard(m):
    """Realistic Sudirman steel-monopole LED billboard with service catwalk & overhead floodlights."""
    m.cyl(0, 0.0, 0, 0.56, 0.45, CONCRETE_DK, seg=18, bevel=0.05)
    m.cyl(0, 0.42, 0, 0.34, 6.8, STEEL_DK, r2=0.28, seg=22)
    m.box(0, 9.2, 0, 7.5, 4.3, 0.46, STEEL_DK, bevel=0.08, segs=3)
    # Illuminated glossy LED advertising screen with crisp abstract graphic panels
    m.box(0, 9.2, 0.24, 7.0, 3.85, 0.05, ("glow", "#364c82", {"emit": 1.3}), bevel=0.02, segs=2)
    m.box(-1.8, 9.4, 0.28, 2.5, 2.5, 0.04, ("glow", "#ff9e36", {"emit": 1.8}), bevel=0.04, segs=2, rz=6)
    m.box(1.5, 9.9, 0.28, 3.2, 0.58, 0.04, WIN_COOL, bevel=0.02, segs=2)
    m.box(1.3, 8.95, 0.28, 2.7, 0.34, 0.04, ("paint", "#182034"), bevel=0.02, segs=2)
    # Maintenance catwalk & floodlight arms
    m.box(0, 6.95, 0.65, 7.2, 0.08, 0.72, ALUM, bevel=0.02, segs=2)
    m.box(0, 7.85, 0.98, 7.2, 0.05, 0.05, ALUM, bevel=0.01, segs=2)
    for i in range(4):
        fx = -2.7 + i * 1.8
        m.tube([(fx, 7.0, 0.24), (fx, 6.9, 1.15), (fx, 7.12, 1.25)], 0.035, ALUM, seg=8)
        m.box(fx, 7.18, 1.22, 0.34, 0.14, 0.22, STEEL_DK, bevel=0.03, segs=2, rx=-25)
        m.box(fx, 7.22, 1.12, 0.28, 0.08, 0.04, HEADLIGHT, bevel=0.01, segs=2, rx=-25)


def barrier(m):
    """Authentic Jakarta concrete Jersey highway barrier with curved flared base & reflective orange stripe."""
    # True flared Jersey-barrier cross-section extruded along X
    prof = [
        (-0.30, 0.0), (0.30, 0.0), (0.29, 0.12), (0.16, 0.30),
        (0.11, 0.88), (-0.11, 0.88), (-0.16, 0.30), (-0.29, 0.12),
    ]
    m.profile(prof, 1.92, CONCRETE_LT, bevel=0.032, segs=3, ry=90)
    # Reflective safety orange hazard band along upper face
    for s in (1, -1):
        m.box(0, 0.62, s * 0.132, 1.72, 0.18, 0.022, ("paint", "#d45818", {"rough": 0.30}), bevel=0.006, segs=2, rx=-5 * s)


def traffic_light(m):
    """Realistic Jakarta cantilever steel traffic light gantry with hooded 3-aspect optical lenses."""
    m.cyl(0, 0.0, 0, 0.18, 0.45, CONCRETE_DK, seg=16, bevel=0.03)
    m.cyl(0, 0.42, 0, 0.105, 5.2, ALUM, r2=0.08, seg=18)
    m.tube([(0, 5.45, 0), (-0.45, 5.75, 0), (-1.6, 5.82, 0), (-3.05, 5.82, 0)], [0.075, 0.068, 0.060, 0.052], ALUM, seg=16, steps=3)
    for x, y in ((-3.0, 5.20), (0.0, 3.65)):
        m.box(x, y, 0.06, 0.40, 1.18, 0.28, STEEL_DK, bevel=0.04, segs=3)
        for i, mat_l in enumerate((("glow", "#ff2620", {"emit": 3.4}), ("glass", "#3e2e10"), ("glass", "#10321c"))):
            ly = y + 0.36 - i * 0.36
            m.sphere(x, ly, 0.195, 0.115, mat_l, s=(1, 1, 0.42), seg=18, rings=10)
            m.ring(x, ly + 0.015, 0.215, 0.125, 0.018, STEEL_DK, seg=20, tube=8, rx=90, arc=0.55)


def street_lamp(m):
    """Realistic Jakarta Sudirman double-arm architectural boulevard street light."""
    m.lathe([
        (0.18, 0.0), (0.16, 0.15), (0.12, 0.55), (0.085, 0.72), (0.065, 4.15),
    ], STEEL_DK, seg=20)
    for s in (1, -1):
        m.tube([(0, 4.02, 0), (s * 0.22, 4.34, 0), (s * 0.58, 4.44, 0), (s * 0.80, 4.38, 0)], [0.036, 0.030, 0.026, 0.022], STEEL_DK, seg=14, steps=3)
        # Sleek die-cast aluminum LED cobra-head luminaire + warm glowing diffuser
        m.box(s * 0.88, 4.36, 0, 0.38, 0.09, 0.18, ALUM, bevel=0.035, segs=3, rz=-8 * s)
        m.box(s * 0.88, 4.31, 0, 0.30, 0.035, 0.13, WIN_WARM, bevel=0.01, segs=2, rz=-8 * s)


def gerobak_bakso(m):
    """Realistic Indonesian Bakso street-food cart: painted wood cabinet, glass display, stainless pot & spoked wheels."""
    TEAL_WD = ("paint", "#255e78", {"rough": 0.52, "scale": 2.0, "wear": 0.42})
    m.box(0, 0.85, 0, 1.72, 0.72, 0.82, TEAL_WD, bevel=0.035, segs=3)
    m.box(0, 1.56, -0.04, 1.58, 0.68, 0.62, GLASS_CAR, bevel=0.02, segs=2)
    # Corner timber framing posts + sloped corrugated red tin canopy roof
    for sx in (-0.82, 0.82):
        for sz in (-0.36, 0.36):
            m.box(sx, 1.56, sz, 0.055, 0.74, 0.055, WOOD_CART, bevel=0.01, segs=2)
    m.box(0, 2.02, 0, 1.98, 0.09, 1.16, CORR_RED, bevel=0.025, segs=2, rx=7)
    # Brushed stainless boiling bakso cauldron + bakso meatballs inside + warm tungsten bulb
    m.cyl(-0.44, 1.18, 0.08, 0.29, 0.36, ALUM, seg=26, bevel=0.015)
    m.cyl(-0.44, 1.52, 0.08, 0.26, 0.02, ("paint", "#8f6d42", {"rough": 0.18}), seg=22)
    for i in range(6):
        a = i * 1.05
        m.sphere(-0.44 + math.cos(a) * 0.14, 1.54, 0.08 + math.sin(a) * 0.14, 0.062, ("paint", "#7c6552", {"rough": 0.45}), seg=12, rings=8)
    m.sphere(0.48, 1.84, 0.18, 0.075, WIN_WARM, seg=14, rings=10)
    # Signboard plaque + wooden push handles + spoked rubber cart wheels
    m.box(0, 0.88, 0.43, 1.32, 0.38, 0.03, ("paint", "#d4a428", {"rough": 0.45}), bevel=0.01, segs=2)
    m.box(0, 0.88, 0.45, 0.96, 0.14, 0.02, ("paint", "#9a2220"), bevel=0.006, segs=2)
    for sx in (1, -1):
        m.tube([(sx * 0.86, 0.98, 0.22), (sx * 1.18, 1.04, 0.22)], 0.024, WOOD_CART, seg=10)
    # Authentic Indonesian gerobak bakso undercarriage: 2 big spoked wheels + 2 timber stand legs
    for sz in (1, -1):
        with m.at(-0.18, 0.36, sz * 0.46, ry=90):
            m.wheel(0.045, 0, 0, 0.36, 0.09, spokes=10, rim_mat=ALUM, tire_mat=RUBBER, both_sides=True)
        m.box(0.62, 0.26, sz * 0.32, 0.07, 0.52, 0.07, WOOD_CART, bevel=0.012, segs=2)


KITS_L1_PBR = {
    f.__name__: f for f in (
        tower_a, tower_b, ruko, car, angkot, bus_tj,
        monas, jpo, tree, billboard, barrier, traffic_light, street_lamp, gerobak_bakso,
    )
}
SPLIT_SLOTS_L1 = {"car": True}
