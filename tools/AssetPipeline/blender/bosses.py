"""Boss models. Weak points in bosses.json sit on the hands, knees, chest, belly, shoulders and head of these shapes."""
import math

from bodies import SIDES, arm_points, golem, head, human, leg_points, limb, quad, robe, robot, roots
from enemies import KERIS, croc, mask, mud, ondel, pocong, tiger, wayang


def mini_car(m, x, y, z, s, color, rx=0, ry=0, rz=0):
    with m.at(x, y, z, rx, ry, rz, s):
        m.box(0, 0.32, 0, 0.8, 0.34, 1.8, color, bevel=0.1)
        m.box(0, 0.62, -0.05, 0.68, 0.34, 1.0, "#1c2430", bevel=0.1, taper=0.82)
        m.box(0, 0.8, -0.05, 0.56, 0.05, 0.8, color, bevel=0.02)
        for sx in (1, -1):
            m.box(sx * 0.27, 0.36, 0.9, 0.16, 0.1, 0.03, "#fff2c0", "glow")
            m.box(sx * 0.27, 0.36, -0.9, 0.16, 0.08, 0.03, "#ff2b2b", "glow")
            for sz in (0.55, -0.55):
                m.cyl(sx * 0.38, 0.17, sz, 0.17, 0.09, "#141418", rz=-90 * sx, seg=12)


def raja_macet(m):
    cs = ["#e8462a", "#3a8ad8", "#f4f0e8", "#ffc21a", "#2fa86a", "#8a5ad8"]
    with m.on("hips"):
        mini_car(m, 0, 0.82, 0, 0.32, cs[2], ry=90)
    with m.on("spine"):
        mini_car(m, 0, 1.03, 0, 0.32, cs[1], ry=80)
    with m.on("chest"):
        mini_car(m, 0, 1.2, 0.02, 0.44, cs[0], ry=90)
        mini_car(m, 0, 1.4, -0.03, 0.4, cs[3], ry=96)
        m.box(0, 1.28, 0.2, 0.16, 0.36, 0.09, "#16181e", bevel=0.02)
        for i, c in enumerate(("#ff2b2b", "#ffc21a", "#2fe06a")):
            m.ball(0, 1.4 - i * 0.115, 0.245, 0.048, c, "glow", s=(1, 1, 0.5))
    with m.on("head"):
        m.box(0, 1.68, 0, 0.3, 0.26, 0.26, "#1c1e26", bevel=0.04)
        for x in (1, -1):
            m.ball(x * 0.08, 1.7, 0.135, 0.045, "#ff2b2b", "glow", s=(1.2, 0.8, 0.5))
        for i in range(6):
            m.box(-0.1 + i * 0.04, 1.6, 0.135, 0.024, 0.07, 0.02, "#c4ccd4", "metal")
        for i in range(5):
            m.cyl(-0.14 + i * 0.07, 1.8, 0, 0.036, 0.15 + 0.05 * (i % 2), "#ff8a1a", r2=0.004, seg=8)
            m.ring(-0.14 + i * 0.07, 1.86, 0, 0.026, 0.01, "#ffffff", seg=8, tube=5)
    for i, (s, x) in enumerate(SIDES):
        with m.on(f"upperarm_{s}"):
            mini_car(m, x * 0.3, 1.5, -0.02, 0.24, cs[4 - i], rx=90)
            m.tube([(x * 0.27, 1.35, 0), (x * 0.29, 1.12, 0)], 0.055, "#2b3038", "metal")
        with m.on(f"forearm_{s}"):
            mini_car(m, x * 0.31, 1.12, -0.06, 0.25, cs[5 - i], rx=90)
            m.ball(x * 0.32, 0.84, 0.04, 0.115, "#2b3038", "metal")
            for k in range(3):
                m.cyl(x * 0.32 + (k - 1) * 0.07, 0.72, 0.09, 0.035, 0.1, "#ff8a1a", r2=0.006, rx=180, seg=6)
        with m.on(f"thigh_{s}"):
            mini_car(m, x * 0.13, 0.86, -0.06, 0.22, cs[i], rx=90)
        with m.on(f"shin_{s}"):
            mini_car(m, x * 0.14, 0.47, -0.06, 0.2, cs[3 + i], rx=90)
            for k in (0.045, -0.045):
                m.tube([(x * 0.14 + k, 0.34, -0.02), (x * 0.14 + k * 1.6, 0.22, 0.02), (x * 0.14 + k * 1.6, 0.1, 0.05)], 0.017, "#9aa3ad", "metal")
            m.lathe_at(x * 0.14 - 0.06, 0.1, 0.05, [(0.06, 0), (0.094, 0.006), (0.1, 0.03), (0.1, 0.09), (0.094, 0.114), (0.06, 0.12)], "#141418", rz=-90)
            m.cyl(x * 0.14 - 0.066, 0.1, 0.05, 0.05, 0.132, "#d4dae0", "metal", rz=-90)


def diskonator(m):
    robot(m, "#ff3f7a", "#ffe14a", glow="#ffffff", bulk=1.5, headkind="cube", hands="claw")
    with m.on("chest"):
        m.box(0, 1.36, 0.22, 0.5, 0.3, 0.05, "#ffe14a", bevel=0.03, rz=-6)
        for x in (1, -1):
            m.ring(x * 0.1, 1.38, 0.25, 0.045, 0.017, "#d8102a", rx=90, seg=14)
        m.box(0, 1.36, 0.25, 0.028, 0.24, 0.02, "#d8102a", rz=-32)
        for i in range(7):
            m.slab([(-0.05, 0), (0.05, 0), (0.05, -0.12), (0, -0.16), (-0.05, -0.12)], 0.015, "#ffffff" if i % 2 else "#ffe14a", x=-0.33 + i * 0.11, y=1.2, z=0.2, rz=(i - 3) * 6)
    with m.on("head"):
        m.slab([(-0.2, 1.76), (0.2, 1.76), (0.14, 1.98), (0, 1.84), (-0.14, 1.98)], 0.06, "#ffe14a")
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.box(x * 0.38, 1.46, 0, 0.24, 0.26, 0.24, "#f4f0ff", bevel=0.02)
            m.tube([(x * 0.33, 1.6, 0), (x * 0.38, 1.7, 0), (x * 0.43, 1.6, 0)], 0.012, "#d8102a", seg=6)


def kasir(m):
    robe(m, "#d8263c", "#a01426", "#f0d8c4", "#1a1014", "#54e0ff", tatters=12)
    with m.on("chest"):
        m.box(0, 1.3, 0.135, 0.2, 0.3, 0.03, "#ffd23a", bevel=0.01)
        m.box(0.045, 1.4, 0.16, 0.08, 0.04, 0.012, "#ffffff", bevel=0.004)
    with m.on("head"):
        m.lathe([(0.145, 1.75), (0.15, 1.8), (0.09, 1.85)], "#d8263c", seg=16)
        m.box(0, 1.765, 0.15, 0.19, 0.016, 0.12, "#a01426", bevel=0.006)
        m.tube([(0.13, 1.68, 0), (0.13, 1.6, 0.08), (0.05, 1.58, 0.14)], 0.008, "#1c1c22", seg=5)
    with m.on("hips"):
        m.box(0, 0.86, 0.26, 0.56, 0.26, 0.34, "#e8ecef", bevel=0.03)
        m.box(0, 1.02, 0.2, 0.4, 0.18, 0.05, "#101a24", bevel=0.01, rx=-14)
        m.box(0, 1.03, 0.23, 0.34, 0.12, 0.02, "#54ffb0", "glow", rx=-14)
        m.box(0, 0.76, 0.44, 0.5, 0.07, 0.05, "#c4ccd4", "metal")
        m.tube([(0.2, 1.0, 0.36), (0.24, 0.9, 0.52), (0.18, 0.6, 0.54), (0.26, 0.3, 0.44), (0.12, 0.06, 0.5), (-0.2, -0.05, 0.4)], [0.05] * 6, "#fdfdf4", seg=4)
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            m.box(x * 0.33, 0.72, 0.12, 0.08, 0.2, 0.1, "#2a2e38", bevel=0.02)
            m.box(x * 0.33, 0.62, 0.16, 0.07, 0.03, 0.05, "#ff2b4a", "glow")


def komidi(m):
    stripes = ("#ff4f7a", "#fff0d8")
    with m.on("hips"):
        m.lathe([(0.5, 0.18), (0.52, 0.24), (0.5, 0.3)], "#ffc21a", seg=24)
        m.cyl(0, 0.28, 0, 0.13, 0.7, "#fff0d8", seg=16)
        for i in range(6):
            a = i / 6 * math.tau
            cx, cz = math.cos(a) * 0.39, math.sin(a) * 0.39
            m.cyl(cx, 0.28, cz, 0.012, 0.75, "#ffd23a", "metal", seg=6)
            with m.at(cx, 0.55 + 0.07 * (i % 2), cz, ry=-math.degrees(a), s=0.24):
                m.tube([(0, 0, -0.35), (0, 0.05, 0), (0, 0.05, 0.3), (0, 0.4, 0.52)], [0.16, 0.2, 0.19, 0.11], "#f4f0ff" if i % 2 else "#8a5ad8", seg=10)
                m.ball(0, 0.48, 0.66, 0.13, "#f4f0ff" if i % 2 else "#8a5ad8", s=(0.8, 0.8, 1.6))
                m.ball(0.08, 0.53, 0.68, 0.04, "#ff2b2b", "glow")
                for lx, lz in ((0.1, -0.25), (-0.1, -0.25), (0.1, 0.25), (-0.1, 0.25)):
                    m.tube([(lx, 0, lz), (lx, -0.35, lz + 0.1)], [0.06, 0.035], "#ffd23a", seg=6)
    with m.on("spine"):
        for i in range(16):
            a0, a1 = i / 16 * math.tau, (i + 1) / 16 * math.tau
            m.tube([(math.cos((a0 + a1) / 2) * 0.48, 1.0, math.sin((a0 + a1) / 2) * 0.48), (0, 1.28, 0)], [0.1, 0.03], stripes[i % 2], seg=5)
            m.ball(math.cos(a0) * 0.55, 0.99, math.sin(a0) * 0.55, 0.026, "#fff2a0" if i % 2 else "#54e0ff", "glow", seg=8, rings=6)
    with m.on("chest"):
        m.ball(0, 1.36, 0, 0.22, "#ff4f7a", s=(1.2, 0.8, 0.9))
        for i in range(10):
            a = i / 10 * math.tau
            m.ball(math.cos(a) * 0.15, 1.5, math.sin(a) * 0.13, 0.05, "#fff0d8", s=(1, 0.5, 1), seg=8, rings=5)
    head(m, "#fff4ec", "#ff7a1a", glow_eyes="#ffcf3a", mouth="#e8202a", hairstyle="none", y=1.68, r=0.16)
    with m.on("head"):
        m.ball(0, 1.66, 0.165, 0.042, "#ff2b2b", "glow")
        m.lathe([(0.17, 1.8), (0.19, 1.81), (0.13, 1.82), (0.13, 2.0), (0.15, 2.01)], "#8a1a3a", seg=18)
        for x in (1, -1):
            for i in range(4):
                m.ball(x * 0.17, 1.62 + i * 0.06, -0.02, 0.066, "#ff7a1a", noise=0.1, seg=8, rings=6)
    for s, x in SIDES:
        p = arm_points(x, 1.15)
        limb(m, p, [0.075, 0.07, 0.06, 0.06, 0.06, 0.055], "#fff0d8", f"upperarm_{s}", f"forearm_{s}")
        with m.on(f"upperarm_{s}"):
            m.ball(x * 0.25, 1.45, 0, 0.11, "#ffc21a")
        with m.on(f"forearm_{s}"):
            m.ball(p[5][0], 0.86, 0.04, 0.09, "#ffffff")
            for k in range(3):
                m.ball(p[5][0] + (k - 1) * 0.05, 0.77, 0.07, 0.036, "#ffffff", s=(0.8, 1.6, 0.8), seg=8)


def pocong_sultan(m):
    pocong(m, "#fff3d0", "#e8c45a", "#4a4a3a", "#ff3b2a", "#ffc21a")
    with m.on("head"):
        m.lathe([(0.16, 1.78), (0.17, 1.84), (0.16, 1.88)], "#ffc21a", "metal", seg=18)
        for i in range(8):
            a = i / 8 * math.tau
            m.cyl(math.cos(a) * 0.155, 1.86, math.sin(a) * 0.155, 0.03, 0.13, "#ffc21a", "metal", r2=0.003, seg=6)
            m.ball(math.cos(a) * 0.17, 1.835, math.sin(a) * 0.17, 0.018, "#ff2b5a" if i % 2 else "#54e0ff", "glow", seg=7, rings=5)
    with m.on("chest"):
        for r, y in ((0.2, 1.42), (0.23, 1.34)):
            m.ring(0, y, 0.05, r, 0.022, "#ffc21a", "metal", rx=22, seg=24)
        m.cyl(0, 1.16, 0.23, 0.075, 0.025, "#ffc21a", "metal", rx=84, seg=18)
        m.ball(0, 1.165, 0.262, 0.035, "#ff2b5a", "glow", s=(1, 1, 0.5))
        m.slab([(-0.34, 1.46), (0.34, 1.46), (0.46, 0.1), (0.2, 0.2), (0, 0.06), (-0.2, 0.2), (-0.46, 0.1)], 0.03, "#8a1a4a", z=-0.24)


def ondel_titan(m):
    ondel(m, "#d8202c", "#1a7a4a", "#ffc21a", ("#ff4fa0", "#ffd23a", "#3ac4ff", "#7ae04a"), "#fff8e0", "#ffb52a")
    with m.on("head"):
        for crack in (((0.03, 1.835, 0.135), (-0.012, 1.8, 0.152), (0.014, 1.765, 0.158), (-0.006, 1.735, 0.163)), ((0.17, 1.7, 0.09), (0.135, 1.672, 0.12), (0.145, 1.635, 0.115), (0.115, 1.6, 0.125))):
            m.tube(crack, [0.003, 0.008, 0.008, 0.002], "#ffb52a", "glow", seg=5)
    with m.on("chest"):
        for x in (1, -1):
            m.ball(x * 0.3, 1.475, 0, 0.15, "#ffc21a", "metal", s=(1.05, 0.5, 1.05), rz=-20 * x)
            m.ring(x * 0.3, 1.462, 0, 0.152, 0.016, "#d8202c", rz=-20 * x)
            for i in range(9):
                a = math.radians(-80 + i * 20)
                px, pz = x * (0.3 + 0.15 * math.cos(a)), 0.152 * math.sin(a)
                m.tube([(px, 1.462 - 0.055 * math.cos(a), pz), (px + x * 0.012, 1.36 - 0.055 * math.cos(a), pz * 1.08)], [0.012, 0.019], "#d8202c", seg=6)
    with m.on("hips"):
        for i in range(14):
            a = i / 14 * math.tau
            m.box(math.cos(a) * 0.355, 0.72, math.sin(a) * 0.31, 0.1, 0.26, 0.015, ["#ffc21a", "#d8202c", "#3ac4ff"][i % 3], ry=-math.degrees(a) + 90)


def becek(m):
    mud(m, "#6a5238", "#3f2e20", "#c4ff5a")
    with m.on("head"):
        m.lathe([(0.26, 1.72), (0.25, 1.735), (0.17, 1.75), (0.15, 1.9), (0.08, 1.92)], "#c49a4a", seg=18)
        m.tube([(0.05, 1.53, 0.23), (0.12, 1.53, 0.34)], [0.02, 0.024], "#6a3414", seg=7)
        m.ball(0.125, 1.53, 0.35, 0.02, "#ff7a2a", "glow")
    with m.on("chest"):
        for i in range(8):
            m.box(-0.28 + i * 0.08, 1.42 - 0.04 * abs(i - 3.5), 0.26 - 0.02 * abs(i - 3.5), 0.075, 0.03, 0.16, ["#3a8ad8", "#d8304a", "#ffc21a", "#2fa86a"][i % 4], rz=(i - 3.5) * 14, rx=70, bevel=0.012)
    with m.on("hips"):
        for i in range(12):
            a = i / 12 * math.tau
            m.ball(math.cos(a) * 0.46, 0.08, math.sin(a) * 0.46, 0.12, "#4a3828", noise=0.05, seg=8, rings=6)


def kepsek(m):
    robe(m, "#c4a878", "#8a7450", "#a8b4a0", "#d8dcd4", "#ffb52a", tatters=10, longhair=False)
    with m.on("head"):
        m.lathe([(0.145, 1.74), (0.15, 1.86), (0.13, 1.88)], "#16161c", seg=18)
        for x in (1, -1):
            m.ring(x * 0.05, 1.685, 0.135, 0.036, 0.007, "#ffd23a", "metal", rx=90, seg=14, tube=5)
        m.tube([(-0.07, 1.615, 0.13), (0, 1.63, 0.15), (0.07, 1.615, 0.13)], [0.012, 0.024, 0.012], "#e8ece4", seg=6)
    with m.on("chest"):
        for x in (1, -1):
            m.box(x * 0.11, 1.34, 0.135, 0.1, 0.09, 0.015, "#a88a5a", bevel=0.005)
        for i in range(3):
            m.box(-0.11, 1.42 + i * 0.022, 0.13, 0.09, 0.014, 0.012, ["#d8202c", "#ffd23a", "#3a8ad8"][i])
    with m.on("forearm_R"):
        m.tube([(-0.33, 0.85, 0.05), (-0.36, 0.1, 0.12)], [0.02, 0.014], "#8a5a2a", seg=7)
    with m.on("forearm_L"):
        m.box(0.35, 0.74, 0.12, 0.26, 0.34, 0.05, "#7a1f2a", bevel=0.012, ry=20)


def wayang_boss(m):
    wayang(m, "#0e0a10", "#e8a82a", "#5a1030", "#ff4a2a")
    with m.on("chest"):
        with m.at(0, 0.62, -0.09, s=(0.62, 0.62, 1)):
            gunungan(m, "#1a1014", "#e8a82a", "#ff6a2a")


def gunungan(m, base="#3a2014", gold="#e8b23a", red="#c4303a"):
    o = [(-0.5, 0), (-0.3, 0.06), (0.3, 0.06), (0.5, 0), (0.56, 0.4), (0.44, 0.9), (0.2, 1.4), (0, 1.9), (-0.2, 1.4), (-0.44, 0.9), (-0.56, 0.4)]
    m.slab(o, 0.05, base)
    m.slab([(x * 0.86, 0.1 + y * 0.88) for x, y in o], 0.065, gold)
    m.slab([(x * 0.74, 0.16 + y * 0.8) for x, y in o], 0.08, base)
    m.tube([(0, 0.15, 0.05), (0, 1.6, 0.05)], [0.05, 0.01], gold, seg=6)
    for i in range(6):
        for x in (1, -1):
            w = 0.36 - i * 0.05
            m.tube([(0, 0.4 + i * 0.2, 0.05), (x * w * 0.6, 0.5 + i * 0.2, 0.055), (x * w, 0.44 + i * 0.2, 0.05)], [0.022, 0.018, 0.004], gold, seg=5)
            m.ball(x * w * 0.8, 0.56 + i * 0.2, 0.05, 0.036, red, s=(1, 1, 0.5), seg=8, rings=5)
    m.box(0, 0.2, 0.05, 0.24, 0.18, 0.04, red, bevel=0.01)


def begu_boss(m):
    from enemies import begu
    begu(m, "#3a4038", "#1c201a", "#ffcf3a")
    with m.on("head"):
        for i in range(9):
            a = math.radians(-80 + i * 20)
            m.tube([(math.sin(a) * 0.07, 1.8, -0.02), (math.sin(a) * 0.17, 1.92, -0.04), (math.sin(a) * 0.23, 2.1 + 0.05 * (i % 2), 0)], [0.022, 0.014, 0.002], "#5a4a34", seg=5)
    for s, x in SIDES:
        with m.on(f"shin_{s}"):
            for i in range(6):
                a = i / 6 * math.tau
                m.tube([(x * 0.09, 0.2, 0), (x * 0.09 + math.cos(a) * 0.1, 0.06, math.sin(a) * 0.1), (x * 0.09 + math.cos(a) * 0.2, 0, math.sin(a) * 0.2)], [0.03, 0.025, 0.003], "#2a2e24", seg=5)
        with m.on(f"upperarm_{s}"):
            for i in range(4):
                m.tube([(x * 0.16, 1.44 - i * 0.05, 0), (x * 0.24, 1.34 - i * 0.06, -0.05), (x * 0.2, 1.1 - i * 0.05, -0.03)], [0.02, 0.018, 0.003], "#5a6a44", seg=5)


def naga(m, c="#1f7a7a", belly="#ffd8a0", fin="#ff8a4a", glow="#ffe14a", crown="#ffc21a"):
    """Serpent rising from the water; arms act as fins."""
    pts = [(0.35, -0.15, -0.55), (0.1, 0.1, -0.35), (-0.18, 0.42, -0.1), (-0.06, 0.78, 0.06), (0.05, 1.06, 0.03), (0.02, 1.32, -0.03), (0, 1.5, -0.02), (0, 1.64, 0.04)]
    bones = [{"root": 1}, {"root": 1}, {"hips": 1}, {"hips": 1}, {"spine": 1}, {"chest": 1}, {"chest": .7, "head": .3}, {"head": 1}]
    m.tube(pts, [0.12, 0.2, 0.23, 0.22, 0.2, 0.18, 0.14, 0.12], c, seg=16, bones=bones)
    for i, (b, p) in enumerate((("hips", pts[3]), ("spine", pts[4]), ("chest", pts[5]), ("chest", pts[6]))):
        with m.on(b):
            for k in range(3):
                m.ball(p[0], p[1] - 0.12 + k * 0.09, p[2] + 0.13 - i * 0.008, 0.115 - i * 0.012, belly, s=(1.1, 0.42, 0.7), seg=12, rings=6)
            m.slab([(-0.14, 0), (0.12, 0), (0.0, 0.24)], 0.02, fin, x=p[0], y=p[1] - 0.05, z=p[2] - 0.22, ry=90)
    with m.on("head"):
        m.ball(0, 1.68, 0.06, 0.15, c, s=(1, 0.8, 1.05), seg=16)
        m.box(0, 1.66, 0.25, 0.17, 0.09, 0.28, c, bevel=0.04)
        m.box(0, 1.575, 0.21, 0.15, 0.04, 0.26, belly, bevel=0.015, rx=12)
        for x in (1, -1):
            m.ball(x * 0.08, 1.735, 0.17, 0.034, glow, "glow", s=(1.2, 0.8, 1))
            m.tube([(x * 0.07, 1.78, 0.02), (x * 0.13, 1.92, -0.08), (x * 0.1, 2.06, -0.06)], [0.032, 0.024, 0.003], belly, seg=7)
            m.tube([(x * 0.06, 1.66, 0.38), (x * 0.22, 1.6, 0.44), (x * 0.3, 1.42, 0.36)], [0.014, 0.01, 0.002], crown, seg=5)
            for i in range(5):
                m.cyl(x * 0.07, 1.63, 0.2 + i * 0.045, 0.012, 0.05, "#fffbe8", r2=0.001, rx=180, seg=5)
            for i in range(4):
                m.tube([(x * 0.12, 1.7 - i * 0.03, 0), (x * 0.24, 1.76 - i * 0.07, -0.08), (x * 0.32, 1.7 - i * 0.1, -0.14)], [0.03, 0.024, 0.002], fin, seg=5)
        for i in range(5):
            m.cyl((i - 2) * 0.045, 1.78, 0.04, 0.022, 0.1 + 0.05 * (2 - abs(i - 2)), crown, "metal", r2=0.002, seg=6)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.tube([(x * 0.13, 1.36, 0), (x * 0.26, 1.24, 0.02)], [0.08, 0.06], c)
        with m.on(f"forearm_{s}"):
            for i in range(5):
                m.tube([(x * 0.25, 1.24, 0.02), (x * (0.36 + i * 0.03), 1.2 - i * 0.08, 0.02), (x * (0.48 - i * 0.02), 1.14 - i * 0.14, 0.05)], [0.05, 0.035, 0.003], fin, seg=5)


def datuk(m):
    quad(m, "#ff8a2a", "#201418", "#fff0d0", "#54ffd8", stripes="#1a1018")
    with m.on("chest"):
        for i in range(12):
            a = i / 12 * math.tau
            m.tube([(math.cos(a) * 0.17, 0.78 + math.sin(a) * 0.19, 0.46), (math.cos(a) * 0.28, 0.79 + math.sin(a) * 0.3, 0.42), (math.cos(a) * 0.33, 0.8 + math.sin(a) * 0.35, 0.32)], [0.06, 0.05, 0.003], "#54ffd8" if i % 3 == 0 else "#fff0d0", "glow" if i % 3 == 0 else "body", seg=6)
    with m.on("head"):
        for i in range(3):
            m.box(0, 0.99 - i * 0.035, 0.8 + i * 0.02, 0.14 - i * 0.03, 0.013, 0.02, "#54ffd8", "glow")


def ombak(m):
    from enemies import water_spirit
    water_spirit(m, "#1f8ac4", "#e8fbff", "#c4fff4")
    with m.on("head"):
        for i in range(7):
            m.cyl((i - 3) * 0.045, 1.79, 0.02, 0.026, 0.14 + 0.06 * (3 - abs(i - 3)), "#ff8a7a" if i % 2 else "#ffd8a0", r2=0.004, seg=6)
    with m.on("chest"):
        for i in range(9):
            a = math.radians(-90 + i * 22)
            m.tube([(math.sin(a) * 0.16, 1.45, -0.1), (math.sin(a) * 0.4, 1.45 + math.cos(a) * 0.38, -0.22), (math.sin(a) * 0.52, 1.4 + math.cos(a) * 0.56, -0.02)], [0.1, 0.085, 0.006], "#3ab4e0" if i % 2 else "#e8fbff", seg=7)
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            m.ball(x * 0.33, 0.82, 0.05, 0.14, "#3ab4e0", noise=0.04)
            for i in range(5):
                m.ball(x * 0.33 + (i - 2) * 0.055, 0.72, 0.1, 0.05, "#f4ffff", seg=8, rings=6)


def leak_boss(m):
    robe(m, "#7a1030", "#ff7a1a", "#c48a5a", "#f4f4ec", "#ffe14a", tatters=14)
    with m.on("head"):
        with m.at(0, 0.62, 0.09, s=0.8):
            mask(m, "#fff0e0", "#ff2b2a", "#ffe14a", "#f4f4ec")
        m.tube([(0, 1.54, 0.2), (0.02, 1.36, 0.28), (-0.02, 1.14, 0.25), (0.03, 0.96, 0.22)], [0.045, 0.045, 0.032, 0.004], "#ff4a3a", seg=8)
        for i in range(13):
            a = math.radians(-96 + i * 16)
            m.tube([(math.sin(a) * 0.14, 1.7 + math.cos(a) * 0.14, -0.05), (math.sin(a) * 0.32, 1.7 + math.cos(a) * 0.34, -0.12), (math.sin(a) * 0.42, 1.56 + math.cos(a) * 0.46, -0.1)], [0.05, 0.04, 0.003], "#ffcf3a" if i % 2 else "#ff5a1a", "glow", seg=6)
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            for i in range(4):
                m.tube([(x * 0.33 + (i - 1.5) * 0.03, 0.8, 0.05), (x * 0.35 + (i - 1.5) * 0.06, 0.62, 0.1), (x * 0.34 + (i - 1.5) * 0.05, 0.44, 0.16)], [0.02, 0.016, 0.001], "#ffd23a", "metal", seg=5)


def gerbang(m, stone="#b86a4a", dark="#6a4a5a", glow="#54f0d8"):
    """Split temple gate: each half rides on an arm bone, the rift sits on the chest."""
    for s, x in SIDES:
        for i in range(9):
            w, y = 0.42 - i * 0.036, 0.05 + i * 0.2
            with m.on("thigh_" + s if i < 2 else "hips" if i < 4 else "upperarm_" + s):
                m.box(x * (0.14 + w / 2), y, 0, w, 0.18, 0.44 - i * 0.03, stone if i % 2 else dark, bevel=0.02)
                m.box(x * (0.14 + w), y + 0.07, 0, 0.09, 0.09, 0.3 - i * 0.02, stone, bevel=0.02, rz=30 * x)
                m.box(x * (0.14 + w * 0.5), y, 0.23 - i * 0.015, w * 0.45, 0.07, 0.03, glow if i % 3 == 1 else "#d88a5a", "glow" if i % 3 == 1 else "body", bevel=0.01)
        with m.on("upperarm_" + s):
            m.ball(x * 0.24, 1.42, 0.2, 0.085, "#ffcf3a", "glow", s=(1.1, 0.8, 0.5))
    with m.on("chest"):
        m.ball(0, 1.2, 0, 0.13, glow, "glow", s=(0.8, 3.2, 0.5), seg=14)
        for i in range(4):
            m.ring(0, 1.26, 0.0, 0.17 + i * 0.05, 0.012, "#ff4fa0" if i % 2 else "#e8dcff", "glow", rx=90, ry=0, seg=20, tube=5)


def mecha_orangutan(m):
    robot(m, "#c4602a", "#ffb52a", "#2a2018", "#ff3b2a", 1.45, "dome", "claw")
    with m.on("head"):
        m.ball(0, 1.62, 0.09, 0.12, "#5a4a40", "metal", s=(1.5, 0.9, 0.7))
        for x in (1, -1):
            m.ball(x * 0.17, 1.64, 0.03, 0.1, "#5a4a40", "metal", s=(0.5, 1.4, 1))
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            m.box(x * 0.44, 0.84, 0.06, 0.26, 0.3, 0.28, "#c4602a", bevel=0.06)
            m.cyl(x * 0.44, 0.66, 0.06, 0.12, 0.06, "#ffb52a", seg=16)
        with m.on(f"upperarm_{s}"):
            for i in range(5):
                m.tube([(x * 0.3, 1.52 - i * 0.05, -0.06), (x * 0.44, 1.4 - i * 0.06, -0.12), (x * 0.42, 1.22 - i * 0.05, -0.14)], [0.028, 0.022, 0.002], "#8a3f1a", seg=5)


def buaya(m):
    croc(m, "#4a5460", "#aab4bc", "#ff3b2a", "#23282e")
    with m.on("chest"):
        for x in (1, -1):
            m.cyl(x * 0.3, 0.8, 0.1, 0.07, 0.34, "#ff8a1a", rz=-24 * x, seg=12)
            m.ball(x * 0.3, 0.66, 0.45, 0.1, "#ffcf3a", "glow", s=(0.6, 1, 1))
            m.cyl(x * 0.17, 0.88, 0.2, 0.05, 0.4, "#23282e", "metal", rx=84, seg=12)


def excavator(m):
    robot(m, "#ffb01a", "#22262c", glow="#ff3b2a", bulk=1.55, headkind="cube", hands="claw", tread=True)
    with m.on("forearm_R"):
        m.box(-0.5, 0.82, 0.1, 0.36, 0.28, 0.34, "#c4ccd4", "metal", bevel=0.05, taper=0.8)
        for i in range(5):
            m.cyl(-0.63 + i * 0.065, 0.7, 0.24, 0.03, 0.15, "#e8ecef", "metal", r2=0.004, rx=140, seg=5)
    with m.on("forearm_L"), m.at(0.48, 0.92, 0.05, rx=180):
        m.cyl(0, 0, 0, 0.15, 0.1, "#22262c", "metal", seg=14)
        m.cyl(0, 0.08, 0, 0.13, 0.5, "#c4ccd4", "metal", r2=0.004, seg=10, smooth=False)
        for i in range(5):
            m.ring(0, 0.14 + i * 0.075, 0, 0.125 - i * 0.022, 0.015, "#ff8a1a", seg=14, tube=5, rx=12)
    with m.on("spine"):
        m.ball(0, 0.98, 0.2, 0.1, "#ff5a2a", "glow", s=(1, 1, 0.6))
        m.ring(0, 0.98, 0.21, 0.13, 0.026, "#22262c", "metal", rx=90, seg=18)
    with m.on("chest"):
        for x in (1, -1):
            m.cyl(x * 0.2, 1.5, -0.24, 0.05, 0.4, "#3a3f47", "metal", seg=10)


def kapten(m):
    from enemies import pirate
    pirate(m, "#1a1f3a", "#6ab8a8", "#ff8a2a")
    with m.on("chest"):
        for x in (1, -1):
            m.box(x * 0.25, 1.49, 0, 0.2, 0.05, 0.22, "#ffc21a", "metal", bevel=0.02, rz=-14 * x)
            for i in range(5):
                m.cyl(x * 0.25 + (i - 2) * 0.035, 1.4, 0.06, 0.012, 0.09, "#ffc21a", "metal", seg=5)
        m.slab([(-0.22, 1.5), (0.22, 1.5), (0.42, 0.25), (0.15, 0.4), (0, 0.22), (-0.15, 0.4), (-0.42, 0.25)], 0.03, "#7a1026", z=-0.19)
    with m.on("forearm_L"), m.at(0.31, 0.9, 0.03, rx=180):
        m.cyl(0, -0.05, 0, 0.1, 0.34, "#3a3f47", "metal", r2=0.085, seg=14)
        m.cyl(0, 0.28, 0, 0.07, 0.03, "#ff8a2a", "glow", seg=12)


def lembah(m):
    from enemies import wood_statue
    wood_statue(m, "#7a5a38", "#4a3420", "#d8303a")
    for i in range(18):
        b = ["chest", "upperarm_L", "upperarm_R"][i % 3]
        x = {"chest": 0, "upperarm_L": 0.3, "upperarm_R": -0.3}[b]
        with m.on(b):
            a = i * 1.7
            m.ball(x + math.cos(a) * 0.13, 1.55 + 0.05 * math.sin(i), math.sin(a) * 0.12 - 0.05, 0.1, "#5a8a4a" if i % 2 else "#3f6a34", s=(1.2, 0.6, 1.2), noise=0.12, seg=8, rings=6)
    with m.on("head"):
        for x in (1, -1):
            m.tube([(x * 0.12, 1.86, 0), (x * 0.36, 1.98, 0), (x * 0.5, 2.26, 0.02)], [0.05, 0.042, 0.004], "#f0e6c8", seg=8)


def leviathan(m):
    naga(m, "#c4506a", "#ffe8d0", "#ffb04a", "#7affe8", "#b86aff")
    r = m.rng
    for i in range(24):
        b, y, z = [("hips", 0.75, -0.16), ("spine", 1.05, -0.15), ("chest", 1.35, -0.18), ("head", 1.76, -0.06)][i % 4]
        with m.on(b):
            x = r.uniform(-0.16, 0.16)
            m.tube([(x, y, z), (x * 1.6, y + 0.1, z - 0.1), (x * 1.8, y + 0.24, z - 0.12)], [0.035, 0.028, 0.018], ["#ff6a8a", "#ffb04a", "#b86aff", "#54e0d8"][i % 4], seg=6)


def akar(m):
    roots(m, "#4a3420", "#2a1c10", "#ff4a7a", "#3f7a34")
    r = m.rng
    with m.on("chest"):
        for i in range(12):
            a = i / 12 * math.tau
            m.tube([(math.cos(a) * 0.16, 1.45, math.sin(a) * 0.12), (math.cos(a) * 0.4, 1.65 + r.uniform(-0.05, 0.1), math.sin(a) * 0.3 - 0.08), (math.cos(a) * 0.52, 1.95 + r.uniform(-0.1, 0.12), math.sin(a) * 0.34 - 0.08)], [0.05, 0.035, 0.003], "#4a3420", seg=6)
            m.ball(math.cos(a) * 0.5, 1.9, math.sin(a) * 0.33 - 0.08, 0.1, ["#3f7a34", "#6aa84a", "#e84a8a"][i % 3], noise=0.14, seg=8, rings=6)
    with m.on("head"):
        for i in range(7):
            m.cyl((i - 3) * 0.04, 1.78, 0.03, 0.024, 0.18 + 0.06 * (3 - abs(i - 3)), "#ffcf3a", r2=0.002, rz=(3 - i) * 7, seg=6)


def titan_es(m):
    def bits(m):
        for i in range(20):
            a = i / 20 * math.tau
            with m.on(["chest", "upperarm_L", "upperarm_R", "chest"][i % 4]):
                x = {1: 0.34, 2: -0.34}.get(i % 4, math.cos(a) * 0.24)
                m.cyl(x, 1.52, math.sin(a) * 0.12 - 0.05, 0.06, 0.34 + 0.12 * (i % 3), "#eafaff", r2=0.002, rz=-30 * (1 if x > 0 else -1) * min(1, abs(x) * 4), rx=20 * math.sin(a), seg=5, smooth=False)
        with m.on("head"):
            for i in range(7):
                m.cyl((i - 3) * 0.05, 1.78, 0, 0.034, 0.2 + 0.09 * (3 - abs(i - 3)), "#c4ecff", r2=0.002, rz=(3 - i) * 8, seg=5, smooth=False)
            for i in range(6):
                m.cyl((i - 2.5) * 0.04, 1.55, 0.13, 0.022, 0.22 - 0.03 * abs(i - 2.5), "#eafaff", r2=0.002, rx=180, seg=5, smooth=False)
    golem(m, "#8ac4e8", "#4a8ac0", "#fff0c0", 0.15, bits)


def pulau(m):
    def bits(m):
        with m.on("chest"):
            m.cyl(0, 1.52, -0.12, 0.035, 0.5, "#c4ccd4", "metal", seg=8)
            m.lathe([(0.02, 1.98), (0.2, 2.06), (0.24, 2.14)], "#e8ecef", seg=16, cap=False)
            m.ball(0, 2.16, -0.0, 0.035, "#ff3b2a", "glow")
            for x in (1, -1):
                m.tube([(x * 0.26, 1.66, -0.02), (x * 0.3, 1.9, 0.02), (x * 0.4, 2.0, 0.06)], [0.03, 0.025, 0.02], "#8a6a42", seg=6)
                for i in range(6):
                    a = i / 6 * math.tau
                    m.tube([(x * 0.4, 2.0, 0.06), (x * 0.4 + math.cos(a) * 0.14, 2.04, 0.06 + math.sin(a) * 0.14), (x * 0.4 + math.cos(a) * 0.24, 1.94, 0.06 + math.sin(a) * 0.24)], [0.02, 0.026, 0.002], "#4a9a4a", seg=4)
                m.box(x * 0.24, 1.42, 0.17, 0.1, 0.12, 0.08, "#3a4a4a", "metal", bevel=0.02)
                m.ball(x * 0.24, 1.42, 0.22, 0.036, "#54ffb0", "glow", s=(1, 1, 0.5))
    golem(m, "#9a8a68", "#5a6a44", "#54ffb0", 0.13, bits)


def angkot_robot(m):
    robot(m, "#2fa84a", "#ffd23a", glow="#fff2c0", bulk=1.5, headkind="visor", hands="claw")
    with m.on("chest"):
        m.box(0, 1.42, 0.24, 0.5, 0.17, 0.05, "#16202a", bevel=0.02)
        for x in (1, -1):
            m.ball(x * 0.21, 1.22, 0.23, 0.055, "#fff2c0", "glow", s=(1, 1, 0.5))
            m.slab([(0, 0), (0.34 * x, 0.06), (0.38 * x, 0.6), (0.04 * x, 0.55)], 0.05, "#2fa84a", x=x * 0.26, y=1.3, z=-0.26, ry=-20 * x)
        m.box(0, 1.3, 0.24, 0.26, 0.05, 0.03, "#ffffff")
    with m.on("spine"):
        m.box(0, 1.0, 0.16, 0.34, 0.1, 0.06, "#c4ccd4", "metal", bevel=0.02)
        m.ball(0, 0.92, 0.2, 0.07, "#ff5a2a", "glow")
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.cyl(x * 0.36, 1.46, 0, 0.16, 0.1, "#141418", rz=-90 * x, seg=16)
            m.cyl(x * 0.455, 1.46, 0, 0.09, 0.02, "#c4ccd4", "metal", rz=-90 * x, seg=14)
        with m.on(f"shin_{s}"):
            m.cyl(x * 0.2, 0.2, -0.13, 0.14, 0.09, "#141418", rz=-90 * x, seg=16)


def kontainer(m):
    cs = ["#d8462a", "#2f6aa8", "#2fa86a", "#ffb52a", "#8a5ad8"]

    def box(b, x, y, z, sx, sy, sz, c, **k):
        with m.on(b):
            m.box(x, y, z, sx, sy, sz, c, bevel=0.015, **k)
            n = 6
            for i in range(n):
                m.box(x - sx / 2 + sx * (i + 0.5) / n, y, z + sz / 2 + 0.006, sx / n * 0.45, sy * 0.86, 0.014, c)
            m.box(x, y - sy * 0.3, z + sz / 2 + 0.012, sx * 0.3, sy * 0.1, 0.01, "#f4f0e8")
    box("hips", 0, 0.94, 0, 0.5, 0.18, 0.28, cs[1])
    box("spine", 0, 1.13, 0, 0.42, 0.17, 0.26, cs[3])
    box("chest", 0, 1.32, 0, 0.62, 0.2, 0.3, cs[0])
    box("chest", 0, 1.51, -0.02, 0.56, 0.17, 0.3, cs[2])
    box("head", 0, 1.71, 0.02, 0.3, 0.2, 0.24, cs[3])
    with m.on("head"):
        for x in (1, -1):
            m.box(x * 0.075, 1.73, 0.16, 0.08, 0.035, 0.02, "#ff3b1a", "glow", rz=14 * x)
        m.cyl(0, 1.8, -0.05, 0.02, 0.3, "#ffb52a", "metal", seg=6)
        m.tube([(0, 2.1, -0.05), (0.3, 2.06, 0.05)], 0.018, "#ffb52a", "metal", seg=6)
    with m.on("chest"):
        m.ball(0, 1.27, 0.18, 0.08, "#ff8a1a", "glow", s=(1, 1, 0.6))
    for i, (s, x) in enumerate(SIDES):
        box(f"upperarm_{s}", x * 0.42, 1.4, 0, 0.2, 0.36, 0.22, cs[1 + i * 3])
        box(f"forearm_{s}", x * 0.46, 1.02, 0.02, 0.24, 0.36, 0.26, cs[3 - i * 3])
        with m.on(f"forearm_{s}"):
            for k in range(3):
                m.tube([(x * 0.46 + (k - 1) * 0.08, 0.84, 0.04), (x * 0.46 + (k - 1) * 0.1, 0.72, 0.1), (x * 0.46 + (k - 1) * 0.06, 0.62, 0.08)], [0.03, 0.028, 0.012], "#3a3f47", "metal", seg=6)
        box(f"thigh_{s}", x * 0.17, 0.68, 0, 0.21, 0.34, 0.22, cs[2 - i])
        box(f"shin_{s}", x * 0.19, 0.27, 0.01, 0.25, 0.44, 0.28, cs[i * 4])


def bayangan(m):
    robe(m, "#1a1030", "#0c0818", "#2a1c4a", "#0a0614", "#ffc163", tatters=16)
    with m.on("head"):
        m.lathe([(0.16, 1.77), (0.18, 1.84), (0.1, 1.98), (0.03, 2.16), (0.0, 2.24)], "#e8a82a", "metal", seg=16)
        for x in (1, -1):
            m.slab([(0, 0), (0.18 * x, 0.06), (0.3 * x, 0.3), (0.12 * x, 0.22), (0.02 * x, 0.2)], 0.03, "#e8a82a", "metal", x=x * 0.13, y=1.72, z=-0.02)
    with m.on("chest"):
        with m.at(0, 0.6, -0.17, s=(0.7, 0.72, 1)):
            gunungan(m, "#0c0818", "#8a5ad8", "#ffc163")
        m.ball(0, 1.27, 0.15, 0.06, "#ffc163", "glow", s=(1, 1.2, 0.5))
    with m.on("forearm_R"), m.at(-0.32, 0.88, 0.05, rz=180, s=0.62):
        m.slab(KERIS, 0.04, "#ffc163", "glow")


def security(m):
    with m.on("chest"):
        m.ball(0, 1.3, 0, 0.34, "#e8ecf4", s=(1.15, 0.95, 0.9), seg=22, rings=14)
        m.ring(0, 1.3, 0, 0.4, 0.045, "#2b3048", "metal", seg=28)
        m.box(0, 1.03, 0.1, 0.3, 0.12, 0.3, "#2b3048", "metal", bevel=0.04)
        for i in range(8):
            a = i / 8 * math.tau
            m.box(math.cos(a) * 0.42, 1.3, math.sin(a) * 0.42, 0.07, 0.05, 0.07, "#ffd23a" if i % 2 else "#ff3b5a", "glow", ry=-math.degrees(a), bevel=0.01)
    with m.on("head"):
        m.ball(0, 1.66, 0.05, 0.19, "#2b3048", "metal", seg=18)
        m.ball(0, 1.66, 0.19, 0.105, "#ff2b3a", "glow", s=(1, 1, 0.5), seg=16)
        m.ring(0, 1.66, 0.19, 0.13, 0.022, "#e8ecf4", rx=90, seg=22)
        m.box(0, 1.84, 0.02, 0.3, 0.04, 0.2, "#e8ecf4", bevel=0.015)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.tube([(x * 0.33, 1.38, 0), (x * 0.5, 1.4, 0.02)], 0.055, "#2b3048", "metal")
            m.ball(x * 0.44, 1.41, 0.12, 0.075, "#ff3b5a", "glow", s=(1, 1, 0.6))
        with m.on(f"forearm_{s}"):
            m.box(x * 0.52, 1.18, 0.02, 0.2, 0.42, 0.22, "#e8ecf4", bevel=0.04)
            for k in range(4):
                m.cyl(x * 0.52 + (k % 2 - 0.5) * 0.09, 0.99, 0.02 + (k // 2 - 0.5) * 0.09, 0.032, 0.22, "#2b3048", "metal", rx=180, seg=9)
    with m.on("hips"):
        m.lathe([(0.02, 0.35), (0.12, 0.6), (0.22, 0.85), (0.26, 0.95)], "#2b3048", "metal", seg=18)
        for i in range(3):
            m.ring(0, 0.45 + i * 0.16, 0, 0.12 + i * 0.05, 0.012, "#54e0ff", "glow", seg=20, tube=5)


def direktur(m, suit="#4a2a5a", tie="#ffd23a"):
    human(m, skin="#d8a478", top=suit, bottom="#2a1a34", shoe="#0f1018", hair="#8a8f98", trim="#ffffff", bulk=1.22, belly=0.2, glow_eyes="#54e0ff")
    with m.on("chest"):
        m.slab([(-0.08, 1.5), (0.08, 1.5), (0.0, 1.06)], 0.02, "#ffffff", z=0.175, rx=3)
        m.slab([(-0.022, 1.48), (0.022, 1.48), (0.036, 1.18), (0, 1.1), (-0.036, 1.18)], 0.02, tie, z=0.187, rx=3)
        m.ball(0, 1.27, 0.19, 0.045, "#54e0ff", "glow", s=(1, 1, 0.5))
        for i in range(5):
            a = math.radians(-60 + i * 30)
            m.box(math.sin(a) * 0.62, 1.42 + math.cos(a) * 0.36, -0.2, 0.28, 0.19, 0.012, "#54e0ff" if i % 2 else "#ff4fa0", "glow", rz=-math.degrees(a) * 0.5)
            m.box(math.sin(a) * 0.62, 1.42 + math.cos(a) * 0.36, -0.19, 0.24, 0.15, 0.014, "#12182a", rz=-math.degrees(a) * 0.5)
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            m.box(x * 0.37, 0.98, 0.02, 0.17, 0.26, 0.17, "#c4ccd4", "metal", bevel=0.03)
            m.cyl(x * 0.38, 0.82, 0.03, 0.05, 0.05, "#54e0ff", "glow", rx=180, seg=12)


def ceo1(m):
    human(m, skin="#e8b890", top="#f4f0e8", bottom="#1c1f30", shoe="#0f1018", hair="#1a1a22", trim="#ffd23a", bulk=1.05, glow_eyes="#ff4fa0")
    dark, gold = "#2a2f45", "#ffc21a"
    with m.on("chest"):
        m.box(0, 1.34, 0.02, 0.5, 0.34, 0.34, dark, "metal", bevel=0.06)
        m.ball(0, 1.27, 0.2, 0.08, "#ff4fa0", "glow", s=(1, 1, 0.5))
        m.ring(0, 1.27, 0.19, 0.11, 0.02, gold, "metal", rx=90)
        for x in (1, -1):
            m.box(x * 0.33, 1.56, -0.02, 0.26, 0.14, 0.32, gold, "metal", bevel=0.05, rz=-14 * x)
            m.cyl(x * 0.2, 1.5, -0.22, 0.07, 0.36, dark, "metal", seg=12)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.tube([(x * 0.32, 1.5, 0), (x * 0.36, 1.18, 0)], 0.075, dark, "metal")
        with m.on(f"forearm_{s}"):
            m.box(x * 0.38, 1.0, 0.03, 0.22, 0.34, 0.24, dark, "metal", bevel=0.05)
            m.box(x * 0.38, 1.0, 0.16, 0.12, 0.2, 0.03, gold, "metal", bevel=0.01)
            m.ball(x * 0.38, 0.8, 0.06, 0.1, dark, "metal")
        with m.on(f"thigh_{s}"):
            m.tube([(x * 0.15, 0.9, 0), (x * 0.16, 0.54, 0.0)], 0.105, dark, "metal")
        with m.on(f"shin_{s}"):
            m.box(x * 0.16, 0.28, 0.02, 0.2, 0.42, 0.24, dark, "metal", bevel=0.05)
            m.box(x * 0.16, 0.06, 0.07, 0.22, 0.12, 0.36, gold, "metal", bevel=0.03)


def ceo2(m):
    robot(m, "#f4f0ff", "#ffc21a", "#22263e", "#ff4fa0", 1.7, "visor", "cannon")
    with m.on("head"):
        for i in range(5):
            m.cyl((i - 2) * 0.05, 1.76, 0, 0.025, 0.14 + 0.05 * (2 - abs(i - 2)), "#ffc21a", "metal", r2=0.003, seg=6)
    with m.on("chest"):
        for x in (1, -1):
            for i in range(4):
                m.slab([(0, 0), (0.5 * x, 0.2), (0.62 * x, 0.36), (0.05 * x, 0.12)], 0.04, "#ffc21a" if i % 2 else "#22263e", "metal", x=x * 0.2, y=1.3 + i * 0.07, z=-0.28 - i * 0.02, rz=(i * 14 - 24) * x)


def ceo3(m):
    from enemies import entity
    entity(m)
    with m.on("chest"):
        for i in range(12):
            a = i / 12 * math.tau
            c = ["#ff4fa0", "#ffd23a", "#54f0d8", "#ff7a2a"][i % 4]
            m.box(math.cos(a) * 0.52, 1.3 + math.sin(a) * 0.52, -0.16, 0.13, 0.13, 0.13, c, "glow" if i % 2 else "body", rx=i * 25, ry=i * 40, bevel=0.01)
        m.ball(0, 1.26, 0.13, 0.09, "#ff4fa0", "glow", s=(1, 1.2, 0.6))
    with m.on("head"):
        for x in (1, -1):
            m.ball(x * 0.055, 1.72, 0.12, 0.03, "#ffffff", "glow", s=(1.6, 0.6, 0.6))
        with m.at(0, 1.9, 0):
            m.lathe([(0.3, 0.0), (0.29, 0.02), (0.17, 0.03), (0.15, 0.16), (0.08, 0.18)], "#1a1030", seg=20)
            m.ring(0, 0.05, 0, 0.165, 0.014, "#ffd23a", "metal", seg=20)


BOSSES = {
    "boss_raja_macet": (raja_macet, "humanoid", 5.6), "boss_diskonator": (diskonator, "humanoid", 5.2), "boss_kasir": (kasir, "humanoid", 4.6), "boss_komidi": (komidi, "humanoid", 5.6),
    "boss_pocong_sultan": (pocong_sultan, "humanoid", 4.8), "boss_ondel_titan": (ondel_titan, "humanoid", 7), "boss_becek": (becek, "humanoid", 5.4), "boss_kepsek": (kepsek, "humanoid", 5),
    "boss_wayang": (wayang_boss, "humanoid", 6), "boss_begu": (begu_boss, "humanoid", 7.6), "boss_naga": (naga, "humanoid", 7), "boss_datuk": (datuk, "quad", 3.4), "boss_ombak": (ombak, "humanoid", 6.4),
    "boss_leak": (leak_boss, "humanoid", 5.6), "boss_gerbang": (gerbang, "humanoid", 7.2), "boss_mecha_orangutan": (mecha_orangutan, "humanoid", 5.6), "boss_buaya": (buaya, "quad", 3.2),
    "boss_excavator": (excavator, "humanoid", 6.8), "boss_kapten": (kapten, "humanoid", 5.4), "boss_lembah": (lembah, "humanoid", 6.6), "boss_leviathan": (leviathan, "humanoid", 7.2), "boss_akar": (akar, "humanoid", 6.8),
    "boss_titan_es": (titan_es, "humanoid", 7.2), "boss_pulau": (pulau, "humanoid", 6.8), "boss_angkot": (angkot_robot, "humanoid", 6), "boss_kontainer": (kontainer, "humanoid", 7.4), "boss_bayangan": (bayangan, "humanoid", 6.2),
    "boss_security": (security, "humanoid", 5.8), "boss_direktur": (direktur, "humanoid", 5.2), "boss_ceo_1": (ceo1, "humanoid", 6.4), "boss_ceo_2": (ceo2, "humanoid", 6.4), "boss_ceo_3": (ceo3, "humanoid", 6.4),
}
