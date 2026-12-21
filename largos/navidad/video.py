import sys, json, os, subprocess, math
sys.path.insert(0, '/home/claude/jose'); sys.path.insert(0, '/home/claude/navidad')
from engine import *
import render as RD
from guion import P
MAR = (0.30, 0.45, 0.75); JOS = (0.55, 0.38, 0.25); W1 = (0.98, 0.97, 0.92)
def W(x0, x1, lt, a, d): return lerp(x0, x1, ramp(lt, a, d))
def glowc(c, x, y, r, a, col=(1, 0.95, 0.7)):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 6.283); c.fill()
def maria(c, x, y=GY + 30, s=1.0, **kw): return person(c, x, y, s, robe=MAR, hair=(0.25, 0.15, 0.08), beard=False, female=True, **kw)
def jose(c, x, y=GY + 30, s=1.05, **kw): return person(c, x, y, s, robe=JOS, **kw)
def angel(c, x, y, s, t, a=1.0):
    glowc(c, x, y - 120 * s, 260 * s, 0.55 * a)
    for sd in (-1, 1):
        c.save(); c.translate(x + sd * 30 * s, y - 150 * s); c.rotate(sd * (0.5 + 0.08 * math.sin(t * 3)))
        c.set_source_rgba(1, 1, 1, 0.75 * a); c.scale(1, 2.2); c.arc(sd * 45 * s, 0, 40 * s, 0, 6.283); c.fill(); c.restore()
    person(c, x, y, s, robe=(0.98, 0.98, 1.0), hair=(0.85, 0.7, 0.35), beard=False, glow=1.0, face=1, arms=((2.2, 0.3), (-2.2, -0.3)))
def baby(c, x, y, s=1.0, g=0.0):
    if g > 0: glowc(c, x, y - 10, 140 * s, 0.6 * g)
    c.set_source_rgb(0.97, 0.95, 0.9); c.save(); c.translate(x, y - 18 * s); c.scale(1.6, 1); c.arc(0, 0, 22 * s, 0, 6.283); c.restore(); c.fill()
    c.set_source_rgb(*SKIN); c.arc(x - 34 * s, y - 22 * s, 13 * s, 0, 6.283); c.fill()
def houses(c, x0, n, base, col, lit=False, t=0):
    for i in range(n):
        x = x0 + i * 150; h = 120 + (i * 37) % 90
        c.set_source_rgb(*col); c.rectangle(x, base - h, 130, h); c.fill()
        if lit and i % 2 == 0:
            c.set_source_rgba(1, 0.8, 0.4, 0.8 + 0.1 * math.sin(t * 2 + i)); c.rectangle(x + 50, base - h + 30, 28, 30); c.fill()
def big_star(c, t, x=CX, y=190, k=1.0):
    glowc(c, x, y, 220, 0.5 * k); star(c, x, y, 26 + 3 * math.sin(t * 2), k)
def stage_text2(c, s, x, y, size, col=(1, 0.88, 0.4), a=1.0): stage_text(c, s, x, y, size, col, a)
def S_title(c, lt, d, t):
    sky(c, 'night', t); big_star(c, t, 1200, 200); hills(c, (0.10, 0.08, 0.16), GY - 40, 60, 1.2, 0.3); houses(c, 520, 7, GY - 20, (0.07, 0.06, 0.12), True, t); land(c, 'night')
def S_nazaret(c, lt, d, t):
    sky(c, 'day', t); hills(c, (0.55, 0.65, 0.40), GY - 30, 50, 1.0, 0.2); houses(c, 200, 4, GY, (0.80, 0.70, 0.52)); land(c, 'green')
    maria(c, W(700, 960, lt, 0, d), step=t * 4 if lt < d else 0, face=1)
def S_gabriel(c, lt, d, t, luz=False):
    sky(c, 'day', t); wall_room(c, t=t)
    maria(c, 760, face=1, kneel=0.6 if luz else 0.0, head_down=0.3 if luz else 0)
    angel(c, 1180, GY + 10, 1.05, t, ramp(lt, 0, 0.6) if not luz else 1.0)
    if luz:
        rays(c, 760, 120, 14, 900, 0.25 * ramp(lt, 0, 1), t); glowc(c, 760, GY - 160, 200, 0.5 * ramp(lt, 0, 1))
def S_gabriel_luz(c, lt, d, t): S_gabriel(c, lt, d, t, True)
def S_jose(c, lt, d, t):
    sky(c, 'dusk', t); houses(c, 1150, 4, GY, (0.40, 0.30, 0.28)); land(c, 'desert')
    jose(c, 820, face=1, head_down=0.6, arms=((0.2, 0.3), (-0.2, -0.3)))
def S_sueno(c, lt, d, t, nombre=False):
    sky(c, 'night', t); land(c, 'night')
    jose(c, 760, kneel=1.0, head_down=0.8, face=1)
    angel(c, 1150, GY - 40, 1.0, t, ramp(lt, 0.2, 0.8))
    if nombre: stage_text2(c, "JESÚS", 960, 300, 120, a=ramp(lt, d * 0.35, 0.5)); stage_text2(c, "«salvará a su pueblo de sus pecados»", 960, 400, 44, (1, 1, 1), ramp(lt, d * 0.55, 0.5))
def S_sueno_nombre(c, lt, d, t): S_sueno(c, lt, d, t, True)
def S_viaje(c, lt, d, t):
    sky(c, 'dusk', t); hills(c, (0.62, 0.48, 0.32), GY - 40, 70, 1.3, lt * 0.15); land(c, 'desert')
    for i, x in enumerate([200, 1500, 2700]):
        palm(c, (x - lt * 90) % 2200 - 150, GY + 10, 1.0, t)
    jose(c, 1000, step=t * 4, face=1); maria(c, 860, step=t * 4 + 1, face=1)
def S_belen(c, lt, d, t):
    sky(c, 'dusk', t); hills(c, (0.45, 0.35, 0.30), GY - 30, 60, 1.1, 0.5); houses(c, 480, 7, GY, (0.55, 0.42, 0.32)); land(c, 'desert')
    tag(c, "BELÉN · LA CIUDAD DE DAVID", CX, 260, ramp(lt, 0.3, 0.4), 44); tag(c, "Miqueas 5:2", CX, 340, ramp(lt, d * 0.5, 0.4), 32)
def S_noche_belen(c, lt, d, t):
    sky(c, 'night', t); houses(c, 300, 9, GY, (0.08, 0.07, 0.12), True, t); land(c, 'night')
    jose(c, 1500, face=-1, s=0.9); maria(c, 1390, face=-1, s=0.85)
def S_pesebre(c, lt, d, t, luz=0.0):
    sky(c, 'night', t); big_star(c, t, CX, 170, 1.0); land(c, 'night')
    c.set_source_rgb(0.22, 0.16, 0.12); c.move_to(560, GY + 10); c.line_to(560, GY - 330); c.line_to(CX, GY - 470); c.line_to(1360, GY - 330); c.line_to(1360, GY + 10); c.close_path(); c.fill()
    glowc(c, CX, GY - 60, 420, 0.25 + 0.3 * luz, (1, 0.85, 0.55))
    if luz: rays(c, CX, 170, 14, 900, 0.22 * luz, t)
    manger(c, CX, GY - 10, 1.2); baby(c, CX + 18, GY - 72, 1.2, 0.6 + 0.4 * luz)
    maria(c, CX - 230, kneel=1.0, face=1, head_down=-0.2); jose(c, CX + 250, face=-1)
def S_pesebre_luz(c, lt, d, t): S_pesebre(c, lt, d, t, ramp(lt, 0, 1.0))
def S_pastores(c, lt, d, t, ang=0.0):
    sky(c, 'night', t); hills(c, (0.06, 0.08, 0.12), GY - 20, 60, 1.0, 0.2); land(c, 'night')
    for i, x in enumerate([380, 520, 1450, 1600, 1720]): sheep(c, x, GY + 40 + (i % 2) * 20, 0.9, t)
    c.set_source_rgba(1, 0.55, 0.15, 0.85); c.arc(1080, GY + 20, 20 + 4 * math.sin(t * 9), 0, 6.283); c.fill()
    for i, x in enumerate([820, 960, 1200]):
        person(c, x, GY + 30, 0.95, robe=[(0.45, 0.35, 0.25), (0.35, 0.40, 0.30), (0.50, 0.30, 0.25)][i], face=1 if x < CX else -1, kneel=ang * (1 if i != 1 else 0.6), head_down=0.3 * ang)
    if ang > 0:
        rays(c, CX, 230, 16, 1200, 0.25 * ang, t); angel(c, CX, 470, 0.95, t, ang)
def S_angel_pastores(c, lt, d, t): S_pastores(c, lt, d, t, ramp(lt, 0, 0.8))
def S_verse(c, lt, d, t):
    sky(c, 'night', t); rays(c, CX, 300, 18, 1400, 0.3, t); land(c, 'night'); angel(c, CX, GY - 60, 1.15, t, 1.0)
def S_coro(c, lt, d, t):
    sky(c, 'night', t); rays(c, CX, 120, 16, 1300, 0.15, t); land(c, 'night')
    for i in range(14):
        x = 140 + i * 125; y = 260 + 70 * math.sin(i * 1.7) + 8 * math.sin(t * 2 + i); k = ramp(lt, i * 0.12, 0.5)
        if k > 0:
            glowc(c, x, y, 60, 0.5 * k); c.set_source_rgba(1, 1, 0.95, k); c.arc(x, y - 22, 9, 0, 6.283); c.fill(); c.move_to(x - 14, y + 26); c.line_to(x, y - 12); c.line_to(x + 14, y + 26); c.close_path(); c.fill()
    for i, x in enumerate([820, 960, 1100]): person(c, x, GY + 30, 0.95, robe=[(0.45, 0.35, 0.25), (0.35, 0.40, 0.30), (0.50, 0.30, 0.25)][i], face=1, head_down=-0.5)
def S_pastores_pesebre(c, lt, d, t):
    S_pesebre(c, lt, d, t, 0.5)
    for i, x in enumerate([1500, 1640]): person(c, x - W(300, 0, lt, 0, 1.5), GY + 30, 0.9, robe=[(0.45, 0.35, 0.25), (0.35, 0.40, 0.30)][i], face=-1, kneel=ramp(lt, 1.5, 0.6))
def S_magos(c, lt, d, t):
    sky(c, 'night', t); big_star(c, t, 1350, 170); hills(c, (0.10, 0.08, 0.14), GY - 30, 70, 1.2, lt * 0.1); land(c, 'night')
    for i in range(4): camel(c, 300 + i * 260 + lt * 40, GY + 20, 0.9, t + i, rider=[(0.55, 0.2, 0.3), (0.2, 0.3, 0.55), (0.5, 0.45, 0.15), (0.3, 0.5, 0.35)][i])
def S_magos_casa(c, lt, d, t):
    sky(c, 'night', t); wall_room(c, t=t)
    maria(c, 620, face=1); baby(c, 700, GY - 120, 0.9, 0.5)
    for i, x in enumerate([1000, 1180, 1360]):
        person(c, x, GY + 30, 1.0, robe=[(0.55, 0.2, 0.3), (0.2, 0.3, 0.55), (0.3, 0.5, 0.35)][i], face=-1, kneel=ramp(lt, 0.3 + i * 0.3, 0.5), head_down=0.5)
    for i, (x, col) in enumerate([(900, (0.95, 0.80, 0.25)), (950, (0.85, 0.85, 0.80)), (1000, (0.55, 0.35, 0.20))]):
        c.set_source_rgba(*col, ramp(lt, d * 0.5, 0.4)); c.rectangle(x - 18, GY - 20, 36, 30); c.fill()
    tag(c, "ORO · INCIENSO · MIRRA", CX, 230, ramp(lt, d * 0.5, 0.4), 40)
def S_pregunta(c, lt, d, t):
    S_pesebre(c, lt, d, t, 0.2); stage_text2(c, "¿POR QUÉ VINO?", CX, 330, 110, a=ramp(lt, 0.2, 0.4))
def S_pesebre_cruz(c, lt, d, t):
    k = ramp(lt, 0.5, d - 1)
    sky(c, 'dusk', t); land(c, 'desert')
    manger(c, 700, GY - 10, 1.1); baby(c, 718, GY - 66, 1.1, 0.7)
    hills(c, (0.18, 0.12, 0.10), GY + 10, 90, 1.6, 0.4); cross(c, 1300, GY - 80, 1.2 * max(0.01, k), (0.08, 0.06, 0.08))
def S_final(c, lt, d, t): end_cross(c, lt, d, t, ramp(lt, 0, 1.5))
SC = dict(title=S_title, nazaret=S_nazaret, gabriel=S_gabriel, gabriel_luz=S_gabriel_luz, jose=S_jose, sueno=S_sueno, sueno_nombre=S_sueno_nombre, viaje=S_viaje, belen=S_belen,
          noche_belen=S_noche_belen, pesebre=S_pesebre, pesebre_luz=S_pesebre_luz, pastores=S_pastores, angel_pastores=S_angel_pastores, verse=S_verse, coro=S_coro,
          pastores_pesebre=S_pastores_pesebre, magos=S_magos, magos_casa=S_magos_casa, pregunta=S_pregunta, pesebre_cruz=S_pesebre_cruz, final=S_final)
S.SCENES.update(SC)
