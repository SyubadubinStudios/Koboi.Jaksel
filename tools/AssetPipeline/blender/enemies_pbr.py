"""All 49 remaining realistic PBR enemies & civilians (Subsurf + Cycles PBR baked).

Combined with the 6 Level-1 actors in actors_l1_pbr.py, this completes all 55 enemies & civilians.
Every model binds strictly to kjlib.HUMANOID or kjlib.QUAD skeletons.
"""
import math

from bodies_pbr import (
    BRASS, CARBON, CHROME, DENIM_BLUE, DENIM_DARK, EYE_DARK, GLASS_DARK, GOLD, GUNMETAL,
    HAIR_BLK, HAIR_GRY, IVORY, LEATHER_BLK, LEATHER_BRN, RUBBER_BLK, SHOE_WHT, SIDES,
    SKIN_FAIR, SKIN_GHOST, SKIN_ID, SKIN_PALE, SKIN_TAN, SOLE_RUB, STEEL, arm_pts,
    leg_pts, limb_weights, oval_ring, realistic_drone, realistic_golem, realistic_head,
    realistic_human, realistic_quad, realistic_robe_spirit, realistic_robot, realistic_roots,
)
from pbr_bake import TAU

# Shared palettes
PORCELAIN = ("porcelain", "#e6dfd6", {"scale": 5.0})
WOOD_TEAK = ("teak", "#754c28", {"scale": 4.0})
WOOD_DARK = ("walnut", "#4a2e18", {"scale": 4.0})
BARK_DARK = ("bark", "#3a2718", {"scale": 4.0})
ICE_CRYSTAL = ("ice", "#9ed8f4", {"scale": 5.0})
MUD_WET = ("mud", "#4a3928", {"scale": 4.0})
MUD_DARK = ("mud", "#2e2218", {"scale": 4.0})
LINEN_DIRTY = ("cloth", "#cbc2ae", {"rough": 0.90, "scale": 5.5})
LINEN_SHAD = ("cloth", "#8d8370", {"rough": 0.92, "scale": 5.5})
HEMP_ROPE = ("cloth", "#6e5c3e", {"rough": 0.92, "scale": 10.0})
BATIK_GRN = ("batik", "#1a6842", {"scale": 10.0, "accent": "#d8a83c"})
LACQUER_RED = ("car_paint", "#a41b20", {"rough": 0.22, "scale": 5.0})


# ---------------------------------------------------------------- Mall & Supermarket (Chapter 1-2)
def mannequin(m):
    """Glossy porcelain department-store mannequin with articulated ball-joints, glowing face glitch & sale tag."""
    realistic_human(
        m, skin=PORCELAIN, top_mat=PORCELAIN, bottom_mat=PORCELAIN, shoe_mat=PORCELAIN,
        sleeve=0.0, face=False, shoes=False, belt=False, bulk=0.95,
    )
    with m.on("head"):
        m.cyl(0, 1.48, 0, 0.048, 0.11, PORCELAIN, seg=18)
        m.sphere(0, 1.665, 0, 0.112, PORCELAIN, s=(0.82, 1.12, 0.94), seg=22, rings=14)
        # Glowing neon glitch crack across featureless porcelain face
        m.tube([(0.015, 1.77, 0.088), (0.045, 1.70, 0.104), (0.018, 1.64, 0.106), (0.052, 1.58, 0.086)], 0.0055, ("glow", "#ff3fa0", {"emit": 2.8}), seg=8)
    with m.on("chest"):
        m.tube([(0.02, 1.51, 0.08), (0.18, 1.30, 0.13), (0.02, 1.02, 0.13)], 0.014, ("cloth", "#b83c68"), seg=8)
        m.box(0, 1.26, 0.145, 0.20, 0.13, 0.014, ("paper", "#e6cb42"), bevel=0.008, segs=2, rz=8)
        m.box(0, 1.275, 0.155, 0.13, 0.028, 0.008, ("paint", "#c42028"), rz=8)
        m.box(0, 1.23, 0.155, 0.09, 0.020, 0.008, ("paint", "#c42028"), rz=8)
    joint_m = ("steel", "#9a948c", {"rough": 0.32})
    heel_m = ("leather", "#b6345e", {"scale": 6.0})
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            p = arm_pts(x, 0.95)
            m.sphere(*p[3], 0.046, joint_m, seg=14, rings=10)
        with m.on(f"shin_{s}"):
            g = leg_pts(x, 0.95)
            m.sphere(*g[2], 0.058, joint_m, seg=14, rings=10)
            m.tube([(x * 0.114, 0.052, -0.04), (x * 0.114, 0.046, 0.05), (x * 0.114, 0.028, 0.15)], [0.036, 0.040, 0.020], heel_m, seg=14, squash=(0.95, 0.65))
            m.cyl(x * 0.114, 0.0, -0.042, 0.011, 0.082, heel_m, seg=10)


def cleaning_robot(m):
    """Glossy white & teal tracked mall floor-scrubber robot with twin front scrub brushes & detergent tank."""
    white = ("car_paint", "#dde2e6", {"rough": 0.22, "scale": 4.0})
    teal = ("paint", "#1e9684", {"rough": 0.30, "scale": 4.0})
    realistic_robot(m, white, teal, GUNMETAL, ("glow", "#4ef5d0", {"emit": 2.6}), bulk=1.10, headkind="dome", hands="claw", tread=True, eye=2)
    with m.on("hips"):
        for x in (1, -1):
            m.cyl(x * 0.18, 0.04, 0.40, 0.155, 0.045, ("paint", "#d4a624"), seg=22, bevel=0.006)
            m.cyl(x * 0.18, 0.0, 0.40, 0.185, 0.042, ("rubber", "#586068"), r2=0.16, seg=22)
    with m.on("chest"):
        m.cyl(0.0, 1.24, -0.28, 0.115, 0.34, ("glass", "#3296e2"), seg=20, bevel=0.014)
        m.box(0, 1.13, 0.16, 0.24, 0.048, 0.022, ("paint", "#d4a624"), bevel=0.006, segs=2)


def mascot(m):
    """Textured plush-fabric mall bear/lion mascot suit in crimson waistcoat with eerie glowing red eyes."""
    plush = ("fur", "#cfa02c", {"scale": 7.0})
    vest = ("cloth", "#a62232", {"rough": 0.86, "scale": 5.0})
    gloves = ("cloth", "#dedcd6", {"rough": 0.88, "scale": 6.0})
    realistic_human(
        m, skin=plush, top_mat=vest, bottom_mat=gloves, shoe_mat=vest, sole_mat=RUBBER_BLK,
        hands_mat=gloves, bulk=1.22, baggy=1.15, belly=0.22, face=False, belt=False, sleeve=0.5,
    )
    with m.on("head"):
        m.sphere(0, 1.72, 0, 0.24, plush, s=(1.06, 0.98, 0.96), seg=24, rings=16, disp=0.04, disp_freq=6.0)
        m.sphere(0, 1.65, 0.165, 0.115, ("fur", "#e2cca0", {"scale": 8.0}), s=(1.18, 0.78, 0.72), seg=18, rings=12)
        m.sphere(0, 1.69, 0.238, 0.036, LEATHER_BLK, s=(1.3, 0.85, 0.65), seg=14, rings=10)
        for x in (1, -1):
            m.sphere(x * 0.088, 1.76, 0.195, 0.056, ("ivory", "#e8e6e0"), s=(0.9, 1.15, 0.5), seg=14, rings=10)
            m.sphere(x * 0.084, 1.756, 0.224, 0.028, ("glow", "#d82028", {"emit": 2.8}), s=(1, 1.05, 0.5), seg=12, rings=8)
            m.sphere(x * 0.195, 1.91, -0.02, 0.080, plush, s=(1, 1, 0.58), seg=16, rings=10)
            m.sphere(x * 0.195, 1.91, 0.016, 0.046, ("cloth", "#d07864"), s=(1, 1, 0.4), seg=12, rings=8)
        m.sphere(0, 1.615, 0.205, 0.088, ("cloth", "#3e1018"), s=(1.22, 0.50, 0.45), seg=14, rings=10)
        for i in range(6):
            m.cyl(-0.075 + i * 0.030, 1.645, 0.238, 0.012, 0.038, IVORY, r2=0.002, rx=180, seg=8)
    with m.on("chest"):
        m.box(0, 1.24, 0.24, 0.20, 0.20, 0.024, gloves, bevel=0.018, segs=2)
        m.box(0, 1.24, 0.255, 0.13, 0.040, 0.010, vest, rz=45)
        m.box(0, 1.24, 0.255, 0.13, 0.040, 0.010, vest, rz=-45)


def atm(m):
    """Animated Indonesian bank ATM machine with recessed CRT eyes, steel keypad, teeth & cash banknotes."""
    blue = ("paint", "#1e54a8", {"rough": 0.34, "scale": 3.5, "wear": 0.38})
    blue_d = ("paint", "#153d7c", {"rough": 0.38, "scale": 3.5})
    yel = ("paint", "#daa61e", {"rough": 0.34, "scale": 4.0})
    with m.on("chest"):
        m.box(0, 1.00, 0, 0.72, 1.32, 0.50, blue, bevel=0.042, segs=3)
        m.box(0, 1.54, 0.04, 0.75, 0.26, 0.52, yel, bevel=0.036, segs=3)
        m.box(0, 1.25, 0.25, 0.46, 0.30, 0.045, GLASS_DARK, bevel=0.018, segs=2)
        m.box(0, 0.98, 0.30, 0.48, 0.035, 0.14, STEEL, bevel=0.010, segs=2)
        for i in range(12):
            m.box(-0.12 + (i % 4) * 0.075, 1.005, 0.28 + (i // 4) * 0.034, 0.048, 0.016, 0.022, ("plastic", "#dce0e4"), bevel=0.003, segs=2)
        # Cash slot maw with serrated steel teeth & spilling green/red rupiah notes
        m.box(0, 0.78, 0.255, 0.42, 0.075, 0.035, GUNMETAL, bevel=0.008, segs=2)
        for i in range(8):
            m.cyl(-0.17 + i * 0.049, 0.812, 0.272, 0.016, 0.052, STEEL, r2=0.002, rx=180, seg=8)
            m.cyl(-0.17 + i * 0.049, 0.745, 0.272, 0.016, 0.052, STEEL, r2=0.002, seg=8)
        m.box(0.03, 0.62, 0.31, 0.20, 0.010, 0.28, ("paper", "#4aa65a"), bevel=0.002, segs=2, rx=22)
        m.box(-0.04, 0.64, 0.30, 0.20, 0.010, 0.25, ("paper", "#c85648"), bevel=0.002, segs=2, rx=14, ry=12)
    with m.on("head"):
        for x in (1, -1):
            m.sphere(x * 0.10, 1.28, 0.276, 0.046, ("glow", "#ff3028", {"emit": 3.0}), s=(1.2, 0.9, 0.3), seg=14, rings=10)
            m.box(x * 0.10, 1.345, 0.282, 0.13, 0.022, 0.018, ("glow", "#ff3028", {"emit": 2.6}), bevel=0.004, segs=2, rz=18 * x)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.tube([(x * 0.36, 1.35, 0), (x * 0.50, 1.18, 0.05), (x * 0.48, 1.00, 0.10)], [0.052, 0.045, 0.040], GUNMETAL, seg=14)
        with m.on(f"forearm_{s}"):
            m.tube([(x * 0.48, 1.00, 0.10), (x * 0.50, 0.76, 0.16)], [0.042, 0.052], CHROME, seg=14)
            m.sphere(x * 0.50, 0.70, 0.18, 0.082, yel, seg=16, rings=10)
        with m.on(f"shin_{s}"):
            m.box(x * 0.20, 0.17, 0.02, 0.21, 0.34, 0.36, blue_d, bevel=0.036, segs=3)


def freezer_ghost(m):
    """Frost-encrusted supermarket freezer spirit with glacial icicle collar & frozen popsicle."""
    frost_robe = ("cloth", "#b8dced", {"rough": 0.72, "scale": 5.0})
    frost_dark = ("cloth", "#7cb2ce", {"rough": 0.76, "scale": 5.0})
    frost_skin = ("ice", "#b2dcef", {"scale": 6.0})
    realistic_robe_spirit(m, frost_robe, frost_dark, frost_skin, ("hair", "#d8eef8", {"scale": 6.0}), ("glow", "#3ae0ff", {"emit": 3.0}))
    with m.on("chest"):
        for i in range(9):
            a = i / 9 * TAU
            m.crystal(math.cos(a) * 0.16, 1.44, math.sin(a) * 0.12, 0.028, 0.19, ICE_CRYSTAL, rz=-52 * math.cos(a), rx=52 * math.sin(a))
        # Frozen pink strawberry popsicle lodged in chest
        m.box(0.0, 1.24, 0.145, 0.14, 0.20, 0.048, ("ice", "#e85482", {"scale": 6.0}), bevel=0.020, segs=3)
        m.box(0.0, 1.09, 0.145, 0.024, 0.12, 0.016, ("wood", "#caa46c"), bevel=0.004, segs=2)


def doll(m):
    """Creepy antique porcelain Victorian doll with stitched button eye, cracked cheek & crimson velvet dress."""
    dress = ("cloth", "#8e263c", {"rough": 0.84, "scale": 6.0})
    lace = ("cloth", "#dfd6cc", {"rough": 0.88, "scale": 8.0})
    realistic_human(
        m, skin=PORCELAIN, top_mat=dress, bottom_mat=lace, shoe_mat=LEATHER_BLK, sole_mat=RUBBER_BLK,
        sleeve=0.45, face=False, belt=False, bulk=0.96,
    )
    with m.on("hips"):
        m.loft([oval_ring(0, 1.00, 0, 0.16, 0.14, 20), oval_ring(0, 0.78, 0, 0.28, 0.26, 20), oval_ring(0, 0.58, 0, 0.36, 0.34, 20)], dress, cap=False, subsurf=1, wrinkle=0.012)
        m.ring(0, 0.59, 0, 0.35, 0.026, lace, seg=28, tube=10)
    with m.on("head"):
        m.sphere(0, 1.72, 0, 0.215, PORCELAIN, s=(1.0, 1.02, 0.96), seg=24, rings=16)
        hair_m = ("hair", "#2b160e", {"scale": 6.0})
        m.sphere(0, 1.76, -0.032, 0.222, hair_m, s=(1.02, 1.0, 0.98), seg=20, rings=14, disp=0.05)
        # Glass eye with red glow (left) + stitched antique ivory button eye (right)
        m.sphere(0.078, 1.72, 0.182, 0.044, GLASS_DARK, s=(1, 1, 0.45), seg=16, rings=10)
        m.sphere(0.078, 1.72, 0.200, 0.018, ("glow", "#ff3428", {"emit": 2.8}), seg=12, rings=8)
        m.cyl(-0.078, 1.72, 0.175, 0.042, 0.022, IVORY, rx=90, seg=18, bevel=0.004)
        for a in (45, 135):
            m.box(-0.078, 1.72, 0.198, 0.056, 0.008, 0.006, ("cloth", "#4a2e22"), rz=a)
        # Porcelain fracture crack & stitched smile
        m.tube([(0.025, 1.85, 0.178), (0.0, 1.77, 0.205), (0.032, 1.69, 0.210), (0.0, 1.62, 0.195)], 0.0045, ("stone", "#4a3228"), seg=6)
        for i in range(7):
            m.box(-0.070 + i * 0.023, 1.61, 0.188, 0.005, 0.034, 0.010, ("cloth", "#4a1414"))
        # Curly pigtails & gold ribbon bows
        for x in (1, -1):
            m.tube([(x * 0.17, 1.74, -0.04), (x * 0.28, 1.64, -0.04), (x * 0.30, 1.44, -0.02)], [0.062, 0.068, 0.018], hair_m, seg=12, steps=2)
            m.box(x * 0.19, 1.78, -0.02, 0.088, 0.048, 0.026, GOLD, bevel=0.008, segs=2)


# ---------------------------------------------------------------- Indonesian Folklore (Chapter 2-4)
def pocong(m, cloth_mat=LINEN_DIRTY, dirt_mat=LINEN_SHAD, skin_mat=("skin", "#3c3b34", {"scale": 6.0}), eye_glow=None, tie_mat=HEMP_ROPE):
    """Authentic weathered Nusantara Pocong (ref_folklore_animals.png top-left): cinched wrinkled linen kafan, hemp ties, dark gaunt face."""
    gl = eye_glow or ("glow", "#ff9222", {"emit": 2.8})
    # Continuous weighted Subsurf burial shroud with realistic cinched waists at ankle, knee, hip, neck & top tuft!
    kafan_spec = [
        (0.02, 0.135, 0.115, {"shin_L": 0.5, "shin_R": 0.5}),
        (0.11, 0.095, 0.082, {"shin_L": 0.5, "shin_R": 0.5}),  # ankle tie cinch
        (0.24, 0.165, 0.135, {"shin_L": 0.5, "shin_R": 0.5}),
        (0.48, 0.185, 0.148, {"thigh_L": 0.5, "thigh_R": 0.5}),
        (0.68, 0.125, 0.105, {"thigh_L": 0.4, "thigh_R": 0.4, "hips": 0.2}),  # knee tie cinch
        (0.88, 0.195, 0.152, {"hips": 1.0}),
        (1.06, 0.145, 0.118, {"spine": 1.0}),  # waist tie cinch
        (1.28, 0.220, 0.162, {"chest": 1.0}),
        (1.44, 0.185, 0.142, {"chest": 0.85, "head": 0.15}),
        (1.52, 0.112, 0.102, {"head": 1.0}),  # neck tie cinch
        (1.66, 0.148, 0.138, {"head": 1.0}),  # hood around face
        (1.78, 0.115, 0.110, {"head": 1.0}),
        (1.85, 0.048, 0.046, {"head": 1.0}),  # crown knot cinch
        (1.94, 0.092, 0.085, {"head": 1.0}),  # flared top kafan tuft
        (2.01, 0.055, 0.050, {"head": 1.0}),
    ]
    rings, bws = [], []
    for ri, (y, rx, rz, bw) in enumerate(kafan_spec):
        n = 22
        ring = []
        for i in range(n):
            a = i / n * TAU
            fold = 1.0 + 0.055 * math.sin(a * 6.0 + ri * 0.35) + 0.025 * math.cos(a * 11.0)
            ring.append((math.cos(a) * rx * fold, y, math.sin(a) * rz * fold))
        rings.append(ring)
        bws.append(bw)
    m.loft(rings, cloth_mat, cap=True, subsurf=1, bones=bws, wrinkle=0.011)

    # Braided hemp rope cinch ties at ankles, knees, waist, neck & top tuft
    for bone, y, rx, rz in (
        ("shin_L", 0.11, 0.104, 0.090),
        ("thigh_L", 0.68, 0.134, 0.114),
        ("spine", 1.06, 0.155, 0.126),
        ("head", 1.52, 0.118, 0.108),
        ("head", 1.85, 0.056, 0.054),
    ):
        with m.on(bone):
            pts = [(math.cos(i / 24 * TAU) * rx, y + math.sin(i * 0.8) * 0.004, math.sin(i / 24 * TAU) * rz) for i in range(24)]
            m.tube(pts, 0.014, tie_mat, seg=10, closed=True)
            # Trailing knot ends
            m.tube([(0, y, rz), (0.04, y - 0.06, rz + 0.025), (0.05, y - 0.13, rz + 0.015)], [0.012, 0.009, 0.004], tie_mat, seg=6)
            m.tube([(0, y, rz), (-0.04, y - 0.07, rz + 0.022), (-0.06, y - 0.14, rz + 0.010)], [0.012, 0.009, 0.004], tie_mat, seg=6)

    # Gaunt weathered face recessed inside hood opening with sunken dark sockets & dim ember eyes
    with m.on("head"):
        m.sphere(0, 1.665, 0.082, 0.098, skin_mat, s=(0.82, 1.12, 0.76), seg=20, rings=14, disp=0.05, disp_freq=8.0)
        # Cheekbone/nose relief
        m.tube([(0, 1.69, 0.148), (0, 1.65, 0.162), (0, 1.64, 0.155)], [0.009, 0.011, 0.008], skin_mat, seg=10)
        for x in (1, -1):
            m.sphere(x * 0.036, 1.685, 0.142, 0.026, ("cloth", "#0e0c0a"), s=(1.1, 1.0, 0.45), seg=12, rings=8)
            m.sphere(x * 0.036, 1.685, 0.155, 0.011, gl, seg=10, rings=8)
        m.sphere(0, 1.608, 0.144, 0.024, ("cloth", "#0e0c0a"), s=(1.3, 0.65, 0.45), seg=12, rings=8)


def kuntilanak(m):
    """Authentic Indonesian Kuntilanak (ref_folklore_animals.png top-left): ragged ivory shroud, cascading dark hair, glowing eyes."""
    realistic_robe_spirit(
        m,
        robe_mat=("cloth", "#d6d0c2", {"rough": 0.90, "scale": 5.0}),
        lining_mat=("cloth", "#9e9686", {"rough": 0.92, "scale": 5.5}),
        skin_mat=("skin", "#a6a298", {"scale": 6.0}),
        hair_mat=HAIR_BLK,
        eye_glow=("glow", "#ff3428", {"emit": 2.8}),
        tatters=14,
        longhair=True,
    )


def tuyul(m):
    """Pale greenish bald Nusantara imp spirit with pointed ears & burlap gold-coin sack."""
    s = ("skin", "#98a484", {"scale": 6.0})
    cloth = ("cloth", "#d6d0c0", {"rough": 0.88, "scale": 6.0})
    realistic_human(m, skin=s, top_mat=s, bottom_mat=cloth, sleeve=0.0, shorts=True, shoes=False, belly=0.16, face=False, belt=False, bulk=0.92)
    with m.on("head"):
        m.sphere(0, 1.75, 0, 0.225, s, s=(1.0, 0.98, 1.0), seg=22, rings=14)
        for x in (1, -1):
            m.sphere(x * 0.088, 1.76, 0.175, 0.060, ("cloth", "#10120c"), s=(1.0, 1.08, 0.5), seg=14, rings=10)
            m.sphere(x * 0.088, 1.76, 0.205, 0.025, ("glow", "#ffe14a", {"emit": 2.8}), seg=12, rings=8)
            m.tube([(x * 0.20, 1.75, -0.02), (x * 0.29, 1.79, -0.04), (x * 0.35, 1.83, -0.05)], [0.048, 0.032, 0.005], s, seg=10, steps=2, squash=(0.6, 1.2))
        m.sphere(0, 1.64, 0.190, 0.062, ("cloth", "#38121c"), s=(1.45, 0.45, 0.5), seg=14, rings=8)
        for i in range(5):
            m.cyl(-0.052 + i * 0.026, 1.662, 0.215, 0.009, 0.026, IVORY, r2=0.002, rx=180, seg=8)
    with m.on("forearm_L"):
        sack = ("cloth", "#7c562c", {"rough": 0.92, "scale": 7.0})
        m.sphere(0.32, 0.80, 0.06, 0.12, sack, s=(1.0, 1.12, 0.95), seg=16, rings=12, disp=0.08)
        m.cyl(0.32, 0.90, 0.06, 0.048, 0.065, sack, r2=0.078, seg=14)
        m.ring(0.32, 0.905, 0.06, 0.052, 0.012, HEMP_ROPE, seg=16, tube=6)
        m.cyl(0.32, 0.81, 0.175, 0.042, 0.012, GOLD, rx=90, seg=16)
    for sd, x in SIDES:
        with m.on(f"shin_{sd}"):
            m.sphere(x * 0.115, 0.045, 0.045, 0.065, s, s=(0.82, 0.58, 1.42), seg=14, rings=10)


def ondel(
    m,
    face_mat=LACQUER_RED,
    dress_mat=BATIK_GRN,
    sash_mat=GOLD,
    crown_cols=("#d4386e", "#e2b22c", "#2d92c8", "#4ea844"),
    eye_glow=None,
):
    """Authentic Betawi Ondel-Ondel giant (ref_folklore_animals.png top-right): lacquered mask, gold crown, kembang kelapa starburst & batik silk."""
    gl = eye_glow or ("glow", "#ffbe38", {"emit": 2.4})
    # Draped pleated traditional Betawi silk robe (double bottom hem ring so Subsurf holds full length!)
    robe_spec = [
        (0.06, 0.365, 0.325, {"shin_L": 0.5, "shin_R": 0.5}),
        (0.14, 0.358, 0.318, {"shin_L": 0.5, "shin_R": 0.5}),
        (0.36, 0.342, 0.302, {"thigh_L": 0.5, "thigh_R": 0.5}),
        (0.68, 0.305, 0.268, {"hips": 1.0}),
        (0.96, 0.265, 0.232, {"hips": 1.0}),
        (1.18, 0.262, 0.224, {"spine": 1.0}),
        (1.36, 0.270, 0.222, {"chest": 1.0}),
        (1.46, 0.200, 0.162, {"chest": 1.0}),
        (1.51, 0.090, 0.080, {"chest": 1.0}),
    ]
    m.loft([oval_ring(0, y, 0, rx, rz, 22) for y, rx, rz, _ in robe_spec], dress_mat, cap=False, subsurf=1, bones=[w for *_, w in robe_spec], wrinkle=0.008)
    # Embroidered gold & crimson lower hem bands hugging the skirt tightly with matching bone weights
    for y, rx, rz, c_mat, bw in (
        (0.28, 0.352, 0.312, GOLD, {"shin_L": 0.25, "shin_R": 0.25, "thigh_L": 0.25, "thigh_R": 0.25}),
        (0.36, 0.345, 0.305, LACQUER_RED, {"thigh_L": 0.5, "thigh_R": 0.5}),
        (0.44, 0.336, 0.296, GOLD, {"thigh_L": 0.35, "thigh_R": 0.35, "hips": 0.3}),
        (0.95, 0.270, 0.238, sash_mat, {"hips": 1.0}),
    ):
        pts = [(math.cos(i / 28 * TAU) * rx, y, math.sin(i / 28 * TAU) * rz) for i in range(28)]
        m.tube(pts, 0.018, c_mat, seg=10, closed=True, bones=[bw] * 28)

    with m.on("chest"):
        # Gold brocade shawl (selendang) draped across shoulders & chest
        for x in (1, -1):
            m.tube([(x * 0.08, 1.48, 0), (x * 0.18, 1.46, 0), (x * 0.29, 1.42, 0)], [0.085, 0.10, 0.105], dress_mat, seg=14)
        m.tube([(-0.20, 1.46, 0.10), (0.0, 1.22, 0.24), (0.25, 0.98, 0.19)], [0.048, 0.056, 0.048], sash_mat, seg=12, steps=2, squash=(1.4, 0.45))
        for i in range(3):
            m.cyl(0, 1.38 - i * 0.075, 0.23, 0.046 - i * 0.006, 0.018, GOLD, rx=82, seg=16, bevel=0.004)

    # Carved glossy crimson Betawi mask + sculpted gold crown + Kembang Kelapa starburst!
    with m.on("head"):
        m.sphere(0, 1.68, 0.02, 0.195, face_mat, s=(1.0, 1.06, 0.76), seg=24, rings=16)
        m.sphere(0, 1.68, -0.05, 0.195, HAIR_BLK, s=(1.0, 1.06, 0.74), seg=20, rings=14)
        for x in (1, -1):
            m.sphere(x * 0.072, 1.72, 0.145, 0.042, IVORY, s=(1.22, 0.88, 0.48), seg=14, rings=10)
            m.sphere(x * 0.070, 1.718, 0.164, 0.019, gl, s=(1, 1, 0.5), seg=12, rings=8)
            m.tube([(x * 0.02, 1.775, 0.155), (x * 0.08, 1.808, 0.142), (x * 0.15, 1.772, 0.098)], [0.010, 0.016, 0.005], HAIR_BLK, seg=8)
            m.sphere(x * 0.205, 1.66, 0.0, 0.044, GOLD, s=(0.5, 1.32, 0.95), seg=14, rings=10)
        # Prominent carved nose, thick curved mustache & open smiling/fierce mouth
        m.sphere(0, 1.66, 0.172, 0.032, face_mat, s=(0.9, 1.3, 1.0), seg=14, rings=10)
        m.tube([(-0.095, 1.622, 0.145), (-0.035, 1.632, 0.172), (0, 1.625, 0.176), (0.035, 1.632, 0.172), (0.095, 1.622, 0.145)], [0.008, 0.020, 0.018, 0.020, 0.008], HAIR_BLK, seg=10, steps=2)
        m.sphere(0, 1.585, 0.150, 0.058, ("cloth", "#3e0a10"), s=(1.25, 0.50, 0.48), seg=14, rings=8)
        # Ornate embossed gold crown headband
        m.lathe([(0.165, 1.78), (0.175, 1.83), (0.158, 1.88), (0.125, 1.91)], GOLD, seg=24, squash=0.88)
        # Iconic radiating Kembang Kelapa bamboo sticks topped with colorful paper blossoms
        for i in range(17):
            a = math.radians(-80 + i * 10)
            ln = 0.37 + 0.055 * (i % 2)
            dx, dy = math.sin(a), math.cos(a)
            z = -0.04 if i % 2 else 0.02
            m.tube([(dx * 0.10, 1.84 + dy * 0.05, z), (dx * ln * 0.7, 1.84 + dy * ln * 0.7, z), (dx * ln, 1.84 + dy * ln, z + 0.02)], [0.006, 0.006, 0.003], ("bamboo", "#c8b478"), seg=6)
            m.sphere(dx * ln, 1.84 + dy * ln, z + 0.02, 0.034, ("paper", crown_cols[i % 4]), seg=10, rings=7, disp=0.18, disp_freq=6.0)
            m.sphere(dx * ln * 0.72, 1.84 + dy * ln * 0.72, z + 0.02, 0.026, ("paper", crown_cols[(i + 2) % 4]), seg=10, rings=7, disp=0.18, disp_freq=6.0)

    # Flowing sleeves & lacquered hands
    for s, x in SIDES:
        p = arm_pts(x, 1.42)
        ws = limb_weights(len(p), f"upperarm_{s}", f"forearm_{s}")
        m.tube(p, [0.10, 0.092, 0.086, 0.086, 0.082, 0.072], dress_mat, seg=14, steps=2, bones=ws, wrinkle=0.006)
        with m.on(f"forearm_{s}"):
            m.sphere(p[-1][0], p[-1][1] - 0.04, 0.03, 0.082, face_mat, s=(0.8, 1.1, 0.9), seg=16, rings=10)
            m.ring(p[-1][0], p[-1][1] + 0.05, 0.02, 0.076, 0.018, GOLD, seg=18, tube=8)


def mask(m, face_mat=IVORY, accent_mat=LACQUER_RED, glow_mat=None, hair_mat=HAIR_BLK):
    """Floating carved traditional Javanese/Balinese Topeng wooden demon mask with fangs & gold crown rays."""
    gl = glow_mat or ("glow", "#ffb52a", {"emit": 2.8})
    with m.on("head"):
        m.sphere(0, 1.30, 0, 0.33, face_mat, s=(0.86, 1.10, 0.44), seg=24, rings=16)
        for x in (1, -1):
            m.sphere(x * 0.115, 1.37, 0.128, 0.066, ("cloth", "#140b0a"), s=(1.2, 0.75, 0.36), seg=14, rings=10)
            m.sphere(x * 0.115, 1.37, 0.150, 0.028, gl, s=(1.2, 0.8, 0.5), seg=12, rings=8)
            m.tube([(x * 0.03, 1.45, 0.145), (x * 0.14, 1.52, 0.115), (x * 0.25, 1.46, 0.05)], [0.014, 0.026, 0.006], hair_mat, seg=8)
            m.sphere(x * 0.165, 1.22, 0.102, 0.052, accent_mat, s=(1, 1, 0.42), seg=12, rings=8)
            m.tube([(x * 0.068, 1.15, 0.125), (x * 0.082, 1.09, 0.155), (x * 0.072, 1.04, 0.148)], [0.022, 0.014, 0.003], IVORY, seg=8)
        m.sphere(0, 1.30, 0.158, 0.052, accent_mat, s=(0.9, 1.3, 0.9), seg=14, rings=10)
        m.sphere(0, 1.14, 0.118, 0.095, ("cloth", "#3e0a10"), s=(1.4, 0.55, 0.42), seg=14, rings=8)
        # Carved gilded crown rays
        for i in range(9):
            a = math.radians(-64 + i * 16)
            m.tube(
                [(math.sin(a) * 0.22, 1.30 + math.cos(a) * 0.30, -0.02),
                 (math.sin(a) * 0.34, 1.32 + math.cos(a) * 0.44, -0.05),
                 (math.sin(a) * 0.40, 1.30 + math.cos(a) * 0.56, 0.0)],
                [0.044, 0.032, 0.004], GOLD if i % 2 else accent_mat, seg=8, steps=2,
            )
    with m.on("chest"):
        for i in range(7):
            m.tube([(-0.20 + i * 0.066, 1.10, -0.05), (-0.24 + i * 0.08, 0.85, -0.10), (-0.20 + i * 0.066, 0.58 - (i % 2) * 0.10, -0.04)], [0.032, 0.026, 0.004], accent_mat if i % 2 else hair_mat, seg=8)


def mud(m, c_mat=MUD_WET, d_mat=MUD_DARK, glow_mat=None):
    """Wet glossy Jakarta flood-mud golem rising from churning sludge with stray blue flip-flop on head."""
    gl = glow_mat or ("glow", "#c8ff4a", {"emit": 2.8})
    with m.on("hips"):
        m.lathe([(0.52, 0.0), (0.44, 0.08), (0.34, 0.32), (0.29, 0.70)], d_mat, seg=24)
    m.tube([(0, 0.55, 0), (0, 0.82, 0), (0, 1.12, 0), (0, 1.42, 0)], [0.27, 0.23, 0.21, 0.20], d_mat, seg=18, steps=2, bones=[{"hips": 1}, {"hips": 1}, {"spine": 1}, {"chest": 1}])
    for i in range(14):
        b = ("hips", "spine", "chest")[i % 3]
        y = {"hips": 0.62, "spine": 1.05, "chest": 1.35}[b]
        with m.on(b):
            a = i * 2.4
            m.rock(math.cos(a) * 0.16, y + 0.09 * math.sin(i), math.sin(a) * 0.14, 0.18, c_mat if i % 2 else d_mat, disp=0.22)
    with m.on("head"):
        m.rock(0, 1.62, 0.04, 0.195, c_mat, s=(1.1, 0.92, 1.0), disp=0.18)
        for x in (1, -1):
            m.sphere(x * 0.075, 1.66, 0.195, 0.032, gl, s=(1.2, 0.95, 0.6), seg=12, rings=8)
        m.sphere(0, 1.54, 0.195, 0.075, ("mud", "#18100a"), s=(1.5, 0.75, 0.48), seg=14, rings=8)
        # Iconic stray blue Indonesian rubber sandal jepit stuck on top!
        m.box(0.09, 1.79, 0.02, 0.21, 0.036, 0.095, ("rubber", "#2876c4"), bevel=0.014, segs=2, ry=30, rz=12)
        m.tube([(0.02, 1.81, 0.02), (0.09, 1.85, 0.04), (0.14, 1.81, -0.02)], 0.008, ("rubber", "#e2e6ea"), seg=6)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.tube([(x * 0.20, 1.42, 0), (x * 0.36, 1.20, 0.02), (x * 0.38, 1.05, 0.05)], [0.125, 0.105, 0.095], c_mat, seg=14)
        with m.on(f"forearm_{s}"):
            m.tube([(x * 0.38, 1.08, 0.05), (x * 0.40, 0.86, 0.08), (x * 0.38, 0.68, 0.10)], [0.098, 0.145, 0.055], d_mat, seg=14)
            for i in range(3):
                m.tube([(x * 0.38 + (i - 1) * 0.06, 0.74, 0.10), (x * 0.38 + (i - 1) * 0.07, 0.50 - i * 0.03, 0.10)], [0.038, 0.005], c_mat, seg=8)


def rat(m):
    """Gritty realistic giant Jakarta sewer rat (QUAD rig) with bristled fur, pink scaly tail & glowing eyes."""
    fur_rat = ("fur", "#564a42", {"scale": 7.0})
    pink = ("skin", "#c88e88", {"scale": 7.0})
    realistic_quad(m, fur_rat, ("fur", "#362e28", {"scale": 7.0}), ("fur", "#786c62", {"scale": 7.0}), slim=1.02, tail=False, headshape="none")
    with m.on("tail"):
        m.tube([(0, 0.62, -0.62), (0.06, 0.50, -0.92), (-0.05, 0.50, -1.24), (0.06, 0.58, -1.55)], [0.048, 0.034, 0.022, 0.005], pink, seg=12, steps=3)
    with m.on("head"):
        m.tube([(0, 0.82, 0.50), (0, 0.85, 0.68), (0, 0.80, 0.88), (0, 0.76, 1.04)], [0.155, 0.175, 0.105, 0.036], fur_rat, seg=16, steps=2)
        m.sphere(0, 0.765, 1.05, 0.034, pink, seg=12, rings=8)
        for x in (1, -1):
            m.sphere(x * 0.088, 0.895, 0.80, 0.032, ("glow", "#9ef834", {"emit": 2.8}), seg=12, rings=8)
            m.sphere(x * 0.165, 1.00, 0.60, 0.102, pink, s=(1.0, 1.0, 0.28), seg=16, rings=10)
            m.box(x * 0.020, 0.70, 0.99, 0.022, 0.085, 0.018, IVORY, bevel=0.004, segs=2)
    with m.on("chest"):
        for i in range(6):
            m.crystal(0, 0.86, 0.30 - i * 0.12, 0.035, 0.14, ("glow", "#9ef834", {"emit": 2.2}) if i % 2 else ("stone", "#3e342c"), rx=-22, sides=5)


def shadow(m):
    """Tall dark obsidian/indigo spirit in tattered shadow robes with glowing violet rune slit."""
    realistic_robe_spirit(
        m,
        robe_mat=("cloth", "#1b182c", {"rough": 0.92, "scale": 5.0}),
        lining_mat=("cloth", "#100e1c", {"rough": 0.94, "scale": 5.0}),
        skin_mat=("cloth", "#221e36", {"rough": 0.88, "scale": 6.0}),
        hair_mat=("hair", "#0a0812", {"scale": 6.0}),
        eye_glow=("glow", "#9a7aff", {"emit": 3.0}),
        tatters=14,
    )
    with m.on("chest"):
        m.box(0, 1.24, 0.135, 0.048, 0.26, 0.018, ("glow", "#7a5cf0", {"emit": 2.6}), bevel=0.006, segs=2, taper=0.45, rx=4)


def book(m):
    """Animated leather-bound grimoire/textbook with flapping covers, fanned printed pages & toothed maw."""
    cover = ("leather", "#7e1e2c", {"scale": 5.0, "wear": 0.45})
    spine_m = ("leather", "#58141e", {"scale": 5.0})
    page_m = ("paper", "#e6dcc2", {"scale": 7.0})
    with m.on("chest"):
        m.box(0, 1.30, -0.04, 0.095, 0.62, 0.105, spine_m, bevel=0.022, segs=3)
        for i in range(4):
            m.box(0, 1.08 + i * 0.145, -0.092, 0.082, 0.018, 0.010, GOLD, bevel=0.002, segs=2)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.box(x * 0.24, 1.30, 0.0, 0.46, 0.64, 0.044, cover, bevel=0.014, segs=2, ry=-14 * x)
            m.box(x * 0.24, 1.30, -0.026, 0.36, 0.52, 0.006, GOLD, bevel=0.002, segs=2, ry=-14 * x)
            for i in range(4):
                m.box(x * 0.22, 1.30, 0.036 + i * 0.016, 0.42 - i * 0.02, 0.58, 0.009, page_m, bevel=0.002, segs=2, ry=(-14 - i * 4) * x)
    with m.on("head"):
        for x in (1, -1):
            m.sphere(x * 0.125, 1.40, 0.122, 0.056, IVORY, s=(1, 1.1, 0.6), seg=14, rings=10)
            m.sphere(x * 0.122, 1.40, 0.155, 0.026, ("glow", "#ff3428", {"emit": 2.8}), seg=12, rings=8)
        for i in range(8):
            m.cyl(-0.16 + i * 0.046, 1.20, 0.122, 0.016, 0.068, IVORY, r2=0.002, rx=180, seg=8)
            m.cyl(-0.16 + i * 0.046, 1.06, 0.122, 0.016, 0.058, IVORY, r2=0.002, seg=8)
        m.tube([(0, 1.12, 0.10), (0.02, 1.00, 0.22), (0.05, 0.85, 0.26)], [0.052, 0.042, 0.008], ("cloth", "#b8283a"), seg=10, steps=2, squash=(1.4, 0.35))


WAYANG_BODY = [
    (-0.16, 0.02), (-0.05, 0.06), (0.0, 0.45), (0.05, 0.06), (0.20, 0.02), (0.14, 0.50),
    (0.20, 0.86), (0.12, 1.05), (0.20, 1.30), (0.24, 1.46), (0.08, 1.50), (-0.08, 1.50),
    (-0.24, 1.46), (-0.18, 1.30), (-0.10, 1.05), (-0.20, 0.86), (-0.14, 0.50),
]


def wayang(m, base_mat=WOOD_DARK, gold_mat=GOLD, red_mat=LACQUER_RED, glow_mat=None):
    """Authentic embossed gilded buffalo-leather Javanese Wayang Kulit puppet with horn control rods."""
    gl = glow_mat or ("glow", "#ffb52a", {"emit": 2.6})
    with m.on("spine"):
        m.profile(WAYANG_BODY, 0.036, base_mat, bevel=0.006, segs=2)
        m.profile([(x * 0.84, 0.10 + y * 0.90) for x, y in WAYANG_BODY], 0.050, gold_mat, bevel=0.006, segs=2)
        m.profile([(x * 0.70, 0.18 + y * 0.82) for x, y in WAYANG_BODY], 0.062, red_mat, bevel=0.005, segs=2)
        for i in range(9):
            m.sphere(0, 0.62 + i * 0.09, 0.036, 0.020, gold_mat if i % 2 else gl, s=(1.4, 0.7, 0.45), seg=10, rings=7)
    with m.on("head"):
        prof = [
            (-0.06, 1.48), (0.05, 1.48), (0.10, 1.56), (0.20, 1.60), (0.30, 1.63), (0.16, 1.68),
            (0.14, 1.76), (0.05, 1.86), (0.10, 2.00), (0.02, 2.12), (-0.08, 1.98), (-0.20, 2.02),
            (-0.30, 1.90), (-0.22, 1.76), (-0.26, 1.62), (-0.12, 1.58),
        ]
        m.profile(prof, 0.036, base_mat, bevel=0.006, segs=2)
        m.profile([(x * 0.86, 1.72 + (y - 1.72) * 0.86) for x, y in prof], 0.050, gold_mat, bevel=0.005, segs=2)
        m.sphere(0.10, 1.70, 0.032, 0.022, gl, s=(1.6, 0.65, 0.5), seg=12, rings=8)
        for i in range(5):
            m.sphere(-0.20 + i * 0.05, 1.84 + i * 0.035, 0.030, 0.018, red_mat, seg=10, rings=7)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.profile([(x * 0.20, 1.46), (x * 0.26, 1.42), (x * 0.32, 1.16), (x * 0.26, 1.14)], 0.030, gold_mat, bevel=0.005, segs=2)
        with m.on(f"forearm_{s}"):
            m.profile([(x * 0.26, 1.18), (x * 0.33, 1.18), (x * 0.36, 0.90), (x * 0.44, 0.76), (x * 0.33, 0.80), (x * 0.30, 0.90)], 0.030, gold_mat, bevel=0.005, segs=2)
            m.tube([(x * 0.33, 0.90, 0), (x * 0.36, 0.18, 0.02)], 0.009, IVORY, seg=8)


KERIS_PTS = [
    (0.0, 0.0), (0.05, 0.02), (0.02, 0.14), (0.07, 0.26), (0.015, 0.40), (0.06, 0.54),
    (0.01, 0.68), (0.045, 0.80), (0.0, 1.0), (-0.03, 0.80), (-0.06, 0.66), (-0.02, 0.54),
    (-0.07, 0.40), (-0.02, 0.27), (-0.07, 0.14), (-0.03, 0.03),
]


def keris(m):
    """Floating mystical Javanese Keris with folded Damascus pamor steel blade, carved teak hilt & spiritual wisps."""
    pamor = ("damascus", "#9aa4b0", {"scale": 5.0})
    glow = ("glow", "#64ffd4", {"emit": 2.8})
    with m.on("chest"):
        with m.at(0, 1.45, 0, rz=180, s=1.15):
            m.profile(KERIS_PTS, 0.030, pamor, bevel=0.008, segs=2)
            m.profile([(x * 0.36, 0.08 + y * 0.84) for x, y in KERIS_PTS], 0.042, glow, bevel=0.004, segs=2)
        # Carved teak warangka boat-crossguard & curved pistol hilt + gold mendak collar
        m.profile([(-0.20, 1.42), (0.22, 1.46), (0.16, 1.55), (-0.10, 1.55)], 0.068, WOOD_TEAK, bevel=0.014, segs=3)
        m.tube([(0, 1.54, 0), (0.02, 1.66, 0.01), (0.07, 1.76, 0.03), (0.05, 1.84, 0.05)], [0.042, 0.038, 0.044, 0.022], WOOD_DARK, seg=14, steps=2)
        m.ring(0, 1.56, 0, 0.048, 0.014, GOLD, seg=20, tube=8)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            for i in range(3):
                m.tube([(x * 0.05, 1.40 - i * 0.05, -0.03), (x * 0.30, 1.50 - i * 0.12, -0.12), (x * 0.52, 1.36 - i * 0.18, -0.20)], [0.028, 0.022, 0.003], glow, seg=8, steps=2)


# ---------------------------------------------------------------- Sumatra, Bali & Regional Folklore (Chapter 4-7)
def begu(m, skin_mat=("skin", "#4b4f44", {"scale": 5.5}), rag_mat=("cloth", "#262822", {"rough": 0.94, "scale": 6.0}), eye_glow=None):
    """Tall gaunt Sumatran Begu Ganjang spirit with skeletal proportions, exposed ribs & elongated finger claws."""
    gl = eye_glow or ("glow", "#ffd842", {"emit": 2.8})
    realistic_human(m, skin=skin_mat, top_mat=rag_mat, bottom_mat=rag_mat, sleeve=0.22, bulk=0.72, face=False, shoes=False, belt=False)
    with m.on("head"):
        m.tube([(0, 1.46, 0), (0, 1.55, 0.02), (0, 1.63, 0.03)], [0.042, 0.034, 0.038], skin_mat, seg=12)
        m.sphere(0, 1.70, 0.03, 0.102, skin_mat, s=(0.82, 1.30, 0.95), seg=20, rings=14, disp=0.05)
        for x in (1, -1):
            m.sphere(x * 0.036, 1.735, 0.108, 0.024, ("cloth", "#0c0c08"), s=(1.0, 1.3, 0.48), seg=12, rings=8)
            m.sphere(x * 0.036, 1.735, 0.122, 0.010, gl, seg=10, rings=8)
        m.sphere(0, 1.62, 0.098, 0.032, ("cloth", "#0c0c08"), s=(0.88, 1.65, 0.55), seg=12, rings=8)
        for i in range(9):
            m.tube([(-0.08 + i * 0.020, 1.81, -0.02), (-0.11 + i * 0.028, 1.58, -0.09), (-0.10 + i * 0.025, 1.26, -0.10)], [0.022, 0.020, 0.003], HAIR_BLK, seg=8, steps=2)
    with m.on("chest"):
        for i in range(4):
            m.tube([(-0.11, 1.22 + i * 0.06, 0.075), (0, 1.20 + i * 0.06, 0.118), (0.11, 1.22 + i * 0.06, 0.075)], 0.009, ("stone", "#6a6e5c"), seg=8)
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            for i in range(4):
                m.tube([(x * 0.22 + (i - 1.5) * 0.018, 0.88, 0.02), (x * 0.24 + (i - 1.5) * 0.042, 0.68, 0.05), (x * 0.24 + (i - 1.5) * 0.048, 0.48, 0.09)], [0.014, 0.010, 0.002], skin_mat, seg=6, steps=2)
        with m.on(f"shin_{s}"):
            m.box(x * 0.088, 0.03, 0.05, 0.065, 0.045, 0.21, skin_mat, bevel=0.016, segs=2)


def forest_spirit(m):
    """Mossy rainforest guardian spirit with sculpted wooden antlers & tropical leaf mantle."""
    realistic_robe_spirit(
        m,
        robe_mat=("foliage", "#3f6834", {"scale": 4.5}),
        lining_mat=("foliage", "#284622", {"scale": 4.5}),
        skin_mat=("skin", "#8ea878", {"scale": 5.5}),
        hair_mat=("foliage", "#243c1c", {"scale": 5.0}),
        eye_glow=("glow", "#c8ff4e", {"emit": 2.8}),
        tatters=12,
    )
    with m.on("head"):
        for x in (1, -1):
            m.tube([(x * 0.065, 1.77, 0), (x * 0.17, 1.95, -0.02), (x * 0.16, 2.10, 0.02), (x * 0.25, 2.22, 0.04)], [0.025, 0.019, 0.013, 0.003], ("bark", "#6e5232"), seg=10, steps=2)
            m.tube([(x * 0.16, 1.99, -0.01), (x * 0.29, 2.04, 0.03)], [0.013, 0.003], ("bark", "#6e5232"), seg=8)
    with m.on("chest"):
        leaf_m = ("foliage", "#5ca038", {"scale": 6.0})
        for i in range(12):
            a = i / 12 * TAU
            m.box(math.cos(a) * 0.17, 1.46, math.sin(a) * 0.13, 0.095, 0.012, 0.165, leaf_m, bevel=0.004, segs=2, ry=-math.degrees(a) + 90, rx=38)


def water_spirit(m, body_mat=("ice", "#3896bc", {"scale": 4.0}), crest_mat=("ice", "#1f628a", {"scale": 4.0}), glow_mat=None):
    """Fluid sculpted swirling sea-water vortex spirit with foaming crest rings & aquatic fins."""
    gl = glow_mat or ("glow", "#98f0ff", {"emit": 2.6})
    pts = [(0.0, 0.0, 0), (0.09, 0.20, 0.04), (-0.08, 0.44, -0.03), (0.05, 0.72, 0.02), (0, 0.98, 0), (0, 1.20, 0), (0, 1.38, 0), (0, 1.50, 0)]
    ws = [{"shin_L": 1}, {"shin_L": 1}, {"thigh_R": 1}, {"hips": 1}, {"hips": 1}, {"spine": 1}, {"chest": 1}, {"chest": 1}]
    m.tube(pts, [0.34, 0.27, 0.22, 0.17, 0.14, 0.15, 0.18, 0.07], body_mat, seg=18, steps=3, bones=ws, subsurf=1)
    with m.on("hips"):
        for i in range(4):
            m.ring(0, 0.12 + i * 0.20, 0, 0.35 - i * 0.05, 0.016, gl, seg=24, tube=8, rx=8 * (-1) ** i, arc=0.72, ry=i * 80)
    with m.on("head"):
        m.sphere(0, 1.66, 0.01, 0.138, body_mat, s=(0.92, 1.10, 1.0), seg=20, rings=14)
        for i in range(9):
            a = math.radians(-60 + i * 15)
            m.tube([(math.sin(a) * 0.10, 1.70 + math.cos(a) * 0.08, -0.02), (math.sin(a) * 0.20, 1.74 + math.cos(a) * 0.20, -0.10), (math.sin(a) * 0.30, 1.62 + math.cos(a) * 0.22, -0.18)], [0.038, 0.032, 0.004], crest_mat if i % 2 else body_mat, seg=8, steps=2)
        for x in (1, -1):
            m.sphere(x * 0.05, 1.68, 0.128, 0.025, gl, s=(1.3, 0.8, 0.6), seg=12, rings=8)
    for s, x in SIDES:
        p = arm_pts(x) + [(x * 0.34, 0.72, 0.06)]
        lws = limb_weights(len(p), f"upperarm_{s}", f"forearm_{s}")
        m.tube(p, [0.070, 0.055, 0.050, 0.055, 0.068, 0.088, 0.018], body_mat, seg=14, steps=2, bones=lws)


def fog(m):
    """Billowing layered cool pale-grey mist specter with hollow dark eye voids & wispy vapor arms."""
    mists = (("cloth", "#cbd6d4", {"rough": 0.86}), ("cloth", "#aebebe", {"rough": 0.88}), ("cloth", "#92a4a6", {"rough": 0.90}))
    r = m.rng
    for i in range(22):
        b = ("hips", "spine", "chest", "head", "shin_L", "shin_R")[i % 6]
        y = {"hips": 0.85, "spine": 1.10, "chest": 1.35, "head": 1.60, "shin_L": 0.40, "shin_R": 0.55}[b]
        with m.on(b):
            m.sphere(r.uniform(-0.18, 0.18), y + r.uniform(-0.10, 0.10), r.uniform(-0.12, 0.11), r.uniform(0.14, 0.23), mists[i % 3], seg=14, rings=10, disp=0.14, disp_freq=3.5)
    with m.on("head"):
        for x in (1, -1):
            m.sphere(x * 0.075, 1.62, 0.225, 0.046, ("cloth", "#142022"), s=(1.0, 1.35, 0.5), seg=12, rings=8)
            m.sphere(x * 0.075, 1.62, 0.246, 0.018, ("glow", "#7effdc", {"emit": 2.8}), seg=10, rings=8)
        m.sphere(0, 1.48, 0.225, 0.055, ("cloth", "#142022"), s=(0.9, 1.45, 0.5), seg=12, rings=8)
    for s, x in SIDES:
        with m.on(f"forearm_{s}"):
            m.tube([(x * 0.22, 1.36, 0), (x * 0.36, 1.10, 0.05), (x * 0.36, 0.78, 0.12)], [0.115, 0.085, 0.012], mists[1], seg=12, steps=2)


def root(m):
    """Intertwined gnarled rainforest root entity."""
    realistic_roots(m)


def tiger(m):
    """Realistic muscular Sumatran Tiger (ref_folklore_animals.png bottom-right, QUAD rig)."""
    coat = ("fur", "#c86d24", {"scale": 4.0, "stripes": True, "stripe_scale": 2.4, "accent": "#140e0c"})
    dark = ("fur", "#1c1512", {"scale": 5.0})
    belly = ("fur", "#dfd4be", {"scale": 5.0})
    realistic_quad(m, coat, dark, belly, eye_glow=("glow", "#e8a82a", {"emit": 2.0}))


def pirate(m, coat_mat=("cloth", "#1d424e", {"rough": 0.86, "scale": 5.0}), skin_mat=("skin", "#7ea898", {"scale": 5.5}), glow_mat=None):
    """Spectral Nusantara/colonial ghost pirate in battered frock coat, gold-trimmed tricorne hat & flintlock."""
    gl = glow_mat or ("glow", "#4ef5d0", {"emit": 2.8})
    realistic_human(
        m, skin=skin_mat, top_mat=coat_mat, bottom_mat=("cloth", "#3b2f2a"), shoe_mat=LEATHER_BLK, sole_mat=RUBBER_BLK,
        sleeve=0.95, bulk=1.04, boot=True, hair=HAIR_BLK, hairstyle="none", glow_eyes=gl,
    )
    hat_m = ("leather", "#18151a", {"scale": 5.0, "wear": 0.5})
    with m.on("head"):
        m.lathe([(0.102, 1.725), (0.100, 1.79), (0.082, 1.845), (0.032, 1.868), (0.005, 1.870)], hat_m, seg=24)
        rim = []
        for i in range(36):
            a = i / 36 * TAU
            c = math.cos(3 * (a - math.pi / 2))
            rim.append((math.cos(a) * (0.155 + 0.044 * c), 1.775 - 0.030 * c, math.sin(a) * (0.155 + 0.044 * c)))
        m.tube(rim, 0.012, GOLD, seg=8, closed=True)
        for k in range(1, 4):
            t = k / 4
            m.tube([(x * (1 - t) + x / max(1e-4, math.hypot(x, z)) * 0.105 * t, y * (1 - t) + 1.735 * t, z * (1 - t) + z / max(1e-4, math.hypot(x, z)) * 0.105 * t) for x, y, z in rim], 0.015, hat_m, seg=8, closed=True)
        # Weathered skull badge on front tricorne brim + tangled pirate beard
        m.sphere(0, 1.805, 0.126, 0.025, IVORY, s=(1, 1, 0.6), seg=12, rings=8)
        for i in range(7):
            m.tube([(-0.056 + i * 0.0185, 1.60, 0.085), (-0.068 + i * 0.022, 1.50, 0.115), (-0.048 + i * 0.016, 1.41, 0.105)], [0.016, 0.013, 0.003], ("hair", "#2b3e3a"), seg=6)
    with m.on("hips"):
        m.loft([oval_ring(0, 0.99, 0, 0.185, 0.145, 18), oval_ring(0, 0.80, 0, 0.225, 0.175, 18), oval_ring(0, 0.62, 0, 0.265, 0.205, 18)], coat_mat, cap=False, subsurf=1, wrinkle=0.006)
        m.box(0, 0.99, 0.135, 0.19, 0.058, 0.028, ("cloth", "#9e2028"), bevel=0.008, segs=2)
    m.pistol_prop(BRASS, gl, s=1.12, long=0.07)


def sand(m):
    """Sculpted coastal sandstone titan with miniature sandcastle turret, beach parasol & bleached shells."""
    s_light = ("stone", "#caa064", {"scale": 6.0})
    s_dark = ("stone", "#98703c", {"scale": 6.0})
    realistic_golem(m, s_light, s_dark, ("glow", "#46d8ff", {"emit": 2.4}), disp=0.16)
    with m.on("head"):
        m.cyl(0, 1.82, 0, 0.075, 0.11, s_light, r2=0.095, seg=14, bevel=0.008)
        m.cyl(0.02, 1.90, 0, 0.009, 0.26, WOOD_TEAK, seg=8)
        m.cyl(0.02, 2.13, 0, 0.18, 0.065, ("cloth", "#c83868"), r2=0.006, seg=14)
    with m.on("chest"):
        for i in range(4):
            m.sphere(-0.18 + i * 0.12, 1.50 + 0.03 * (i % 2), 0.18, 0.038, IVORY, s=(1.0, 0.8, 0.5), seg=10, rings=7)


def leak(m):
    """Floating Balinese Leak head & flaming spiritual tendrils (ref_folklore_animals.png bottom-left)."""
    skin = ("skin", "#9e6a42", {"scale": 5.5})
    hair_w = ("hair", "#dad6cc", {"scale": 6.0})
    fire_o = ("glow", "#ff6a18", {"emit": 3.0})
    fire_y = ("glow", "#ffc632", {"emit": 3.0})
    with m.on("head"):
        m.sphere(0, 1.30, 0, 0.225, skin, s=(0.94, 1.08, 0.96), seg=24, rings=16, disp=0.05)
        for x in (1, -1):
            m.sphere(x * 0.082, 1.34, 0.185, 0.054, IVORY, s=(1, 1, 0.55), seg=14, rings=10)
            m.sphere(x * 0.082, 1.34, 0.214, 0.024, ("glow", "#ff2818", {"emit": 3.2}), seg=12, rings=8)
            # Curving Balinese boar tusks
            m.tube([(x * 0.065, 1.15, 0.175), (x * 0.11, 1.08, 0.24), (x * 0.10, 1.24, 0.285)], [0.022, 0.017, 0.003], IVORY, seg=10, steps=2)
        # Long undulating crimson Balinese Rangda tongue
        m.tube([(0, 1.14, 0.18), (0.02, 0.96, 0.29), (-0.03, 0.72, 0.30), (0.04, 0.50, 0.24)], [0.052, 0.048, 0.035, 0.006], ("skin", "#a82422"), seg=12, steps=3, squash=(1.2, 0.5))
        # Wild halo of white hair & flame locks + carved gold Balinese crown
        for i in range(15):
            a = math.radians(-105 + i * 15)
            m.tube([(math.sin(a) * 0.19, 1.36 + math.cos(a) * 0.19, -0.04), (math.sin(a) * 0.35, 1.36 + math.cos(a) * 0.35, -0.10), (math.sin(a) * 0.44, 1.18 + math.cos(a) * 0.42, -0.12)], [0.054, 0.040, 0.005], hair_w if i % 3 else fire_o, seg=8, steps=2)
        m.lathe([(0.19, 1.46), (0.21, 1.52), (0.18, 1.57)], GOLD, seg=24, rx=-12)
    with m.on("chest"):
        for i in range(8):
            a = i / 8 * TAU
            m.tube([(math.cos(a) * 0.09, 1.06, math.sin(a) * 0.09), (math.cos(a) * 0.15, 0.84, math.sin(a) * 0.15), (math.cos(a + 0.4) * 0.05, 0.48 + 0.06 * (i % 2), math.sin(a + 0.4) * 0.05)], [0.054, 0.046, 0.004], fire_o if i % 2 else fire_y, seg=8, steps=2)


def fire_spirit(m):
    """Volcanic magma & sculpted flame spirit."""
    core = ("stone", "#281410", {"scale": 5.0})
    f1 = ("glow", "#ff5218", {"emit": 3.2})
    f2 = ("glow", "#ffc638", {"emit": 3.0})
    realistic_robe_spirit(m, core, ("stone", "#1c0e0a"), core, core, ("glow", "#fff0a0", {"emit": 3.2}), headless=True)
    for i in range(18):
        bone = ("hips", "spine", "chest", "head")[i % 4]
        y = {"hips": 0.60, "spine": 0.95, "chest": 1.25, "head": 1.55}[bone]
        with m.on(bone):
            t = i * 2.399
            r = 0.165
            m.tube([(math.cos(t) * r, y, math.sin(t) * r * 0.8), (math.cos(t + 0.3) * r * 1.35, y + 0.20, math.sin(t + 0.3) * r), (math.cos(t + 0.7) * r * 0.9, y + 0.44, math.sin(t + 0.7) * r * 0.6)], [0.065, 0.048, 0.004], f1 if i % 2 else f2, seg=8, steps=2)
    with m.on("head"):
        m.rock(0, 1.62, 0.02, 0.14, core, s=(0.92, 1.1, 0.95), disp=0.20)
        for x in (1, -1):
            m.sphere(x * 0.052, 1.645, 0.132, 0.028, ("glow", "#fff6c0", {"emit": 3.4}), s=(1.4, 0.7, 0.5), seg=12, rings=8)
        m.sphere(0, 1.56, 0.132, 0.038, ("glow", "#fff6c0", {"emit": 3.2}), s=(1.4, 0.6, 0.4), seg=12, rings=8)


def golem_stone(m):
    """Ancient mossy volcanic andesite temple guardian golem."""
    st = ("stone", "#6e6a60", {"scale": 3.5, "moss": 0.45})
    dk = ("stone", "#423e38", {"scale": 3.5, "moss": 0.25})
    realistic_golem(m, st, dk, ("glow", "#ffb03c", {"emit": 2.8}), disp=0.22, angular=True)
    with m.on("chest"):
        for x in (1, -1):
            m.box(x * 0.30, 1.62, -0.02, 0.20, 0.09, 0.20, st, bevel=0.024, segs=2, rz=-18 * x)


def entity(m):
    """Cosmic interdimensional rift entity with faceted cyan energy crystal head & orbiting golden astrolabe rings."""
    realistic_robe_spirit(
        m,
        robe_mat=("cloth", "#2c185e", {"rough": 0.80, "scale": 5.0}),
        lining_mat=("cloth", "#1b0e3e", {"rough": 0.86, "scale": 5.0}),
        skin_mat=("holo", "#4ef0d8", {"emit": 1.6}),
        hair_mat=("cloth", "#180c34"),
        eye_glow=("glow", "#ffffff", {"emit": 3.0}),
        tatters=14,
        headless=True,
    )
    with m.on("head"):
        m.crystal(0, 1.55, 0, 0.135, 0.34, ("glow", "#54f0d8", {"emit": 2.8}), sides=6)
        for i in range(3):
            m.ring(0, 1.70, 0, 0.23 + i * 0.052, 0.011, GOLD if i % 2 == 0 else ("glow", "#ff4fa0", {"emit": 2.4}), rx=30 + i * 50, rz=i * 40, seg=28, tube=8)
    with m.on("chest"):
        for i in range(8):
            a = i / 8 * TAU
            m.crystal(math.cos(a) * 0.36, 1.20 + 0.14 * math.sin(a * 2), math.sin(a) * 0.30, 0.042, 0.14, ("ice", "#8c68e8"), sides=5)


# ---------------------------------------------------------------- Kalimantan, Sulawesi, Maluku, Papua, Jakarta Finale (Chapter 6-10)
def poacher_drone(m):
    """Olive-drab tactical poacher drone with underslung steel net-capture pod."""
    camo = ("paint", "#46542e", {"rough": 0.48, "scale": 4.0, "wear": 0.45})
    realistic_drone(m, camo, GUNMETAL, ("glow", "#ff5224", {"emit": 2.8}), ("paint", "#c89020"))
    with m.on("chest"):
        m.box(0, 1.19, -0.05, 0.28, 0.13, 0.22, ("paint", "#303a20", {"rough": 0.5}), bevel=0.025, segs=2)
        m.ring(0, 1.10, 0.05, 0.095, 0.012, STEEL, rx=90, seg=20, tube=6)


def croc(m, main_mat=("scales", "#4d5840", {"scale": 4.0}), plate_mat=("scales", "#353e2c", {"scale": 4.5}), glow_mat=None, metal_mat=GUNMETAL):
    """Realistic Indonesian Saltwater Crocodile (ref_folklore_animals.png bottom-right, QUAD rig)."""
    gl = glow_mat or ("glow", "#e8a428", {"emit": 2.4})
    belly = ("scales", "#9e9c7a", {"scale": 5.0})
    with m.at(s=(1.32, 0.78, 1.0)):
        realistic_quad(m, main_mat, plate_mat, belly, tail=False, headshape="none")
    with m.on("chest"):
        for i in range(5):
            m.box(0, 0.74, 0.42 - i * 0.12, 0.40, 0.075, 0.10, plate_mat, bevel=0.020, segs=2)
            for x in (1, -1):
                m.cyl(x * 0.12, 0.76, 0.42 - i * 0.12, 0.036, 0.10, plate_mat, r2=0.005, seg=8)
    with m.on("hips"):
        for i in range(4):
            m.box(0, 0.73, -0.20 - i * 0.13, 0.36 - i * 0.03, 0.075, 0.105, plate_mat, bevel=0.020, segs=2)
    with m.on("tail"):
        m.tube([(0, 0.55, -0.60), (0, 0.50, -0.96), (0, 0.46, -1.34), (0, 0.44, -1.72)], [0.185, 0.138, 0.088, 0.022], main_mat, seg=14, steps=3, squash=(1.1, 0.85))
        for i in range(7):
            m.cyl(0, 0.65 - i * 0.03, -0.66 - i * 0.14, 0.038, 0.13, plate_mat, r2=0.005, seg=8)
    with m.on("head"):
        m.box(0, 0.67, 0.96, 0.34, 0.125, 0.80, main_mat, bevel=0.042, segs=3, rx=-3)
        m.box(0, 0.74, 0.94, 0.24, 0.048, 0.64, plate_mat, bevel=0.018, segs=2, rx=-3)
        m.box(0, 0.49, 0.92, 0.30, 0.075, 0.74, metal_mat, bevel=0.028, segs=2, rx=7)
        for x in (1, -1):
            m.sphere(x * 0.125, 0.79, 0.68, 0.064, plate_mat, seg=14, rings=10)
            m.sphere(x * 0.150, 0.805, 0.722, 0.030, gl, seg=12, rings=8)
            for i in range(8):
                m.cyl(x * 0.138, 0.615, 0.70 + i * 0.088, 0.020, 0.075, IVORY, r2=0.002, rx=180, seg=8)
                m.cyl(x * 0.124, 0.525, 0.72 + i * 0.084, 0.018, 0.068, IVORY, r2=0.002, seg=8)


def swamp(m):
    """Moss-draped peat-swamp bog creature with hanging green algae tendrils."""
    mud(m, ("mud", "#3d4c2c", {"scale": 4.0}), ("mud", "#26301c", {"scale": 4.0}), ("glow", "#ffc632", {"emit": 2.6}))
    moss = ("foliage", "#52762e", {"scale": 5.0})
    with m.on("head"):
        for i in range(9):
            m.tube([(-0.12 + i * 0.03, 1.76, 0.0), (-0.17 + i * 0.043, 1.58, 0.10 - abs(i - 4) * 0.03), (-0.17 + i * 0.043, 1.32, 0.12)], [0.028, 0.024, 0.004], moss, seg=8, steps=2)
    with m.on("chest"):
        for i in range(5):
            m.tube([(-0.22 + i * 0.11, 1.50, 0.06), (-0.24 + i * 0.12, 1.24, 0.25), (-0.20 + i * 0.10, 0.94, 0.23)], [0.028, 0.024, 0.004], moss, seg=8, steps=2)


def mining_robot(m):
    """Heavy tracked industrial yellow mining bot with safety helmet & halogen headlamp."""
    yel = ("paint", "#d4981e", {"rough": 0.36, "scale": 3.5, "wear": 0.50, "rust": 0.18})
    realistic_robot(m, yel, GUNMETAL, GUNMETAL, ("glow", "#fff0a0", {"emit": 2.8}), bulk=1.28, headkind="cube", hands="claw", tread=True)
    with m.on("head"):
        m.sphere(0, 1.76, 0.0, 0.148, ("paint", "#e2b224", {"rough": 0.28}), s=(1.04, 0.62, 1.04), seg=20, rings=12)
        m.cyl(0, 1.79, 0.105, 0.042, 0.048, ("glow", "#fff6cc", {"emit": 3.0}), rx=82, seg=16)


def drill(m):
    """Heavy weathered crimson & industrial-yellow tunneling robot with dual spiral drills."""
    red = ("paint", "#9e3c2a", {"rough": 0.42, "scale": 3.5, "wear": 0.50, "rust": 0.20})
    yel = ("paint", "#d4981e", {"rough": 0.38, "scale": 3.5, "wear": 0.45})
    realistic_robot(m, red, yel, GUNMETAL, ("glow", "#ffe14a", {"emit": 2.6}), bulk=1.15, headkind="cube", hands="drill")


def port_robot(m):
    """Industrial cobalt-blue & high-vis orange container-port security bot with hazard stripes & rifle."""
    blue = ("paint", "#265a92", {"rough": 0.38, "scale": 3.5, "wear": 0.48, "rust": 0.14})
    org = ("paint", "#d46422", {"rough": 0.40, "scale": 4.0, "wear": 0.40})
    realistic_robot(m, blue, org, GUNMETAL, ("glow", "#ffe14a", {"emit": 2.6}), bulk=1.18, headkind="cube", hands="hand")
    with m.on("chest"):
        for i in range(5):
            m.box(-0.18 + i * 0.09, 1.20, 0.17, 0.044, 0.058, 0.020, ("paint", "#d8a820") if i % 2 else GUNMETAL, bevel=0.004, segs=2, rz=20)
    m.pistol_prop(GUNMETAL, ("glow", "#ffe14a", {"emit": 2.6}), s=1.35, long=0.10)


def wood_statue(m, wood_mat=WOOD_TEAK, dark_mat=WOOD_DARK, paint_mat=("paint", "#a6242c", {"rough": 0.62, "scale": 5.0})):
    """Carved Indonesian hardwood ceremonial guardian statue with crescent Toraja-style crest & crimson bands."""
    realistic_human(m, skin=wood_mat, top_mat=wood_mat, bottom_mat=dark_mat, sleeve=0.0, face=False, shoes=False, bulk=1.05, belt=False)
    with m.on("head"):
        m.box(0, 1.66, 0, 0.21, 0.31, 0.21, wood_mat, bevel=0.044, segs=3, taper=0.90)
        for x in (1, -1):
            m.sphere(x * 0.054, 1.70, 0.105, 0.034, IVORY, s=(1.2, 0.9, 0.5), seg=12, rings=8)
            m.sphere(x * 0.054, 1.70, 0.122, 0.015, ("glow", "#ffb52a", {"emit": 2.6}), seg=10, rings=8)
        m.box(0, 1.65, 0.118, 0.038, 0.115, 0.048, dark_mat, bevel=0.010, segs=2)
        m.box(0, 1.56, 0.108, 0.115, 0.024, 0.018, ("wood", "#261408"), bevel=0.004, segs=2)
        m.lathe([(0.145, 1.79), (0.125, 1.87), (0.068, 1.92)], paint_mat, seg=18)
        m.profile([(-0.26, 1.95), (-0.12, 1.86), (0.12, 1.86), (0.26, 1.95), (0.20, 1.99), (0, 1.92), (-0.20, 1.99)], 0.046, IVORY, bevel=0.008, segs=2)
    with m.on("chest"):
        for i in range(4):
            m.box(0, 1.10 + i * 0.09, 0.142, 0.23, 0.026, 0.018, paint_mat if i % 2 else IVORY, bevel=0.004, segs=2)
        m.box(0, 1.40, 0.0, 0.48, 0.095, 0.25, dark_mat, bevel=0.026, segs=2)
    for s, x in SIDES:
        with m.on(f"shin_{s}"):
            m.box(x * 0.12, 0.05, 0.04, 0.125, 0.095, 0.23, dark_mat, bevel=0.020, segs=2)
        with m.on(f"forearm_{s}"):
            m.ring(x * 0.29, 1.04, 0.01, 0.052, 0.014, paint_mat, seg=18, tube=6)


def sea_drone(m):
    """Maritime blue & yellow amphibious recon drone with rear thruster pod & hydrofoil fin."""
    sea = ("car_paint", "#1c7aa0", {"rough": 0.22, "scale": 4.0})
    yel = ("paint", "#daa822", {"rough": 0.30, "scale": 4.0})
    realistic_drone(m, sea, ("gunmetal", "#183242"), ("glow", "#68ffe4", {"emit": 2.8}), yel, guns=False)
    with m.on("chest"):
        m.cyl(0, 1.28, -0.48, 0.095, 0.38, yel, rx=90, seg=20, bevel=0.012)
        m.profile([(-0.04, 1.40), (0.04, 1.40), (0.02, 1.68), (-0.02, 1.68)], 0.22, yel, bevel=0.008, segs=2, z=-0.32)


def coral(m):
    """Living reef limestone golem bristling with branching staghorn corals."""
    c_pink = ("stone", "#c8586a", {"scale": 5.0})
    c_plum = ("stone", "#723c66", {"scale": 5.0})
    branches = (("stone", "#e2627e"), ("stone", "#de9a44"), ("stone", "#9858c8"), ("stone", "#e07a52"))

    def bits(mm):
        r = mm.rng
        for i in range(22):
            b = ("chest", "chest", "upperarm_L", "upperarm_R", "head", "spine")[i % 6]
            x, y, z = {"chest": (0, 1.45, -0.05), "upperarm_L": (0.34, 1.50, 0), "upperarm_R": (-0.34, 1.50, 0), "head": (0, 1.80, 0), "spine": (0, 1.15, -0.10)}[b]
            with mm.on(b):
                x += r.uniform(-0.14, 0.14)
                z += r.uniform(-0.12, 0.12)
                h = r.uniform(0.12, 0.26)
                mm.tube([(x, y, z), (x + r.uniform(-0.05, 0.05), y + h * 0.6, z), (x + r.uniform(-0.09, 0.09), y + h, z)], [0.032, 0.024, 0.016], branches[i % 4], seg=8, steps=2)

    realistic_golem(m, c_pink, c_plum, ("glow", "#68ffe4", {"emit": 2.6}), disp=0.20, extras=bits)


def hunter_robot(m):
    """Camo forest hunter droid with tattered stealth poncho & sniper carbine."""
    olive = ("paint", "#424a30", {"rough": 0.44, "scale": 4.0, "wear": 0.45})
    org = ("paint", "#cc4c22", {"rough": 0.36, "scale": 4.0})
    realistic_robot(m, olive, org, GUNMETAL, ("glow", "#ff3428", {"emit": 2.8}), bulk=1.02, headkind="visor", hands="claw")
    m.pistol_prop(GUNMETAL, ("glow", "#ff3428", {"emit": 2.8}), s=1.25, long=0.32)
    with m.on("chest"):
        m.profile([(-0.24, 1.50), (0.24, 1.50), (0.32, 0.85), (0.10, 0.95), (0, 0.80), (-0.10, 0.95), (-0.32, 0.85)], 0.026, ("cloth", "#343b24", {"rough": 0.90}), bevel=0.006, segs=2, z=-0.23)


def plant(m):
    """Carnivorous jungle Rafflesia root monster."""
    realistic_roots(
        m,
        bark_mat=("bark", "#3f662c", {"scale": 4.0}),
        dark_bark=("bark", "#26421c", {"scale": 4.0}),
        eye_glow=("glow", "#ffcf3a", {"emit": 2.8}),
        leaf_mat=("foliage", "#5ca83c", {"scale": 5.0}),
        flower_mat=("cloth", "#b82e58", {"rough": 0.68, "scale": 6.0}),
    )


def ice_golem(m):
    """Papua glacial alpine golem with razor hexagonal ice crystal clusters."""
    def bits(mm):
        for i in range(12):
            a = i / 12 * TAU
            with mm.on("chest"):
                mm.crystal(math.cos(a) * 0.22, 1.50, math.sin(a) * 0.15 - 0.04, 0.048, 0.30 + 0.10 * (i % 3), ICE_CRYSTAL, rz=-34 * math.cos(a), rx=34 * math.sin(a))

    realistic_golem(m, ("stone", "#52687c", {"scale": 4.0}), ("stone", "#2c3d4e", {"scale": 4.0}), ("glow", "#8cecff", {"emit": 2.8}), disp=0.22, angular=True, extras=bits)


def storm(m):
    """Thundercloud spirit crackling with sculpted jagged lightning arcs."""
    realistic_robe_spirit(
        m,
        robe_mat=("cloth", "#46628c", {"rough": 0.84, "scale": 4.5}),
        lining_mat=("cloth", "#2c4066", {"rough": 0.88, "scale": 4.5}),
        skin_mat=("cloth", "#a8c6e8", {"rough": 0.72, "scale": 5.0}),
        hair_mat=("hair", "#dce8f6", {"scale": 6.0}),
        eye_glow=("glow", "#ffffff", {"emit": 3.2}),
        tatters=12,
    )
    bolt = ("glow", "#fff078", {"emit": 3.2})
    for i in range(8):
        with m.on("chest" if i % 2 else "hips"):
            a = i / 8 * TAU
            y = 1.30 if i % 2 else 0.72
            m.tube([(math.cos(a) * 0.22, y, math.sin(a) * 0.20), (math.cos(a) * 0.34, y + 0.10, math.sin(a) * 0.30), (math.cos(a) * 0.30, y + 0.16, math.sin(a) * 0.34), (math.cos(a) * 0.46, y + 0.32, math.sin(a) * 0.40)], [0.016, 0.014, 0.012, 0.003], bolt, seg=6)


def expedition_robot(m):
    """Alpine research expedition droid with dual optics, leather field pack & rolled canvas bedroll."""
    cream = ("paint", "#dcd4c4", {"rough": 0.34, "scale": 4.0, "wear": 0.35})
    teal = ("paint", "#248072", {"rough": 0.36, "scale": 4.0})
    realistic_robot(m, cream, teal, GUNMETAL, ("glow", "#ffe14a", {"emit": 2.6}), bulk=1.08, headkind="dome", hands="hand", eye=2)
    m.pistol_prop(GUNMETAL, ("glow", "#ffe14a", {"emit": 2.6}), s=1.25, long=0.10)
    with m.on("chest"):
        m.box(0, 1.34, -0.27, 0.34, 0.40, 0.17, LEATHER_BRN, bevel=0.040, segs=3)
        m.cyl(-0.19, 1.56, -0.27, 0.058, 0.38, ("cloth", "#48643c", {"rough": 0.88}), rz=-90, seg=18, bevel=0.008)


def beast(m):
    """Mythic Nusantara highland predator with striped sea-teal coat, sweeping ivory horns & magenta dorsal fins."""
    coat = ("fur", "#286c6e", {"scale": 4.5, "stripes": True, "stripe_scale": 2.2, "accent": "#d8a62a"})
    realistic_quad(m, coat, ("fur", "#183a46", {"scale": 5.0}), ("fur", "#e4c288", {"scale": 5.0}), eye_glow=("glow", "#ff4fa0", {"emit": 2.8}))
    with m.on("head"):
        for x in (1, -1):
            m.tube([(x * 0.09, 0.96, 0.62), (x * 0.20, 1.18, 0.55), (x * 0.16, 1.38, 0.62)], [0.034, 0.024, 0.004], IVORY, seg=10, steps=2)
    with m.on("chest"):
        for i in range(6):
            m.profile([(-0.02, 0), (0.02, 0), (0.0, 0.22)], 0.11, ("glow", "#ff4fa0", {"emit": 2.2}), bevel=0.005, segs=2, x=0, y=0.86, z=0.36 - i * 0.12, rx=-20)


def elite_robot(m):
    """Sleek carbon-black & crimson corporate elite security android with cyan visor & pulse rifle."""
    crim = ("car_paint", "#c2243e", {"rough": 0.20, "scale": 4.0})
    realistic_robot(m, CARBON, crim, GUNMETAL, ("glow", "#46dcff", {"emit": 2.8}), bulk=1.06, headkind="visor", hands="claw")
    m.pistol_prop(GUNMETAL, ("glow", "#46dcff", {"emit": 2.8}), s=1.30, long=0.14)
    for s, x in SIDES:
        with m.on(f"upperarm_{s}"):
            m.box(x * 0.26, 1.54, 0, 0.19, 0.055, 0.24, crim, bevel=0.018, segs=2, rz=-20 * x)


def hologram(m):
    """Holographic scanline corporate employee with glowing magenta tie & emitter projection rings."""
    h1 = ("holo", "#58d8ff", {"emit": 1.6})
    h2 = ("holo", "#2ca4e0", {"emit": 1.4})
    h3 = ("holo", "#9cf2ff", {"emit": 1.8})
    realistic_human(
        m, skin=h1, top_mat=h2, bottom_mat=h2, shoe_mat=h2, sole_mat=h1,
        sleeve=0.95, belt=False, hair=h3, hairstyle="short", glow_eyes=("glow", "#ffffff", {"emit": 3.0}),
    )
    with m.on("chest"):
        m.box(0, 1.24, 0.132, 0.042, 0.28, 0.014, ("glow", "#ff4fa0", {"emit": 2.6}), bevel=0.004, segs=2, taper=0.5, rx=3)
        m.box(0.09, 1.34, 0.128, 0.068, 0.048, 0.010, ("glow", "#ffffff", {"emit": 2.4}), bevel=0.002, segs=2)
    with m.on("hips"):
        for i in range(3):
            m.ring(0, 0.05 + i * 0.05, 0, 0.35 - i * 0.05, 0.010, ("glow", "#68f0ff", {"emit": 2.4}), seg=28, tube=6)


def agent(m):
    """Sharp tailored corporate field agent in charcoal suit, crimson tie, dark shades, Bluetooth earpiece & pistol."""
    suit = ("cloth", "#1f2230", {"rough": 0.78, "scale": 6.0})
    realistic_human(
        m, skin=SKIN_ID, top_mat=suit, bottom_mat=suit, shoe_mat=LEATHER_BLK, sole_mat=RUBBER_BLK,
        sleeve=0.96, bulk=1.02, hair=HAIR_BLK, hairstyle="short", sunglasses=True,
    )
    with m.on("chest"):
        m.profile([(-0.055, 1.49), (0.055, 1.49), (0.0, 1.15)], 0.018, ("cloth", "#e8e6e0", {"rough": 0.80}), bevel=0.004, segs=2, z=0.122, rx=2)
        m.profile([(-0.016, 1.47), (0.016, 1.47), (0.025, 1.20), (0, 1.14), (-0.025, 1.20)], 0.018, ("cloth", "#b82438", {"rough": 0.55}), bevel=0.004, segs=2, z=0.132, rx=2)
    with m.on("head"):
        m.sphere(0.082, 1.655, 0.015, 0.012, ("glow", "#46dcff", {"emit": 2.8}), seg=10, rings=8)
    m.pistol_prop(GUNMETAL, ("glow", "#ff3b5a", {"emit": 2.4}), s=1.05)


# ---------------------------------------------------------------- Remaining Civilians
def civ_creator(m):
    """Trendy South Jakarta content creator in mustard streetwear jacket, blue jeans, pink bun & selfie ring-light."""
    jacket = ("cloth", "#d4b434", {"rough": 0.80, "scale": 5.5})
    pink_shoe = ("leather", "#c8467a", {"scale": 6.0})
    realistic_human(
        m, skin=SKIN_FAIR, top_mat=jacket, bottom_mat=DENIM_BLUE, shoe_mat=pink_shoe, sole_mat=SHOE_WHT,
        sleeve=0.95, bulk=0.96, hair=("hair", "#9e2c5a", {"scale": 6.0}), hairstyle="bun",
    )
    with m.on("forearm_R"):
        m.tube([(-0.30, 0.86, 0.04), (-0.30, 0.50, 0.05)], 0.009, STEEL, seg=10)
        m.box(-0.30, 0.44, 0.06, 0.075, 0.145, 0.012, GUNMETAL, bevel=0.004, segs=2)
        m.ring(-0.30, 0.44, 0.06, 0.115, 0.014, ("glow", "#fff6e0", {"emit": 2.8}), rx=90, seg=24, tube=8)


def civ_orangutan(m):
    """Realistic shaggy Sumatran Orangutan (rescued civilian, ref_folklore_animals.png bottom-right)."""
    fur_org = ("fur", "#9c441c", {"scale": 4.5})
    fur_dk = ("fur", "#6c2c10", {"scale": 4.5})
    face_lth = ("leather", "#4c403a", {"scale": 6.5, "wear": 0.25})
    realistic_human(
        m, skin=fur_org, top_mat=fur_org, bottom_mat=fur_org, hands_mat=face_lth,
        sleeve=0.0, bulk=1.18, belly=0.14, face=False, shoes=False, belt=False,
    )
    with m.on("head"):
        m.tube([(0, 1.48, -0.01), (0, 1.60, 0)], [0.115, 0.125], fur_org, seg=16)
        m.sphere(0, 1.68, -0.01, 0.168, fur_org, s=(1.0, 1.02, 0.96), seg=22, rings=14, disp=0.06)
        # Authentic Sumatran orangutan leathery oval face, brow ridge, muzzle & broad cheek flanges
        m.sphere(0, 1.665, 0.075, 0.118, face_lth, s=(1.04, 1.05, 0.74), seg=20, rings=14)
        m.sphere(0, 1.72, 0.118, 0.066, face_lth, s=(1.38, 0.44, 0.68), seg=16, rings=10)
        m.sphere(0, 1.60, 0.138, 0.082, ("leather", "#66564e", {"scale": 6.5}), s=(1.10, 0.76, 0.85), seg=18, rings=12)
        m.tube([(-0.050, 1.585, 0.198), (0, 1.576, 0.214), (0.050, 1.585, 0.198)], [0.003, 0.006, 0.003], ("leather", "#2e201c"), seg=8)
        for x in (1, -1):
            m.sphere(x * 0.014, 1.64, 0.198, 0.007, EYE_DARK, seg=8, rings=6)
            m.sphere(x * 0.048, 1.69, 0.148, 0.019, ("wood", "#2c180c"), seg=12, rings=8)
            m.sphere(x * 0.046, 1.696, 0.164, 0.005, ("glow", "#ffffff", {"emit": 1.6}), seg=8, rings=6)
            m.sphere(x * 0.136, 1.645, 0.055, 0.082, face_lth, s=(0.60, 1.28, 0.58), seg=16, rings=10, rz=6 * x)
        # Long shaggy auburn hair framing crown & beard
        for i in range(11):
            a = math.radians(-70 + i * 14)
            m.tube([(math.sin(a) * 0.09, 1.75 + math.cos(a) * 0.07, 0.03), (math.sin(a) * 0.16, 1.74 + math.cos(a) * 0.10, -0.03), (math.sin(a) * 0.20, 1.66 + math.cos(a) * 0.11, -0.13)], [0.046, 0.034, 0.005], fur_org, seg=8, steps=2)
        for i in range(5):
            m.tube([((i - 2) * 0.028, 1.56, 0.11), ((i - 2) * 0.034, 1.48, 0.14), ((i - 2) * 0.028, 1.38, 0.14)], [0.028, 0.022, 0.005], fur_dk, seg=8, steps=2)
    # Iconic long shaggy fur drapes hanging off forearms & chest
    for s, x in SIDES:
        for b, y0, y1, X in ((f"upperarm_{s}", 1.40, 1.20, 0.26), (f"forearm_{s}", 1.12, 0.94, 0.34)):
            with m.on(b):
                for i in range(5):
                    y = y0 + (y1 - y0) * i / 4
                    m.tube([(X * x, y, -0.01), ((X + 0.045) * x, y - 0.08, -0.045 + (i % 2) * 0.03), ((X + 0.052) * x, y - 0.18, -0.06 + (i % 2) * 0.04)], [0.048, 0.034, 0.005], fur_org if i % 2 else fur_dk, seg=8, steps=2)
        with m.on("chest"):
            for i in range(4):
                m.tube([(x * (0.05 + i * 0.05), 1.42 - i * 0.02, 0.09), (x * (0.06 + i * 0.055), 1.31, 0.17), (x * (0.05 + i * 0.05), 1.16 - (i % 2) * 0.05, 0.21)], [0.044, 0.032, 0.005], fur_org, seg=8, steps=2)
        with m.on(f"shin_{s}"):
            m.sphere(x * 0.138, 0.045, 0.05, 0.068, face_lth, s=(0.85, 0.60, 1.55), seg=14, rings=10)


ENEMIES_PBR_REST = {
    "mannequin": (mannequin, "humanoid", 1.8),
    "cleaning_robot": (cleaning_robot, "humanoid", 1.5),
    "mascot": (mascot, "humanoid", 2.0),
    "atm": (atm, "humanoid", 1.9),
    "freezer_ghost": (freezer_ghost, "humanoid", 1.7),
    "doll": (doll, "humanoid", 0.95),
    "pocong": (pocong, "humanoid", 1.8),
    "kuntilanak": (kuntilanak, "humanoid", 1.8),
    "tuyul": (tuyul, "humanoid", 0.9),
    "ondel": (ondel, "humanoid", 2.7),
    "mask": (mask, "humanoid", 1.0),
    "mud": (mud, "humanoid", 1.7),
    "rat": (rat, "quad", 0.8),
    "shadow": (shadow, "humanoid", 1.85),
    "book": (book, "humanoid", 0.8),
    "wayang": (wayang, "humanoid", 1.9),
    "keris": (keris, "humanoid", 1.1),
    "begu": (begu, "humanoid", 3.1),
    "forest_spirit": (forest_spirit, "humanoid", 1.7),
    "water_spirit": (water_spirit, "humanoid", 1.8),
    "fog": (fog, "humanoid", 1.6),
    "root": (root, "humanoid", 1.6),
    "tiger": (tiger, "quad", 1.2),
    "pirate": (pirate, "humanoid", 1.8),
    "sand": (sand, "humanoid", 2.0),
    "leak": (leak, "humanoid", 1.2),
    "fire_spirit": (fire_spirit, "humanoid", 1.4),
    "golem": (golem_stone, "humanoid", 2.4),
    "entity": (entity, "humanoid", 1.9),
    "poacher_drone": (poacher_drone, "humanoid", 1.0),
    "croc": (croc, "quad", 0.9),
    "swamp": (swamp, "humanoid", 1.9),
    "mining_robot": (mining_robot, "humanoid", 2.1),
    "drill": (drill, "humanoid", 1.6),
    "port_robot": (port_robot, "humanoid", 2.0),
    "wood_statue": (wood_statue, "humanoid", 1.7),
    "sea_drone": (sea_drone, "humanoid", 1.0),
    "coral": (coral, "humanoid", 2.0),
    "hunter_robot": (hunter_robot, "humanoid", 1.9),
    "plant": (plant, "humanoid", 1.9),
    "ice_golem": (ice_golem, "humanoid", 2.4),
    "storm": (storm, "humanoid", 1.6),
    "expedition_robot": (expedition_robot, "humanoid", 1.8),
    "beast": (beast, "quad", 1.2),
    "elite_robot": (elite_robot, "humanoid", 1.9),
    "hologram": (hologram, "humanoid", 1.8),
    "agent": (agent, "humanoid", 1.8),
    "civ_creator": (civ_creator, "humanoid", 1.7),
    "civ_orangutan": (civ_orangutan, "humanoid", 1.35),
}
