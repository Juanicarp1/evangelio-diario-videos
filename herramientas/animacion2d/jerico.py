from engine import *
from gedeon import troop, ISR
def W(x0, x1, lt, a, d): return lerp(x0, x1, ramp(lt, a, d))
STONE = (0.78, 0.66, 0.48); DARK = (0.55, 0.44, 0.30)
def walls(c, fall=0.0, t=0, glow=0.0):
    x0, x1, top = 700, 1220, GY - 180
    if glow > 0:
        rg = cairo.RadialGradient(CX, GY - 150, 0, CX, GY - 150, 400); rg.add_color_stop_rgba(0, 1, 0.9, 0.5, 0.5 * glow); rg.add_color_stop_rgba(1, 1, 0.9, 0.5, 0)
        c.set_source(rg); c.paint()
    # houses behind
    for i, (hx, hh) in enumerate([(780, 300), (880, 340), (990, 320), (1100, 290)]):
        hh = hh * 0.7 * max(0.0, 1 - fall / 0.8)
        c.set_source_rgb(0.70, 0.58, 0.42); c.rectangle(hx, GY - hh, 80, hh); c.fill()
    bw, bh = 52, 32
    rows = int((GY - top) / bh)
    for r in range(rows):
        y = GY - (r + 1) * bh
        off = (r % 2) * bw / 2
        x = x0 - off
        while x < x1:
            k = (hash((r, int(x))) % 100) / 100
            dly = (rows - r) * 0.04 + k * 0.15
            f = max(0.0, min(1.0, (fall - dly) / 0.5))
            dy = f * f * (GY - y - 10 + k * 30); dx = f * (k - 0.5) * 120; rot = f * (k - 0.5) * 1.5
            c.save(); c.translate(x + bw / 2 + dx, y + bh / 2 + dy); c.rotate(rot)
            c.set_source_rgb(*STONE); c.rectangle(-bw / 2 + 1, -bh / 2 + 1, bw - 2, bh - 2); c.fill()
            c.set_source_rgb(*DARK); c.set_line_width(2); c.rectangle(-bw / 2 + 1, -bh / 2 + 1, bw - 2, bh - 2); c.stroke()
            c.restore(); x += bw
    if fall < 0.3:
        a = 1 - fall / 0.3
        c.set_source_rgba(0.42, 0.28, 0.16, a); c.rectangle(CX - 45, GY - 110, 90, 110); c.fill()
        c.set_source_rgba(0.25, 0.16, 0.08, a); c.set_line_width(4); c.move_to(CX, GY - 110); c.line_to(CX, GY); c.stroke()
    if 0 < fall < 2.5:
        d = min(1, fall) * (1 - max(0, fall - 1.2) / 1.3)
        for i in range(26):
            px = 680 + i * 22 + 20 * math.sin(i * 3.1); py = GY - 40 - (i % 5) * 30 - fall * 60
            c.set_source_rgba(0.85, 0.75, 0.6, 0.45 * d); c.arc(px, py, 30 + fall * 40, 0, 6.283); c.fill()
def procession(c, t, n=8, speed=70, horns=True, y=GY + 55, blow=0.0):
    for i in range(n):
        x = 590 + ((t * speed + i * 95) % 760)
        troop(c, x, y + (i % 2) * 6, 1.9, ISR if i % 3 else (0.92, 0.90, 0.82), t * 2, i)
        if horns and i % 3 == 0:
            hx, hy = x + 14, y - 85
            c.set_source_rgb(0.95, 0.85, 0.6); c.set_line_width(6); c.move_to(hx, hy); c.curve_to(hx + 15, hy - 5, hx + 25, hy - 15, hx + 32, hy - 28); c.stroke()
            if blow > 0:
                c.set_source_rgba(1, 1, 0.85, 0.7 * blow); c.set_line_width(3)
                for r in (20, 38, 56): c.arc(hx + 32, hy - 28, r + 12 * ((t * 3) % 1), -1.3, 0.2); c.stroke()
def j_hook(c, lt, d, t):
    sky(c, 'day', t); land(c, 'desert'); walls(c); procession(c, t)
def j_walls(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert'); walls(c)
    tag(c, "CERRADA", CX, 585, ramp(lt, 0.8, 0.3), 40)
def j_days(c, lt, d, t):
    sky(c, 'day', t); land(c, 'desert'); walls(c); procession(c, t)
    day = 1 + min(5, int(lt / max(0.1, d) * 6))
    stage_text(c, f"DÍA {day}", CX, 585, 64, (1, 0.88, 0.4))
def j_seven(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert'); walls(c)
    k = lt / max(0.1, d); procession(c, t, speed=150, blow=ramp(lt, d * 0.65, 0.3))
    stage_text(c, f"VUELTA {1 + min(6, int(k * 1.6 * 7))}" if k < 0.6 else "¡A GRITAR!", CX, 585, 64, (1, 0.88, 0.4))
def j_crazy(c, lt, d, t):
    sky(c, 'day', t); land(c, 'desert'); walls(c); procession(c, t, speed=60)
def j_verse(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night'); rays(c, CX, 380, 16, 1000, 0.2, t); walls(c, glow=0.8)
def j_fall(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert'); walls(c, fall=lt * 0.9, t=t); procession(c, t, speed=20, blow=1.0 - ramp(lt, 1.5, 0.5))
def j_end(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, CX, 560, 60); rays(c, CX, 560, 18, 1100, 0.22, t); land(c, 'desert'); walls(c, fall=3.0)
    person(c, CX, GY + 40, 1.1, robe=ISR, face=1, kneel=1.0, head_down=-0.6, glow=0.6, arms=((2.4, 0.2), (-2.4, -0.2)))
CFG = dict(id='v13', out='13 Le dieron un plan para ganar caminar en circulos.mp4', audio='v13.mp3', title=("Le dieron un plan para ganar una batalla:", "CAMINAR EN CÍRCULOS"),
  stickers=[("¿¡en silencio!?", 2, 2), ("parecía una locura", 4, 4)], verse_label="Hebreos 11:30",
  segs=[("Dios le dio a Josué un plan para conquistar Jericó… caminar en círculos.", 'j_hook'), ("Jericó tenía murallas enormes, y estaba bien cerrada. Nadie entraba, nadie salía.", 'j_walls'),
        ("Dios dijo: «den una vuelta a la ciudad cada día, durante seis días. En silencio».", 'j_days'), ("El séptimo día, siete vueltas. Y al final, que suenen las trompetas y que todo el pueblo grite.", 'j_seven'),
        ("Parecía una locura. Pero obedecieron.", 'j_crazy'), ("Hebreos, capítulo once, versículo treinta.", 'j_ref'),
        ("«Por fe cayeron los muros de Jericó con rodearlos siete días».", 'j_verse'), ("Y la muralla se vino abajo. No por la fuerza de ellos, sino por el poder de Dios.", 'j_fall'),
        ("Si hoy Dios te pide algo que no entendés, confiá en Él. Él sabe derribar tus murallas.", 'j_end')],
  scenes=dict(j_hook=j_hook, j_walls=j_walls, j_days=j_days, j_seven=j_seven, j_crazy=j_crazy, j_ref=j_verse, j_verse=j_verse, j_fall=j_fall, j_end=j_end), verse_scene='j_verse',
  tl='/home/claude/jose/v13_t.json')
if __name__ == '__main__':
    import prep_short as P
    m = sys.argv[1]
    if m == 'prep': P.prep('/home/claude/jose/v13.mp3', CFG['segs'], CFG['tl'], '/home/claude/jose/v13_fast.mp3', SP=1.06, PAUSE=0.32)
    elif m == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0] + [round((s['s'] + s['e']) / 2 + 0.4, 2) for s in T['segs']])
    else: render(CFG)
