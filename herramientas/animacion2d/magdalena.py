from engine import *
def W(x0, x1, lt, a, d): return lerp(x0, x1, ramp(lt, a, d))
MAR = (0.55, 0.22, 0.32)
def maria(c, x, **kw): return person(c, x, kw.pop('y', GY + 30), kw.pop('s', 1.05), robe=MAR, hair=(0.30, 0.16, 0.08), beard=False, female=True, **kw)
def m_hook(c, lt, d, t):
    sky(c, 'dusk', t); hills(c, (0.55, 0.42, 0.30), GY - 30, 50, 1.1, 0.4); land(c, 'desert')
    maria(c, CX, face=1, head_down=0.4)
    tag(c, "PROSTITUTA", CX, 590, ramp(lt, 0.3, 0.3), 44); redx(c, CX, 575, 150, ramp(lt, 1.6, 0.5))
def m_sermon(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night')
    c.set_source_rgb(0.30, 0.24, 0.20); c.rectangle(700, GY - 80, 200, 80); c.fill()
    person(c, 800, GY - 60, 1.0, robe=(0.85, 0.82, 0.75), beard=True, face=1, arms=((W(0.3, 2.2, lt, 0.4, 0.6), 0.3), (-0.3, -0.2)))
    stage_text(c, "AÑO 591", 1120, 640, 64, (1, 0.88, 0.4), ramp(lt, 0.3, 0.4))
def m_free(c, lt, d, t):
    sky(c, 'day', t); land(c, 'green')
    k = ramp(lt, 0.6, d - 1.2)
    for i in range(7):
        a = (1 - min(1, max(0, k * 7 - i))) * 0.85
        if a > 0:
            x = CX + 70 + 60 * math.cos(i * 0.9 + t); y = GY - 200 + 50 * math.sin(i * 1.3 + t * 1.4)
            c.set_source_rgba(0.12, 0.08, 0.12, a); c.arc(x, y, 26, 0, 6.283); c.fill()
    jesus(c, CX - 120, face=1, arms=((0.3, 0.2), (-1.6, -0.3)))
    maria(c, CX + 90, face=-1, glow=0.6 * k, head_down=0.3 * (1 - k))
    stage_text(c, str(7 - int(min(7, k * 7))), CX + 300, 620, 80, (1, 0.88, 0.4), 1 - ramp(lt, d - 0.5, 0.4))
def m_follow(c, lt, d, t):
    sky(c, 'day', t); hills(c, (0.45, 0.6, 0.35), GY - 30, 50, 1.0, t * 0.05); land(c, 'green')
    off = (lt * 40) % 60
    jesus(c, 820 + off, face=1, step=t * 4)
    for i, x in enumerate([720, 640]): person(c, x + off, GY + 30, 0.95, robe=(0.4, 0.45, 0.6), face=1, step=t * 4 + i)
    maria(c, 980 + off, s=1.0, face=-1, step=t * 4 + 2, basket=True)
def m_cross(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'dry')
    cross(c, CX, GY - 10, 1.3)
    maria(c, CX + 110, kneel=1.0, head_down=0.6, tears=True, face=-1)
def m_tomb(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, CX - 250, 620, 50); land(c, 'green')
    k = ramp(lt, 0.6, 1.2)
    tomb(c, CX + 160, open_=1.0, light=0.5)
    maria(c, CX - 90, face=1, tears=k < 0.5)
    if k > 0: jesus(c, CX + 60, face=-1, glow=k)
    tag(c, "¡LA PRIMERA!", CX, 590, ramp(lt, d * 0.55, 0.3), 40)
def m_verse(c, lt, d, t):
    sky(c, 'dawn', t); rays(c, CX, 420, 18, 1100, 0.22, t); land(c, 'green')
    jesus(c, CX - 110, face=1, glow=0.7, arms=((0.3, 0.2), (-1.4, -0.4)))
    maria(c, CX + 100, face=-1, arms=((1.2, 0.5), (-0.3, -0.2)))
def m_end(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, CX, 560, 60); rays(c, CX, 560, 18, 1100, 0.22, t); land(c, 'green')
    maria(c, CX, face=1, glow=0.6, arms=((2.4, 0.2), (-2.4, -0.2)))
CFG = dict(id='v14', out='14 Maria Magdalena NO era prostituta.mp4', audio='v14.mp3', title=("La Biblia NUNCA dice que María Magdalena era…", "¿PROSTITUTA?"),
  stickers=[("¿de dónde salió?", 1, 1)], verse_label="Juan 20:16",
  segs=[("Te contaron que María Magdalena era una prostituta… pero la Biblia nunca lo dice.", 'm_hook'),
        ("Esa idea apareció casi seiscientos años después, en un sermón.", 'm_sermon'),
        ("Lo que sí dice la Biblia es que Jesús la liberó de siete demonios.", 'm_free'),
        ("Desde ese día, lo siguió a todas partes, y lo ayudaba con sus bienes.", 'm_follow'),
        ("Estuvo al pie de la cruz, cuando casi todos habían huido.", 'm_cross'),
        ("Y fue la primera persona que vio a Jesús resucitado.", 'm_tomb'),
        ("Juan, capítulo veinte, versículo dieciséis.", 'm_ref'),
        ("«Dícele Jesús: ¡María! Volviéndose ella, dícele: ¡Rabboni! que quiere decir, Maestro».", 'm_verse'),
        ("Jesús no te define por lo que dicen de vos. Te llama por tu nombre.", 'm_end')],
  scenes=dict(m_hook=m_hook, m_sermon=m_sermon, m_free=m_free, m_follow=m_follow, m_cross=m_cross, m_tomb=m_tomb, m_ref=m_verse, m_verse=m_verse, m_end=m_end), verse_scene='m_verse',
  tl='/home/claude/jose/v14_t.json')
if __name__ == '__main__':
    import prep_short as P
    m = sys.argv[1]
    if m == 'prep': P.prep('/home/claude/jose/v14.mp3', CFG['segs'], CFG['tl'], '/home/claude/jose/v14_fast.mp3', SP=1.06, PAUSE=0.32)
    elif m == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0] + [round((s['s'] + s['e']) / 2 + 0.4, 2) for s in T['segs']])
    else: render(CFG)
