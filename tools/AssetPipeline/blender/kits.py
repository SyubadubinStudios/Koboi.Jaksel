"""Environment kits. Origin on the ground, front facing +Z (the road side after the game turns them)."""
import math

from bodies import human
from bosses import gunungan as gunungan_shape
from enemies import ondel

STEEL, DARK, WOOD, DWOOD, GOLD = "#9aa3ad", "#2a2e36", "#8a5a30", "#4a3020", "#ffc21a"
LEAF, LEAF2, LEAF3 = "#3f8a3a", "#2f6a30", "#6aa84a"


def rnd(m, a, b): return m.rng.uniform(a, b)


# ------------------------------------------------------------ city
def tower_a(m):
    m.box(0, 26, 0, 16, 52, 16, "#5a6a8a", "window")
    m.box(0, 54, 0, 11, 6, 11, "#48587a", "window")
    m.box(0, 1.8, 0, 17, 3.6, 17, "#c8bfae")
    m.box(0, 3.8, 0, 17.4, 0.5, 17.4, "#ffb15e", "glow")
    for x in (1, -1):
        m.box(x * 8.05, 28, 0, 0.35, 49, 2.2, "#e8e4f0")
        m.box(x * 5.6, 52.2, 8.05, 0.3, 0.6, 0.3, "#ff3b3b", "glow")
    m.cyl(0, 57, 0, 0.22, 12, STEEL, "metal", r2=0.05, seg=6)
    m.ball(0, 69, 0, 0.45, "#ff3b3b", "glow", seg=8, rings=6)


def tower_b(m):
    for i, (w, h) in enumerate(((15, 24), (12.4, 22), (9.6, 20))):
        y = [12, 35, 56][i]
        m.box(0, y, 0, w, h, w * 0.8, ["#3a4a72", "#445a86", "#4f6a9a"][i], "window", taper=0.96)
        m.box(0, y + h / 2, 0, w + 0.5, 0.6, w * 0.8 + 0.5, "#ff4fa0" if i == 1 else "#54e0ff", "glow")
    m.box(0, 1.6, 0, 16, 3.2, 13, "#3a3f52")
    m.cyl(0, 66, 0, 1.6, 7, STEEL, "metal", r2=0.1, seg=8)


def ruko(m):
    cs = ["#d8c8a8", "#a8c4c0", "#e0a890"]
    for i in range(3):
        x = (i - 1) * 4
        h = 8.6 + (i % 2) * 1.2
        m.box(x, h / 2, -2, 3.95, h, 6, cs[i])
        m.box(x, 1.45, 1.05, 3.3, 2.6, 0.12, ["#5a6a72", "#8a4a3a", "#4a5a4a"][i])
        for k in range(8):
            m.box(x, 0.4 + k * 0.3, 1.13, 3.2, 0.04, 0.05, "#2a3036")
        m.box(x, 3.25, 1.7, 3.8, 0.12, 1.5, ["#d8303a", "#2f9a6a", "#3a7ac4"][i], rx=12)
        m.box(x, 3.95, 1.12, 3.4, 0.85, 0.16, ["#ffe14a", "#ff4fa0", "#54e0ff"][i], "glow")
        m.box(x, 3.95, 1.21, 2.6, 0.34, 0.04, ["#d8202c", "#ffffff", "#14143a"][i])
        for r in range(2):
            for c in (-0.95, 0.95):
                m.box(x + c, 5.6 + r * 2, 1.03, 1.2, 1.2, 0.1, "#ffd890" if (r + i) % 2 else "#24344a", "glow" if (r + i) % 2 else "metal")
                m.box(x + c, 4.95 + r * 2, 1.12, 1.4, 0.1, 0.24, "#8a8478")
            m.box(x + 1.5, 5.2 + r * 2, 1.25, 0.8, 0.5, 0.4, "#e8ecef", bevel=0.05)
        m.cyl(x - 1, h, -2.4, 0.6, 1.3, "#ff8a2a", seg=12)


def braga(m):
    for i, c in enumerate(("#f0e4cc", "#d8b8a0", "#c4d4d8")):
        x = (i - 1) * 4.3
        m.box(x, 4.2, -2.2, 4.2, 8.4, 6, c)
        m.box(x, 8.7, -1.9, 4.5, 0.4, 6.6, "#fff6e4")
        m.cyl(x, 8.8, 0.2, 1.3, 0.5, c, r2=0.9, seg=14)
        for s in (1, -1):
            m.cyl(x + s * 1.9, 0, 1.0, 0.18, 7.6, "#fff6e4", seg=10)
            m.box(x + s * 0.85, 5.7, 0.86, 0.95, 2.0, 0.1, "#ffcf7a", "glow")
            m.box(x + s * 0.85, 5.7, 0.93, 0.08, 2.0, 0.06, "#5a4030")
            m.box(x + s * 0.85, 5.7, 0.93, 0.95, 0.08, 0.06, "#5a4030")
        m.box(x, 1.5, 0.88, 3.2, 2.7, 0.1, "#ffdf9a", "glow")
        for k in range(4):
            m.box(x - 1.2 + k * 0.8, 1.5, 0.96, 0.08, 2.7, 0.07, "#5a4030")
        m.box(x, 3.3, 1.5, 3.9, 0.1, 1.4, ["#8a1a2a", "#1f6a5a", "#c4862a"][i], rx=15)


def warung(m):
    for x in (1, -1):
        for z in (1.4, -1.4):
            m.cyl(x * 2, 0, z, 0.05, 2.5, WOOD, seg=6)
    m.box(0, 2.6, 0, 4.6, 0.08, 3.6, "#3a7ac4", rx=9)
    m.box(0, 1.65, 1.62, 4.3, 1.15, 0.04, "#fbfaf2")
    for i, c in enumerate(("#ff2e7e", "#0e9f5b", "#ffc814", "#1b4fc4", "#ff5a1a")):
        m.box(-1.55 + i * 0.78, 1.72, 1.66, 0.62, 0.42, 0.03, c, rz=(i % 2) * 5 - 2)
        m.box(-1.55 + i * 0.78, 1.3, 1.66, 0.5, 0.12, 0.03, "#14143a")
    m.box(0, 0.45, 0.5, 3.6, 0.08, 0.9, WOOD)
    m.box(0, 0.24, 0.5, 3.4, 0.4, 0.7, "#5a3a24")
    m.box(0, 0.3, 1.5, 3.6, 0.08, 0.34, WOOD)
    m.ball(0, 2.3, 0.4, 0.13, "#fff2c0", "glow", seg=10)
    for i in range(5):
        m.cyl(-1.3 + i * 0.6, 0.49, 0.4, 0.13, 0.26, ["#d8202c", "#e8ecef", "#ffc21a"][i % 3], seg=12)


def stall(m):
    for x in (1, -1):
        for z in (0.9, -0.9):
            m.cyl(x * 1.5, 0, z, 0.045, 2.5, "#d8d0c0", seg=6)
    for i in range(8):
        m.box(-1.6 + (i + 0.5) * 0.4, 2.72, 0, 0.4, 0.07, 2.4, "#ff3b5a" if i % 2 else "#fff6e4", rx=8)
        m.box(-1.6 + (i + 0.5) * 0.4, 2.42, 1.2, 0.38, 0.32, 0.04, "#ff3b5a" if i % 2 else "#fff6e4")
    m.box(0, 0.5, 0.35, 3.1, 1.0, 1.0, "#2f8ac4", bevel=0.03)
    for i in range(12):
        m.ball(-1.3 + (i % 6) * 0.52, 1.1, 0.12 + (i // 6) * 0.44, 0.16, ["#ff8a2a", "#6ac44a", "#d8303a", "#ffd23a"][i % 4], seg=8, rings=6)
    for i in range(5):
        m.ball(-1.4 + i * 0.7, 2.32, 0.9, 0.08, "#fff0a0", "glow", seg=8, rings=6)


def oval(z, half, y0, y1, n=4.0, k=20):
    """Rounded-rectangle cross-section for lofted car bodies."""
    out = []
    for i in range(k):
        a = i / k * math.tau
        c, d = math.cos(a), math.sin(a)
        out.append((half * math.copysign(abs(c) ** (2 / n), c), (y0 + y1) / 2 + (y1 - y0) / 2 * math.copysign(abs(d) ** (2 / n), d), z))
    return out


def wheel(m, x, y, z, r, w):
    """Tyre with a five-spoke rim; `x` is the outer face, its sign the side."""
    s = 1 if x > 0 else -1
    m.lathe_at(x - s * w, y, z, [(r * 0.6, 0), (r * 0.94, w * 0.06), (r, w * 0.25), (r, w * 0.75), (r * 0.94, w * 0.94), (r * 0.66, w)], "#131317", rz=-90 * s, seg=16)
    m.cyl(x - s * 0.03, y, z, r * 0.64, 0.02, "#2a2e36", "metal", rz=-90 * s, seg=12)
    m.ring(x, y, z, r * 0.62, r * 0.055, "#d4dae0", "metal", rz=90, seg=14, tube=4)
    for i in range(5):
        a = i / 5 * math.tau
        m.box(x, y + math.cos(a) * r * 0.32, z + math.sin(a) * r * 0.32, 0.03, r * 0.6, r * 0.15, "#d4dae0", "metal", rx=math.degrees(a))
    m.cyl(x - s * 0.01, y, z, r * 0.14, 0.035, "#d4dae0", "metal", rz=-90 * s, seg=8)


def car_body(m, c, taxi=False):
    lower = [(-2.12, 0.7, 0.42, 0.82), (-2.06, 0.79, 0.34, 0.93), (-1.7, 0.86, 0.28, 0.985), (-0.9, 0.885, 0.26, 0.985), (0.3, 0.89, 0.26, 0.96), (1.1, 0.88, 0.26, 0.93), (1.75, 0.85, 0.28, 0.84), (2.06, 0.77, 0.34, 0.74), (2.13, 0.66, 0.42, 0.66)]
    m.loft([oval(z, w, a, b, 5) for z, w, a, b in lower], c)
    cabin = [(-1.62, 0.7, 0.9, 0.96), (-1.35, 0.7, 0.9, 1.12), (-0.95, 0.675, 0.9, 1.36), (-0.5, 0.66, 0.9, 1.42), (0.1, 0.66, 0.9, 1.415), (0.4, 0.67, 0.9, 1.34), (0.85, 0.7, 0.9, 1.08), (1.12, 0.71, 0.88, 0.94)]
    m.loft([oval(z, w, a, b, 5) for z, w, a, b in cabin], "#16202c", "metal")
    m.loft([oval(z, w, a, b, 5) for z, w, a, b in ((-1.0, 0.6, 1.33, 1.385), (-0.85, 0.665, 1.34, 1.43), (-0.4, 0.672, 1.35, 1.452), (0.1, 0.665, 1.35, 1.445), (0.38, 0.6, 1.3, 1.385))], c)
    for x in (1, -1):
        m.tube([(x * 0.69, 0.95, 1.08), (x * 0.665, 1.15, 0.74), (x * 0.635, 1.37, 0.36)], 0.035, c, seg=6)
        m.tube([(x * 0.68, 0.95, -1.56), (x * 0.665, 1.15, -1.28), (x * 0.635, 1.37, -0.93)], 0.05, c, seg=6)
        m.box(x * 0.676, 1.16, -0.32, 0.04, 0.5, 0.075, c, rz=6 * x)
        m.box(x * 0.888, 0.62, -0.32, 0.008, 0.56, 0.012, "#15171c")
        m.box(x * 0.885, 0.62, 0.72, 0.008, 0.56, 0.012, "#15171c")
        m.box(x * 0.9, 0.83, -0.18, 0.02, 0.03, 0.15, STEEL, "metal")
        m.box(x * 0.9, 0.83, -0.66, 0.02, 0.03, 0.15, STEEL, "metal")
        m.box(x * 0.878, 0.36, 0.0, 0.05, 0.09, 1.9, "#1a1c22", bevel=0.02)
        m.ball(x * 0.99, 1.0, 0.82, 0.1, c, s=(1.05, 0.75, 0.62), seg=10, rings=7)
        m.box(x * 0.56, 0.66, 2.03, 0.36, 0.13, 0.16, "#fff4d0", "glow", bevel=0.045, ry=14 * x)
        m.box(x * 0.6, 0.78, -2.05, 0.34, 0.12, 0.1, "#ff2b2b", "glow", bevel=0.035, ry=-10 * x)
        for z in (1.3, -1.32):
            m.lathe_at(x * 0.62, 0.35, z, [(0.42, 0), (0.42, 0.273)], "#0c0d10", rz=-90 * x, seg=18)
            wheel(m, x * 0.915, 0.34, z, 0.34, 0.24)
    m.box(0, 0.4, 2.1, 1.28, 0.17, 0.1, "#1a1c22", bevel=0.04)
    for i in range(3):
        m.box(0, 0.585 + i * 0.04, 2.115, 0.62, 0.016, 0.03, STEEL, "metal")
    m.box(0, 0.42, 2.155, 0.42, 0.11, 0.015, "#15171c")
    m.box(0, 0.4, -2.12, 1.3, 0.17, 0.1, "#1a1c22", bevel=0.04)
    m.box(0, 0.6, -2.125, 0.42, 0.11, 0.015, "#f4f0e0")
    if taxi:
        m.box(0, 1.52, -0.15, 0.5, 0.16, 0.2, "#fff6c0", "glow", bevel=0.05)


def car(m): car_body(m, "#d8dce4")


def van(m, c, stripe):
    shell = [(-1.98, 0.74, 0.5, 1.6), (-1.93, 0.82, 0.4, 1.74), (-1.6, 0.85, 0.34, 1.8), (0.4, 0.855, 0.34, 1.82), (1.2, 0.85, 0.34, 1.78), (1.55, 0.845, 0.34, 1.55), (1.84, 0.835, 0.34, 1.14), (2.03, 0.8, 0.36, 0.96), (2.09, 0.7, 0.44, 0.86)]
    m.loft([oval(z, w, a, b, 7) for z, w, a, b in shell], c)
    m.box(0, 0.86, -0.05, 1.73, 0.17, 3.6, stripe, bevel=0.02)
    m.box(0, 1.36, 1.71, 1.42, 0.5, 0.05, "#16202c", "metal", rx=-34, bevel=0.02)
    for i in (-1, 1):
        m.tube([(i * 0.32 - 0.24, 1.17, 1.88), (i * 0.32 + 0.2, 1.36, 1.755)], 0.012, "#0c0d10", seg=4)
    for x in (1, -1):
        for i in range(3):
            m.box(x * 0.852, 1.36, 0.78 - i * 0.92, 0.03, 0.46, 0.76, "#16202c", "metal", bevel=0.012)
            m.box(x * 0.863, 1.36, 0.78 - i * 0.92, 0.012, 0.46, 0.02, c)
        m.box(x * 0.858, 0.86, 0.36, 0.01, 0.76, 0.014, "#15171c")
        m.box(x * 0.87, 0.98, 0.52, 0.02, 0.03, 0.14, STEEL, "metal")
        m.cyl(x * 0.56, 0.7, 2.02, 0.135, 0.06, STEEL, "metal", rx=90, seg=16)
        m.ball(x * 0.56, 0.7, 2.075, 0.115, "#fff4d0", "glow", s=(1, 1, 0.42))
        m.box(x * 0.56, 0.52, 2.07, 0.2, 0.06, 0.04, "#ff9a2a", "glow", bevel=0.01)
        m.box(x * 0.68, 0.85, -1.985, 0.16, 0.32, 0.05, "#ff2b2b", "glow", bevel=0.015)
        m.tube([(x * 0.84, 1.16, 1.6), (x * 0.98, 1.2, 1.72)], 0.014, DARK, seg=5)
        m.box(x * 1.0, 1.22, 1.72, 0.06, 0.22, 0.13, DARK, bevel=0.025)
        for z in (1.28, -1.2):
            m.lathe_at(x * 0.6, 0.34, z, [(0.4, 0), (0.4, 0.258)], "#0c0d10", rz=-90 * x, seg=18)
            wheel(m, x * 0.885, 0.32, z, 0.32, 0.24)
    m.box(0, 1.4, -1.975, 1.24, 0.5, 0.04, "#16202c", "metal", bevel=0.015)
    m.box(0, 0.68, -2.0, 0.42, 0.12, 0.02, "#f4f0e0")
    m.box(0, 1.93, 1.0, 1.0, 0.2, 0.14, "#ffffff", bevel=0.04)
    m.box(0, 1.93, 1.075, 0.8, 0.09, 0.01, "#d8202c")
    m.box(0, 0.42, 2.09, 1.46, 0.15, 0.1, DARK, bevel=0.04)
    m.box(0, 0.42, -2.02, 1.46, 0.15, 0.1, DARK, bevel=0.04)
    for x in (0.45, -0.45):
        m.box(x, 1.86, -0.6, 0.04, 0.05, 1.7, STEEL, "metal")
    for z in (-1.3, -0.6, 0.1):
        m.box(0, 1.89, z, 1.0, 0.03, 0.05, STEEL, "metal")


def angkot(m): van(m, "#2fa84a", "#ffd23a")


def bus_tj(m):
    m.loft([oval(z, w, a, b, 9) for z, w, a, b in ((-5.82, 1.12, 0.7, 2.9), (-5.74, 1.22, 0.5, 3.05), (-5.4, 1.255, 0.42, 3.1), (5.3, 1.255, 0.42, 3.1), (5.66, 1.23, 0.45, 3.04), (5.84, 1.1, 0.6, 2.86))], "#2f7ad8")
    m.box(0, 1.08, 0, 2.535, 0.42, 11.1, "#f4f6fa", bevel=0.02)
    m.box(0, 0.78, 0, 2.53, 0.12, 11.1, "#ff8a2a", bevel=0.02)
    m.box(0, 2.02, 5.79, 2.16, 1.3, 0.1, "#16202c", "metal", bevel=0.045)
    m.box(0, 2.84, 5.84, 1.7, 0.27, 0.06, "#101318", bevel=0.02)
    m.box(0, 2.84, 5.875, 1.5, 0.15, 0.02, "#ffb52a", "glow")
    m.box(0, 0.62, 5.8, 2.2, 0.22, 0.14, DARK, bevel=0.05)
    for x in (1, -1):
        for i in range(7):
            m.box(x * 1.26, 2.1, 4.6 - i * 1.5, 0.045, 1.05, 1.34, "#a8d0f0" if i % 3 else "#fff0c0", "metal" if i % 3 else "glow", bevel=0.02)
            m.box(x * 1.27, 2.1, 3.85 - i * 1.5, 0.05, 1.15, 0.1, "#1d4f94")
        for z in (0.55, 1.3):
            m.box(x * 1.272, 1.72, z, 0.03, 1.95, 0.7, "#26303c", "metal", bevel=0.015)
        m.box(x * 0.86, 0.92, 5.85, 0.42, 0.18, 0.08, "#fff4d0", "glow", bevel=0.035)
        m.box(x * 0.95, 1.2, -5.85, 0.2, 0.5, 0.05, "#ff2b2b", "glow", bevel=0.02)
        m.tube([(x * 1.2, 2.7, 5.7), (x * 1.45, 2.72, 5.95), (x * 1.46, 2.5, 6.0)], 0.025, DARK, seg=5)
        m.box(x * 1.46, 2.3, 6.0, 0.1, 0.42, 0.2, DARK, bevel=0.035)
        for z in (3.8, -3.4):
            m.lathe_at(x * 0.95, 0.5, z, [(0.58, 0), (0.58, 0.312)], "#0c0d10", rz=-90 * x, seg=20)
            wheel(m, x * 1.285, 0.48, z, 0.48, 0.3)
    m.box(0, 3.16, -1, 1.7, 0.22, 3, "#e8ecf2", bevel=0.08)
    for i in range(6):
        m.box(0, 3.275, -2.2 + i * 0.48, 1.4, 0.02, 0.1, "#9aa8b8")
    m.cyl(0.6, 3.1, 5.0, 0.09, 0.2, GOLD, "metal", seg=10)


def truck(m):
    m.box(0, 1.35, 3.0, 2.2, 1.9, 1.7, "#ffb52a", bevel=0.14)
    m.box(0, 1.75, 3.86, 1.9, 0.75, 0.05, "#16202c", "metal")
    m.box(0, 1.75, -0.9, 2.4, 2.1, 5.6, "#c4503a", bevel=0.04)
    m.box(0, 1.75, -3.72, 2.0, 1.5, 0.04, "#2fa8c4")
    m.box(0, 1.9, -3.75, 1.3, 0.4, 0.03, "#ffe14a")
    m.box(0, 0.62, -0.3, 1.8, 0.25, 7.4, DARK, "metal")
    for x in (1, -1):
        m.box(x * 0.8, 0.85, 3.88, 0.32, 0.2, 0.05, "#fff4d0", "glow")
        for i in range(6):
            m.box(x * 1.21, 1.75, 1.5 - i * 0.95, 0.05, 2.1, 0.1, "#8a2f20")
        for z in (2.9, -1.6, -2.7):
            m.cyl(x * 0.85, 0.46, z, 0.46, 0.3, "#131317", rz=-90 * x, seg=16)


def becak(m):
    m.box(0, 0.75, 0.55, 1.05, 0.12, 0.7, "#d8202c", bevel=0.04)
    m.box(0, 1.1, 0.2, 1.05, 0.7, 0.1, "#d8202c", bevel=0.04, rx=-10)
    m.box(0, 0.5, 0.75, 1.1, 0.4, 0.5, "#2f6ac4", bevel=0.05)
    m.tube([(0.52, 0.9, 0.0), (0.5, 1.85, 0.0), (0, 2.05, 0.1), (-0.5, 1.85, 0.0), (-0.52, 0.9, 0.0)], 0.03, "#ffd23a", seg=7)
    m.box(0, 1.98, 0.35, 1.15, 0.05, 1.0, "#ffd23a", rx=12, bevel=0.02)
    for x, z in ((0.55, 0.5), (-0.55, 0.5), (0, -1.0)):
        m.ring(x, 0.36, z, 0.33, 0.035, "#17171b", rz=90, seg=22, tube=7)
        for i in range(6):
            a = i / 6 * math.pi
            m.tube([(x, 0.36 + math.sin(a) * 0.31, z + math.cos(a) * 0.31), (x, 0.36 - math.sin(a) * 0.31, z - math.cos(a) * 0.31)], 0.006, STEEL, "metal", seg=4)
    m.tube([(0, 0.7, 0.1), (0, 0.6, -0.5), (0, 0.36, -1.0)], 0.03, "#2f6ac4", seg=7)
    m.tube([(0, 0.6, -0.55), (0, 1.05, -0.65)], 0.025, STEEL, "metal", seg=6)
    m.box(0, 1.08, -0.67, 0.16, 0.06, 0.26, "#1c1c22", bevel=0.02)


def gerobak_bakso(m):
    m.box(0, 0.85, 0, 1.7, 0.7, 0.8, "#2f8ad8", bevel=0.03)
    m.box(0, 1.55, -0.05, 1.6, 0.7, 0.62, "#dff4ff", "window")
    m.box(0, 2.0, 0, 1.95, 0.08, 1.1, "#ff3b5a", bevel=0.02)
    for x in (1, -1):
        m.cyl(x * 0.8, 1.2, 0.33, 0.03, 0.8, "#fff6e4", seg=6)
        m.cyl(x * 0.55, 0.32, 0.32, 0.32, 0.07, "#17171b", rx=90, seg=18)
        m.cyl(x * 0.55, 0.32, 0.39, 0.12, 0.02, STEEL, "metal", rx=90, seg=10)
    m.box(0, 0.88, 0.42, 1.3, 0.4, 0.03, "#ffe14a")
    m.box(0, 0.9, 0.44, 0.95, 0.16, 0.02, "#d8202c")
    m.cyl(-0.45, 1.2, 0.1, 0.3, 0.34, STEEL, "metal", seg=18)
    for i in range(6):
        a = i * 1.05
        m.ball(-0.45 + math.cos(a) * 0.16, 1.56, 0.1 + math.sin(a) * 0.16, 0.085, "#a88a72", seg=8, rings=6)
    m.ball(0.5, 1.85, 0.2, 0.08, "#fff2c0", "glow", seg=8)


def billboard(m):
    m.cyl(0, 0, 0, 0.3, 7, "#5a626e", "metal", seg=10)
    m.box(0, 9.2, 0, 7.4, 4.2, 0.4, DARK)
    m.box(0, 9.2, 0.22, 7.0, 3.8, 0.04, "#ff2e7e", "glow")
    m.box(-1.9, 9.5, 0.26, 2.4, 2.4, 0.04, "#ffe14a", "glow", rz=10)
    m.box(1.4, 10.0, 0.26, 3.2, 0.6, 0.04, "#ffffff", "glow")
    m.box(1.2, 9.1, 0.26, 2.6, 0.35, 0.04, "#14143a")
    m.box(1.5, 8.4, 0.26, 3.2, 0.35, 0.04, "#14143a")
    for i in range(4):
        m.tube([(-2.7 + i * 1.8, 7.0, 0.2), (-2.7 + i * 1.8, 6.8, 1.0)], 0.03, STEEL, "metal", seg=5)


def barrier(m):
    m.box(0, 0.45, 0, 1.9, 0.9, 0.5, "#c8c4bc", bevel=0.08, taper=0.72)
    m.box(0, 0.55, 0.2, 1.7, 0.22, 0.05, "#ff8a1a", rx=-12)


def traffic_light(m):
    m.cyl(0, 0, 0, 0.09, 5.6, "#3a4048", "metal", seg=9)
    m.tube([(0, 5.5, 0), (-1.4, 5.8, 0), (-3.0, 5.8, 0)], 0.06, "#3a4048", "metal", seg=7)
    for x, y in ((-3.0, 5.2), (0, 3.6)):
        m.box(x, y, 0.05, 0.42, 1.2, 0.3, "#15171c", bevel=0.05)
        for i, c in enumerate(("#ff2b2b", "#ffc21a", "#2fe06a")):
            m.ball(x, y + 0.38 - i * 0.38, 0.2, 0.13, c, "glow" if i == 0 else "body", s=(1, 1, 0.4), seg=10)


def street_lamp(m):
    m.cyl(0, 0, 0, 0.12, 0.5, "#1f2a2a", "metal", r2=0.07, seg=10)
    m.cyl(0, 0.5, 0, 0.05, 3.9, "#1f2a2a", "metal", seg=8)
    for x in (1, -1):
        m.tube([(0, 4.2, 0), (x * 0.3, 4.5, 0), (x * 0.6, 4.4, 0)], 0.03, "#1f2a2a", "metal", seg=6)
        m.ball(x * 0.6, 4.2, 0, 0.2, "#ffdf9a", "glow", s=(1, 1.15, 1), seg=10)
        m.cyl(x * 0.6, 4.38, 0, 0.15, 0.1, "#1f2a2a", "metal", r2=0.03, seg=8)


def jpo(m):
    """Pedestrian bridge spanning the road; placed with offset 0."""
    m.box(0, 5.9, 0, 30, 0.35, 2.8, "#7a828c")
    for z in (1.35, -1.35):
        m.box(0, 6.6, z, 30, 0.08, 0.08, STEEL, "metal")
        for i in range(30):
            m.box(-14.5 + i, 6.3, z, 0.06, 0.7, 0.06, STEEL, "metal")
    m.box(0, 8.3, 0, 30, 0.12, 3.1, "#3a8a8a", rx=4)
    for x in (13.4, -13.4):
        for z in (1, -1):
            m.cyl(x, 0, z, 0.28, 8.3, "#8a929c", seg=10)
    m.box(0, 5.5, 1.44, 11, 1.0, 0.08, "#0f8a4a")
    m.box(0, 5.5, 1.5, 9.6, 0.22, 0.04, "#ffffff", "glow")
    m.box(0, 5.76, 1.5, 6, 0.14, 0.04, "#ffffff", "glow")


def monas(m):
    m.lathe([(9, 0), (9, 1), (4.4, 1.2), (3.8, 1.6)], "#e8e0d0", seg=4, smooth=False)
    m.lathe([(3.4, 1.5), (4.6, 5.2), (7.6, 7.4), (7.8, 8.0)], "#f0e8da", seg=4, smooth=False)
    m.lathe([(2.0, 7.8), (1.35, 20), (0.95, 44)], "#f8f2e6", seg=4, smooth=False)
    m.box(0, 45, 0, 3.4, 1.8, 3.4, "#e8dcc4", bevel=0.2)
    m.lathe([(0.9, 45.8), (1.5, 47), (1.35, 48.6), (0.6, 51), (0.02, 53)], "#ffc21a", "glow", seg=12)


def gedung_sate(m):
    m.box(0, 3.2, 0, 34, 6.4, 9, "#f6f0e2")
    for i in range(15):
        m.box(-15.4 + i * 2.2, 3.2, 4.55, 1.1, 3.4, 0.1, "#ffdf9a", "glow")
        m.box(-15.4 + i * 2.2 + 1.1, 3.2, 4.65, 0.3, 5.8, 0.24, "#fffaf0")
    m.box(0, 7, 0, 35, 1.2, 10, "#8a4a34", taper=0.88)
    m.box(0, 9, 0, 11, 6, 10, "#f6f0e2")
    m.box(0, 12.6, 0, 12.4, 1.4, 11.4, "#8a4a34", taper=0.6)
    m.box(0, 14.6, 0, 6, 2.6, 6, "#f6f0e2")
    m.box(0, 16.4, 0, 7.4, 1.4, 7.4, "#8a4a34", taper=0.4)
    m.cyl(0, 17, 0, 0.13, 6, STEEL, "metal", seg=8)
    for i in range(6):
        m.ball(0, 18.2 + i * 0.75, 0, 0.34, GOLD, "metal", seg=10, rings=7)


def tugu_jogja(m):
    m.box(0, 0.6, 0, 6, 1.2, 6, "#e8e0d0")
    m.box(0, 2.8, 0, 3.4, 3.2, 3.4, "#fbf6ea", bevel=0.1)
    m.box(0, 4.6, 0, 3.9, 0.5, 3.9, GOLD, "metal")
    m.box(0, 7, 0, 2.3, 4.4, 2.3, "#fbf6ea", bevel=0.08, taper=0.86)
    m.box(0, 9.4, 0, 2.6, 0.4, 2.6, GOLD, "metal")
    m.lathe([(1.0, 9.6), (0.75, 14), (1.0, 14.3), (0.3, 16), (0.02, 17.4)], "#fbf6ea", seg=8, smooth=False)
    m.ball(0, 14.3, 0, 0.8, GOLD, "metal", s=(1.2, 0.4, 1.2))


def suro_boyo(m):
    m.cyl(0, 0, 0, 3.2, 1.2, "#8a8478", seg=24)
    m.tube([(1.6, 1.0, 0), (2.4, 3.0, 0), (1.5, 5.6, 0), (0.3, 7.8, 0), (-0.6, 8.8, 0)], [0.7, 1.05, 1.0, 0.8, 0.12], "#5a8aa8", seg=14)
    m.slab([(0, 0), (1.3, 0.5), (0.2, 1.2)], 0.12, "#4a7a98", x=2.6, y=4.0)
    m.tube([(1.2, 1.0, 0.4), (3.1, 1.8, 0.4), (3.6, 3.2, 0.5)], [0.3, 0.2, 0.03], "#4a7a98")
    m.tube([(-1.6, 1.0, 0), (-2.4, 2.6, 0.2), (-1.6, 4.8, 0.3), (-0.3, 6.6, 0.4), (0.9, 7.3, 0.5)], [0.55, 0.85, 0.8, 0.55, 0.12], "#5a8a4a", seg=14)
    for i in range(7):
        m.cyl(-2.9 + i * 0.35, 2.2 + i * 0.72, 0.1, 0.16, 0.5, "#4a7a3a", r2=0.01, rz=60 - i * 8, seg=5)
    m.ball(-0.1, 8.15, 0.55, 0.12, "#ffffff", "glow", seg=8)


# ------------------------------------------------------------ interiors
def store_front(m):
    m.box(0, 2.1, -0.3, 7.6, 4.2, 0.3, "#f4eef2")
    m.box(0, 1.65, -0.1, 6.4, 2.9, 0.08, "#fff0d8", "glow")
    for i in range(3):
        m.box(-2.1 + i * 2.1, 1.65, 0.0, 0.1, 3.0, 0.14, "#5a4a5a", "metal")
    m.box(0, 3.65, 0.06, 6.6, 0.85, 0.2, "#e8588a")
    m.box(0, 3.65, 0.18, 4.2, 0.4, 0.05, "#ffffff", "glow")
    for i, c in enumerate(("#3ac4b2", "#ffc21a", "#8a5ad8")):
        with m.at(-2.0 + i * 2.0, 0.15, 0.15):
            m.lathe([(0.24, 0.55), (0.2, 0.95), (0.27, 1.3), (0.08, 1.45)], c, seg=12)
            m.cyl(0, 0, 0, 0.03, 0.6, STEEL, "metal", seg=6)
            m.ball(0, 1.6, 0, 0.12, "#ece4dc", s=(0.9, 1.2, 1))
    m.box(0, 5.8, -0.3, 7.6, 3.2, 0.3, "#efe6ee")
    m.box(0, 5.9, -0.1, 5.2, 1.9, 0.06, "#ffe14a", "glow")
    m.box(0, 5.9, -0.04, 3.4, 0.7, 0.05, "#d8202c")
    m.box(0, 7.3, 0.6, 7.6, 0.12, 1.8, "#d8d0dc")
    m.box(0, 7.9, 1.45, 7.6, 1.0, 0.05, "#c4f0ff", "window")


def pillar(m):
    m.cyl(0, 0, 0, 0.62, 0.35, "#c4b8c4", seg=20)
    m.cyl(0, 0.35, 0, 0.46, 9.2, "#f4eef2", seg=20)
    m.ring(0, 1.0, 0, 0.47, 0.04, "#e8588a", "glow", seg=24, tube=6)


def mannequin_stand(m):
    m.cyl(0, 0, 0, 0.55, 0.18, "#ffffff", seg=20)
    m.cyl(0, 0.18, 0, 0.5, 0.03, "#ff8ab4", "glow", seg=20)
    with m.at(0, 0.2, 0):
        human(m, skin="#ece4dc", top="#3a3f6a", bottom="#d8c8b8", sleeve=0.6, face=False)
        m.ball(0, 1.67, 0, 0.13, "#ece4dc", s=(0.85, 1.12, 0.95))


def food_table(m):
    m.cyl(0, 0, 0, 0.32, 0.06, STEEL, "metal", seg=16)
    m.cyl(0, 0.05, 0, 0.05, 0.75, STEEL, "metal", seg=8)
    m.cyl(0, 0.8, 0, 0.75, 0.06, "#ffb52a", seg=24)
    for i in range(3):
        a = i / 3 * math.tau
        x, z = math.cos(a) * 1.05, math.sin(a) * 1.05
        m.cyl(x, 0, z, 0.03, 0.45, STEEL, "metal", seg=6)
        m.box(x, 0.47, z, 0.42, 0.06, 0.42, "#e8588a", bevel=0.02, ry=-math.degrees(a))
        m.box(x * 1.17, 0.78, z * 1.17, 0.05, 0.5, 0.42, "#e8588a", bevel=0.02, ry=-math.degrees(a))
    m.box(0.2, 0.87, 0.1, 0.4, 0.03, 0.3, "#d8202c")
    m.cyl(-0.2, 0.86, 0.1, 0.06, 0.2, "#ffffff", r2=0.075, seg=10)


def vending(m):
    m.box(0, 1.0, 0, 1.1, 2.0, 0.8, "#d8202c", bevel=0.05)
    m.box(-0.12, 1.2, 0.4, 0.72, 1.25, 0.04, "#fff6e4", "glow")
    for r in range(4):
        for c in range(4):
            m.cyl(-0.39 + c * 0.18, 0.68 + r * 0.3, 0.45, 0.055, 0.19, ["#2fa84a", "#ff8a2a", "#3a7ad8", "#ffd23a"][(r + c) % 4], seg=8)
    m.box(0.4, 1.25, 0.41, 0.2, 0.5, 0.03, "#14181f")
    m.box(0.4, 1.4, 0.43, 0.13, 0.08, 0.02, "#54ffb0", "glow")
    m.box(-0.1, 0.3, 0.41, 0.6, 0.2, 0.03, "#14181f")


def planter(m):
    m.box(0, 0.3, 0, 1.4, 0.6, 0.6, "#e8e0e4", bevel=0.05)
    for i in range(12):
        m.tube([(rnd(m, -0.5, 0.5), 0.55, rnd(m, -0.15, 0.15)), (rnd(m, -0.7, 0.7), 1.1, rnd(m, -0.3, 0.3)), (rnd(m, -0.9, 0.9), 1.3, rnd(m, -0.45, 0.45))], [0.05, 0.07, 0.005], LEAF if i % 2 else LEAF3, seg=4)


def escalator(m):
    m.box(0, 2.6, -1, 2.0, 0.6, 9.6, "#8a929c", "metal", rx=32)
    for i in range(16):
        m.box(0, 0.35 + i * 0.33, 2.9 - i * 0.53, 1.4, 0.12, 0.5, "#3a4048", "metal")
    for x in (1, -1):
        m.box(x * 0.95, 3.4, -1, 0.06, 1.0, 9.6, "#c4f0ff", "window", rx=32)
        m.box(x * 0.95, 3.95, -1, 0.14, 0.1, 9.8, "#1c1c22", rx=32, bevel=0.03)


PACK = ["#ff5a3a", "#ffd23a", "#3ac46a", "#3a8ad8", "#ff4fa0", "#ffffff", "#ff8a2a", "#8a5ad8"]


def shelf(m):
    m.box(0, 0.95, 0, 2.6, 1.9, 0.12, "#e8ecef")
    for s in (1, -1):
        for r in range(4):
            y = 0.2 + r * 0.46
            m.box(0, y, s * 0.26, 2.6, 0.05, 0.42, "#c4ccd4", "metal")
            m.box(0, y - 0.0, s * 0.475, 2.6, 0.07, 0.02, "#d8263c" if r % 2 else "#ffd23a")
            for c in range(11):
                h = 0.22 + 0.1 * ((c * 7 + r * 3) % 3) / 2
                m.box(-1.17 + c * 0.234, y + 0.03 + h / 2, s * 0.3, 0.19, h, 0.26, PACK[(c // 2 + r * 3 + (s > 0)) % 8])
    m.box(0, 2.0, 0, 2.6, 0.22, 0.2, "#d8263c", bevel=0.02)
    m.box(0, 2.0, 0.11, 1.4, 0.1, 0.02, "#ffffff", "glow")


def freezer(m):
    m.box(0, 1.1, 0, 3.0, 2.2, 0.8, "#e8f0f4", bevel=0.04)
    for i in range(3):
        m.box(-0.98 + i * 0.98, 1.12, 0.41, 0.88, 1.8, 0.04, "#a8f0ff", "glow")
        for r in range(4):
            for c in range(4):
                m.box(-1.28 + i * 0.98 + c * 0.2, 0.5 + r * 0.42, 0.45, 0.13, 0.27, 0.06, PACK[(c + r * 3 + i) % 8])
        m.box(-0.58 + i * 0.98, 1.1, 0.5, 0.04, 0.7, 0.05, STEEL, "metal")
    m.box(0, 2.35, 0.05, 3.0, 0.3, 0.7, "#2f8ad8", bevel=0.03)


def cashier(m):
    m.box(0, 0.5, 0, 3.4, 1.0, 0.9, "#d8263c", bevel=0.04)
    m.box(0, 1.04, 0, 3.6, 0.08, 1.05, "#f4f0e8", bevel=0.02)
    m.box(-0.7, 1.35, 0, 0.6, 0.45, 0.1, "#1c2028", bevel=0.02, rx=-12)
    m.box(-0.7, 1.35, 0.06, 0.5, 0.35, 0.02, "#54ffb0", "glow", rx=-12)
    for i in range(8):
        m.box(0.3 + (i % 4) * 0.28, 1.2 + (i // 4) * 0.2, 0.28, 0.2, 0.16, 0.12, PACK[i])
    m.box(0, 2.9, -0.6, 3.6, 0.7, 0.14, "#ffd23a")
    m.box(0, 2.9, -0.5, 2.2, 0.3, 0.04, "#d8263c")


def locker(m):
    for i in range(4):
        m.box(-1.05 + i * 0.7, 1.05, 0, 0.67, 2.1, 0.5, "#6a8478" if i % 2 else "#5a7468", bevel=0.02)
        for k in range(4):
            m.box(-1.05 + i * 0.7, 1.72 - k * 0.07, 0.26, 0.36, 0.025, 0.02, "#2a3a34")
        m.box(-0.82 + i * 0.7, 1.05, 0.27, 0.04, 0.14, 0.04, STEEL, "metal")
    m.box(-0.35, 1.05, 0.42, 0.62, 2.0, 0.03, "#4a6458", ry=30)


def school_desk(m):
    m.box(0, 0.76, 0, 1.25, 0.06, 0.6, "#b8864a", bevel=0.015)
    m.box(0, 0.62, 0, 1.15, 0.16, 0.5, "#8a5a2a")
    for x in (1, -1):
        for z in (0.24, -0.24):
            m.box(x * 0.56, 0.36, z, 0.05, 0.74, 0.05, "#5a3a20")
    m.box(0, 0.45, -0.75, 1.1, 0.05, 0.34, "#a8743a")
    m.box(0, 0.78, -0.92, 1.1, 0.36, 0.04, "#a8743a")
    for x in (1, -1):
        m.box(x * 0.48, 0.4, -0.75, 0.05, 0.8, 0.36, "#5a3a20")
    m.box(0.25, 0.81, 0.02, 0.24, 0.04, 0.3, "#d8303a", ry=14)


def blackboard(m):
    m.box(0, 1.9, 0, 4.4, 1.9, 0.08, "#24483a")
    for s in (1, -1):
        m.box(0, 1.9 + s * 0.98, 0.02, 4.6, 0.1, 0.14, WOOD)
        m.box(s * 2.25, 1.9, 0.02, 0.1, 2.0, 0.14, WOOD)
    for i in range(4):
        m.box(rnd(m, -0.6, -0.3), 2.5 - i * 0.36, 0.05, rnd(m, 1.8, 3.0), 0.05, 0.01, "#e8f4e8", rz=rnd(m, -1, 1))


def bookshelf(m):
    m.box(0, 1.2, -0.18, 2.2, 2.4, 0.05, DWOOD)
    for x in (1, -1):
        m.box(x * 1.1, 1.2, 0, 0.07, 2.4, 0.42, WOOD)
    for r in range(5):
        m.box(0, 0.05 + r * 0.57, 0, 2.2, 0.06, 0.42, WOOD)
        if r < 4:
            x = -1.0
            while x < 0.95:
                w, h = rnd(m, 0.05, 0.1), rnd(m, 0.32, 0.46)
                m.box(x + w / 2, 0.08 + r * 0.57 + h / 2, 0.02, w * 0.92, h, 0.28, m.rng.choice(["#8a2f2f", "#2f5a8a", "#3a6a3a", "#c4a24a", "#5a3a6a"]))
                x += w


def office_desk(m):
    m.box(0, 0.76, 0, 2.2, 0.07, 1.0, "#f0ecf8", bevel=0.02)
    for x in (1, -1):
        m.box(x * 1.02, 0.38, 0, 0.06, 0.76, 0.9, "#5a607e")
    m.box(0, 0.5, 0.42, 2.0, 0.5, 0.05, "#4a5078")
    for x in (-0.45, 0.45):
        m.box(x, 1.2, 0.1, 0.8, 0.48, 0.05, "#14182a", bevel=0.01)
        m.box(x, 1.2, 0.13, 0.74, 0.42, 0.02, "#54e0ff" if x > 0 else "#ff5f7a", "glow")
        m.cyl(x, 0.8, 0.08, 0.03, 0.2, DARK, seg=6)
    m.cyl(0.95, 0.8, -0.2, 0.05, 0.13, "#ffffff", seg=10)
    m.box(0, 1.0, -0.95, 0.6, 0.7, 0.08, "#2a2e48", bevel=0.03)
    m.box(0, 0.55, -0.75, 0.6, 0.08, 0.55, "#2a2e48", bevel=0.03)


def server_rack(m):
    m.box(0, 1.25, 0, 1.2, 2.5, 0.9, "#1a1e30", bevel=0.03)
    for i in range(10):
        m.box(0, 0.3 + i * 0.22, 0.46, 1.05, 0.17, 0.03, "#2c3250", "metal")
        for k in range(5):
            m.box(-0.4 + k * 0.1, 0.3 + i * 0.22, 0.485, 0.05, 0.04, 0.01, ["#54ffb0", "#ff5f7a", "#54e0ff"][(i * 3 + k) % 3], "glow")


def holo_panel(m):
    m.box(0, 0.9, 0, 2.6, 1.5, 0.03, "#1a4a7a", "window")
    m.box(0, 1.68, 0, 2.7, 0.06, 0.05, "#54e0ff", "glow")
    m.box(0, 0.12, 0, 2.7, 0.06, 0.05, "#54e0ff", "glow")
    for i in range(6):
        h = 0.2 + 0.7 * ((i * 5) % 7) / 7
        m.box(-0.95 + i * 0.26, 0.25 + h / 2, 0.03, 0.17, h, 0.02, "#ff4fa0" if i % 2 else "#54e0ff", "glow")
    m.ring(0.85, 1.0, 0.03, 0.3, 0.035, "#ffd23a", "glow", rx=90, arc=0.75, seg=20, tube=5)


def turnstile(m):
    for x in (-0.9, 0.9):
        m.box(x, 0.55, 0, 0.32, 1.1, 1.7, "#dfe6ea", bevel=0.07)
        m.box(x, 1.12, 0.2, 0.26, 0.04, 0.9, "#1c2430")
        m.box(x, 1.15, 0.45, 0.17, 0.02, 0.2, "#54e0ff", "glow")
        m.box(x, 0.8, 0.86, 0.18, 0.18, 0.02, "#ff3b3b", "glow")
    m.box(0, 0.75, 0, 1.4, 0.6, 0.04, "#ffb0b0", "window")


def mrt_train(m):
    m.box(0, 2.0, 0, 2.7, 3.1, 19, "#e4eaee", bevel=0.25)
    m.box(-1.37, 2.4, 0, 0.05, 0.9, 18, "#1c2834", "metal")
    m.box(1.37, 2.4, 0, 0.05, 0.9, 18, "#1c2834", "metal")
    for x in (1, -1):
        m.box(x * 1.38, 1.3, 0, 0.04, 0.26, 18.4, "#2f6ac4")
        m.box(x * 1.38, 1.08, 0, 0.04, 0.1, 18.4, "#3fd0ff", "glow")
        for i in range(5):
            m.box(x * 1.39, 1.9, -7.4 + i * 3.7, 0.04, 2.3, 1.4, "#fff2d0", "glow")
            m.box(x * 1.41, 1.9, -7.4 + i * 3.7, 0.04, 2.3, 0.08, "#4a5660")
    m.box(0, 2.5, 9.5, 2.2, 1.1, 0.1, "#141c26", "metal", bevel=0.03)
    for x in (1, -1):
        m.box(x * 0.85, 1.0, 9.52, 0.5, 0.14, 0.06, "#fff6e0", "glow")


def reactor(m):
    m.cyl(0, 0, 0, 3.4, 0.7, "#2c3050", "metal", seg=24)
    m.cyl(0, 0.7, 0, 1.2, 7.6, "#ff4fa0", "glow", seg=20)
    for i in range(4):
        m.ring(0, 1.6 + i * 1.9, 0, 2.2 + 0.4 * (i % 2), 0.2, "#c4ccf0", "metal", seg=30)
    for i in range(6):
        a = i / 6 * math.tau
        m.tube([(math.cos(a) * 3.1, 0.5, math.sin(a) * 3.1), (math.cos(a) * 3.3, 4, math.sin(a) * 3.3), (math.cos(a) * 1.4, 8.6, math.sin(a) * 1.4)], 0.19, "#4a5078", "metal")
    m.cyl(0, 8.2, 0, 1.8, 0.8, "#2c3050", "metal", seg=24)


# ------------------------------------------------------------ fair, cemetery, festival
def balloon_booth(m):
    m.box(0, 1.4, -0.9, 3.6, 2.8, 0.1, "#2f4bd8")
    m.box(0, 0.5, 0.6, 3.6, 1.0, 0.5, "#ff3b5a", bevel=0.03)
    for r in range(4):
        for c in range(7):
            m.ball(-1.44 + c * 0.48, 0.9 + r * 0.5, -0.75, 0.2, PACK[(r * 2 + c) % 8], s=(0.9, 1.1, 0.9), seg=8, rings=6)
    m.box(0, 3.0, 0, 4.0, 0.1, 2.4, "#ffd23a", rx=10)
    for i in range(9):
        m.ball(-1.8 + i * 0.45, 2.85, 1.2, 0.07, "#fff0a0" if i % 2 else "#ff4fa0", "glow", seg=7, rings=5)


def lampion_pole(m):
    m.cyl(0, 0, 0, 0.07, 4.6, "#5a4030", seg=8)
    m.tube([(-1.5, 4.2, 0), (0, 4.4, 0), (1.5, 4.2, 0)], 0.04, "#5a4030", seg=6)
    for x, c in ((-1.4, "#ff3b3b"), (0, "#ffcf3a"), (1.4, "#ff4fa0")):
        m.ball(x, 3.75 + (0.1 if x == 0 else 0), 0.05, 0.3, c, "glow", s=(1, 0.85, 1), seg=12)
        m.cyl(x, 3.98 + (0.1 if x == 0 else 0), 0.05, 0.12, 0.07, GOLD, "metal", seg=8)
        m.cyl(x, 3.3 + (0.1 if x == 0 else 0), 0.05, 0.01, 0.2, "#ffd23a", r2=0.03, seg=6)


def ferris_wheel(m):
    for z in (1.2, -1.2):
        m.ring(0, 11, z, 9, 0.16, "#ff4fa0", "glow", rx=90, seg=48, tube=6)
        m.ring(0, 11, z, 5, 0.1, "#ffd23a", "glow", rx=90, seg=36, tube=5)
        for i in range(12):
            a = i / 12 * math.tau
            m.tube([(0, 11, z), (math.cos(a) * 9, 11 + math.sin(a) * 9, z)], 0.09, "#e8e4f4", "metal", seg=5)
        for x in (1, -1):
            m.tube([(x * 5, 0, z * 2), (0, 11, z)], 0.3, "#3a4a8a", seg=8)
    m.cyl(0, 11, -1.8, 0.8, 3.6, GOLD, "metal", rx=90, seg=18)
    for i in range(12):
        a = i / 12 * math.tau
        x, y = math.cos(a) * 9, 11 + math.sin(a) * 9
        m.box(x, y - 1.1, 0, 1.3, 1.1, 1.7, PACK[i % 5], bevel=0.12)
        m.box(x, y - 0.1, 0, 1.5, 0.16, 1.9, "#fff6e4", bevel=0.04)


def carousel(m):
    m.cyl(0, 0, 0, 4.2, 0.45, "#ffc21a", seg=32)
    m.cyl(0, 0.45, 0, 1.0, 3.6, "#fff0d8", seg=16)
    for i in range(16):
        a = (i + 0.5) / 16 * math.tau
        m.tube([(math.cos(a) * 4.3, 3.9, math.sin(a) * 4.3), (0, 6, 0)], [0.86, 0.12], "#ff4f7a" if i % 2 else "#fff0d8", seg=5)
        m.ball(math.cos(a) * 4.5, 3.6, math.sin(a) * 4.5, 0.15, "#fff0a0" if i % 2 else "#54e0ff", "glow", seg=7, rings=5)
    for i in range(8):
        a = i / 8 * math.tau
        x, z = math.cos(a) * 3, math.sin(a) * 3
        m.cyl(x, 0.45, z, 0.05, 3.5, GOLD, "metal", seg=6)
        with m.at(x, 1.5 + 0.3 * (i % 2), z, ry=-math.degrees(a)):
            m.tube([(0, 0, -0.6), (0, 0.08, 0), (0, 0.08, 0.5), (0, 0.7, 0.85)], [0.25, 0.33, 0.3, 0.17], "#f8f4ff" if i % 2 else "#5a3a8a", seg=9)
            m.ball(0, 0.8, 1.05, 0.2, "#f8f4ff" if i % 2 else "#5a3a8a", s=(0.8, 0.8, 1.6), seg=9)
            for lx, lz in ((0.16, -0.45), (-0.16, -0.45), (0.16, 0.42), (-0.16, 0.42)):
                m.tube([(lx, 0, lz), (lx, -0.75, lz + 0.15)], [0.09, 0.05], "#f8f4ff" if i % 2 else "#5a3a8a", seg=5)
            m.box(0, 0.36, 0, 0.42, 0.14, 0.5, "#ff3b5a", bevel=0.04)


def ghost_house(m):
    m.box(0, 3.4, -2, 11, 6.8, 5, "#3a2a4a")
    m.slab([(-6, 6.6), (6, 6.6), (4, 9), (1, 8), (0, 10.4), (-1.6, 8.2), (-4, 9.4)], 5.4, "#1f1428", z=-2)
    m.ball(0, 5.4, 0.6, 1.7, "#e8e4d8", s=(1, 1.1, 0.6), seg=18)
    for x in (1, -1):
        m.ball(x * 0.65, 5.7, 1.5, 0.42, "#ff3b2a", "glow", s=(1, 1, 0.4))
        for y in (2.2, 5.0):
            m.box(x * 4, y, 0.55, 1.5, 1.6, 0.1, "#7affb0", "glow")
            m.box(x * 4, y, 0.62, 0.12, 1.7, 0.08, "#1f1428")
            m.box(x * 4, y, 0.62, 1.6, 0.12, 0.08, "#1f1428")
    m.box(0, 1.7, 0.6, 2.6, 3.4, 0.12, "#0a060e")
    for i in range(7):
        m.cyl(-1.1 + i * 0.37, 3.4, 0.7, 0.16, 0.65, "#e8e4d8", r2=0.01, rx=180, seg=6)


def gravestone(m):
    m.box(0, 0.08, -0.6, 1.0, 0.16, 2.1, "#7a7c74", bevel=0.03)
    m.box(0, 0.2, -0.6, 0.6, 0.12, 1.7, "#4a4034")
    m.slab([(-0.36, 0), (0.36, 0), (0.36, 0.8), (0.2, 1.06), (0, 1.16), (-0.2, 1.06), (-0.36, 0.8)], 0.15, "#a8a99c", z=0.35, y=0.05, rz=rnd(m, -4, 4))
    m.box(0, 0.75, 0.44, 0.42, 0.04, 0.01, "#4a4c44")
    m.box(0, 0.62, 0.44, 0.34, 0.04, 0.01, "#4a4c44")
    m.ball(0.2, 0.22, 0.3, 0.12, "#4a6a3a", s=(1.6, 0.4, 1), seg=8)


def tomb(m):
    for i, (w, h) in enumerate(((3.0, 0.3), (2.5, 0.35), (2.0, 0.4))):
        m.box(0, [0.15, 0.47, 0.85][i], 0, w, h, w * 1.35, ["#8a8c84", "#a4a698", "#c4c4b4"][i], bevel=0.03)
    for x in (1, -1):
        for z in (1.7, -1.7):
            m.cyl(x * 1.35, 0, z, 0.1, 2.7, "#d8d4c4", seg=9)
    m.box(0, 2.95, 0, 3.4, 0.6, 4.2, "#6a3a30", taper=0.3)
    m.slab([(-0.26, 0), (0.26, 0), (0.3, 0.6), (0, 0.9), (-0.3, 0.6)], 0.13, "#e8e4d4", y=1.0, z=1.0)


def branchy(m, h, trunk, spread, n, r0, seed_dir=0):
    m.tube([(0, 0, 0), (0.12 * h * 0.1, h * 0.35, 0.04), (-0.05 * h * 0.3, h * 0.7, 0), (0, h, 0.05)], [r0, r0 * 0.75, r0 * 0.55, r0 * 0.25], trunk, seg=9)
    tips = []
    for i in range(n):
        a = i / n * math.tau + rnd(m, -0.3, 0.3) + seed_dir
        y = h * rnd(m, 0.5, 0.95)
        l = spread * rnd(m, 0.7, 1.1)
        t = (math.cos(a) * l, y + l * rnd(m, 0.25, 0.6), math.sin(a) * l)
        m.tube([(0, y, 0), (t[0] * 0.5, y + l * 0.12, t[2] * 0.5), t], [r0 * 0.42, r0 * 0.28, r0 * 0.06], trunk, seg=6)
        tips.append(t)
    return tips


def kamboja(m):
    for t in branchy(m, 2.4, "#8a8478", 1.3, 8, 0.2):
        for k in range(5):
            m.tube([t, (t[0] + rnd(m, -0.45, 0.45), t[1] + rnd(m, 0, 0.4), t[2] + rnd(m, -0.45, 0.45))], [0.09, 0.01], LEAF2, seg=4)
        for k in range(3):
            m.ball(t[0] + rnd(m, -0.25, 0.25), t[1] + rnd(m, 0.1, 0.35), t[2] + rnd(m, -0.25, 0.25), 0.09, "#fff8e0" if k else "#ffd86a", s=(1, 0.6, 1), seg=6, rings=4)


def dead_tree(m):
    for t in branchy(m, 4.6, "#3a332c", 2.0, 9, 0.32):
        for k in range(3):
            m.tube([t, (t[0] * 1.2 + rnd(m, -0.5, 0.5), t[1] + rnd(m, 0.2, 0.9), t[2] * 1.2 + rnd(m, -0.5, 0.5))], [0.03, 0.004], "#3a332c", seg=4)


def iron_fence(m):
    for i in range(13):
        m.cyl(-3 + i * 0.5, 0, 0, 0.028, 1.9, "#1c2024", "metal", seg=5)
        m.cyl(-3 + i * 0.5, 1.9, 0, 0.055, 0.2, "#1c2024", "metal", r2=0.003, seg=5)
    for y in (0.35, 1.6):
        m.box(0, y, 0, 6.2, 0.06, 0.06, "#1c2024", "metal")


def gapura(m):
    for x in (1, -1):
        m.box(x * 5.4, 0.4, 0, 2.2, 0.8, 2.0, "#8a7a68", bevel=0.05)
        m.box(x * 5.4, 3.0, 0, 1.4, 4.6, 1.3, "#c4523a", bevel=0.04)
        for i in range(3):
            m.box(x * 5.4, 1.6 + i * 1.3, 0.67, 1.0, 0.7, 0.06, GOLD, bevel=0.02)
        m.box(x * 5.4, 5.6, 0, 2.0, 0.5, 1.8, "#e8d8b8", bevel=0.04)
        m.cyl(x * 5.4, 5.85, 0, 0.7, 1.5, "#c4523a", r2=0.06, seg=4, smooth=False)
    m.box(0, 6.4, 0, 9.6, 1.1, 0.6, "#0e6a4a", bevel=0.05)
    m.box(0, 6.4, 0.33, 7.0, 0.42, 0.04, "#ffe9a0", "glow")
    m.slab([(-5.6, 0), (5.6, 0), (4.4, 0.8), (1.4, 1.2), (0, 2.0), (-1.4, 1.2), (-4.4, 0.8)], 1.0, "#6a2f24", y=7.0)


def beringin(m):
    m.tube([(0, 0, 0), (0.2, 2, 0), (0, 4.4, 0.1)], [1.5, 1.1, 1.0], "#4a3a2a", seg=12)
    for i in range(16):
        a = i / 16 * math.tau
        r = rnd(m, 0.9, 1.5)
        m.tube([(math.cos(a) * r * 1.3, 0, math.sin(a) * r * 1.3), (math.cos(a) * r * 0.8, 2.2, math.sin(a) * r * 0.8), (math.cos(a) * 0.7, 4.6, math.sin(a) * 0.7)], [0.28, 0.16, 0.22], "#5a4630", seg=6)
    for i in range(26):
        a, r = i * 2.399, 0.9 + 3.6 * math.sqrt(i / 26)
        m.foliage(math.cos(a) * r, 6.2 + rnd(m, -0.5, 1.4) - r * 0.18, math.sin(a) * r, rnd(m, 1.4, 2.0), [LEAF2, "#2a5c2f", LEAF][i % 3], s=(1, 0.72, 1), leaves=34)
    for i in range(30):
        a, r = i * 1.7, rnd(m, 1.6, 4.4)
        y = 5.6 - r * 0.15
        m.tube([(math.cos(a) * r, y, math.sin(a) * r), (math.cos(a) * r * 1.02, y - rnd(m, 1.4, 4.6), math.sin(a) * r)], [0.035, 0.012], "#6a5a40", seg=4)


def umbul(m):
    m.tube([(0, 0, 0), (0.05, 3, 0), (0.3, 5.4, 0), (0.95, 6.3, 0)], [0.05, 0.045, 0.035, 0.015], "#c4a868", seg=6)
    c = m.rng.choice(["#ff3b5a", "#ffd23a", "#2fa8d8"])
    m.slab([(0.08, 1.7), (0.75, 1.9), (0.85, 3.4), (1.1, 4.8), (0.95, 6.1), (0.36, 5.4), (0.12, 3.2)], 0.03, c)
    m.slab([(0.2, 2.2), (0.55, 2.3), (0.68, 3.5), (0.85, 4.7), (0.5, 4.8), (0.28, 3.3)], 0.045, "#fff6e4")


def ondel_statue(m):
    m.box(0, 0.25, 0, 2.2, 0.5, 1.8, "#8a7a68", bevel=0.05)
    with m.at(0, 0.4, 0, s=2.0):
        ondel(m, "#fff4e8", "#d8206a", "#ffd23a")


# ------------------------------------------------------------ Java
def pillar_java(m):
    m.box(0, 0.25, 0, 1.0, 0.5, 1.0, "#4a4440", bevel=0.05)
    m.box(0, 2.5, 0, 0.42, 4.2, 0.42, "#6a2f1c", bevel=0.05)
    for y in (0.75, 2.6, 4.3):
        m.box(0, y, 0, 0.52, 0.34, 0.52, GOLD, "metal", bevel=0.04)
    m.box(0, 4.75, 0, 1.3, 0.24, 1.3, "#8a4a24", bevel=0.04)
    m.box(0, 5.0, 0, 1.8, 0.2, 1.8, GOLD, "metal", bevel=0.03)


def joglo(m):
    m.box(0, 0.35, 0, 13, 0.7, 11, "#8a7c6c", bevel=0.06)
    for x in (-5, -1.8, 1.8, 5):
        for z in (-4, 4):
            m.cyl(x, 0.7, z, 0.17, 3.6, "#5a2f1c", seg=9)
            m.cyl(x, 0.7, z, 0.27, 0.3, GOLD, "metal", seg=9)
    m.box(0, 4.8, 0, 14.4, 1.1, 12.2, "#7a3a24", taper=0.62)
    m.box(0, 6.6, 0, 8.4, 2.6, 6.8, "#8a4228", taper=0.36)
    m.box(0, 8.0, 0, 3.6, 0.3, 0.5, GOLD, "metal", bevel=0.05)
    m.box(0, 2.3, -3.9, 9.4, 3.2, 0.12, "#4a2616")
    for i in range(5):
        m.box(-3.6 + i * 1.8, 2.4, -3.8, 1.3, 2.4, 0.05, "#ffc878", "glow")
        m.box(-3.6 + i * 1.8, 2.4, -3.76, 0.1, 2.4, 0.05, "#4a2616")


def lantern_java(m):
    m.box(0, 0.2, 0, 0.6, 0.4, 0.6, "#4a4440", bevel=0.04)
    m.cyl(0, 0.4, 0, 0.07, 1.5, "#5a3a24", seg=8)
    m.cyl(0, 1.9, 0, 0.24, 0.5, "#ffcf7a", "glow", seg=6, smooth=False)
    for i in range(6):
        a = i / 6 * math.tau
        m.box(math.cos(a) * 0.25, 2.15, math.sin(a) * 0.25, 0.035, 0.54, 0.035, "#2a1a10")
    m.cyl(0, 2.42, 0, 0.42, 0.3, "#6a2f1c", r2=0.05, seg=6, smooth=False)
    m.ball(0, 2.75, 0, 0.06, GOLD, "metal", seg=7)


def gamelan(m):
    """Carved gong rack and bonang row: low, wide and very Javanese, so it doubles as cover."""
    m.box(0, 0.34, 0.1, 2.3, 0.5, 0.62, "#6a2f1c", bevel=0.05)
    m.box(0, 0.34, 0.43, 1.9, 0.26, 0.03, GOLD, "metal", bevel=0.01)
    for i in range(6):
        x = -0.92 + i * 0.37
        with m.at(x, 0, 0.1):
            m.lathe([(0.13, 0.58), (0.17, 0.6), (0.16, 0.74), (0.07, 0.77), (0.05, 0.83), (0.005, 0.84)], "#d8a040", "metal", seg=14)
    for x in (1, -1):
        m.box(x * 1.05, 0.72, -0.32, 0.12, 1.44, 0.14, "#7a3a20", bevel=0.03)
        m.ball(x * 1.05, 1.5, -0.32, 0.09, GOLD, "metal", seg=10)
    m.box(0, 1.4, -0.32, 2.3, 0.12, 0.14, "#7a3a20", bevel=0.03)
    for x, r in ((-0.5, 0.4), (0.48, 0.33)):
        m.cyl(x, 0.88, -0.36, r, 0.09, "#c08a30", "metal", rx=90, seg=22)
        m.ball(x, 0.88, -0.26, r * 0.26, "#e8b860", "metal", s=(1, 1, 0.6), seg=12)


def gunungan(m):
    m.box(0, 0.15, 0, 1.2, 0.3, 0.7, "#4a4440", bevel=0.04)
    with m.at(0, 0.3, 0, s=(1.5, 1.5, 1.8)):
        gunungan_shape(m)


# ------------------------------------------------------------ nature
def tree(m):
    for t in branchy(m, 3.4, "#5a4632", 1.5, 7, 0.24):
        m.foliage(*t, rnd(m, 1.0, 1.35), LEAF if t[0] > 0 else LEAF2, leaves=60)
    m.foliage(0, 4.4, 0, 1.45, LEAF3, leaves=80)


def jungle_tree(m):
    h = 9.5
    m.tube([(0, 0, 0), (0.15, h * 0.4, 0.1), (-0.1, h, 0)], [0.62, 0.42, 0.26], "#5a4a34", seg=9)
    for i in range(5):
        a = i / 5 * math.tau
        m.tube([(math.cos(a) * 1.3, -0.05, math.sin(a) * 1.3), (math.cos(a) * 0.5, 0.7, math.sin(a) * 0.5), (0, 2.2, 0)], [0.1, 0.25, 0.3], "#4a3c2a", seg=6)
    for i in range(11):
        a, r = i * 2.4, 0.5 + 2.4 * math.sqrt(i / 11)
        m.foliage(math.cos(a) * r, h + 0.9 - r * 0.32, math.sin(a) * r, rnd(m, 1.3, 1.9), [LEAF, LEAF2, "#4f9a44"][i % 3], s=(1, 0.66, 1), leaves=44)
    for i in range(5):
        a = i * 1.4
        m.tube([(math.cos(a) * 1.6, h, math.sin(a) * 1.6), (math.cos(a) * 1.2, h * 0.6, math.sin(a) * 1.2), (math.cos(a) * 0.5, h * 0.34, math.sin(a) * 0.5)], 0.035, "#5a7a3a", seg=4)


def palm(m):
    m.tube([(0, 0, 0), (0.25, 2, 0), (0.7, 4.4, 0.1), (1.3, 6.4, 0.2)], [0.26, 0.19, 0.16, 0.13], "#9a8058", seg=9)
    for i in range(10):
        m.ring(0.03 + i * i * 0.0125, 0.5 + i * 0.6, 0.02 * i, 0.2 - i * 0.006, 0.022, "#7a6444", seg=10, tube=4)
    for i in range(11):
        a = i / 11 * math.tau
        dx, dz = math.cos(a), math.sin(a)
        pts = [(1.3 + dx * 2.6 * t, 6.45 + 0.75 * math.sin(t * 2.4) - 1.5 * t * t, 0.2 + dz * 2.6 * t) for t in (0, 0.25, 0.5, 0.75, 1)]
        for p, q, w in zip(pts, pts[1:], (0.34, 0.42, 0.36, 0.16)):
            px, pz = -dz * w, dx * w
            m.tube([p, ((p[0] + q[0]) / 2 + px, (p[1] + q[1]) / 2 - 0.18, (p[2] + q[2]) / 2 + pz)], [0.06, 0.004], LEAF, seg=3)
            m.tube([p, ((p[0] + q[0]) / 2 - px, (p[1] + q[1]) / 2 - 0.18, (p[2] + q[2]) / 2 - pz)], [0.06, 0.004], LEAF2, seg=3)
        m.tube(pts, [0.05, 0.12, 0.13, 0.09, 0.004], LEAF3 if i % 2 else LEAF, seg=4)
    for i in range(4):
        m.ball(1.3 + math.cos(i * 1.6) * 0.2, 6.25, 0.2 + math.sin(i * 1.6) * 0.2, 0.16, "#6a8a3a", seg=8, rings=6)


def banana(m):
    m.tube([(0, 0, 0), (0.05, 1.3, 0), (0, 2.3, 0)], [0.2, 0.16, 0.1], "#8aa05a", seg=8)
    for i in range(8):
        a = i * 0.8
        dx, dz = math.cos(a), math.sin(a)
        with m.at(0, 2.2, 0, ry=-math.degrees(a)):
            m.slab([(0, 0), (0.6, 0.34), (1.5, 0.36), (2.1, 0.02), (1.5, -0.32), (0.6, -0.26)], 0.03, LEAF3 if i % 2 else LEAF, rx=70, rz=28 - (i % 3) * 20)


def bamboo(m):
    for i in range(9):
        a, r = i * 2.4, 0.13 * math.sqrt(i) + 0.08
        x, z = math.cos(a) * r * 2, math.sin(a) * r * 2
        h = rnd(m, 4.6, 7.4)
        lx, lz = rnd(m, -0.7, 0.7), rnd(m, -0.7, 0.7)
        m.tube([(x, 0, z), (x + lx * 0.3, h * 0.5, z + lz * 0.3), (x + lx, h, z + lz)], [0.07, 0.06, 0.025], "#8ab04a" if i % 2 else "#a8b85a", seg=6)
        for k in range(5):
            t = 0.55 + k * 0.1
            m.tube([(x + lx * t, h * t, z + lz * t), (x + lx * t + rnd(m, -0.6, 0.6), h * t + rnd(m, -0.25, 0.2), z + lz * t + rnd(m, -0.6, 0.6))], [0.07, 0.004], LEAF3, seg=3)


def fern(m):
    for i in range(10):
        a = i / 10 * math.tau + rnd(m, -0.2, 0.2)
        l = rnd(m, 0.55, 0.95)
        dx, dz = math.cos(a) * l, math.sin(a) * l
        m.tube([(0, 0, 0), (dx * 0.45, l * 0.62, dz * 0.45), (dx, l * 0.38, dz)], [0.03, 0.085, 0.004], [LEAF, LEAF3, LEAF2][i % 3], seg=4)


def rock(m): [m.rockball(0, 0.4, 0, 0.95, "#6a665c", (1.2, 0.8, 1), 0.16), m.rockball(0.9, 0.2, 0.3, 0.45, "#5a564c")]


def mossy_rock(m):
    m.rockball(0, 0.42, 0, 0.92, "#6a6c5c", (1.2, 0.78, 1), 0.14)
    m.foliage(0, 0.8, 0, 0.74, "#5a8a3a", s=(1.2, 0.42, 1), leaves=50)
    m.rockball(-0.95, 0.2, 0.3, 0.42, "#565a4a")


def mushroom(m):
    for x, z, h, r in ((0, 0, 0.75, 0.42), (0.42, 0.2, 0.45, 0.25), (-0.35, 0.28, 0.36, 0.2)):
        m.cyl(x, 0, z, 0.075 * h * 2, h, "#e8f4e0", r2=0.05, seg=8)
        m.ball(x, h, z, r, "#54ffc4", "glow", s=(1, 0.5, 1), seg=12, rings=7)


def mangrove(m):
    for t in branchy(m, 3.2, "#5a4a38", 1.5, 7, 0.17):
        m.foliage(*t, rnd(m, 0.8, 1.15), "#4a7a3a", s=(1, 0.65, 1), leaves=46)
    for i in range(10):
        a = i / 10 * math.tau
        r = rnd(m, 0.9, 1.6)
        m.tube([(math.cos(a) * r, -0.6, math.sin(a) * r), (math.cos(a) * r * 0.7, 0.7, math.sin(a) * r * 0.7), (0, 1.3, 0)], [0.05, 0.06, 0.09], "#5a4a38", seg=5)


def hill(m):
    m.rockball(0, 2, 0, 13, "#4f6a48", (1.4, 1.15, 1), 0.07, 3)
    m.rockball(9, 0, 3, 8, "#46603f", (1.3, 1.2, 1), 0.07, 3)


def log_pile(m):
    for x, y in ((-0.62, 0.3), (0, 0.3), (0.62, 0.3), (-0.31, 0.83), (0.31, 0.83)):
        m.cyl(x, y, -1.3, 0.3, 2.6, "#7a5a3a", rx=90, seg=10)
        for z in (1.31, -1.32):
            m.cyl(x, y, z, 0.25, 0.012, "#d8b480", rx=90, seg=10)


def crystal(m):
    for i in range(6):
        a = i * 1.1
        m.cyl(math.cos(a) * 0.3 * (i > 0), 0, math.sin(a) * 0.3 * (i > 0), 0.2 - i * 0.012, 1.8 - i * 0.2, "#54f0d8" if i % 2 else "#a87aff", "glow", r2=0.01, rz=rnd(m, -26, 26), rx=rnd(m, -26, 26), seg=5, smooth=False)


def float_rock(m):
    m.rockball(0, 0, 0, 1.1, "#5a4a7a", (1.3, 0.6, 1.1), 0.12)
    m.cyl(0, 0, 0, 0.95, 1.9, "#4a3a6a", r2=0.05, rx=180, seg=7, smooth=False)
    m.foliage(0, 0.4, 0, 0.92, "#5a9a7a", s=(1.25, 0.35, 1.05), leaves=46)


# ------------------------------------------------------------ regional houses
def curved_house(m, wall, roof, trim, w=5.2, d=9, lift=3.2, stilts=1.6):
    for x in (1, -1):
        for z in (-3, -1, 1, 3):
            m.cyl(x * w * 0.42, 0, z * d / 9, 0.16, stilts + 0.2, DWOOD, seg=8)
    m.box(0, stilts + 1.2, 0, w, 2.4, d * 0.78, wall, bevel=0.04)
    for i in range(5):
        m.box(0, stilts + 0.4 + i * 0.44, d * 0.392, w * 0.96, 0.12, 0.05, trim[i % len(trim)])
    m.box(0, stilts + 0.95, d * 0.4, 1.0, 1.6, 0.06, "#1c120c")
    n = 10
    for i in range(n):
        t0, t1 = i / n * 2 - 1, (i + 1) / n * 2 - 1
        z0, z1 = t0 * d * 0.78, t1 * d * 0.78
        y0, y1 = stilts + 5.0 + lift * t0 * t0, stilts + 5.0 + lift * t1 * t1
        k0, k1 = 1 - 0.42 * t0 * t0, 1 - 0.42 * t1 * t1
        for x in (1, -1):
            a, b = (x * w * 0.66 * k0, y0 - 2.9 * k0, z0), (x * w * 0.66 * k1, y1 - 2.9 * k1, z1)
            c, e = (0, y1, z1), (0, y0, z0)

            def quad(a=a, b=b, c=c, e=e, x=x):
                v = [m.bm.verts.new(p) for p in (a, b, c, e)]
                m.bm.faces.new(v if x < 0 else v[::-1])
                u = [m.bm.verts.new((p[0], p[1] - 0.16, p[2])) for p in (a, b, c, e)]
                m.bm.faces.new(u[::-1] if x < 0 else u)
                for k in range(4):
                    j = (k + 1) % 4
                    m.bm.faces.new((v[k], u[k], u[j], v[j]) if x < 0 else (v[j], u[j], u[k], v[k]))
            m._new(quad, roof if i % 2 else roof, "body", False)
        m.box(0, (y0 + y1) / 2 + 0.05, (z0 + z1) / 2, 0.26, 0.24, (z1 - z0) * 1.12, trim[0], rx=-math.degrees(math.atan2(y1 - y0, z1 - z0)))
    for s in (1, -1):
        m.slab([(-w * 0.36, 0), (w * 0.36, 0), (0, 2.7)], 0.14, trim[1], y=stilts + 2.4, z=s * d * 0.42)
        m.slab([(-w * 0.2, 0.2), (w * 0.2, 0.2), (0, 1.7)], 0.18, trim[0], y=stilts + 2.4, z=s * d * 0.42)


def rumah_bolon(m): curved_house(m, "#6a3a24", "#3a2e26", ("#d8303a", "#f4ecd8", "#1c1614"), lift=2.6)
def tongkonan(m): curved_house(m, "#4a2a1c", "#5a4a3a", ("#d8862a", "#8a2f20", "#f4e4c0"), w=4.4, lift=4.4, stilts=2.0)


def totem(m):
    m.box(0, 0.15, 0, 0.8, 0.3, 0.8, "#5a564c", bevel=0.05)
    m.cyl(0, 0.3, 0, 0.3, 2.6, WOOD, r2=0.24, seg=9)
    for i in range(3):
        y = 0.8 + i * 0.8
        m.ball(0, y, 0.12, 0.33, "#a8703a" if i % 2 else "#7a4a26", s=(1, 1, 0.8), seg=10)
        for x in (1, -1):
            m.ball(x * 0.12, y + 0.08, 0.36, 0.065, "#f4ecd8", s=(1, 1, 0.5), seg=8)
            m.ball(x * 0.12, y + 0.08, 0.39, 0.026, "#d8303a", seg=6)
        m.box(0, y - 0.13, 0.36, 0.2, 0.05, 0.05, "#1c120c")


def boat(m):
    m.tube([(0, 0.75, -2.7), (0, 0.32, -1.8), (0, 0.2, 0), (0, 0.32, 1.8), (0, 0.85, 2.8)], [0.06, 0.42, 0.55, 0.42, 0.06], "#b8743a", seg=10)
    m.box(0, 0.62, 0, 0.8, 0.06, 3.0, "#5a3a20")
    for s in (1, -1):
        m.tube([(s * 0.03, 0.9, -2.7), (s * 0.45, 0.66, -1.5), (s * 0.57, 0.6, 0), (s * 0.45, 0.66, 1.5), (s * 0.03, 1.0, 2.8)], 0.06, "#2f8ad8", seg=6)
    for z in (-0.9, 0.9):
        m.box(0, 0.75, z, 0.95, 0.05, 0.25, "#d8a86a")


def jukung(m):
    boat(m)
    for z in (0.9, -0.9):
        m.tube([(-2, 0.35, z), (-1, 0.95, z), (0, 0.85, z), (1, 0.95, z), (2, 0.35, z)], 0.045, "#e8dcc0", seg=6)
    for x in (2, -2):
        m.tube([(x, 0.35, -2), (x, 0.28, 0), (x, 0.42, 2.1)], 0.075, "#ffd23a", seg=7)
    m.cyl(0, 0.7, 0.3, 0.045, 3.4, "#c4a868", seg=6)
    m.slab([(0, 0), (0.1, 2.8), (1.8, 2.3), (1.4, 0.4)], 0.03, "#ff5a7a", y=1.2, z=0.3, ry=80)


def stilt_house(m):
    for x in (-2.4, 0, 2.4):
        for z in (-1.8, 1.8):
            m.cyl(x, -1, z, 0.13, 3.2, DWOOD, seg=7)
    m.box(0, 2.1, 0, 6, 0.18, 4.6, WOOD)
    m.box(0, 3.4, -0.4, 4.6, 2.5, 3.2, "#a8886a")
    m.box(0, 5.2, -0.2, 6.2, 1.5, 4.8, "#5a4a3a", taper=0.24)
    m.box(-1.2, 3.4, 1.22, 0.9, 0.9, 0.06, "#ffcf7a", "glow")
    m.box(0.9, 3.1, 1.22, 0.9, 1.9, 0.06, "#3a2416")
    for i in range(6):
        m.box(1.6, 0.3 + i * 0.34, 2.6 - i * 0.12, 0.9, 0.07, 0.12, WOOD)


def honai(m):
    m.cyl(0, 0, 0, 2.3, 1.7, "#9a7a4a", seg=20)
    for i in range(20):
        a = i / 20 * math.tau
        m.cyl(math.cos(a) * 2.32, 0, math.sin(a) * 2.32, 0.08, 1.75, "#7a5c34", seg=5)
    m.lathe([(3.1, 1.45), (2.9, 1.95), (2.2, 2.9), (1.1, 3.6), (0.05, 3.9)], "#c4a058", seg=22)
    m.box(0, 0.75, 2.3, 0.85, 1.4, 0.2, "#1c120a", bevel=0.03)
    m.ball(0, 0.5, 2.25, 0.2, "#ff9a3a", "glow", seg=8)


def bali_wall(m):
    m.box(0, 0.25, 0, 7.8, 0.5, 0.9, "#7a7068", bevel=0.04)
    m.box(0, 1.2, 0, 7.6, 1.5, 0.5, "#c4704a")
    for i in range(6):
        m.box(-3.1 + i * 1.24, 1.2, 0.26, 0.7, 0.8, 0.06, "#8a8078", bevel=0.02)
    m.box(0, 2.05, 0, 7.9, 0.24, 0.8, "#7a7068", bevel=0.04)
    for x in (-3.8, 3.8):
        m.box(x, 1.5, 0, 0.9, 3.0, 0.9, "#c4704a", bevel=0.04)
        for i in range(3):
            m.box(x, 3.0 + i * 0.3, 0, 1.2 - i * 0.3, 0.3, 1.2 - i * 0.3, "#8a8078", bevel=0.03)


def penjor(m):
    pts = [(0, 0, 0), (0, 3, 0), (0.15, 5.6, 0), (0.8, 7.4, 0), (1.9, 8.1, 0), (2.7, 7.5, 0)]
    m.tube(pts, [0.07, 0.065, 0.05, 0.035, 0.02, 0.01], "#d8c070", seg=7)
    for i in range(16):
        t = 0.2 + i * 0.048
        y = 8 * t * 0.92
        x = max(0, (y - 4.5)) ** 1.6 * 0.11
        s = 1 if i % 2 else -1
        m.tube([(x, y, 0), (x + s * 0.32, y + 0.05, 0.05), (x + s * 0.4, y - 0.38, 0.05)], [0.02, 0.06, 0.004], "#ffe08a" if i % 3 else "#fff6d0", seg=4)
    m.tube([(2.7, 7.5, 0), (2.72, 6.6, 0), (2.7, 6.0, 0)], [0.02, 0.14, 0.02], "#ffe08a", seg=7)
    m.ball(2.7, 5.9, 0, 0.13, "#ffd23a", seg=8)
    m.box(0.2, 1.8, 0.1, 0.6, 0.7, 0.4, "#ffe9a8", bevel=0.03)


def meru(m):
    m.box(0, 0.6, 0, 4.2, 1.2, 4.2, "#8a8078", bevel=0.06)
    m.box(0, 2.1, 0, 2.5, 1.8, 2.5, "#c4704a", bevel=0.04)
    m.box(0, 2.1, 1.27, 1.1, 1.4, 0.06, "#ffd070", "glow")
    for i in range(7):
        w = 4.4 - i * 0.48
        m.box(0, 3.4 + i * 1.02, 0, w, 0.62, w, "#2e241c", taper=0.5)
        m.box(0, 3.9 + i * 1.02, 0, w * 0.32, 0.44, w * 0.32, GOLD if i % 2 else "#a8502f")
    m.cyl(0, 10.3, 0, 0.22, 0.9, GOLD, "metal", r2=0.02, seg=8)


def bali_statue(m):
    m.box(0, 0.35, 0, 1.0, 0.7, 1.0, "#7a7870", bevel=0.05)
    g, d = "#9a988c", "#7a7870"
    m.ball(0, 1.15, 0, 0.45, g, s=(1, 1.05, 0.85))
    m.ball(0, 1.83, 0.05, 0.31, g, s=(1, 1, 0.95))
    m.lathe([(0.32, 2.0), (0.26, 2.15), (0.3, 2.22), (0.16, 2.42), (0.03, 2.62)], d, seg=12)
    for x in (1, -1):
        m.ball(x * 0.12, 1.9, 0.31, 0.066, "#f4f0e4", seg=8)
        m.ball(x * 0.32, 1.83, 0, 0.12, d, s=(0.4, 1.4, 1))
        m.cyl(x * 0.09, 1.67, 0.3, 0.026, 0.12, "#f4f0e4", r2=0.002, seg=5)
        m.tube([(x * 0.4, 1.4, 0), (x * 0.62, 1.1, 0.16), (x * 0.35, 0.95, 0.4)], [0.16, 0.13, 0.1], g)
        m.ball(x * 0.3, 0.8, 0.26, 0.21, g, s=(1, 0.8, 1.3))
    m.tube([(0.36, 0.7, 0.46), (0.36, 1.9, 0.46)], [0.1, 0.15], d, seg=8)
    for i in range(8):
        c = "#1c1c22" if i % 2 else "#f4f4f0"
        m.ring(0, 0.76 + i * 0.045, 0, 0.45, 0.026, c, seg=18, tube=5)
    m.ball(0.36, 1.93, 0.18, 0.08, "#ff4f7a", seg=7)


def torch(m):
    m.cyl(0, 0, 0, 0.06, 1.8, WOOD, seg=7)
    m.lathe([(0.08, 1.7), (0.2, 1.95), (0.18, 2.02)], "#3a3f47", "metal", seg=10)
    m.tube([(0, 1.95, 0), (0.03, 2.25, 0), (-0.02, 2.6, 0)], [0.16, 0.13, 0.004], "#ff9a2a", "glow", seg=7)
    m.tube([(0, 1.95, 0.03), (0, 2.12, 0.03), (0.02, 2.32, 0.03)], [0.1, 0.08, 0.004], "#fff0a0", "glow", seg=6)


def candi_bentar(m):
    for x in (1, -1):
        for i in range(10):
            w = 3.0 - i * 0.25
            m.box(x * (2.7 + w / 2), 0.4 + i * 0.78, 0, w, 0.74, 2.4 - i * 0.15, "#c4704a" if i % 2 else "#8a8078", bevel=0.05)
            m.box(x * (2.7 + w), 0.74 + i * 0.78, 0, 0.5, 0.42, 1.6 - i * 0.1, "#8a8078", bevel=0.05, rz=24 * x)
            if i % 2:
                m.box(x * (2.7 + w * 0.5), 0.4 + i * 0.78, 1.22 - i * 0.075, w * 0.5, 0.36, 0.08, "#e8a05a", bevel=0.02)
        m.cyl(x * 2.95, 8.1, 0, 0.32, 1.0, "#8a8078", r2=0.03, seg=6)


def parasol(m):
    m.cyl(0, 0, 0, 0.035, 2.4, "#f4f0e4", seg=6)
    for i in range(10):
        a0, a1 = i / 10 * math.tau, (i + 1) / 10 * math.tau

        def tri(a0=a0, a1=a1):
            t = m.bm.verts.new((0, 2.62, 0)); a = m.bm.verts.new((math.cos(a0) * 1.5, 2.05, -math.sin(a0) * 1.5)); b = m.bm.verts.new((math.cos(a1) * 1.5, 2.05, -math.sin(a1) * 1.5))
            t2 = m.bm.verts.new((0, 2.57, 0)); a2 = m.bm.verts.new((math.cos(a0) * 1.5, 1.99, -math.sin(a0) * 1.5)); b2 = m.bm.verts.new((math.cos(a1) * 1.5, 1.99, -math.sin(a1) * 1.5))
            m.bm.faces.new((t, a, b)); m.bm.faces.new((t2, b2, a2)); m.bm.faces.new((a, a2, b2, b))
        m._new(tri, "#ff4f7a" if i % 2 else "#fff6e4", "body", False)
    for x in (0.95, -0.95):
        m.box(x, 0.32, 0.2, 0.62, 0.08, 1.7, "#3ac4e0", bevel=0.03)
        m.box(x, 0.62, -0.72, 0.62, 0.62, 0.08, "#3ac4e0", rx=-32, bevel=0.03)
        m.box(x, 0.15, 0.2, 0.5, 0.3, 1.4, "#e8dcc0")


def shipwreck(m):
    for i in range(9):
        z = -6 + i * 1.5
        w = 2.4 * (1 - (abs(i - 4) / 5) ** 2)
        m.tube([(-w - 0.4, 3.4 - i * 0.12, z), (-w, 1.2, z), (0, -0.2, z), (w, 1.0, z), (w + 0.3, 2.8 - i * 0.18, z)], 0.17, "#5a4634", seg=6)
    for y, s in ((0.5, 0.7), (1.3, 0.95), (2.1, 1.05)):
        for x in (1, -1):
            m.tube([(x * 0.4, y + 0.6, -6.6), (x * 2.2 * s, y, -3), (x * 2.4 * s, y - 0.1, 0), (x * 2.0 * s, y - 0.2, 3), (x * 0.5, y + 0.3, 6.4)], 0.21, "#6a543c", seg=4)
    m.tube([(0, 0, 0.5), (1.4, 6, 0.2), (2.6, 10, 0)], [0.27, 0.2, 0.08], "#5a4634", seg=8)
    m.slab([(0, 0), (2.8, 0.3), (2.3, 2.6), (0.3, 3.4)], 0.05, "#8a8474", x=1.3, y=5.2, z=0.3, ry=20)


# ------------------------------------------------------------ industry
def ore_pile(m):
    for i in range(9):
        a, r = i * 2.4, 0.42 * math.sqrt(i)
        m.rockball(math.cos(a) * r, 0.75 - r * 0.42, math.sin(a) * r, rnd(m, 0.42, 0.68), ["#5a4636", "#3a3230", "#7a5a40"][i % 3], noise=0.14, sub=1)
    for i in range(4):
        m.rockball(rnd(m, -0.8, 0.8), rnd(m, 0.6, 1.0), rnd(m, 0.3, 0.7), 0.12, "#ffb52a", noise=0.1, sub=1, mat="glow")


def mine_truck(m):
    m.box(0, 1.6, 0, 3.0, 0.6, 6.4, DARK, "metal")
    m.box(0, 3.1, -0.9, 3.8, 1.9, 4.9, "#ffb01a", bevel=0.1, taper=1.18)
    m.box(-0.8, 3.0, 2.6, 1.5, 1.6, 1.4, "#ffb01a", bevel=0.08)
    m.box(-0.8, 3.3, 3.32, 1.2, 0.7, 0.05, "#16202c", "metal")
    m.box(0, 4.3, 1.9, 3.7, 0.2, 1.8, "#e89a10", bevel=0.05)
    for x in (1, -1):
        m.box(x * 1.1, 1.7, 3.3, 0.4, 0.3, 0.08, "#fff4d0", "glow")
        for z in (2.1, -1.9):
            m.cyl(x * 1.25, 1.1, z, 1.1, 0.75, "#17171b", rz=-90 * x, seg=20)
            m.cyl(x * 2.0, 1.1, z, 0.5, 0.05, "#ffb01a", rz=-90 * x, seg=14)
    m.rockball(0, 3.9, -1.2, 1.4, "#5a4636", (1.1, 0.5, 1.4), 0.12)


def drill_rig(m):
    m.box(0, 0.5, 0, 5.4, 1.0, 5.4, "#3a3f47", "metal", bevel=0.1)
    for x in (1, -1):
        for z in (1, -1):
            m.tube([(x * 2, 1, z * 2), (x * 0.6, 13, z * 0.6)], 0.17, "#ffb01a", seg=6)
    for i in range(6):
        y, r = 2.4 + i * 1.8, 1.84 - i * 0.21
        for a in range(4):
            c, s = [(1, 1), (-1, 1), (-1, -1), (1, -1)][a], [(-1, 1), (-1, -1), (1, -1), (1, 1)][a]
            m.tube([(c[0] * r, y, c[1] * r), (s[0] * (r - 0.21), y + 1.8, s[1] * (r - 0.21))], 0.07, "#c4ccd4", "metal", seg=5)
    m.cyl(0, 1, 0, 0.27, 12.4, "#c4ccd4", "metal", seg=10)
    m.box(0, 13.3, 0, 1.7, 0.7, 1.7, "#ffb01a", bevel=0.06)
    m.ball(0, 13.9, 0, 0.25, "#ff3b2a", "glow", seg=8)


def conveyor(m):
    m.box(0, 3.2, 0, 1.5, 0.3, 12, "#2a2e36", rx=18)
    for s in (1, -1):
        m.box(s * 0.8, 3.35, 0, 0.12, 0.5, 12, "#ffb01a", rx=18)
        for z, h in ((-4.5, 4.6), (0, 3.1), (4.4, 1.7)):
            m.cyl(s * 0.7, 0, z, 0.11, h, "#7a828c", "metal", seg=6)
    for i in range(8):
        m.rockball(rnd(m, -0.3, 0.3), 3.55 - (i - 3.5) * 0.45, (i - 3.5) * 1.45, 0.36, "#5a4636", sub=1)


def container(m):
    c = "#c4462a"
    m.box(0, 1.3, 0, 2.45, 2.6, 6.1, c, bevel=0.04)
    for i in range(16):
        for x in (1, -1):
            m.box(x * 1.235, 1.3, -2.85 + i * 0.38, 0.05, 2.3, 0.18, "#a83a22")
    for x in (1, -1):
        m.box(x * 0.6, 1.3, 3.07, 1.12, 2.4, 0.05, "#b8402a")
        m.box(x * 0.2, 1.3, 3.12, 0.05, 2.3, 0.05, STEEL, "metal")
        m.box(x * 0.9, 1.3, 3.12, 0.05, 2.3, 0.05, STEEL, "metal")
    m.box(1.27, 1.7, 0.6, 0.03, 0.5, 2.6, "#f4f0e4")


def crane(m):
    for x in (1, -1):
        for z in (1, -1):
            m.box(x * 4.5, 9, z * 3, 0.8, 18, 0.8, "#2f6ac4")
        m.box(x * 4.5, 7, 0, 0.6, 0.6, 6, "#2f6ac4")
        m.tube([(x * 4.5, 1, 3), (x * 4.5, 16, -3)], 0.17, "#2f6ac4", seg=5)
    m.box(0, 18.4, 0, 10.6, 1.0, 1.4, "#ffb52a")
    m.box(0, 19.4, 6, 1.6, 1.2, 28, "#ffb52a")
    m.tube([(0, 26, 0), (0, 20, 18)], 0.1, STEEL, "metal", seg=5)
    m.tube([(0, 26, 0), (0, 20, -7)], 0.1, STEEL, "metal", seg=5)
    m.box(0, 23, 0, 0.7, 7, 0.7, "#ffb52a")
    m.box(0, 13.6, 13, 2.5, 2.4, 5.4, "#2fa86a")
    for x in (1, -1):
        m.tube([(x, 14.8, 13), (x * 0.4, 18.8, 13)], 0.05, DARK, "metal", seg=4)
    m.ball(0, 26.8, 0, 0.35, "#ff3b2a", "glow", seg=8)


def crate_stack(m):
    for x, y, z, s, r in ((-0.42, 0.42, 0, 0.84, 4), (0.46, 0.38, 0.05, 0.76, -8), (0.0, 1.16, 0.0, 0.7, 14)):
        with m.at(x, y, z, ry=r):
            m.box(0, 0, 0, s, s, s, "#b8864a", bevel=0.015)
            for a in range(4):
                with m.at(ry=a * 90):
                    for k in (1, -1):
                        m.box(0, k * s * 0.42, s * 0.5, s * 1.02, s * 0.14, 0.05, "#8a5a2a")
                    m.box(0, 0, s * 0.5, s * 0.12, s * 1.05, 0.04, "#8a5a2a", rz=45)


def fort_wall(m):
    m.box(0, 2.6, -1, 10, 5.2, 2.4, "#8a8274", bevel=0.05, taper=0.96)
    for i in range(22):
        m.box(-4.6 + (i % 8) * 1.3 + (i // 8) * 0.5, 0.7 + (i // 8) * 1.55, 0.22 - (i // 8) * 0.05, 1.1, 0.7, 0.14, ["#9a9284", "#7a7266", "#a89c88"][i % 3], bevel=0.04)
    for i in range(5):
        m.box(-4 + i * 2, 5.7, -0.4, 1.1, 1.0, 1.0, "#9a9284", bevel=0.05)
    m.cyl(0, 5.0, 0.2, 0.26, 1.7, "#2a2e34", "metal", rx=78, r2=0.2, seg=12)


def phinisi(m):
    m.tube([(0, 4.4, -11), (0, 2.0, -8), (0, 1.4, 0), (0, 2.0, 7), (0, 4.8, 11.6)], [0.3, 2.0, 2.6, 1.9, 0.12], "#5a3a24", seg=12)
    m.box(0, 3.2, -0.5, 4.0, 0.25, 15, "#a8703a")
    m.box(0, 4.3, -6, 3.2, 2.0, 4.0, "#f0e4cc", bevel=0.05)
    for x in (1, -1):
        m.tube([(x * 0.3, 5.0, -10.8), (x * 2.4, 3.7, -6), (x * 2.7, 3.5, 0), (x * 1.9, 3.8, 7), (x * 0.1, 5.4, 11.6)], 0.17, "#fff6e4", seg=6)
    for z, h in ((3, 17), (-4, 14.5)):
        m.cyl(0, 3, z, 0.24, h, "#8a5a30", r2=0.1, seg=8)
        m.slab([(0, 0), (0.0, h * 0.72), (5.6, h * 0.5), (6.2, 0.4)], 0.07, "#e84a3a" if z > 0 else "#fff0d8", y=4.6, z=z - 0.2, ry=90)
    m.tube([(0, 5.0, 11), (0, 7.0, 16)], [0.17, 0.06], "#8a5a30", seg=6)
    for i in range(3):
        m.slab([(0, 0), (0.2, 6.5 - i), (3.6, 0.6)], 0.05, "#fff0d8", y=5.2 + i * 0.6, z=10.5 + i * 1.4, ry=90)


def coral_a(m):
    for i in range(12):
        a = i * 2.4
        m.tube([(0, 0, 0), (math.cos(a) * 0.3, 0.5, math.sin(a) * 0.3), (math.cos(a) * 0.6, 1.0 + rnd(m, -0.2, 0.4), math.sin(a) * 0.6)], [0.13, 0.1, 0.05], "#ff6a8a" if i % 3 else "#ff9ab0", seg=7)


def coral_b(m):
    m.ball(0, 0.4, 0, 0.75, "#ffb04a", s=(1.2, 0.75, 1), noise=0.06, seg=14, rings=10)
    for i in range(5):
        m.cyl(0.8 * math.cos(i * 1.3), 0, 0.7 * math.sin(i * 1.3), 0.1, 0.5 + 0.15 * i, "#a86aff", r2=0.15, seg=9)
    m.lathe([(0.1, 0), (0.12, 0.7), (0.7, 1.05), (0.75, 1.1)], "#3ac4c4", seg=16)


def seaweed(m):
    for i in range(7):
        a, r = i * 2.4, 0.13 * i ** 0.5
        x, z = math.cos(a) * r, math.sin(a) * r
        h = rnd(m, 1.2, 2.6)
        m.tube([(x, 0, z), (x + 0.16, h * 0.33, z + 0.05), (x - 0.14, h * 0.66, z), (x + 0.1, h, z)], [0.05, 0.09, 0.07, 0.004], "#4ac47a" if i % 2 else "#2f9a6a", seg=4)


def ice_spike(m):
    for i in range(7):
        a = i * 0.9
        k = 0 if i == 0 else 1
        m.cyl(math.cos(a) * 0.6 * k, -0.1, math.sin(a) * 0.6 * k, 0.5 - i * 0.03, 3.6 - i * 0.36, "#c4e8fa" if i % 2 else "#9ad0f0", r2=0.01, rz=-math.cos(a) * 17 * k, rx=math.sin(a) * 17 * k, seg=5, smooth=False)


def ice_rock(m): [m.rockball(0, 0.42, 0, 0.92, "#b8def4", (1.2, 0.85, 1), 0.15), m.rockball(0.85, 0.2, 0.3, 0.45, "#e4f4fd")]


def ruin_pillar(m):
    m.box(0, 0.25, 0, 1.5, 0.5, 1.5, "#8a8468", bevel=0.06)
    m.cyl(0, 0.5, 0, 0.52, 2.8, "#a8a080", r2=0.46, seg=12)
    for y in (1.1, 1.9, 2.7):
        m.ring(0, y, 0, 0.52, 0.05, "#8a8468", seg=14, tube=5)
    m.rockball(0.1, 3.35, 0, 0.48, "#a8a080", (1, 0.5, 1))
    for i in range(5):
        a = i * 1.4
        m.tube([(math.cos(a) * 0.5, 3.4, math.sin(a) * 0.5), (math.cos(a + 0.4) * 0.6, 2.2, math.sin(a + 0.4) * 0.6), (math.cos(a + 0.2) * 0.62, 1.0, math.sin(a + 0.2) * 0.62)], [0.06, 0.05, 0.01], LEAF, seg=5)
    m.ball(0, 1.5, 0.48, 0.12, "#54ffb0", "glow", s=(1, 1.4, 0.4), seg=8)


def radar(m):
    m.box(0, 1.2, 0, 4, 2.4, 4, "#8a9084", bevel=0.05)
    m.cyl(0, 2.4, 0, 0.5, 3.2, "#c4ccc4", "metal", seg=12)
    with m.at(0, 6.4, 0.4, rx=48):
        m.lathe([(0.2, 0), (2.0, 0.5), (3.4, 1.5), (3.5, 1.6), (3.35, 1.62), (1.9, 0.66), (0.2, 0.18)], "#e4e8e0", seg=24)
        m.cyl(0, 0.2, 0, 0.06, 2.4, STEEL, "metal", seg=6)
        m.ball(0, 2.6, 0, 0.2, "#ff3b2a", "glow", seg=8)


def glitch_cube(m):
    m.box(0, 0, 0, 1, 1, 1, "#2a1a5a", bevel=0.02)
    for a in range(4):
        with m.at(ry=a * 90):
            for x in (1, -1):
                m.box(x * 0.5, 0, 0.5, 0.06, 1.06, 0.06, "#ff4fa0" if a % 2 else "#54f0d8", "glow")
            for y in (1, -1):
                m.box(0, y * 0.5, 0.5, 1.06, 0.06, 0.06, "#ff4fa0" if a % 2 else "#54f0d8", "glow")


def platform(m):
    """Scaffold under rooftop spawn points."""
    m.box(0, 3.3, 0, 2.4, 0.14, 1.8, "#a8743a", bevel=0.02)
    for x in (1, -1):
        for z in (0.8, -0.8):
            m.cyl(x * 1.1, 0, z, 0.05, 4.3, STEEL, "metal", seg=6)
        m.tube([(x * 1.1, 0.2, 0.8), (x * 1.1, 3.2, -0.8)], 0.03, STEEL, "metal", seg=5)
    m.tube([(-1.1, 0.3, 0.8), (1.1, 3.1, 0.8)], 0.03, STEEL, "metal", seg=5)
    m.box(0, 4.0, 0.8, 2.3, 0.06, 0.06, "#ffd23a")


def branch_sign(m):
    m.cyl(0, 0, 0, 0.09, 1.9, "#5a626e", "metal", seg=8)
    m.box(0, 2.4, 0, 2.6, 1.3, 0.12, "#0f8a4a", bevel=0.06)
    m.box(0, 2.4, 0.065, 2.45, 1.15, 0.02, "#ffffff")
    m.box(0, 2.4, 0.075, 2.35, 1.05, 0.02, "#0f8a4a")
    m.slab([(-0.75, 0.12), (0.1, 0.12), (0.1, 0.36), (0.75, 0), (0.1, -0.36), (0.1, -0.12), (-0.75, -0.12)], 0.05, "#ffe14a", "glow", y=2.4, z=0.09)


NAMES = """tower_a tower_b ruko braga warung stall car angkot bus_tj truck becak gerobak_bakso billboard barrier traffic_light street_lamp jpo monas gedung_sate tugu_jogja suro_boyo
store_front pillar mannequin_stand food_table vending planter escalator shelf freezer cashier locker school_desk blackboard bookshelf office_desk server_rack holo_panel turnstile mrt_train reactor
balloon_booth lampion_pole ferris_wheel carousel ghost_house gravestone tomb kamboja dead_tree iron_fence gapura beringin umbul ondel_statue pillar_java joglo lantern_java gunungan gamelan
tree jungle_tree palm banana bamboo fern rock mossy_rock mushroom mangrove hill log_pile crystal float_rock rumah_bolon tongkonan totem boat jukung stilt_house honai
bali_wall penjor meru bali_statue torch candi_bentar parasol shipwreck ore_pile mine_truck drill_rig conveyor container crane crate_stack fort_wall phinisi coral_a coral_b seaweed
ice_spike ice_rock ruin_pillar radar glitch_cube platform branch_sign""".split()
KITS = {n: globals()[n] for n in NAMES}
