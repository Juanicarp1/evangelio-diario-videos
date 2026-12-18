from lib import *

CX = 960
def walkx(t, x0, x1, t0, d): return lerp(x0, x1, ease((t - t0) / d))

# each scene: f(c, lt, d, t)   lt=local time, d=segment duration, t=global time
def hook_sold(c, lt, d, t):
    sky(c, 'dusk', t); sun(c, 1500, 640, 70); land(c, 'desert')
    camel(c, walkx(lt, 1400, 1550, 0, d + 1), GY, 1.0, t)
    k = ramp(lt, 0.2, 1.5)
    tr = person(c, lerp(1180, 1300, k), GY, 1.0, robe=(0.25, 0.30, 0.55), hair=(0.1, 0.08, 0.05), face=1, step=t * 6, arms=((0.3, 0.2), (-1.2, -0.3)))
    jp = jose(c, lerp(980, 1120, k), GY, 1.0, 'plain', bound=True, face=1, step=t * 6, head_down=0.6)
    c.set_source_rgb(0.55, 0.40, 0.20); c.set_line_width(5); c.move_to(*tr['hr']); c.line_to(jp['head'][0] - 10, jp['head'][1] + 90); c.stroke()
    brothers(c, 760, GY, 3, 0.95, 110, face=1, t=t, mood=-1, arms=lambda i: ((0.3, 0.2), (-1.0, -0.8)) if i == 0 else ((0.3, 0.2), (-0.3, -0.2)))
    for i in range(5): coin(c, 790 + 14 * math.sin(t * 3 + i), GY - 175 - i * 6 - 6 * math.sin(t * 4 + i), 10)

def hook_bow(c, lt, d, t):
    wall_room(c, (0.88, 0.76, 0.52)); dais(c, 1250)
    jose(c, 1250, GY - 70, 1.15, 'gov', face=-1, arms=((0.2, 0.15), (-0.2, -0.15)), glow=0.3)
    brothers(c, 980, GY, 5, 0.95, 120, face=1, t=t, kneel=lambda i: ramp(lt, 0.2 + 0.15 * i, 0.6), bow=lambda i: 0.7 * ramp(lt, 0.5 + 0.15 * i, 0.8))

def title(c, lt, d, t):
    sky(c, 'dusk', t); sun(c, 960, 620, 90); pyramids(c, 1300, (0.55, 0.38, 0.30), (0.40, 0.26, 0.22))
    land(c, 'desert')
    for i in range(3): camel(c, ((t * 60 + i * 260) % 2300) - 300, GY + 10, 0.6, t + i)

def field_bg(c, t, kind='day'):
    sky(c, kind, t)
    if kind == 'day': sun(c, 1650, 180, 55)
    land(c, 'green')
    for i, (x, y) in enumerate(((300, GY + 60), (420, GY + 90), (1600, GY + 70), (1720, GY + 110), (180, GY + 150))):
        sheep(c, x + 10 * math.sin(t * 0.5 + i), y, 0.8, t + i)

def brothers_glare(c, lt, d, t, angry=False):
    field_bg(c, t)
    jose(c, 720, GY + 20, 1.0, 'plain', face=1, arms=((0.3, 0.2), (-0.3, -0.2)))
    brothers(c, 1150, GY + 20, 4, 0.95, -115, face=-1, t=t, mood=-1, arms=lambda i: ((-0.6, -1.7), (0.6, 1.7)))

def coat(c, lt, d, t):
    field_bg(c, t)
    k = ramp(lt, 1.2, 1.2)
    person(c, 760, GY + 20, 1.0, robe=JACOB, hair=GRAY, beard=GRAY, face=1, arms=((0.3, 0.2), (lerp(-0.3, -1.3, ramp(lt, 0.3, 0.6)), -0.4)))
    c.set_source_rgb(0.45, 0.30, 0.15); c.set_line_width(9); c.move_to(700, GY - 200); c.line_to(690, GY + 20); c.stroke()
    if k < 1: jose(c, 1000, GY + 20, 1.0, 'plain', face=-1)
    c.push_group(); jose(c, 1000, GY + 20, 1.0, 'coat', face=-1, arms=((0.3, 0.2), (-0.3, -0.2)) if k < 1 else ((1.2, 0.4), (-0.3, -0.2)))
    c.pop_group_to_source(); c.paint_with_alpha(k)
    for i in range(10):
        ph = (t * 0.7 + i * 0.1) % 1
        star(c, 1000 + 120 * math.cos(i * 1.3) * ph, GY - 120 - 160 * ph, 9, k * (1 - ph))
    brothers(c, 1450, GY + 20, 3, 0.9, -100, face=-1, t=t, mood=-1, arms=lambda i: ((-0.6, -1.7), (0.6, 1.7)))

def dream_sheaves(c, lt, d, t):
    sky(c, 'dream', t); hills(c, (0.20, 0.14, 0.32), GY, 30); ground(c, (0.25, 0.18, 0.35), (0.10, 0.07, 0.15))
    rise = ramp(lt, 0.3, 1.0); bw = ramp(lt, 1.8, 1.5)
    sheaf(c, CX, GY + 30, 1.4 + 0.2 * rise, 0, (1.0, 0.85, 0.35))
    rays(c, CX, GY - 100, 14, 500, 0.12 * rise, t)
    for i in range(11):
        side = -1 if i < 6 else 1; j = i if i < 6 else i - 6
        x = CX + side * (190 + j * 110); ang = side * -0.0 + (-side) * 0.9 * bw
        sheaf(c, x, GY + 40 + (j % 2) * 30, 1.0, -side * 0.75 * bw * -1 * -1, (0.85, 0.68, 0.28))

def dream_stars(c, lt, d, t):
    sky(c, 'dream', t)
    k = ramp(lt, 0.8, 1.6)
    jx, jy = CX, 640
    rg = cairo.RadialGradient(jx, jy, 0, jx, jy, 220); rg.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.5); rg.add_color_stop_rgba(1, 1, 0.95, 0.7, 0)
    c.set_source(rg); c.arc(jx, jy, 220, 0, 6.283); c.fill()
    jose(c, jx, 800, 0.9, 'coat', face=1)
    sun(c, lerp(560, 760, k), lerp(200, 430, k), 55, glow=0.6)
    moon_shape(c, lerp(1360, 1160, k), lerp(200, 430, k), 40)
    for i in range(11):
        ang = math.pi + (i + 0.5) * math.pi / 11
        r0, r1 = 760, 420
        r = lerp(r0, r1, k)
        star(c, jx + r * math.cos(ang) * 1.1, 760 + r * math.sin(ang) * 0.85, 22 + 3 * math.sin(t * 3 + i))

def brothers_glare2(c, lt, d, t):
    field_bg(c, t)
    jose(c, 700, GY + 20, 1.0, 'coat', face=1, arms=((lerp(0.3, 1.6, ramp(lt, 0.2)), 0.2), (lerp(-0.3, -1.6, ramp(lt, 0.2)), -0.2)))
    turn = ramp(lt, 1.6, 0.4)
    brothers(c, 1150, GY + 20, 4, 0.95, -115, face=-1 if turn < 0.5 else 1, t=t, mood=-1, shake=0.4 * (1 - turn), arms=lambda i: ((-0.6, -1.7), (0.6, 1.7)))
    c.set_source_rgba(0.6, 0.05, 0.05, 0.18 * ramp(lt, 0.5, 1.0)); c.rectangle(0, 0, SW, SH); c.fill()

def walk_field(c, lt, d, t):
    sky(c, 'day', t); sun(c, 300, 200, 55)
    c.save(); c.translate(-(lt * 40) % 600, 0); hills(c, (0.45, 0.55, 0.38), GY - 60, 60, 1.3, 1.0); c.restore()
    hills(c, (0.40, 0.58, 0.30), GY, 30, 1.0, 2.0 + lt * 0.08); ground(c, (0.42, 0.60, 0.30), (0.22, 0.32, 0.16))
    c.set_source_rgba(0.85, 0.75, 0.50, 0.8); c.rectangle(0, GY + 30, SW, 40); c.fill()
    jose(c, lerp(1400, 650, lt / max(d, 1)), GY + 50, 1.0, 'coat', face=-1, step=t * 7)
    for i in range(4): sheep(c, 260 + i * 70, GY - 20, 0.45, t + i)

def plot(c, lt, d, t):
    field_bg(c, t)
    jose(c, 470, GY - 40, 0.45, 'coat', face=1, step=t * 7)
    brothers(c, 1400, GY + 40, 5, 1.0, -110, face=-1, t=t, mood=-1,
             arms=lambda i: ((-1.4, -0.1), (0.3, 0.2)) if i == 2 else (((-0.6, -1.7), (0.6, 1.7)) if i % 2 else ((0.3, 0.2), (-0.3, -0.2))))

def pit(c, lt, d, t):
    sky(c, 'day', t); sun(c, 1650, 180, 55); land(c, 'green')
    fall = ramp(lt, 2.6, 0.7)
    k_off = ramp(lt, 1.0, 0.8)
    jx = lerp(CX - 230, CX, ramp(lt, 2.1, 0.5))
    jy = lerp(GY + 20, GY + 300, fall)
    # back rim of the well
    c.set_source_rgb(0.08, 0.06, 0.04); c.save(); c.translate(CX, GY - 110); c.scale(1, 0.28); c.arc(0, 0, 150, 0, 6.283); c.restore(); c.fill()
    c.save(); c.rectangle(0, 0, SW, GY - 110 if fall > 0.05 else SH); c.clip()
    if k_off < 1:
        c.push_group(); jose(c, jx, jy, 1.0, 'coat', face=1); c.pop_group_to_source(); c.paint_with_alpha(1 - k_off)
    c.push_group(); jose(c, jx, jy, 1.0, 'plain', face=1, arms=((lerp(0.3, 2.8, fall), 0.1), (lerp(-0.3, -2.8, fall), -0.1))); c.pop_group_to_source(); c.paint_with_alpha(k_off)
    c.restore()
    # stone wall of the well (front)
    c.set_source_rgb(0.55, 0.50, 0.45); c.rectangle(CX - 150, GY - 110, 300, 130); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for r in range(3):
        y = GY - 110 + r * 43; c.move_to(CX - 150, y); c.line_to(CX + 150, y); c.stroke()
        for x in range(-150 + (r % 2) * 40, 150, 80): c.move_to(CX + x, y); c.line_to(CX + x, y + 43); c.stroke()
    if fall > 0.8:
        for k, dx in enumerate((-40, 40)):
            c.set_source_rgb(*SKIN); c.arc(CX + dx, GY - 118 - 6 * math.sin(t * 5 + k), 11, 0, 6.283); c.fill()
    p = person(c, 640, GY + 20, 1.0, robe=BRO[0], face=1, arms=((0.3, 0.2), (-1.2 * k_off, -0.6)))
    if k_off > 0.3:
        c.save(); c.translate(p['hr'][0] + 10, p['hr'][1] - 60); c.rotate(0.2)
        for i in range(5): c.set_source_rgb(*STRIPES[i]); c.rectangle(i * 14, 0, 14, 100); c.fill()
        c.restore()
    person(c, 1300, GY + 20, 1.0, robe=REUBEN, face=-1, arms=((0.3, 0.2), (-0.3, -0.2)), mood=1)

def caravan(c, lt, d, t):
    sky(c, 'day', t); sun(c, 1650, 180, 55); land(c, 'green')
    c.set_source_rgba(0.85, 0.75, 0.50, 0.9); c.rectangle(0, GY - 25, SW, 26); c.fill()
    for i in range(3): camel(c, lerp(1900, 1350, ramp(lt, 0, d)) + i * 220, GY - 10, 0.55, t + i)
    person(c, 760, GY + 40, 1.05, robe=JUDAH, face=1, arms=((0.3, 0.2), (lerp(-0.3, -1.6, ramp(lt, 1.0, 0.5)), -0.1)))
    brothers(c, 560, GY + 40, 3, 0.95, 120, face=1, t=t)
    c.set_source_rgb(0.55, 0.50, 0.45); c.rectangle(1040, GY - 40, 180, 80); c.fill()

def silver(c, lt, d, t):
    sky(c, 'day', t); land(c, 'green')
    camel(c, 1500, GY + 20, 0.9, 0)
    tr = person(c, 1180, GY + 40, 1.0, robe=(0.25, 0.30, 0.55), hair=(0.1, 0.08, 0.05), face=-1, arms=((-0.3, -0.2), (1.0, 0.4)))
    p = person(c, 760, GY + 40, 1.05, robe=JUDAH, face=1, arms=((0.3, 0.2), (-1.1, -0.3)))
    n = min(20, int(lt / max(0.1, d - 0.5) * 20) + 1)
    for i in range(n):
        ph = min(1, (lt - i * (d - 0.5) / 20) / 0.4)
        x = lerp(tr['hr'][0], p['hr'][0], ph); y = lerp(tr['hr'][1], p['hr'][1] - 10 - i * 3, ph) - 80 * math.sin(math.pi * ph)
        coin(c, x + (i % 3) * 6, y, 10)
    stage_text(c, str(n), CX, 360, 160, (0.92, 0.92, 0.98))
    jose(c, 1350, GY + 40, 0.95, 'plain', bound=True, face=1, head_down=0.6)

def tent(c, x):
    c.set_source_rgb(0.55, 0.40, 0.28); c.move_to(x - 260, GY + 10); c.line_to(x, GY - 280); c.line_to(x + 260, GY + 10); c.close_path(); c.fill()
    c.set_source_rgb(0.25, 0.16, 0.10); c.move_to(x - 60, GY + 10); c.line_to(x, GY - 150); c.line_to(x + 60, GY + 10); c.close_path(); c.fill()

def bloody_coat(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'green'); tent(c, 520)
    fall = ramp(lt, 2.4, 0.8)
    person(c, 900, GY + 30, 1.05, robe=JACOB, hair=GRAY, beard=GRAY, face=1, kneel=fall, head_down=fall, arms=((0.3, 0.2), (lerp(-1.0, -0.4, fall), -0.6)), tears=fall, t=t)
    p = person(c, 1200, GY + 30, 1.0, robe=BRO[3], face=-1, arms=((1.1, 0.3), (-0.3, -0.2)), head_down=0.5)
    c.save(); c.translate(p['hl'][0] - 70, p['hl'][1] - 40)
    for i in range(5): c.set_source_rgb(*STRIPES[i]); c.rectangle(i * 14, 0, 14, 110); c.fill()
    c.set_source_rgba(0.55, 0.0, 0.0, 0.85)
    for (x, y, r) in ((20, 30, 14), (45, 60, 18), (30, 85, 10), (55, 20, 8)): c.arc(x, y, r, 0, 6.283); c.fill()
    c.restore()

def jacob_weeps(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night'); tent(c, 1350)
    moon_shape(c, 1500, 200, 45)
    person(c, CX, GY + 30, 1.15, robe=JACOB, hair=GRAY, beard=GRAY, face=1, kneel=1.0, head_down=1.0, arms=((-0.8, -1.6), (-0.9, -1.4)), tears=1.0, t=t)
    c.save(); c.translate(CX - 40, GY - 20)
    for i in range(5): c.set_source_rgb(*(v * 0.7 for v in STRIPES[i])); c.rectangle(i * 16, 0, 16, 40); c.fill()
    c.restore()

# ---------- chapter 2 ----------
def egypt_bg(c, t, kind='egypt'):
    sky(c, kind, t); sun(c, 1650, 170, 60); pyramids(c, 1350); land(c, 'desert')
    palm(c, 260, GY + 20, 1.1, t); palm(c, 1780, GY + 30, 0.9, t + 1)

def egypt_market(c, lt, d, t):
    egypt_bg(c, t)
    c.set_source_rgb(0.62, 0.48, 0.30); c.rectangle(860, GY - 40, 200, 60); c.fill()
    jose(c, 960, GY - 40, 1.0, 'plain', bound=True, face=1, head_down=0.4)
    k = ramp(lt, 1.0, 1.0)
    person(c, lerp(1500, 1260, k), GY + 30, 1.1, robe=EG_WHITE, hair=(0.08, 0.06, 0.04), beard=False, skin=SKIN_EG, headband=True, face=-1, step=t * 6 if k < 1 else 0, arms=((lerp(0.3, 1.3, ramp(lt, 2.2, 0.4)), 0.2), (-0.3, -0.2)))
    person(c, 660, GY + 30, 1.0, robe=(0.25, 0.30, 0.55), hair=(0.1, 0.08, 0.05), face=1, arms=((0.3, 0.2), (-1.2, -0.3)))

def with_god(c, lt, d, t):
    egypt_bg(c, t, 'dusk')
    k = ramp(lt, 0.5, 1.5)
    rays(c, CX, -50, 18, 1300, 0.18 * k, t, (1, 0.92, 0.7))
    beam = cairo.LinearGradient(0, 0, 0, GY); beam.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.5 * k); beam.add_color_stop_rgba(1, 1, 0.95, 0.75, 0.05)
    c.set_source(beam); c.move_to(CX - 60, 0); c.line_to(CX + 60, 0); c.line_to(CX + 220, GY + 40); c.line_to(CX - 220, GY + 40); c.close_path(); c.fill()
    jose(c, CX, GY + 30, 1.1, 'egypt', face=1, glow=0.6 * k, head_down=-0.4 * k)

def steward(c, lt, d, t):
    wall_room(c)
    jose(c, 900, GY + 30, 1.05, 'egypt', face=1, arms=((0.3, 0.2), (-1.0, -0.6)))
    c.set_source_rgb(0.96, 0.90, 0.72); c.rectangle(930, GY - 150, 50, 70); c.fill()
    person(c, 1200, GY + 30, 1.1, robe=EG_WHITE, hair=(0.08, 0.06, 0.04), beard=False, skin=SKIN_EG, headband=True, face=-1, arms=((1.0 * ramp(lt, 0.5), 0.3), (-0.3, -0.2)))
    for i in range(3):
        x = ((lt * 120 + i * 300) % 1500) + 200
        person(c, x, GY + 60, 0.7, robe=(0.85, 0.82, 0.75), beard=False, skin=SKIN_EG, face=1, step=t * 7, arms=((2.8, 0.3), (-2.8, -0.3)))
        c.set_source_rgb(0.75, 0.48, 0.30); c.save(); c.translate(x, GY - 105); c.scale(1, 1.3); c.arc(0, 0, 22, 0, 6.283); c.restore(); c.fill()
    for i in range(int(min(8, lt * 2))):
        star(c, 900 + 60 * math.cos(i), GY - 300 - i * 18, 8, 0.7)

def wife_bg(c, t):
    wall_room(c, (0.82, 0.70, 0.55))
    c.set_source_rgb(0.25, 0.55, 0.70); c.rectangle(1500, 160, 220, 300); c.fill()
    sun(c, 1610, 300, 30, glow=0.3)

def wife(c, lt, d, t):
    wife_bg(c, t)
    jose(c, 760, GY + 30, 1.05, 'egypt', face=1, arms=((0.3, 0.2), (-1.0, -0.6)), head_down=0.4)
    k = (math.sin(lt * 1.6) * 0.5 + 0.5)
    person(c, lerp(1250, 1060, ramp(lt, 0.5, d)), GY + 30, 1.0, robe=(0.25, 0.55, 0.45), hair=(0.06, 0.04, 0.04), female=True, beard=False, skin=SKIN_EG, face=-1, headband=True,
           arms=((lerp(0.3, 1.2, k), 0.2), (-0.3, -0.2)))

def refuse(c, lt, d, t):
    wife_bg(c, t)
    jose(c, 760, GY + 30, 1.05, 'egypt', face=1, arms=((0.3, 0.2), (lerp(-0.3, -1.8, ramp(lt, 0.3, 0.4)), -0.3)), mood=1)
    person(c, 1060, GY + 30, 1.0, robe=(0.25, 0.55, 0.45), hair=(0.06, 0.04, 0.04), female=True, beard=False, skin=SKIN_EG, face=-1, headband=True, arms=((1.2, 0.2), (-0.3, -0.2)))
    k = ramp(lt, 1.6, 1.0)
    rays(c, 760, 0, 10, 900, 0.10 * k, t)

def flee(c, lt, d, t):
    wife_bg(c, t)
    run = ramp(lt, 1.4, 1.4)
    jx = lerp(820, 150, run)
    jose(c, jx, GY + 30, 1.05, 'egypt', face=-1 if run > 0 else 1, step=t * 14 if 0 < run < 1 else 0, arms=((0.3, 0.2), (-0.3, -0.2)))
    p = person(c, 1060, GY + 30, 1.0, robe=(0.25, 0.55, 0.45), hair=(0.06, 0.04, 0.04), female=True, beard=False, skin=SKIN_EG, face=-1, headband=True, arms=((1.3, 0.1), (-0.3, -0.2)))
    cx_ = lerp(jx + 40, p['hl'][0] - 40, ramp(lt, 1.4, 0.3))
    c.set_source_rgb(0.92, 0.70, 0.30); c.move_to(cx_ - 40, GY - 160); c.line_to(cx_ + 40, GY - 160); c.line_to(cx_ + 50, GY - 40); c.line_to(cx_ - 50, GY - 40); c.close_path(); c.fill()

def prison(c, lt, d, t):
    prison_room(c, 0.45, t)
    jose(c, CX, GY + 40, 1.05, 'rags', face=1, kneel=ramp(lt, 1.5, 0.8), head_down=ramp(lt, 1.5, 0.8))
    bars(c, 560, 1400, ramp(lt, 0.8, 0.8))

def prison_dark(c, lt, d, t):
    prison_room(c, 0.15, t)
    jose(c, CX, GY + 40, 1.05, 'rags', face=1, kneel=1, head_down=1, arms=((-0.8, -1.6), (-0.9, -1.4)))
    bars(c, 560, 1400, 1)
    c.set_source_rgba(0, 0, 0.05, 0.35); c.rectangle(0, 0, SW, SH); c.fill()

def prison_light(c, lt, d, t):
    k = ramp(lt, 0.3, 1.5)
    prison_room(c, lerp(0.15, 1.0, k), t)
    jose(c, CX, GY + 40, 1.05, 'rags', face=1, kneel=1, head_down=lerp(1, -0.5, k), glow=0.7 * k)
    bars(c, 560, 1400, 1)

# ---------- chapter 3 ----------
def cup_baker(c, lt, d, t):
    prison_room(c, 0.6, t)
    jose(c, CX, GY + 40, 1.0, 'rags', face=1, arms=((0.3, 0.2), (-1.3 * ramp(lt, 3.0, 0.4), -0.2)))
    person(c, 640, GY + 40, 0.95, robe=(0.55, 0.20, 0.30), beard=False, skin=SKIN_EG, face=1, kneel=0.6, cup=True, arms=((0.3, 0.2), (-0.9, -0.8)))
    person(c, 1280, GY + 40, 0.95, robe=(0.85, 0.80, 0.70), beard=False, skin=SKIN_EG, face=-1, kneel=0.6, basket=True)
    a = ramp(lt, 0.6, 0.6)
    bubble(c, 560, 360, 260, 170, a)
    c.set_source_rgba(0.25, 0.55, 0.20, a); c.set_line_width(6); c.move_to(480, 360); c.curve_to(520, 300, 600, 420, 640, 340); c.stroke()
    for k in range(3):
        for j in range(3): c.set_source_rgba(0.45, 0.15, 0.45, a); c.arc(500 + k * 50 + j * 10, 360 + j * 18, 10, 0, 6.283); c.fill()
    bubble(c, 1360, 340, 260, 170, ramp(lt, 1.6, 0.6))
    for k in range(3):
        c.set_source_rgba(0.75, 0.55, 0.30, ramp(lt, 1.6, 0.6)); c.rectangle(1300, 360 - k * 30, 120, 24); c.fill()
    c.set_source_rgba(0.15, 0.15, 0.15, ramp(lt, 1.6, 0.6))
    for k in range(2):
        bx = 1290 + 60 * k + 20 * math.sin(t * 3 + k); c.move_to(bx, 280); c.line_to(bx + 15, 268); c.line_to(bx + 30, 280); c.set_line_width(4); c.stroke()

def cup_free(c, lt, d, t):
    prison_room(c, 0.6, t)
    c.set_source_rgb(1, 0.92, 0.7); c.rectangle(260, GY - 330, 180, 330); c.fill()
    rays(c, 350, GY - 160, 12, 500, 0.15, t)
    walk = ramp(lt, 0.6, 2.0)
    person(c, lerp(640, 350, walk), GY + 40, 0.95, robe=(0.55, 0.20, 0.30), beard=False, skin=SKIN_EG, face=-1, cup=True, step=t * 7 if 0 < walk < 1 else 0)
    jose(c, CX, GY + 40, 1.0, 'rags', face=-1)
    person(c, 1280, GY + 40, 0.95, robe=(0.85, 0.80, 0.70), beard=False, skin=SKIN_EG, face=-1, kneel=0.6, head_down=1)
    c.set_source_rgba(0, 0, 0, 0.35 * ramp(lt, 2.0, 1.0)); c.rectangle(1120, 0, 800, SH); c.fill()

def remember(c, lt, d, t):
    prison_room(c, 0.6, t)
    c.set_source_rgb(1, 0.92, 0.7); c.rectangle(860, GY - 330, 200, 330); c.fill()
    person(c, 1100, GY + 40, 1.0, robe=(0.55, 0.20, 0.30), beard=False, skin=SKIN_EG, face=-1, cup=True, arms=((1.0, 0.2), (-0.3, -0.2)))
    jose(c, 760, GY + 40, 1.0, 'rags', face=1, arms=((0.3, 0.2), (-1.3, -0.1)))

def forgotten(c, lt, d, t):
    wall_room(c, (0.90, 0.78, 0.50))
    person(c, 960, GY + 30, 1.05, robe=(0.55, 0.20, 0.30), beard=False, skin=SKIN_EG, face=1, cup=True, arms=((0.3, 0.2), (-1.0 - 0.3 * math.sin(t * 2), -0.6)))
    a = ramp(lt, 0.3, 0.4) * (1 - ramp(lt, 1.5, 0.4))
    bubble(c, 1120, 450, 200, 140, a)
    c.push_group(); jose(c, 1120, 500, 0.4, 'rags'); c.pop_group_to_source(); c.paint_with_alpha(a)
    # calendar: 2 years flipping
    yrs = ramp(lt, 2.0, max(0.5, d - 2.2))
    for i in range(12):
        if i / 12 < yrs: star(c, 600 + i * 60, 200, 10, 0.8)
    stage_text(c, "2 años", CX, 330, 90, (1, 0.92, 0.7), ramp(lt, 2.0, 0.5))

def cows(c, lt, d, t):
    sky(c, 'dream', t)
    c.set_source_rgb(0.20, 0.45, 0.65); c.rectangle(0, GY - 20, SW, 80); c.fill()
    c.set_source_rgb(0.28, 0.40, 0.25); c.rectangle(0, GY + 60, SW, SH); c.fill()
    fat_out = ramp(lt, 0.2, 2.5); thin = ramp(lt, d * 0.55, 1.5); eaten = ramp(lt, d * 0.55 + 1.2, 1.2)
    for i in range(7):
        x = lerp(-200, 380 + i * 170, fat_out)
        cow(c, x, GY + 40, 0.85, 1.0, t + i, 1 - eaten)
        cow(c, lerp(2200, 420 + i * 170, thin), GY + 60, 0.85, 0.1, t + i + 3, thin)

def cup_remembers(c, lt, d, t):
    wall_room(c, (0.90, 0.78, 0.50)); throne(c, 1500, GY)
    person(c, 1500, GY - 40, 1.0, robe=EG_WHITE, nemes=True, beard=False, skin=SKIN_EG, face=-1, kneel=0.6, arms=((-0.9, -1.6), (0.9, 1.6)))
    for i in range(3):
        person(c, 600 + i * 150, GY + 30, 0.95, robe=(0.85, 0.82, 0.70), beard=GRAY, hair=GRAY, skin=SKIN_EG, face=1, head_down=0.4 * math.sin(t * 5 + i), arms=((0.3, 0.2), (-0.3, -0.2)))
    k = ramp(lt, d * 0.5, 0.3)
    person(c, 1150, GY + 30, 1.0, robe=(0.55, 0.20, 0.30), beard=False, skin=SKIN_EG, face=-1, cup=True, arms=((lerp(0.3, 2.9, k), lerp(0.2, 1.4, k)), (-0.3, -0.2)))
    stage_text(c, "!", 1150, 520 - 20 * k, 160, (1, 0.85, 0.3), k)

def before_pharaoh(c, lt, d, t):
    wall_room(c, (0.90, 0.78, 0.50)); throne(c, 1450, GY)
    person(c, 1450, GY - 40, 1.0, robe=EG_WHITE, nemes=True, beard=False, skin=SKIN_EG, face=-1, kneel=0.6)
    ch = ramp(lt, 1.5, 1.5); w = ramp(lt, 3.0, d - 3.0)
    x = lerp(400, 1050, w)
    if ch < 1: jose(c, x, GY + 30, 1.05, 'rags', face=1, step=t * 6 if 0 < w < 1 else 0)
    c.push_group(); jose(c, x, GY + 30, 1.05, 'egypt', face=1, step=t * 6 if 0 < w < 1 else 0); c.pop_group_to_source(); c.paint_with_alpha(ch)
    for i in range(8):
        ph = (t + i * 0.13) % 1; star(c, x + 70 * math.cos(i * 2) * ph, GY - 100 - 120 * ph, 8, ch * (1 - ch) * 3 * (1 - ph))

def not_me(c, lt, d, t):
    wall_room(c, (0.90, 0.78, 0.50)); throne(c, 1450, GY)
    person(c, 1450, GY - 40, 1.0, robe=EG_WHITE, nemes=True, beard=False, skin=SKIN_EG, face=-1, kneel=0.6)
    k = ramp(lt, 0.8, 0.5)
    rays(c, 1050, -100, 14, 1000, 0.14 * k, t)
    jose(c, 1050, GY + 30, 1.05, 'egypt', face=1, arms=((lerp(0.3, 2.9, k), 0.0), (-0.3, -0.2)), glow=0.4 * k)

def seven_years(c, lt, d, t):
    sky(c, 'egypt', t); ground(c, (0.55, 0.62, 0.30), (0.30, 0.35, 0.15))
    c.set_source_rgb(0.80, 0.60, 0.36); c.rectangle(CX, 0, SW - CX, SH); c.fill()
    c.set_source_rgb(0.98, 0.80, 0.50); c.rectangle(CX, 0, SW - CX, GY); c.fill()
    sun(c, 1600, 180, 70, (1, 0.7, 0.3))
    k1 = ramp(lt, 0.3, 1.5); k2 = ramp(lt, d * 0.5, 1.2)
    for i in range(7):
        sheaf(c, 120 + i * 115, GY + 120, 0.9 + 0.5 * k1, 0.05 * math.sin(t * 2 + i))
    c.set_source_rgba(0.35, 0.20, 0.10, k2); c.set_line_width(4)
    for i in range(30):
        x = CX + 40 + (i * 131) % 900; y = GY + 20 + (i * 71) % 260
        c.move_to(x, y); c.line_to(x + 50, y + 15); c.line_to(x + 80, y - 10); c.stroke()
    for i in range(7):
        c.set_source_rgba(0.55, 0.40, 0.22, k2); c.set_line_width(4); x = CX + 70 + i * 120
        c.move_to(x, GY + 120); c.line_to(x + 10, GY + 40); c.line_to(x + 30, GY + 10); c.stroke()
    c.set_source_rgb(1, 1, 1); c.rectangle(CX - 3, 0, 6, SH); c.fill()
    stage_text(c, "7", 480, 300, 200, (1, 0.95, 0.7), k1); stage_text(c, "7", 1440, 300, 200, (0.5, 0.25, 0.10), k2)

def governor(c, lt, d, t):
    wall_room(c, (0.90, 0.78, 0.50)); throne(c, 1450, GY)
    k = ramp(lt, 0.4, 0.8)
    ph = person(c, lerp(1450, 1250, k), GY + 30, 1.0, robe=EG_WHITE, nemes=True, beard=False, skin=SKIN_EG, face=-1, step=t * 6 if 0 < k < 1 else 0, arms=((lerp(0.3, 1.3, ramp(lt, 1.2, 0.5)), 0.2), (-0.3, -0.2)))
    col = ramp(lt, 2.4, 0.8)
    jose(c, 1000, GY + 30, 1.1, 'egypt', face=1, glow=0.4 * col)
    c.push_group(); jose(c, 1000, GY + 30, 1.1, 'gov', face=1); c.pop_group_to_source(); c.paint_with_alpha(col)
    ring = ramp(lt, 1.2, 0.5)
    if ring > 0: star(c, 1060, GY - 110, 14 + 4 * math.sin(t * 6), ring)
    for i in range(4):
        person(c, 420 + i * 110, GY + 40, 0.85, robe=(0.85, 0.82, 0.72), beard=False, skin=SKIN_EG, face=1, kneel=ramp(lt, 3.0 + i * 0.2, 0.5), bow=ramp(lt, 3.3 + i * 0.2, 0.6))

def thirty(c, lt, d, t):
    sky(c, 'dusk', t); sun(c, 960, 560, 80); pyramids(c, 1350, (0.65, 0.45, 0.32), (0.45, 0.30, 0.22)); land(c, 'desert')
    c.set_source_rgb(0.80, 0.66, 0.40); c.rectangle(560, GY - 120, 800, 120); c.fill()
    jose(c, 960, GY - 120, 1.1, 'gov', face=1)
    stage_text(c, "17 → 30", CX, 300, 120, (1, 0.92, 0.7), ramp(lt, 1.5, 0.6))
    a = ramp(lt, 2.2, 0.6)
    c.set_source_rgba(0.12, 0.08, 0.05, a * 0.85); c.arc(400, 360, 110, 0, 6.283); c.fill()
    c.set_source_rgba(1, 0.9, 0.6, a); c.set_line_width(5); c.arc(400, 360, 110, 0, 6.283); c.stroke()
    c.push_group(); jose(c, 400, 430, 0.45, 'plain', kneel=1, head_down=1); c.pop_group_to_source(); c.paint_with_alpha(a)

# ---------- chapter 4 ----------
def famine(c, lt, d, t):
    sky(c, 'famine', t); sun(c, 1500, 220, 90, (1, 0.6, 0.25)); land(c, 'dry'); tent(c, 450)
    for i in range(3):
        sheaf(c, 900 + i * 220, GY + 60, 0.9, 0.9 - 0.1 * i, (0.55, 0.42, 0.25))
    person(c, 760, GY + 40, 1.0, robe=JACOB, hair=GRAY, beard=GRAY, face=1, head_down=0.6)

def brothers_travel(c, lt, d, t):
    sky(c, 'egypt', t); pyramids(c, 1600, s=0.6); land(c, 'desert')
    brothers(c, lerp(500, 1100, lt / max(1, d)), GY + 60, 5, 0.9, 110, face=1, t=t, step=t * 6)

def bow(c, lt, d, t):
    wall_room(c, (0.88, 0.76, 0.52)); dais(c, 1350)
    jose(c, 1350, GY - 70, 1.15, 'gov', face=-1, glow=0.25)
    brothers(c, 1050, GY + 40, 6, 0.95, 120, face=1, t=t, kneel=lambda i: ramp(lt, 0.4 + 0.15 * i, 0.6), bow=lambda i: 0.7 * ramp(lt, 0.8 + 0.15 * i, 0.8))
    a = ramp(lt, d * 0.65, 1.0) * 0.5
    if a > 0:
        c.set_source_rgba(0.1, 0.05, 0.2, a * 0.6); c.rectangle(0, 0, SW, 380); c.fill()
        for i in range(7): sheaf(c, 600 + i * 120, 340, 0.6, (0.8 if i < 6 else 0) * (-1), (1, 0.85, 0.4)) if False else sheaf(c, 600 + i * 120, 340, 0.6, -0.8 if i != 3 else 0, (1, 0.85, 0.4))

def recognize(c, lt, d, t):
    wall_room(c, (0.88, 0.76, 0.52), columns=False)
    z = lerp(1.0, 2.3, ramp(lt, 0, d))
    c.save(); c.translate(CX, GY + 200); c.scale(z, z); c.translate(-CX, -(GY + 200))
    jose(c, CX, GY + 200, 1.6, 'gov', face=-1, tears=ramp(lt, d * 0.6, 0.6), t=t)
    c.restore()
    c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(0, 0, SW, SH); c.fill()
    brothers(c, 700, GY + 60, 4, 0.7, 120, face=1, t=t, kneel=1, bow=0.3)

def judah(c, lt, d, t):
    wall_room(c, (0.88, 0.76, 0.52)); dais(c, 1400)
    jose(c, 1400, GY - 70, 1.1, 'gov', face=-1)
    k = ramp(lt, 1.5, 1.0)
    person(c, lerp(900, 1080, k), GY + 40, 1.0, robe=JUDAH, face=1, kneel=k, arms=((lerp(0.3, 1.5, k), 0.2), (lerp(-0.3, -1.5, k), -0.2)))
    person(c, 720, GY + 40, 0.8, robe=(0.85, 0.70, 0.40), beard=False, face=1, shake=0.3, t=t)
    for i in range(3): person(c, 520 - i * 110, GY + 40, 0.9, robe=BRO[2 + i], face=1)
    c.set_source_rgb(0.90, 0.90, 0.95); c.move_to(700, GY - 150); c.line_to(740, GY - 150); c.line_to(730, GY - 120); c.line_to(710, GY - 120); c.close_path(); c.fill()

def weep(c, lt, d, t):
    wall_room(c, (0.80, 0.68, 0.46))
    out = ramp(lt, 0.2, 1.8)
    for i in range(3): person(c, lerp(700 - i * 120, -200 - i * 120, out), GY + 40, 0.9, robe=(0.85, 0.82, 0.72), beard=False, skin=SKIN_EG, face=-1, step=t * 7)
    jose(c, 1050, GY + 40, 1.15, 'gov', face=1, head_down=ramp(lt, 1.5, 0.6), tears=ramp(lt, 1.8, 0.5), arms=((-0.9, -1.4), (-0.8, -1.5)) if lt > 2.0 else ((0.3, 0.2), (-0.3, -0.2)), t=t)

def reveal(c, lt, d, t):
    wall_room(c, (0.88, 0.76, 0.52))
    k = ramp(lt, 0.3, 0.5)
    rays(c, 1250, GY - 150, 14, 900, 0.12 * k, t)
    jose(c, 1250, GY + 40, 1.15, 'gov', face=-1, arms=((lerp(0.3, 1.6, k), 0.1), (lerp(-0.3, -1.6, k), -0.1)), tears=1.0, t=t)
    brothers(c, 900, GY + 40, 5, 0.95, 120, face=1, t=t, shake=0.6 * k, arms=lambda i: ((0.6, 0.5), (-0.6, -0.5)))

def frozen(c, lt, d, t):
    wall_room(c, (0.70, 0.66, 0.62))
    jose(c, 1250, GY + 40, 1.15, 'gov', face=-1, arms=((0.3, 0.2), (-0.3, -0.2)))
    brothers(c, 900, GY + 40, 5, 0.95, 120, face=1, t=t, shake=1.0, kneel=lambda i: 0.3 * (i % 2), arms=lambda i: ((-0.6, -1.9), (0.6, 1.9)))
    c.set_source_rgba(0.1, 0.2, 0.45, 0.22); c.rectangle(0, 0, SW, SH); c.fill()

def embrace(c, lt, d, t):
    wall_room(c, (0.92, 0.80, 0.56))
    k = ramp(lt, 0.2, 1.2)
    rays(c, 1060, GY - 160, 16, 1100, 0.14 * k, t)
    brothers(c, lerp(760, 880, k), GY + 40, 5, 0.95, 105, face=1, t=t, tears=1.0)
    jose(c, lerp(1250, 1060, k), GY + 40, 1.15, 'gov', face=-1, arms=((1.3 * k, 0.9 * k), (-1.3 * k, -0.9 * k)), tears=1.0, t=t)

def resume(c, lt, d, t):
    sky(c, 'dusk', t); sun(c, 960, 620, 80); land(c, 'desert'); pyramids(c, 1500, (0.55, 0.38, 0.30), (0.40, 0.26, 0.22), 0.7)
    jose(c, 960, GY + 40, 1.0, 'gov', face=-1, kneel=0.5)
    brothers(c, 820, GY + 50, 5, 0.85, 95, face=1, t=t, kneel=0.5)

def scroll(c, t, a=1.0):
    c.set_source_rgba(0.95, 0.88, 0.70, a); c.rectangle(560, 160, 800, 560); c.fill()
    c.set_source_rgba(0.75, 0.60, 0.40, a)
    c.rectangle(530, 130, 860, 40); c.fill(); c.rectangle(530, 710, 860, 40); c.fill()

def ref(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, 960, 760, 90); land(c, 'desert')
    scroll(c, t); stage_text(c, "GÉNESIS 50:20", CX, 440, 96, (0.55, 0.30, 0.10)); stage_text(c, "Reina-Valera 1909", CX, 540, 44, (0.45, 0.32, 0.18))

def verse(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, 1600, 300, 70); land(c, 'desert')
    # path from pit to palace
    pts = [(480, GY - 10), (700, GY - 90), (960, GY - 60), (1250, GY - 150), (1500, GY - 200)]
    k = ramp(lt, 0.3, d - 1)
    c.set_source_rgba(1, 0.9, 0.6, 0.9); c.set_line_width(10); c.set_dash([24, 18]); c.move_to(*pts[0])
    n = int(k * 40)
    for i in range(1, n + 1):
        u = i / 40 * (len(pts) - 1); j = min(int(u), len(pts) - 2); f = u - j
        c.line_to(lerp(pts[j][0], pts[j + 1][0], f), lerp(pts[j][1], pts[j + 1][1], f))
    c.stroke(); c.set_dash([])
    c.set_source_rgb(0.12, 0.08, 0.05); c.save(); c.translate(480, GY + 5); c.scale(1, 0.35); c.arc(0, 0, 90, 0, 6.283); c.restore(); c.fill()
    c.set_source_rgb(0.85, 0.70, 0.40); c.rectangle(1400, GY - 340, 240, 140); c.fill()
    for x in (1420, 1480, 1560, 1620): c.set_source_rgb(0.75, 0.60, 0.32); c.rectangle(x - 8, GY - 340, 16, 140); c.fill()
    c.set_source_rgb(0.65, 0.48, 0.25); c.move_to(1380, GY - 340); c.line_to(1660, GY - 340); c.line_to(1520, GY - 400); c.close_path(); c.fill()

def bigger(c, lt, d, t):
    k = ramp(lt, 0.3, d)
    sky(c, 'night', t)
    c.set_source_rgba(1, 0.75, 0.45, 0.6 * k); c.rectangle(0, 0, SW, SH); c.fill()
    sun(c, CX, GY - 120, 70, glow=k)
    hills(c, (0.06, 0.04, 0.06), GY + 20, 120, 2.0, 0.0); cross(c, CX, GY - 50, 1.0)

def jesus_parallel(c, lt, d, t):
    sky(c, 'dawn', t); hills(c, (0.08, 0.05, 0.07), GY + 20, 80, 2.0, 1.0)
    p1 = ramp(lt, 0.0, 0.6); p2 = ramp(lt, d * 0.33, 0.6); p3 = ramp(lt, d * 0.62, 0.8)
    # panel 1: cross
    cross(c, 480, GY - 60, 0.9); c.set_source_rgba(0, 0, 0, 0)
    # panel 2: 30 coins
    for i in range(30): coin(c, 860 + (i % 6) * 40, 560 - (i // 6) * 24, 12, p2)
    # panel 3: empty tomb with light
    c.set_source_rgb(0.30, 0.26, 0.26); c.arc(1450, GY, 200, math.pi, 2 * math.pi); c.fill()
    c.set_source_rgb(0.05, 0.04, 0.05); c.arc(1450, GY, 90, math.pi, 2 * math.pi); c.fill()
    rays(c, 1450, GY - 40, 16, 700, 0.25 * p3, t)
    c.set_source_rgba(1, 0.95, 0.75, 0.8 * p3); c.arc(1450, GY, 88, math.pi, 2 * math.pi); c.fill()
    c.set_source_rgb(0.42, 0.38, 0.36); c.arc(lerp(1450, 1720, p3), GY - 70, 95, 0, 6.283); c.fill()

def jesus_saves(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, CX, GY - 200, 80); rays(c, CX, GY - 200, 18, 1300, 0.18, t)
    hills(c, (0.08, 0.05, 0.07), GY + 20, 120, 2.0, 0.0); cross(c, CX, GY - 60, 1.0)
    k = ramp(lt, 0, d)
    for i in range(6):
        side = -1 if i % 2 else 1
        x = CX + side * lerp(900 - i * 40, 220 + i * 35, k)
        person(c, x, GY + 80 + (i // 2) * 20, 0.75, robe=BRO[i % 6], face=-side, step=t * 6)

def final(c, lt, d, t):
    k = ramp(lt, 1.5, d - 2)
    sky(c, 'night', t)
    c.set_source_rgba(1, 0.75, 0.45, 0.6 * k); c.rectangle(0, 0, SW, SH); c.fill()
    hills(c, (0.08, 0.10, 0.16), 480, 60, 1.3, 1.0)
    c.set_source_rgb(0.10, 0.12, 0.11); c.rectangle(0, 470, SW, SH); c.fill()
    c.set_source_rgb(0.20, 0.14, 0.09); c.rectangle(CX - 170, 470, 340, 440); c.fill()
    c.set_source_rgb(0.05, 0.035, 0.03); c.rectangle(CX - 140, 470, 280, 430); c.fill()
    beam = cairo.LinearGradient(0, 0, 0, SH); beam.add_color_stop_rgba(0, 1, 0.92, 0.7, 0.75 * k); beam.add_color_stop_rgba(1, 1, 0.92, 0.7, 0.2 * k)
    c.set_source(beam); c.move_to(CX - 40, 0); c.line_to(CX + 40, 0); c.line_to(CX + 130, 900); c.line_to(CX - 130, 900); c.close_path(); c.fill()
    person(c, CX, 890, 1.0, robe=(0.55, 0.50, 0.42), beard=False, face=1, head_down=lerp(0.8, -0.8, k), glow=0.6 * k, arms=((lerp(0.3, 2.6, k), 0.1), (lerp(-0.3, -2.6, k), -0.1)))

SCENES = {k: v for k, v in globals().items() if callable(v) and not k.startswith('_')}
SCENES['brothers_glare'] = brothers_glare
