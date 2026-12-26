"""Realistic PBR Level 1 characters, enemies, civilians, and Boss Raja Macet (Subsurf + Cycles PBR baked).

All models align strictly to kjlib.HUMANOID / kjlib.QUAD skeletons and bosses.json weak points.
"""
import math

from pbr_bake import RModel, TAU

SIDES = (("L", 1), ("R", -1))

# Realistic material palette (grounded, natural, non-cartoon)
SKIN_ID = ("skin", "#a6704c", {"scale": 5.0})
SKIN_TAN = ("skin", "#986442", {"scale": 5.0})
SKIN_FAIR = ("skin", "#c89674", {"scale": 5.0})
SKIN_CLOWN = ("cloth", "#cbc4b8", {"rough": 0.72, "scale": 7.0})
HAIR_BLK = ("hair", "#181514", {"scale": 6.0})
HAIR_BRN = ("hair", "#32241a", {"scale": 6.0})
HAIR_RED = ("hair", "#8e2d1e", {"scale": 7.0})
EYE_WHITE = ("ivory", "#dedad2", {"rough": 0.16, "scale": 8.0})
EYE_DARK = ("glass", "#140e0a", {"scale": 8.0})
LIPS = ("skin", "#7a443c", {"scale": 8.0})
LIPS_CLOWN = ("paint", "#7c1e1a", {"rough": 0.58, "scale": 8.0})

LEATHER_BLK = ("leather", "#242326", {"scale": 5.0, "wear": 0.45})
LEATHER_BRN = ("leather", "#462a1a", {"scale": 5.0, "wear": 0.4})
LEATHER_BOOT = ("leather", "#52251d", {"scale": 5.0, "wear": 0.55})
DENIM_DARK = ("denim", "#252932", {"scale": 5.0})
DENIM_BLUE = ("denim", "#2b3f5a", {"scale": 5.0})
SHIRT_RED = ("cloth", "#8f3c38", {"rough": 0.86, "scale": 5.0})
SHIRT_BLUE = ("cloth", "#395c82", {"rough": 0.84, "scale": 5.0})
APRON_CREAM = ("cloth", "#b9b09e", {"rough": 0.88, "scale": 5.0})
KHAKI = ("cloth", "#9e8e70", {"rough": 0.86, "scale": 5.0})
CLOWN_RED = ("cloth", "#82312a", {"rough": 0.88, "scale": 4.5})
CLOWN_BLUE = ("cloth", "#334d6d", {"rough": 0.88, "scale": 4.5})
CLOWN_YEL = ("cloth", "#9c8236", {"rough": 0.88, "scale": 4.5})
CLOWN_RUFF = ("cloth", "#bcb29d", {"rough": 0.86, "scale": 6.0})
RESORT_SHIRT = ("batik", "#46637e", {"scale": 9.0, "accent": "#c89658"})
VELVET_BLK = ("cloth", "#141418", {"rough": 0.94, "scale": 7.0})
STRAW_HAT = ("cloth", "#b89f6e", {"rough": 0.88, "scale": 10.0})
SHOE_WHT = ("leather", "#cfc9be", {"scale": 6.0, "wear": 0.25})
SOLE_RUB = ("rubber", "#b8b2a6", {"scale": 6.0})
RUBBER_BLK = ("rubber", "#16171b", {"scale": 4.0})

GUNMETAL = ("gunmetal", "#252930", {"rough": 0.34, "scale": 3.5, "wear": 0.45})
STEEL = ("steel", "#9ea6b0", {"rough": 0.26, "scale": 4.0})
CHROME = ("chrome", "#cdd4dc", {"rough": 0.12, "scale": 4.0})
GOLD = ("gold", "#c59836", {"rough": 0.22, "scale": 6.0})
GLASS_DARK = ("glass", "#10161e", {"scale": 5.0})
CARBON = ("denim", "#1c1f24", {"rough": 0.36, "scale": 14.0})


def _lerp3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _oval_ring(cx, cy, cz, rx, rz, n=16, flat_back=1.0, flat_front=1.0):
    pts = []
    for i in range(n):
        a = i / n * TAU
        ca, sa = math.cos(a), math.sin(a)
        sz = rz * (flat_front if sa > 0 else flat_back)
        pts.append((cx + ca * rx, cy, cz + sa * sz))
    return pts


def _arm_pts(x, bulk=1.0):
    s = (x * 0.195 * bulk, 1.415, -0.006)
    e = (x * 0.258 * bulk, 1.155, -0.016)
    h = (x * 0.296 * bulk, 0.910, 0.014)
    return [s, _lerp3(s, e, 0.45), _lerp3(s, e, 0.90), _lerp3(e, h, 0.12), _lerp3(e, h, 0.55), h]


def _leg_pts(x, bulk=1.0):
    s = (x * 0.092 * bulk, 0.925, 0.0)
    e = (x * 0.112 * bulk, 0.495, 0.014)
    h = (x * 0.120 * bulk, 0.088, -0.008)
    return [s, _lerp3(s, e, 0.45), _lerp3(s, e, 0.90), _lerp3(e, h, 0.12), _lerp3(e, h, 0.55), h]


def _limb_weights(n, a, b):
    ws = []
    for i in range(n):
        t = i / (n - 1)
        w = min(1.0, max(0.0, (t - 0.38) / 0.24))
        ws.append({a: 1.0 - w, b: w} if 0 < w < 1 else {a if w == 0 else b: 1.0})
    return ws


# ---------------------------------------------------------------- Realistic Anatomical Head
def realistic_head(
    m,
    skin=SKIN_ID,
    hair=HAIR_BLK,
    hairstyle="slick",
    mustache=False,
    sunglasses=False,
    clown_makeup=False,
    y=1.665,
    scale=1.0,
):
    """True 1:7.5 realistic adult human head (Subsurf sculpted skull/jaw/nose/eyelids/lips, zero cartoon spheres)."""
    with m.on("head"), m.at(0, y, 0, s=scale):
        # 1) Continuous anatomical neck -> jawline -> cheekbones -> brow -> cranium loft (Subsurf=2!)
        stations = [
            # (y, z_off, rx, rz_front, rz_back)
            (-0.185, -0.012, 0.056, 0.056, 0.056),  # neck base
            (-0.145, -0.014, 0.050, 0.052, 0.052),  # mid neck
            (-0.118, -0.006, 0.048, 0.068, 0.054),  # under chin / throat
            (-0.096, 0.008, 0.044, 0.082, 0.056),   # chin point
            (-0.072, 0.006, 0.060, 0.086, 0.066),   # lower jaw / mouth
            (-0.042, 0.004, 0.068, 0.088, 0.076),   # cheekbones / maxilla
            (-0.010, 0.000, 0.071, 0.086, 0.084),   # zygomatic / eyes
            (0.024, -0.002, 0.070, 0.089, 0.088),   # brow ridge
            (0.064, -0.006, 0.072, 0.084, 0.092),   # forehead / temples
            (0.102, -0.012, 0.064, 0.074, 0.084),   # upper cranium
            (0.124, -0.014, 0.036, 0.044, 0.048),   # crown
        ]
        rings = []
        for sy, sz, rx, rzf, rzb in stations:
            ring = []
            for i in range(16):
                a = i / 16 * TAU
                ca, sa = math.cos(a), math.sin(a)
                z_r = rzf if sa > 0 else rzb
                # Subtle eye socket depression & cheek fullness
                indent = 0.0
                if -0.020 < sy < 0.015 and sa > 0.55 and 0.20 < abs(ca) < 0.70:
                    indent = -0.008
                ring.append((ca * rx, sy, sz + sa * (z_r + indent)))
            rings.append(ring)
        m.loft(rings, skin, subsurf=2)

        # 2) Sculpted anatomical nose bridge, tip & nostrils
        m.tube([
            (0, 0.022, 0.083), (0, 0.004, 0.093), (0, -0.016, 0.101), (0, -0.026, 0.097),
        ], [0.010, 0.0095, 0.0125, 0.009], skin, seg=14, steps=2, squash=(0.95, 0.85))
        for s in (1, -1):
            m.sphere(s * 0.010, -0.024, 0.093, 0.0075, skin, s=(0.9, 0.78, 0.9), seg=12, rings=8)
        if clown_makeup:
            m.sphere(0, -0.018, 0.103, 0.0165, LIPS_CLOWN, seg=18, rings=12)

        # 3) Realistic proportional eyes recessed inside sockets + upper/lower eyelids + tapered brows
        for s in (1, -1):
            ex, ey, ez = s * 0.030, 0.008, 0.077
            m.sphere(ex, ey, ez, 0.0120, EYE_WHITE, seg=14, rings=10)
            m.sphere(ex * 0.98, ey, ez + 0.0095, 0.0062, ("wood", "#3c2618"), s=(1, 1, 0.45), seg=12, rings=8)
            m.sphere(ex * 0.98, ey, ez + 0.0112, 0.0032, EYE_DARK, s=(1, 1, 0.4), seg=10, rings=6)
            # Upper & lower curved eyelids
            m.tube([
                (ex - s * 0.013, ey, ez + 0.003), (ex, ey + 0.0085, ez + 0.009), (ex + s * 0.013, ey - 0.001, ez + 0.002),
            ], [0.003, 0.0045, 0.003], skin, seg=8, steps=2)
            m.tube([
                (ex - s * 0.012, ey - 0.002, ez + 0.003), (ex, ey - 0.0075, ez + 0.008), (ex + s * 0.012, ey - 0.002, ez + 0.002),
            ], [0.0025, 0.0036, 0.0025], skin, seg=8, steps=2)
            if clown_makeup:
                m.sphere(ex, ey + 0.013, ez + 0.004, 0.014, ("cloth", "#395272"), s=(1.0, 1.35, 0.3), seg=10, rings=8)
            # Natural eyebrows
            m.tube([
                (s * 0.012, 0.025, 0.088), (s * 0.030, 0.030, 0.085), (s * 0.052, 0.024, 0.072),
            ], [0.0042, 0.0048, 0.0022], hair, seg=8, steps=2)
            # Anatomical folded ears at temple level
            m.tube([
                (s * 0.070, 0.018, -0.004), (s * 0.081, 0.008, -0.012),
                (s * 0.078, -0.014, -0.012), (s * 0.068, -0.024, -0.004),
            ], [0.0055, 0.0075, 0.0068, 0.0055], skin, seg=10, steps=2, squash=(0.6, 1.2))

        # 4) Sculpted upper & lower lips
        lip_mat = LIPS_CLOWN if clown_makeup else LIPS
        m.tube([
            (-0.023, -0.052, 0.080), (-0.009, -0.048, 0.090), (0, -0.050, 0.091),
            (0.009, -0.048, 0.090), (0.023, -0.052, 0.080),
        ], [0.0022, 0.0052, 0.0045, 0.0052, 0.0022], lip_mat, seg=10, steps=2)
        m.tube([
            (-0.020, -0.054, 0.080), (0, -0.061, 0.089), (0.020, -0.054, 0.080),
        ], [0.0022, 0.0058, 0.0022], lip_mat, seg=10, steps=2)

        if mustache:
            m.tube([
                (-0.026, -0.046, 0.084), (-0.010, -0.039, 0.093), (0, -0.040, 0.095),
                (0.010, -0.039, 0.093), (0.026, -0.046, 0.084),
            ], [0.0032, 0.0056, 0.0050, 0.0056, 0.0032], hair, seg=8, steps=2)

        # 5) Realistic sunglasses
        if sunglasses:
            for s in (1, -1):
                m.box(s * 0.033, 0.010, 0.090, 0.042, 0.027, 0.007, GLASS_DARK, bevel=0.003, segs=2, ry=-12 * s)
                m.ring(s * 0.033, 0.010, 0.089, 0.020, 0.0024, RUBBER_BLK, seg=20, tube=6, rx=90, ry=-12 * s)
                m.tube([(s * 0.056, 0.014, 0.082), (s * 0.072, 0.014, 0.045), (s * 0.074, 0.012, -0.010), (s * 0.072, -0.004, -0.024)], 0.0025, RUBBER_BLK, seg=8)
            m.box(0, 0.014, 0.093, 0.024, 0.005, 0.005, RUBBER_BLK, bevel=0.001, segs=2)

        # 6) Realistic sculpted hair styles
        if hairstyle == "slick":
            # Swept back dark hair volume with directional sculpted locks
            m.sphere(0, 0.040, -0.016, 0.080, hair, s=(0.95, 1.04, 1.12), seg=24, rings=16, disp=0.04, disp_freq=6.0)
            m.sphere(0, -0.018, -0.058, 0.060, hair, s=(1.08, 1.05, 0.80), seg=18, rings=12, disp=0.05, disp_freq=7.0)
            for i in range(9):
                a = -0.95 + i * 0.238
                m.tube([
                    (math.sin(a) * 0.052, 0.078, 0.068 - abs(a) * 0.02),
                    (math.sin(a) * 0.072, 0.118, 0.005),
                    (math.sin(a) * 0.074, 0.062, -0.082),
                    (math.sin(a) * 0.068, -0.045, -0.095),
                ], [0.014, 0.018, 0.019, 0.010], hair, seg=10, steps=2)
        elif hairstyle == "short":
            m.sphere(0, 0.036, -0.016, 0.079, hair, s=(0.95, 1.02, 1.10), seg=22, rings=14, disp=0.045, disp_freq=8.0)
            m.sphere(0, -0.022, -0.052, 0.054, hair, s=(1.05, 0.88, 0.78), seg=16, rings=10)
        elif hairstyle == "clown_curly":
            # Textured layered curly red-orange clown hair tufts framing sides & top (realistic messy wig)
            for i in range(28):
                ang = -1.45 + (i % 14) * 0.223
                row = i // 14
                rad = 0.092 + row * 0.012
                cy = 0.055 + math.cos(ang) * 0.058 - row * 0.028
                cx = math.sin(ang) * rad
                cz = -0.018 - abs(math.sin(ang)) * 0.018 - row * 0.034
                m.sphere(cx, cy, cz, 0.034 + (i % 3) * 0.006, hair, seg=12, rings=9, disp=0.22, disp_freq=5.5)


def _realistic_hand_char(m, x, wrist, skin):
    hx, hy, hz = wrist
    m.sphere(hx, hy - 0.038, hz + 0.002, 0.034, skin, s=(0.48, 1.05, 0.94), seg=16, rings=12)
    for i in range(4):
        z = hz + 0.028 - i * 0.0175
        ln = (0.058, 0.068, 0.063, 0.048)[i]
        m.tube([
            (hx, hy - 0.064, z), (hx + x * 0.003, hy - 0.064 - ln * 0.55, z + 0.002),
            (hx - x * 0.015, hy - 0.064 - ln, z + 0.004),
        ], [0.0095, 0.0085, 0.0062], skin, seg=10, steps=2)
    m.tube([
        (hx, hy - 0.018, hz + 0.026), (hx - x * 0.010, hy - 0.048, hz + 0.048),
        (hx - x * 0.015, hy - 0.076, hz + 0.048),
    ], [0.0125, 0.0105, 0.0072], skin, seg=10, steps=2)


def _realistic_shoe(m, x, upper_mat, sole_mat=SOLE_RUB, boot=False):
    """Realistic contoured sneaker or work boot with curved toe box, sole foxing & laces."""
    # Sculpted curved shoe upper loft from heel to toe
    rings = [
        _oval_ring(x, 0.045, -0.048, 0.042, 0.036, 14),
        _oval_ring(x, 0.056, 0.010, 0.048, 0.044, 14),
        _oval_ring(x, 0.048, 0.088, 0.049, 0.038, 14),
        _oval_ring(x, 0.036, 0.148, 0.044, 0.028, 14),
        _oval_ring(x, 0.028, 0.172, 0.028, 0.018, 14),
    ]
    # Rotate cross-sections into Z-aligned shoe loft (build cleanly with tube + toe sphere!)
    m.tube([
        (x, 0.054, -0.044), (x, 0.056, 0.015), (x, 0.048, 0.085),
        (x, 0.038, 0.145), (x, 0.030, 0.168),
    ], [0.042, 0.047, 0.047, 0.041, 0.022], upper_mat, seg=18, steps=3, squash=(0.95, 0.72), subsurf=1)
    if boot:
        m.cyl(x, 0.055, -0.014, 0.048, 0.095, upper_mat, r2=0.052, seg=18, bevel=0.006)
    # Contoured rubber midsole + outsole
    m.tube([
        (x, 0.014, -0.052), (x, 0.014, 0.020), (x, 0.014, 0.105), (x, 0.015, 0.166),
    ], [0.044, 0.048, 0.049, 0.038], sole_mat, seg=18, steps=2, squash=(1.02, 0.34))
    # Laces across instep
    for i in range(4):
        z_l = 0.040 + i * 0.021
        y_l = 0.086 - i * 0.008
        m.tube([(x - 0.024, y_l - 0.008, z_l), (x, y_l, z_l + 0.004), (x + 0.024, y_l - 0.008, z_l)], 0.0038, sole_mat, seg=6)


def realistic_human(
    m,
    skin=SKIN_ID,
    top_mat=SHIRT_RED,
    bottom_mat=DENIM_DARK,
    shoe_mat=LEATHER_BLK,
    sole_mat=SOLE_RUB,
    sleeve=0.38,
    shorts=False,
    baggy=1.0,
    bulk=1.0,
    belt=True,
    boot=False,
    **head_kw,
):
    """True realistic adult human body (1.8m scale, Subsurf sculpted torso & limbs with natural cloth wrinkles)."""
    # 1) Sculpted anatomical torso (pelvis -> waist -> ribcage -> broad shoulders -> neck base)
    # Using loft rings with smooth bone weight transitions!
    torso_spec = [
        # (y, rx, rz_f, rz_b, bone_w) — natural athletic slope from neck through trapezius into deltoids!
        (0.830, 0.145, 0.096, 0.112, {"hips": 1.0}),
        (0.920, 0.172, 0.112, 0.128, {"hips": 1.0}),
        (0.990, 0.156, 0.106, 0.114, {"hips": 0.7, "spine": 0.3}),
        (1.075, 0.148, 0.106, 0.106, {"hips": 0.2, "spine": 0.8}),
        (1.185, 0.164, 0.118, 0.112, {"spine": 0.85, "chest": 0.15}),
        (1.295, 0.186, 0.128, 0.118, {"spine": 0.2, "chest": 0.8}),
        (1.395, 0.205, 0.118, 0.110, {"chest": 1.0}),
        (1.448, 0.162, 0.092, 0.092, {"chest": 1.0}),
        (1.488, 0.082, 0.064, 0.066, {"chest": 1.0}),
        (1.515, 0.058, 0.056, 0.058, {"chest": 1.0}),
    ]
    # Split torso cleanly at waistline y=0.985 so shirt & trousers have separate crisp materials!
    lower_rings, lower_w = [], []
    for y, rx, rzf, rzb, bw in torso_spec[:4]:
        lower_rings.append(_oval_ring(0, y, 0, rx * bulk * baggy, (rzf + rzb) / 2 * bulk * baggy, 18, rzb / ((rzf + rzb) / 2), rzf / ((rzf + rzb) / 2)))
        lower_w.append(bw)
    m.loft(lower_rings, bottom_mat, subsurf=1, bones=lower_w, wrinkle=0.004 * baggy)

    upper_rings, upper_w = [], []
    for y, rx, rzf, rzb, bw in torso_spec[2:]:
        k = 1.04 if y < 1.05 else 1.0
        upper_rings.append(_oval_ring(0, y, 0, rx * bulk * baggy * k, (rzf + rzb) / 2 * bulk * baggy * k, 18, rzb / ((rzf + rzb) / 2), rzf / ((rzf + rzb) / 2)))
        upper_w.append(bw)
    m.loft(upper_rings, top_mat, subsurf=1, bones=upper_w, wrinkle=0.0045 * baggy)

    # Belt with tarnished brass buckle
    if belt:
        with m.on("hips"):
            m.lathe([(0.162 * bulk, 0.962), (0.170 * bulk, 0.966), (0.170 * bulk, 0.998), (0.162 * bulk, 1.002)], LEATHER_BRN, seg=28, squash=0.72)
            m.box(0, 0.982, 0.122 * bulk, 0.048, 0.036, 0.012, GOLD, bevel=0.004, segs=2)

    # 2) Arms (muscular skin + naturally sloped smooth sleeves — zero protruding football shoulder lumps!)
    for s, x in SIDES:
        p = _arm_pts(x, bulk)
        ws = _limb_weights(len(p), f"upperarm_{s}", f"forearm_{s}")
        r_arm = [0.058 * bulk, 0.054 * bulk, 0.044 * bulk, 0.045 * bulk, 0.040 * bulk, 0.027 * bulk]
        m.tube(p, r_arm, skin, seg=18, steps=3, bones=ws, squash=(0.95, 1.05))
        if sleeve > 0.05:
            n_sl = max(2, min(len(p), round(1 + sleeve * (len(p) - 1))))
            sl_pts = [(x * 0.155 * bulk, 1.425, -0.006)] + p[:n_sl]
            sl_ws = [{"chest": 0.65, f"upperarm_{s}": 0.35}] + ws[:n_sl]
            sl_r = [0.068 * bulk * baggy] + [v * 1.16 * baggy for v in r_arm[:n_sl]]
            m.tube(sl_pts, sl_r, top_mat, seg=18, steps=3, bones=sl_ws, wrinkle=0.0045 * baggy)
        with m.on(f"forearm_{s}"):
            _realistic_hand_char(m, x, p[-1], skin)

        # 3) Legs (anatomical fuller upper thigh tapering cleanly to knee/calf/ankle + realistic shoes)
        g = _leg_pts(x, bulk)
        lws = _limb_weights(len(g), f"thigh_{s}", f"shin_{s}")
        if shorts:
            m.tube(g[:3], [0.104 * bulk, 0.094 * bulk, 0.086 * bulk], bottom_mat, seg=18, steps=3, bones=lws[:3], wrinkle=0.004)
            m.tube(g[2:], [0.064 * bulk, 0.060 * bulk, 0.061 * bulk, 0.041 * bulk], skin, seg=18, steps=3, bones=lws[2:])
        else:
            r_leg = [0.106 * bulk * baggy, 0.092 * bulk * baggy, 0.075 * bulk * baggy, 0.073 * bulk * baggy, 0.067 * bulk * baggy, 0.056 * bulk * baggy]
            m.tube(g, r_leg, bottom_mat, seg=18, steps=3, bones=lws, wrinkle=0.0055 * baggy)
        with m.on(f"shin_{s}"):
            _realistic_shoe(m, x * 0.120 * bulk, shoe_mat, sole_mat, boot=boot)

    # 4) Sculpted realistic anatomical head
    realistic_head(m, skin=skin, **head_kw)


# ---------------------------------------------------------------- Level 1 Enemies & Civilians
def thug(m):
    """Preman Jalanan (ref_characters_l1.png #1): sleek fitted leather biker vest, faded red tee, dark jeans, sunglasses, gold chain, pistol."""
    realistic_human(
        m, skin=SKIN_TAN, top_mat=SHIRT_RED, bottom_mat=DENIM_DARK,
        shoe_mat=LEATHER_BLK, sole_mat=SOLE_RUB, sleeve=0.38, bulk=1.04,
        hair=HAIR_BLK, hairstyle="slick", mustache=True, sunglasses=True,
    )
    # Sleek fitted open-front distressed leather biker vest conforming tightly to the torso (zero puffy pillow tubes!)
    def vest_arc_ring(y, rx, rz, gap_deg=26.0):
        pts = []
        n = 16
        # Open-front horseshoe cross-section: outer shell from +gap around back to -gap, then inner lining back!
        for i in range(n):
            a = math.radians(gap_deg + i / (n - 1) * (360.0 - 2.0 * gap_deg))
            pts.append((math.sin(a) * rx, y, math.cos(a) * rz))
        for i in range(n - 1, -1, -1):
            a = math.radians(gap_deg + i / (n - 1) * (360.0 - 2.0 * gap_deg))
            pts.append((math.sin(a) * (rx - 0.015), y, math.cos(a) * (rz - 0.015)))
        return pts
    vest_spec = [
        (0.995, 0.172, 0.124, {"hips": 0.6, "spine": 0.4}),
        (1.090, 0.168, 0.122, {"spine": 1.0}),
        (1.205, 0.184, 0.132, {"spine": 0.6, "chest": 0.4}),
        (1.320, 0.206, 0.142, {"chest": 1.0}),
        (1.425, 0.212, 0.128, {"chest": 1.0}),
        (1.468, 0.165, 0.105, {"chest": 1.0}),
    ]
    m.loft([vest_arc_ring(y, rx, rz, 28.0 if y < 1.38 else 36.0) for y, rx, rz, _ in vest_spec], LEATHER_BLK, subsurf=1, bones=[w for *_, w in vest_spec], wrinkle=0.0025)
    with m.on("chest"):
        # Crisp folded leather vest collar lapels & buttoned chest pockets
        for s, x in SIDES:
            m.box(x * 0.088, 1.430, 0.122, 0.056, 0.115, 0.014, LEATHER_BLK, bevel=0.005, segs=2, rx=10, ry=-20 * x, rz=14 * x)
            m.box(x * 0.135, 1.325, 0.134, 0.068, 0.074, 0.012, LEATHER_BLK, bevel=0.004, segs=2, ry=24 * x)
            m.sphere(x * 0.135, 1.348, 0.141, 0.005, STEEL, seg=10, rings=8)
        # Chunky gold chain resting naturally over red shirt
        chain_pts = [
            (math.sin(a) * 0.094, 1.455 - math.cos(a) * 0.095, 0.056 + max(0.0, math.cos(a)) * 0.082)
            for a in (math.radians(-105 + i * 21) for i in range(11))
        ]
        m.tube(chain_pts, 0.0064, GOLD, seg=10, steps=2)
    # Realistic gunmetal pistol in right hand
    with m.on("forearm_R"), m.at(-0.300, 0.845, 0.042):
        m.box(0, -0.105, 0.036, 0.032, 0.215, 0.044, GUNMETAL, bevel=0.005, segs=2)
        m.box(0, -0.018, -0.012, 0.030, 0.048, 0.096, LEATHER_BRN, bevel=0.006, segs=2)
        m.cyl(0, -0.218, 0.038, 0.010, 0.018, CHROME, seg=14)


def clown(m):
    """Badut Lampu Merah (ref_characters_l1.png #2): realistic gritty adult clown in worn split-color fabric jumpsuit."""
    # Seamless weathered mustard-ochre base + split dusty-crimson/blue jumpsuit halves (zero blue underwear seam!)
    realistic_human(
        m, skin=SKIN_CLOWN, top_mat=CLOWN_YEL, bottom_mat=CLOWN_YEL,
        shoe_mat=LEATHER_BOOT, sole_mat=RUBBER_BLK, sleeve=0.96, baggy=1.18, bulk=1.02, belt=False, boot=True,
        hair=HAIR_RED, hairstyle="clown_curly", clown_makeup=True,
    )
    # Clean half-body dusty crimson-red left jumpsuit panel wrapping chest -> spine -> hip smoothly
    def half_ring(y, rx, rz):
        pts = []
        for i in range(10):
            a = math.radians(-12 + i / 9 * 204)  # +X side (left side of body)
            pts.append((math.sin(a) * rx, y, math.cos(a) * rz))
        pts.append((0.0, y, -rz * 0.4))
        pts.append((0.0, y, rz * 0.4))
        return pts
    hspec = [
        (0.84, 0.175, 0.132, {"hips": 1.0}),
        (0.96, 0.198, 0.145, {"hips": 0.8, "spine": 0.2}),
        (1.12, 0.192, 0.138, {"spine": 1.0}),
        (1.28, 0.218, 0.152, {"chest": 0.85, "spine": 0.15}),
        (1.42, 0.228, 0.138, {"chest": 1.0}),
        (1.47, 0.165, 0.105, {"chest": 1.0}),
    ]
    m.loft([half_ring(y, rx, rz) for y, rx, rz, _ in hspec], CLOWN_RED, subsurf=1, bones=[w for *_, w in hspec], wrinkle=0.006)
    with m.on("chest"):
        m.sphere(0, 1.32, 0.152, 0.024, CLOWN_RED, seg=14, rings=10, disp=0.14, disp_freq=6.0)
        m.sphere(0, 1.19, 0.148, 0.024, CLOWN_YEL, seg=14, rings=10, disp=0.14, disp_freq=6.0)
        # Sculpted pleated ruffled fabric collar around neck
        for i in range(18):
            a = i / 18 * TAU
            r_in, r_out = 0.068, 0.165
            wy = 1.485 + math.sin(i * 1.9) * 0.014
            m.tube([
                (math.cos(a) * r_in, 1.495, math.sin(a) * r_in),
                (math.cos(a) * ((r_in + r_out) / 2), wy, math.sin(a) * ((r_in + r_out) / 2)),
                (math.cos(a) * r_out, wy - 0.036, math.sin(a) * r_out),
            ], [0.014, 0.024, 0.020], CLOWN_RUFF if i % 3 else CLOWN_RED, seg=10, steps=2)
    # Contrasting split-color sleeves & leg cuffs
    for s, x, mat_sl, mat_lg in (("L", 1, CLOWN_RED, CLOWN_RED), ("R", -1, CLOWN_BLUE, CLOWN_YEL)):
        p = _arm_pts(x, 1.02)
        ws = _limb_weights(len(p), f"upperarm_{s}", f"forearm_{s}")
        m.tube([(x * 0.155, 1.425, -0.006)] + p, [0.082, 0.084, 0.082, 0.076, 0.078, 0.072, 0.044], mat_sl, seg=18, steps=3, bones=[{"chest": 0.65, f"upperarm_{s}": 0.35}] + ws, wrinkle=0.0065)
        g = _leg_pts(x, 1.02)
        lws = _limb_weights(len(g), f"thigh_{s}", f"shin_{s}")
        m.tube(g[:5], [0.125, 0.120, 0.112, 0.110, 0.094], mat_lg, seg=18, steps=3, bones=lws[:5], wrinkle=0.007)
        with m.on(f"shin_{s}"):
            m.ring(g[4][0], g[4][1] - 0.06, g[4][2], 0.068, 0.018, mat_lg, seg=18, tube=8)


def civ_vendor(m):
    """Pedagang Kaki Lima (ref_characters_l1.png #3): blue collared shirt, cream apron, black peci, draped towel, metal ladle."""
    realistic_human(
        m, skin=SKIN_ID, top_mat=SHIRT_BLUE, bottom_mat=DENIM_DARK,
        shoe_mat=LEATHER_BLK, sole_mat=RUBBER_BLK, sleeve=0.40, bulk=1.02, belt=False,
        hair=HAIR_BLK, hairstyle="short", mustache=True,
    )
    # Black velvet Indonesian Peci cap
    with m.on("head"):
        m.lathe([
            (0.078, 1.712), (0.080, 1.718), (0.076, 1.792), (0.066, 1.804), (0.010, 1.806),
        ], VELVET_BLK, seg=28, squash=1.18)
    # Shirt collar + cream canvas apron bib & folded skirt
    with m.on("chest"):
        for x in (1, -1):
            m.box(x * 0.048, 1.495, 0.068, 0.054, 0.045, 0.014, SHIRT_BLUE, bevel=0.004, segs=2, rx=18, ry=-25 * x, rz=18 * x)
        # Apron chest bib & neck loop
        m.box(0, 1.24, 0.132, 0.215, 0.36, 0.016, APRON_CREAM, bevel=0.006, segs=2)
        m.tube([(-0.088, 1.41, 0.125), (-0.076, 1.515, 0.045), (0, 1.525, -0.055), (0.076, 1.515, 0.045), (0.088, 1.41, 0.125)], 0.008, APRON_CREAM, seg=8)
        # Folded striped hand towel draped over left shoulder
        m.tube([
            (0.115, 1.28, -0.105), (0.120, 1.465, -0.048), (0.122, 1.495, 0.018),
            (0.126, 1.42, 0.105), (0.128, 1.27, 0.145),
        ], 0.018, APRON_CREAM, seg=14, steps=3, squash=(2.6, 0.45), wrinkle=0.002)
        m.box(0.128, 1.30, 0.152, 0.088, 0.014, 0.005, SHIRT_BLUE, bevel=0.001, segs=2)
    with m.on("hips"):
        # Apron waist tie + wrinkled canvas front skirt
        m.lathe([(0.168, 0.995), (0.175, 1.002), (0.175, 1.028), (0.168, 1.032)], APRON_CREAM, seg=28, squash=0.76)
        m.loft([
            _oval_ring(0, 1.01, 0.015, 0.175, 0.132, 20),
            _oval_ring(0, 0.82, 0.020, 0.184, 0.138, 20),
            _oval_ring(0, 0.62, 0.024, 0.194, 0.144, 20),
        ], APRON_CREAM, cap=False, subsurf=1, wrinkle=0.006)
    # Brushed stainless bakso ladle in right hand
    with m.on("forearm_R"):
        m.tube([(-0.31, 0.89, 0.03), (-0.315, 0.60, 0.05)], 0.0085, STEEL, seg=12)
        m.lathe([(0.004, 0.0), (0.042, 0.010), (0.054, 0.034), (0.052, 0.044), (0.048, 0.044), (0.038, 0.016)], STEEL, seg=22, x=-0.316, y=0.565, z=0.055, cap=False)


def civ_tourist(m):
    """Turis (ref_characters_l1.png #4): patterned resort shirt, khaki shorts, white sneakers, straw fedora, sunglasses, backpack & phone."""
    realistic_human(
        m, skin=SKIN_FAIR, top_mat=RESORT_SHIRT, bottom_mat=KHAKI,
        shoe_mat=SHOE_WHT, sole_mat=SHOE_WHT, sleeve=0.38, shorts=True, bulk=1.0,
        hair=HAIR_BRN, hairstyle="short", sunglasses=True,
    )
    # Woven straw fedora hat with dark band
    with m.on("head"):
        m.lathe([
            (0.152, 1.725), (0.155, 1.732), (0.088, 1.740), (0.084, 1.812), (0.056, 1.825), (0.008, 1.822),
        ], STRAW_HAT, seg=32, squash=1.12)
        m.lathe([(0.086, 1.738), (0.089, 1.740), (0.087, 1.762), (0.084, 1.764)], VELVET_BLK, seg=28, squash=1.12)
    # Travel backpack & shoulder straps
    with m.on("chest"):
        m.box(0, 1.24, -0.175, 0.28, 0.38, 0.14, ("cloth", "#3b4238", {"rough": 0.86}), bevel=0.038, segs=3)
        m.box(0, 1.15, -0.245, 0.22, 0.16, 0.04, ("cloth", "#2f362d", {"rough": 0.88}), bevel=0.015, segs=2)
        for s, x in SIDES:
            m.tube([(x * 0.11, 1.46, -0.10), (x * 0.135, 1.47, 0.04), (x * 0.145, 1.24, 0.125), (x * 0.155, 1.06, -0.02)], 0.014, ("cloth", "#2f362d"), seg=10, squash=(1.8, 0.35))
    # Smartphone in right hand
    with m.on("forearm_R"):
        m.box(-0.318, 0.825, 0.058, 0.012, 0.145, 0.072, GUNMETAL, bevel=0.004, segs=2)
        m.box(-0.311, 0.825, 0.058, 0.003, 0.132, 0.062, GLASS_DARK, bevel=0.001, segs=2)


def drone(m):
    """Tactical carbon-fiber 4-rotor Spy Drone (ref_weapons_3_and_mechs.png bottom-right)."""
    y = 1.35
    with m.on("chest"):
        # Sculpted stealth carbon-fiber central fuselage canopy (smooth lofted shell)
        def body_ring(z, rx, ry, y_off=0.0):
            return [
                (-rx, y + y_off - ry * 0.55, z), (rx, y + y_off - ry * 0.55, z),
                (rx * 0.92, y + y_off + ry * 0.35, z), (rx * 0.45, y + y_off + ry, z),
                (-rx * 0.45, y + y_off + ry, z), (-rx * 0.92, y + y_off + ry * 0.35, z),
            ]
        m.loft([
            body_ring(-0.26, 0.07, 0.045, 0.01), body_ring(-0.18, 0.13, 0.075, 0.02),
            body_ring(0.0, 0.17, 0.095, 0.02), body_ring(0.16, 0.13, 0.082, 0.01),
            body_ring(0.24, 0.06, 0.040, -0.01),
        ], CARBON, subsurf=1)
        # Rear battery pack & twin tactical GPS antennas
        m.box(0, y + 0.02, -0.20, 0.13, 0.075, 0.14, GUNMETAL, bevel=0.014, segs=3)
        m.box(0, y + 0.05, -0.27, 0.06, 0.018, 0.012, ("glow", "#42ff88", {"emit": 2.4}), bevel=0.004, segs=2)
        for s, x in SIDES:
            m.tube([(x * 0.09, y - 0.05, 0.08), (x * 0.17, y - 0.24, 0.14), (x * 0.17, y - 0.24, -0.16), (x * 0.09, y - 0.05, -0.10)], 0.011, CARBON, seg=10)
            # Compact underslung micro-barrels
            m.cyl(x * 0.115, y - 0.095, 0.02, 0.018, 0.22, GUNMETAL, seg=18, rx=90, bevel=0.003)
            m.cyl(x * 0.115, y - 0.095, 0.235, 0.011, 0.012, ("glow", "#ff4838", {"emit": 2.6}), seg=14, rx=90)
    # 3-axis stabilized gimbal camera on head bone
    with m.on("head"):
        m.box(0, y - 0.08, 0.14, 0.08, 0.05, 0.06, GUNMETAL, bevel=0.010, segs=2)
        m.sphere(0, y - 0.14, 0.165, 0.078, GUNMETAL, seg=22, rings=14)
        m.cyl(0, y - 0.14, 0.22, 0.048, 0.036, CHROME, seg=22, rx=90, bevel=0.004)
        m.sphere(0, y - 0.14, 0.250, 0.040, GLASS_DARK, s=(1, 1, 0.45), seg=18, rings=10)
        m.sphere(0.036, y - 0.115, 0.232, 0.012, ("glow", "#ff3428", {"emit": 3.0}), seg=12, rings=8)
    # 4 carbon-fiber rotor arms, brushless motor bells, thin aerodynamic twin-blade rotors & guards
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            for z in (0.28, -0.26):
                m.tube([(x * 0.13, y + 0.02, z * 0.45), (x * 0.44, y + 0.075, z)], [0.022, 0.016], CARBON, seg=14, steps=2)
                m.cyl(x * 0.44, y + 0.045, z, 0.036, 0.058, GUNMETAL, seg=22, bevel=0.005)
                m.cyl(x * 0.44, y + 0.102, z, 0.018, 0.024, STEEL, seg=18, bevel=0.004)
                m.ring(x * 0.44, y + 0.068, z, 0.037, 0.004, ("glow", "#ff4838" if z > 0 else "#42ff88", {"emit": 2.4}), seg=20, tube=6)
                # Swept aerodynamic propeller blades (2 crossed blades per motor)
                for ang in (0, 90):
                    m.box(x * 0.44, y + 0.120, z, 0.34, 0.005, 0.028, CARBON, bevel=0.002, segs=2, ry=ang, rx=8)


def rogue_motor(m):
    """Possessed Indonesian Jakarta Ojek Commuter Scooter (ref_weapons_3_and_mechs.png bottom-right, QUAD rig)."""
    GREEN_SCOOT = ("car_paint", "#1e6e38", {"scale": 3.0})
    BLACK_TRIM = ("plastic", "#1b1d22", {"rough": 0.46, "scale": 4.0})
    SEAT_LTH = ("leather", "#1c1d22", {"scale": 6.0})
    HEAD_GLOW = ("glow", "#fff2d0", {"emit": 3.4})
    TAIL_GLOW = ("glow", "#ff2c24", {"emit": 3.0})

    # Front sculpted aerodynamic scooter leg-shield & fairing (`chest`)
    with m.on("chest"):
        # Smooth aerodynamic front nose shield lofted cleanly
        def nose_ring(z, w, y0, y1):
            return [
                (-w * 0.7, y0, z), (w * 0.7, y0, z), (w, (y0 + y1) * 0.48, z),
                (w * 0.72, y1, z), (0, y1 + 0.02, z), (-w * 0.72, y1, z), (-w, (y0 + y1) * 0.48, z),
            ]
        m.loft([
            nose_ring(0.18, 0.17, 0.32, 0.86),
            nose_ring(0.32, 0.19, 0.34, 0.88),
            nose_ring(0.46, 0.16, 0.44, 0.84),
            nose_ring(0.55, 0.09, 0.56, 0.74),
        ], GREEN_SCOOT, subsurf=1)
        # Sharp black inner leg shield & flat step-through footwell floorboard
        m.box(0, 0.34, 0.02, 0.32, 0.06, 0.54, BLACK_TRIM, bevel=0.018, segs=3)
        m.box(0, 0.56, 0.24, 0.26, 0.44, 0.08, BLACK_TRIM, bevel=0.020, segs=3, rx=-14)
        # Under-body chassis & engine casing
        m.box(0, 0.32, -0.18, 0.20, 0.20, 0.42, GUNMETAL, bevel=0.028, segs=3)
        # Front mudguard curving over front tire
        m.tube([
            (0, 0.46, 0.42), (0, 0.51, 0.56), (0, 0.47, 0.72), (0, 0.38, 0.80),
        ], [0.068, 0.072, 0.064, 0.044], GREEN_SCOOT, seg=14, steps=3, squash=(1.2, 0.42))
        # Twin angled glowing halogen headlights recessed into front nose
        for s, x in SIDES:
            m.box(x * 0.078, 0.68, 0.51, 0.105, 0.095, 0.045, HEAD_GLOW, bevel=0.016, segs=2, rx=-18, ry=24 * x, rz=-12 * x)
            # Aggressive sharp black fairing accent brow
            m.box(x * 0.082, 0.74, 0.51, 0.125, 0.022, 0.036, BLACK_TRIM, bevel=0.006, segs=2, rx=-18, ry=24 * x, rz=-18 * x)

    # Steering head, cowled handlebar, speedometer, mirrors (`head`)
    with m.on("head"):
        m.box(0, 0.96, 0.34, 0.26, 0.13, 0.17, BLACK_TRIM, bevel=0.032, segs=3, rx=-16)
        m.box(0, 0.97, 0.42, 0.16, 0.075, 0.035, HEAD_GLOW, bevel=0.012, segs=2, rx=-16)
        m.box(0, 1.01, 0.28, 0.14, 0.022, 0.085, GLASS_DARK, bevel=0.006, segs=2, rx=22)
        for s, x in SIDES:
            m.tube([(x * 0.11, 0.96, 0.32), (x * 0.25, 0.96, 0.28), (x * 0.34, 0.95, 0.25)], [0.016, 0.016, 0.018], RUBBER_BLK, seg=12)
            # Rear-view mirror stalk & teardrop mirror housing
            m.tube([(x * 0.16, 1.00, 0.31), (x * 0.22, 1.13, 0.31), (x * 0.27, 1.15, 0.31)], 0.007, GUNMETAL, seg=8)
            m.sphere(x * 0.30, 1.16, 0.30, 0.048, BLACK_TRIM, s=(1.25, 0.78, 0.42), seg=16, rings=10)

    # Sculpted rear body fairing, contoured leather seat, grab bar & chrome exhaust (`hips`)
    with m.on("hips"):
        def rear_ring(z, w, y0, y1):
            return [
                (-w * 0.75, y0, z), (w * 0.75, y0, z), (w, (y0 + y1) * 0.55, z),
                (w * 0.80, y1, z), (-w * 0.80, y1, z), (-w, (y0 + y1) * 0.55, z),
            ]
        m.loft([
            rear_ring(-0.08, 0.17, 0.42, 0.68),
            rear_ring(-0.32, 0.20, 0.46, 0.74),
            rear_ring(-0.62, 0.17, 0.54, 0.78),
            rear_ring(-0.84, 0.09, 0.62, 0.74),
        ], GREEN_SCOOT, subsurf=1)
        # Contoured two-level black leather scooter seat
        m.tube([
            (0, 0.72, -0.02), (0, 0.73, -0.24), (0, 0.78, -0.48), (0, 0.79, -0.72),
        ], [0.115, 0.132, 0.128, 0.098], SEAT_LTH, seg=18, steps=3, squash=(1.22, 0.52), subsurf=1)
        # Rear aluminum pillion grab handle & glowing red taillight cluster
        m.tube([(-0.12, 0.77, -0.68), (-0.11, 0.80, -0.86), (0, 0.81, -0.90), (0.11, 0.80, -0.86), (0.12, 0.77, -0.68)], 0.015, STEEL, seg=10)
        m.box(0, 0.69, -0.85, 0.15, 0.085, 0.045, TAIL_GLOW, bevel=0.016, segs=2, rx=18)
        # Rear mudguard + slanted brushed-chrome exhaust muffler on right side
        m.box(0, 0.50, -0.84, 0.15, 0.22, 0.024, BLACK_TRIM, bevel=0.008, segs=2, rx=28)
        m.tube([(-0.14, 0.30, -0.12), (-0.165, 0.28, -0.44), (-0.175, 0.37, -0.78)], [0.024, 0.048, 0.056], CHROME, seg=18, steps=3)
        m.box(-0.195, 0.33, -0.58, 0.022, 0.068, 0.28, BLACK_TRIM, bevel=0.008, segs=2, rx=-14)

    # Realistic front & rear spoked scooter wheels + telescopic forks + shock absorber
    for b, z, rad in (("foreleg_L", 0.58, 0.27), ("hindleg_L", -0.56, 0.26)):
        with m.on(b):
            m.wheel(0.055, rad, z, rad, 0.11, spokes=6, rim_mat=STEEL, tire_mat=RUBBER_BLK, both_sides=True)
            for s, x in SIDES:
                if z > 0:
                    m.tube([(x * 0.085, rad, z), (x * 0.085, 0.74, z - 0.18)], [0.018, 0.022], CHROME, seg=14)
                    m.tube([(x * 0.085, rad, z), (x * 0.085, 0.46, z - 0.06)], 0.026, GUNMETAL, seg=14)
                else:
                    m.tube([(x * 0.095, rad, z), (x * 0.095, 0.58, z + 0.14)], 0.020, GUNMETAL, seg=12)
                    # Red coil-over rear shock
                    m.cyl(x * 0.095, 0.38, z + 0.06, 0.024, 0.18, ("paint", "#9a2220"), seg=14, rx=22)


# ---------------------------------------------------------------- Boss Level 1: RAJA MACET (5.6m hero!)
def _car_hood_plate(m, color_mat, flip_x=1):
    """Curved battered sedan hood & bumper assembly used for Raja Macet's chest armor."""
    def hood_ring(y, inset=0.0):
        return [
            (0.01 * flip_x, y, 0.0),
            (0.16 * flip_x * (1 - inset), y, -0.02),
            (0.24 * flip_x * (1 - inset), y, -0.10),
            (0.22 * flip_x * (1 - inset), y, -0.16),
            (0.01 * flip_x, y, -0.13),
        ]
    m.loft([
        hood_ring(-0.15, 0.08), hood_ring(-0.08, 0.0), hood_ring(0.06, 0.0), hood_ring(0.16, 0.12),
    ], color_mat, subsurf=1)
    # Recessed headlight & bumper vent on lower hood edge
    m.box(0.14 * flip_x, -0.09, -0.03, 0.085, 0.042, 0.035, ("glow", "#fff0c8", {"emit": 2.4}), bevel=0.008, segs=2, ry=-20 * flip_x)
    m.box(0.12 * flip_x, -0.135, -0.02, 0.12, 0.028, 0.045, GUNMETAL, bevel=0.006, segs=2, ry=-18 * flip_x)


def _angkot_pauldron(m, flip_x=1):
    """Sculpted weathered green Indonesian Angkot minivan cab shell mounted as colossal shoulder armor."""
    GREEN_ANG = ("paint", "#256634", {"rough": 0.42, "scale": 2.5, "wear": 0.55, "rust": 0.25})
    STRIPE_WHT = ("paint", "#ccc8bc", {"rough": 0.48, "scale": 3.0, "wear": 0.5})
    # Smooth curved minivan cab silhouette
    def cab_ring(z, w, y0, y1):
        return [
            (-w * 0.85, y0, z), (w * 0.85, y0, z), (w, (y0 + y1) * 0.45, z),
            (w * 0.88, y1, z), (-w * 0.88, y1, z), (-w, (y0 + y1) * 0.45, z),
        ]
    m.loft([
        cab_ring(-0.22, 0.12, -0.08, 0.14),
        cab_ring(-0.16, 0.15, -0.12, 0.17),
        cab_ring(0.08, 0.15, -0.12, 0.17),
        cab_ring(0.18, 0.14, -0.11, 0.12),
        cab_ring(0.24, 0.11, -0.08, 0.04),
    ], GREEN_ANG, subsurf=1)
    # White Jakarta Angkot side livery stripe + recessed dark cabin windows + front grille/headlights
    m.box(0, -0.02, -0.01, 0.305, 0.028, 0.42, STRIPE_WHT, bevel=0.004, segs=2)
    m.box(0, 0.08, 0.185, 0.23, 0.095, 0.022, GLASS_DARK, bevel=0.008, segs=2, rx=-26)
    for sx in (1, -1):
        m.box(sx * 0.148, 0.075, -0.04, 0.016, 0.088, 0.24, GLASS_DARK, bevel=0.005, segs=2)
    m.box(0, -0.045, 0.235, 0.24, 0.045, 0.032, GUNMETAL, bevel=0.006, segs=2)
    for sx in (1, -1):
        m.box(sx * 0.085, -0.015, 0.232, 0.052, 0.032, 0.022, ("glow", "#ffefc4", {"emit": 2.2}), bevel=0.005, segs=2)
    # Crushed mini rubber tire tucked beneath wheel well
    m.wheel(0.11 * flip_x, -0.12, 0.08, 0.072, 0.055, spokes=5, rim_mat=STEEL, tire_mat=RUBBER_BLK)


def boss_raja_macet(m):
    """Raja Macet — The Gridlock King (ref_boss_raja_macet.png, 5.6m colossal industrial scrap-metal mecha).

    Built in 1.8m base units (scaled x3.111 by build.py to 5.6m). Weak points align with bosses.json:
      - forearm_L/R claws at (±0.54, 0.83, 0.215)
      - chest traffic light core at (0, 1.26, 0.305)
      - shin_L/R knee/shin shock assemblies
    """
    ENDO = ("gunmetal", "#1e2127", {"rough": 0.36, "scale": 2.5, "wear": 0.45})
    RUST_STEEL = ("paint", "#363a42", {"rough": 0.46, "scale": 2.5, "wear": 0.45, "rust": 0.25})
    RED_HOOD = ("paint", "#9e201a", {"rough": 0.32, "scale": 2.5, "wear": 0.35, "rust": 0.15})
    YEL_HOOD = ("paint", "#d29216", {"rough": 0.34, "scale": 2.5, "wear": 0.35, "rust": 0.15})
    CON_ORANGE = ("paint", "#cc4e18", {"rough": 0.44, "scale": 4.0, "wear": 0.4})
    WHT_STRIPE = ("paint", "#d4d0c8", {"rough": 0.45, "scale": 4.0})
    RED_SHOCK = ("paint", "#962420", {"rough": 0.35, "scale": 4.0})
    TL_RED = ("glow", "#ff261e", {"emit": 3.5})
    TL_YEL = ("glow", "#ffb81a", {"emit": 3.5})
    TL_GRN = ("glow", "#22e668", {"emit": 3.5})

    # 1) Pelvis & Spine Hydraulic Endoskeleton
    with m.on("hips"):
        m.box(0, 0.94, 0, 0.34, 0.18, 0.26, ENDO, bevel=0.032, segs=3)
        m.box(0, 0.90, 0.13, 0.14, 0.17, 0.10, RUST_STEEL, bevel=0.022, segs=3, taper=1.3)
        for s, x in SIDES:
            m.cyl(x * 0.17, 0.92, 0, 0.072, 0.06, CHROME, seg=20, rz=-90 * x, bevel=0.008)
            m.box(x * 0.18, 0.96, 0.08, 0.12, 0.10, 0.14, YEL_HOOD, bevel=0.018, segs=2, rz=-16 * x)
    with m.on("spine"):
        m.cyl(0, 0.98, 0, 0.105, 0.28, ENDO, seg=22)
        for i in range(4):
            m.ring(0, 1.03 + i * 0.055, 0, 0.125, 0.018, RUST_STEEL, seg=24, tube=8)
        # Diagonal chrome hydraulic pistons bracing waist
        for s, x in SIDES:
            m.tube([(x * 0.13, 0.99, 0.07), (x * 0.18, 1.24, 0.09)], 0.019, CHROME, seg=12)
            m.tube([(x * 0.13, 0.99, 0.07), (x * 0.155, 1.12, 0.08)], 0.030, ENDO, seg=12)
            m.tube([(x * 0.12, 1.01, -0.09), (x * 0.17, 1.26, -0.10)], 0.022, ENDO, seg=12)
            # Braided black hydraulic hoses curving along waist
            m.tube([(x * 0.16, 1.02, 0.02), (x * 0.22, 1.12, 0.04), (x * 0.18, 1.25, 0.02)], 0.014, RUBBER_BLK, seg=10)

    # 2) Massive Torso Chassis + Split Red/Yellow Crushed Car-Hood Chest + Authentic Jakarta Traffic Light Core!
    with m.on("chest"):
        m.box(0, 1.38, -0.03, 0.50, 0.34, 0.34, ENDO, bevel=0.045, segs=3)
        # Rear backpack made from stacked crushed angkot/engine chassis + dual exhaust stacks
        m.box(0, 1.38, -0.24, 0.38, 0.32, 0.18, RUST_STEEL, bevel=0.032, segs=3)
        for s, x in SIDES:
            m.cyl(x * 0.15, 1.44, -0.32, 0.032, 0.26, CHROME, seg=18, rx=-14, bevel=0.005)
        # Split crimson-red (left) & yellow-taxi (right) curved car-hood chest armor plates
        with m.at(0.06, 1.38, 0.24, rx=-10, ry=16):
            _car_hood_plate(m, RED_HOOD, flip_x=1)
        with m.at(-0.06, 1.38, 0.24, rx=-10, ry=-16):
            _car_hood_plate(m, YEL_HOOD, flip_x=-1)
        # Central Jakarta 3-Lamp Traffic Light Core right on chest weak point!
        m.box(0, 1.35, 0.22, 0.145, 0.38, 0.12, ENDO, bevel=0.018, segs=3)
        for idx, (ly, lmat) in enumerate(((1.465, TL_RED), (1.350, TL_YEL), (1.235, TL_GRN))):
            m.sphere(0, ly, 0.278, 0.046, lmat, s=(1.0, 1.0, 0.45), seg=18, rings=12)
            # Authentic curved metal traffic light hood visor over each lens
            m.ring(0, ly + 0.008, 0.282, 0.052, 0.008, ENDO, seg=20, tube=8, rx=90, arc=0.55)
        # Curved streetlamp gooseneck antenna rising behind right shoulder
        m.tube([(-0.18, 1.54, -0.10), (-0.24, 1.66, -0.06), (-0.34, 1.68, 0.04)], [0.016, 0.014, 0.012], RUST_STEEL, seg=10)
        m.box(-0.37, 1.67, 0.07, 0.09, 0.03, 0.05, STEEL, bevel=0.008, segs=2, rz=-15)

    # 3) Engine-Block Armored Head + Glowing Twin Headlight Eyes + Traffic-Cone Crown Horns!
    with m.on("head"):
        m.cyl(0, 1.53, 0, 0.068, 0.10, ENDO, seg=18)
        m.sphere(0, 1.68, 0.01, 0.145, ENDO, s=(1.02, 0.96, 1.06), seg=22, rings=16)
        m.box(0, 1.68, 0.075, 0.20, 0.17, 0.14, RUST_STEEL, bevel=0.032, segs=3)
        # Green painted helmet brow plate + mechanical jaw grille
        m.box(0, 1.755, 0.07, 0.22, 0.055, 0.18, ("paint", "#256634", {"wear": 0.55}), bevel=0.016, segs=2)
        for i in range(5):
            m.box(-0.056 + i * 0.028, 1.612, 0.145, 0.016, 0.055, 0.024, CHROME, bevel=0.003, segs=2)
        # Glowing red twin headlight eyes
        for s, x in SIDES:
            m.cyl(x * 0.058, 1.692, 0.135, 0.036, 0.028, CHROME, seg=18, rx=90, bevel=0.004)
            m.sphere(x * 0.058, 1.692, 0.158, 0.028, TL_RED, s=(1, 1, 0.55), seg=14, rings=10)
        # 3 angled orange-and-white striped Jakarta traffic-cone crown spikes
        for cx, ang, h_c in ((-0.085, 22, 0.16), (0.0, 0, 0.19), (0.085, -22, 0.16)):
            with m.at(cx, 1.78, 0.02, rz=ang):
                m.cyl(0, 0, 0, 0.034, h_c, CON_ORANGE, r2=0.008, seg=16, bevel=0.003)
                m.cyl(0, h_c * 0.42, 0, 0.025, h_c * 0.22, WHT_STRIPE, r2=0.019, seg=16)

    # 4) Colossal Arms: Angkot Minivan Shoulder Pauldrons + Yellow Hydraulic Forearms + Massive 3-Claw Scrap Crushers!
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            # Heavy rotary shoulder joint drum
            m.cyl(x * 0.28, 1.46, 0, 0.095, 0.14, ENDO, seg=20, rz=-90 * x, bevel=0.012)
            # Weathered Green Angkot Minivan Cab Shoulder Pauldron!
            with m.at(x * 0.42, 1.50, 0.0, rx=14, ry=10 * x, rz=-22 * x):
                _angkot_pauldron(m, flip_x=x)
            # Armored hydraulic upper arm truss + chrome ram
            m.tube([(x * 0.34, 1.44, 0), (x * 0.42, 1.16, 0.02)], [0.068, 0.058], ENDO, seg=16)
            m.tube([(x * 0.39, 1.40, 0.06), (x * 0.46, 1.18, 0.06)], 0.022, CHROME, seg=12)
            m.box(x * 0.41, 1.29, 0.02, 0.11, 0.18, 0.13, YEL_HOOD, bevel=0.022, segs=2, rz=-12 * x)

        with m.on(f"forearm_{s}"):
            # Elbow joint drum + yellow industrial excavator forearm plating + twin chrome rams
            m.cyl(x * 0.44, 1.14, 0.02, 0.072, 0.12, ENDO, seg=18, rz=-90 * x, bevel=0.010)
            m.tube([(x * 0.44, 1.12, 0.02), (x * 0.50, 0.86, 0.10)], [0.088, 0.095], YEL_HOOD, seg=18, squash=(1.1, 1.0))
            m.box(x * 0.50, 0.99, 0.11, 0.15, 0.24, 0.16, YEL_HOOD, bevel=0.026, segs=3, rx=-14, rz=-10 * x)
            for ox in (-0.055, 0.055):
                m.tube([(x * 0.44 + ox, 1.12, 0.09), (x * 0.51 + ox, 0.86, 0.17)], 0.018, CHROME, seg=12)
            # Massive rotary wrist cuff & 3 curved jagged scrap-crusher steel claws!
            wx, wy, wz = x * 0.52, 0.83, 0.13
            m.cyl(wx, wy + 0.03, wz, 0.105, 0.075, ENDO, seg=22, rx=165, bevel=0.012)
            for k in range(3):
                ang = k / 3 * TAU + (0.4 if x > 0 else -0.4)
                ca, sa = math.cos(ang), math.sin(ang)
                m.tube([
                    (wx + ca * 0.065, wy, wz + sa * 0.065),
                    (wx + ca * 0.125, wy - 0.10, wz + sa * 0.125 + 0.03),
                    (wx + ca * 0.105, wy - 0.21, wz + sa * 0.105 + 0.04),
                    (wx + ca * 0.028, wy - 0.29, wz + sa * 0.028 + 0.02),
                ], [0.036, 0.032, 0.022, 0.005], RUST_STEEL, seg=10, steps=3, squash=(0.55, 1.35))

        # 5) Heavy Shock-Absorber Legs & Colossal Heavy Treaded Truck-Tire Feet!
        with m.on(f"thigh_{s}"):
            m.tube([(x * 0.16, 0.92, 0), (x * 0.19, 0.52, 0.02)], [0.095, 0.082], ENDO, seg=18)
            m.box(x * 0.21, 0.74, 0.06, 0.15, 0.30, 0.16, YEL_HOOD if x < 0 else RED_HOOD, bevel=0.028, segs=3, rz=-6 * x)
            m.tube([(x * 0.24, 0.86, 0.08), (x * 0.25, 0.54, 0.08)], 0.024, CHROME, seg=12)

        with m.on(f"shin_{s}"):
            # Mechanical knee drum + red coil-over shock absorber + bolted shin armor
            m.cyl(x * 0.20, 0.51, 0.03, 0.082, 0.13, ENDO, seg=20, rz=-90 * x, bevel=0.012)
            m.box(x * 0.20, 0.52, 0.11, 0.14, 0.12, 0.075, YEL_HOOD, bevel=0.022, segs=2)
            m.tube([(x * 0.20, 0.48, 0.01), (x * 0.21, 0.16, 0.02)], [0.078, 0.072], ENDO, seg=18)
            # Exposed red suspension coil shock on front of shin!
            m.cyl(x * 0.20, 0.22, 0.095, 0.018, 0.24, CHROME, seg=12)
            for ci in range(7):
                m.ring(x * 0.20, 0.25 + ci * 0.028, 0.095, 0.036, 0.0085, RED_SHOCK, seg=18, tube=6)
            m.box(x * 0.26, 0.34, 0.02, 0.08, 0.26, 0.16, RED_HOOD if x > 0 else YEL_HOOD, bevel=0.020, segs=2)
            # Colossal twin heavy treaded truck-tire feet with steel ankle clamp!
            m.box(x * 0.21, 0.18, 0.04, 0.24, 0.08, 0.26, ENDO, bevel=0.018, segs=2)
            for tx in (-0.068, 0.068):
                m.wheel(x * 0.21 + tx + 0.052, 0.118, 0.055, 0.118, 0.105, spokes=5, rim_mat=STEEL, tire_mat=RUBBER_BLK, both_sides=True)
            # Heavy steel front toe claws gripping tire treads
            for tc in (-0.08, 0.0, 0.08):
                m.box(x * 0.21 + tc, 0.11, 0.17, 0.038, 0.11, 0.06, RUST_STEEL, bevel=0.010, segs=2, rx=20)


ENEMIES_L1_PBR = {
    "thug": (thug, "humanoid", 1.75),
    "clown": (clown, "humanoid", 1.8),
    "drone": (drone, "humanoid", 0.9),
    "rogue_motor": (rogue_motor, "quad", 1.3),
    "civ_vendor": (civ_vendor, "humanoid", 1.7),
    "civ_tourist": (civ_tourist, "humanoid", 1.75),
}

BOSSES_L1_PBR = {
    "boss_raja_macet": (boss_raja_macet, "humanoid", 5.6),
}
