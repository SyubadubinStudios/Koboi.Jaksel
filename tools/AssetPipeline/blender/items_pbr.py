"""All 32 realistic PBR gameplay items, pickups, destructible props & projectiles (Subsurf + Cycles baked)."""
import math

from pbr_bake import TAU

# Shared realistic materials
STEEL = ("steel", "#9ea6b0", {"rough": 0.26, "scale": 4.0})
GUNMETAL = ("gunmetal", "#252930", {"rough": 0.34, "scale": 4.0})
CHROME = ("chrome", "#cdd4dc", {"rough": 0.12, "scale": 4.0})
BRASS = ("brass", "#b88e3a", {"rough": 0.28, "scale": 5.0})
GOLD = ("gold", "#d2a234", {"rough": 0.20, "scale": 6.0})
IRON = ("gunmetal", "#22252b", {"rough": 0.44, "scale": 5.0, "wear": 0.55})
WOOD_PINE = ("wood", "#9e7242", {"scale": 3.5})
WOOD_DARK = ("walnut", "#6b4724", {"scale": 3.5})
PAPER_WHT = ("paper", "#e8e2d2", {"scale": 6.0})
GLASS_CLR = ("glass", "#a8dce8", {"scale": 4.0})
ICE_MAT = ("ice", "#b8e6f8", {"scale": 6.0})


# ---------------------------------------------------------------- 8 Gameplay Props & Pickups
def gas_melon(m):
    """Authentic Indonesian 3 kg LPG green steel cylinder (Tabung Gas Melon) with welded seam & brass valve."""
    green = ("paint", "#368a44", {"rough": 0.34, "scale": 4.0, "wear": 0.42, "rust": 0.12})
    green_d = ("paint", "#286e34", {"rough": 0.38, "scale": 4.0, "wear": 0.50})
    m.lathe([
        (0.11, -0.35), (0.21, -0.31), (0.275, -0.20), (0.285, -0.08),
        (0.285, 0.04), (0.25, 0.15), (0.16, 0.21), (0.075, 0.23),
    ], green, seg=32)
    # Welded equatorial belly seam & foot ring
    m.ring(0, -0.05, 0, 0.288, 0.009, green_d, seg=32, tube=8)
    m.lathe([(0.18, -0.37), (0.21, -0.37), (0.21, -0.31), (0.19, -0.30)], green_d, seg=28, cap=False)
    # Protective tubular collar shroud with cutout carry handles
    m.ring(0, 0.31, 0, 0.148, 0.016, green_d, seg=28, tube=10)
    for i in range(4):
        a = i / 4 * TAU + 0.4
        m.tube([(math.cos(a) * 0.165, 0.19, math.sin(a) * 0.165), (math.cos(a) * 0.148, 0.31, math.sin(a) * 0.148)], 0.015, green_d, seg=10)
    # Machined brass valve stem + pressure relief nut + glowing safety cap
    m.cyl(0, 0.22, 0, 0.042, 0.075, BRASS, seg=18, bevel=0.005)
    m.cyl(0, 0.27, 0, 0.022, 0.055, BRASS, seg=14, rx=90, bevel=0.003)
    m.sphere(0, 0.305, 0, 0.032, ("glow", "#ff5428", {"emit": 2.4}), seg=14, rings=10)
    # Stamped white specification band around middle
    m.cyl(0, -0.09, 0, 0.288, 0.085, ("paint", "#dad6ca", {"rough": 0.46, "scale": 5.0}), seg=32, cap=False)
    m.box(0, -0.05, 0.290, 0.18, 0.035, 0.008, ("paint", "#b42824"), bevel=0.002, segs=2)


def crate(m):
    """Weathered Indonesian timber shipping crate with recessed planks, bolted battens & iron corner brackets."""
    m.box(0, 0, 0, 0.88, 0.88, 0.88, WOOD_PINE, bevel=0.018, segs=2)
    for a in range(4):
        with m.at(0, 0, 0, ry=a * 90):
            for y in (0.40, -0.40):
                m.box(0, y, 0.46, 0.94, 0.125, 0.055, WOOD_DARK, bevel=0.012, segs=2)
            for x in (0.40, -0.40):
                m.box(x, 0, 0.46, 0.125, 0.72, 0.052, WOOD_DARK, bevel=0.012, segs=2)
            m.box(0, 0, 0.455, 0.115, 0.96, 0.042, WOOD_DARK, bevel=0.010, segs=2, rz=45)
            # Corner riveted iron brackets
            for sx in (1, -1):
                for sy in (1, -1):
                    m.box(sx * 0.42, sy * 0.42, 0.488, 0.10, 0.10, 0.016, IRON, bevel=0.004, segs=2)
                    m.sphere(sx * 0.40, sy * 0.40, 0.498, 0.012, STEEL, seg=8, rings=6)
    for sy in (1, -1):
        m.box(0, sy * 0.46, 0, 0.94, 0.055, 0.94, WOOD_DARK, bevel=0.014, segs=2)


def glass(m):
    """Tempered architectural storefront glass sheet in brushed aluminum channel frame."""
    m.box(0, 0, 0, 1.48, 1.38, 0.045, GLASS_CLR, bevel=0.008, segs=2)
    for s in (1, -1):
        m.box(s * 0.755, 0, 0, 0.068, 1.48, 0.098, STEEL, bevel=0.012, segs=2)
        m.box(0, s * 0.71, 0, 1.56, 0.068, 0.098, STEEL, bevel=0.012, segs=2)
        m.box(s * 0.715, 0, 0, 0.018, 1.38, 0.068, ("rubber", "#16181c"), bevel=0.004, segs=2)


def lamp_item(m):
    """Industrial enameled factory pendant lamp with spun aluminum reflector & warm Edison bulb."""
    enamel = ("paint", "#262b34", {"rough": 0.28, "metal": 0.45, "scale": 5.0})
    m.lathe([
        (0.032, 0.14), (0.048, 0.12), (0.055, 0.09), (0.14, 0.04), (0.185, 0.0),
        (0.175, -0.008), (0.13, 0.03), (0.045, 0.08),
    ], enamel, seg=28, cap=False)
    m.cyl(0, 0.12, 0, 0.025, 0.05, BRASS, seg=16, bevel=0.004)
    m.sphere(0, -0.015, 0, 0.098, ("glow", "#ffefc0", {"emit": 3.0}), s=(1.0, 1.15, 1.0), seg=20, rings=14)


def coffee(m):
    """Authentic Jaksel Iced Kopi Susu Gula Aren cup: chilled cup, layered coffee/milk, kraft sleeve, dome lid & green straw."""
    espresso = ("paint", "#3a2214", {"rough": 0.22, "scale": 6.0})
    milk_coffee = ("paint", "#b88a5a", {"rough": 0.20, "scale": 6.0})
    kraft = ("paper", "#b88f5c", {"scale": 8.0})
    lid = ("glass", "#e8eef2", {"scale": 6.0})
    m.lathe([(0.098, -0.20), (0.118, -0.04), (0.148, 0.16)], milk_coffee, seg=28)
    m.lathe([(0.096, -0.202), (0.104, -0.14)], espresso, seg=28)
    # Corrugated kraft cardboard heat sleeve + minimalist heart emblem
    m.lathe([(0.108, -0.13), (0.132, 0.04)], kraft, seg=28, cap=False)
    m.ring(0, -0.13, 0, 0.109, 0.005, kraft, seg=24, tube=6)
    m.ring(0, 0.04, 0, 0.133, 0.005, kraft, seg=24, tube=6)
    m.sphere(0, -0.04, 0.126, 0.036, ("glow", "#ff4f7a", {"emit": 2.2}), s=(1.0, 1.0, 0.35), seg=16, rings=10)
    # Snap-fit clear dome lid + eco straw
    m.lathe([(0.158, 0.155), (0.162, 0.185), (0.145, 0.225), (0.095, 0.255), (0.035, 0.262)], lid, seg=28)
    m.cyl(0.025, 0.16, 0, 0.014, 0.27, ("plastic", "#2a8e46", {"rough": 0.32}), rz=-10, seg=14, bevel=0.002)


def ice_tea(m):
    """Refreshing Indonesian Es Teh Manis glass with faceted ice cubes, citrus wedge & striped straw."""
    tea = ("glass", "#c86a1c", {"scale": 5.0})
    m.lathe([(0.098, -0.22), (0.106, -0.18), (0.142, 0.16)], tea, seg=28)
    m.ring(0, 0.162, 0, 0.142, 0.007, GLASS_CLR, seg=28, tube=8)
    # Translucent faceted glacial ice cubes floating at the top
    for i in range(4):
        a = i * 1.57 + 0.3
        m.box(math.cos(a) * 0.048, 0.13 + (i % 2) * 0.02, math.sin(a) * 0.048, 0.068, 0.065, 0.068, ICE_MAT, bevel=0.012, segs=2, rx=18 + i * 24, ry=i * 38)
    # Lemon wedge perched on glass rim
    m.cyl(-0.128, 0.155, 0, 0.068, 0.018, ("paint", "#e2b82a", {"rough": 0.42}), rz=86, seg=20, bevel=0.004)
    m.cyl(-0.126, 0.155, 0, 0.056, 0.020, ("paint", "#f4de78", {"rough": 0.35}), rz=86, seg=20)
    # Red drinking straw + cool condensation shimmer ring
    m.cyl(0.032, -0.10, 0, 0.013, 0.44, ("plastic", "#d8344c", {"rough": 0.3}), rz=-11, seg=14, bevel=0.002)
    m.ring(0, 0.0, 0, 0.165, 0.009, ("glow", "#54e0ff", {"emit": 2.2}), seg=28, tube=6)


def coin(m):
    """Minted gleaming Nusantara gold medallion coin with milled rim and embossed cowboy-hat crest."""
    m.cyl(0, 0, -0.026, 0.20, 0.052, GOLD, seg=32, rx=90, bevel=0.008)
    for s in (1, -1):
        m.ring(0, 0, s * 0.026, 0.175, 0.012, ("gold", "#e6ba46", {"rough": 0.16}), seg=32, tube=8, rx=90)
        m.ring(0, 0, s * 0.028, 0.145, 0.006, ("glow", "#ffe890", {"emit": 1.6}), seg=28, tube=6, rx=90)
    # Embossed Jaksel cowboy hat emblem on both faces
    hat = [(-0.10, -0.02), (0.10, -0.02), (0.125, 0.018), (0.055, 0.022), (0.044, 0.088), (-0.044, 0.088), (-0.055, 0.022), (-0.125, 0.018)]
    m.profile(hat, 0.072, BRASS, bevel=0.008, segs=2)


def collectible(m):
    """Luxury wrapped Jaksel collector's gift box with crimson satin wrap, brushed gold ribbon & sculpted bow."""
    wrap = ("paint", "#c42c6c", {"rough": 0.28, "metal": 0.18, "scale": 5.0})
    ribbon = ("gold", "#e0b23c", {"rough": 0.20, "scale": 6.0})
    m.box(0, -0.015, 0, 0.30, 0.27, 0.30, wrap, bevel=0.022, segs=3)
    m.box(0, 0.13, 0, 0.325, 0.065, 0.325, wrap, bevel=0.016, segs=3)
    m.box(0, 0.01, 0, 0.334, 0.315, 0.062, ribbon, bevel=0.008, segs=2)
    m.box(0, 0.01, 0, 0.062, 0.315, 0.334, ribbon, bevel=0.008, segs=2)
    # Sculpted 4-loop satin bow on top
    for i in range(4):
        a = i * 90 + 45
        with m.at(0, 0.175, 0, ry=a):
            m.tube([(0, 0, 0), (0.055, 0.075, 0.02), (0.11, 0.035, 0), (0.055, -0.005, -0.015), (0, 0, 0)], [0.014, 0.026, 0.024, 0.016, 0.012], ribbon, seg=10, steps=2, squash=(0.45, 1.2))
    m.sphere(0, 0.18, 0, 0.030, ("glow", "#ffe468", {"emit": 2.0}), seg=14, rings=10)


# ---------------------------------------------------------------- 24 Projectiles
def p_ball(m):
    m.sphere(0, 0, 0, 0.17, ("leather", "#b83068", {"scale": 6.0}), seg=22, rings=14)
    m.ring(0, 0, 0, 0.172, 0.016, GOLD, seg=24, tube=8, rx=22)
    m.ring(0, 0, 0, 0.172, 0.012, ("leather", "#e6c456"), seg=24, tube=6, rz=90, rx=22)


def p_bottle(m):
    m.lathe([(0.066, -0.17), (0.072, -0.14), (0.072, 0.03), (0.034, 0.10), (0.028, 0.18), (0.032, 0.195)], ("glass", "#24743e", {"scale": 5.0}), seg=24)
    m.cyl(0, -0.08, 0, 0.074, 0.085, PAPER_WHT, seg=24, cap=False)
    m.cyl(0, 0.192, 0, 0.032, 0.018, STEEL, seg=16, bevel=0.003)


def p_bubble(m):
    m.sphere(0, 0, 0, 0.175, ("holo", "#8ef0ff", {"emit": 1.6}), seg=22, rings=14)
    m.sphere(0.115, 0.115, 0.055, 0.068, ("holo", "#c8fbff", {"emit": 1.8}), seg=16, rings=10)
    m.sphere(-0.09, -0.10, 0.07, 0.048, ("holo", "#a4f4ff", {"emit": 1.6}), seg=14, rings=8)


def p_snack(m):
    # Puffed crinkled Indonesian foil snack bag with crimped seals
    foil = ("paint", "#d89020", {"rough": 0.24, "metal": 0.42, "scale": 6.0})
    m.sphere(0, 0, 0, 0.145, foil, s=(0.88, 1.05, 0.36), seg=18, rings=12, disp=0.08, disp_freq=6.0)
    for sy in (1, -1):
        m.box(0, sy * 0.155, 0, 0.24, 0.032, 0.014, foil, bevel=0.004, segs=2)
    m.box(0, 0.015, 0.052, 0.16, 0.085, 0.012, ("paint", "#b82028", {"rough": 0.32}), bevel=0.004, segs=2)


def p_coin(m):
    coin(m)


def p_ember(m):
    m.rock(0, 0, 0, 0.125, ("stone", "#281c18", {"scale": 6.0}), disp=0.26, angular=True)
    m.sphere(0, 0, 0, 0.105, ("glow", "#ff7a1e", {"emit": 3.2}), seg=16, rings=10, disp=0.14, disp_freq=5.0)
    m.tube([(0, 0, 0), (0, 0.15, -0.02), (0.02, 0.30, 0)], [0.095, 0.052, 0.004], ("glow", "#ffc842", {"emit": 2.8}), seg=12, steps=2)


def p_mud(m):
    mud_m = ("mud", "#4a3826", {"scale": 5.0})
    m.rock(0, 0, 0, 0.165, mud_m, disp=0.25)
    m.sphere(0.115, 0.065, 0.03, 0.062, mud_m, seg=12, rings=8, disp=0.18)
    m.sphere(-0.095, -0.075, -0.04, 0.052, mud_m, seg=12, rings=8, disp=0.18)


def p_page(m):
    # Slightly arched fluttering textbook page with dark text rules
    m.box(0, 0, 0, 0.26, 0.010, 0.34, PAPER_WHT, bevel=0.003, segs=2, rx=12, rz=16)
    for i in range(5):
        m.box(0, 0.007, -0.10 + i * 0.05, 0.19 - (i % 2) * 0.04, 0.003, 0.014, ("paper", "#3c3228"), rx=12, rz=16)


def p_arrow(m):
    m.cyl(0, 0, -0.35, 0.016, 0.70, ("wood", "#6b4220"), rx=90, seg=12)
    m.cyl(0, 0, 0.34, 0.054, 0.17, GOLD, r2=0.003, rx=90, seg=10)
    m.ring(0, 0, 0.33, 0.022, 0.008, ("glow", "#ffbe38", {"emit": 2.6}), seg=16, tube=6, rx=90)
    for i in range(3):
        with m.at(0, 0, -0.28, rz=i * 120):
            m.box(0, 0.035, 0, 0.008, 0.055, 0.14, ("glow", "#ffb028", {"emit": 2.2}), bevel=0.002, segs=2)


def p_leaf(m):
    leaf = ("foliage", "#4ea836", {"scale": 6.0})
    vein = ("glow", "#a8ff5a", {"emit": 2.0})
    outline = [(0, -0.22), (0.065, -0.10), (0.095, 0.02), (0.055, 0.14), (0, 0.24), (-0.055, 0.14), (-0.095, 0.02), (-0.065, -0.10)]
    for i in range(3):
        m.profile(outline, 0.016, leaf, bevel=0.005, segs=2, rx=55 + i * 32, ry=i * 60)
        m.cyl(0, 0, 0, 0.008, 0.36, vein, rx=55 + i * 32, ry=i * 60, seg=8)


def p_splash(m):
    water = ("ice", "#6ad8ff", {"scale": 5.0})
    m.sphere(0, 0, 0, 0.165, water, s=(1.0, 1.18, 1.0), seg=20, rings=12, disp=0.12, disp_freq=4.0)
    m.tube([(0, 0, -0.06), (0, 0.04, -0.20), (0, 0.06, -0.34)], [0.115, 0.065, 0.006], ("glow", "#b8f4ff", {"emit": 2.2}), seg=12, steps=2)


def p_sand(m):
    m.rock(0, 0, 0, 0.175, ("stone", "#c8a46c", {"scale": 8.0}), disp=0.20)


def p_fire(m):
    m.sphere(0, 0, 0, 0.145, ("glow", "#ffd24a", {"emit": 3.4}), seg=18, rings=12, disp=0.14, disp_freq=5.0)
    m.tube([(0, 0, 0), (0, 0.05, -0.20), (0, 0.12, -0.44)], [0.155, 0.095, 0.005], ("glow", "#ff5218", {"emit": 3.0}), seg=14, steps=3)


def p_rock(m):
    m.rock(0, 0, 0, 0.20, ("stone", "#6a645a", {"scale": 5.0}), disp=0.26, angular=True)


def p_splinter(m):
    m.cyl(0, 0, -0.26, 0.068, 0.52, ("bark", "#7d552c", {"scale": 5.0}), r2=0.005, rx=90, seg=8)
    m.cyl(0.025, 0.015, -0.18, 0.032, 0.34, ("wood", "#a87640"), r2=0.004, rx=84, ry=6, seg=7)


def p_coral(m):
    c1 = ("stone", "#d85a76", {"scale": 7.0})
    c2 = ("stone", "#db9242", {"scale": 7.0})
    for i in range(5):
        a = i * 1.257
        m.tube(
            [(0, 0, 0), (math.cos(a) * 0.11, math.sin(a) * 0.11, 0.04 * i - 0.08), (math.cos(a) * 0.20, math.sin(a) * 0.20, 0.02)],
            [0.058, 0.042, 0.020], c1 if i % 2 else c2, seg=10, steps=2,
        )


def p_spore(m):
    m.sphere(0, 0, 0, 0.125, ("glow", "#b8ff4e", {"emit": 2.6}), seg=18, rings=12, disp=0.12, disp_freq=6.0)
    tend = ("foliage", "#5e3c82", {"scale": 6.0})
    for i in range(6):
        a = i / 6 * TAU
        m.tube([(0, 0, 0), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.05), (math.cos(a) * 0.22, math.sin(a) * 0.16, -0.06)], [0.022, 0.014, 0.003], tend, seg=8, steps=2)


def p_ice(m):
    m.crystal(0, 0, -0.28, 0.095, 0.56, ICE_MAT, rx=90, sides=6)
    m.crystal(0.05, 0.04, -0.16, 0.048, 0.28, ("glow", "#a8ecff", {"emit": 2.0}), rx=82, ry=14, sides=6)


def p_bolt(m):
    m.sphere(0, 0, 0, 0.115, ("glow", "#ff4a62", {"emit": 3.4}), seg=18, rings=12)
    m.ring(0, 0, 0, 0.175, 0.015, STEEL, seg=24, tube=8, rx=90)
    m.ring(0, 0, 0, 0.155, 0.010, ("glow", "#ffd0d8", {"emit": 2.6}), seg=22, tube=6, rx=90)


def p_tyre(m):
    m.wheel(0.065, 0, 0, 0.25, 0.13, spokes=5, rim_mat=STEEL, tire_mat=("rubber", "#16171b"), both_sides=True)


def p_tag(m):
    tag_col = ("paper", "#e8c83c", {"scale": 7.0})
    outline = [(-0.13, -0.22), (0.13, -0.22), (0.13, 0.11), (0.0, 0.23), (-0.13, 0.11)]
    m.profile(outline, 0.028, tag_col, bevel=0.006, segs=2)
    m.box(0, -0.04, 0.018, 0.185, 0.058, 0.008, ("paint", "#c42028"), bevel=0.003, segs=2, rz=-18)
    m.ring(0, 0.155, 0.0, 0.026, 0.008, BRASS, seg=18, tube=6, rx=90)


def p_crate(m):
    with m.at(s=0.42):
        crate(m)


def p_cannonball(m):
    m.sphere(0, 0, 0, 0.17, IRON, seg=22, rings=14, disp=0.03, disp_freq=8.0)
    m.cyl(0, 0.15, 0, 0.042, 0.04, BRASS, seg=14, bevel=0.005)
    m.tube([(0, 0.18, 0), (0.03, 0.23, 0.02), (0.06, 0.25, 0.05)], 0.010, ("cloth", "#8a7858"), seg=8)
    m.sphere(0.065, 0.255, 0.055, 0.036, ("glow", "#ff8424", {"emit": 3.4}), seg=12, rings=8)


def p_glitch(m):
    mats = (("holo", "#ff4fa0", {"emit": 2.4}), ("holo", "#54f0d8", {"emit": 2.4}), ("holo", "#ffd23a", {"emit": 2.4}))
    for i in range(5):
        m.box(
            math.cos(i * 1.9) * 0.085, math.sin(i * 2.3) * 0.085, math.cos(i * 3.1) * 0.075,
            0.13, 0.13, 0.13, mats[i % 3], bevel=0.014, segs=2, rx=i * 30, ry=i * 50,
        )


ITEMS_PBR = {
    "gas_melon": gas_melon, "crate": crate, "glass": glass, "lamp": lamp_item,
    "coffee": coffee, "ice_tea": ice_tea, "coin": coin, "collectible": collectible,
    "p_ball": p_ball, "p_bottle": p_bottle, "p_bubble": p_bubble, "p_snack": p_snack,
    "p_coin": p_coin, "p_ember": p_ember, "p_mud": p_mud, "p_page": p_page,
    "p_arrow": p_arrow, "p_leaf": p_leaf, "p_splash": p_splash, "p_sand": p_sand,
    "p_fire": p_fire, "p_rock": p_rock, "p_splinter": p_splinter, "p_coral": p_coral,
    "p_spore": p_spore, "p_ice": p_ice, "p_bolt": p_bolt, "p_tyre": p_tyre,
    "p_tag": p_tag, "p_crate": p_crate, "p_cannonball": p_cannonball, "p_glitch": p_glitch,
}

ITEM_TEX_TIERS = {
    "gas_melon": 384, "crate": 384, "glass": 384, "lamp": 384,
    "coffee": 384, "ice_tea": 384, "coin": 384, "collectible": 384,
}
