from engine import *
def W(x0, x1, lt, a, d): return lerp(x0, x1, ramp(lt, a, d))
def word_split(c, x, y, k, glow=0.0, size=120):
    c.select_font_face("DejaVu Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    if glow > 0:
        rg = cairo.RadialGradient(x, y - size * 0.35, 0, x, y - size * 0.35, 380); rg.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.5 * glow); rg.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
        c.set_source(rg); c.arc(x, y - size * 0.35, 380, 0, 6.283); c.fill()
    a_w = c.text_extents("A")[4]; rest = "DIÓS" if k < 0.5 else "DIOS"; r_w = c.text_extents(rest)[4]
    gap = 50 * k; tot = a_w + r_w + gap; x0 = x - tot / 2
    col = mix((1, 1, 1), (1, 0.85, 0.35), k)
    for txt_, xx in (("A", x0), (rest, x0 + a_w + gap)):
        c.set_source_rgba(0, 0, 0, 0.5); c.move_to(xx + 4, y + 4); c.show_text(txt_)
        c.set_source_rgb(*col); c.move_to(xx, y); c.show_text(txt_)
def door_scene(c, t, kind='dusk'):
    sky(c, kind, t); land(c, 'desert')
    c.set_source_rgb(0.82, 0.70, 0.50); c.rectangle(1080, GY - 300, 300, 300); c.fill()
    c.set_source_rgb(0.35, 0.22, 0.12); c.rectangle(1150, GY - 180, 90, 180); c.fill()
    c.set_source_rgba(1, 0.85, 0.5, 0.6); c.rectangle(1155, GY - 175, 80, 175); c.fill()
def x_hook(c, lt, d, t):
    door_scene(c, t)
    person(c, 1150, GY + 60, 0.8, robe=BRO[1], face=-1, arms=((0.3, 0.2), (-2.4 - 0.3 * math.sin(t * 8), -0.4)))
    person(c, W(900, 760, lt, 0, d), GY + 70, 0.8, robe=BRO[0], face=-1, step=t * 6, arms=((2.4 + 0.3 * math.sin(t * 8), 0.4), (-0.3, -0.2)))
    word_split(c, CX, 625, ramp(lt, d * 0.55, 0.5), ramp(lt, d * 0.55, 0.5), 115)
def x_origin(c, lt, d, t):
    door_scene(c, t)
    word_split(c, CX, 620, 1.0, 0.6, 110)
    tag(c, "A DIOS TE ENCOMIENDO", CX, 730, ramp(lt, 0.4, 0.3), 36)
def x_leave(c, lt, d, t):
    sky(c, 'dusk', t); sun(c, 760, GY - 80, 50); land(c, 'desert')
    c.set_source_rgba(0.85, 0.75, 0.50, 0.9); c.move_to(CX - 40, GY - 10); c.line_to(CX + 40, GY - 10); c.line_to(1300, SH); c.line_to(620, SH); c.close_path(); c.fill()
    k = ramp(lt, 0, d)
    person(c, lerp(CX + 40, CX - 10, k), lerp(GY + 40, GY - 20, k), lerp(0.9, 0.4, k), robe=(0.45, 0.40, 0.32), face=-1, step=t * 5, arms=((0.3, 0.2), (-1.0, -0.6)))
    for i, x in enumerate((720, 1200)): person(c, x, GY + 120, 0.95, robe=BRO[i + 2], face=1 if x < CX else -1, arms=((2.4, 0.3), (-0.3, -0.2)) if x < CX else ((0.3, 0.2), (-2.4, -0.3)))
    stage_text(c, "?", CX + 140, 600, 110, (1, 0.9, 0.5), ramp(lt, d * 0.4, 0.3))
def x_prayer(c, lt, d, t):
    door_scene(c, t)
    k = ramp(lt, 0.2, 0.8); rays(c, 960, 380, 16, 900, 0.18 * k, t)
    person(c, 880, GY + 30, 1.0, robe=BRO[0], face=1, arms=((0.3, 0.2), (-1.3, -0.6)))
    person(c, 1040, GY + 30, 1.0, robe=BRO[1], face=-1, arms=((lerp(0.3, 2.8, k), 0.1), (-0.3, -0.2)), head_down=0.4, glow=0.4 * k)
def shore(c, t):
    sky(c, 'dusk', t); sun(c, 1150, GY - 120, 55)
    c.set_source_rgb(0.22, 0.38, 0.55); c.rectangle(0, GY - 120, SW, 130); c.fill()
    c.set_source_rgb(0.45, 0.30, 0.18); c.move_to(1080, GY - 110); c.line_to(1320, GY - 110); c.line_to(1290, GY - 70); c.line_to(1110, GY - 70); c.close_path(); c.fill()
    c.set_source_rgb(0.95, 0.92, 0.85); c.move_to(1200, GY - 110); c.line_to(1200, GY - 260); c.line_to(1290, GY - 130); c.close_path(); c.fill()
    c.set_source_rgb(0.90, 0.80, 0.58); c.rectangle(0, GY - 10, SW, SH); c.fill()
def x_pablo(c, lt, d, t, k2=0.0):
    shore(c, t)
    k = max(k2, ramp(lt, 0.3, 1.0))
    rays(c, 960, 400, 16, 900, 0.14 * k, t)
    person(c, 960, GY + 30, 1.0, robe=(0.50, 0.30, 0.25), hair=GRAY, beard=GRAY, face=-1, kneel=k, arms=((lerp(0.3, 2.6, k), 0.2), (lerp(-0.3, -2.6, k), -0.2)), glow=0.4 * k)
    for i, x in enumerate((760, 1160)): person(c, x, GY + 40, 0.9, robe=BRO[i], face=1 if x < CX else -1, kneel=k, head_down=0.6 * k)
def x_verse(c, lt, d, t): x_pablo(c, lt, d, t, 1.0)
def x_end(c, lt, d, t):
    door_scene(c, t, 'dawn')
    rays(c, CX, 520, 18, 1100, 0.2, t)
    word_split(c, CX, 650, 1.0, 1.0, 125)
CFG = dict(id='v10', out='10 Cada vez que decis adios nombras a Dios.mp4', audio='v10.mp3', title=("Cada vez que decís «adiós»…", "NOMBRÁS A DIOS"),
  stickers=[("¿de dónde viene?", 1, 1), ("era casi una ORACIÓN", 3, 3)], verse_label="Hechos 20:32",
  segs=[("¿Sabías que cada vez que decís «adiós»… estás nombrando a Dios?", 'x_hook'), ("«Adiós» viene de una frase antigua: «a Dios te encomiendo».", 'x_origin'),
        ("Antes, cuando alguien se iba de viaje, no se sabía si lo ibas a volver a ver. Entonces lo dejaban en las manos de Dios.", 'x_leave'), ("Despedirse era casi una oración.", 'x_prayer'),
        ("Es lo mismo que hizo el apóstol Pablo, cuando se despidió de los que amaba:", 'x_pablo'), ("Hechos, capítulo veinte, versículo treinta y dos.", 'x_ref'),
        ("«Y ahora, hermanos, os encomiendo a Dios, y a la palabra de su gracia».", 'x_verse'), ("La próxima vez que digas «adiós»… decilo en serio.", 'x_end')],
  scenes=dict(x_hook=x_hook, x_origin=x_origin, x_leave=x_leave, x_prayer=x_prayer, x_pablo=x_pablo, x_ref=x_verse, x_verse=x_verse, x_end=x_end), verse_scene='x_verse',
  tl='/home/claude/jose/v10_t.json')
if __name__ == '__main__':
    import prep_short as P
    m = sys.argv[1]
    if m == 'prep': P.prep('/home/claude/jose/v10.mp3', CFG['segs'], CFG['tl'], '/home/claude/jose/v10_fast.mp3', SP=1.06, PAUSE=0.32)
    elif m == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0] + [round((s['s'] + s['e']) / 2 + 0.3, 2) for s in T['segs']])
    else: render(CFG)
