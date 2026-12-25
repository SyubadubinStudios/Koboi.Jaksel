"""Reusable body builders: human, robot, golem, robe spirit, roots, drone and quadruped."""
import math

SIDES = (("L", 1), ("R", -1))


def limb(m, pts, radii, color, a, b, mat="body", seg=9):
    """Three-joint limb with a soft elbow or knee."""
    n = len(pts)
    ws = []
    for i in range(n):
        t = i / (n - 1)
        w = min(1, max(0, (t - 0.38) / 0.24))
        ws.append({a: 1 - w, b: w} if 0 < w < 1 else {a if w == 0 else b: 1.0})
    m.tube(pts, radii, color, mat, seg, bones=ws)


def lerp3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def arm_points(x, k=1.0):
    s, e, h = (x * 0.2 * k, 1.44, 0), (x * 0.27 * k, 1.17, -0.01), (x * 0.31 * k, 0.92, 0.02)
    return [s, lerp3(s, e, 0.5), lerp3(s, e, 0.9), lerp3(e, h, 0.12), lerp3(e, h, 0.55), h]


def leg_points(x, k=1.0):
    s, e, h = (x * 0.095 * k, 0.95, 0), (x * 0.115 * k, 0.5, 0.012), (x * 0.12 * k, 0.09, -0.01)
    return [s, lerp3(s, e, 0.5), lerp3(s, e, 0.9), lerp3(e, h, 0.12), lerp3(e, h, 0.5), h]


def hand(m, x, wrist, skin, curl=1.0):
    """Relaxed hand: palm towards the thigh, four fingers and a thumb. `x` is the side sign."""
    hx, hy, hz = wrist
    m.ball(hx, hy - 0.012, hz, 0.033, skin, s=(0.86, 1.1, 1))
    m.ball(hx, hy - 0.05, hz + 0.004, 0.044, skin, s=(0.52, 1.02, 0.98))
    for i in range(4):
        z = hz + 0.036 - i * 0.0215
        l = (0.066, 0.076, 0.071, 0.056)[i]
        m.tube([(hx, hy - 0.075, z), (hx + x * 0.004, hy - 0.075 - l * 0.55, z + 0.002), (hx - x * 0.02 * curl, hy - 0.075 - l, z + 0.004)], [0.0125, 0.0115, 0.0085], skin, seg=8)
    m.tube([(hx, hy - 0.022, hz + 0.03), (hx - x * 0.012, hy - 0.056, hz + 0.058), (hx - x * 0.018, hy - 0.092, hz + 0.06)], [0.0165, 0.0135, 0.0095], skin, seg=8)


def sneaker(m, x, color, sole="#e8e4da"):
    """Sneaker with a rounded toe, laces and a rubber sole, centred on `x`."""
    m.ball(x, 0.075, -0.018, 0.056, color, s=(0.9, 1.05, 1.05))
    m.ball(x, 0.062, 0.05, 0.053, color, s=(0.92, 0.82, 1.3))
    m.ball(x, 0.05, 0.118, 0.054, color, s=(1, 0.66, 1.05))
    m.slab([(x + math.cos(a) * (0.055 if math.sin(a) > 0 else 0.048), 0.045 + math.sin(a) * 0.132) for a in (i / 18 * math.tau for i in range(18))], 0.032, sole, y=0.017, rx=90)
    for i in range(3):
        m.tube([(x - 0.026, 0.098 - i * 0.011, 0.048 + i * 0.024), (x, 0.108 - i * 0.012, 0.05 + i * 0.024), (x + 0.026, 0.098 - i * 0.011, 0.048 + i * 0.024)], 0.0048, sole, seg=5)


def head(m, skin="#c08a62", hair="#1b1512", eye="#ffffff", pupil="#15100e", y=1.665, r=0.132, angry=True, glow_eyes=None, mouth="#6b2b24", hairstyle="short"):
    k = r / 0.132
    with m.on("head"), m.at(0, y, 0, s=k):
        # Skull, cheeks, jaw and neck melt into one surface.
        m.tube([(0, -0.225, -0.012), (0, -0.165, -0.014), (0, -0.1, -0.01)], [0.064, 0.054, 0.056], skin)
        m.ball(0, 0.012, -0.008, 0.132, skin, s=(0.88, 1.02, 0.98))
        m.ball(0, -0.05, 0.026, 0.1, skin, s=(0.95, 0.82, 0.95))
        m.ball(0, -0.092, 0.042, 0.066, skin, s=(1.05, 0.62, 0.98))
        m.ball(0, -0.112, 0.084, 0.025, skin, s=(1.15, 0.8, 0.9))
        m.tube([(-0.075, 0.046, 0.082), (0, 0.044, 0.117), (0.075, 0.046, 0.082)], [0.014, 0.017, 0.014], skin)
        m.tube([(0, 0.028, 0.112), (0, -0.002, 0.127), (0, -0.028, 0.139)], [0.011, 0.0135, 0.0185], skin)
        for x in (1, -1):
            m.ball(x * 0.016, -0.032, 0.126, 0.0125, skin)
            m.ball(x * 0.06, -0.034, 0.082, 0.032, skin, s=(1, 0.8, 0.8))
            m.ball(x * 0.115, -0.008, -0.012, 0.031, skin, s=(0.38, 1.12, 0.78), rz=-8 * x)
            if glow_eyes:
                m.ball(x * 0.047, 0.018, 0.104, 0.022, glow_eyes, "glow", s=(1.1, 0.85, 0.75))
            else:
                m.ball(x * 0.047, 0.016, 0.099, 0.0245, eye, s=(1.08, 0.86, 0.8))
                m.ball(x * 0.0455, 0.015, 0.1125, 0.0128, "#5a3418" if pupil == "#15100e" else pupil, s=(1, 1, 0.65))
                m.ball(x * 0.045, 0.015, 0.1175, 0.0068, pupil, s=(1, 1, 0.6))
                m.ball(x * 0.045 + 0.004, 0.0205, 0.121, 0.0024, "#ffffff", "glow")
            m.ball(x * 0.047, 0.0295, 0.0985, 0.026, skin, s=(1.14, 0.56, 0.86), rz=(13 if angry else -7) * x)
            m.ball(x * 0.047, 0.0005, 0.097, 0.0245, skin, s=(1.05, 0.4, 0.8))
            t = 0.011 if angry else -0.004
            m.tube([(x * 0.018, 0.05 - t, 0.131), (x * 0.046, 0.058, 0.124), (x * 0.078, 0.05 + t * 0.5, 0.1)], [0.0085, 0.0095, 0.004], hair, seg=8)
        c = -0.004 if angry else 0.006
        m.tube([(-0.034, -0.07 + c, 0.109), (-0.012, -0.0665, 0.1235), (0, -0.0685, 0.125), (0.012, -0.0665, 0.1235), (0.034, -0.07 + c, 0.109)], [0.003, 0.0075, 0.0065, 0.0075, 0.003], mouth, seg=8)
        m.tube([(-0.03, -0.0715 + c, 0.109), (0, -0.0815, 0.121), (0.03, -0.0715 + c, 0.109)], [0.003, 0.0095, 0.003], mouth, seg=8)
        if hairstyle in ("short", "long", "bun"):
            m.ball(0, 0.036, -0.02, 0.1365, hair, s=(0.92, 1.0, 0.99))
            m.ball(0, -0.055, -0.052, 0.088, hair, s=(1.08, 0.85, 0.85))
            for x in (1, -1):
                m.tube([(x * 0.106, 0.05, 0.03), (x * 0.112, 0.01, 0.028), (x * 0.107, -0.025, 0.03)], [0.02, 0.016, 0.006], hair)
            for i in range(6):
                a = -0.75 + i * 0.3
                m.tube([(math.sin(a) * 0.05, 0.158, -0.02), (math.sin(a) * 0.09 + 0.012, 0.142, 0.062), (math.sin(a) * 0.1 + 0.03, 0.094 - (i % 2) * 0.008, 0.099)], [0.03, 0.027, 0.006], hair)
        if hairstyle == "mohawk":
            for i in range(6):
                a = -0.5 + i * 0.32
                m.cyl(0, math.cos(a) * 0.119, math.sin(-a) * 0.119, 0.032, 0.11, hair, r2=0.004, rx=-math.degrees(a), seg=6)
        if hairstyle == "bun":
            m.ball(0, 0.085, -0.135, 0.062, hair)
            m.ring(0, 0.072, -0.11, 0.034, 0.012, mouth, rx=60)
        if hairstyle == "long":
            m.tube([(0, 0.06, -0.09), (0, -0.1, -0.13), (0, -0.34, -0.15), (0, -0.52, -0.13)], [0.1, 0.11, 0.09, 0.03], hair)


def human(m, skin="#c08a62", top="#3f5a8a", bottom="#2b2f3a", hair="#1b1512", sleeve=1.0, bulk=1.0, belly=0.0, trim=None, face=True, hands=None, shoes=True, shoe="#1c1a1c", belt=True, **hd):
    """Stylised adult at 1.8 m. `sleeve` is the covered fraction of the arm."""
    dressed = top != skin
    if dressed:
        m.folds(top, 0.0045)
    if bottom != skin:
        m.folds(bottom, 0.004)
    m.joint(0, 1.0, 0, 0.2)
    with m.at(s=(1.28 * bulk, 1, 0.86 * bulk)):
        ys = [0.955, 0.99, 1.06, 1.14, 1.22, 1.33, 1.42, 1.475, 1.51]
        rs = [0.148 + belly * 0.1, 0.147 + belly * 0.2, 0.139 + belly * 0.29, 0.138 + belly * 0.31, 0.146 + belly * 0.22, 0.16 + belly * 0.08, 0.146, 0.102, 0.06]
        fwd = [0.08, 0.24, 0.4, 0.42, 0.3, 0.1, 0, 0, 0]
        ws = [{"hips": 1}, {"hips": 1}, {"hips": 0.5, "spine": 0.5}, {"spine": 1}, {"spine": 1}, {"spine": 0.3, "chest": 0.7}, {"chest": 1}, {"chest": 1}, {"chest": 1}]
        m.tube([(0, y, belly * f) for y, f in zip(ys, fwd)], rs, top, seg=20, bones=ws)
        with m.on("chest"):
            for _, x in SIDES:
                m.ball(x * 0.066, 1.365, 0.088, 0.075, top, s=(1.05, 0.82, 0.8))
        with m.on("hips"):
            m.tube([(0, 0.835, 0), (0, 0.875, 0), (0, 0.93, 0), (0, 0.985, 0)], [0.07, 0.128, 0.147, 0.142], bottom, seg=20)
            m.ball(0, 0.9, -0.07, 0.115, bottom, s=(1.05, 0.85, 0.85))
            if belt:
                m.lathe([(0.147, 0.952), (0.153, 0.956), (0.153, 0.988), (0.147, 0.992)], "#2a1c14", seg=24)
                m.box(0, 0.972, 0.157, 0.052, 0.04, 0.012, "#d8b04a", "metal", bevel=0.006)
                m.box(0, 0.972, 0.163, 0.03, 0.02, 0.008, "#2a1c14", bevel=0.003)
    with m.on("chest"):
        for _, x in SIDES:
            m.tube([(x * 0.03, 1.525, -0.02), (x * 0.1 * bulk, 1.5, -0.016), (x * 0.19 * bulk, 1.45, -0.004)], [0.045, 0.054, 0.066 * bulk], top)
        if dressed and sleeve > 0:
            m.ring(0, 1.522, -0.008, 0.066, 0.014, trim or top, rx=9)
    for s, x in SIDES:
        p = arm_points(x, bulk)
        m.joint(*p[3], 0.13)
        r = [0.066, 0.06, 0.049, 0.05, 0.047, 0.031]
        limb(m, p, [v * bulk for v in r], skin, f"upperarm_{s}", f"forearm_{s}")
        if sleeve > 0:
            n = max(2, round(1 + sleeve * 5))
            q = p[:n]
            ws = [{f"upperarm_{s}": 1} if i < 3 else {f"forearm_{s}": 1} for i in range(n)]
            rr = [0.078, 0.074, 0.066, 0.063, 0.06, 0.05][:n]
            m.tube(q, [v * bulk for v in rr], top, seg=16, bones=ws)
            with m.on(f"upperarm_{s}" if n <= 3 else f"forearm_{s}"):
                d = [q[-1][i] - q[-2][i] for i in range(3)]
                m.ring(*q[-1], rr[-1] * bulk, 0.0085, trim or top, seg=20, rz=math.degrees(math.atan2(d[0], -d[1])), rx=-math.degrees(math.atan2(d[2], -d[1])))
        with m.on(f"upperarm_{s}"):
            m.ball(p[0][0], p[0][1] - 0.012, 0, 0.082 * bulk, top if sleeve > 0 else skin, s=(1, 1.1, 1))
        with m.on(f"forearm_{s}"):
            hand(m, x, p[-1], hands or skin)
        g = leg_points(x, bulk)
        m.joint(*g[3], 0.16)
        m.joint(*g[5], 0.12)
        limb(m, g, [v * bulk for v in (0.099, 0.09, 0.071, 0.069, 0.066, 0.056)], bottom, f"thigh_{s}", f"shin_{s}")
        with m.on(f"shin_{s}"):
            if shoes:
                m.ring(g[5][0], g[5][1] + 0.008, g[5][2], 0.054 * bulk, 0.011, bottom)
                sneaker(m, x * 0.122 * bulk, shoe)
    if face:
        head(m, skin, hair, **hd)


def pistol(m, side="R", color="#8b9099", glow="#ffd23a", s=1.0, long=0.0):
    x = {"R": -1, "L": 1}[side]
    with m.on(f"forearm_{side}"), m.at(x * 0.31, 0.86, 0.045, s=s):
        m.box(0, -0.1 - long / 2, 0.035, 0.036, 0.23 + long, 0.05, color, "metal", bevel=0.008)
        m.box(0, -0.02, -0.01, 0.034, 0.05, 0.1, "#3a2a20", bevel=0.01)
        m.cyl(0, -0.235 - long, 0.035, 0.014, 0.03, glow, "glow", seg=8)


def robot(m, main="#d7dde2", accent="#ff8a2a", dark="#2b3038", glow="#54e0ff", bulk=1.0, headkind="dome", hands="claw", tread=False, eye=1):
    steel, B = "#565e68", bulk
    with m.on("hips"):
        m.box(0, 0.98, 0, 0.25 * B, 0.13, 0.19 * B, dark, "metal", bevel=0.045)
        m.box(0, 0.955, 0.075 * B, 0.12 * B, 0.13, 0.07, main, bevel=0.022, taper=1.25)
        for _, x in SIDES:
            m.cyl(x * 0.115 * B, 0.955, 0, 0.055 * B, 0.03, steel, "metal", rz=-90 * x)
    with m.on("spine"):
        m.cyl(0, 1.02, 0, 0.075 * B, 0.2, dark, "metal")
        for i in range(4):
            m.ring(0, 1.055 + i * 0.038, 0, 0.09 * B, 0.0155, steel, "metal", tube=8)
        for _, x in SIDES:
            m.tube([(x * 0.1 * B, 1.02, 0.03), (x * 0.135 * B, 1.12, 0.045), (x * 0.12 * B, 1.22, 0.04)], 0.0125, accent, seg=8)
    with m.on("chest"):
        m.box(0, 1.37, 0, 0.4 * B, 0.27, 0.25 * B, main, bevel=0.07)
        m.box(0, 1.235, 0.005, 0.26 * B, 0.09, 0.19 * B, dark, "metal", bevel=0.03)
        for _, x in SIDES:
            m.box(x * 0.103 * B, 1.4, 0.112 * B, 0.175 * B, 0.155, 0.075, main, bevel=0.032, ry=11 * x, rx=-7)
            m.box(x * 0.112 * B, 1.292, 0.12 * B, 0.13 * B, 0.022, 0.035, accent, bevel=0.009, rz=9 * x)
            m.box(x * 0.135 * B, 1.462, 0.143 * B, 0.055 * B, 0.017, 0.02, glow, "glow", ry=11 * x)
            m.tube([(x * 0.05, 1.5, 0.02), (x * 0.13 * B, 1.515, 0.0), (x * 0.2 * B, 1.49, -0.02)], [0.018, 0.026, 0.014], accent)
            for i in range(3):
                m.box(x * 0.202 * B, 1.33 + i * 0.03, 0, 0.012, 0.012, 0.13 * B, dark, "metal")
            m.cyl(x * 0.09, 1.42, -0.17 * B, 0.03, 0.16, steel, "metal", r2=0.024, rx=-12)
            m.cyl(x * 0.09, 1.575, -0.203 * B, 0.02, 0.014, glow, "glow", rx=-12)
        m.ring(0, 1.365, 0.15 * B, 0.047 * B, 0.0125, accent, rx=90)
        m.ball(0, 1.365, 0.15 * B, 0.041 * B, glow, "glow", s=(1, 1, 0.55))
        m.box(0, 1.38, -0.15 * B, 0.27 * B, 0.23, 0.1, dark, "metal", bevel=0.035)
    with m.on("head"):
        m.cyl(0, 1.49, 0, 0.05, 0.08, dark, "metal")
        m.ring(0, 1.535, 0, 0.052, 0.011, steel, "metal")
        if headkind == "dome":
            m.ball(0, 1.655, 0, 0.13, main, s=(1, 0.98, 1))
            m.box(0, 1.6, 0.045, 0.17, 0.06, 0.16, main, bevel=0.028)
            m.box(0, 1.66, 0.09, 0.205, 0.075, 0.1, dark, bevel=0.034)
            for i in range(eye):
                m.ball((i - (eye - 1) / 2) * 0.085, 1.66, 0.137, 0.03, glow, "glow", s=(1, 1, 0.5))
            m.tube([(0, 1.77, 0.07), (0, 1.79, 0), (0, 1.75, -0.09)], [0.012, 0.022, 0.012], accent)
        elif headkind == "cube":
            m.box(0, 1.65, 0, 0.23, 0.2, 0.21, main, bevel=0.045)
            m.box(0, 1.668, 0.098, 0.2, 0.066, 0.035, dark, bevel=0.015)
            m.box(0, 1.668, 0.114, 0.165, 0.03, 0.014, glow, "glow", bevel=0.006)
            for i in range(4):
                m.box(-0.045 + i * 0.03, 1.59, 0.106, 0.014, 0.034, 0.014, dark)
            m.box(0, 1.748, 0, 0.13, 0.03, 0.15, accent, bevel=0.012)
        elif headkind == "visor":
            m.ball(0, 1.655, 0, 0.122, dark, "metal", s=(0.92, 1.1, 1))
            m.box(0, 1.59, 0.06, 0.12, 0.075, 0.1, main, bevel=0.03)
            m.tube([(-0.108, 1.667, 0.03), (-0.07, 1.662, 0.105), (0, 1.658, 0.128), (0.07, 1.662, 0.105), (0.108, 1.667, 0.03)], [0.014, 0.022, 0.024, 0.022, 0.014], glow, "glow")
            m.tube([(0, 1.72, 0.105), (0, 1.8, 0.03), (0, 1.79, -0.08), (0, 1.72, -0.15)], [0.01, 0.026, 0.028, 0.006], accent)
        for _, x in SIDES:
            m.cyl(x * 0.108, 1.655, -0.01, 0.036, 0.022, accent, rz=-90 * x)
        m.tube([(0.128, 1.66, -0.02), (0.133, 1.77, -0.035), (0.125, 1.87, -0.06)], [0.008, 0.0055, 0.004], dark, "metal", seg=6)
        m.ball(0.125, 1.875, -0.06, 0.014, accent, "glow")
    for s, x in SIDES:
        p = arm_points(x, 1 + (B - 1) * 1.1)
        with m.on(f"upperarm_{s}"):
            m.ball(p[0][0] * 1.06, 1.445, 0, 0.072 * B, dark, "metal")
            m.lathe_at(p[0][0] * 1.1, 1.425, 0, [(0.112 * B, 0), (0.108 * B, 0.045), (0.082 * B, 0.09), (0.03 * B, 0.112)], accent, rz=-16 * x)
            m.tube(p[:3], 0.042 * B, dark, "metal")
            m.tube([lerp3(p[0], p[2], t) for t in (0.4, 0.5, 0.8, 0.95)], [0.05 * B, 0.064 * B, 0.06 * B, 0.046 * B], main)
        with m.on(f"forearm_{s}"):
            e, h = p[3], p[5]
            m.ball(*e, 0.052 * B, dark, "metal")
            m.cyl(e[0] - x * 0.055 * B, e[1], e[2], 0.026 * B, 0.11 * B, steel, "metal", rz=-90 * x)
            m.tube([lerp3(e, h, t) for t in (0.1, 0.25, 0.55, 0.85, 0.92)], [0.05 * B, 0.072 * B, 0.078 * B, 0.064 * B, 0.05 * B], main)
            m.tube([lerp3(e, h, 0.68), lerp3(e, h, 0.8)], [0.0775 * B, 0.073 * B], accent)
            if hands == "claw":
                m.ball(h[0], h[1] - 0.015, h[2], 0.038, dark, "metal")
                for i in range(4):
                    a = i / 4 * math.tau + 0.78
                    c, d = math.cos(a), math.sin(a)
                    m.tube([(h[0] + c * 0.02, h[1] - 0.02, h[2] + d * 0.02), (h[0] + c * 0.05, h[1] - 0.075, h[2] + d * 0.05)], [0.017, 0.015], dark, "metal", seg=8)
                    m.ball(h[0] + c * 0.05, h[1] - 0.075, h[2] + d * 0.05, 0.018, steel, "metal")
                    m.tube([(h[0] + c * 0.05, h[1] - 0.08, h[2] + d * 0.05), (h[0] + c * 0.045, h[1] - 0.12, h[2] + d * 0.045), (h[0] + c * 0.012, h[1] - 0.165, h[2] + d * 0.012)], [0.014, 0.0125, 0.004], dark, "metal", seg=8)
            elif hands == "drill":
                with m.at(h[0], h[1], h[2], rx=180):
                    m.cyl(0, 0, 0, 0.09, 0.06, accent)
                    m.cyl(0, 0.05, 0, 0.08, 0.3, "#9aa3ad", "metal", r2=0.004)
                    m.tube([(math.cos(t * 0.8) * (0.084 - t * 0.0036), 0.06 + t * 0.0135, math.sin(t * 0.8) * (0.084 - t * 0.0036)) for t in range(21)], [0.0125 - 0.0004 * t for t in range(21)], dark, "metal", seg=6)
            elif hands == "cannon":
                with m.at(h[0], h[1], h[2], rx=180):
                    m.cyl(0, -0.06, 0, 0.07, 0.24, dark, "metal")
                    m.ring(0, 0.03, 0, 0.071, 0.011, steel, "metal")
                    m.ring(0, 0.175, 0, 0.062, 0.015, steel, "metal")
                    m.cyl(0, 0.17, 0, 0.05, 0.018, glow, "glow")
        if not tread:
            g = leg_points(x, 1 + (B - 1) * 1.2)
            with m.on(f"thigh_{s}"):
                m.ball(*g[0], 0.075 * B, dark, "metal")
                m.tube([lerp3(g[0], g[2], t) for t in (0.0, 0.14, 0.5, 0.86, 0.97)], [0.055 * B, 0.079 * B, 0.077 * B, 0.063 * B, 0.045 * B], main)
                m.tube([(g[1][0], g[1][1] + 0.1, 0.07 * B), (g[1][0], g[1][1], 0.077 * B), (g[1][0], g[1][1] - 0.1, 0.06 * B)], [0.018, 0.028, 0.014], accent)
            with m.on(f"shin_{s}"):
                m.ball(*g[3], 0.056 * B, dark, "metal")
                m.ball(g[3][0], g[3][1] + 0.015, g[3][2] + 0.045 * B, 0.043 * B, accent, s=(1, 1.25, 0.65))
                q = [lerp3(g[3], g[5], t) for t in (0.1, 0.26, 0.6, 0.86, 0.95)]
                m.tube(q, [0.05 * B, 0.079 * B, 0.074 * B, 0.057 * B, 0.043 * B], main)
                m.box(q[2][0], q[2][1] + 0.02, q[2][2] + 0.066 * B, 0.035, 0.2, 0.03, dark, "metal", bevel=0.012)
                m.ball(g[5][0], 0.1, g[5][2], 0.048 * B, dark, "metal")
                m.box(g[5][0], 0.055, 0.0, 0.125 * B, 0.085, 0.15 * B, accent, bevel=0.032, taper=0.82)
                m.box(g[5][0], 0.043, 0.105 * B, 0.135 * B, 0.07, 0.13 * B, accent, bevel=0.03, taper=0.72)
                m.box(g[5][0], 0.012, 0.045 * B, 0.142 * B, 0.024, 0.26 * B, dark, "metal", bevel=0.01)
    if tread:
        with m.on("hips"):
            m.box(0, 0.72, 0, 0.32 * B, 0.4, 0.29 * B, dark, "metal", bevel=0.05, taper=0.7)
            for i in range(3):
                m.box(0, 0.62 + i * 0.075, 0.135 * B - i * 0.014, 0.17 * B, 0.028, 0.03, steel, "metal", bevel=0.01)
            for _, x in SIDES:
                X = x * 0.25 * B
                loop = [(0.24 + math.sin(a) * 0.2, (0.27 if math.cos(a) > 0 else -0.27) + math.cos(a) * 0.2) for a in (i / 20 * math.tau + 0.01 for i in range(20))]
                m.slab([(z, y) for y, z in loop], 0.15, "#1b1d22", x=X, ry=-90)
                for i in range(22):
                    # Links follow the belt: two straight runs and two half circles.
                    d = i / 22 * (1.08 + 0.4 * math.pi)
                    if d < 0.54:
                        z, y, r = -0.27 + d, 0.445, 0
                    elif d < 0.54 + 0.2 * math.pi:
                        a = (d - 0.54) / 0.2
                        z, y, r = 0.27 + math.sin(a) * 0.205, 0.24 + math.cos(a) * 0.205, math.degrees(a)
                    elif d < 1.08 + 0.2 * math.pi:
                        z, y, r = 0.27 - (d - 0.54 - 0.2 * math.pi), 0.035, 0
                    else:
                        a = (d - 1.08 - 0.2 * math.pi) / 0.2
                        z, y, r = -0.27 - math.sin(a) * 0.205, 0.24 - math.cos(a) * 0.205, math.degrees(a)
                    m.box(X, y, z, 0.185, 0.026, 0.062, "#31353d", rx=r)
                for i in range(4):
                    m.cyl(X + x * 0.07, 0.24, -0.27 + i * 0.18, 0.082, 0.03, "#7b838d", "metal", rz=-90 * x)
                    m.cyl(X + x * 0.095, 0.24, -0.27 + i * 0.18, 0.032, 0.02, accent, rz=-90 * x)
            m.box(0, 0.42, 0, 0.4 * B, 0.18, 0.58, accent, bevel=0.05)


def golem(m, color="#7d7466", dark="#4a443c", glow="#ffb54a", noise=0.16, extra=None, face=True):
    rb = m.rockball
    with m.on("hips"):
        rb(0, 0.92, 0, 0.23, dark, (1.15, 0.8, 0.9), noise)
    with m.on("spine"):
        rb(0, 1.12, 0, 0.23, color, (1.1, 0.8, 0.95), noise)
    with m.on("chest"):
        rb(0, 1.36, 0, 0.3, color, (1.25, 0.9, 0.95), noise, 3)
        for x in (1, -1):
            rb(x * 0.2, 1.5, -0.08, 0.17, dark, (1, 0.9, 1), noise)
        m.ball(0, 1.33, 0.262, 0.095, glow, "glow", s=(1, 1.1, 0.75), seg=8, rings=6)
        for i in range(5):
            a = i * 1.25
            m.tube([(math.cos(a) * 0.07, 1.33 + math.sin(a) * 0.08, 0.3), (math.cos(a + 0.12) * 0.14, 1.33 + math.sin(a + 0.12) * 0.13, 0.292), (math.cos(a) * 0.2, 1.33 + math.sin(a) * 0.18, 0.265)], [0.02, 0.013, 0.003], glow, "glow", seg=5)
    with m.on("head"):
        rb(0, 1.66, 0.03, 0.16, color, (1.05, 0.9, 1), noise * 0.7, 3)
        if face:
            rb(0, 1.735, 0.09, 0.1, dark, (1.6, 0.4, 0.9), noise * 0.6)
            for x in (1, -1):
                m.ball(x * 0.06, 1.675, 0.168, 0.032, glow, "glow", s=(1.3, 0.8, 0.8), seg=8, rings=6)
            rb(0, 1.585, 0.09, 0.09, dark, (1.2, 0.55, 0.9), noise * 0.6)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            rb(x * 0.33, 1.44, 0, 0.165, color, noise=noise)
            rb(x * 0.36, 1.25, 0, 0.12, dark, noise=noise)
        with m.on(f"forearm_{s}"):
            rb(x * 0.38, 1.05, 0.02, 0.15, color, (1, 1.2, 1), noise)
            rb(x * 0.4, 0.82, 0.05, 0.17, dark, (1, 0.9, 1.1), noise)
        with m.on(f"thigh_{s}"):
            rb(x * 0.16, 0.72, 0, 0.15, color, (1, 1.2, 1), noise)
        with m.on(f"shin_{s}"):
            rb(x * 0.18, 0.4, 0.01, 0.14, dark, (1, 1.3, 1), noise)
            rb(x * 0.19, 0.12, 0.05, 0.17, color, (1, 0.7, 1.3), noise)
    if extra:
        extra(m)


def robe(m, color="#eef0ea", dark="#c9cdc6", skin="#d8dcd4", hair="#0d0d10", glow="#ff5a4a", sleeves=True, tatters=9, headless=False, longhair=True):
    """Floating spirit: no legs, ragged hem, wide sleeves."""
    m.folds(color, 0.006)
    m.joint(0, 0.5, 0, 0.5)
    m.joint(0, 1.05, 0, 0.18)
    with m.at(s=(1.15, 1, 0.9)):
        ys = [0.14, 0.3, 0.55, 0.8, 0.98, 1.12, 1.33, 1.43, 1.5]
        rs = [0.28, 0.25, 0.205, 0.165, 0.135, 0.128, 0.152, 0.13, 0.06]
        ws = [{"shin_L": .5, "shin_R": .5}, {"shin_L": .4, "shin_R": .4, "hips": .2}, {"thigh_L": .3, "thigh_R": .3, "hips": .4}, {"hips": 1}, {"hips": 1}, {"spine": 1}, {"chest": 1}, {"chest": 1}, {"chest": 1}]
        m.tube([(0, y, 0) for y in ys], rs, color, seg=24, bones=ws)
        for i in range(8):
            a = i / 8 * math.tau + 0.2
            c, d = math.cos(a), math.sin(a)
            m.tube([(c * 0.12, 0.95, d * 0.12), (c * 0.19, 0.6, d * 0.19), (c * 0.262, 0.2, d * 0.262)], [0.012, 0.028, 0.04], color, bones=[{"hips": 1}, {"thigh_L": .3, "thigh_R": .3, "hips": .4}, {"shin_L": .5, "shin_R": .5}])
        for i in range(tatters):
            a = i / tatters * math.tau
            c, d, l = math.cos(a), math.sin(a), (i % 3) * 0.07
            with m.on("shin_L" if c > 0 else "shin_R"):
                m.tube([(c * 0.235, 0.24, d * 0.235), (c * 0.285, 0.05, d * 0.285), (c * 0.27, -0.1 - l, d * 0.27), (c * 0.3, -0.2 - l, d * 0.3)], [0.07, 0.056, 0.03, 0.004], dark if i % 3 == 1 else color, seg=8)
    if sleeves:
        with m.on("chest"):
            for _, x in SIDES:
                m.tube([(x * 0.03, 1.5, -0.01), (x * 0.1, 1.48, -0.01), (x * 0.19, 1.44, 0)], [0.05, 0.055, 0.062], color)
        for s, x in SIDES:
            p = arm_points(x)
            limb(m, p + [(x * 0.33, 0.8, 0.02)], [0.064, 0.06, 0.063, 0.073, 0.1, 0.13, 0.14], color, f"upperarm_{s}", f"forearm_{s}", seg=16)
            with m.on(f"forearm_{s}"):
                m.ball(x * 0.33, 0.8, 0.02, 0.118, "#17131a", s=(1, 0.14, 1))
                m.tube([(x * 0.325, 0.9, 0.02), (x * 0.33, 0.77, 0.03)], [0.026, 0.024], skin)
                m.ball(x * 0.331, 0.755, 0.035, 0.036, skin, s=(0.6, 1.1, 1))
                for i in range(4):
                    z = 0.066 - i * 0.022
                    m.tube([(x * 0.332, 0.735, z), (x * 0.345, 0.655, z * 1.3 + 0.012), (x * 0.33, 0.57 - 0.02 * (i in (1, 2)), z * 1.5 + 0.03)], [0.0115, 0.0095, 0.003], skin, seg=8)
                    m.tube([(x * 0.333, 0.6 - 0.02 * (i in (1, 2)), z * 1.45 + 0.026), (x * 0.322, 0.53 - 0.02 * (i in (1, 2)), z * 1.55 + 0.045)], [0.007, 0.001], "#2a1a1e", seg=6)
                m.tube([(x * 0.328, 0.76, 0.06), (x * 0.318, 0.7, 0.095), (x * 0.312, 0.64, 0.1)], [0.012, 0.0095, 0.003], skin, seg=8)
    if headless:
        return
    head(m, skin, hair, glow_eyes=glow, mouth="#2a0f12", hairstyle="none")
    with m.on("head"):
        for x in (1, -1):
            m.ball(x * 0.047, 1.683, 0.0995, 0.031, "#3a2a34", s=(1.1, 0.85, 0.55))
        m.ball(0, 1.692, -0.022, 0.142, hair, s=(0.96, 1.03, 1))
        if longhair:
            for i in range(13):
                t = (i - 6) / 6
                cx, cz = t * 0.132, -0.12 + abs(t) ** 1.6 * 0.16
                e = 0.92 - (i % 3) * 0.08 + abs(t) * 0.1
                m.tube([(cx * 0.5, 1.8, cz * 0.4), (cx, 1.7, cz), (cx * 1.2, 1.48, cz - 0.02), (cx * 1.38, 1.2, cz - 0.04), (cx * 1.2, e, cz - 0.02)], [0.03, 0.043, 0.047, 0.038, 0.004], hair, seg=10)
            m.tube([(0.02, 1.825, 0.05), (0.066, 1.76, 0.118), (0.082, 1.64, 0.122), (0.07, 1.5, 0.12)], [0.03, 0.022, 0.018, 0.003], hair, seg=8)


def roots(m, color="#5a4028", dark="#3a2a1a", glow="#a6ff5a", leaf="#4f8a34", spikes=True, flower=None):
    r = m.rng
    with m.at(s=(1.2, 1, 1)):
        m.tube([(0, 0.8, 0), (0.02, 1.0, 0.01), (-0.02, 1.2, 0), (0.01, 1.4, 0.01), (0, 1.52, 0)], [0.13, 0.15, 0.14, 0.18, 0.09], color, seg=10, bones=[{"hips": 1}, {"spine": 1}, {"spine": 1}, {"chest": 1}, {"chest": 1}])
    with m.on("chest"):
        for i in range(8):
            a = i * 0.8
            m.tube([(math.cos(a) * 0.17, 1.0 + i * 0.03, math.sin(a) * 0.13), (math.cos(a + 0.8) * 0.2, 1.22, math.sin(a + 0.8) * 0.16), (math.cos(a + 1.5) * 0.17, 1.44, math.sin(a + 1.5) * 0.14)], [0.035, 0.04, 0.02], dark, seg=6)
        m.ball(0, 1.32, 0.17, 0.06, glow, "glow", seg=10, rings=7)
        for i in range(7):
            m.box(r.uniform(-0.25, 0.25), 1.5 + r.uniform(-0.05, 0.06), r.uniform(-0.14, 0.02), 0.13, 0.012, 0.07, leaf, rx=r.uniform(-40, 40), rz=r.uniform(-40, 40), bevel=0.004)
    with m.on("head"):
        if flower:
            for i in range(9):
                a = i / 9 * math.tau
                m.ball(math.cos(a) * 0.17, 1.68 + math.sin(a) * 0.17, 0.02, 0.1, flower, s=(1, 1, 0.25), rz=math.degrees(a), seg=10, rings=6)
            m.ball(0, 1.68, 0.05, 0.11, "#5a1f2a", s=(1, 1, 0.7))
            for i in range(10):
                a = i / 10 * math.tau
                m.cyl(math.cos(a) * 0.075, 1.68 + math.sin(a) * 0.075, 0.11, 0.013, 0.06, "#f4ead0", r2=0.002, rx=80, seg=5)
        else:
            m.ball(0, 1.66, 0.01, 0.14, color, s=(0.95, 1.15, 1))
            for x in (1, -1):
                m.ball(x * 0.055, 1.68, 0.125, 0.028, glow, "glow", s=(1.2, 0.7, 0.6), seg=8, rings=6)
                m.tube([(x * 0.07, 1.76, -0.01), (x * 0.16, 1.9, -0.03), (x * 0.13, 2.04, 0.0), (x * 0.2, 2.14, 0.02)], [0.03, 0.022, 0.015, 0.004], dark, seg=6)
                m.tube([(x * 0.13, 1.95, -0.02), (x * 0.24, 2.0, 0.01)], [0.014, 0.003], dark, seg=5)
    for s, x in SIDES:
        p = arm_points(x, 1.15)
        limb(m, p, [0.075, 0.06, 0.055, 0.06, 0.055, 0.045], color, f"upperarm_{s}", f"forearm_{s}", seg=8)
        with m.on(f"forearm_{s}"):
            h = p[-1]
            for i in range(4):
                m.tube([h, (h[0] + (i - 1.5) * 0.05, h[1] - 0.12, h[2] + 0.02), (h[0] + (i - 1.5) * 0.07, h[1] - 0.26, h[2] + 0.06)], [0.028, 0.02, 0.003], dark, seg=5)
            if spikes:
                for i in range(3):
                    m.cyl(x * 0.33, 1.1 - i * 0.07, -0.02, 0.018, 0.11, "#8a6a42", r2=0.001, rz=-70 * x, seg=5)
        g = leg_points(x, 1.2)
        limb(m, g, [0.09, 0.075, 0.065, 0.065, 0.06, 0.06], color, f"thigh_{s}", f"shin_{s}", seg=8)
        with m.on(f"shin_{s}"):
            for i in range(5):
                a = i / 5 * math.tau
                m.tube([(x * 0.14, 0.12, 0), (x * 0.14 + math.cos(a) * 0.12, 0.05, math.sin(a) * 0.12), (x * 0.14 + math.cos(a) * 0.22, 0.01, math.sin(a) * 0.22)], [0.04, 0.03, 0.004], dark, seg=5)


def drone(m, main="#e4e8ec", dark="#23272f", glow="#ff4a5a", accent="#ffb52a", y=1.35, guns=True):
    """Weighted to the humanoid rig: body on chest, camera on head, rotors on the arms."""
    with m.on("chest"):
        m.ball(0, y, 0, 0.24, main, s=(1.2, 0.55, 1.1), seg=18)
        m.box(0, y - 0.02, 0, 0.5, 0.05, 0.36, dark, "metal", bevel=0.02)
        m.box(0, y + 0.12, -0.05, 0.12, 0.05, 0.26, accent, bevel=0.02)
        m.cyl(0, y + 0.1, -0.18, 0.012, 0.2, dark, "metal", seg=6)
        m.ball(0, y + 0.31, -0.18, 0.022, glow, "glow", seg=8, rings=6)
        if guns:
            for x in (1, -1):
                m.cyl(x * 0.13, y - 0.13, 0.02, 0.028, 0.32, dark, "metal", rx=90, seg=8)
                m.cyl(x * 0.13, y - 0.13, 0.33, 0.02, 0.02, glow, "glow", rx=90, seg=8)
    with m.on("head"):
        m.ball(0, y - 0.03, 0.22, 0.105, dark, "metal", seg=16)
        m.ball(0, y - 0.03, 0.295, 0.055, glow, "glow", s=(1, 1, 0.5), seg=12)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            for z in (0.26, -0.26):
                m.tube([(x * 0.2, y + 0.02, z * 0.5), (x * 0.46, y + 0.07, z)], 0.022, dark, "metal", seg=6)
                m.cyl(x * 0.46, y + 0.04, z, 0.04, 0.08, accent, seg=10)
                m.ring(x * 0.46, y + 0.1, z, 0.19, 0.014, main, seg=20, tube=6)
                m.cyl(x * 0.46, y + 0.115, z, 0.17, 0.006, "#8d97a3", seg=16)


def quad(m, color="#8a6a42", dark="#4a3520", belly="#d8c4a0", eye="#ffe14a", stripes=None, slim=1.0, tail=True, headshape="cat", glow=False, legs=True):
    """Four-legged beast at 1.0 m shoulder height, facing +Z."""
    em = "glow" if glow else "body"
    ws = [{"hips": 1}, {"hips": 1}, {"hips": .6, "chest": .4}, {"chest": 1}, {"chest": 1}, {"chest": .7, "head": .3}]
    spine = [(0, 0.64, -0.68), (0, 0.68, -0.5), (0, 0.64, -0.12), (0, 0.68, 0.24), (0, 0.72, 0.42), (0, 0.8, 0.58)]
    girth = [0.1, 0.22, 0.2, 0.25, 0.2, 0.15]
    with m.at(s=(0.86 * slim, 1, 1)):
        m.tube(spine, girth, color, seg=20, bones=ws)
        m.tube([(0, 0.53, -0.46), (0, 0.51, -0.1), (0, 0.5, 0.24), (0, 0.6, 0.46)], [0.1, 0.14, 0.165, 0.12], belly, seg=16, bones=[{"hips": 1}, {"hips": 1}, {"chest": 1}, {"chest": 1}])
    if stripes:
        for i in range(8):
            z = -0.52 + i * 0.125
            j = min(4, sum(1 for p in spine[1:] if p[2] <= z))
            t = (z - spine[j][2]) / (spine[j + 1][2] - spine[j][2])
            t = t * t * (3 - 2 * t)
            R, y = girth[j] + (girth[j + 1] - girth[j]) * t, spine[j][1] + (spine[j + 1][1] - spine[j][1]) * t
            with m.on("hips" if z < -0.1 else "chest"), m.at(0, y, z, s=(0.86 * slim, 1, 1)):
                for x in (1, -1):
                    m.tube([(x * math.cos(a) * R, math.sin(a) * R, 0.035 * math.sin(a * 3 + i)) for a in [math.radians(18 + k * 17) for k in range(5)]], [0.004, 0.015, 0.02, 0.016, 0.004], stripes, em, seg=6)
    if legs:
        for s, x in SIDES:
            for b, z, back in (("foreleg", 0.3, 0), ("hindleg", -0.5, 1)):
                with m.on(f"{b}_{s}"):
                    m.ball(x * 0.13, 0.62, z, 0.15 if back else 0.135, color, s=(0.72, 1.15, 1))
                    pts = [(x * 0.155, 0.64, z), (x * 0.175, 0.46, z + 0.055), (x * 0.18, 0.27, z - 0.075), (x * 0.18, 0.15, z - 0.045), (x * 0.18, 0.06, z + 0.012)] if back else \
                        [(x * 0.155, 0.64, z), (x * 0.175, 0.44, z - 0.025), (x * 0.18, 0.27, z + 0.012), (x * 0.18, 0.15, z), (x * 0.18, 0.06, z + 0.012)]
                    m.tube(pts, [0.115, 0.088, 0.056, 0.05, 0.053], color, seg=14)
                    m.ball(x * 0.18, 0.046, z + 0.05, 0.062, dark, s=(1, 0.66, 1.2))
                    for i in (-1, 0, 1):
                        m.ball(x * 0.18 + i * 0.034, 0.036, z + 0.103, 0.027, dark, s=(0.85, 0.95, 1.25))
                        m.tube([(x * 0.18 + i * 0.034, 0.036, z + 0.122), (x * 0.18 + i * 0.036, 0.032, z + 0.148), (x * 0.18 + i * 0.036, 0.012, z + 0.164)], [0.0105, 0.0085, 0.002], "#f2ead8", seg=6)
    if tail:
        with m.on("tail"):
            m.tube([(0, 0.7, -0.6), (0, 0.66, -0.82), (0, 0.72, -1.05), (0, 0.9, -1.2)], [0.06, 0.045, 0.04, 0.026], color, seg=12)
            if stripes:
                m.ball(0, 0.915, -1.212, 0.034, dark, s=(0.9, 1.3, 1))
    if headshape == "cat":
        with m.on("head"):
            m.tube([(0, 0.76, 0.5), (0, 0.84, 0.64)], [0.165, 0.16], color)
            m.ball(0, 0.87, 0.67, 0.18, color, s=(1.02, 0.92, 0.95))
            m.tube([(0, 0.93, 0.76), (0, 0.885, 0.85), (0, 0.858, 0.91)], [0.05, 0.046, 0.04], color)
            for x in (1, -1):
                m.ball(x * 0.11, 0.83, 0.7, 0.085, color, s=(0.9, 0.95, 1))
                m.ball(x * 0.08, 0.935, 0.79, 0.042, color, s=(1.2, 0.5, 1), rz=-14 * x)
                m.ball(x * 0.036, 0.8, 0.88, 0.055, belly, s=(1, 0.82, 1.05))
                m.ball(x * 0.079, 0.905, 0.828, 0.028, eye, "glow", s=(1.15, 0.8, 0.7), rz=12 * x)
                m.ball(x * 0.079, 0.905, 0.846, 0.009, "#120c08", s=(0.6, 1.5, 0.6))
                m.tube([(x * 0.11, 0.97, 0.64), (x * 0.135, 1.05, 0.63), (x * 0.142, 1.1, 0.635)], [0.062, 0.046, 0.016], color, seg=12)
                m.tube([(x * 0.115, 0.985, 0.672), (x * 0.136, 1.045, 0.664), (x * 0.141, 1.08, 0.655)], [0.034, 0.026, 0.006], belly, seg=8)
                m.tube([(x * 0.05, 0.778, 0.912), (x * 0.052, 0.735, 0.925), (x * 0.048, 0.69, 0.912)], [0.0165, 0.013, 0.002], "#fffbe8", seg=8)
                m.tube([(x * 0.04, 0.72, 0.88), (x * 0.041, 0.75, 0.888)], [0.011, 0.002], "#fffbe8", seg=6)
                for i in range(3):
                    m.tube([(x * 0.06, 0.805 - i * 0.013, 0.92), (x * 0.2, 0.83 - i * 0.035, 0.91), (x * 0.26, 0.815 - i * 0.05, 0.88)], [0.0025, 0.002, 0.001], "#fffbe8", seg=4)
                if stripes:
                    for i in range(3):
                        m.tube([(x * (0.165 - i * 0.004), 0.9 - i * 0.045, 0.74), (x * (0.19 - i * 0.006), 0.895 - i * 0.05, 0.68), (x * (0.18 - i * 0.004), 0.9 - i * 0.05, 0.6)], [0.004, 0.0125, 0.004], stripes, em, seg=6)
                    m.tube([(x * 0.03, 0.985, 0.8), (x * 0.05, 1.03, 0.72), (x * 0.045, 1.04, 0.64)], [0.004, 0.012, 0.004], stripes, em, seg=6)
            m.ball(0, 0.848, 0.94, 0.026, "#2a1518", s=(1.3, 0.8, 0.8))
            m.ball(0, 0.745, 0.83, 0.062, "#5a1a1a", s=(1.05, 0.5, 1.2))
            m.ball(0, 0.71, 0.82, 0.058, belly, s=(1.05, 0.5, 1.2))
