from engine import *
SAM_W = (0.60, 0.25, 0.32)
def woman(c, x, y=None, jar=1.0, **kw):
    y = GY + 30 if y is None else y
    p = person(c, x, y, 0.95, robe=SAM_W, female=True, beard=False, hair=(0.12, 0.08, 0.05), skin=SKIN_EG, **kw)
    if jar > 0:
        hx, hy = p['head']; c.set_source_rgba(0.72, 0.40, 0.22, jar)
        c.save(); c.translate(hx, hy - 48); c.scale(1, 1.2); c.arc(0, 0, 22, 0, 6.283); c.restore(); c.fill(); c.rectangle(hx - 9, hy - 86, 18, 14); c.fill()
    return p
def well(c, x, glow=0.0, t=0):
    if glow > 0:
        rays(c, x, GY - 60, 14, 700, 0.18 * glow, t, (0.75, 0.9, 1.0))
    c.set_source_rgb(0.55, 0.50, 0.45); c.rectangle(x - 110, GY - 90, 220, 110); c.fill()
    c.set_source_rgb(0.12, 0.10, 0.10); c.save(); c.translate(x, GY - 90); c.scale(1, 0.25); c.arc(0, 0, 110, 0, 6.283); c.restore(); c.fill()
    if glow > 0: c.set_source_rgba(0.6, 0.85, 1.0, glow); c.save(); c.translate(x, GY - 90); c.scale(1, 0.25); c.arc(0, 0, 100, 0, 6.283); c.restore(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(3)
    for r in range(3): c.move_to(x - 110, GY - 60 + r * 30); c.line_to(x + 110, GY - 60 + r * 30); c.stroke()
def noon(c, t):
    sky(c, 'famine', t); sun(c, CX + 40, 330, 60, (1, 0.85, 0.45)); land(c, 'desert')
    for x, h in ((600, 200), (1340, 240)):
        c.set_source_rgb(0.84, 0.72, 0.52); c.rectangle(x - 100, GY - h, 200, h); c.fill()
def s_hook(c, lt, d, t):
    noon(c, t); well(c, 1060, t=t)
    jesus(c, 1180, s=1.0, face=-1, kneel=0.5, glow=0.35, arms=((0.6, 0.6), (-0.3, -0.2)))
    woman(c, W(730, 860, lt, 0, d), face=1, step=t * 5 if lt < d else 0, head_down=0.6)
def s_noon(c, lt, d, t):
    noon(c, t)
    for i, x in enumerate((660, 760)): person(c, x, GY + 20, 0.8, robe=BRO[i + 2], face=1, mood=-1, arms=((0.3, 0.2), (-1.5, -0.1)))
    woman(c, W(1250, 1000, lt, 0, d), face=-1, step=t * 5, head_down=0.7)
def s_talk(c, lt, d, t):
    noon(c, t); well(c, 1000, t=t)
    k = ramp(lt, d * 0.45, 0.4)
    jesus(c, 1130, s=1.0, face=-1, kneel=0.5, glow=0.3, arms=((lerp(0.3, 1.2, k), 0.3), (-0.3, -0.2)))
    woman(c, 820, face=1, head_down=lerp(0.6, -0.2, k))
def s_life(c, lt, d, t):
    noon(c, t); well(c, 1000, t=t)
    jesus(c, 1130, s=1.0, face=-1, kneel=0.5, glow=0.4, arms=((1.0, 0.4), (-0.3, -0.2)))
    woman(c, 840, face=1, head_down=0.8, tears=ramp(lt, 0.5, 0.5), t=t)
def s_water(c, lt, d, t):
    noon(c, t); k = ramp(lt, 0.2, 1.2); well(c, CX, glow=k, t=t)
    jesus(c, 1120, s=1.0, face=-1, glow=0.5 * k, arms=((1.3 * k, 0.2), (-0.3, -0.2)))
    woman(c, 800, face=1, head_down=-0.4 * k, glow=0.3 * k)
def s_run(c, lt, d, t):
    noon(c, t); well(c, 1150, t=t)
    c.set_source_rgb(0.72, 0.40, 0.22); c.save(); c.translate(1020, GY - 10); c.scale(1, 1.2); c.arc(0, 0, 24, 0, 6.283); c.restore(); c.fill()
    woman(c, W(960, 620, lt, 0.2, d - 0.2), jar=0, face=-1, step=t * 12, arms=((2.4, 0.2), (-2.4, -0.2)))
    tag(c, "dejó su cántaro", CX, 480, ramp(lt, 0.5, 0.3))
def s_end(c, lt, d, t):
    sky(c, 'dusk', t); sun(c, CX, 560, 60); rays(c, CX, 560, 16, 1100, 0.2, t); land(c, 'desert'); well(c, 900, glow=0.5, t=t)
    jesus(c, 1060, s=1.05, face=-1, kneel=0.5, glow=0.6, arms=((1.2, 0.3), (-0.3, -0.2)))
CFG = dict(id='v9', out='9 La mujer mas juzgada del pueblo.mp4', audio='v9.mp3', title=("Era la mujer más juzgada del pueblo…", "JESÚS LA ESPERABA"),
  stickers=[("iba al mediodía, SOLA", 1, 1), ("le contó TODA su vida", 3, 3)], verse_label="Juan 4:14",
  segs=[("Era la mujer más juzgada del pueblo… y Jesús la estaba esperando.", 's_hook'), ("Iba a buscar agua al mediodía, con el sol más fuerte. Quizás, para no cruzarse con nadie.", 's_noon'),
        ("Pero ese día, había un hombre sentado junto al pozo. Y le habló.", 's_talk'), ("Le contó toda su vida… y aun así, no se fue.", 's_life'),
        ("Juan, capítulo cuatro, versículo catorce.", 's_ref'), ("«El que bebiere del agua que yo le daré, para siempre no tendrá sed».", 's_verse'),
        ("Esa mujer dejó su cántaro, y volvió corriendo al pueblo, a contarles a todos de Jesús.", 's_run'), ("Él no te espera cuando estás bien. Te espera en el pozo.", 's_end')],
  scenes=dict(s_hook=s_hook, s_noon=s_noon, s_talk=s_talk, s_life=s_life, s_ref=s_water, s_verse=s_water, s_run=s_run, s_end=s_end), verse_scene='s_verse',
  tl='/home/claude/jose/v9_t.json')
def W(x0, x1, lt, a, d): return lerp(x0, x1, ramp(lt, a, d))
if __name__ == '__main__':
    import prep_short as P
    m = sys.argv[1]
    if m == 'prep': P.prep('/home/claude/jose/v9.mp3', CFG['segs'], CFG['tl'], '/home/claude/jose/v9_fast.mp3', SP=1.06, PAUSE=0.32)
    elif m == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0] + [round((s['s'] + s['e']) / 2 + 0.3, 2) for s in T['segs']])
    else: render(CFG)
