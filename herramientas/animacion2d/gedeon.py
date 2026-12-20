from engine import *
def W(x0, x1, lt, a, d): return lerp(x0, x1, ramp(lt, a, d))
ISR = (0.35, 0.45, 0.55); MAD = (0.30, 0.12, 0.12)
def troop(c, x, y, s, col, t, i=0, torch=0.0):
    bob = 2 * math.sin(t * 4 + i)
    c.set_source_rgb(*col); c.rectangle(x - 9 * s, y - 34 * s + bob, 18 * s, 30 * s); c.fill()
    c.set_source_rgb(*SKIN); c.arc(x, y - 42 * s + bob, 8 * s, 0, 6.283); c.fill()
    if torch > 0:
        rg = cairo.RadialGradient(x + 10 * s, y - 50 * s, 0, x + 10 * s, y - 50 * s, 40 * s); rg.add_color_stop_rgba(0, 1, 0.7, 0.2, 0.7 * torch); rg.add_color_stop_rgba(1, 1, 0.7, 0.2, 0)
        c.set_source(rg); c.arc(x + 10 * s, y - 50 * s, 40 * s, 0, 6.283); c.fill()
        c.set_source_rgba(1, 0.8, 0.3, torch); c.arc(x + 10 * s, y - 52 * s + 2 * math.sin(t * 13 + i), 5 * s, 0, 6.283); c.fill()
def army(c, n, x0, x1, y0, rows, col, t, s=1.0, torch=0.0, seed=0):
    per = max(1, n // rows + (1 if n % rows else 0))
    k = 0
    for r in range(rows):
        for j in range(per):
            if k >= n: return
            x = x0 + (x1 - x0) * (j + 0.5 * (r % 2)) / max(1, per); y = y0 + r * 22 * s
            troop(c, x, y, s * (0.8 + 0.04 * r), col, t, k + seed, torch); k += 1
def counter(c, n, y=620, col=(1, 0.88, 0.4)):
    stage_text(c, f"{n:,}".replace(",", "."), CX, y, 120, col)
def g_hook(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    army(c, 48, 640, 1280, GY - 70, 4, ISR, t, 1.25)
    counter(c, 32000)
def g_madian(c, lt, d, t):
    sky(c, 'dusk', t); hills(c, (0.55, 0.42, 0.30), GY - 40, 60, 1.2, 0.5); land(c, 'desert')
    army(c, 130, 610, 1310, GY - 170, 8, MAD, t, 0.95, seed=50)
    tag(c, "COMO LANGOSTAS", CX, 560, ramp(lt, 0.6, 0.3), 36)
def g_fear(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    k = ramp(lt, 0.8, d - 1)
    stay = int(lerp(60, 19, k))
    army(c, stay, 680, 1150, GY - 70, 4, ISR, t, 1.25)
    for i in range(int(41 * k)):
        x = 1180 + ((t * 80 + i * 37) % 300); troop(c, x, GY - 60 + (i % 4) * 20, 0.85, ISR, t, i)
    counter(c, int(lerp(32000, 10000, k)))
def g_ten(c, lt, d, t):
    sky(c, 'day', t); land(c, 'green')
    c.set_source_rgb(0.30, 0.55, 0.75); c.rectangle(0, GY + 20, SW, 60); c.fill()
    k = ramp(lt, 1.0, d - 1.2)
    army(c, int(lerp(19, 6, k)), 720, 1200, GY - 50, 2, ISR, t, 0.95)
    counter(c, int(lerp(10000, 300, k)))
def g_300(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night')
    army(c, 7, 740, 1180, GY - 20, 1, ISR, t, 1.8, torch=ramp(lt, 0.8, 0.6))
    counter(c, 300, 620, (1, 0.85, 0.35))
    tag(c, "TROMPETAS · CÁNTAROS · ANTORCHAS", CX, 480 + 260, ramp(lt, d * 0.5, 0.3), 26)
def g_why(c, lt, d, t, k2=0.0):
    sky(c, 'night', t); land(c, 'night')
    k = max(k2, ramp(lt, 0.3, 1.0)); rays(c, CX, 380, 16, 1000, 0.18 * k, t)
    person(c, CX, GY + 30, 1.1, robe=ISR, face=1, head_down=-0.7 * k, glow=0.5 * k, arms=((lerp(0.3, 2.4, k), 0.2), (lerp(-0.3, -2.4, k), -0.2)))
def g_verse(c, lt, d, t): g_why(c, lt, d, t, 1.0)
def g_night(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night')
    for i in range(5):
        c.set_source_rgb(0.45, 0.30, 0.25); x = 1000 + i * 70; c.move_to(x - 30, GY - 20); c.line_to(x, GY - 80); c.line_to(x + 30, GY - 20); c.close_path(); c.fill()
    blow = ramp(lt, 0.3, 0.3)
    army(c, 5, 640, 900, GY - 10, 1, ISR, t, 1.3, torch=blow)
    for i in range(5):
        x = 660 + i * 60; c.set_source_rgba(1, 1, 0.8, 0.6 * blow); c.set_line_width(4)
        for r in (30, 55, 80): c.arc(x + 20, GY - 70, r + 10 * ((t * 3) % 1), -0.6, 0.6); c.stroke()
    fl = ramp(lt, 1.2, d - 1.2)
    for i in range(14): troop(c, 1050 + i * 25 + 400 * fl, GY + 20 - (i % 3) * 20, 0.8, MAD, t, i)
def g_end(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, CX, 560, 60); rays(c, CX, 560, 18, 1100, 0.22, t); land(c, 'green')
    person(c, CX, GY + 30, 1.1, robe=ISR, face=1, kneel=1.0, head_down=-0.6, glow=0.6, arms=((2.4, 0.2), (-2.4, -0.2)))
CFG = dict(id='v12', out='12 Tenia 32000 soldados y Dios le dijo son demasiados.mp4', audio='v12.mp3', title=("Tenía 32.000 soldados… y Dios le dijo:", "SON DEMASIADOS"),
  stickers=[("¿¡DEMASIADOS!?", 2, 2), ("¿por qué hizo eso Dios?", 5, 5)], verse_label="Jueces 7:2",
  segs=[("Gedeón tenía treinta y dos mil soldados… y Dios le dijo: «son demasiados».", 'g_hook'), ("Del otro lado, el ejército de Madián era tan grande, que parecía una plaga de langostas.", 'g_madian'),
        ("Dios le dijo: «el que tenga miedo, que se vuelva». Y se fueron veintidós mil.", 'g_fear'), ("Quedaban diez mil. Y Dios volvió a decir: «son demasiados».", 'g_ten'),
        ("Al final, quedaron trescientos. En las manos, solo trompetas, cántaros y antorchas.", 'g_300'), ("¿Por qué hizo eso Dios? Él mismo lo explicó:", 'g_why'),
        ("Jueces, capítulo siete, versículo dos.", 'g_ref'), ("«Porque no se alabe Israel contra mí, diciendo: Mi mano me ha salvado».", 'g_verse'),
        ("Esa noche, los trescientos tocaron las trompetas… y el enemigo huyó.", 'g_night'), ("Cuando te sientas con pocas fuerzas, puede ser que Dios esté preparando una victoria que sea solo suya.", 'g_end')],
  scenes=dict(g_hook=g_hook, g_madian=g_madian, g_fear=g_fear, g_ten=g_ten, g_300=g_300, g_why=g_why, g_ref=g_verse, g_verse=g_verse, g_night=g_night, g_end=g_end), verse_scene='g_verse',
  tl='/home/claude/jose/v12_t.json')
if __name__ == '__main__':
    import prep_short as P
    m = sys.argv[1]
    if m == 'prep': P.prep('/home/claude/jose/v12.mp3', CFG['segs'], CFG['tl'], '/home/claude/jose/v12_fast.mp3', SP=1.06, PAUSE=0.32)
    elif m == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0] + [round((s['s'] + s['e']) / 2 + 0.4, 2) for s in T['segs']])
    else: render(CFG)
