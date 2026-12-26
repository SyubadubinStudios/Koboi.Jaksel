"""Realistic PBR first-person weapon models + anatomical player hand (Blender 5.2 Subsurf + Cycles PBR baked).

All weapons keep muzzle along -Z and grip near the origin so WeaponView.ts and PreviewScene.ts align identically.
"""
import math

from pbr_bake import RModel, TAU

# Reusable realistic PBR material presets
STEEL = ("steel", "#b6bec8", {"rough": 0.25, "scale": 4.0})
STEEL_DARK = ("steel", "#5c6470", {"rough": 0.30, "scale": 4.0})
GUNMETAL = ("gunmetal", "#252930", {"rough": 0.33, "scale": 4.0, "wear": 0.42})
BLACK_METAL = ("gunmetal", "#16181d", {"rough": 0.38, "scale": 5.0, "wear": 0.32})
CHROME = ("chrome", "#d4dae2", {"rough": 0.11, "scale": 4.0})
NICKEL = ("steel", "#a8aeb6", {"rough": 0.24, "scale": 6.0, "wear": 0.25})
GOLD = ("gold", "#c99b38", {"rough": 0.22, "scale": 5.0})
BRASS = ("brass", "#9d7632", {"rough": 0.31, "scale": 4.5, "wear": 0.4})
BRONZE = ("brass", "#7a5c34", {"rough": 0.36, "scale": 4.5, "wear": 0.45})
COPPER = ("copper", "#b8643c", {"rough": 0.28, "scale": 5.0})
WALNUT = ("walnut", "#4a2a16", {"rough": 0.46, "scale": 5.0})
WALNUT_CHK = ("checkered_wood", "#442614", {"rough": 0.54, "scale": 5.0})
TEAK_CARVED = ("walnut", "#3b2011", {"rough": 0.42, "scale": 7.0})
IVORY = ("ivory", "#ddd3be", {"rough": 0.24, "scale": 5.0})
RUBBER = ("rubber", "#1b1d22", {"rough": 0.82, "scale": 6.0})
LEATHER = ("leather", "#3a2518", {"rough": 0.48, "scale": 5.0})
POLYMER = ("plastic", "#1e2128", {"rough": 0.50, "scale": 6.0})
DAMASCUS = ("damascus", "#8a96a4", {"scale": 7.0, "accent": "#c8d4e0"})
TEAL_ANOD = ("steel", "#2a6e76", {"rough": 0.28, "scale": 4.0, "wear": 0.35})
CRIMSON_ANOD = ("steel", "#8c2224", {"rough": 0.29, "scale": 4.5, "wear": 0.38})
ARMY_GREEN = ("paint", "#365632", {"rough": 0.42, "scale": 3.5, "wear": 0.30, "rust": 0.10})
HAZARD_YEL = ("paint", "#d49a16", {"rough": 0.38, "scale": 3.5, "wear": 0.25, "rust": 0.10})
HAZARD_RED = ("paint", "#a41e1a", {"rough": 0.38, "scale": 3.5, "wear": 0.25, "rust": 0.08})
CRYO_GLASS = ("cryo_glass", "#a8d8e8", {"scale": 5.0})
BORE = ("rubber", "#07080a", {"rough": 0.95})

GLOW_GREEN = ("glow", "#4cff94", {"emit": 2.8})
GLOW_RED = ("glow", "#ff4428", {"emit": 2.8})
GLOW_AMBER = ("glow", "#ffaa28", {"emit": 2.8})
GLOW_CYAN = ("glow", "#42e8ff", {"emit": 3.2})
GLOW_BLUE = ("glow", "#3aa8ff", {"emit": 3.2})
GLOW_ORANGE = ("glow", "#ff6818", {"emit": 3.0})


def _picatinny(m, x, y, z0, z1, width=0.020, step=0.011, mat=BLACK_METAL):
    """Machined picatinny rail strip along Z."""
    length = abs(z1 - z0)
    zc = (z0 + z1) / 2
    m.box(x, y, zc, width * 0.72, 0.004, length, mat, bevel=0.001, segs=2)
    n = max(2, int(length / step))
    for i in range(n):
        z = min(z0, z1) + (i + 0.5) * (length / n)
        m.box(x, y + 0.0032, z, width, 0.0032, step * 0.52, mat, bevel=0.0008, segs=2)


def _tactical_grip(m, panel_mat=WALNUT_CHK, frame_mat=STEEL, z=0.052, angle_drop=0.042, mag_mat=BLACK_METAL, screws=True):
    """Ergonomic contoured 18-degree swept M1911/tactical grip frame, grip panels, trigger guard, trigger and magwell."""
    # Note: in side_profile, +u goes forward (-Z) and -u goes backward (+Z).
    o = lambda pts: [(u - z, y) for u, y in pts]
    m.side_profile(
        o([
            (0.026, 0.004), (0.016, -0.024), (0.002, -0.056), (-0.022, -0.118),
            (-0.032, -0.126), (-0.072, -0.120), (-0.070, -0.102), (-0.048, -0.052),
            (-0.042, -0.024), (-0.052, -0.008), (-0.048, 0.004),
        ]),
        0.029, frame_mat, bevel=0.0045, segs=3,
    )
    # Contoured rounded grip scales matching the 18-degree rake
    for s in (1, -1):
        m.side_profile(
            o([
                (0.012, -0.022), (-0.002, -0.056), (-0.023, -0.112),
                (-0.062, -0.108), (-0.042, -0.054), (-0.036, -0.022),
            ]),
            0.0085, panel_mat, bevel=0.003, segs=3, x=s * 0.0152,
        )
        if screws:
            for py, pz in ((-0.034, z + 0.016), (-0.098, z + 0.040)):
                m.cyl(s * 0.0190, py, pz, 0.0034, 0.0022, GUNMETAL, seg=14, rz=-90 * s, bevel=0.0006)
    # Extended magazine floorplate tilted cleanly with the grip base
    m.box(0, -0.128, z + 0.052, 0.031, 0.011, 0.048, mag_mat, bevel=0.003, segs=3, rx=16)
    m.box(0, -0.133, z + 0.054, 0.033, 0.005, 0.050, RUBBER, bevel=0.002, segs=2, rx=16)
    # Swept trigger guard
    m.tube([
        (0, -0.005, z - 0.020), (0, -0.030, z - 0.022), (0, -0.045, z - 0.034),
        (0, -0.046, z - 0.060), (0, -0.034, z - 0.078), (0, -0.005, z - 0.080),
    ], 0.0042, frame_mat, seg=12, steps=3, squash=(1.25, 0.85))
    # Curved trigger shoe
    m.tube([
        (0, -0.006, z - 0.048), (0, -0.020, z - 0.052), (0, -0.034, z - 0.045),
    ], [0.0048, 0.0042, 0.0032], STEEL_DARK, seg=12, steps=3, squash=(1.2, 0.8))


def _pistol_slide_and_frame(m, slide_mat=STEEL, frame_mat=STEEL, length=0.235, h=0.040, w=0.032, z_back=0.064, accent_mat=GOLD):
    """Smooth realistic pistol upper slide (arched crown, serrations, recessed ejection port, barrel, hammer, tritium sights)."""
    n = length - z_back  # front extent along -Z
    # Arched top slide cross-section lofted smoothly along Z
    def slide_ring(z, inset=0.0):
        hw = w / 2 - inset
        bot = -0.003 + inset * 0.5
        mid = bot + h * 0.56
        top = bot + h - inset * 0.6
        return [
            (-hw, bot, z), (hw, bot, z), (hw, mid, z),
            (hw * 0.86, top - 0.004, z), (hw * 0.42, top, z),
            (-hw * 0.42, top, z), (-hw * 0.86, top - 0.004, z), (-hw, mid, z),
        ]
    m.loft([
        slide_ring(z_back + 0.002, 0.0022), slide_ring(z_back - 0.003, 0.0),
        slide_ring(-n + 0.012, 0.0), slide_ring(-n + 0.003, 0.0012), slide_ring(-n, 0.003),
    ], slide_mat, subsurf=1)

    # Lower dust-cover frame with tapered muzzle undercut
    m.side_profile([
        (-z_back + 0.004, -0.003), (n - 0.010, -0.003), (n - 0.012, -0.022),
        (n - 0.028, -0.028), (-z_back + 0.088, -0.028), (-z_back + 0.056, -0.022), (-z_back - 0.008, -0.012),
    ], w * 0.84, frame_mat, bevel=0.0035, segs=3)

    # Contoured beavertail grip safety at rear
    m.tube([
        (0, -0.010, z_back - 0.004), (0, -0.004, z_back + 0.016), (0, 0.002, z_back + 0.026),
    ], [0.009, 0.007, 0.004], frame_mat, seg=14, squash=(1.35, 0.65))

    # Skeletonized spur hammer
    m.tube([
        (0, 0.004, z_back - 0.004), (0, 0.018, z_back + 0.012), (0, 0.028, z_back + 0.010), (0, 0.022, z_back + 0.001),
    ], [0.0048, 0.0042, 0.0044, 0.0035], STEEL_DARK, seg=12)

    # Recessed barrel hood + ejection port on right/top
    m.box(0.007, h - 0.009, -0.022, 0.016, 0.013, 0.044, BLACK_METAL, bevel=0.0015, segs=2)
    m.cyl(0.004, h - 0.010, 0.0, 0.0075, 0.040, CHROME, seg=20, rx=-90, bevel=0.001)

    # Barrel bushing, protruding crowned barrel muzzle, dark bore & recoil spring plug
    m.cyl(0, 0.015, -n + 0.006, 0.0112, 0.008, STEEL_DARK, seg=24, rx=-90, bevel=0.0015)
    m.cyl(0, 0.015, -n - 0.001, 0.0086, 0.009, CHROME, seg=24, rx=-90, bevel=0.0012)
    m.cyl(0, 0.015, -n - 0.009, 0.0056, 0.002, BORE, seg=18, rx=-90)
    m.cyl(0, -0.013, -n + 0.012, 0.0062, 0.007, GUNMETAL, seg=18, rx=-90, bevel=0.0015)

    # Rear & front angled cocking serrations + thumb safety + slide stop
    for s in (1, -1):
        for i in range(8):
            m.box(s * (w / 2 - 0.0004), 0.012, z_back - 0.014 - i * 0.0058, 0.0022, h * 0.62, 0.0024, GUNMETAL, bevel=0.0005, segs=2, rx=11)
        m.box(s * (w / 2 - 0.001), -0.008, z_back - 0.022, 0.006, 0.007, 0.022, STEEL_DARK, bevel=0.0018, segs=2)
        m.box(s * (w / 2 - 0.001), -0.008, z_back - 0.068, 0.005, 0.005, 0.024, STEEL_DARK, bevel=0.0015, segs=2)

    # Low-profile dovetail rear sight & front blade sight with tritium glow dots
    top_y = -0.003 + h
    m.box(0, top_y + 0.002, z_back - 0.015, 0.021, 0.004, 0.014, BLACK_METAL, bevel=0.001, segs=2)
    for s in (1, -1):
        m.box(s * 0.0075, top_y + 0.0065, z_back - 0.014, 0.0055, 0.0075, 0.010, BLACK_METAL, bevel=0.0012, segs=2)
        m.sphere(s * 0.0075, top_y + 0.007, z_back - 0.0088, 0.0017, GLOW_GREEN, seg=12, rings=8)
    m.box(0, top_y + 0.0055, -n + 0.016, 0.0042, 0.0085, 0.013, BLACK_METAL, bevel=0.001, segs=2)
    m.sphere(0, top_y + 0.0072, -n + 0.0226, 0.0019, GLOW_GREEN, seg=12, rings=8)


def bang_jago(m):
    """Brushed stainless M1911 tactical pistol with Javanese gold kawung engraving & checkered walnut grips."""
    _pistol_slide_and_frame(m, STEEL, STEEL, length=0.228, h=0.044, w=0.033, z_back=0.064, accent_mat=GOLD)
    _tactical_grip(m, WALNUT_CHK, STEEL, z=0.052)
    # Subtle sculpted gold Javanese kawung floral inlays along both slide flats + grip medallions
    for s in (1, -1):
        m.box(s * 0.0165, 0.023, -0.084, 0.0012, 0.0018, 0.120, GOLD, bevel=0.0004, segs=2)
        m.box(s * 0.0165, 0.005, -0.084, 0.0012, 0.0018, 0.120, GOLD, bevel=0.0004, segs=2)
        for k in range(5):
            zc = -0.040 - k * 0.022
            for i in range(4):
                q = i * math.pi / 2 + math.pi / 4
                m.sphere(s * 0.0165, 0.014 + math.sin(q) * 0.0050, zc + math.cos(q) * 0.0050, 0.0039, GOLD, s=(0.30, 0.55, 1.05), seg=12, rings=8, rx=math.degrees(-q))
        m.cyl(s * 0.0190, -0.066, 0.078, 0.0085, 0.0018, GOLD, seg=20, rz=-90 * s, bevel=0.0005)


def santuy(m):
    """Sleek brushed-slate & anodized dark-teal competition pistol with micro red-dot optic & fluted compensator."""
    _pistol_slide_and_frame(m, STEEL_DARK, TEAL_ANOD, length=0.212, h=0.042, w=0.032, z_back=0.060, accent_mat=TEAL_ANOD)
    _tactical_grip(m, RUBBER, TEAL_ANOD, z=0.050, mag_mat=TEAL_ANOD)
    # Flared anodized teal magwell
    m.box(0, -0.120, 0.098, 0.035, 0.011, 0.054, TEAL_ANOD, bevel=0.003, segs=3, rx=16)
    # Under-barrel picatinny rail
    _picatinny(m, 0, -0.028, -0.070, -0.135, width=0.018, step=0.011, mat=TEAL_ANOD)
    # Threaded spiral-fluted compensator muzzle
    m.cyl(0, 0.014, -0.152, 0.0102, 0.034, BLACK_METAL, seg=24, rx=-90, bevel=0.002)
    for i in range(5):
        a = i / 5 * TAU
        m.tube([
            (math.cos(a) * 0.0098, 0.014 + math.sin(a) * 0.0098, -0.156),
            (math.cos(a + 0.7) * 0.0098, 0.014 + math.sin(a + 0.7) * 0.0098, -0.172),
            (math.cos(a + 1.4) * 0.0098, 0.014 + math.sin(a + 1.4) * 0.0098, -0.184),
        ], 0.0018, STEEL, seg=6, steps=2)
    m.cyl(0, 0.014, -0.187, 0.0062, 0.002, BORE, seg=18, rx=-90)
    # Lightening slide cuts revealing dark barrel
    for s in (1, -1):
        for i in range(3):
            m.box(s * 0.0156, 0.018, -0.078 - i * 0.022, 0.0022, 0.009, 0.014, BLACK_METAL, bevel=0.0008, segs=2)
    # Micro red-dot reflex optic mounted on top rear of slide
    m.box(0, 0.038, 0.020, 0.024, 0.006, 0.044, BLACK_METAL, bevel=0.0015, segs=2)
    # Hooded optic window arch
    m.tube([
        (-0.011, 0.040, 0.016), (-0.011, 0.056, 0.016), (-0.005, 0.062, 0.016),
        (0.005, 0.062, 0.016), (0.011, 0.056, 0.016), (0.011, 0.040, 0.016),
    ], 0.0028, BLACK_METAL, seg=10, steps=2, squash=(1.0, 2.8))
    m.box(0, 0.051, 0.016, 0.018, 0.017, 0.002, ("glass", "#1e3a48"), bevel=0.0005, segs=2)
    m.sphere(0, 0.051, 0.018, 0.0020, GLOW_AMBER, seg=12, rings=8)


def cabe_rawit(m):
    """Compact crimson-anodized tactical skeletonized SMG with perforated shroud, curved magazine & folding stock."""
    # Upper machined crimson receiver
    m.side_profile([
        (-0.092, 0.036), (0.165, 0.036), (0.178, 0.024), (0.178, -0.008),
        (0.160, -0.020), (-0.088, -0.020), (-0.098, -0.006), (-0.098, 0.024),
    ], 0.040, CRIMSON_ANOD, bevel=0.004, segs=3)
    # Lower gunmetal trigger housing & magwell
    m.side_profile([
        (-0.065, -0.016), (0.125, -0.016), (0.125, -0.054), (0.072, -0.056),
        (0.055, -0.036), (-0.062, -0.036),
    ], 0.036, BLACK_METAL, bevel=0.0035, segs=3)
    # Recessed skeletonized lightening ports along crimson upper
    for s in (1, -1):
        for i in range(4):
            m.box(s * 0.0198, 0.012, -0.015 - i * 0.038, 0.003, 0.016, 0.024, BLACK_METAL, bevel=0.001, segs=2)
        m.box(s * 0.0195, -0.006, -0.055, 0.003, 0.010, 0.110, GUNMETAL, bevel=0.001, segs=2)
    # Top full-length picatinny rail & iron sights
    _picatinny(m, 0, 0.038, 0.086, -0.168, width=0.022, step=0.012, mat=BLACK_METAL)
    m.box(0, 0.049, 0.072, 0.018, 0.016, 0.016, BLACK_METAL, bevel=0.002, segs=2)
    m.box(0, 0.049, -0.155, 0.012, 0.016, 0.014, BLACK_METAL, bevel=0.002, segs=2)
    m.sphere(0, 0.053, -0.150, 0.0020, GLOW_RED, seg=10, rings=8)
    # Perforated heavy cylindrical heat-shield barrel shroud
    m.cyl(0, 0.010, -0.175, 0.022, 0.135, GUNMETAL, seg=28, rx=-90, bevel=0.003)
    m.cyl(0, 0.010, -0.308, 0.014, 0.016, STEEL_DARK, seg=24, rx=-90, bevel=0.002)
    m.cyl(0, 0.010, -0.324, 0.010, 0.002, BORE, seg=20, rx=-90)
    # Dark cooling vent dimples arranged cleanly around shroud
    for ring_i in range(4):
        zr = -0.196 - ring_i * 0.028
        for k in range(8):
            a = k / 8 * TAU + (ring_i % 2) * (math.pi / 8)
            m.cyl(math.cos(a) * 0.0218, 0.010 + math.sin(a) * 0.0218, zr, 0.0052, 0.002, BORE, seg=12, rz=math.degrees(a) - 90)
    # Curved ribbed 36-round SMG magazine
    m.tube([
        (0, -0.048, -0.095), (0, -0.115, -0.102), (0, -0.185, -0.118), (0, -0.242, -0.140),
    ], 0.016, BLACK_METAL, seg=16, steps=3, squash=(0.75, 1.35))
    for i in range(4):
        t_ = (i + 1) / 5
        m.ring(0, -0.055 - t_ * 0.175, -0.096 - t_ * 0.040, 0.0175, 0.0018, STEEL_DARK, seg=16, tube=6, rx=14)
    # Ergonomic polymer grip
    _tactical_grip(m, RUBBER, BLACK_METAL, z=0.058, mag_mat=BLACK_METAL, screws=False)
    # Compact folding skeletonized stock
    for y_bar in (0.020, -0.014):
        m.tube([(0, y_bar, 0.096), (0, y_bar, 0.215)], 0.006, GUNMETAL, seg=12)
    m.box(0, -0.004, 0.222, 0.026, 0.088, 0.018, CRIMSON_ANOD, bevel=0.004, segs=3)
    m.box(0, -0.004, 0.233, 0.028, 0.092, 0.008, RUBBER, bevel=0.003, segs=2)


def ketoprak_blaster(m):
    """Realistic weathered sawed-off double-barrel coach shotgun with engraved nickel side-lock & walnut stock."""
    # Twin side-by-side blued-steel barrels
    for s in (1, -1):
        m.cyl(s * 0.0175, 0.018, 0.0, 0.0162, 0.365, GUNMETAL, seg=28, rx=-90, bevel=0.002)
        m.cyl(s * 0.0175, 0.018, -0.365, 0.0124, 0.003, BORE, seg=22, rx=-90)
    # Center concave top rib + brass bead front sight
    m.box(0, 0.032, -0.180, 0.010, 0.006, 0.360, BLACK_METAL, bevel=0.0015, segs=2)
    m.sphere(0, 0.0385, -0.352, 0.0032, GOLD, seg=14, rings=10)
    # Ornate contoured engraved brushed-nickel receiver + side plates
    m.side_profile([
        (-0.076, 0.024), (0.048, 0.028), (0.072, 0.010), (0.070, -0.028),
        (-0.068, -0.032), (-0.092, -0.014),
    ], 0.056, NICKEL, bevel=0.007, segs=3)
    # Side lock filigree raised scroll detail + twin exposed hammers + break lever
    for s in (1, -1):
        m.side_profile([
            (-0.082, 0.014), (0.036, 0.016), (0.052, -0.002), (0.038, -0.022), (-0.078, -0.022),
        ], 0.004, STEEL, bevel=0.0015, segs=2, x=s * 0.0285)
        m.tube([
            (s * 0.022, 0.014, 0.044), (s * 0.024, 0.032, 0.058), (s * 0.023, 0.040, 0.068),
        ], [0.0055, 0.0045, 0.0052], GUNMETAL, seg=12)
    m.tube([(0, 0.028, 0.040), (0, 0.036, 0.074), (0.006, 0.033, 0.096)], [0.005, 0.0045, 0.006], GUNMETAL, seg=12)
    # Checkered walnut forend under barrels
    m.tube([
        (0, -0.006, -0.085), (0, -0.012, -0.155), (0, -0.010, -0.228), (0, 0.001, -0.270),
    ], [0.026, 0.031, 0.028, 0.016], WALNUT_CHK, seg=22, steps=3, squash=(1.15, 0.82))
    # Sweeping curved sawed-off walnut grip stock
    m.tube([
        (0, -0.004, 0.052), (0, -0.018, 0.110), (0, -0.048, 0.168),
        (0, -0.094, 0.215), (0, -0.132, 0.238),
    ], [0.024, 0.023, 0.026, 0.032, 0.026], WALNUT, seg=24, steps=4, squash=(0.76, 1.18))
    # Brass butt cap
    m.sphere(0, -0.136, 0.242, 0.025, BRASS, s=(0.74, 0.9, 0.45), rx=38, seg=20, rings=12)
    # Dual triggers & curved steel guard
    m.tube([
        (0, -0.026, 0.096), (0, -0.056, 0.076), (0, -0.060, 0.042),
        (0, -0.050, 0.012), (0, -0.024, 0.004),
    ], 0.004, GUNMETAL, seg=12, squash=(1.4, 0.7))
    for tz in (0.048, 0.064):
        m.tube([(0, -0.026, tz), (0, -0.042, tz - 0.004), (0, -0.052, tz + 0.002)], [0.0038, 0.0034, 0.0026], STEEL_DARK, seg=10)
    # Leather shell holder + 4 brass/crimson 12-gauge shells strapped to stock
    m.tube([(0, -0.064, 0.184), (0, -0.106, 0.220)], 0.029, LEATHER, seg=20, squash=(0.82, 1.15))
    for i in range(4):
        t_ = i / 3
        sy, sz = -0.060 - t_ * 0.046, 0.172 + t_ * 0.044
        m.cyl(0.027, sy, sz, 0.0072, 0.038, HAZARD_RED, seg=16, rx=-42, bevel=0.001)
        m.cyl(0.027, sy + 0.011, sz - 0.011, 0.0078, 0.011, BRASS, seg=16, rx=-42, bevel=0.001)


def kopi_susu_magnum(m):
    """Heavy aged-bronze & blued-steel .44 Magnum revolver with 6-shot fluted cylinder & ivory grips."""
    # Heavy full-underlug ventilated-rib blued steel barrel
    m.cyl(0, 0.024, -0.030, 0.0145, 0.240, GUNMETAL, seg=28, rx=-90, bevel=0.002)
    m.side_profile([
        (0.032, 0.012), (0.268, 0.012), (0.268, -0.008), (0.252, -0.016), (0.032, -0.016),
    ], 0.019, GUNMETAL, bevel=0.003, segs=3)
    # Top ventilated sight rib with cutouts
    m.box(0, 0.042, -0.148, 0.010, 0.0045, 0.232, GUNMETAL, bevel=0.001, segs=2)
    for i in range(5):
        m.box(0, 0.036, -0.068 - i * 0.038, 0.009, 0.008, 0.014, GUNMETAL, bevel=0.001, segs=2)
    m.cyl(0, 0.024, -0.271, 0.0096, 0.002, BORE, seg=22, rx=-90)
    # Ejector rod under barrel
    m.cyl(0, 0.002, -0.034, 0.0042, 0.145, STEEL_DARK, seg=16, rx=-90, bevel=0.001)
    # Front blade sight with red fiber-optic dot + rear adjustable sight
    m.side_profile([(0.242, 0.043), (0.264, 0.043), (0.258, 0.056), (0.245, 0.052)], 0.0045, BLACK_METAL, bevel=0.0008, segs=2)
    m.sphere(0, 0.052, -0.244, 0.0020, GLOW_RED, seg=10, rings=8)
    m.box(0, 0.046, 0.044, 0.018, 0.008, 0.018, BLACK_METAL, bevel=0.0015, segs=2)
    # Tarnished antique bronze revolver frame (top strap, recoil shield, bottom frame)
    m.side_profile([
        (0.036, 0.044), (-0.055, 0.046), (-0.088, 0.032), (-0.102, 0.006),
        (-0.098, -0.022), (-0.048, -0.036), (0.036, -0.034), (0.036, -0.022),
        (-0.036, -0.022), (-0.042, 0.034), (0.036, 0.034),
    ], 0.028, BRONZE, bevel=0.004, segs=3)
    # Sculpted curved recoil shield cheeks
    m.cyl(0, 0.006, 0.048, 0.030, 0.018, BRONZE, seg=28, rx=-90, bevel=0.003)
    # Fluted 6-chamber blued-steel cylinder + brass cartridge rims
    m.lathe([
        (0.024, 0.0), (0.0335, 0.004), (0.034, 0.054), (0.029, 0.062),
    ], GUNMETAL, seg=36, x=0, y=0.007, z=0.034, rx=-90)
    for i in range(6):
        q = i / 6 * TAU
        m.cyl(math.cos(q) * 0.0205, 0.007 + math.sin(q) * 0.0205, 0.036, 0.0065, 0.003, BRASS, seg=14, rx=-90)
        qf = q + math.pi / 6
        m.tube([
            (math.cos(qf) * 0.0332, 0.007 + math.sin(qf) * 0.0332, 0.024),
            (math.cos(qf) * 0.0332, 0.007 + math.sin(qf) * 0.0332, -0.018),
        ], 0.0052, BLACK_METAL, seg=10)
    # Curved spur hammer & trigger guard
    m.tube([(0, 0.026, 0.072), (0, 0.046, 0.088), (0, 0.055, 0.104)], [0.006, 0.005, 0.0065], STEEL_DARK, seg=12)
    m.tube([
        (0, -0.028, 0.046), (0, -0.052, 0.038), (0, -0.056, 0.012),
        (0, -0.046, -0.014), (0, -0.020, -0.018),
    ], 0.0040, BRONZE, seg=12, squash=(1.3, 0.8))
    m.tube([(0, -0.026, 0.024), (0, -0.038, 0.018), (0, -0.049, 0.024)], [0.0042, 0.0038, 0.0028], STEEL_DARK, seg=10)
    # Sweeping polished warm ivory grip with gold medallion
    m.tube([
        (0, -0.008, 0.076), (0, -0.046, 0.086), (0, -0.095, 0.104), (0, -0.144, 0.122),
    ], [0.021, 0.021, 0.024, 0.030], IVORY, seg=24, steps=4, squash=(0.74, 1.15))
    m.box(0, -0.148, 0.124, 0.038, 0.008, 0.054, BRONZE, bevel=0.002, segs=2, rx=16)
    for s in (1, -1):
        m.cyl(s * 0.0195, -0.072, 0.096, 0.0085, 0.002, GOLD, seg=18, rz=-90 * s, bevel=0.0005)


def seblak_inferno(m):
    """Realistic industrial brass-and-gunmetal flamethrower with underbarrel pressurized tank & copper coils."""
    # Main heavy upper receiver tube + brass manifold
    m.cyl(0, 0.018, 0.085, 0.028, 0.220, GUNMETAL, seg=28, rx=-90, bevel=0.003)
    m.box(0, -0.008, 0.025, 0.040, 0.042, 0.155, GUNMETAL, bevel=0.005, segs=3)
    # Wound helical copper heat-exchanger coil around mid barrel
    m.cyl(0, 0.018, -0.130, 0.018, 0.165, STEEL_DARK, seg=24, rx=-90)
    pts_coil = [
        (math.cos(i * 0.65) * 0.026, 0.018 + math.sin(i * 0.65) * 0.026, -0.125 - i * 0.0042)
        for i in range(36)
    ]
    m.tube(pts_coil, 0.0046, COPPER, seg=10, steps=2)
    # Perforated heavy heat-shield barrel shroud + heat-blued nozzle
    m.cyl(0, 0.018, -0.275, 0.027, 0.135, GUNMETAL, seg=28, rx=-90, bevel=0.003)
    for ri in range(4):
        zr = -0.296 - ri * 0.026
        for k in range(8):
            a = k / 8 * TAU + (ri % 2) * (math.pi / 8)
            m.cyl(math.cos(a) * 0.0268, 0.018 + math.sin(a) * 0.0268, zr, 0.0056, 0.002, BORE, seg=10, rz=math.degrees(a) - 90)
    m.lathe([
        (0.024, 0.0), (0.026, 0.012), (0.022, 0.036), (0.018, 0.042), (0.015, 0.042),
    ], COPPER, seg=28, x=0, y=0.018, z=-0.405, rx=-90, cap=False)
    m.cyl(0, 0.018, -0.436, 0.014, 0.004, GLOW_ORANGE, seg=20, rx=-90)
    # Underslung pilot flame tube & glowing blue pilot tip
    m.tube([(0, -0.014, -0.220), (0, -0.026, -0.320), (0, -0.018, -0.432)], 0.0045, BRASS, seg=10)
    m.sphere(0, -0.014, -0.445, 0.0085, GLOW_BLUE, s=(0.75, 0.75, 1.9), seg=14, rings=10)
    # Heavy underbarrel pressurized tarnished-brass cylindrical fuel canister
    m.lathe([
        (0.012, 0.0), (0.042, 0.014), (0.056, 0.042), (0.058, 0.068),
        (0.058, 0.232), (0.054, 0.258), (0.038, 0.282), (0.012, 0.292),
    ], BRASS, seg=32, x=0, y=-0.095, z=0.035, rx=-90)
    for zb in (-0.025, -0.185):
        m.ring(0, -0.095, zb, 0.060, 0.0065, BLACK_METAL, seg=32, tube=10, rx=90)
        m.box(0, -0.036, zb, 0.022, 0.028, 0.018, GUNMETAL, bevel=0.003, segs=2)
    # Pressure gauge on right side of tank + copper feed pipes
    m.cyl(0.054, -0.072, -0.105, 0.016, 0.012, BRASS, seg=20, rz=-90, bevel=0.002)
    m.cyl(0.065, -0.072, -0.105, 0.0125, 0.002, IVORY, seg=18, rz=-90)
    for s in (1, -1):
        m.tube([
            (s * 0.026, -0.044, -0.115), (s * 0.034, -0.018, -0.145),
            (s * 0.030, 0.010, -0.125), (s * 0.022, 0.016, -0.025),
        ], 0.0058, COPPER, seg=10)
    # Leather-wrapped grip
    _tactical_grip(m, LEATHER, GUNMETAL, z=0.078, mag_mat=BRASS, screws=False)


def sate_lightning(m):
    """Realistic industrial tesla rail-rifle with exposed copper coils, glowing arc capacitor & walnut grip."""
    # Heavy gunmetal split receiver
    m.side_profile([
        (-0.145, 0.038), (0.055, 0.040), (0.072, 0.020), (0.072, -0.026),
        (-0.140, -0.028), (-0.155, -0.010), (-0.155, 0.022),
    ], 0.048, GUNMETAL, bevel=0.005, segs=3)
    # Glowing plasma capacitor core inside recessed receiver cage
    m.cyl(0, 0.008, 0.022, 0.021, 0.110, GLOW_BLUE, seg=24, rx=-90)
    m.cyl(0, 0.008, 0.026, 0.024, 0.118, CRYO_GLASS, seg=24, rx=-90)
    for zc in (0.024, -0.012, -0.048, -0.084):
        m.ring(0, 0.008, zc, 0.027, 0.0042, STEEL, seg=24, tube=8, rx=90)
    # Top rail + compact electro-optic scope
    _picatinny(m, 0, 0.042, 0.060, -0.080, width=0.020, step=0.012)
    m.cyl(0, 0.064, 0.035, 0.013, 0.088, BLACK_METAL, seg=22, rx=-90, bevel=0.002)
    m.cyl(0, 0.064, -0.052, 0.010, 0.003, GLOW_CYAN, seg=18, rx=-90)
    # Twin parallel magnetic accelerator rails (left/right + top/bottom) + central plasma rod
    m.cyl(0, 0.008, -0.085, 0.007, 0.395, GLOW_CYAN, seg=18, rx=-90)
    for sx, sy in ((0.022, 0.022), (-0.022, 0.022), (0.022, -0.008), (-0.022, -0.008)):
        m.box(sx, sy, -0.280, 0.0085, 0.0085, 0.395, STEEL_DARK, bevel=0.002, segs=2)
    # 3 staged wound copper tesla accelerator coil banks along the barrel
    for bank in range(3):
        zb0 = -0.120 - bank * 0.115
        for c in range(6):
            m.ring(0, 0.008, zb0 - c * 0.012, 0.024, 0.0042, COPPER, seg=24, tube=8, rx=90)
        m.box(0, 0.008, zb0 - 0.072, 0.056, 0.042, 0.012, GUNMETAL, bevel=0.0025, segs=2)
    # Muzzle arc emitter ring
    m.ring(0, 0.008, -0.478, 0.022, 0.0055, STEEL, seg=24, tube=10, rx=90)
    m.ring(0, 0.008, -0.484, 0.016, 0.0032, GLOW_CYAN, seg=24, tube=8, rx=90)
    # Underbarrel battery bar + sculpted walnut grip + compact stock pad
    m.box(0, -0.032, -0.175, 0.026, 0.018, 0.210, BLACK_METAL, bevel=0.0035, segs=2)
    _tactical_grip(m, WALNUT_CHK, GUNMETAL, z=0.082, mag_mat=BRONZE)
    m.box(0, 0.004, 0.160, 0.034, 0.068, 0.024, RUBBER, bevel=0.005, segs=3)


def keris_plasma(m):
    """Authentic Indonesian Damascus pamor wavy 7-luk keris mounted on carved teak hilt & brass emitter."""
    # Sculpted 7-luk sinuous Damascus steel blade with true diamond cross-section tapering cleanly to tip
    n_seg = 42
    blade_rings = []
    for i in range(n_seg + 1):
        t_ = i / n_seg
        z = -0.068 - t_ * 0.395
        # Sinuous luk wave (7 gentle undulations damping smoothly at base and tip)
        env = math.sin(t_ * math.pi) ** 0.7
        wy = math.sin(t_ * math.pi * 6.5) * 0.016 * env
        # Blade width (broad near ganja base, smoothly tapering to razor point)
        half_h = (0.024 * (1.0 - t_ * 0.86) + 0.006 * (1.0 - t_) ** 3) * (1.0 if i < n_seg else 0.04)
        half_w = (0.0055 * (1.0 - t_ * 0.84) + 0.001) * (1.0 if i < n_seg else 0.06)
        blade_rings.append([
            (0.0, wy + half_h, z), (half_w * 0.65, wy + half_h * 0.48, z), (half_w, wy, z),
            (half_w * 0.65, wy - half_h * 0.48, z), (0.0, wy - half_h, z),
            (-half_w * 0.65, wy - half_h * 0.48, z), (-half_w, wy, z), (-half_w * 0.65, wy + half_h * 0.48, z),
        ])
    m.loft(blade_rings, DAMASCUS, subsurf=1)

    # Intense glowing cyan plasma energy edge tracing top & bottom wave ridges of the Damascus blade
    for sign in (1, -1):
        edge_pts = []
        edge_r = []
        for i in range(n_seg + 1):
            t_ = i / n_seg
            z = -0.068 - t_ * 0.395
            env = math.sin(t_ * math.pi) ** 0.7
            wy = math.sin(t_ * math.pi * 6.5) * 0.016 * env
            half_h = 0.024 * (1.0 - t_ * 0.86) + 0.006 * (1.0 - t_) ** 3
            edge_pts.append((0.0, wy + sign * (half_h + 0.0015), z))
            edge_r.append(0.0024 * (1.0 - t_ * 0.55) + 0.0008)
        m.tube(edge_pts, edge_r, GLOW_CYAN, seg=8, steps=1)

    # Ornate asymmetric traditional Javanese Ganja crossguard in tarnished ornate gold/brass
    m.profile([
        (-0.012, -0.036), (0.012, -0.036), (0.018, -0.016), (0.015, 0.024),
        (0.008, 0.048), (-0.004, 0.056), (-0.014, 0.040), (-0.018, 0.004),
    ], 0.016, GOLD, bevel=0.003, segs=3, z=-0.064)

    # Tiered brass Mendak & Selut emitter collar + glowing cyan plasma core ring
    m.lathe([
        (0.022, 0.0), (0.029, 0.006), (0.026, 0.016), (0.028, 0.024),
        (0.023, 0.036), (0.026, 0.048), (0.022, 0.058),
    ], BRASS, seg=32, x=0, y=0.002, z=-0.058, rx=90)
    m.cyl(0, 0.002, -0.030, 0.0255, 0.014, GLOW_CYAN, seg=28, rx=90)
    for zr in (-0.034, -0.014, 0.008, 0.046):
        m.ring(0, 0.002, zr, 0.0265, 0.0032, GOLD, seg=28, tube=10, rx=90)
    # Rear plasma receiver housing barrel
    m.lathe([
        (0.018, 0.0), (0.024, 0.008), (0.025, 0.058), (0.021, 0.072), (0.014, 0.078),
    ], BRONZE, seg=28, x=0, y=0.002, z=0.002, rx=90)

    # Ergonomically sculpted traditional Javanese Ukiran carved dark teak pistol-grip hilt
    m.tube([
        (0, -0.002, 0.062), (0, -0.038, 0.070), (0, -0.082, 0.068),
        (0, -0.124, 0.084), (0, -0.150, 0.106),
    ], [0.021, 0.023, 0.020, 0.026, 0.018], TEAK_CARVED, seg=24, steps=4, squash=(0.82, 1.15), wrinkle=0.0012)
    # Gold hilt bands & pommel cap + curved ornate gold trigger guard
    m.ring(0, -0.026, 0.068, 0.0235, 0.0030, GOLD, seg=24, tube=8)
    m.ring(0, -0.146, 0.102, 0.022, 0.0038, GOLD, seg=24, tube=8, rx=28)
    m.tube([
        (0, -0.018, 0.048), (0, -0.048, 0.038), (0, -0.050, 0.008), (0, -0.018, -0.006),
    ], 0.0038, GOLD, seg=12)
    m.tube([(0, -0.014, 0.028), (0, -0.032, 0.024), (0, -0.042, 0.030)], [0.004, 0.0035, 0.0025], GOLD, seg=10)


def es_cendol_freeze(m):
    """Realistic cryo canister emitter: frosted glass chamber, glowing cyan cooling coils & chrome nozzle."""
    # Main frosted pressurized cryo tank chamber
    m.cyl(0, 0.012, -0.020, 0.042, 0.195, CRYO_GLASS, seg=32, rx=-90)
    # Glowing spiral cyan cryo coil suspended inside chamber
    pts = [(math.cos(i * 0.72) * 0.026, 0.012 + math.sin(i * 0.72) * 0.026, -0.038 - i * 0.0062) for i in range(28)]
    m.tube(pts, 0.0052, GLOW_CYAN, seg=10, steps=2)
    # Subtle emerald cryo-pellet micro-spheres inside frosted core (tasteful Es Cendol tribute!)
    for i in range(10):
        a = i * 2.4
        m.sphere(math.cos(a) * 0.016, 0.012 + math.sin(a) * 0.016, -0.045 - i * 0.015, 0.0048, ("paint", "#2d7c46", {"rough": 0.25}), seg=10, rings=8)
    # Heavy bolted brushed-steel & chrome end flanges + tie rods
    for zf in (-0.016, -0.214):
        m.cyl(0, 0.012, zf, 0.049, 0.018, STEEL, seg=32, rx=-90, bevel=0.003)
    for k in range(4):
        a = k / 4 * TAU + math.pi / 4
        m.tube([
            (math.cos(a) * 0.045, 0.012 + math.sin(a) * 0.045, -0.014),
            (math.cos(a) * 0.045, 0.012 + math.sin(a) * 0.045, -0.228),
        ], 0.0045, CHROME, seg=10)
    # Finned cryo accelerator barrel & frosted dispersion nozzle
    m.cyl(0, 0.012, -0.225, 0.024, 0.125, STEEL, seg=28, rx=-90, bevel=0.003)
    for i in range(5):
        m.ring(0, 0.012, -0.242 - i * 0.018, 0.031, 0.0045, CHROME, seg=28, tube=10, rx=90)
    m.lathe([
        (0.022, 0.0), (0.032, 0.010), (0.034, 0.028), (0.026, 0.032), (0.021, 0.024),
    ], GUNMETAL, seg=28, x=0, y=0.012, z=-0.348, rx=-90, cap=False)
    m.cyl(0, 0.012, -0.366, 0.020, 0.004, GLOW_CYAN, seg=22, rx=-90)
    # Rear regulator receiver + top auxiliary cryo bottle + coolant hose
    m.cyl(0, 0.012, 0.095, 0.034, 0.115, GUNMETAL, seg=28, rx=-90, bevel=0.004)
    m.cyl(0, 0.056, 0.055, 0.016, 0.088, CRYO_GLASS, seg=20, rx=-90, bevel=0.003)
    m.cyl(0, 0.056, 0.048, 0.011, 0.072, GLOW_BLUE, seg=16, rx=-90)
    m.tube([(0.028, 0.012, 0.045), (0.044, -0.028, -0.045), (0.036, -0.028, -0.220), (0.018, -0.012, -0.295)], 0.0052, STEEL_DARK, seg=10)
    _tactical_grip(m, RUBBER, GUNMETAL, z=0.075, mag_mat=STEEL)


def angkot_launcher(m):
    """Realistic weathered olive-green painted steel AT launcher with yellow route stripe & flip-up sights."""
    # Main seamless thick-walled launch tube (weathered green painted steel)
    m.lathe([
        (0.048, 0.0), (0.056, 0.012), (0.056, 0.455), (0.062, 0.470), (0.062, 0.495), (0.048, 0.495), (0.046, 0.440),
    ], ARMY_GREEN, seg=36, x=0, y=0.028, z=0.165, rx=-90, cap=False)
    m.cyl(0, 0.028, -0.320, 0.045, 0.006, BORE, seg=28, rx=-90)
    # Rear flared venturi blast cone
    m.lathe([
        (0.052, 0.0), (0.058, 0.012), (0.072, 0.055), (0.068, 0.062), (0.048, 0.020),
    ], GUNMETAL, seg=36, x=0, y=0.028, z=0.165, rx=90, cap=False)
    m.cyl(0, 0.028, 0.195, 0.042, 0.004, GLOW_ORANGE, seg=24, rx=90)
    # Weathered yellow Angkot route stripe band + structural steel reinforcement rings
    m.cyl(0, 0.028, -0.015, 0.0575, 0.055, HAZARD_YEL, seg=36, rx=-90)
    for zr in (0.145, 0.030, -0.095, -0.225, -0.305):
        m.ring(0, 0.028, zr, 0.058, 0.0055, GUNMETAL, seg=36, tube=10, rx=90)
    # Top picatinny rail & folding iron ladder sights (front & rear)
    _picatinny(m, 0, 0.088, 0.075, -0.020, width=0.022, step=0.012)
    for zs in (-0.010, -0.265):
        m.box(0, 0.106, zs, 0.028, 0.036, 0.010, BLACK_METAL, bevel=0.002, segs=2)
        m.box(0, 0.114, zs, 0.018, 0.016, 0.012, BORE, bevel=0.001, segs=2)
    m.sphere(0, 0.114, -0.260, 0.0028, GLOW_GREEN, seg=10, rings=8)
    # Forward vertical tactical foregrip + trigger pistol grip
    m.cyl(0, -0.105, -0.165, 0.014, 0.088, RUBBER, seg=20, bevel=0.004)
    m.box(0, -0.034, -0.165, 0.028, 0.022, 0.042, GUNMETAL, bevel=0.003, segs=2)
    _tactical_grip(m, ARMY_GREEN, GUNMETAL, z=0.055, mag_mat=BLACK_METAL, screws=False)


def rendang_cannon(m):
    """Realistic aged cast-iron & riveted bronze siege hand-cannon with glowing furnace breech."""
    # Heavy tapered cast-iron siege barrel with flared crown muzzle
    m.lathe([
        (0.052, 0.0), (0.064, 0.018), (0.060, 0.160), (0.054, 0.320),
        (0.064, 0.365), (0.066, 0.398), (0.048, 0.402), (0.042, 0.350),
    ], GUNMETAL, seg=36, x=0, y=0.024, z=0.135, rx=-90, cap=False)
    # Glowing fiery furnace ember inside cannon bore
    m.cyl(0, 0.024, -0.220, 0.041, 0.006, GLOW_ORANGE, seg=24, rx=-90)
    # Weathered ochre-gold ceremonial band around rear barrel
    m.cyl(0, 0.024, 0.050, 0.0622, 0.075, HAZARD_YEL, seg=36, rx=-90)
    # 4 heavy riveted bronze reinforcement hoops
    for zb, rb in ((0.115, 0.064), (0.015, 0.062), (-0.115, 0.058), (-0.232, 0.065)):
        m.ring(0, 0.024, zb, rb, 0.0075, BRONZE, seg=36, tube=12, rx=90)
        for i in range(10):
            a = i / 10 * TAU
            m.sphere(math.cos(a) * (rb + 0.006), 0.024 + math.sin(a) * (rb + 0.006), zb, 0.0036, BRASS, seg=10, rings=8)
    # Heavy cast-iron rounded cascabel breech knob + iron sights
    m.sphere(0, 0.024, 0.142, 0.052, BRONZE, s=(1.0, 1.0, 0.72), seg=28, rings=16)
    m.sphere(0, 0.024, 0.186, 0.022, BRASS, seg=20, rings=12)
    m.box(0, 0.094, -0.242, 0.012, 0.018, 0.016, BRONZE, bevel=0.002, segs=2)
    m.box(0, 0.094, 0.055, 0.022, 0.016, 0.018, BRONZE, bevel=0.002, segs=2)
    _tactical_grip(m, WALNUT_CHK, GUNMETAL, z=0.062, mag_mat=BRONZE)


def sambal_nuklir(m):
    """Realistic heavy pressurized yellow-and-crimson biohazard containment launcher with hoses & gauge."""
    # Main pressurized containment drum (hazard yellow with heavy bolted crimson endcaps)
    m.cyl(0, 0.016, 0.025, 0.056, 0.185, HAZARD_YEL, seg=36, rx=-90)
    m.cyl(0, 0.016, 0.055, 0.058, 0.036, HAZARD_RED, seg=36, rx=-90, bevel=0.004)
    m.cyl(0, 0.016, -0.155, 0.058, 0.042, HAZARD_RED, seg=36, rx=-90, bevel=0.004)
    # Structural bolted steel bands + glowing radioactive amber slit vents
    for zb in (0.018, -0.068, -0.158):
        m.ring(0, 0.016, zb, 0.060, 0.006, GUNMETAL, seg=36, tube=10, rx=90)
    for k in range(6):
        a = k / 6 * TAU
        m.box(math.cos(a) * 0.057, 0.016 + math.sin(a) * 0.057, -0.068, 0.005, 0.014, 0.048, GLOW_AMBER, bevel=0.001, segs=2, rz=math.degrees(a))
    # Sculpted biohazard trefoil emblem on both sides of yellow drum
    for s in (1, -1):
        for i in range(3):
            a = math.radians(90 + i * 120)
            m.ring(s * 0.0565, 0.016 + math.sin(a) * 0.014, -0.068 + math.cos(a) * 0.014, 0.010, 0.0024, BLACK_METAL, seg=18, tube=6, rz=90)
        m.sphere(s * 0.0565, 0.016, -0.068, 0.0042, BLACK_METAL, s=(0.4, 1.0, 1.0), seg=10, rings=8)
    # Multi-stage machined gunmetal emitter muzzle with glowing orange plasma throat
    m.cyl(0, 0.016, -0.195, 0.036, 0.115, GUNMETAL, seg=32, rx=-90, bevel=0.003)
    for zm in (-0.222, -0.258, -0.292):
        m.ring(0, 0.016, zm, 0.041, 0.0055, STEEL_DARK, seg=32, tube=10, rx=90)
    m.lathe([
        (0.032, 0.0), (0.042, 0.012), (0.042, 0.036), (0.032, 0.040), (0.028, 0.025),
    ], BLACK_METAL, seg=32, x=0, y=0.016, z=-0.305, rx=-90, cap=False)
    m.cyl(0, 0.016, -0.326, 0.027, 0.005, GLOW_ORANGE, seg=24, rx=-90)
    # Pressurized crimson & brass side hoses + rear receiver & pressure gauge
    m.cyl(0, 0.016, 0.135, 0.034, 0.085, GUNMETAL, seg=28, rx=-90, bevel=0.004)
    m.cyl(0.036, 0.042, 0.070, 0.014, 0.010, BRASS, seg=18, rz=-90, bevel=0.002)
    m.cyl(0.045, 0.042, 0.070, 0.011, 0.002, IVORY, seg=16, rz=-90)
    for s in (1, -1):
        m.tube([
            (s * 0.032, 0.042, 0.078), (s * 0.064, 0.058, 0.010),
            (s * 0.064, 0.048, -0.115), (s * 0.036, 0.030, -0.225),
        ], 0.0068, HAZARD_RED, seg=12)
        m.tube([
            (s * 0.036, -0.028, 0.055), (s * 0.058, -0.048, -0.055), (s * 0.034, -0.026, -0.195),
        ], 0.0052, BRASS, seg=10)
    _tactical_grip(m, RUBBER, GUNMETAL, z=0.088, mag_mat=BLACK_METAL)
    # Compact tactical recoil stock
    for yb in (0.026, -0.012):
        m.tube([(0, yb, 0.132), (0, yb, 0.228)], 0.0065, GUNMETAL, seg=12)
    m.box(0, 0.004, 0.236, 0.032, 0.095, 0.018, RUBBER, bevel=0.005, segs=3)


def hand(m):
    """Realistic sculpted Southeast Asian adult right hand gripping weapon handle + worn indigo denim & batik cuff."""
    SKIN = ("skin", "#a87450", {"scale": 7.0})
    NAIL = ("ivory", "#cfa48a", {"rough": 0.30, "scale": 8.0})
    DENIM = ("denim", "#283a54", {"scale": 6.0})
    BATIK = ("batik", "#1d273b", {"scale": 10.0, "accent": "#c89638"})

    # Sculpted anatomical forearm -> wrist -> palm continuous loft (seamless organic wrist transition!)
    def palm_ring(z, y_off, w_x, h_y, shift_x=0.0):
        pts = []
        for i in range(14):
            a = i / 14 * TAU
            ca, sa = math.cos(a), math.sin(a)
            px = shift_x + ca * w_x * (1.06 if ca > 0 else 0.94)
            py = y_off + sa * h_y * (0.86 if sa > 0 else 1.12)
            pts.append((px, py, z))
        return pts

    m.loft([
        palm_ring(0.215, -0.168, 0.032, 0.031, 0.020),
        palm_ring(0.165, -0.128, 0.028, 0.027, 0.013),
        palm_ring(0.130, -0.095, 0.028, 0.026, 0.009),
        palm_ring(0.104, -0.074, 0.034, 0.034, 0.012),
        palm_ring(0.082, -0.064, 0.034, 0.044, 0.018),
        palm_ring(0.064, -0.064, 0.024, 0.042, 0.026),
    ], SKIN, subsurf=2)

    # Thenar eminence (thumb base muscle pad)
    m.sphere(-0.006, -0.040, 0.096, 0.023, SKIN, s=(1.05, 0.95, 1.15), seg=20, rings=14)

    # Three lower fingers (middle, ring, pinky) curled cleanly around grip with distinct knuckle bulges
    for i in range(3):
        y = -0.052 - i * 0.0225
        z = i * 0.0065
        r = 0.0118 - i * 0.0009
        pts = [
            (0.028, y + 0.004, 0.074 + z),
            (0.035, y + 0.002, 0.046 + z),
            (0.027, y, 0.019 + z),
            (0.002, y - 0.001, 0.011 + z),
            (-0.021, y, 0.021 + z),
            (-0.027, y + 0.001, 0.039 + z),
        ]
        rads = [r * 1.02, r * 1.06, r * 1.02, r * 0.96, r * 0.90, r * 0.72]
        m.tube(pts, rads, SKIN, seg=16, steps=3, subsurf=1)
        # Subtle MCP knuckle contour
        m.sphere(0.034, y + 0.003, 0.050 + z, r * 1.04, SKIN, s=(0.95, 0.92, 1.05), seg=14, rings=10)

    # Index finger extended forward onto trigger with fingernail
    m.tube([
        (0.027, -0.030, 0.074), (0.033, -0.027, 0.042),
        (0.028, -0.025, 0.010), (0.011, -0.025, -0.008),
    ], [0.0118, 0.0116, 0.0106, 0.0080], SKIN, seg=16, steps=3, subsurf=1)
    m.sphere(0.015, -0.0185, -0.002, 0.0052, NAIL, s=(0.75, 0.32, 1.2), ry=28, seg=12, rings=8)

    # Opposed thumb resting high along left slide frame with anatomical joint & fingernail
    m.tube([
        (-0.004, -0.034, 0.102), (-0.022, -0.022, 0.080),
        (-0.027, -0.013, 0.050), (-0.025, -0.008, 0.020),
    ], [0.0168, 0.0148, 0.0124, 0.0088], SKIN, seg=16, steps=3, subsurf=1)
    m.sphere(-0.0255, -0.0005, 0.025, 0.0064, NAIL, s=(0.82, 0.30, 1.3), seg=12, rings=8)

    # Wrist & muscular forearm tapering into denim sleeve
    m.tube([
        (0.006, -0.084, 0.110), (0.012, -0.118, 0.150),
        (0.022, -0.168, 0.212), (0.048, -0.245, 0.330),
    ], [0.028, 0.027, 0.031, 0.036], SKIN, seg=22, steps=3, subsurf=1)

    # Worn indigo denim jacket sleeve with natural cloth wrinkles
    m.tube([
        (0.016, -0.145, 0.184), (0.028, -0.196, 0.248),
        (0.054, -0.285, 0.382), (0.088, -0.395, 0.550),
    ], [0.046, 0.052, 0.061, 0.072], DENIM, seg=26, steps=4, wrinkle=0.0028)

    # Refined folded Javanese batik inner cuff trim (woven gold-on-navy cloth band, zero toy balls!)
    with m.at(0.0165, -0.146, 0.182, rx=123):
        m.lathe([
            (0.041, -0.002), (0.051, 0.0), (0.0535, 0.006),
            (0.0545, 0.034), (0.0525, 0.040), (0.046, 0.040),
        ], BATIK, seg=32)
        m.cyl(0, -0.002, 0, 0.041, 0.003, ("cloth", "#101624"), seg=24)
        # Subtle brass cuff button
        m.cyl(0.055, 0.020, 0.0, 0.0055, 0.003, BRASS, seg=14, rz=-90, bevel=0.001)


WEAPONS_PBR = {
    f.__name__: f for f in (
        bang_jago, santuy, cabe_rawit, ketoprak_blaster, kopi_susu_magnum,
        seblak_inferno, sate_lightning, keris_plasma, es_cendol_freeze,
        angkot_launcher, rendang_cannon, sambal_nuklir, hand,
    )
}
