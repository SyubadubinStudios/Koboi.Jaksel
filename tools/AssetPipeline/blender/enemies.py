"""Enemy and civilian models, one function per id."""
import math

from bodies import SIDES, arm_points, drone, golem, head, human, leg_points, limb, pistol, quad, robe, robot, roots


def thug(m):
    human(m, skin="#a8714a", top="#e8462a", bottom="#27324a", trim="#ffd23a", sleeve=0.35, bulk=1.08, belly=0.05, hairstyle="none")
    with m.on("chest"):
        m.tube([(math.sin(a) * 0.1, 1.44 - math.cos(a) * 0.075, 0.07 + max(0.0, math.cos(a)) * 0.095) for a in (math.radians(-110 + i * 22) for i in range(11))], 0.0085, "#ffd23a", "metal", seg=6)
        m.cyl(0, 1.345, 0.172, 0.027, 0.01, "#ffd23a", "metal", rx=90)
    m.folds("#1c2030", 0.004)
    for b, y0, y1 in (("chest", 1.28, 1.52), ("spine", 1.0, 1.3)):
        with m.on(b):
            for x in (1, -1):
                top = b == "chest"
                pts = [(x * 0.1, y1, 0.02), (x * 0.135, 1.42, 0.095), (x * 0.15, y0, 0.118)] if top else [(x * 0.15, y1, 0.118), (x * 0.155, 1.15, 0.12), (x * 0.15, y0, 0.12)]
                m.tube(pts, [0.03, 0.042, 0.05] if top else [0.05, 0.05, 0.046], "#1c2030")
                m.tube([(x * 0.2, y, 0.02) for y in ((1.36, 1.28) if top else (1.3, 1.15, 1.0))], [0.052, 0.058] if top else [0.058, 0.056, 0.054], "#1c2030")
            m.tube([(0, y, -0.075) for y in ((1.47, 1.38, 1.28) if top else (1.3, 1.15, 1.0))], [0.09, 0.115, 0.12] if top else [0.12, 0.115, 0.112], "#1c2030")
    with m.on("head"):
        m.ball(0, 1.72, -0.012, 0.137, "#ffd23a", s=(0.93, 0.72, 1), seg=16)
        m.tube([(-0.118, 1.695, -0.01), (-0.1, 1.69, 0.075), (-0.05, 1.684, 0.126), (0, 1.69, 0.134), (0.05, 1.684, 0.126), (0.1, 1.69, 0.075), (0.118, 1.695, -0.01)], [0.006, 0.016, 0.024, 0.01, 0.024, 0.016, 0.006], "#12141c")
        m.tube([(0.02, 1.61, 0.115), (0.09, 1.6, 0.14)], 0.008, "#f2ead8", seg=6)
    pistol(m, color="#6b7280", glow="#ff5a3a")


def clown(m):
    human(m, skin="#f4efe8", top="#ff4fa0", bottom="#2fc4b2", trim="#ffd23a", sleeve=1, bulk=1.05, belly=0.12, hands="#ffffff", shoe="#ff3b30", hairstyle="none", mouth="#e8202a")
    with m.on("head"):
        m.ball(0, 1.65, 0.135, 0.036, "#ff2b2b")
        for x in (1, -1):
            for i in range(4):
                m.ball(x * (0.125 + 0.02 * (i % 2)), 1.63 + i * 0.055, -0.03 - 0.02 * i, 0.062, "#ff7a1a" if i % 2 else "#ffb52a", noise=0.1, seg=8, rings=6)
            m.ball(x * 0.047, 1.69, 0.103, 0.035, "#2f7ad8", s=(1, 1.4, 0.3), seg=8)
        m.cyl(0.02, 1.78, -0.01, 0.06, 0.16, "#2f4bd8", r2=0.012, rz=-12, seg=12)
        m.ball(0.055, 1.94, -0.01, 0.026, "#ffd23a")
    with m.on("chest"):
        for i in range(3):
            m.ball(0, 1.14 + i * 0.11, 0.155 - i * 0.004, 0.027, "#ffd23a")
        for i in range(12):
            a = i / 12 * math.tau
            m.ball(math.cos(a) * 0.115, 1.49, math.sin(a) * 0.1, 0.045, "#ffffff" if i % 2 else "#2fc4b2", s=(1, 0.45, 1), seg=8, rings=6)


def mannequin(m):
    c = "#ece4dc"
    human(m, skin=c, top=c, bottom=c, shoe=c, sleeve=0, face=False, shoes=False, belt=False)
    with m.on("head"):
        m.cyl(0, 1.48, 0, 0.05, 0.12, c, seg=12)
        m.ball(0, 1.67, 0, 0.13, c, s=(0.85, 1.12, 0.95), seg=18)
        m.tube([(0.02, 1.78, 0.1), (0.05, 1.7, 0.115), (0.02, 1.64, 0.118), (0.06, 1.57, 0.095)], 0.006, "#ff3fa0", "glow", seg=5)
    with m.on("chest"):
        m.tube([(0.02, 1.53, 0.08), (0.2, 1.3, 0.13), (0.02, 1.0, 0.13)], 0.012, "#e8588a", seg=6)
        m.box(0, 1.25, 0.15, 0.2, 0.13, 0.012, "#ffe14a", rz=8, bevel=0.01)
        m.box(0, 1.265, 0.16, 0.13, 0.03, 0.01, "#e8202a", rz=8)
        m.box(0, 1.22, 0.16, 0.09, 0.02, 0.01, "#e8202a", rz=8)
    for s, x in SIDES:
        p = arm_points(x)
        with m.on(f"forearm_{s}"):
            m.ball(*p[3], 0.056, "#b8aca0", s=(1, 0.5, 1))
            m.tube([(x * 0.31, 0.88, 0.03), (x * 0.33, 0.72, 0.06)], [0.028, 0.004], c, seg=5)
        with m.on(f"shin_{s}"):
            m.ball(*leg_points(x)[3], 0.07, "#b8aca0", s=(1, 0.5, 1))
            m.box(x * 0.12, 0.05, 0.05, 0.08, 0.09, 0.2, "#e8588a", bevel=0.03)
            m.cyl(x * 0.12, 0.0, -0.05, 0.012, 0.09, "#e8588a", seg=6)


def cleaning_robot(m):
    robot(m, "#f2f5f7", "#22b8a0", glow="#54ffd8", bulk=1.12, tread=True, headkind="dome", eye=2)
    with m.on("hips"):
        for x in (1, -1):
            m.cyl(x * 0.17, 0.03, 0.42, 0.16, 0.05, "#ffd23a", seg=18)
            m.cyl(x * 0.17, 0.0, 0.42, 0.19, 0.035, "#7a8794", seg=18, r2=0.16)
    with m.on("chest"):
        m.cyl(0.0, 1.3, -0.3, 0.12, 0.34, "#3aa8ff", seg=14)
        m.box(0, 1.13, 0.15, 0.24, 0.05, 0.02, "#ffd23a")


def mascot(m):
    human(m, skin="#ffcf3a", top="#d8263c", bottom="#ffffff", trim="#ffffff", hands="#ffffff", shoe="#d8263c", bulk=1.25, belly=0.28, face=False)
    with m.on("head"):
        m.ball(0, 1.72, 0, 0.26, "#ffcf3a", s=(1.05, 0.98, 0.95), seg=22, rings=14)
        for x in (1, -1):
            m.ball(x * 0.09, 1.76, 0.205, 0.065, "#ffffff", s=(0.9, 1.2, 0.5), seg=12)
            m.ball(x * 0.085, 1.755, 0.238, 0.034, "#c81e2e", "glow", s=(1, 1.1, 0.5), seg=10)
            m.ball(x * 0.2, 1.93, -0.02, 0.085, "#ffcf3a", s=(1, 1, 0.6))
            m.ball(x * 0.2, 1.93, 0.025, 0.05, "#ff9a7a", s=(1, 1, 0.4))
            m.ball(x * 0.16, 1.67, 0.19, 0.042, "#ff7a6a", s=(1.2, 0.8, 0.4))
        m.ball(0, 1.66, 0.215, 0.1, "#5a1420", s=(1.25, 0.6, 0.45), seg=12)
        for i in range(6):
            m.cyl(-0.085 + i * 0.034, 1.7, 0.255, 0.014, 0.045, "#ffffff", r2=0.002, rx=180, seg=5)
    with m.on("chest"):
        m.box(0, 1.22, 0.24, 0.2, 0.2, 0.02, "#ffffff", bevel=0.02)
        m.box(0, 1.22, 0.253, 0.13, 0.045, 0.01, "#d8263c", rz=45)
        m.box(0, 1.22, 0.253, 0.13, 0.045, 0.01, "#d8263c", rz=-45)


def atm(m):
    with m.on("chest"):
        m.box(0, 1.0, 0, 0.72, 1.3, 0.5, "#1f5fc4", bevel=0.05)
        m.box(0, 1.55, 0.05, 0.74, 0.26, 0.5, "#ffc21a", bevel=0.04)
        m.box(0, 1.25, 0.25, 0.46, 0.3, 0.04, "#0b1a2a", bevel=0.02)
        m.box(0, 0.98, 0.29, 0.46, 0.03, 0.12, "#c4ccd4", "metal", bevel=0.01)
        for i in range(12):
            m.box(-0.12 + (i % 3) * 0.075, 1.02 - 0.001, 0.31 - (i // 3) * 0.0, 0.05, 0.02, 0.03, "#eef2f5", rx=0)
        m.box(0, 0.78, 0.25, 0.4, 0.07, 0.03, "#0b0d12")
        for i in range(8):
            m.cyl(-0.17 + i * 0.049, 0.81, 0.27, 0.018, 0.06, "#ffffff", r2=0.002, rx=180, seg=5)
            m.cyl(-0.17 + i * 0.049, 0.745, 0.27, 0.018, 0.06, "#ffffff", r2=0.002, seg=5)
        m.box(0.02, 0.6, 0.31, 0.2, 0.012, 0.3, "#5ac46a", rx=24)
        m.box(-0.04, 0.62, 0.3, 0.2, 0.012, 0.26, "#e86a5a", rx=14, ry=12)
    with m.on("head"):
        for x in (1, -1):
            m.ball(x * 0.1, 1.29, 0.275, 0.05, "#ff3b30", "glow", s=(1.2, 0.9, 0.3), seg=10)
            m.box(x * 0.1, 1.355, 0.28, 0.13, 0.02, 0.02, "#ff3b30", "glow", rz=20 * x)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.tube([(x * 0.36, 1.35, 0), (x * 0.52, 1.2, 0.05), (x * 0.48, 1.0, 0.1)], [0.05, 0.045, 0.04], "#2a2f3a", "metal")
        with m.on(f"forearm_{s}"):
            m.tube([(x * 0.48, 1.0, 0.1), (x * 0.5, 0.76, 0.16)], [0.04, 0.05], "#2a2f3a", "metal")
            m.ball(x * 0.5, 0.7, 0.18, 0.085, "#ffc21a")
        with m.on(f"shin_{s}"):
            m.box(x * 0.2, 0.17, 0.02, 0.2, 0.34, 0.36, "#17468f", bevel=0.04)


def freezer_ghost(m):
    robe(m, "#d8f4ff", "#9fd4ee", "#c4e8f8", "#e8fbff", "#3ae0ff")
    with m.on("chest"):
        for i in range(9):
            a = i / 9 * math.tau
            m.cyl(math.cos(a) * 0.15, 1.44, math.sin(a) * 0.12, 0.03, 0.18, "#eafcff", r2=0.002, rz=-55 * math.cos(a), rx=55 * math.sin(a), seg=5, smooth=False)
        m.box(0.0, 1.22, 0.145, 0.15, 0.22, 0.05, "#ff5a8a", bevel=0.03)
        m.box(0.0, 1.07, 0.145, 0.025, 0.12, 0.02, "#e8c48a")


def doll(m):
    human(m, skin="#f0d8c4", top="#c43a5a", bottom="#f4e8e0", shoe="#2a1a1a", sleeve=0.4, face=False, belt=False)
    with m.on("hips"):
        m.lathe([(0.36, 0.6), (0.3, 0.75), (0.17, 1.0)], "#c43a5a", seg=16)
        m.ring(0, 0.61, 0, 0.36, 0.03, "#fff0ea", seg=20)
    with m.on("head"):
        m.ball(0, 1.72, 0, 0.23, "#f4dcc8", s=(1, 1.02, 0.95), seg=20, rings=12)
        m.ball(0, 1.76, -0.035, 0.24, "#3a1c12", s=(1, 1, 0.98), seg=16)
        m.ball(0.085, 1.72, 0.19, 0.05, "#0c0808", s=(1, 1, 0.4))
        m.ball(0.085, 1.72, 0.212, 0.018, "#ff3b2a", "glow")
        m.cyl(-0.085, 1.72, 0.185, 0.045, 0.02, "#e8dcc0", rx=90, seg=12)
        for a in (45, 135):
            m.box(-0.085, 1.72, 0.21, 0.06, 0.008, 0.006, "#5a3a2a", rz=a)
        m.tube([(0.03, 1.86, 0.19), (0.0, 1.78, 0.222), (0.035, 1.7, 0.226), (0.0, 1.62, 0.21)], 0.005, "#6a3a2a", seg=4)
        for i in range(7):
            m.box(-0.075 + i * 0.025, 1.6, 0.198, 0.006, 0.04, 0.012, "#5a1a1a")
        for x in (1, -1):
            m.tube([(x * 0.18, 1.74, -0.04), (x * 0.3, 1.66, -0.04), (x * 0.31, 1.45, -0.02)], [0.07, 0.075, 0.02], "#3a1c12", seg=8)
            m.box(x * 0.2, 1.78, -0.02, 0.09, 0.05, 0.03, "#ffd23a", bevel=0.01)


def pocong(m, cloth="#ece6d6", dirt="#a89a7c", skin="#5a5a48", eye="#ffcf3a", tie="#8a7a5a"):
    m.folds(cloth, 0.007)
    for y in (0.13, 0.72, 1.2, 1.55):
        m.joint(0, y, 0, 0.34)
    with m.at(s=(1.2, 1, 0.95)):
        ys = [0.0, 0.06, 0.2, 0.5, 0.85, 1.15, 1.38, 1.5, 1.62, 1.74, 1.83]
        rs = [0.09, 0.15, 0.135, 0.165, 0.18, 0.2, 0.205, 0.17, 0.165, 0.13, 0.05]
        ws = [{"shin_L": .5, "shin_R": .5}] * 3 + [{"thigh_L": .5, "thigh_R": .5}, {"hips": 1}, {"spine": 1}, {"chest": 1}, {"chest": .6, "head": .4}, {"head": 1}, {"head": 1}, {"head": 1}]
        m.tube([(0, y, 0) for y in ys], rs, cloth, seg=18, bones=ws)
    for b, y, r in (("shin_L", 0.13, 0.155), ("hips", 0.72, 0.205), ("chest", 1.2, 0.236)):
        with m.on(b), m.at(s=(1.0, 1, 0.82)):
            m.ring(0, y, 0, r, 0.02, tie, seg=20, tube=6, rx=4)
    with m.on("head"):
        m.ball(0, 1.66, 0.075, 0.125, skin, s=(0.86, 1.1, 0.85), seg=16)
        for x in (1, -1):
            m.ball(x * 0.045, 1.685, 0.168, 0.032, "#14100c", s=(1.1, 1, 0.5))
            m.ball(x * 0.045, 1.683, 0.182, 0.014, eye, "glow")
        m.ball(0, 1.6, 0.165, 0.03, "#14100c", s=(1.2, 0.8, 0.5))
        m.tube([(0, 1.83, 0), (0.02, 1.92, 0), (0.06, 2.0, 0.02)], [0.05, 0.075, 0.03], cloth, seg=9)
        m.ring(0, 1.845, 0, 0.055, 0.018, tie, seg=12, tube=6)
    for i in range(9):
        with m.on("spine" if i > 3 else "hips"):
            m.box(0.19 * math.cos(i * 2.1), 0.4 + i * 0.1, 0.165 * math.sin(i * 2.1) + 0.0, 0.07, 0.1, 0.02, dirt, ry=-math.degrees(i * 2.1) + 90)


def kuntilanak(m):
    robe(m, "#f1eee6", "#cfc8ba", "#dcd8cc", "#0b0a0d", "#ff3b2a", tatters=11)


def tuyul(m):
    s = "#b8c4a0"
    human(m, skin=s, top=s, bottom="#f4f0e4", sleeve=0, shoes=False, belly=0.16, face=False, belt=False)
    with m.on("head"):
        m.ball(0, 1.76, 0, 0.26, s, s=(1, 0.98, 1), seg=20, rings=14)
        for x in (1, -1):
            m.ball(x * 0.1, 1.77, 0.2, 0.07, "#10120c", s=(1, 1.1, 0.5), seg=12)
            m.ball(x * 0.1, 1.77, 0.235, 0.028, "#ffe14a", "glow")
            m.cyl(x * 0.24, 1.76, -0.02, 0.06, 0.14, s, r2=0.006, rz=-70 * x, seg=8)
        m.ball(0, 1.64, 0.215, 0.07, "#3a1420", s=(1.5, 0.45, 0.5))
        for i in range(5):
            m.cyl(-0.06 + i * 0.03, 1.665, 0.245, 0.01, 0.03, "#ffffff", r2=0.001, rx=180, seg=5)
    with m.on("forearm_L"):
        m.ball(0.34, 0.8, 0.06, 0.12, "#8a5a2a", s=(1, 1.1, 1))
        m.cyl(0.34, 0.9, 0.06, 0.05, 0.06, "#6a421c", r2=0.08, seg=10)
        m.cyl(0.34, 0.8, 0.17, 0.045, 0.012, "#ffd23a", "metal", rx=90, seg=12)
    for sd, x in SIDES:
        with m.on(f"shin_{sd}"):
            m.ball(x * 0.12, 0.05, 0.05, 0.075, s, s=(0.8, 0.6, 1.4))


def ondel(m, face="#d8202c", dress="#1f9a5a", sash="#ffd23a", crown=("#ff4fa0", "#ffd23a", "#3ac4ff", "#7ae04a"), eye="#ffffff", glow="#ffb52a"):
    with m.at(s=(1.1, 1, 0.95)):
        m.tube([(0, y, 0) for y in (0.12, 0.35, 0.65, 0.95, 1.15, 1.32, 1.45, 1.5)], [0.36, 0.35, 0.31, 0.27, 0.27, 0.27, 0.2, 0.08], dress, seg=20,
               bones=[{"shin_L": .5, "shin_R": .5}, {"thigh_L": .5, "thigh_R": .5}, {"hips": 1}, {"hips": 1}, {"spine": 1}, {"chest": 1}, {"chest": 1}, {"chest": 1}])
        # The bands follow the same bones as the cloth below them, or the skirt would poke through when it moves.
        for y, r, size, c, hips, shin in ((0.36, 0.352, 0.02, "#ffd23a", 0.2, 0.08), (0.43, 0.343, 0.02, "#d8202c", 0.38, 0.02), (0.5, 0.334, 0.02, "#ffd23a", 0.48, 0), (0.95, 0.276, 0.03, sash, 1, 0)):
            legs = (1 - hips - shin) / 2
            bones = {b: w for b, w in (("hips", hips), ("thigh_L", legs), ("thigh_R", legs), ("shin_L", shin / 2), ("shin_R", shin / 2)) if w > 0}
            m.tube([(math.cos(a) * r, y, math.sin(a) * r) for a in (n / 28 * math.tau for n in range(28))], size, c, closed=True, bones=[bones] * 28)
    with m.on("chest"):
        for _, x in SIDES:
            m.tube([(x * 0.04, 1.47, 0), (x * 0.18, 1.46, 0), (x * 0.29, 1.43, 0)], [0.08, 0.1, 0.105], dress)
        m.tube([(-0.2, 1.46, 0.1), (0.0, 1.2, 0.28), (0.26, 0.98, 0.2)], [0.05, 0.055, 0.05], sash, seg=8)
        for i in range(3):
            m.cyl(0, 1.38 - i * 0.075, 0.25, 0.05 - i * 0.006, 0.018, "#ffd23a", "metal", rx=80, seg=6)
    with m.on("head"):
        m.ball(0, 1.68, 0.02, 0.2, face, s=(1, 1.05, 0.72), seg=20, rings=14)
        m.ball(0, 1.68, -0.05, 0.2, "#161012", s=(1, 1.05, 0.7), seg=16)
        for x in (1, -1):
            m.ball(x * 0.075, 1.72, 0.145, 0.045, eye, s=(1.25, 0.9, 0.5), seg=12)
            m.ball(x * 0.072, 1.718, 0.166, 0.02, glow, "glow", s=(1, 1, 0.5))
            m.tube([(x * 0.02, 1.775, 0.155), (x * 0.08, 1.81, 0.14), (x * 0.15, 1.775, 0.1)], [0.01, 0.016, 0.004], "#120c0c", seg=6)
            m.ball(x * 0.21, 1.66, 0.0, 0.045, "#ffd23a", "metal", s=(0.5, 1.3, 1))
            m.cyl(x * 0.028, 1.565, 0.16, 0.013, 0.05, "#ffffff", r2=0.002, rx=180, seg=5)
        m.ball(0, 1.66, 0.17, 0.034, face, s=(0.9, 1.3, 1))
        m.ball(0, 1.585, 0.15, 0.065, "#4a0a10", s=(1.3, 0.55, 0.5))
        m.tube([(-0.09, 1.625, 0.15), (0, 1.615, 0.175), (0.09, 1.625, 0.15)], [0.008, 0.02, 0.008], "#120c0c", seg=6)
        m.ring(0, 1.82, 0.01, 0.155, 0.032, "#ffd23a", "metal", seg=20)
        for i in range(17):
            a = math.radians(-80 + i * 10)
            l = 0.36 + 0.05 * (i % 2)
            c = crown[i % 4]
            dx, dy = math.sin(a), math.cos(a)
            z = -0.05 if i % 2 else 0.02
            m.tube([(dx * 0.1, 1.84 + dy * 0.05, z), (dx * l * 0.7, 1.84 + dy * l * 0.7, z), (dx * l, 1.84 + dy * l, z + 0.02)], [0.007, 0.007, 0.004], "#e8e0c4", seg=4)
            m.ball(dx * l, 1.84 + dy * l, z + 0.02, 0.034, c, seg=7, rings=5)
            m.ball(dx * l * 0.72, 1.84 + dy * l * 0.72, z + 0.02, 0.026, crown[(i + 2) % 4], seg=7, rings=5)
    for s, x in SIDES:
        p = arm_points(x, 1.45)
        limb(m, p, [0.1, 0.09, 0.085, 0.085, 0.08, 0.07], dress, f"upperarm_{s}", f"forearm_{s}", seg=10)
        with m.on(f"forearm_{s}"):
            m.ball(p[5][0], p[5][1] - 0.04, 0.03, 0.085, face, s=(0.8, 1.1, 0.9))
            m.ring(p[5][0], p[5][1] + 0.05, 0.02, 0.078, 0.018, "#ffd23a", "metal", seg=14)


def mask(m, face="#f2ead8", accent="#d8202c", glow="#ffb52a", hair="#1a1012"):
    with m.on("head"):
        m.ball(0, 1.3, 0, 0.34, face, s=(0.85, 1.1, 0.42), seg=20, rings=14)
        for x in (1, -1):
            m.ball(x * 0.12, 1.37, 0.125, 0.07, "#120a0a", s=(1.2, 0.75, 0.35), seg=12)
            m.ball(x * 0.12, 1.37, 0.15, 0.03, glow, "glow", s=(1.2, 0.8, 0.5))
            m.tube([(x * 0.03, 1.45, 0.145), (x * 0.14, 1.52, 0.115), (x * 0.25, 1.46, 0.05)], [0.014, 0.026, 0.006], hair, seg=6)
            m.ball(x * 0.17, 1.22, 0.1, 0.055, accent, s=(1, 1, 0.4))
            m.cyl(x * 0.07, 1.14, 0.13, 0.022, 0.11, "#fffbe8", r2=0.002, rx=172, seg=6)
        m.ball(0, 1.3, 0.155, 0.055, accent, s=(0.9, 1.3, 0.9))
        m.ball(0, 1.14, 0.115, 0.1, "#4a0a10", s=(1.4, 0.55, 0.4))
        for i in range(9):
            a = math.radians(-64 + i * 16)
            m.tube([(math.sin(a) * 0.22, 1.3 + math.cos(a) * 0.3, -0.03), (math.sin(a) * 0.34, 1.32 + math.cos(a) * 0.44, -0.06), (math.sin(a) * 0.4, 1.3 + math.cos(a) * 0.56, 0.0)], [0.045, 0.035, 0.004], "#ffd23a" if i % 2 else accent, seg=6)
    with m.on("chest"):
        for i in range(7):
            m.tube([(-0.2 + i * 0.066, 1.1, -0.05), (-0.24 + i * 0.08, 0.85, -0.1), (-0.2 + i * 0.066, 0.6 - (i % 2) * 0.1, -0.04)], [0.035, 0.03, 0.003], accent if i % 2 else hair, seg=5)


def mud(m, c="#5a4634", d="#3a2c20", glow="#d8ff5a"):
    with m.on("hips"):
        m.lathe([(0.52, 0), (0.42, 0.1), (0.33, 0.35), (0.3, 0.7)], d, seg=18)
    m.tube([(0, 0.55, 0), (0, 0.8, 0), (0, 1.1, 0), (0, 1.4, 0)], [0.27, 0.23, 0.21, 0.2], d, bones=[{"hips": 1}, {"hips": 1}, {"spine": 1}, {"chest": 1}])
    for i in range(16):
        b = ["hips", "spine", "chest"][i % 3]
        y = {"hips": 0.6, "spine": 1.05, "chest": 1.35}[b]
        with m.on(b):
            a = i * 2.4
            m.ball(math.cos(a) * 0.17, y + 0.1 * math.sin(i), math.sin(a) * 0.14, 0.19, c if i % 2 else d, noise=0.05, seg=10, rings=8)
    with m.on("head"):
        m.ball(0, 1.62, 0.04, 0.2, c, s=(1.1, 0.9, 1), noise=0.04)
        for x in (1, -1):
            m.ball(x * 0.075, 1.66, 0.2, 0.034, glow, "glow", s=(1.2, 1, 0.6))
        m.ball(0, 1.54, 0.2, 0.08, "#17100a", s=(1.5, 0.8, 0.5))
        m.box(0.1, 1.78, 0.02, 0.2, 0.05, 0.1, "#3a8ad8", ry=30, rz=10, bevel=0.02)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.tube([(x * 0.2, 1.42, 0), (x * 0.36, 1.2, 0.02), (x * 0.38, 1.05, 0.05)], [0.13, 0.11, 0.1], c)
        with m.on(f"forearm_{s}"):
            m.tube([(x * 0.38, 1.1, 0.05), (x * 0.4, 0.86, 0.08), (x * 0.38, 0.66, 0.1)], [0.1, 0.15, 0.05], d)
            for i in range(3):
                m.tube([(x * 0.38 + (i - 1) * 0.06, 0.74, 0.1), (x * 0.38 + (i - 1) * 0.07, 0.5 - i * 0.03, 0.1)], [0.04, 0.004], c, seg=6)


def rat(m):
    quad(m, "#6a5a50", "#e8a8a0", "#8a786a", stripes=None, slim=1.05, tail=False, headshape="none")
    with m.on("tail"):
        m.tube([(0, 0.62, -0.6), (0.05, 0.5, -0.9), (-0.05, 0.5, -1.2), (0.06, 0.6, -1.5)], [0.05, 0.035, 0.025, 0.006], "#e8a8a0", seg=7)
    with m.on("head"):
        m.tube([(0, 0.84, 0.5), (0, 0.86, 0.68), (0, 0.8, 0.88), (0, 0.76, 1.02)], [0.16, 0.18, 0.11, 0.04], "#6a5a50", seg=12)
        m.ball(0, 0.765, 1.03, 0.038, "#ff9a9a")
        for x in (1, -1):
            m.ball(x * 0.09, 0.9, 0.8, 0.036, "#a6ff3a", "glow")
            m.ball(x * 0.17, 1.02, 0.6, 0.11, "#e8a8a0", s=(1, 1, 0.3))
            m.box(x * 0.02, 0.7, 0.98, 0.025, 0.09, 0.02, "#fff6d8")
    with m.on("chest"):
        for i in range(6):
            m.cyl(0, 0.88, 0.3 - i * 0.12, 0.04, 0.15, "#a6ff3a" if i % 2 else "#4a3c34", "glow" if i % 2 else "body", r2=0.002, rx=-20, seg=6)


def shadow(m):
    robe(m, "#1d1a30", "#120f20", "#2a2544", "#0a0812", "#9a7aff", tatters=13)
    with m.on("chest"):
        m.box(0, 1.24, 0.13, 0.05, 0.26, 0.02, "#6a5ac4", "glow", taper=0.4, rx=4)


def book(m):
    with m.on("chest"):
        m.box(0, 1.3, -0.04, 0.09, 0.62, 0.1, "#7a1f2a", bevel=0.02)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.box(x * 0.24, 1.3, 0.0, 0.46, 0.64, 0.045, "#a8283a", ry=-14 * x, bevel=0.015)
            for i in range(4):
                m.box(x * 0.22, 1.3, 0.035 + i * 0.016, 0.42 - i * 0.02, 0.58, 0.01, "#f4ead0", ry=(-14 - i * 4) * x)
            for i in range(6):
                m.box(x * 0.22, 1.5 - i * 0.07, 0.105, 0.28, 0.014, 0.004, "#5a4a3a", ry=-28 * x)
    with m.on("head"):
        for x in (1, -1):
            m.ball(x * 0.13, 1.4, 0.12, 0.06, "#ffffff", s=(1, 1.1, 0.6))
            m.ball(x * 0.125, 1.4, 0.155, 0.028, "#ff3b2a", "glow")
        for i in range(8):
            m.cyl(-0.16 + i * 0.046, 1.2, 0.12, 0.018, 0.07, "#fffdf0", r2=0.002, rx=180, seg=5)
            m.cyl(-0.16 + i * 0.046, 1.06, 0.12, 0.018, 0.06, "#fffdf0", r2=0.002, seg=5)
        m.tube([(0, 1.12, 0.1), (0.02, 1.0, 0.22), (0.05, 0.86, 0.26)], [0.06, 0.05, 0.01], "#e84a5a")


WAYANG_BODY = [(-0.16, 0.02), (-0.05, 0.06), (0.0, 0.45), (0.05, 0.06), (0.2, 0.02), (0.14, 0.5), (0.2, 0.86), (0.12, 1.05), (0.2, 1.3), (0.24, 1.46), (0.08, 1.5), (-0.08, 1.5), (-0.24, 1.46), (-0.18, 1.3), (-0.1, 1.05), (-0.2, 0.86), (-0.14, 0.5)]


def wayang(m, base="#2a1a14", gold="#e8b23a", red="#c4303a", glow="#ffb52a"):
    with m.on("spine"):
        m.slab(WAYANG_BODY, 0.035, base)
        m.slab([(x * 0.84, 0.1 + y * 0.9) for x, y in WAYANG_BODY], 0.05, gold)
        m.slab([(x * 0.7, 0.18 + y * 0.82) for x, y in WAYANG_BODY], 0.062, red)
        for i in range(9):
            m.ball(0, 0.62 + i * 0.09, 0.034, 0.022, gold if i % 2 else glow, "body" if i % 2 else "glow", s=(1.4, 0.7, 0.4), seg=8, rings=5)
    with m.on("head"):
        prof = [(-0.06, 1.48), (0.05, 1.48), (0.1, 1.56), (0.2, 1.6), (0.3, 1.63), (0.16, 1.68), (0.14, 1.76), (0.05, 1.86), (0.1, 2.0), (0.02, 2.12), (-0.08, 1.98), (-0.2, 2.02), (-0.3, 1.9), (-0.22, 1.76), (-0.26, 1.62), (-0.12, 1.58)]
        m.slab(prof, 0.035, base)
        m.slab([(x * 0.86, 1.72 + (y - 1.72) * 0.86) for x, y in prof], 0.05, gold)
        m.ball(0.1, 1.7, 0.03, 0.024, glow, "glow", s=(1.6, 0.6, 0.5))
        for i in range(5):
            m.ball(-0.2 + i * 0.05, 1.84 + i * 0.035, 0.028, 0.02, red, seg=7, rings=5)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.slab([(x * 0.2, 1.46), (x * 0.26, 1.42), (x * 0.32, 1.16), (x * 0.26, 1.14)], 0.03, gold)
        with m.on(f"forearm_{s}"):
            m.slab([(x * 0.26, 1.18), (x * 0.33, 1.18), (x * 0.36, 0.9), (x * 0.44, 0.76), (x * 0.33, 0.8), (x * 0.3, 0.9)], 0.03, gold)
            m.tube([(x * 0.33, 0.9, 0), (x * 0.36, 0.2, 0.02)], 0.009, "#e8d8b0", seg=5)


KERIS = [(0.0, 0.0), (0.05, 0.02), (0.02, 0.14), (0.07, 0.26), (0.015, 0.4), (0.06, 0.54), (0.01, 0.68), (0.045, 0.8), (0.0, 1.0), (-0.03, 0.8), (-0.06, 0.66), (-0.02, 0.54), (-0.07, 0.4), (-0.02, 0.27), (-0.07, 0.14), (-0.03, 0.03)]


def keris(m):
    with m.on("chest"):
        with m.at(0, 1.45, 0, rz=180, s=1.15):
            m.slab(KERIS, 0.03, "#c4ccd8", "metal")
            m.slab([(x * 0.4, 0.06 + y * 0.86) for x, y in KERIS], 0.042, "#7affd8", "glow")
        m.slab([(-0.2, 1.42), (0.22, 1.46), (0.16, 1.55), (-0.1, 1.55)], 0.07, "#8a4a1c")
        m.tube([(0, 1.54, 0), (0.02, 1.66, 0.01), (0.07, 1.76, 0.03), (0.05, 1.84, 0.05)], [0.045, 0.04, 0.045, 0.02], "#6a3414")
        m.ring(0, 1.56, 0, 0.05, 0.014, "#ffd23a", "metal")
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            for i in range(3):
                m.tube([(x * 0.05, 1.4 - i * 0.05, -0.03), (x * 0.3, 1.5 - i * 0.12, -0.12), (x * 0.52, 1.36 - i * 0.18, -0.2)], [0.03, 0.025, 0.002], "#7affd8", "glow", seg=5)


def begu(m, skin="#4a4e42", rag="#2a2c26", eye="#ffe14a"):
    human(m, skin=skin, top=rag, bottom=rag, sleeve=0.2, bulk=0.72, face=False, shoes=False, belt=False)
    with m.on("head"):
        m.tube([(0, 1.46, 0), (0, 1.55, 0.02), (0, 1.62, 0.03)], [0.045, 0.036, 0.04], skin)
        m.ball(0, 1.7, 0.03, 0.105, skin, s=(0.82, 1.3, 0.95), seg=16)
        for x in (1, -1):
            m.ball(x * 0.038, 1.735, 0.112, 0.024, "#0c0c08", s=(1, 1.3, 0.5))
            m.ball(x * 0.038, 1.735, 0.124, 0.01, eye, "glow")
        m.ball(0, 1.62, 0.1, 0.034, "#0c0c08", s=(0.9, 1.7, 0.6))
        for i in range(7):
            m.tube([(-0.075 + i * 0.025, 1.81, -0.02), (-0.1 + i * 0.033, 1.6, -0.09), (-0.09 + i * 0.03, 1.3, -0.1)], [0.026, 0.024, 0.003], "#10100e", seg=5)
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            for i in range(4):
                m.tube([(x * 0.25 + (i - 1.5) * 0.02, 0.88, 0.03), (x * 0.26 + (i - 1.5) * 0.045, 0.68, 0.05), (x * 0.26 + (i - 1.5) * 0.05, 0.5, 0.09)], [0.015, 0.012, 0.002], skin, seg=5)
        with m.on(f"shin_{s}"):
            m.box(x * 0.09, 0.03, 0.06, 0.07, 0.05, 0.22, skin, bevel=0.02)
    with m.on("chest"):
        for i in range(4):
            m.tube([(-0.12, 1.22 + i * 0.06, 0.085), (0, 1.2 + i * 0.06, 0.125), (0.12, 1.22 + i * 0.06, 0.085)], 0.009, "#6a6e5c", seg=5)


def forest_spirit(m):
    robe(m, "#4f7a44", "#33542e", "#a8c48a", "#2f4a26", "#d8ff5a", tatters=12)
    with m.on("head"):
        for x in (1, -1):
            m.tube([(x * 0.07, 1.78, 0), (x * 0.18, 1.95, -0.02), (x * 0.16, 2.1, 0.02), (x * 0.26, 2.22, 0.04)], [0.026, 0.02, 0.014, 0.003], "#8a6a42", seg=6)
            m.tube([(x * 0.17, 1.99, -0.01), (x * 0.3, 2.04, 0.03)], [0.014, 0.002], "#8a6a42", seg=5)
    with m.on("chest"):
        for i in range(12):
            a = i / 12 * math.tau
            m.box(math.cos(a) * 0.17, 1.46, math.sin(a) * 0.13, 0.1, 0.012, 0.17, "#7ab84a" if i % 2 else "#4f8a34", ry=-math.degrees(a) + 90, rx=38, bevel=0.004)


def water_spirit(m, c="#3a9ac4", d="#1f6a94", g="#a8f4ff"):
    with m.at(s=(1.1, 1, 0.95)):
        m.tube([(0.0, 0.0, 0), (0.1, 0.18, 0.04), (-0.08, 0.42, -0.03), (0.05, 0.7, 0.02), (0, 0.98, 0), (0, 1.2, 0), (0, 1.38, 0), (0, 1.5, 0)], [0.34, 0.27, 0.22, 0.17, 0.14, 0.15, 0.18, 0.07], c, seg=16,
               bones=[{"shin_L": 1}, {"shin_L": 1}, {"thigh_R": 1}, {"hips": 1}, {"hips": 1}, {"spine": 1}, {"chest": 1}, {"chest": 1}])
    with m.on("hips"):
        for i in range(4):
            m.ring(0, 0.12 + i * 0.2, 0, 0.36 - i * 0.05, 0.018, g, "glow", seg=20, tube=5, rx=8 * (-1) ** i, arc=0.7, ry=i * 80)
    with m.on("head"):
        m.ball(0, 1.66, 0.01, 0.14, c, s=(0.92, 1.1, 1), seg=16)
        for i in range(9):
            a = math.radians(-60 + i * 15)
            m.tube([(math.sin(a) * 0.1, 1.7 + math.cos(a) * 0.08, -0.02), (math.sin(a) * 0.2, 1.74 + math.cos(a) * 0.2, -0.1), (math.sin(a) * 0.3, 1.62 + math.cos(a) * 0.22, -0.18)], [0.04, 0.035, 0.003], d if i % 2 else c, seg=6)
        for x in (1, -1):
            m.ball(x * 0.05, 1.68, 0.13, 0.026, g, "glow", s=(1.3, 0.8, 0.6))
    for s, x in SIDES:
        p = arm_points(x)
        limb(m, p + [(x * 0.34, 0.72, 0.06)], [0.07, 0.055, 0.05, 0.055, 0.07, 0.09, 0.02], c, f"upperarm_{s}", f"forearm_{s}")


def fog(m):
    r = m.rng
    for i in range(26):
        b = ["hips", "spine", "chest", "head", "shin_L", "shin_R"][i % 6]
        y = {"hips": 0.85, "spine": 1.1, "chest": 1.35, "head": 1.6, "shin_L": 0.4, "shin_R": 0.55}[b]
        with m.on(b):
            m.ball(r.uniform(-0.2, 0.2), y + r.uniform(-0.1, 0.1), r.uniform(-0.14, 0.12), r.uniform(0.13, 0.24), ["#dfe8e4", "#c4d4d0", "#a8bcb8"][i % 3], noise=0.03, seg=10, rings=8)
    with m.on("head"):
        for x in (1, -1):
            m.ball(x * 0.08, 1.62, 0.24, 0.05, "#1a2a2c", s=(1, 1.4, 0.5))
            m.ball(x * 0.08, 1.62, 0.262, 0.018, "#8affe0", "glow")
        m.ball(0, 1.47, 0.24, 0.06, "#1a2a2c", s=(0.9, 1.5, 0.5))
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            m.tube([(x * 0.22, 1.36, 0), (x * 0.36, 1.1, 0.05), (x * 0.36, 0.8, 0.12)], [0.12, 0.09, 0.01], "#c4d4d0")


def root(m):
    roots(m)


def tiger(m):
    quad(m, "#ff9a3a", "#2a1a1a", "#fff0d8", "#7affd8", stripes="#1a1420")


def pirate(m, coat="#1f4a5a", skin="#8fc4b0", glow="#54ffd8"):
    human(m, skin=skin, top=coat, bottom="#4a3a34", shoe="#1c1410", trim="#ffd23a", glow_eyes=glow, hairstyle="none", bulk=1.04)
    with m.on("head"):
        m.lathe([(0.128, 1.735), (0.125, 1.8), (0.1, 1.86), (0.04, 1.885), (0.0, 1.888)], "#1a1418")
        rim = []
        for i in range(36):
            a = i / 36 * math.tau
            c = math.cos(3 * (a - math.pi / 2))
            rim.append((math.cos(a) * (0.182 + 0.05 * c), 1.79 - 0.035 * c, math.sin(a) * (0.182 + 0.05 * c)))
        m.tube(rim, 0.012, "#d8a83a", closed=True, seg=6)
        for k in range(1, 4):
            t = k / 4
            m.tube([(x * (1 - t) + x / math.hypot(x, z) * 0.13 * t, y * (1 - t) + 1.745 * t, z * (1 - t) + z / math.hypot(x, z) * 0.13 * t) for x, y, z in rim], 0.0165, "#1a1418", closed=True, seg=6)
        m.ball(0, 1.82, 0.142, 0.03, "#f4f0e0", s=(1, 1, 0.6))
        for x in (1, -1):
            m.ball(x * 0.011, 1.823, 0.158, 0.007, "#1a1418")
            m.tube([(-0.05 * x, 1.775, 0.14), (0.05 * x, 1.805, 0.146)], 0.006, "#f4f0e0", seg=6)
        for i in range(7):
            m.tube([(-0.075 + i * 0.025, 1.6, 0.1), (-0.09 + i * 0.03, 1.48, 0.15), (-0.06 + i * 0.02, 1.38, 0.14)], [0.022, 0.018, 0.003], "#3a5a54", seg=5)
    with m.on("hips"):
        m.lathe([(0.27, 0.62), (0.22, 0.8), (0.18, 0.98)], coat, seg=16, squash=0.8)
        m.box(0, 1.0, 0.13, 0.2, 0.06, 0.03, "#d8202c", bevel=0.01)
    pistol(m, color="#8a6a3a", glow=glow, s=1.15, long=0.06)


def sand(m):
    golem(m, "#dcb070", "#b8864a", "#54e0ff", 0.05)
    with m.on("head"):
        m.cyl(0, 1.78, 0, 0.07, 0.12, "#e8c488", r2=0.1, seg=10)
        m.cyl(0.02, 1.86, 0, 0.008, 0.26, "#d8202c", seg=6)
        m.cyl(0.02, 2.1, 0, 0.17, 0.06, "#ff4fa0", r2=0.005, seg=10)
    with m.on("chest"):
        for i in range(4):
            m.ball(-0.2 + i * 0.14, 1.5 + 0.04 * (i % 2), 0.17, 0.045, "#fff0e0", s=(1, 0.8, 0.5), seg=8)


def leak(m):
    with m.on("head"):
        head(m, "#c48a5a", "#f4f4ec", y=1.3, r=0.26, glow_eyes="#ffe14a", mouth="#5a0a10", hairstyle="none")
        for x in (1, -1):
            m.ball(x * 0.093, 1.336, 0.2, 0.062, "#ffffff", s=(1, 1, 0.6))
            m.ball(x * 0.093, 1.336, 0.236, 0.026, "#ff2b1a", "glow")
            m.tube([(x * 0.06, 1.13, 0.2), (x * 0.1, 1.05, 0.26), (x * 0.09, 1.2, 0.3)], [0.022, 0.018, 0.002], "#fffbe0", seg=6)
        m.tube([(0, 1.12, 0.2), (0.02, 0.95, 0.32), (-0.03, 0.72, 0.32), (0.04, 0.52, 0.26)], [0.06, 0.055, 0.04, 0.006], "#ff4a3a", seg=9)
        for i in range(15):
            a = math.radians(-105 + i * 15)
            m.tube([(math.sin(a) * 0.2, 1.36 + math.cos(a) * 0.2, -0.04), (math.sin(a) * 0.36, 1.36 + math.cos(a) * 0.36, -0.1), (math.sin(a) * 0.44, 1.2 + math.cos(a) * 0.42, -0.12)], [0.06, 0.045, 0.004], "#f4f4ec" if i % 3 else "#ff8a2a", "body" if i % 3 else "glow", seg=6)
        m.ring(0, 1.5, 0.02, 0.21, 0.025, "#ffd23a", "metal", rx=-14)
    with m.on("chest"):
        for i in range(8):
            a = i / 8 * math.tau
            m.tube([(math.cos(a) * 0.09, 1.06, math.sin(a) * 0.09), (math.cos(a) * 0.15, 0.84, math.sin(a) * 0.15), (math.cos(a + 0.4) * 0.05, 0.5 + 0.06 * (i % 2), math.sin(a + 0.4) * 0.05)], [0.06, 0.055, 0.003], "#ff7a1a" if i % 2 else "#ffcf3a", "glow", seg=6)


def fire_spirit(m, a="#ff5a1a", b="#ffc23a", core="#5a1a10"):
    robe(m, core, "#3a100a", core, core, "#fff0a0", headless=True)
    for i in range(20):
        bone = ["hips", "spine", "chest", "head"][i % 4]
        y = {"hips": 0.6, "spine": 0.95, "chest": 1.25, "head": 1.55}[bone]
        with m.on(bone):
            t = i * 2.399
            r = 0.17
            m.tube([(math.cos(t) * r, y, math.sin(t) * r * 0.8), (math.cos(t + 0.3) * r * 1.35, y + 0.2, math.sin(t + 0.3) * r), (math.cos(t + 0.7) * r * 0.9, y + 0.42, math.sin(t + 0.7) * r * 0.6)], [0.07, 0.055, 0.003], a if i % 2 else b, "glow", seg=6)
    with m.on("head"):
        m.ball(0, 1.62, 0.02, 0.14, core, s=(0.9, 1.1, 0.95))
        for x in (1, -1):
            m.ball(x * 0.055, 1.645, 0.13, 0.03, "#fff6c0", "glow", s=(1.4, 0.7, 0.5))
        m.ball(0, 1.56, 0.13, 0.04, "#fff6c0", "glow", s=(1.4, 0.6, 0.4))


def golem_stone(m):
    golem(m, "#8a8474", "#565044", "#ffb54a")
    with m.on("chest"):
        for x in (1, -1):
            m.box(x * 0.3, 1.62, -0.02, 0.2, 0.09, 0.2, "#6a6454", rz=-18 * x, bevel=0.03)
            m.ball(x * 0.22, 1.63, 0.08, 0.05, "#5a8a3a", s=(1.6, 0.5, 1.2))


def entity(m):
    robe(m, "#3a1f7a", "#241250", "#54f0d8", "#1a0c3c", "#ffffff", tatters=14, headless=True)
    with m.on("head"):
        m.rockball(0, 1.7, 0, 0.15, "#54f0d8", (0.8, 1.35, 0.8), 0.0, 1, "glow")
        for i in range(3):
            m.ring(0, 1.7, 0, 0.23 + i * 0.05, 0.011, "#ff4fa0" if i % 2 else "#e8dcff", "metal", rx=30 + i * 50, rz=i * 40, seg=24, tube=5)
    with m.on("chest"):
        for i in range(8):
            a = i / 8 * math.tau
            m.rockball(math.cos(a) * 0.36, 1.25 + 0.14 * math.sin(a * 2), math.sin(a) * 0.3, 0.05, "#9a7aff", (0.7, 1.6, 0.7), 0.1, 1)


def poacher_drone(m):
    drone(m, "#5a6a3a", "#1f2418", "#ff5a2a", "#ffb52a")
    with m.on("chest"):
        m.box(0, 1.2, -0.05, 0.3, 0.14, 0.24, "#3a4426", bevel=0.03)
        m.ring(0, 1.1, 0.05, 0.1, 0.012, "#c4ccd4", "metal", rx=90)


def croc(m, main="#6a7a5a", plate="#9aa88a", glow="#ffb52a", metal="#3a4238"):
    with m.at(s=(1.35, 0.8, 1)):
        quad(m, main, metal, "#c4c8a0", glow, tail=False, headshape="none")
    with m.on("chest"):
        for i in range(5):
            m.box(0, 0.76, 0.42 - i * 0.12, 0.42, 0.08, 0.1, plate, "metal", bevel=0.02)
            for x in (1, -1):
                m.cyl(x * 0.12, 0.78, 0.42 - i * 0.12, 0.04, 0.12, metal, "metal", r2=0.004, seg=5, smooth=False)
    with m.on("hips"):
        for i in range(4):
            m.box(0, 0.75, -0.2 - i * 0.13, 0.38 - i * 0.03, 0.08, 0.11, plate, "metal", bevel=0.02)
    with m.on("tail"):
        m.tube([(0, 0.55, -0.6), (0, 0.5, -0.95), (0, 0.46, -1.3), (0, 0.44, -1.7)], [0.19, 0.14, 0.09, 0.02], main, seg=10)
        for i in range(7):
            m.cyl(0, 0.66 - i * 0.03, -0.66 - i * 0.14, 0.045, 0.14, plate, "metal", r2=0.004, seg=5)
    with m.on("head"):
        m.box(0, 0.68, 0.98, 0.34, 0.13, 0.82, main, bevel=0.05, rx=-3)
        m.box(0, 0.75, 0.96, 0.24, 0.05, 0.66, plate, "metal", bevel=0.02, rx=-3)
        m.box(0, 0.49, 0.94, 0.3, 0.08, 0.76, metal, "metal", bevel=0.03, rx=7)
        for x in (1, -1):
            m.ball(x * 0.13, 0.8, 0.68, 0.07, plate, "metal")
            m.ball(x * 0.155, 0.815, 0.725, 0.036, glow, "glow")
            for i in range(8):
                m.cyl(x * 0.14, 0.62, 0.7 + i * 0.09, 0.022, 0.08, "#f4f0e0", r2=0.002, rx=180, seg=5)
                m.cyl(x * 0.125, 0.52, 0.72 + i * 0.085, 0.02, 0.07, "#f4f0e0", r2=0.002, seg=5)


def swamp(m):
    mud(m, "#4a5a34", "#2f3a24", "#ffcf3a")
    with m.on("head"):
        for i in range(9):
            m.tube([(-0.12 + i * 0.03, 1.76, 0.0), (-0.17 + i * 0.043, 1.6, 0.1 - abs(i - 4) * 0.03), (-0.17 + i * 0.043, 1.34, 0.12)], [0.03, 0.028, 0.004], "#6a8a3a", seg=5)
    with m.on("chest"):
        for i in range(5):
            m.tube([(-0.22 + i * 0.11, 1.5, 0.06), (-0.24 + i * 0.12, 1.25, 0.26), (-0.2 + i * 0.1, 0.95, 0.24)], [0.03, 0.028, 0.004], "#7a9a44", seg=5)


def mining_robot(m):
    robot(m, "#ffb52a", "#2b3038", glow="#fff0a0", bulk=1.3, headkind="cube", hands="claw", tread=True)
    with m.on("head"):
        m.ball(0, 1.76, 0.0, 0.15, "#ffd23a", s=(1, 0.6, 1))
        m.cyl(0, 1.79, 0.1, 0.045, 0.05, "#fff6d0", "glow", rx=80, seg=12)


def drill(m):
    robot(m, "#c4503a", "#ffb52a", glow="#ffe14a", bulk=1.15, headkind="cube", hands="drill")


def port_robot(m):
    robot(m, "#2f6aa8", "#ff7a2a", glow="#ffe14a", bulk=1.2, headkind="cube")
    with m.on("chest"):
        for i in range(5):
            m.box(-0.18 + i * 0.09, 1.2, 0.15, 0.045, 0.06, 0.02, "#ffd23a" if i % 2 else "#1c1e24", rz=20)
    pistol(m, color="#4a525c", glow="#ffe14a", s=1.4, long=0.08)


def wood_statue(m, c="#8a5a30", d="#5a3a1e", paint="#d8303a"):
    human(m, skin=c, top=c, bottom=d, sleeve=0, face=False, shoes=False, bulk=1.05, belt=False)
    with m.on("head"):
        m.box(0, 1.66, 0, 0.22, 0.32, 0.22, c, bevel=0.05, taper=0.9)
        for x in (1, -1):
            m.ball(x * 0.055, 1.7, 0.11, 0.036, "#f4ead0", s=(1.2, 0.9, 0.5))
            m.ball(x * 0.055, 1.7, 0.126, 0.015, "#ffb52a", "glow")
        m.box(0, 1.65, 0.12, 0.04, 0.12, 0.05, d, bevel=0.012)
        m.box(0, 1.56, 0.112, 0.12, 0.025, 0.02, "#2a1408")
        m.lathe([(0.15, 1.8), (0.13, 1.88), (0.07, 1.93)], paint, seg=12)
        m.slab([(-0.26, 1.95), (-0.12, 1.86), (0.12, 1.86), (0.26, 1.95), (0.2, 1.99), (0, 1.92), (-0.2, 1.99)], 0.05, "#f0e6c8")
    with m.on("chest"):
        for i in range(4):
            m.box(0, 1.1 + i * 0.09, 0.145, 0.24, 0.028, 0.02, paint if i % 2 else "#f0e6c8", bevel=0.005)
        m.box(0, 1.4, -0.0, 0.5, 0.1, 0.26, "#1c1410", bevel=0.03)
    for s, x in SIDES:
        with m.on(f"shin_{s}"):
            m.box(x * 0.12, 0.05, 0.04, 0.13, 0.1, 0.24, d, bevel=0.02)
        with m.on(f"forearm_{s}"):
            m.ring(x * 0.29, 1.04, 0.01, 0.052, 0.014, paint)


def sea_drone(m):
    drone(m, "#1f8ab4", "#123a4a", "#7affe8", "#ffcf3a", guns=False)
    with m.on("chest"):
        m.cyl(0, 1.28, -0.5, 0.1, 0.4, "#ffcf3a", rx=90, seg=14)
        m.slab([(-0.04, 1.4), (0.04, 1.4), (0.02, 1.68), (-0.02, 1.68)], 0.24, "#ffcf3a", z=-0.32)


def coral(m):
    def bits(m):
        r = m.rng
        for i in range(26):
            b = ["chest", "chest", "upperarm_L", "upperarm_R", "head", "spine"][i % 6]
            x, y, z = {"chest": (0, 1.45, -0.05), "upperarm_L": (0.34, 1.5, 0), "upperarm_R": (-0.34, 1.5, 0), "head": (0, 1.78, 0), "spine": (0, 1.15, -0.1)}[b]
            with m.on(b):
                x += r.uniform(-0.14, 0.14); z += r.uniform(-0.12, 0.12)
                h = r.uniform(0.12, 0.28)
                m.tube([(x, y, z), (x + r.uniform(-0.05, 0.05), y + h * 0.6, z), (x + r.uniform(-0.09, 0.09), y + h, z)], [0.035, 0.028, 0.02], ["#ff6a8a", "#ffb04a", "#b86aff", "#ff8a5a"][i % 4], seg=6)
    golem(m, "#d8707a", "#8a4a7a", "#7affe8", 0.1, bits)


def hunter_robot(m):
    robot(m, "#4a5236", "#ff5a2a", glow="#ff3b2a", bulk=1.02, headkind="visor", hands="claw")
    pistol(m, color="#2a2e24", glow="#ff3b2a", s=1.3, long=0.34)
    with m.on("chest"):
        m.slab([(-0.24, 1.5), (0.24, 1.5), (0.32, 0.85), (0.1, 0.95), (0, 0.8), (-0.1, 0.95), (-0.32, 0.85)], 0.03, "#3a4028", z=-0.24)


def plant(m):
    roots(m, "#4a7a34", "#2f5424", "#ffcf3a", "#7ac44a", flower="#e84a8a")


def ice_golem(m):
    def bits(m):
        for i in range(12):
            a = i / 12 * math.tau
            with m.on("chest"):
                m.cyl(math.cos(a) * 0.2, 1.5, math.sin(a) * 0.14 - 0.04, 0.05, 0.3 + 0.1 * (i % 3), "#e8f8ff", r2=0.002, rz=-34 * math.cos(a), rx=34 * math.sin(a), seg=5, smooth=False)
    golem(m, "#a8d8f0", "#6aa8d0", "#eafcff", 0.14, bits)


def storm(m):
    robe(m, "#5a7aa8", "#3a5480", "#c4e0ff", "#e8f4ff", "#ffffff", tatters=10)
    for i in range(8):
        with m.on("chest" if i % 2 else "hips"):
            a = i / 8 * math.tau
            y = 1.3 if i % 2 else 0.7
            m.tube([(math.cos(a) * 0.22, y, math.sin(a) * 0.2), (math.cos(a) * 0.34, y + 0.1, math.sin(a) * 0.3), (math.cos(a) * 0.3, y + 0.16, math.sin(a) * 0.34), (math.cos(a) * 0.46, y + 0.32, math.sin(a) * 0.4)], [0.018, 0.016, 0.014, 0.002], "#fff28a", "glow", seg=4)


def expedition_robot(m):
    robot(m, "#e8e0d0", "#2f9a8a", glow="#ffe14a", bulk=1.08, headkind="dome", eye=2)
    pistol(m, color="#5a5648", glow="#ffe14a", s=1.3, long=0.1)
    with m.on("chest"):
        m.box(0, 1.34, -0.27, 0.36, 0.42, 0.18, "#a8743a", bevel=0.05)
        m.cyl(-0.2, 1.58, -0.27, 0.06, 0.4, "#5a7a4a", rz=-90, seg=12)


def beast(m):
    quad(m, "#3a8a8a", "#1f4a5a", "#ffcf8a", "#ff4fa0", stripes="#ffcf3a", glow=True)
    with m.on("head"):
        for x in (1, -1):
            m.tube([(x * 0.09, 1.0, 0.62), (x * 0.2, 1.2, 0.55), (x * 0.16, 1.4, 0.62)], [0.035, 0.026, 0.003], "#fff0d8", seg=7)
    with m.on("chest"):
        for i in range(6):
            m.slab([(-0.02, 0), (0.02, 0), (0.0, 0.24)], 0.13, "#ff4fa0", x=0, y=0.88, z=0.36 - i * 0.12, rx=-20)


def elite_robot(m):
    robot(m, "#1f2430", "#ff3b5a", glow="#54e0ff", bulk=1.05, headkind="visor", hands="claw")
    pistol(m, color="#3a4454", glow="#54e0ff", s=1.35, long=0.14)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.box(x * 0.25, 1.52, 0, 0.19, 0.06, 0.24, "#ff3b5a", rz=-20 * x, bevel=0.02)


def hologram(m):
    human(m, skin="#7ae8ff", top="#3ac4f0", bottom="#2a9ad0", shoe="#2a9ad0", hair="#c4f8ff", trim="#ffffff", glow_eyes="#ffffff", hairstyle="short")
    with m.on("chest"):
        m.box(0, 1.24, 0.138, 0.045, 0.28, 0.015, "#ff4fa0", "glow", taper=0.5, rx=3)
        m.box(0.1, 1.34, 0.13, 0.07, 0.05, 0.012, "#ffffff", "glow")
    with m.on("hips"):
        for i in range(3):
            m.ring(0, 0.05 + i * 0.05, 0, 0.36 - i * 0.05, 0.01, "#7af4ff", "glow", seg=24, tube=4)


def agent(m):
    human(m, skin="#c49068", top="#22253a", bottom="#1c1f30", shoe="#0f1018", hair="#151518", hairstyle="short", trim="#ffffff")
    with m.on("chest"):
        m.slab([(-0.06, 1.5), (0.06, 1.5), (0.0, 1.12)], 0.02, "#f4f4f4", z=0.132, rx=2)
        m.slab([(-0.018, 1.48), (0.018, 1.48), (0.028, 1.2), (0, 1.14), (-0.028, 1.2)], 0.02, "#ff3b5a", z=0.142, rx=2)
    with m.on("head"):
        m.box(0, 1.685, 0.115, 0.2, 0.042, 0.03, "#0c0c10", bevel=0.01)
        m.ball(0.118, 1.65, 0.02, 0.018, "#54e0ff", "glow")
    pistol(m, color="#2a2e38", glow="#ff3b5a")


def rogue_motor(m):
    """Possessed motorbike taxi on the quad rig."""
    with m.on("chest"):
        m.box(0, 0.62, 0.12, 0.2, 0.26, 0.5, "#22a84a", bevel=0.06)
        m.tube([(0, 0.62, 0.3), (0, 0.9, 0.42)], 0.05, "#2a2e34", "metal")
        m.tube([(-0.3, 1.0, 0.36), (0, 0.94, 0.42), (0.3, 1.0, 0.36)], 0.025, "#2a2e34", "metal")
        m.box(0, 0.4, 0.05, 0.22, 0.22, 0.36, "#5a626c", "metal", bevel=0.04)
    with m.on("hips"):
        m.box(0, 0.72, -0.34, 0.2, 0.1, 0.62, "#1c1c22", bevel=0.04)
        m.box(0, 0.6, -0.42, 0.17, 0.14, 0.46, "#22a84a", bevel=0.05)
        m.tube([(0.13, 0.3, -0.1), (0.15, 0.28, -0.5), (0.15, 0.34, -0.8)], [0.03, 0.045, 0.05], "#c4ccd4", "metal")
        m.box(0, 0.68, -0.74, 0.12, 0.05, 0.05, "#ff2b2b", "glow", bevel=0.01)
        m.box(0, 0.98, -0.5, 0.36, 0.36, 0.34, "#22a84a", bevel=0.04)
        m.box(0, 1.0, -0.32, 0.22, 0.1, 0.02, "#ffffff", bevel=0.01)
    with m.on("head"):
        m.ball(0, 0.84, 0.5, 0.13, "#22a84a", s=(1.2, 1, 0.8))
        m.ball(0, 0.84, 0.59, 0.09, "#fff6c0", "glow", s=(1, 1, 0.5))
        for x in (1, -1):
            m.box(x * 0.1, 0.95, 0.57, 0.13, 0.03, 0.05, "#12351f", rz=20 * x)
            m.cyl(x * 0.25, 1.0, 0.36, 0.01, 0.16, "#2a2e34", "metal", seg=6)
            m.ball(x * 0.27, 1.18, 0.36, 0.06, "#2a2e34", "metal", s=(1.2, 0.8, 0.3))
        for i in range(7):
            m.cyl(-0.09 + i * 0.03, 0.72, 0.58, 0.014, 0.06, "#ffffff", r2=0.001, rx=180, seg=5)
    for b, z in (("foreleg_L", 0.62), ("hindleg_L", -0.62)):
        with m.on(b):
            m.ring(0, 0.27, z, 0.21, 0.065, "#16161a", rz=90, seg=24, tube=8)
            m.ring(0, 0.27, z, 0.15, 0.014, "#c4ccd4", "metal", rz=90, seg=20, tube=5)
            for i in range(5):
                m.tube([(0, 0.27, z), (0, 0.27 + math.sin(i * 1.257) * 0.15, z + math.cos(i * 1.257) * 0.15)], 0.012, "#c4ccd4", "metal", seg=5)
            for x in (1, -1):
                m.tube([(x * 0.07, 0.27, z), (x * 0.07, 0.62, z - (0.2 if z > 0 else -0.24))], 0.02, "#9aa3ad", "metal", seg=6)


# ---------------------------------------------------------------- civilians
def tourist(m):
    human(m, skin="#f0b890", top="#ff8a3a", bottom="#e8dcc0", shoe="#f4f0e8", sleeve=0.35, trim="#3ac4b2", belly=0.12, hair="#c49a4a", angry=False)
    with m.on("chest"):
        for i in range(9):
            m.ball(-0.14 + (i % 3) * 0.14, 1.1 + (i // 3) * 0.13, 0.15, 0.03, "#3ac4b2" if i % 2 else "#fff0d8", s=(1, 1, 0.3), seg=7, rings=5)
    with m.on("head"):
        m.lathe([(0.22, 1.745), (0.215, 1.755), (0.13, 1.765), (0.12, 1.85), (0.06, 1.87)], "#f0dca8", seg=18)
        m.ring(0, 1.775, 0, 0.128, 0.013, "#e84a3a")
    with m.on("forearm_R"):
        m.box(-0.32, 0.82, 0.06, 0.015, 0.15, 0.08, "#1c1c22", bevel=0.005)
        m.tube([(-0.32, 0.84, 0.05), (-0.32, 0.6, 0.05)], 0.008, "#9aa3ad", "metal", seg=6)


def creator(m):
    human(m, skin="#c98f66", top="#f4e04a", bottom="#5a7ab4", shoe="#ff4fa0", sleeve=1, trim="#ff4fa0", hair="#ff4fa0", hairstyle="bun", angry=False)
    with m.on("forearm_R"):
        m.tube([(-0.31, 0.88, 0.04), (-0.31, 0.5, 0.05)], 0.01, "#2a2e34", "metal", seg=6)
        m.box(-0.31, 0.44, 0.06, 0.08, 0.16, 0.012, "#1c1c22", bevel=0.005)
        m.ring(-0.31, 0.44, 0.06, 0.12, 0.014, "#fff6e0", "glow", rx=90)


def vendor(m):
    human(m, skin="#a8714a", top="#4a8ac4", bottom="#3a3230", shoe="#c4803a", sleeve=0.4, belly=0.2, hairstyle="short", angry=False)
    with m.on("chest"):
        with m.at(0.135, 0, 0, s=(2.1, 1, 1)):
            m.tube([(0, 1.3, -0.115), (0, 1.49, -0.065), (0, 1.53, 0.0), (0, 1.47, 0.088), (0, 1.34, 0.16), (0, 1.24, 0.19)], 0.019, "#e8e0c8")
            for i in range(2):
                m.tube([(-0.0195, 1.285 - i * 0.02, 0.185 + i * 0.005), (0, 1.285 - i * 0.02, 0.202 + i * 0.005), (0.0195, 1.285 - i * 0.02, 0.185 + i * 0.005)], 0.0035, "#d8463a", seg=5)
    with m.on("hips"):
        m.lathe([(0.225, 0.58), (0.215, 0.72), (0.208, 0.9), (0.222, 1.0)], "#f4f0e4", squash=0.82, cap=False)
        m.lathe([(0.2, 0.58), (0.19, 0.72), (0.185, 0.9), (0.2, 1.0)][::-1], "#c8c2b0", squash=0.82, cap=False)
        m.box(0, 0.76, 0.186, 0.2, 0.012, 0.012, "#d8463a")
    with m.on("head"):
        m.lathe([(0.131, 1.72), (0.134, 1.725), (0.128, 1.8), (0.12, 1.812), (0.01, 1.815)], "#1c1c22")
    with m.on("forearm_R"):
        m.tube([(-0.31, 0.9, 0.04), (-0.31, 0.62, 0.05)], 0.012, "#c4ccd4", "metal", seg=6)
        m.ball(-0.31, 0.58, 0.05, 0.06, "#c4ccd4", "metal", s=(1, 0.6, 1))


def orangutan(m):
    c, d, f = "#c4602a", "#8a3f1a", "#7a6a5e"
    human(m, skin=c, top=c, bottom=c, sleeve=0, bulk=1.2, belly=0.12, face=False, shoes=False, belt=False, hands=f)
    with m.on("head"):
        m.tube([(0, 1.48, -0.01), (0, 1.6, 0)], [0.12, 0.13], c)
        m.ball(0, 1.68, -0.01, 0.17, c, s=(1, 1.02, 0.95))
        m.ball(0, 1.665, 0.075, 0.125, f, s=(1.05, 1.05, 0.75))
        m.ball(0, 1.72, 0.12, 0.07, f, s=(1.4, 0.45, 0.7))
        m.ball(0, 1.6, 0.14, 0.088, f, s=(1.1, 0.78, 0.85))
        m.ball(0, 1.592, 0.158, 0.07, "#9a8878", s=(1.12, 0.78, 0.9))
        m.tube([(-0.055, 1.585, 0.205), (0, 1.575, 0.222), (0.055, 1.585, 0.205)], [0.003, 0.0065, 0.003], "#4a3830", seg=6)
        for x in (1, -1):
            m.ball(x * 0.014, 1.64, 0.205, 0.008, "#3a2c26")
            m.ball(x * 0.05, 1.69, 0.152, 0.021, "#3a1f10")
            m.ball(x * 0.047, 1.697, 0.17, 0.0055, "#ffffff", "glow")
            m.ball(x * 0.05, 1.709, 0.15, 0.024, f, s=(1.2, 0.5, 1))
            m.ball(x * 0.142, 1.645, 0.055, 0.085, f, s=(0.62, 1.3, 0.6), rz=6 * x)
        for i in range(9):
            a = math.radians(-64 + i * 16)
            m.tube([(math.sin(a) * 0.09, 1.75 + math.cos(a) * 0.07, 0.03), (math.sin(a) * 0.15, 1.74 + math.cos(a) * 0.1, -0.03), (math.sin(a) * 0.185, 1.7 + math.cos(a) * 0.12, -0.12)], [0.05, 0.036, 0.004], c)
        for i in range(5):
            m.tube([((i - 2) * 0.03, 1.56, 0.11), ((i - 2) * 0.036, 1.49, 0.15), ((i - 2) * 0.03, 1.4, 0.15)], [0.03, 0.024, 0.004], d)
    for s, x in SIDES:
        for b, y0, y1, X in ((f"upperarm_{s}", 1.4, 1.2, 0.265), (f"forearm_{s}", 1.12, 0.95, 0.35)):
            with m.on(b):
                for i in range(5):
                    y = y0 + (y1 - y0) * i / 4
                    m.tube([(X * x, y, -0.01), ((X + 0.045) * x, y - 0.07, -0.045 + (i % 2) * 0.03), ((X + 0.05) * x, y - 0.16, -0.06 + (i % 2) * 0.04)], [0.05, 0.034, 0.004], c if i % 2 else d)
        with m.on("chest"):
            for i in range(4):
                m.tube([(x * (0.05 + i * 0.05), 1.42 - i * 0.02, 0.09), (x * (0.06 + i * 0.055), 1.32, 0.17), (x * (0.05 + i * 0.05), 1.18 - (i % 2) * 0.05, 0.215)], [0.045, 0.034, 0.004], c)
        with m.on(f"shin_{s}"):
            m.ball(x * 0.14, 0.045, 0.05, 0.07, f, s=(0.85, 0.6, 1.6))


ENEMIES = {
    "thug": (thug, "humanoid", 1.75), "clown": (clown, "humanoid", 1.8), "drone": (drone, "humanoid", 0.9), "rogue_motor": (rogue_motor, "quad", 1.3), "mannequin": (mannequin, "humanoid", 1.8),
    "cleaning_robot": (cleaning_robot, "humanoid", 1.5), "mascot": (mascot, "humanoid", 2.0), "atm": (atm, "humanoid", 1.9), "freezer_ghost": (freezer_ghost, "humanoid", 1.7), "doll": (doll, "humanoid", 0.95),
    "pocong": (pocong, "humanoid", 1.8), "kuntilanak": (kuntilanak, "humanoid", 1.8), "tuyul": (tuyul, "humanoid", 0.9), "ondel": (ondel, "humanoid", 2.7), "mask": (mask, "humanoid", 1.0), "mud": (mud, "humanoid", 1.7),
    "rat": (rat, "quad", 0.8), "shadow": (shadow, "humanoid", 1.85), "book": (book, "humanoid", 0.8), "wayang": (wayang, "humanoid", 1.9), "keris": (keris, "humanoid", 1.1), "begu": (begu, "humanoid", 3.1),
    "forest_spirit": (forest_spirit, "humanoid", 1.7), "water_spirit": (water_spirit, "humanoid", 1.8), "fog": (fog, "humanoid", 1.6), "root": (root, "humanoid", 1.6), "tiger": (tiger, "quad", 1.2), "pirate": (pirate, "humanoid", 1.8),
    "sand": (sand, "humanoid", 2.0), "leak": (leak, "humanoid", 1.2), "fire_spirit": (fire_spirit, "humanoid", 1.4), "golem": (golem_stone, "humanoid", 2.4), "entity": (entity, "humanoid", 1.9), "poacher_drone": (poacher_drone, "humanoid", 1.0),
    "croc": (croc, "quad", 0.9), "swamp": (swamp, "humanoid", 1.9), "mining_robot": (mining_robot, "humanoid", 2.1), "drill": (drill, "humanoid", 1.6), "port_robot": (port_robot, "humanoid", 2.0), "wood_statue": (wood_statue, "humanoid", 1.7),
    "sea_drone": (sea_drone, "humanoid", 1.0), "coral": (coral, "humanoid", 2.0), "hunter_robot": (hunter_robot, "humanoid", 1.9), "plant": (plant, "humanoid", 1.9), "ice_golem": (ice_golem, "humanoid", 2.4), "storm": (storm, "humanoid", 1.6),
    "expedition_robot": (expedition_robot, "humanoid", 1.8), "beast": (beast, "quad", 1.2), "elite_robot": (elite_robot, "humanoid", 1.9), "hologram": (hologram, "humanoid", 1.8), "agent": (agent, "humanoid", 1.8),
    "civ_tourist": (tourist, "humanoid", 1.75), "civ_creator": (creator, "humanoid", 1.7), "civ_vendor": (vendor, "humanoid", 1.7), "civ_orangutan": (orangutan, "humanoid", 1.35),
}
