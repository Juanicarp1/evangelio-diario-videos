from engine import *

def W(x0, x1, lt, a, d): return lerp(x0, x1, ramp(lt, a, d))
MARY = (0.25, 0.40, 0.70); JOSEPH = (0.55, 0.42, 0.28)

# ===== V1 manzana =====
def a_hook(c, lt, d, t):
    garden(c, t); apple(c, CX, 620, 95 + 5 * math.sin(t * 3)); redx(c, CX, 620, 130, ramp(lt, 0.6, 0.6))
def a_fruit(c, lt, d, t):
    garden(c, t); big_tree(c, CX, t)
    stage_text(c, "?", CX, 470, 140, (1, 0.9, 0.4), ramp(lt, 0.3, 0.3))
    tag(c, "\u00abfruto\u00bb", CX, 760, ramp(lt, d * 0.55, 0.3), 44)
def a_paint(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    frame_picture(c, CX, 640, 340, 260); apple(c, CX, 660, 64)
    tag(c, "siglos despu\u00e9s", CX, 470, ramp(lt, 0.6, 0.3))
def a_problem(c, lt, d, t):
    garden(c, t, 1.0); big_tree(c, CX, t)
    snake(c, CX + 10, 520, t, 1.0)
    c.set_source_rgba(0.1, 0.0, 0.1, 0.35 * ramp(lt, 0.5, 1.0)); c.rectangle(0, 0, SW, SH); c.fill()
    tag(c, "DESCONFIAR DE DIOS", CX, 800, ramp(lt, d * 0.45, 0.3), 36)
def a_verse(c, lt, d, t):
    garden(c, t, 1.0); big_tree(c, CX - 60, t)
    k = ramp(lt, 0.5, 1.2)
    c.set_source_rgb(*SKIN); c.set_line_width(40); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(1400, 760); c.line_to(lerp(1360, 1080, k), lerp(740, 620, k)); c.stroke()
    c.set_source_rgb(0.95, 0.55, 0.20); c.arc(lerp(1330, 1060, k), lerp(730, 600, k), 20, 0, 6.283); c.fill()
def a_end(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, 1150, GY - 140, 60); rays(c, 1150, GY - 140, 16, 1100, 0.2, t)
    hills(c, (0.08, 0.05, 0.07), GY + 20, 90, 2.0, 0.0)
    c.save(); c.translate(-260, 0); big_tree(c, CX, t, fruits=False); c.restore()
    c.set_source_rgba(0, 0, 0, 0.5); c.rectangle(560, 300, 260, 600); c.fill()
    cross(c, 1150, GY - 40, 1.2)

# ===== V2 ayudate =====
def b_hook(c, lt, d, t):
    sky(c, 'day', t); land(c, 'desert')
    c.set_source_rgb(0.55, 0.38, 0.22); c.rectangle(CX - 8, 560, 16, 280); c.fill()
    c.set_source_rgb(0.85, 0.70, 0.45); c.rectangle(CX - 300, 470, 600, 170); c.fill()
    stage_text(c, "\u00abAy\u00fadate que", CX, 540, 50, (0.3, 0.18, 0.08)); stage_text(c, "yo te ayudar\u00e9\u00bb", CX, 605, 50, (0.3, 0.18, 0.08))
    redx(c, CX, 555, 160, ramp(lt, 1.0, 0.6))
def b_refran(c, lt, d, t):
    sky(c, 'day', t); land(c, 'desert')
    for i, x in enumerate((720, 960, 1200)):
        person(c, x, GY + 30, 0.95, robe=BRO[i], face=1 if i == 0 else -1)
        a = ramp(lt, 0.3 + i * 0.6, 0.3); bubble(c, x, 520, 190, 110, a); stage_text(c, "bla bla", x, 535, 34, (0.3, 0.3, 0.3), a)
def b_contra(c, lt, d, t):
    wall_climb(c, t)
    k = (math.sin(lt * 3) + 1) / 2
    person(c, 960, lerp(GY + 30, GY - 120, k * (1 - ramp(lt, d * 0.6, 0.4))), 0.95, robe=(0.45, 0.40, 0.35), face=1, arms=((2.6, 0.2), (-2.6, -0.2)), shake=0.4, t=t)
def b_weak(c, lt, d, t):
    wall_climb(c, t)
    person(c, 960, GY + 30, 0.95, robe=(0.45, 0.40, 0.35), face=1, kneel=1.0, head_down=1.0, arms=((-0.8, -1.6), (-0.9, -1.4)))
    tag(c, "YA NO PUEDE M\u00c1S", CX, 470, ramp(lt, d * 0.5, 0.3))
def b_lift(c, lt, d, t):
    wall_climb(c, t)
    k = ramp(lt, 0.6, 1.6)
    sky_hand(c, 960, GY - 240 - 110 * k, ramp(lt, 0, 0.6), t)
    person(c, 960, GY + 30 - 110 * k, 0.95, robe=(0.45, 0.40, 0.35), face=1, kneel=1 - k, arms=((lerp(0.3, 2.8, ramp(lt, 0.3, 0.4)), 0.1), (lerp(-0.3, -2.8, ramp(lt, 0.3, 0.4)), -0.1)), glow=0.6 * ramp(lt, 0.3, 0.6))
def b_end(c, lt, d, t): end_cross(c, lt, d, t)

# ===== V3 establo =====
def barn(c, x):
    c.set_source_rgb(0.55, 0.25, 0.20); c.move_to(x - 260, GY); c.line_to(x - 260, GY - 230); c.line_to(x, GY - 360); c.line_to(x + 260, GY - 230); c.line_to(x + 260, GY); c.close_path(); c.fill()
    c.set_source_rgb(0.95, 0.92, 0.85); c.set_line_width(10); c.rectangle(x - 90, GY - 200, 180, 200); c.stroke(); c.move_to(x - 90, GY - 200); c.line_to(x + 90, GY); c.move_to(x + 90, GY - 200); c.line_to(x - 90, GY); c.stroke()
def c_hook(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night'); barn(c, CX); redx(c, CX, 600, 200, ramp(lt, 0.8, 0.6))
def c_lucas(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night')
    c.set_source_rgb(0.80, 0.68, 0.48); c.rectangle(CX - 260, GY - 330, 520, 330); c.fill()
    c.set_source_rgb(0.30, 0.20, 0.12); c.rectangle(CX - 60, GY - 170, 120, 170); c.fill()
    tag(c, "NO HAY LUGAR", CX, 500, ramp(lt, d * 0.4, 0.3), 40)
    person(c, 760, GY + 30, 0.9, robe=JOSEPH, face=1); person(c, 640, GY + 30, 0.9, robe=MARY, female=True, beard=False, hair=(0.15, 0.10, 0.06), face=1)
def c_pesebre(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night')
    house_section(c, CX, t)
    k = ramp(lt, 0.3, 0.6)
    manger(c, 1050, GY - 10, 1.2); cow(c, 860, GY - 5, 0.9, t)
    tag(c, "pesebre = comedero", CX, 500, k, 34)
    for i in range(2): person(c, 840 + i * 220, GY - 175, 0.65, robe=BRO[i], face=1 if i == 0 else -1, kneel=0.5)
def c_says(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night'); house_section(c, CX, t)
    rays(c, 1000, GY - 80, 14, 500, 0.15, t); manger(c, 1000, GY - 10, 1.2)
    c.set_source_rgb(0.97, 0.95, 0.90); c.save(); c.translate(1000, GY - 95); c.scale(1.6, 1); c.arc(0, 0, 22, 0, 6.283); c.restore(); c.fill()
    c.set_source_rgb(*SKIN); c.arc(1030, GY - 100, 13, 0, 6.283); c.fill()
    person(c, 820, GY + 30, 0.9, robe=MARY, female=True, beard=False, hair=(0.15, 0.10, 0.06), face=1, kneel=0.6)
    person(c, 1180, GY + 30, 0.9, robe=JOSEPH, face=-1)
def c_end(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night')
    k = ramp(lt, 0.5, 1.5)
    c.set_source_rgb(0.80, 0.68, 0.48); c.rectangle(CX - 220, GY - 330, 440, 330); c.fill()
    c.set_source_rgb(1, 0.88, 0.55); c.rectangle(CX - 70, GY - 200, 140, 200); c.fill()
    c.set_source_rgb(0.35, 0.22, 0.12); c.save(); c.translate(CX - 70, GY - 200); c.scale(1 - 0.85 * k, 1); c.rectangle(0, 0, 140, 200); c.restore(); c.fill()
    rays(c, CX, GY - 100, 14, 600, 0.2 * k, t)

# ===== V4 soportar =====
def d_hook(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    n = 1 + int(min(3, lt * 1.4))
    person(c, CX, GY + 30, 1.0, robe=(0.45, 0.40, 0.35), face=1, arms=((2.8, 0.2), (-2.8, -0.2)), shake=min(1, n / 6), t=t, mood=-1)
    boxes(c, CX, GY - 195, n, t, n / 4)
def d_tent(c, lt, d, t):
    sky(c, 'day', t); land(c, 'desert')
    tag(c, "1 CORINTIOS 10:13", CX, 470, 1.0, 36)
    tag(c, "TENTACIONES", 820, 620, ramp(lt, 0.3, 0.3), 32); tag(c, "PROBLEMAS", 1110, 620, ramp(lt, 0.8, 0.3), 32)
    redx(c, 1110, 605, 80, ramp(lt, 1.3, 0.5))
def d_pablo(c, lt, d, t):
    wall_room(c, (0.80, 0.68, 0.50), columns=False)
    person(c, 880, GY + 30, 1.0, robe=(0.50, 0.30, 0.25), face=1, kneel=0.5, arms=((0.3, 0.2), (-1.0, -0.6)))
    c.set_source_rgb(0.95, 0.90, 0.75); c.rectangle(940, GY - 120, 120, 80); c.fill()
    k = ramp(lt, 0.5, d - 1)
    c.set_source_rgb(0.2, 0.2, 0.2); c.rectangle(1180, 450, 60, 350); c.fill()
    c.set_source_rgb(0.9, 0.2 + 0.5 * (1 - k), 0.2); c.rectangle(1185, 800 - 345 * min(1, k * 1.2), 50, 345 * min(1, k * 1.2)); c.fill()
    stage_text(c, str(int(100 + 60 * k)) + "%", 1210, 430, 44, (1, 0.3, 0.3))
def d_why(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    person(c, CX, GY + 30, 1.0, robe=(0.45, 0.40, 0.35), face=1, kneel=1.0, head_down=0.8, arms=((2.6, 0.4), (-2.6, -0.4)))
    boxes(c, CX, GY - 125, 5, t, 0.6)
def d_lift(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    k = ramp(lt, 0.8, 1.6)
    sky_hand(c, CX, lerp(300, 420, ramp(lt, 0, 0.8)) - 100 * k, ramp(lt, 0, 0.6), t)
    person(c, CX, GY + 30, 1.0, robe=(0.45, 0.40, 0.35), face=1, kneel=1 - k, head_down=lerp(0.8, -0.5, k), glow=0.6 * k)
    boxes(c, CX, GY - 125 - 330 * k, 5, t, 0)
def d_end(c, lt, d, t): end_cross(c, lt, d, t)

# ===== V5 prodigo =====
OLD = (0.42, 0.30, 0.22); SON = (0.55, 0.45, 0.30)
def homestead(c, t):
    sky(c, 'dusk', t); land(c, 'green')
    c.set_source_rgb(0.82, 0.70, 0.50); c.rectangle(1150, GY - 260, 260, 260); c.fill()
    c.set_source_rgb(0.60, 0.40, 0.25); c.move_to(1130, GY - 260); c.line_to(1280, GY - 360); c.line_to(1430, GY - 260); c.close_path(); c.fill()
    c.set_source_rgba(0.85, 0.75, 0.50, 0.9); c.move_to(0, GY + 40); c.line_to(1150, GY + 10); c.line_to(1150, GY + 40); c.line_to(0, GY + 80); c.close_path(); c.fill()
def e_hook(c, lt, d, t):
    homestead(c, t)
    person(c, 1150, GY + 30, 1.0, robe=OLD, hair=GRAY, beard=GRAY, face=-1, arms=((0.3, 0.2), (-2.0, -1.6)))
    person(c, 700, GY + 40, 0.6, robe=SON, face=1, step=t * 5, head_down=0.6)
    stage_text(c, "?", 930, 520, 120, (1, 0.9, 0.4), ramp(lt, 0.8, 0.3))
def e_padre(c, lt, d, t):
    homestead(c, t)
    person(c, CX + 60, GY + 30, 1.15, robe=OLD, hair=GRAY, beard=GRAY, face=-1, arms=((0.3, 0.2), (-2.0, -1.6)), glow=0.3)
def e_hijo(c, lt, d, t):
    p = lt / max(1, d)
    if p < 0.4:
        homestead(c, t); person(c, lerp(1050, 650, p / 0.4), GY + 40, 0.9, robe=SON, face=-1, step=t * 6, arms=((0.3, 0.2), (-1.2, -0.3)))
        coins(c, lerp(1100, 700, p / 0.4), GY - 80, 6, t)
    elif p < 0.7:
        sky(c, 'famine', t); land(c, 'dry')
        person(c, 900, GY + 30, 0.9, robe=(0.45, 0.40, 0.32), face=1, kneel=1, head_down=1)
        pig(c, 1080, GY + 30, 0.8, t); pig(c, 1220, GY + 40, 0.7, t + 1)
    else:
        sky(c, 'dusk', t); land(c, 'desert')
        person(c, lerp(700, 1000, (p - 0.7) / 0.3), GY + 30, 0.9, robe=(0.45, 0.40, 0.32), face=1, step=t * 5, head_down=0.8)
def e_run(c, lt, d, t):
    homestead(c, t)
    k = ramp(lt, 0.4, d)
    person(c, 700, GY + 40, 0.8, robe=(0.45, 0.40, 0.32), face=1, head_down=0.7)
    x = lerp(1150, 860, k)
    person(c, x, GY + 30, 1.0, robe=OLD, hair=GRAY, beard=GRAY, face=-1, step=t * 14, arms=((1.2, 0.6), (-1.2, -0.6)))
    c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(5)
    for i in range(4): c.move_to(x + 70, GY - 60 - i * 40); c.line_to(x + 170, GY - 60 - i * 40); c.stroke()
def e_shame(c, lt, d, t):
    homestead(c, t)
    for i, x in enumerate((700, 1250)): person(c, x, GY + 30, 0.85, robe=BRO[i + 2], face=1 if x < 960 else -1, mood=-1, arms=((0.3, 0.2), (-1.6, -2.2)))
    x = lerp(1050, 880, ramp(lt, 0, d))
    person(c, x, GY + 30, 1.0, robe=OLD, hair=GRAY, beard=GRAY, face=-1, step=t * 14, arms=((1.2, 0.6), (-1.2, -0.6)))
    tag(c, "\u00a1VERG\u00dcENZA!", CX, 480, ramp(lt, 0.8, 0.3), 36)
def e_hug(c, lt, d, t):
    homestead(c, t)
    k = ramp(lt, 0.2, 0.8)
    rays(c, CX, GY - 150, 16, 900, 0.18 * k, t)
    person(c, lerp(880, 930, k), GY + 30, 0.9, robe=(0.45, 0.40, 0.32), face=1, kneel=0.4)
    person(c, lerp(1060, 1000, k), GY + 30, 1.0, robe=OLD, hair=GRAY, beard=GRAY, face=-1, arms=((1.4 * k, 0.9 * k), (-1.4 * k, -0.9 * k)), tears=1.0, t=t)
def e_end(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, CX, 560, 70); rays(c, CX, 560, 18, 1200, 0.22, t); land(c, 'green')
    person(c, CX, GY + 30, 1.15, robe=OLD, hair=GRAY, beard=GRAY, face=-1, step=t * 12, arms=((1.6, 0.2), (-1.6, -0.2)), glow=0.5)

# ===== V6 dinero =====
def f_hook(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert'); coins(c, CX + 30, GY - 40, 35, t); redx(c, CX, 630, 170, ramp(lt, 0.7, 0.6))
def f_incomp(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    c.set_source_rgb(0.95, 0.90, 0.78); c.rectangle(CX - 320, 460, 640, 260); c.fill()
    stage_text(c, "\u00ab_____ el dinero es la", CX, 560, 44, (0.25, 0.18, 0.10)); stage_text(c, "ra\u00edz de todos los males\u00bb", CX, 625, 44, (0.25, 0.18, 0.10))
    stage_text(c, "?", CX - 230, 560, 60, (0.9, 0.2, 0.2), ramp(lt, 0.8, 0.3))
def f_inside(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    person(c, CX, GY + 30, 1.2, robe=(0.40, 0.40, 0.45), face=1)
    k = ramp(lt, 0.8, 0.6); heart(c, CX - 5, GY - 150, 34, a=k); coins(c, CX + 85, GY - 135, 1, t, k)
def f_ref(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    c.set_source_rgb(0.95, 0.90, 0.78); c.rectangle(CX - 320, 460, 640, 260); c.fill()
    stage_text(c, "\u00abel dinero es la", CX + 95, 560, 44, (0.25, 0.18, 0.10)); stage_text(c, "ra\u00edz de todos los males\u00bb", CX, 625, 44, (0.25, 0.18, 0.10))
    k = ramp(lt, 0.4, 0.5)
    tag(c, "EL AMOR DEL", lerp(CX - 600, CX - 200, k), 560, k, 30)
def f_verse(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    heart(c, CX, 620, 120 + 6 * math.sin(t * 4)); coins(c, CX + 90, 610, 14, t)
def f_pocket(c, lt, d, t):
    sky(c, 'dawn', t); land(c, 'desert')
    k = ramp(lt, 1.2, 1.0)
    heart(c, CX, 620, 120)
    if k < 1: coins(c, CX + 90, 610, 14, t, 1 - k)
    rays(c, CX, 600, 16, 700, 0.2 * k, t)
    c.set_source_rgba(1, 0.95, 0.8, k); c.rectangle(CX - 8, 540, 16, 120); c.fill(); c.rectangle(CX - 45, 575, 90, 14); c.fill()
def f_end(c, lt, d, t): end_cross(c, lt, d, t)

# ===== V7 lloró =====
MAR = (0.45, 0.30, 0.50)
def village(c, t):
    sky(c, 'dusk', t); land(c, 'desert')
    for x, h in ((640, 220), (1330, 260)):
        c.set_source_rgb(0.84, 0.72, 0.52); c.rectangle(x - 110, GY - h, 220, h); c.fill()
        c.set_source_rgb(0.35, 0.25, 0.15); c.rectangle(x - 25, GY - 100, 50, 100); c.fill()
def g_hook(c, lt, d, t):
    village(c, t); tomb(c, 1180)
    jesus(c, 880, s=1.15, face=1, tears=1.0, t=t, head_down=0.3)
def g_bet(c, lt, d, t):
    village(c, t)
    person(c, 1100, GY + 30, 0.95, robe=MAR, female=True, beard=False, hair=(0.15, 0.10, 0.06), kneel=0.8, head_down=0.9, tears=1.0, t=t, face=-1, arms=((-0.8, -1.6), (-0.9, -1.4)))
    jesus(c, W(650, 860, lt, 0, d - 0.5), face=1, step=t * 6 if lt < d - 0.5 else 0)
def g_tomb(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert'); tomb(c, CX, 0, 0.35 + 0.2 * math.sin(t * 2))
    tag(c, "EN MINUTOS\u2026", CX, 480, ramp(lt, 0.4, 0.3), 36)
def g_cry(c, lt, d, t):
    village(c, t); tomb(c, 1260)
    person(c, 1030, GY + 30, 0.95, robe=MAR, female=True, beard=False, hair=(0.15, 0.10, 0.06), kneel=0.8, head_down=0.9, tears=1.0, t=t, face=-1, arms=((-0.8, -1.6), (-0.9, -1.4)))
    jesus(c, 880, face=1, tears=ramp(lt, 0.8, 0.4), t=t, head_down=0.6, arms=((0.3, 0.2), (-0.9, -0.3)))
def g_short(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    c.set_source_rgb(0.95, 0.90, 0.78); c.rectangle(CX - 260, 460, 520, 280); c.fill()
    stage_text(c, "JUAN 11:35", CX, 560, 60, (0.45, 0.25, 0.10)); stage_text(c, "2 palabras", CX, 660, 50, (0.6, 0.2, 0.2), ramp(lt, d * 0.5, 0.3))
def g_verse(c, lt, d, t):
    village(c, t)
    c.save(); c.translate(CX, GY + 250); c.scale(1.5, 1.5); c.translate(-CX, -(GY + 250))
    jesus(c, CX, GY + 250, s=1.4, face=1, tears=1.0, t=t, head_down=0.5)
    c.restore()
def g_end(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, CX, 560, 60); rays(c, CX, 560, 16, 1000, 0.18, t); land(c, 'desert')
    person(c, 1040, GY + 30, 0.95, robe=MAR, female=True, beard=False, hair=(0.15, 0.10, 0.06), kneel=0.6, head_down=0.3, face=-1)
    jesus(c, 880, face=1, arms=((0.3, 0.2), (-1.2, -0.4)), glow=0.5, tears=0.6, t=t)

# ===== V8 Sanson =====
SAM = (0.55, 0.32, 0.18)
def sam(c, x, y=None, hair=1.0, glow=0.0, **kw):
    y = GY + 30 if y is None else y; s = 1.2
    hy = y - (170 - 60 * kw.get('kneel', 0) + 28) * s
    p = person(c, x, y, s, robe=SAM, hair=(0.15, 0.10, 0.06), beard=(0.15, 0.10, 0.06), glow=glow, **kw)
    if hair > 0.05:
        hx, hy = p['head']; c.set_source_rgb(0.15, 0.10, 0.06)
        for dx in (-38, -30, 30, 38): c.rectangle(hx + dx - 5, hy - 10, 10, 140 * hair); c.fill()
    return p
def gate(c, x, y, s=1.0):
    c.set_source_rgb(0.45, 0.32, 0.18); c.rectangle(x - 110 * s, y - 160 * s, 220 * s, 160 * s); c.fill()
    c.set_source_rgb(0.25, 0.25, 0.28); c.set_line_width(8)
    for k in range(1, 4): c.move_to(x - 110 * s, y - 40 * k * s); c.line_to(x + 110 * s, y - 40 * k * s); c.stroke()
def h_hook(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    sam(c, CX, glow=0.3, arms=((2.8, 0.2), (-2.8, -0.2)))
    gate(c, CX, GY - 230, 1.2)
def h_hair(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    sam(c, CX, glow=0.5 * ramp(lt, d * 0.5, 0.4))
    tag(c, "PROMESA", 780, 560, ramp(lt, 0.3, 0.3)); tag(c, "FUERZA = DIOS", 1140, 560, ramp(lt, d * 0.55, 0.3))
def h_wake(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night')
    sam(c, CX, hair=0.05, arms=((lerp(0.3, 2.8, ramp(lt, 1.0, 0.4)), 0.2), (lerp(-0.3, -2.8, ramp(lt, 1.0, 0.4)), -0.2)), shake=ramp(lt, 1.5, 0.3), t=t, mood=-1)
    gate(c, CX, GY + 20, 1.2)
def h_ref(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night')
    sam(c, CX, hair=0.05, kneel=0.6, head_down=0.6)
    k = ramp(lt, 0.2, d)
    c.set_source_rgba(1, 0.95, 0.75, 0.5 * (1 - k)); c.arc(CX, GY - 200 - 300 * k, 60, 0, 6.283); c.fill()
def h_verse(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night')
    sam(c, CX, hair=0.05, kneel=1.0, head_down=1.0, arms=((-0.8, -1.6), (-0.9, -1.4)))
    c.set_source_rgba(0, 0, 0.05, 0.3); c.rectangle(0, 0, SW, SH); c.fill()
def h_grow(c, lt, d, t):
    k = ramp(lt, 0.3, d * 0.6); l2 = ramp(lt, d * 0.6, 1.0)
    sky(c, 'night', t); land(c, 'night')
    rays(c, CX, 300, 16, 900, 0.2 * l2, t)
    sam(c, CX, hair=0.05 + 0.95 * k, kneel=1.0, head_down=lerp(1.0, -0.8, l2), arms=((lerp(-0.8, 2.6, l2), 0.2), (lerp(-0.9, -2.6, l2), -0.2)), glow=0.6 * l2)
def h_end(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, CX, 520, 60); rays(c, CX, 520, 18, 1200, 0.22, t); land(c, 'desert')
    sam(c, CX, glow=0.6, head_down=-0.5)

V = [
 dict(id='v1', out='1 Adan y Eva NO comieron una manzana.mp4', audio='v1.mp3', title=("Adán y Eva NO comieron una", "MANZANA"),
      stickers=[("¿entonces qué fruta era?", 1, 2), ("el problema NO era la fruta", 3, 3)], verse_label="Génesis 3:6",
      segs=[("Adán y Eva no comieron una manzana.", 'a_hook'), ("La Biblia nunca dice qué fruta era. Solo dice: «tomó de su fruto, y comió».", 'a_fruit'),
            ("La manzana apareció siglos después, en pinturas y leyendas.", 'a_paint'), ("Pero el problema nunca fue la fruta. Fue desconfiar de Dios, y creer que podían vivir sin él.", 'a_problem'),
            ("Génesis, capítulo tres, versículo seis.", 'a_ref'), ("«Y tomó de su fruto, y comió; y dio también a su marido, el cual comió así como ella».", 'a_verse'),
            ("Lo que Adán perdió en un árbol… Jesús lo recuperó en otro: la cruz.", 'a_end')],
      scenes=dict(a_hook=a_hook, a_fruit=a_fruit, a_paint=a_paint, a_problem=a_problem, a_ref=a_verse, a_verse=a_verse, a_end=a_end), verse_scene='a_verse'),
 dict(id='v2', out='2 Ayudate que yo te ayudare NO esta en la Biblia.mp4', audio='v2.mp3', title=("«Ayúdate que yo te ayudaré»", "NO ESTÁ EN LA BIBLIA"),
      stickers=[("¿entonces de dónde salió?", 1, 1), ("la Biblia dice lo CONTRARIO", 2, 3)], verse_label="Romanos 5:6",
      segs=[("«Ayúdate, que yo te ayudaré»… no está en la Biblia.", 'b_hook'), ("Es un refrán popular, de esos que repetimos sin saber de dónde vienen.", 'b_refran'),
            ("Y lo más fuerte: la Biblia dice exactamente lo contrario.", 'b_contra'), ("Dios no ayuda al que se las arregla solo. Ayuda al que ya no puede más.", 'b_weak'),
            ("Romanos, capítulo cinco, versículo seis.", 'b_ref'), ("«Porque Cristo, cuando aún éramos flacos, a su tiempo murió por los impíos».", 'b_verse'),
            ("No tenés que llegar fuerte a Dios. Solo tenés que llegar.", 'b_end')],
      scenes=dict(b_hook=b_hook, b_refran=b_refran, b_contra=b_contra, b_weak=b_weak, b_ref=b_lift, b_verse=b_lift, b_end=b_end), verse_scene='b_verse'),
 dict(id='v3', out='3 Jesus NO nacio en un establo.mp4', audio='v3.mp3', title=("Jesús NO nació en un", "ESTABLO"),
      stickers=[("¿entonces dónde nació?", 1, 2), ("¿hay lugar para Él?", 6, 6)], verse_label="Lucas 2:7",
      segs=[("Jesús no nació en un establo. Al menos, la Biblia nunca lo dice.", 'c_hook'), ("Lucas solo cuenta que lo acostaron en un pesebre, porque no había lugar para ellos en el mesón.", 'c_lucas'),
            ("Un pesebre es un comedero de animales. En esa época, muchas casas tenían a los animales adentro, en la parte de abajo.", 'c_pesebre'), ("Lo que la Biblia sí deja claro es esto:", 'c_says'),
            ("Lucas, capítulo dos, versículo siete.", 'c_ref'), ("«Y acostole en un pesebre, porque no había lugar para ellos en el mesón».", 'c_verse'),
            ("No había lugar para él. ¿Hay lugar para él en tu vida esta Navidad?", 'c_end')],
      scenes=dict(c_hook=c_hook, c_lucas=c_lucas, c_pesebre=c_pesebre, c_says=c_says, c_ref=c_says, c_verse=c_says, c_end=c_end), verse_scene='c_verse'),
 dict(id='v4', out='4 Dios SI te puede dar mas de lo que podes soportar.mp4', audio='v4.mp3', title=("Dios SÍ te puede dar más de lo que", "PODÉS SOPORTAR"),
      stickers=[("¿y 1 Corintios 10:13?", 1, 1), ("Pablo lo vivió", 2, 3)], verse_label="2 Corintios 1:9",
      segs=[("¿Dios no te da más de lo que podés soportar? La Biblia no dice eso.", 'd_hook'), ("Ese versículo habla de tentaciones, no de problemas.", 'd_tent'),
            ("El apóstol Pablo escribió que fue cargado más allá de sus fuerzas, al punto de perder la esperanza de vivir.", 'd_pablo'), ("¿Y sabés por qué? Él mismo lo explica:", 'd_why'),
            ("Segunda de Corintios, capítulo uno, versículo nueve.", 'd_ref'), ("«Para que no confiemos en nosotros mismos, sino en Dios que levanta los muertos».", 'd_verse'),
            ("A veces la carga es demasiado para vos. Nunca es demasiado para Él.", 'd_end')],
      scenes=dict(d_hook=d_hook, d_tent=d_tent, d_pablo=d_pablo, d_why=d_why, d_ref=d_lift, d_verse=d_lift, d_end=d_end), verse_scene='d_verse'),
 dict(id='v5', out='5 El hijo prodigo NO es sobre el hijo.mp4', audio='v5.mp3', title=("El hijo pródigo NO es sobre el", "HIJO"),
      stickers=[("¿entonces sobre quién?", 1, 2), ("el padre CORRIÓ", 3, 4)], verse_label="Lucas 15:20",
      segs=[("La parábola del hijo pródigo… no es sobre el hijo.", 'e_hook'), ("Es sobre el padre.", 'e_padre'),
            ("El hijo pidió su herencia, se fue, y lo malgastó todo. Volvió con hambre, ensayando una excusa.", 'e_hijo'), ("Pero el padre lo vio de lejos… y corrió.", 'e_run'),
            ("En esa cultura, un hombre mayor no corría. Era una vergüenza. Al padre no le importó.", 'e_shame'), ("Lucas, capítulo quince, versículo veinte.", 'e_ref'),
            ("«Y como aún estuviese lejos, viole su padre, y fue movido a misericordia, y corrió, y echose sobre su cuello, y besole».", 'e_verse'), ("Así corre Dios hacia vos.", 'e_end')],
      scenes=dict(e_hook=e_hook, e_padre=e_padre, e_hijo=e_hijo, e_run=e_run, e_shame=e_shame, e_ref=e_hug, e_verse=e_hug, e_end=e_end), verse_scene='e_verse'),
 dict(id='v6', out='6 El dinero NO es la raiz de todos los males.mp4', audio='v6.mp3', title=("El dinero NO es la raíz de", "TODOS LOS MALES"),
      stickers=[("la frase está INCOMPLETA", 1, 1), ("¿entonces qué es?", 2, 2)], verse_label="1 Timoteo 6:10",
      segs=[("El dinero no es la raíz de todos los males.", 'f_hook'), ("Eso es lo que muchos citan… pero la frase está incompleta.", 'f_incomp'),
            ("Pablo no habló del dinero. Habló de algo que está adentro tuyo.", 'f_inside'), ("Primera de Timoteo, capítulo seis, versículo diez.", 'f_ref'),
            ("«Porque el amor del dinero es la raíz de todos los males».", 'f_verse'), ("El problema no es lo que tenés en el bolsillo. Es lo que tenés en el corazón.", 'f_pocket'),
            ("¿Quién ocupa el primer lugar en el tuyo?", 'f_end')],
      scenes=dict(f_hook=f_hook, f_incomp=f_incomp, f_inside=f_inside, f_ref=f_ref, f_verse=f_verse, f_pocket=f_pocket, f_end=f_end), verse_scene='f_verse'),
 dict(id='v7', out='7 Jesus sabia que lo iba a resucitar y lloro igual.mp4', audio='v7.mp3', title=("Jesús sabía que lo iba a resucitar…", "Y LLORÓ IGUAL"),
      stickers=[("¿por qué lloró?", 1, 2), ("el versículo MÁS CORTO", 4, 4)], verse_label="Juan 11:35",
      segs=[("Jesús sabía que iba a resucitar a Lázaro. Y aun así, lloró.", 'g_hook'), ("Llegó a Betania, y encontró a María llorando la muerte de su hermano.", 'g_bet'),
            ("En minutos, Lázaro iba a salir caminando de la tumba. Jesús lo sabía.", 'g_tomb'), ("Pero antes de arreglar el problema… se detuvo a llorar con ella.", 'g_cry'),
            ("Es el versículo más corto de toda la Biblia. Juan, capítulo once, versículo treinta y cinco:", 'g_short'), ("«Y lloró Jesús».", 'g_verse'),
            ("Tu dolor no le es indiferente. Antes de solucionarlo, Él llora con vos.", 'g_end')],
      scenes=dict(g_hook=g_hook, g_bet=g_bet, g_tomb=g_tomb, g_cry=g_cry, g_short=g_short, g_verse=g_verse, g_end=g_end), verse_scene='g_verse'),
 dict(id='v8', out='8 Sanson NO perdio su fuerza por el pelo.mp4', audio='v8.mp3', title=("Sansón NO perdió su fuerza por el", "PELO"),
      stickers=[("¿entonces por qué?", 1, 1), ("la fuerza NUNCA fue suya", 2, 2)], verse_label="Jueces 16:20",
      segs=[("Sansón no perdió su fuerza por cortarse el pelo.", 'h_hook'), ("El pelo era la señal de su promesa a Dios. Pero la fuerza… nunca fue suya.", 'h_hair'),
            ("Cuando Sansón despertó, pensó que iba a ser como siempre. Y la Biblia dice algo tremendo:", 'h_wake'), ("Jueces, capítulo dieciséis, versículo veinte.", 'h_ref'),
            ("«No sabiendo que Jehová ya se había de él apartado».", 'h_verse'), ("Sin embargo, el pelo volvió a crecer… y en su peor momento, Sansón volvió a clamar a Dios. Y Dios lo escuchó.", 'h_grow'),
            ("Tu fuerza no está en lo que tenés. Está en Quien te sostiene.", 'h_end')],
      scenes=dict(h_hook=h_hook, h_hair=h_hair, h_wake=h_wake, h_ref=h_ref, h_verse=h_verse, h_grow=h_grow, h_end=h_end), verse_scene='h_verse'),
]
for v in V: v['tl'] = f"/home/claude/jose/{v['id']}_t.json"

if __name__ == '__main__':
    import prep_short as P
    which = sys.argv[1]; mode = sys.argv[2]
    v = [x for x in V if x['id'] == which][0]
    if mode == 'prep':
        P.prep('/home/claude/jose/' + v['audio'], v['segs'], v['tl'], f"/home/claude/jose/{v['id']}_fast.mp3", SP=1.06, PAUSE=0.32)
    elif mode == 'test':
        T = json.load(open(v['tl'])); ts = [round((s['s'] + s['e']) / 2 + 0.3, 2) for s in T['segs']]
        test(v, ts)
    else:
        render(v)
