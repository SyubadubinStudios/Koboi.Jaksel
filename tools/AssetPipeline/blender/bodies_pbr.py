"""Reusable realistic Subsurf PBR body archetypes for all Koboi Jaksel enemies, civilians & bosses.

Every archetype aligns strictly to kjlib.HUMANOID (1.8 m base) or kjlib.QUAD (1.0 m shoulder height) skeletons
and uses Catmull-Clark Subdivision Surface, smooth multi-segment bevels, and Cycles procedural PBR shaders.
"""
import math

from pbr_bake import TAU

SIDES = (("L", 1), ("R", -1))

# Shared realistic grounded PBR materials
SKIN_ID = ("skin", "#a6704c", {"scale": 5.0})
SKIN_TAN = ("skin", "#986442", {"scale": 5.0})
SKIN_FAIR = ("skin", "#c89674", {"scale": 5.0})
SKIN_PALE = ("skin", "#b8b0a4", {"scale": 5.0})
SKIN_GHOST = ("skin", "#8d9286", {"scale": 5.0})
SKIN_CLOWN = ("cloth", "#cbc4b8", {"rough": 0.72, "scale": 7.0})
HAIR_BLK = ("hair", "#181514", {"scale": 6.0})
HAIR_BRN = ("hair", "#32241a", {"scale": 6.0})
HAIR_GRY = ("hair", "#7e8288", {"scale": 6.0})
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
VELVET_BLK = ("cloth", "#141418", {"rough": 0.94, "scale": 7.0})
SHOE_WHT = ("leather", "#cfc9be", {"scale": 6.0, "wear": 0.25})
SOLE_RUB = ("rubber", "#b8b2a6", {"scale": 6.0})
RUBBER_BLK = ("rubber", "#16171b", {"scale": 4.0})

GUNMETAL = ("gunmetal", "#252930", {"rough": 0.34, "scale": 3.5, "wear": 0.45})
STEEL = ("steel", "#9ea6b0", {"rough": 0.26, "scale": 4.0})
CHROME = ("chrome", "#cdd4dc", {"rough": 0.12, "scale": 4.0})
GOLD = ("gold", "#c59836", {"rough": 0.22, "scale": 6.0})
BRASS = ("brass", "#b48a3a", {"rough": 0.30, "scale": 5.0})
GLASS_DARK = ("glass", "#10161e", {"scale": 5.0})
CARBON = ("denim", "#1c1f24", {"rough": 0.36, "scale": 14.0})
IVORY = ("ivory", "#e6e0d2", {"rough": 0.24, "scale": 6.0})


def lerp3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def oval_ring(cx, cy, cz, rx, rz, n=16, flat_back=1.0, flat_front=1.0):
    pts = []
    for i in range(n):
        a = i / n * TAU
        ca, sa = math.cos(a), math.sin(a)
        sz = rz * (flat_front if sa > 0 else flat_back)
        pts.append((cx + ca * rx, cy, cz + sa * sz))
    return pts


def arm_pts(x, bulk=1.0):
    s = (x * 0.195 * bulk, 1.415, -0.006)
    e = (x * 0.258 * bulk, 1.155, -0.016)
    h = (x * 0.296 * bulk, 0.910, 0.014)
    return [s, lerp3(s, e, 0.45), lerp3(s, e, 0.90), lerp3(e, h, 0.12), lerp3(e, h, 0.55), h]


def leg_pts(x, bulk=1.0):
    s = (x * 0.092 * bulk, 0.925, 0.0)
    e = (x * 0.112 * bulk, 0.495, 0.014)
    h = (x * 0.120 * bulk, 0.088, -0.008)
    return [s, lerp3(s, e, 0.45), lerp3(s, e, 0.90), lerp3(e, h, 0.12), lerp3(e, h, 0.55), h]


def limb_weights(n, a, b):
    ws = []
    for i in range(n):
        t = i / (n - 1)
        w = min(1.0, max(0.0, (t - 0.38) / 0.24))
        ws.append({a: 1.0 - w, b: w} if 0 < w < 1 else {a if w == 0 else b: 1.0})
    return ws


# ---------------------------------------------------------------- 1. Realistic Anatomical Human
def realistic_head(
    m,
    skin=SKIN_ID,
    hair=HAIR_BLK,
    hairstyle="slick",
    mustache=False,
    sunglasses=False,
    clown_makeup=False,
    glow_eyes=None,
    y=1.665,
    scale=1.0,
):
    """True 1:7.5 realistic adult human head (Subsurf sculpted skull/jaw/nose/eyelids/lips)."""
    with m.on("head"), m.at(0, y, 0, s=scale):
        stations = [
            (-0.185, -0.012, 0.056, 0.056, 0.056),
            (-0.145, -0.014, 0.050, 0.052, 0.052),
            (-0.118, -0.006, 0.048, 0.068, 0.054),
            (-0.096, 0.008, 0.044, 0.082, 0.056),
            (-0.072, 0.006, 0.060, 0.086, 0.066),
            (-0.042, 0.004, 0.068, 0.088, 0.076),
            (-0.010, 0.000, 0.071, 0.086, 0.084),
            (0.024, -0.002, 0.070, 0.089, 0.088),
            (0.064, -0.006, 0.072, 0.084, 0.092),
            (0.102, -0.012, 0.064, 0.074, 0.084),
            (0.124, -0.014, 0.036, 0.044, 0.048),
        ]
        rings = []
        for sy, sz, rx, rzf, rzb in stations:
            ring = []
            for i in range(16):
                a = i / 16 * TAU
                ca, sa = math.cos(a), math.sin(a)
                z_r = rzf if sa > 0 else rzb
                indent = -0.008 if (-0.020 < sy < 0.015 and sa > 0.55 and 0.20 < abs(ca) < 0.70) else 0.0
                ring.append((ca * rx, sy, sz + sa * (z_r + indent)))
            rings.append(ring)
        m.loft(rings, skin, subsurf=2)

        # Sculpted nose bridge, tip & nostrils
        m.tube(
            [(0, 0.022, 0.083), (0, 0.004, 0.093), (0, -0.016, 0.101), (0, -0.026, 0.097)],
            [0.010, 0.0095, 0.0125, 0.009], skin, seg=12, steps=2, squash=(0.95, 0.85),
        )
        for s in (1, -1):
            m.sphere(s * 0.010, -0.024, 0.093, 0.0075, skin, s=(0.9, 0.78, 0.9), seg=10, rings=8)
        if clown_makeup:
            m.sphere(0, -0.018, 0.103, 0.0165, LIPS_CLOWN, seg=16, rings=10)

        # Recessed eyes + eyelids + brows + ears
        for s in (1, -1):
            ex, ey, ez = s * 0.030, 0.008, 0.077
            if glow_eyes:
                m.sphere(ex, ey, ez - 0.001, 0.0135, ("cloth", "#100d0e", {"rough": 0.92}), s=(1.1, 0.95, 0.5), seg=12, rings=8)
                m.sphere(ex, ey, ez + 0.006, 0.0088, glow_eyes, s=(1.1, 0.9, 0.5), seg=12, rings=8)
            else:
                m.sphere(ex, ey, ez, 0.0120, EYE_WHITE, seg=12, rings=9)
                m.sphere(ex * 0.98, ey, ez + 0.0095, 0.0062, ("wood", "#3c2618"), s=(1, 1, 0.45), seg=10, rings=7)
                m.sphere(ex * 0.98, ey, ez + 0.0112, 0.0032, EYE_DARK, s=(1, 1, 0.4), seg=8, rings=6)
            m.tube(
                [(ex - s * 0.013, ey, ez + 0.003), (ex, ey + 0.0085, ez + 0.009), (ex + s * 0.013, ey - 0.001, ez + 0.002)],
                [0.003, 0.0045, 0.003], skin, seg=8, steps=2,
            )
            m.tube(
                [(ex - s * 0.012, ey - 0.002, ez + 0.003), (ex, ey - 0.0075, ez + 0.008), (ex + s * 0.012, ey - 0.002, ez + 0.002)],
                [0.0025, 0.0036, 0.0025], skin, seg=8, steps=2,
            )
            if clown_makeup:
                m.sphere(ex, ey + 0.013, ez + 0.004, 0.014, ("cloth", "#395272"), s=(1.0, 1.35, 0.3), seg=10, rings=8)
            m.tube(
                [(s * 0.012, 0.025, 0.088), (s * 0.030, 0.030, 0.085), (s * 0.052, 0.024, 0.072)],
                [0.0042, 0.0048, 0.0022], hair, seg=8, steps=2,
            )
            m.tube(
                [(s * 0.070, 0.018, -0.004), (s * 0.081, 0.008, -0.012), (s * 0.078, -0.014, -0.012), (s * 0.068, -0.024, -0.004)],
                [0.0055, 0.0075, 0.0068, 0.0055], skin, seg=8, steps=2, squash=(0.6, 1.2),
            )

        # Lips
        lip_mat = LIPS_CLOWN if clown_makeup else LIPS
        m.tube(
            [(-0.023, -0.052, 0.080), (-0.009, -0.048, 0.090), (0, -0.050, 0.091), (0.009, -0.048, 0.090), (0.023, -0.052, 0.080)],
            [0.0022, 0.0052, 0.0045, 0.0052, 0.0022], lip_mat, seg=8, steps=2,
        )
        m.tube(
            [(-0.020, -0.054, 0.080), (0, -0.061, 0.089), (0.020, -0.054, 0.080)],
            [0.0022, 0.0058, 0.0022], lip_mat, seg=8, steps=2,
        )

        if mustache:
            m.tube(
                [(-0.026, -0.046, 0.084), (-0.010, -0.039, 0.093), (0, -0.040, 0.095), (0.010, -0.039, 0.093), (0.026, -0.046, 0.084)],
                [0.0032, 0.0056, 0.0050, 0.0056, 0.0032], hair, seg=8, steps=2,
            )

        if sunglasses:
            for s in (1, -1):
                m.box(s * 0.033, 0.010, 0.090, 0.042, 0.027, 0.007, GLASS_DARK, bevel=0.003, segs=2, ry=-12 * s)
                m.ring(s * 0.033, 0.010, 0.089, 0.020, 0.0024, RUBBER_BLK, seg=18, tube=6, rx=90, ry=-12 * s)
                m.tube([(s * 0.056, 0.014, 0.082), (s * 0.072, 0.014, 0.045), (s * 0.074, 0.012, -0.010), (s * 0.072, -0.004, -0.024)], 0.0025, RUBBER_BLK, seg=6)
            m.box(0, 0.014, 0.093, 0.024, 0.005, 0.005, RUBBER_BLK, bevel=0.001, segs=2)

        # Hair styles
        if hairstyle == "slick":
            m.sphere(0, 0.040, -0.016, 0.080, hair, s=(0.95, 1.04, 1.12), seg=20, rings=14, disp=0.04, disp_freq=6.0)
            m.sphere(0, -0.018, -0.058, 0.060, hair, s=(1.08, 1.05, 0.80), seg=16, rings=10, disp=0.05, disp_freq=7.0)
            for i in range(9):
                a = -0.95 + i * 0.238
                m.tube(
                    [(math.sin(a) * 0.052, 0.078, 0.068 - abs(a) * 0.02),
                     (math.sin(a) * 0.072, 0.118, 0.005),
                     (math.sin(a) * 0.074, 0.062, -0.082),
                     (math.sin(a) * 0.068, -0.045, -0.095)],
                    [0.014, 0.018, 0.019, 0.010], hair, seg=8, steps=2,
                )
        elif hairstyle == "short":
            m.sphere(0, 0.036, -0.016, 0.079, hair, s=(0.95, 1.02, 1.10), seg=20, rings=12, disp=0.045, disp_freq=8.0)
            m.sphere(0, -0.022, -0.052, 0.054, hair, s=(1.05, 0.88, 0.78), seg=14, rings=10)
        elif hairstyle == "bun":
            m.sphere(0, 0.038, -0.018, 0.081, hair, s=(0.96, 1.03, 1.12), seg=20, rings=12, disp=0.04, disp_freq=7.0)
            m.sphere(0, 0.095, -0.098, 0.052, hair, s=(1.05, 0.92, 0.92), seg=16, rings=12, disp=0.06, disp_freq=7.0)
            m.ring(0, 0.078, -0.075, 0.042, 0.009, ("cloth", "#c84672"), seg=16, tube=6, rx=52)
            for s in (1, -1):
                m.tube([(s * 0.058, 0.062, 0.048), (s * 0.078, -0.005, 0.022), (s * 0.068, -0.085, 0.010)], [0.015, 0.014, 0.006], hair, seg=8, steps=2)
        elif hairstyle == "long":
            m.sphere(0, 0.040, -0.016, 0.082, hair, s=(0.98, 1.05, 1.14), seg=20, rings=14, disp=0.05, disp_freq=6.0)
            for i in range(13):
                a = math.radians(-115 + i * 19.2)
                r0 = 0.082
                m.tube(
                    [(math.sin(a) * r0, 0.065, -math.cos(a) * r0 * 0.95 - 0.01),
                     (math.sin(a) * (r0 + 0.022), -0.06, -math.cos(a) * (r0 + 0.025) - 0.02),
                     (math.sin(a) * (r0 + 0.032), -0.24 - (i % 3) * 0.04, -math.cos(a) * (r0 + 0.03) - 0.03),
                     (math.sin(a) * (r0 + 0.020), -0.44 - (i % 4) * 0.05, -math.cos(a) * (r0 + 0.02) - 0.02)],
                    [0.022, 0.024, 0.018, 0.004], hair, seg=8, steps=2,
                )
        elif hairstyle == "clown_curly":
            for i in range(26):
                ang = -1.45 + (i % 13) * 0.241
                row = i // 13
                rad = 0.092 + row * 0.012
                cy = 0.055 + math.cos(ang) * 0.058 - row * 0.028
                cx = math.sin(ang) * rad
                cz = -0.018 - abs(math.sin(ang)) * 0.018 - row * 0.034
                m.sphere(cx, cy, cz, 0.034 + (i % 3) * 0.006, hair, seg=10, rings=8, disp=0.22, disp_freq=5.5)


def realistic_hand_char(m, x, wrist, skin):
    hx, hy, hz = wrist
    m.sphere(hx, hy - 0.038, hz + 0.002, 0.034, skin, s=(0.48, 1.05, 0.94), seg=14, rings=10)
    for i in range(4):
        z = hz + 0.028 - i * 0.0175
        ln = (0.058, 0.068, 0.063, 0.048)[i]
        m.tube(
            [(hx, hy - 0.064, z), (hx + x * 0.003, hy - 0.064 - ln * 0.55, z + 0.002), (hx - x * 0.015, hy - 0.064 - ln, z + 0.004)],
            [0.0095, 0.0085, 0.0062], skin, seg=8, steps=2,
        )
    m.tube(
        [(hx, hy - 0.018, hz + 0.026), (hx - x * 0.010, hy - 0.048, hz + 0.048), (hx - x * 0.015, hy - 0.076, hz + 0.048)],
        [0.0125, 0.0105, 0.0072], skin, seg=8, steps=2,
    )


def realistic_shoe(m, x, upper_mat, sole_mat=SOLE_RUB, boot=False):
    m.tube(
        [(x, 0.054, -0.044), (x, 0.056, 0.015), (x, 0.048, 0.085), (x, 0.038, 0.145), (x, 0.030, 0.168)],
        [0.042, 0.047, 0.047, 0.041, 0.022], upper_mat, seg=16, steps=3, squash=(0.95, 0.72), subsurf=1,
    )
    if boot:
        m.cyl(x, 0.055, -0.014, 0.048, 0.095, upper_mat, r2=0.052, seg=16, bevel=0.006)
    m.tube(
        [(x, 0.014, -0.052), (x, 0.014, 0.020), (x, 0.014, 0.105), (x, 0.015, 0.166)],
        [0.044, 0.048, 0.049, 0.038], sole_mat, seg=16, steps=2, squash=(1.02, 0.34),
    )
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
    hands_mat=None,
    sleeve=0.38,
    shorts=False,
    baggy=1.0,
    bulk=1.0,
    belly=0.0,
    belt=True,
    boot=False,
    shoes=True,
    face=True,
    **head_kw,
):
    """True realistic adult human body (1.8 m scale, Subsurf sculpted torso & limbs with natural cloth wrinkles)."""
    torso_spec = [
        (0.830, 0.145, 0.096, 0.112, {"hips": 1.0}),
        (0.920, 0.172, 0.112 + belly * 0.45, 0.128, {"hips": 1.0}),
        (0.990, 0.156 + belly * 0.18, 0.106 + belly * 0.72, 0.114, {"hips": 0.7, "spine": 0.3}),
        (1.075, 0.148 + belly * 0.25, 0.106 + belly * 0.85, 0.106, {"hips": 0.2, "spine": 0.8}),
        (1.185, 0.164 + belly * 0.14, 0.118 + belly * 0.45, 0.112, {"spine": 0.85, "chest": 0.15}),
        (1.295, 0.186, 0.128 + belly * 0.18, 0.118, {"spine": 0.2, "chest": 0.8}),
        (1.395, 0.205, 0.118, 0.110, {"chest": 1.0}),
        (1.448, 0.162, 0.092, 0.092, {"chest": 1.0}),
        (1.488, 0.082, 0.064, 0.066, {"chest": 1.0}),
        (1.515, 0.058, 0.056, 0.058, {"chest": 1.0}),
    ]
    lower_rings, lower_w = [], []
    for y, rx, rzf, rzb, bw in torso_spec[:4]:
        rz_avg = (rzf + rzb) / 2
        lower_rings.append(oval_ring(0, y, 0, rx * bulk * baggy, rz_avg * bulk * baggy, 16, rzb / rz_avg, rzf / rz_avg))
        lower_w.append(bw)
    m.loft(lower_rings, bottom_mat, subsurf=1, bones=lower_w, wrinkle=0.004 * baggy)

    upper_rings, upper_w = [], []
    for y, rx, rzf, rzb, bw in torso_spec[2:]:
        k = 1.04 if y < 1.05 else 1.0
        rz_avg = (rzf + rzb) / 2
        upper_rings.append(oval_ring(0, y, 0, rx * bulk * baggy * k, rz_avg * bulk * baggy * k, 16, rzb / rz_avg, rzf / rz_avg))
        upper_w.append(bw)
    m.loft(upper_rings, top_mat, subsurf=1, bones=upper_w, wrinkle=0.0045 * baggy)

    if belt:
        with m.on("hips"):
            m.lathe(
                [(0.162 * bulk + belly * 0.12, 0.962), (0.170 * bulk + belly * 0.14, 0.966),
                 (0.170 * bulk + belly * 0.14, 0.998), (0.162 * bulk + belly * 0.12, 1.002)],
                LEATHER_BRN, seg=24, squash=0.72 + belly * 0.35,
            )
            m.box(0, 0.982, (0.122 + belly * 0.65) * bulk, 0.048, 0.036, 0.012, GOLD, bevel=0.004, segs=2)

    hm = hands_mat or skin
    for s, x in SIDES:
        p = arm_pts(x, bulk)
        ws = limb_weights(len(p), f"upperarm_{s}", f"forearm_{s}")
        r_arm = [0.058 * bulk, 0.054 * bulk, 0.044 * bulk, 0.045 * bulk, 0.040 * bulk, 0.027 * bulk]
        m.tube(p, r_arm, skin, seg=16, steps=3, bones=ws, squash=(0.95, 1.05))
        if sleeve > 0.05:
            n_sl = max(2, min(len(p), round(1 + sleeve * (len(p) - 1))))
            sl_pts = [(x * 0.155 * bulk, 1.425, -0.006)] + p[:n_sl]
            sl_ws = [{"chest": 0.65, f"upperarm_{s}": 0.35}] + ws[:n_sl]
            sl_r = [0.068 * bulk * baggy] + [v * 1.16 * baggy for v in r_arm[:n_sl]]
            m.tube(sl_pts, sl_r, top_mat, seg=16, steps=3, bones=sl_ws, wrinkle=0.0045 * baggy)
        with m.on(f"forearm_{s}"):
            realistic_hand_char(m, x, p[-1], hm)

        g = leg_pts(x, bulk)
        lws = limb_weights(len(g), f"thigh_{s}", f"shin_{s}")
        if shorts:
            m.tube(g[:3], [0.104 * bulk, 0.094 * bulk, 0.086 * bulk], bottom_mat, seg=16, steps=3, bones=lws[:3], wrinkle=0.004)
            m.tube(g[2:], [0.064 * bulk, 0.060 * bulk, 0.061 * bulk, 0.041 * bulk], skin, seg=16, steps=3, bones=lws[2:])
        else:
            r_leg = [0.106 * bulk * baggy, 0.092 * bulk * baggy, 0.075 * bulk * baggy, 0.073 * bulk * baggy, 0.067 * bulk * baggy, 0.056 * bulk * baggy]
            m.tube(g, r_leg, bottom_mat, seg=16, steps=3, bones=lws, wrinkle=0.0055 * baggy)
        if shoes:
            with m.on(f"shin_{s}"):
                realistic_shoe(m, x * 0.120 * bulk, shoe_mat, sole_mat, boot=boot)

    if face:
        realistic_head(m, skin=skin, **head_kw)


# ---------------------------------------------------------------- 2. Realistic Industrial / Tactical Robot
def realistic_robot(
    m,
    primary,
    accent,
    dark=GUNMETAL,
    glow=("glow", "#54e0ff", {"emit": 2.8}),
    bulk=1.0,
    headkind="visor",
    hands="claw",
    tread=False,
    eye=1,
):
    """Articulated industrial/tactical mecha with chamfered armor shells, pistons, hoses, and mechanical hands/treads."""
    b = bulk
    # Pelvis & hydraulic spine
    with m.on("hips"):
        m.box(0, 0.94, 0, 0.28 * b, 0.15, 0.22 * b, dark, bevel=0.025, segs=3)
        m.box(0, 0.91, 0.10 * b, 0.12 * b, 0.16, 0.08 * b, primary, bevel=0.018, segs=2, taper=1.25)
        for s, x in SIDES:
            m.cyl(x * 0.14 * b, 0.93, 0, 0.056, 0.05 * b, CHROME, seg=18, rz=-90 * x, bevel=0.006)
            m.box(x * 0.15 * b, 0.96, 0.05 * b, 0.09 * b, 0.09, 0.13 * b, accent, bevel=0.014, segs=2, rz=-14 * x)
    with m.on("spine"):
        m.cyl(0, 0.98, 0, 0.088 * b, 0.27, dark, seg=20)
        for i in range(3):
            m.ring(0, 1.04 + i * 0.06, 0, 0.102 * b, 0.014, STEEL, seg=20, tube=6)
        for s, x in SIDES:
            m.tube([(x * 0.10 * b, 1.00, 0.06 * b), (x * 0.14 * b, 1.24, 0.08 * b)], 0.015, CHROME, seg=10)
            m.tube([(x * 0.11 * b, 1.02, -0.07 * b), (x * 0.15 * b, 1.25, -0.08 * b)], 0.014, RUBBER_BLK, seg=8)

    # Multi-layered chamfered torso chassis + reactor core + rear thruster/powerpack
    with m.on("chest"):
        m.box(0, 1.37, -0.02, 0.40 * b, 0.30, 0.27 * b, dark, bevel=0.036, segs=3)
        m.box(0, 1.40, 0.08 * b, 0.36 * b, 0.24, 0.16 * b, primary, bevel=0.034, segs=3, taper=1.14)
        # Chest armor vents & recessed glowing reactor core
        m.cyl(0, 1.36, 0.14 * b, 0.068 * min(b, 1.25), 0.045, dark, seg=22, rx=90, bevel=0.008)
        m.ring(0, 1.36, 0.175 * b, 0.066 * min(b, 1.25), 0.011, accent, seg=22, tube=8, rx=90)
        m.sphere(0, 1.36, 0.172 * b, 0.048 * min(b, 1.25), glow, s=(1, 1, 0.45), seg=16, rings=10)
        for s, x in SIDES:
            m.box(x * 0.13 * b, 1.43, 0.15 * b, 0.08 * b, 0.09, 0.04, accent, bevel=0.010, segs=2, ry=18 * x)
        # Rear power backpack + twin exhaust vents
        m.box(0, 1.38, -0.19 * b, 0.30 * b, 0.28, 0.14 * b, dark, bevel=0.028, segs=3)
        m.box(0, 1.42, -0.24 * b, 0.22 * b, 0.16, 0.08 * b, primary, bevel=0.018, segs=2)
        for s, x in SIDES:
            m.cyl(x * 0.11 * b, 1.46, -0.26 * b, 0.024, 0.16, STEEL, seg=14, rx=-14, bevel=0.004)

    # Head styles
    with m.on("head"):
        m.cyl(0, 1.52, 0, 0.055 * b, 0.10, dark, seg=18)
        if headkind == "dome":
            m.sphere(0, 1.66, 0.0, 0.135 * min(b, 1.25), primary, s=(1.04, 0.96, 1.04), seg=24, rings=16)
            m.ring(0, 1.60, 0.0, 0.132 * min(b, 1.25), 0.016, dark, seg=24, tube=8)
            m.box(0, 1.67, 0.10 * min(b, 1.25), 0.18 * min(b, 1.25), 0.078, 0.07, GLASS_DARK, bevel=0.022, segs=2)
            if eye == 2:
                for x in (1, -1):
                    m.cyl(x * 0.046 * min(b, 1.25), 1.67, 0.125 * min(b, 1.25), 0.024, 0.022, CHROME, seg=16, rx=90)
                    m.sphere(x * 0.046 * min(b, 1.25), 1.67, 0.142 * min(b, 1.25), 0.019, glow, s=(1, 1, 0.5), seg=12, rings=8)
            else:
                m.cyl(0, 1.67, 0.122 * min(b, 1.25), 0.046, 0.026, CHROME, seg=20, rx=90)
                m.sphere(0, 1.67, 0.145 * min(b, 1.25), 0.036, glow, s=(1, 1, 0.5), seg=14, rings=10)
            m.cyl(0.06, 1.76, -0.02, 0.008, 0.12, STEEL, seg=8)
            m.sphere(0.06, 1.88, -0.02, 0.016, glow, seg=10, rings=8)
        elif headkind == "cube":
            m.box(0, 1.67, 0.01, 0.24 * min(b, 1.22), 0.20, 0.22 * min(b, 1.22), primary, bevel=0.032, segs=3)
            m.box(0, 1.74, 0.04, 0.25 * min(b, 1.22), 0.05, 0.24 * min(b, 1.22), accent, bevel=0.014, segs=2)
            m.box(0, 1.66, 0.105 * min(b, 1.22), 0.18 * min(b, 1.22), 0.085, 0.04, GLASS_DARK, bevel=0.012, segs=2)
            for x in (1, -1):
                m.sphere(x * 0.048 * min(b, 1.22), 1.66, 0.126 * min(b, 1.22), 0.022, glow, s=(1.2, 0.85, 0.45), seg=12, rings=8)
            for i in range(4):
                m.box(-0.045 + i * 0.030, 1.59, 0.115 * min(b, 1.22), 0.014, 0.035, 0.018, STEEL, bevel=0.002, segs=2)
        else:  # sleek tactical "visor"
            m.sphere(0, 1.67, -0.01, 0.125 * min(b, 1.22), primary, s=(0.94, 1.02, 1.15), seg=20, rings=14)
            m.box(0, 1.66, 0.06 * min(b, 1.22), 0.17 * min(b, 1.22), 0.14, 0.15 * min(b, 1.22), primary, bevel=0.036, segs=3)
            m.box(0, 1.675, 0.122 * min(b, 1.22), 0.155 * min(b, 1.22), 0.044, 0.045, glow, bevel=0.012, segs=2)
            m.box(0, 1.715, 0.075 * min(b, 1.22), 0.18 * min(b, 1.22), 0.038, 0.16 * min(b, 1.22), accent, bevel=0.010, segs=2)
            for x in (1, -1):
                m.box(x * 0.095 * min(b, 1.22), 1.72, -0.02, 0.018, 0.14, 0.04, accent, bevel=0.004, segs=2, rx=-24)

    # Arms + Pauldrons + Hydraulic Forearms + Mechanical End Effectors
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.cyl(x * 0.21 * b, 1.43, 0, 0.068 * min(b, 1.25), 0.10, dark, seg=18, rz=-90 * x, bevel=0.008)
            # Curved layered shoulder pauldron
            m.box(x * 0.28 * b, 1.47, 0.0, 0.18 * b, 0.16, 0.22 * b, primary, bevel=0.038, segs=3, rz=-18 * x)
            m.box(x * 0.30 * b, 1.52, 0.0, 0.14 * b, 0.04, 0.18 * b, accent, bevel=0.012, segs=2, rz=-18 * x)
            m.tube([(x * 0.24 * b, 1.41, 0), (x * 0.29 * b, 1.17, 0.01)], [0.055 * b, 0.046 * b], dark, seg=14)
            m.tube([(x * 0.27 * b, 1.38, 0.05 * b), (x * 0.31 * b, 1.18, 0.05 * b)], 0.014, CHROME, seg=10)
            m.box(x * 0.28 * b, 1.28, 0.0, 0.09 * b, 0.16, 0.11 * b, primary, bevel=0.018, segs=2, rz=-10 * x)

        with m.on(f"forearm_{s}"):
            m.cyl(x * 0.30 * b, 1.15, 0.01, 0.056 * min(b, 1.25), 0.09, dark, seg=16, rz=-90 * x, bevel=0.008)
            m.tube([(x * 0.30 * b, 1.14, 0.01), (x * 0.33 * b, 0.90, 0.05)], [0.064 * b, 0.068 * b], primary, seg=16)
            m.box(x * 0.33 * b, 1.02, 0.04, 0.11 * b, 0.20, 0.12 * b, accent, bevel=0.022, segs=3, rx=-8)
            wx, wy, wz = x * 0.34 * b, 0.86, 0.06
            m.cyl(wx, wy + 0.02, wz, 0.065 * min(b, 1.25), 0.055, dark, seg=18, rx=170, bevel=0.008)
            if hands == "drill":
                with m.at(wx, wy, wz, rx=172):
                    m.cyl(0, 0, 0, 0.088 * min(b, 1.25), 0.07, dark, seg=18, bevel=0.008)
                    m.cyl(0, 0.065, 0, 0.082 * min(b, 1.25), 0.34, STEEL, r2=0.006, seg=18)
                    for k in range(5):
                        t = k / 5
                        m.ring(0, 0.09 + t * 0.25, 0, (0.080 - t * 0.062) * min(b, 1.25), 0.012, accent, seg=16, tube=6, rx=14)
            elif hands == "cannon":
                with m.at(wx, wy, wz, rx=172):
                    m.box(0, 0.11, 0, 0.13 * min(b, 1.25), 0.24, 0.14 * min(b, 1.25), dark, bevel=0.022, segs=3)
                    for ox in (-0.036, 0.036):
                        m.cyl(ox, 0.20, 0, 0.024, 0.18, GUNMETAL, seg=16, bevel=0.004)
                        m.cyl(ox, 0.37, 0, 0.017, 0.022, glow, seg=14)
                    m.ring(0, 0.24, 0, 0.068, 0.012, accent, seg=18, tube=6)
            elif hands == "claw":
                for k in range(3):
                    ang = k / 3 * TAU + (0.3 if x > 0 else -0.3)
                    ca, sa = math.cos(ang), math.sin(ang)
                    m.tube(
                        [(wx + ca * 0.042, wy, wz + sa * 0.042),
                         (wx + ca * 0.080, wy - 0.08, wz + sa * 0.080 + 0.02),
                         (wx + ca * 0.062, wy - 0.17, wz + sa * 0.062 + 0.03),
                         (wx + ca * 0.018, wy - 0.22, wz + sa * 0.018 + 0.02)],
                        [0.024, 0.020, 0.014, 0.004], STEEL, seg=8, steps=2, squash=(0.6, 1.3),
                    )
            else:
                m.box(wx, wy - 0.05, wz, 0.065, 0.095, 0.085, dark, bevel=0.015, segs=2)
                for k in range(4):
                    m.tube([(wx, wy - 0.08, wz + 0.026 - k * 0.017), (wx - x * 0.015, wy - 0.145, wz + 0.028 - k * 0.017)], [0.011, 0.008], STEEL, seg=8)

    # Legs or Tracked Tank Chassis
    if tread:
        with m.on("hips"):
            m.cyl(0, 0.42, 0, 0.14 * b, 0.50, dark, seg=20, bevel=0.015)
            m.box(0, 0.30, 0, 0.42 * b, 0.16, 0.44 * b, dark, bevel=0.025, segs=3)
            m.box(0, 0.36, 0.14 * b, 0.36 * b, 0.12, 0.24 * b, primary, bevel=0.022, segs=2)
        for s, x in SIDES:
            with m.on(f"shin_{s}"):
                tx = x * 0.25 * b
                # Rounded heavy industrial tank track pod + drive sprockets & road wheels
                m.tube(
                    [(tx, 0.14, -0.26 * b), (tx, 0.26, -0.26 * b), (tx, 0.30, 0.0), (tx, 0.26, 0.26 * b),
                     (tx, 0.14, 0.26 * b), (tx, 0.05, 0.18 * b), (tx, 0.05, -0.18 * b)],
                    0.072 * min(b, 1.25), RUBBER_BLK, seg=12, closed=True, squash=(1.35, 0.55),
                )
                m.box(tx, 0.18, 0, 0.14 * min(b, 1.25), 0.18, 0.46 * b, dark, bevel=0.025, segs=2)
                for iz in (-0.21, -0.07, 0.07, 0.21):
                    m.cyl(tx - x * 0.08 * min(b, 1.25), 0.14, iz * b, 0.072, 0.16 * min(b, 1.25), STEEL, seg=16, rz=-90 * x, bevel=0.008)
                # Top armored mudguard fender
                m.box(tx, 0.33, 0, 0.18 * min(b, 1.25), 0.04, 0.54 * b, accent, bevel=0.010, segs=2)
    else:
        for s, x in SIDES:
            with m.on(f"thigh_{s}"):
                m.tube([(x * 0.13 * b, 0.90, 0), (x * 0.15 * b, 0.52, 0.01)], [0.088 * b, 0.076 * b], dark, seg=16)
                m.box(x * 0.15 * b, 0.72, 0.03, 0.13 * b, 0.28, 0.15 * b, primary, bevel=0.026, segs=3)
                m.tube([(x * 0.18 * b, 0.84, 0.06), (x * 0.18 * b, 0.58, 0.06)], 0.016, CHROME, seg=10)
            with m.on(f"shin_{s}"):
                m.cyl(x * 0.15 * b, 0.50, 0.02, 0.064 * min(b, 1.25), 0.09, dark, seg=18, rz=-90 * x, bevel=0.008)
                m.box(x * 0.15 * b, 0.50, 0.09 * b, 0.11 * b, 0.12, 0.06, accent, bevel=0.018, segs=2)
                m.tube([(x * 0.15 * b, 0.48, 0.01), (x * 0.155 * b, 0.12, -0.01)], [0.082 * b, 0.074 * b], primary, seg=16)
                m.box(x * 0.155 * b, 0.30, 0.04, 0.14 * b, 0.32, 0.16 * b, primary, bevel=0.028, segs=3)
                # Heavy armored mechanical foot with articulated toe & heel pads
                m.box(x * 0.155 * b, 0.065, 0.04, 0.16 * b, 0.11, 0.29 * b, dark, bevel=0.026, segs=3)
                m.box(x * 0.155 * b, 0.045, 0.15 * b, 0.14 * b, 0.07, 0.10 * b, accent, bevel=0.016, segs=2)


# ---------------------------------------------------------------- 3. Realistic Draped Spirit / Robe Ghost
def realistic_robe_spirit(
    m,
    robe_mat,
    lining_mat,
    skin_mat,
    hair_mat,
    eye_glow,
    tatters=12,
    longhair=True,
    headless=False,
):
    """Flowing Subsurf wrinkled draped shroud/gown with tattered hem, gaunt hands, and cascading multi-lock hair."""
    # Seamless weighted Subsurf draped gown with deep organic cloth folds
    gown_spec = [
        (0.14, 0.31, 0.25, {"shin_L": 0.5, "shin_R": 0.5}),
        (0.38, 0.26, 0.21, {"shin_L": 0.35, "shin_R": 0.35, "thigh_L": 0.15, "thigh_R": 0.15}),
        (0.66, 0.22, 0.17, {"thigh_L": 0.45, "thigh_R": 0.45, "hips": 0.1}),
        (0.92, 0.18, 0.14, {"hips": 1.0}),
        (1.12, 0.155, 0.125, {"spine": 1.0}),
        (1.30, 0.185, 0.132, {"chest": 0.85, "spine": 0.15}),
        (1.42, 0.205, 0.122, {"chest": 1.0}),
        (1.48, 0.120, 0.088, {"chest": 1.0}),
        (1.52, 0.068, 0.064, {"chest": 1.0}),
    ]
    rings, bws = [], []
    for ri, (y, rx, rz, bw) in enumerate(gown_spec):
        n = 20
        ring = []
        pleat_amp = max(0.0, (1.15 - y) * 0.022)
        for i in range(n):
            a = i / n * TAU
            pl = 1.0 + pleat_amp * math.sin(a * 7.0 + ri * 0.4)
            ring.append((math.cos(a) * rx * pl, y, math.sin(a) * rz * pl))
        rings.append(ring)
        bws.append(bw)
    m.loft(rings, robe_mat, cap=False, subsurf=1, bones=bws, wrinkle=0.008)

    # Layered ragged hanging shroud strips at bottom hem
    for i in range(tatters):
        a = i / tatters * TAU
        cx, cz = math.cos(a) * 0.29, math.sin(a) * 0.23
        bone = "shin_L" if cx >= 0 else "shin_R"
        drop = 0.03 + 0.10 * ((i * 7) % 5) / 4
        with m.on(bone):
            m.tube(
                [(cx * 0.95, 0.22, cz * 0.95), (cx * 1.06, 0.11, cz * 1.06), (cx * 1.02, drop - 0.04, cz * 1.02)],
                [0.036, 0.026, 0.003], robe_mat if i % 2 else lining_mat, seg=6, steps=2, squash=(1.6, 0.35),
            )

    # Flowing natural draped sleeves + slender gaunt arms & long bony fingers
    for s, x in SIDES:
        p = arm_pts(x, 0.96)
        ws = limb_weights(len(p), f"upperarm_{s}", f"forearm_{s}")
        m.tube(
            [(x * 0.15, 1.43, -0.01)] + p[:5],
            [0.066, 0.058, 0.052, 0.050, 0.054, 0.062],
            robe_mat, seg=14, steps=3, cap=False, bones=[{"chest": 0.65, f"upperarm_{s}": 0.35}] + ws[:5], wrinkle=0.005,
        )
        m.tube(p[3:], [0.034, 0.030, 0.022], skin_mat, seg=12, steps=2, bones=ws[3:])
        with m.on(f"forearm_{s}"):
            hx, hy, hz = p[-1]
            m.sphere(hx, hy - 0.032, hz + 0.005, 0.028, skin_mat, s=(0.45, 1.1, 0.9), seg=12, rings=8)
            for k in range(4):
                z = hz + 0.026 - k * 0.017
                m.tube([(hx, hy - 0.055, z), (hx - x * 0.01, hy - 0.11, z + 0.008), (hx - x * 0.022, hy - 0.165, z + 0.014)], [0.007, 0.005, 0.0018], skin_mat, seg=6, steps=2)

    if not headless:
        realistic_head(
            m, skin=skin_mat, hair=hair_mat, hairstyle="long" if longhair else "short",
            glow_eyes=eye_glow, y=1.66, scale=0.98,
        )


# ---------------------------------------------------------------- 4. Realistic Sculpted Rock / Ice / Sand Golem
def realistic_golem(m, rock_mat, dark_mat, core_glow, disp=0.22, angular=False, extras=None):
    """Massive muscular stone/ice/sand/coral titan with interlocking rock armor over a glowing energy core."""
    # Inner glowing core skeleton inside chest/spine cracks
    with m.on("spine"):
        m.cyl(0, 0.94, 0, 0.14, 0.34, dark_mat, seg=16)
        m.sphere(0, 1.12, 0.08, 0.11, core_glow, s=(1.0, 1.1, 0.7), seg=16, rings=10)
        for x in (1, -1):
            m.rock(x * 0.13, 1.08, 0.03, 0.15, dark_mat, s=(1.0, 0.85, 1.1), disp=disp, angular=angular)
    with m.on("hips"):
        m.rock(0, 0.92, 0.0, 0.25, dark_mat, s=(1.25, 0.72, 1.0), disp=disp, angular=angular)
        m.rock(0, 0.88, 0.14, 0.14, rock_mat, s=(0.95, 1.15, 0.75), disp=disp, angular=angular)

    # Massive volcanic/stone muscular chest plates flanking a glowing energy core fissure
    with m.on("chest"):
        m.rock(0, 1.38, -0.05, 0.31, dark_mat, s=(1.32, 0.95, 0.96), disp=disp, angular=angular)
        m.sphere(0, 1.37, 0.16, 0.13, core_glow, s=(1.0, 1.15, 0.55), seg=18, rings=12)
        for x in (1, -1):
            m.rock(x * 0.18, 1.40, 0.13, 0.19, rock_mat, s=(1.1, 0.95, 0.85), disp=disp, angular=angular)
            m.rock(x * 0.24, 1.54, -0.02, 0.19, rock_mat, s=(1.15, 0.82, 1.05), disp=disp, angular=angular)
            m.rock(x * 0.14, 1.48, -0.18, 0.18, rock_mat, s=(1.05, 1.1, 0.95), disp=disp, angular=angular)

    # Sculpted craggy head with deep brow ridge & glowing eyes
    with m.on("head"):
        m.rock(0, 1.72, 0.01, 0.175, rock_mat, s=(0.96, 1.08, 1.04), disp=disp * 0.85, angular=angular)
        m.rock(0, 1.77, 0.08, 0.115, rock_mat, s=(1.32, 0.48, 0.75), disp=disp * 0.7, angular=angular)
        m.rock(0, 1.61, 0.07, 0.11, dark_mat, s=(1.08, 0.62, 0.85), disp=disp * 0.7, angular=angular)
        for x in (1, -1):
            m.sphere(x * 0.056, 1.72, 0.155, 0.026, core_glow, s=(1.3, 0.75, 0.55), seg=12, rings=8)

    # Massive boulder arms & pillar legs with glowing joint fissures
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.rock(x * 0.36, 1.44, 0.0, 0.20, rock_mat, s=(1.05, 1.0, 1.05), disp=disp, angular=angular)
            m.rock(x * 0.42, 1.24, 0.02, 0.15, dark_mat, s=(0.95, 1.2, 0.95), disp=disp, angular=angular)
            m.sphere(x * 0.42, 1.15, 0.04, 0.075, core_glow, seg=12, rings=8)
        with m.on(f"forearm_{s}"):
            m.rock(x * 0.46, 0.98, 0.05, 0.19, rock_mat, s=(0.98, 1.25, 1.02), disp=disp, angular=angular)
            m.rock(x * 0.48, 0.78, 0.08, 0.17, dark_mat, s=(1.0, 0.92, 1.08), disp=disp, angular=angular)
            for k in range(3):
                m.rock(x * 0.48 + (k - 1) * 0.07, 0.66, 0.12, 0.068, rock_mat, s=(0.75, 1.35, 0.85), disp=disp * 0.7, angular=angular)
        with m.on(f"thigh_{s}"):
            m.rock(x * 0.17, 0.72, 0.0, 0.165, rock_mat, s=(0.95, 1.35, 1.0), disp=disp, angular=angular)
            m.sphere(x * 0.18, 0.52, 0.05, 0.068, core_glow, seg=12, rings=8)
        with m.on(f"shin_{s}"):
            m.rock(x * 0.18, 0.34, 0.01, 0.17, dark_mat, s=(1.0, 1.32, 1.05), disp=disp, angular=angular)
            m.rock(x * 0.18, 0.11, 0.05, 0.175, rock_mat, s=(1.08, 0.68, 1.42), disp=disp, angular=angular)

    if extras:
        extras(m)


# ---------------------------------------------------------------- 5. Realistic Anatomical Quadruped Beast
def realistic_quad(
    m,
    coat_mat,
    dark_mat,
    belly_mat,
    eye_glow=None,
    slim=1.0,
    tail=True,
    headshape="cat",
):
    """True anatomical quadruped bound to kjlib.QUAD (1.0 m shoulder height, +Z forward)."""
    # Continuous Subsurf muscular body from rump through waist to broad shoulder/neck
    body_pts = [
        (0, 0.63, -0.66), (0, 0.66, -0.44), (0, 0.63, -0.18),
        (0, 0.64, 0.10), (0, 0.68, 0.36), (0, 0.73, 0.54),
    ]
    body_r = [0.165 * slim, 0.215 * slim, 0.175 * slim, 0.210 * slim, 0.235 * slim, 0.165 * slim]
    body_w = [
        {"hips": 1.0}, {"hips": 1.0}, {"hips": 0.5, "chest": 0.5},
        {"chest": 1.0}, {"chest": 1.0}, {"chest": 0.6, "head": 0.4},
    ]
    m.tube(body_pts, body_r, coat_mat, seg=20, steps=3, bones=body_w, squash=(0.88, 1.08), subsurf=1)
    # Pale chest & belly undercoat
    m.tube(
        [(0, 0.50, -0.42), (0, 0.49, -0.12), (0, 0.51, 0.20), (0, 0.58, 0.45)],
        [0.11 * slim, 0.10 * slim, 0.13 * slim, 0.11 * slim],
        belly_mat, seg=14, steps=2, bones=[{"hips": 1.0}, {"hips": 0.5, "chest": 0.5}, {"chest": 1.0}, {"chest": 1.0}], squash=(1.05, 0.65),
    )

    # Muscular bent forelegs & hindlegs with paws & claws
    for s, x in SIDES:
        with m.on(f"foreleg_{s}"):
            fx = x * 0.19 * slim
            m.tube(
                [(fx, 0.64, 0.34), (fx * 1.04, 0.42, 0.27), (fx * 0.98, 0.22, 0.32), (fx * 0.98, 0.06, 0.35)],
                [0.105 * slim, 0.072 * slim, 0.056 * slim, 0.050 * slim], coat_mat, seg=14, steps=2,
            )
            m.sphere(fx * 0.98, 0.045, 0.39, 0.064 * slim, belly_mat, s=(1.05, 0.62, 1.38), seg=14, rings=10)
            for k in (-1, 0, 1):
                m.cyl(fx * 0.98 + k * 0.025, 0.025, 0.46, 0.009, 0.042, IVORY, r2=0.002, rx=105, seg=8)
        with m.on(f"hindleg_{s}"):
            hx = x * 0.20 * slim
            m.tube(
                [(hx, 0.64, -0.48), (hx * 1.04, 0.44, -0.38), (hx * 0.98, 0.24, -0.56), (hx * 0.98, 0.06, -0.49)],
                [0.125 * slim, 0.086 * slim, 0.056 * slim, 0.048 * slim], coat_mat, seg=14, steps=2,
            )
            m.sphere(hx * 0.98, 0.045, -0.44, 0.062 * slim, belly_mat, s=(1.02, 0.62, 1.38), seg=14, rings=10)
            for k in (-1, 0, 1):
                m.cyl(hx * 0.98 + k * 0.024, 0.025, -0.37, 0.009, 0.040, IVORY, r2=0.002, rx=105, seg=8)

    if tail:
        with m.on("tail"):
            m.tube(
                [(0, 0.68, -0.64), (0, 0.66, -0.92), (0, 0.72, -1.22), (0, 0.84, -1.42)],
                [0.054, 0.044, 0.036, 0.026], coat_mat, seg=12, steps=3,
            )
            m.sphere(0, 0.85, -1.43, 0.030, dark_mat, seg=10, rings=8)

    if headshape == "cat":
        with m.on("head"):
            # Sculpted big-cat cranium, cheek ruff, snout, lower jaw, ears, fangs & nose pad
            m.sphere(0, 0.82, 0.62, 0.165, coat_mat, s=(1.08, 0.95, 1.08), seg=20, rings=14)
            m.tube([(0, 0.80, 0.68), (0, 0.77, 0.82), (0, 0.76, 0.91)], [0.105, 0.090, 0.065], coat_mat, seg=14, steps=2, squash=(1.1, 0.82))
            m.tube([(0, 0.71, 0.70), (0, 0.68, 0.84), (0, 0.68, 0.90)], [0.075, 0.065, 0.048], belly_mat, seg=12, steps=2, squash=(1.1, 0.55))
            # Cheek ruffs
            for x in (1, -1):
                m.sphere(x * 0.145, 0.77, 0.64, 0.095, belly_mat, s=(0.65, 0.95, 0.95), seg=14, rings=10, disp=0.14, disp_freq=6.0)
                # Rounded tiger ears
                m.sphere(x * 0.125, 0.955, 0.58, 0.056, dark_mat, s=(0.85, 1.05, 0.45), seg=12, rings=8, rz=-22 * x)
                m.sphere(x * 0.122, 0.952, 0.60, 0.034, belly_mat, s=(0.75, 0.85, 0.35), seg=10, rings=6, rz=-22 * x)
                # Eyes & brow ridges
                em = eye_glow or ("glow", "#e8b434", {"emit": 2.4})
                m.sphere(x * 0.078, 0.845, 0.755, 0.025, em, s=(1.2, 0.85, 0.7), seg=12, rings=8)
                m.sphere(x * 0.078, 0.845, 0.773, 0.011, EYE_DARK, s=(0.45, 1.0, 0.5), seg=8, rings=6)
                # Curved canine fangs
                m.cyl(x * 0.044, 0.74, 0.87, 0.012, 0.055, IVORY, r2=0.002, rx=174, seg=8)
                m.cyl(x * 0.038, 0.69, 0.86, 0.010, 0.042, IVORY, r2=0.002, rx=6, seg=8)
            m.sphere(0, 0.775, 0.955, 0.034, ("leather", "#3a2220"), s=(1.25, 0.82, 0.72), seg=12, rings=8)


# ---------------------------------------------------------------- 6. Realistic Gnarled Root / Botanical Creature
def realistic_roots(m, bark_mat=None, dark_bark=None, eye_glow=None, leaf_mat=None, flower_mat=None):
    """Intertwined gnarled bark tendrils, mossy canopy crown, clawed root hands & optional Rafflesia blossom."""
    bm = bark_mat or ("bark", "#4c3522", {"scale": 3.5})
    db = dark_bark or ("bark", "#2e1f14", {"scale": 3.5})
    gl = eye_glow or ("glow", "#b4ff4a", {"emit": 2.8})
    lm = leaf_mat or ("foliage", "#3a682e", {"scale": 4.0})

    # Intertwined braided root trunk
    for i in range(6):
        ang = i / 6 * TAU
        pts, rs, ws = [], [], []
        for k, (y, r, bw) in enumerate((
            (0.04, 0.07, {"shin_L" if math.cos(ang) >= 0 else "shin_R": 1.0}),
            (0.45, 0.065, {"thigh_L" if math.cos(ang) >= 0 else "thigh_R": 1.0}),
            (0.88, 0.075, {"hips": 1.0}),
            (1.16, 0.072, {"spine": 1.0}),
            (1.42, 0.078, {"chest": 1.0}),
            (1.64, 0.042, {"head": 1.0}),
        )):
            twist = ang + k * 0.45
            rad_ring = 0.16 if y < 0.5 else (0.11 if y < 1.5 else 0.07)
            pts.append((math.cos(twist) * rad_ring, y, math.sin(twist) * rad_ring * 0.85))
            rs.append(r)
            ws.append(bw)
        m.tube(pts, rs, bm if i % 2 else db, seg=10, steps=2, bones=ws)

    # Central glowing sap heart inside chest roots
    with m.on("chest"):
        m.sphere(0, 1.32, 0.04, 0.11, gl, s=(0.95, 1.2, 0.75), seg=16, rings=10)
        m.canopy(0, 1.54, -0.04, 0.24, lm, s=(1.2, 0.65, 1.0), clusters=36)

    # Head: gnarled bark mask or giant tropical flower head
    with m.on("head"):
        m.rock(0, 1.70, 0.02, 0.145, db, s=(0.95, 1.15, 0.95), disp=0.22)
        for x in (1, -1):
            m.sphere(x * 0.052, 1.72, 0.135, 0.026, gl, s=(1.3, 0.8, 0.6), seg=12, rings=8)
            # Antler-like twisted branches crowning head
            m.tube([(x * 0.07, 1.80, 0), (x * 0.18, 1.98, -0.02), (x * 0.24, 2.16, 0.04)], [0.032, 0.022, 0.005], bm, seg=8, steps=2)
            m.tube([(x * 0.15, 1.94, -0.01), (x * 0.28, 2.02, -0.04)], [0.018, 0.004], bm, seg=6)
        if flower_mat:
            # Sculpted layered Rafflesia / carnivorous blossom petals around head
            for i in range(6):
                a = i / 6 * TAU
                m.tube(
                    [(math.cos(a) * 0.09, 1.72, 0.05 + math.sin(a) * 0.09),
                     (math.cos(a) * 0.24, 1.74 + math.sin(a) * 0.16, 0.10),
                     (math.cos(a) * 0.34, 1.70 + math.sin(a) * 0.24, 0.04)],
                    [0.055, 0.088, 0.030], flower_mat, seg=10, steps=2, squash=(1.4, 0.28),
                )

    # Twisted root arms & whip-like finger tendrils
    for s, x in SIDES:
        p = arm_pts(x, 1.08)
        ws = limb_weights(len(p), f"upperarm_{s}", f"forearm_{s}")
        m.tube(p, [0.075, 0.068, 0.058, 0.062, 0.056, 0.044], bm, seg=12, steps=2, bones=ws)
        m.tube([(pt[0] + x * 0.02, pt[1] + 0.01, pt[2] + 0.03) for pt in p], [0.042, 0.036, 0.032, 0.034, 0.028, 0.018], db, seg=8, steps=2, bones=ws)
        with m.on(f"forearm_{s}"):
            hx, hy, hz = p[-1]
            for k in range(4):
                a = -0.6 + k * 0.4
                m.tube([(hx, hy, hz), (hx + math.sin(a) * 0.08, hy - 0.12, hz + 0.05), (hx + math.sin(a) * 0.12, hy - 0.25, hz + 0.09)], [0.018, 0.012, 0.003], bm, seg=6, steps=2)
        with m.on(f"shin_{s}"):
            for k in range(4):
                a = k / 4 * TAU
                m.tube([(x * 0.13, 0.14, 0), (x * 0.13 + math.cos(a) * 0.14, 0.04, math.sin(a) * 0.14), (x * 0.13 + math.cos(a) * 0.22, 0.01, math.sin(a) * 0.22)], [0.036, 0.024, 0.005], db, seg=8, steps=2)


# ---------------------------------------------------------------- 7. Realistic Tactical Drone Chassis
def realistic_drone(m, body_mat=CARBON, dark_mat=GUNMETAL, eye_glow=None, accent_mat=None, guns=True):
    """Stealth 4-rotor quadcopter with sculpted fuselage, stabilized gimbal optic, brushless bells & thin rotors."""
    y = 1.35
    gl = eye_glow or ("glow", "#ff3428", {"emit": 3.0})
    ac = accent_mat or STEEL
    with m.on("chest"):
        def body_ring(z, rx, ry, y_off=0.0):
            return [
                (-rx, y + y_off - ry * 0.55, z), (rx, y + y_off - ry * 0.55, z),
                (rx * 0.92, y + y_off + ry * 0.35, z), (rx * 0.45, y + y_off + ry, z),
                (-rx * 0.45, y + y_off + ry, z), (-rx * 0.92, y + y_off + ry * 0.35, z),
            ]
        m.loft(
            [body_ring(-0.26, 0.07, 0.045, 0.01), body_ring(-0.18, 0.13, 0.075, 0.02),
             body_ring(0.0, 0.17, 0.095, 0.02), body_ring(0.16, 0.13, 0.082, 0.01), body_ring(0.24, 0.06, 0.040, -0.01)],
            body_mat, subsurf=1,
        )
        m.box(0, y + 0.02, -0.20, 0.13, 0.075, 0.14, dark_mat, bevel=0.014, segs=3)
        m.box(0, y + 0.07, 0.0, 0.18, 0.022, 0.22, ac, bevel=0.008, segs=2)
        for s, x in SIDES:
            m.tube([(x * 0.09, y - 0.05, 0.08), (x * 0.17, y - 0.24, 0.14), (x * 0.17, y - 0.24, -0.16), (x * 0.09, y - 0.05, -0.10)], 0.011, dark_mat, seg=10)
            if guns:
                m.cyl(x * 0.115, y - 0.095, 0.02, 0.018, 0.22, dark_mat, seg=16, rx=90, bevel=0.003)
                m.cyl(x * 0.115, y - 0.095, 0.235, 0.011, 0.012, gl, seg=12, rx=90)
    with m.on("head"):
        m.box(0, y - 0.08, 0.14, 0.08, 0.05, 0.06, dark_mat, bevel=0.010, segs=2)
        m.sphere(0, y - 0.14, 0.165, 0.078, dark_mat, seg=20, rings=12)
        m.cyl(0, y - 0.14, 0.22, 0.048, 0.036, CHROME, seg=20, rx=90, bevel=0.004)
        m.sphere(0, y - 0.14, 0.250, 0.040, GLASS_DARK, s=(1, 1, 0.45), seg=16, rings=10)
        m.sphere(0.036, y - 0.115, 0.232, 0.012, gl, seg=10, rings=8)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            for z in (0.28, -0.26):
                m.tube([(x * 0.13, y + 0.02, z * 0.45), (x * 0.44, y + 0.075, z)], [0.022, 0.016], dark_mat, seg=12, steps=2)
                m.cyl(x * 0.44, y + 0.045, z, 0.036, 0.058, dark_mat, seg=20, bevel=0.005)
                m.cyl(x * 0.44, y + 0.102, z, 0.018, 0.024, ac, seg=16, bevel=0.004)
                m.ring(x * 0.44, y + 0.068, z, 0.037, 0.004, gl, seg=18, tube=6)
                for ang in (0, 90):
                    m.box(x * 0.44, y + 0.120, z, 0.34, 0.005, 0.028, body_mat, bevel=0.002, segs=2, ry=ang, rx=8)
