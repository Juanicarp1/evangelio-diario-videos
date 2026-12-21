import sys, json
sys.path.insert(0, '/home/claude/jose'); sys.path.insert(0, '/home/claude/navidad')
from engine import *
import video as V
SEGS = [("Es de noche. Estoy en el campo, cuidando las ovejas, como siempre.", 'pastores'),
        ("Somos pastores. Nadie nos tiene en cuenta.", 'pastores'),
        ("Y de golpe… el cielo se ilumina.", 'angel_pastores'),
        ("Es un ángel. Me tiemblan las piernas.", 'angel_pastores'),
        ("Y nos dice: «Que os ha nacido hoy, en la ciudad de David, un Salvador, que es Cristo el Señor».", 'coro'),
        ("Corremos a Belén… y ahí está. Un bebé, acostado en un pesebre.", 'pastores_pesebre'),
        ("De toda la gente del mundo, Dios eligió contárnoslo primero… a nosotros.", 'pesebre_luz')]

ROB = [(0.45, 0.35, 0.25), (0.35, 0.40, 0.30), (0.50, 0.30, 0.25)]
def p_campo(c, lt, d, t, ang=0.0):
    sky(c, 'night', t); hills(c, (0.06, 0.08, 0.12), GY - 20, 60, 1.0, 0.2); land(c, 'night')
    if ang > 0: rays(c, 1150, 520, 16, 1200, 0.28 * ang, t)
    for i, (x, y) in enumerate([(660, 60), (1240, 50), (1300, 75), (720, 80)]): V.sheep(c, x, GY + y, 0.8, t + i)
    c.set_source_rgba(1, 0.55, 0.15, 0.85 * (1 - 0.6 * ang)); c.arc(870, GY + 25, 18 + 4 * math.sin(t * 9), 0, 6.283); c.fill()
    for i, x in enumerate([740, 860, 990]):
        person(c, x, GY + 30, 0.95, robe=ROB[i], face=1, kneel=ang * 0.8, head_down=-0.4 * ang, shake=0.4 * ang, t=t)
    if ang > 0: V.angel(c, 1170, GY - 70 - 15 * math.sin(t * 2), 0.95, t, ang)
def p_angel(c, lt, d, t): p_campo(c, lt, d, t, ramp(lt, 0, 0.8))
def p_coro(c, lt, d, t):
    sky(c, 'night', t); rays(c, CX, 420, 16, 1300, 0.2, t); land(c, 'night')
    for i in range(10):
        x = 660 + (i % 5) * 150 + (i // 5) * 75; y = 500 + (i // 5) * 90 + 10 * math.sin(t * 2 + i); k = ramp(lt, i * 0.12, 0.5)
        if k > 0:
            V.glowc(c, x, y, 60, 0.5 * k); c.set_source_rgba(1, 1, 0.95, k); c.arc(x, y - 22, 10, 0, 6.283); c.fill(); c.move_to(x - 15, y + 28); c.line_to(x, y - 12); c.line_to(x + 15, y + 28); c.close_path(); c.fill()
    for i, x in enumerate([800, 960, 1120]): person(c, x, GY + 30, 0.95, robe=ROB[i], face=1, kneel=0.8, head_down=-0.6)
SC = dict(pastores=p_campo, angel_pastores=p_angel, coro=p_coro)
CFG = dict(id='v17', out='17 POV pastor la noche que nacio Jesus.mp4', audio='v17.wav', title=("POV: sos un pastor la noche que…", "NACIÓ JESÚS"),
  stickers=[("Lucas 2", 0, 1)], verse_label="Lucas 2:11", segs=SEGS, scenes=SC, verse_scene='coro',
  tl='/home/claude/jose/v17_t.json', cta_audio='/home/claude/navidad/cta.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'voz':
        from cruz import tts
        tts(' '.join(t.replace('«', '').replace('»', '') for t, _ in SEGS), '/home/claude/jose/v17_cruz.wav')
    elif m == 'prep':
        import prep_short as P
        P.prep('/home/claude/jose/v17_cruz.wav', SEGS, CFG['tl'], '/home/claude/jose/v17.wav', SP=1.04, PAUSE=0.30)
    elif m == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0] + [round((s['s'] + s['e']) / 2 + 0.3, 2) for s in T['segs']] + [T['dur'] + 1.5])
    else: render(CFG)
