from engine import *
import subprocess as SP
def W(x0, x1, lt, a, d): return lerp(x0, x1, ramp(lt, a, d))
def pile(c, x, y, n, t, a=1.0): coins(c, x, y, n, t, a)
def d_hook(c, lt, d, t):
    sky(c, 'day', t); land(c, 'green')
    pile(c, CX, GY - 10, 28, t)
    for k in range(10):
        y = (lt * 900 + k * 137) % 520 + 460; x = 660 + (k * 97) % 600
        c.set_source_rgba(1, 0.85, 0.3, 0.9); c.arc(x, y, 14, 0, 6.283); c.fill()
    tag(c, "«EL DINERO ES LA RAÍZ»", CX, 590, ramp(lt, 0.3, 0.3), 36); redx(c, CX, 578, 170, ramp(lt, d * 0.7, 0.5))
def d_quote(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    for i, x in enumerate([720, 860, 1060, 1200]):
        person(c, x, GY + 30, 0.95, robe=[(0.4, 0.45, 0.6), (0.6, 0.4, 0.3), (0.35, 0.5, 0.4), (0.55, 0.3, 0.45)][i], face=1 if x < CX else -1, arms=((0.3 + 0.8 * abs(math.sin(t * 3 + i)), 0.3), (-0.3, -0.2)))
    for i, x in enumerate([760, 900, 1020, 1160]):
        bubble(c, x - 40, 520 + 10 * math.sin(t * 2 + i), 90, 50, ramp(lt, 0.2 * i, 0.3))
def d_paul(c, lt, d, t):
    sky(c, 'day', t); wall_room(c) if 'wall_room' in globals() else None; land(c, 'desert')
    person(c, 860, GY + 30, 1.05, robe=(0.5, 0.35, 0.25), face=1, arms=((1.0, 0.8), (-0.3, -0.2)))
    c.set_source_rgb(0.93, 0.88, 0.75); c.rectangle(960, GY - 150, 180, 120); c.fill()
    c.set_source_rgba(0.3, 0.2, 0.1, 0.8); c.set_line_width(4)
    for k in range(int(5 * ramp(lt, 0.2, d - 0.4))): c.move_to(980, GY - 125 + k * 20); c.line_to(1120, GY - 125 + k * 20); c.stroke()
def d_verse(c, lt, d, t):
    sky(c, 'night', t); rays(c, CX, 420, 16, 1000, 0.18, t); land(c, 'night')
    heart(c, CX, 640, 70 + 4 * math.sin(t * 3))
    pile(c, CX, GY - 10, 21, t, 0.9)
def d_heart(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    pile(c, CX + 110, GY - 10, 14, t)
    person(c, CX - 120, GY + 30, 1.05, robe=(0.45, 0.4, 0.55), face=1, arms=((1.4, 1.2), (1.2, 1.0)))
    c.set_source_rgba(0.95, 0.2, 0.2, 0.8 * ramp(lt, 0.8, 0.5)); c.set_line_width(5)
    c.move_to(CX - 60, GY - 150); c.curve_to(CX, GY - 230, CX + 60, GY - 120, CX + 100, GY - 60); c.stroke()
def d_slave(c, lt, d, t):
    sky(c, 'day', t); land(c, 'green')
    person(c, 820, GY + 30, 1.0, robe=(0.6, 0.4, 0.3), face=1, arms=((1.2, 1.0), (1.0, 0.9)), shake=0.3)
    pile(c, 900, GY - 10, 3, t)
    person(c, 1100, GY + 30, 1.0, robe=(0.35, 0.5, 0.4), face=-1, arms=((2.2, 0.2), (-2.2, -0.2)))
    pile(c, 1050, GY - 10, 21, t)
    tag(c, "POCO", 860, 600, ramp(lt, 0.3, 0.3), 32); tag(c, "MUCHO", 1080, 600, ramp(lt, d * 0.5, 0.3), 32)
def d_end(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, CX, 560, 60); rays(c, CX, 560, 18, 1100, 0.22, t); land(c, 'green')
    person(c, CX, GY + 30, 1.1, robe=(0.45, 0.4, 0.55), face=1, glow=0.6, arms=((2.4, 0.2), (-2.4, -0.2)))
    heart(c, CX, 500, 40, a=ramp(lt, 0.5, 0.5))
SEGS = [("Seguro escuchaste que el dinero es la raíz de todos los males… pero la Biblia no dice eso.", 'd_hook'),
        ("Es una de las frases más citadas… y más mal citadas.", 'd_quote'),
        ("Pablo le escribió a Timoteo algo muy distinto.", 'd_paul'),
        ("Primera de Timoteo, capítulo seis, versículo diez.", 'd_ref'),
        ("«Porque el amor del dinero es la raíz de todos los males».", 'd_verse'),
        ("El problema no son las monedas. Es cuando el corazón se aferra a ellas.", 'd_heart'),
        ("Se puede tener poco y amarlo demasiado… o tener mucho y no ser esclavo de nada.", 'd_slave'),
        ("Porque donde está tu tesoro, ahí va a estar tu corazón.", 'd_end')]
CFG = dict(id='v15', out='15 El dinero NO es la raiz de todos los males.mp4', audio='v15.mp3', title=("La Biblia NUNCA dijo que el dinero es…", "LA RAÍZ DE TODO MAL"),
  stickers=[("¿y entonces qué dice?", 2, 2)], verse_label="1 Timoteo 6:10",
  segs=SEGS, scenes=dict(d_hook=d_hook, d_quote=d_quote, d_paul=d_paul, d_ref=d_verse, d_verse=d_verse, d_heart=d_heart, d_slave=d_slave, d_end=d_end), verse_scene='d_verse',
  tl='/home/claude/jose/v15_t.json')
def voice_cruz():
    import prep_short as P
    sys.path.insert(0, '/home/claude/jose'); from cruz import tts
    tts(' <short pause> '.join(t.replace('«','').replace('»','') for t, _ in SEGS), '/home/claude/jose/v15_cruz.wav')
    P.prep('/home/claude/jose/v15_cruz.wav', SEGS, CFG['tl'], '/home/claude/jose/v15_fast.mp3', SP=1.04, PAUSE=0.30)
def voice():
    parts, segs, t = [], [], 0.0
    for i, (txt, sc) in enumerate(SEGS):
        f = f'/home/claude/jose/v15_{i}.mp3'
        SP.run(['python3', '/home/claude/jose/tomas.py', txt.replace('«', '').replace('»', ''), f, '+4%'], check=True)
        dur = float(SP.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
        segs.append(dict(s=t, e=t + dur, text=txt, scene=sc, gaps=[])); parts.append(f); t += dur + 0.30
    fc = ''.join(f'[{i}:a]apad=pad_dur=0.30[a{i}];' for i in range(len(parts))) + ''.join(f'[a{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=0:a=1[o]'
    SP.run(['ffmpeg', '-v', 'error', '-y'] + sum([['-i', p] for p in parts], []) + ['-filter_complex', fc, '-map', '[o]', '-ar', '44100', '/home/claude/jose/v15_fast.mp3'], check=True)
    json.dump(dict(title='v15', audio='/home/claude/jose/v15_fast.mp3', dur=segs[-1]['e'], segs=segs), open(CFG['tl'], 'w'))
    print('dur', round(segs[-1]['e'], 1))
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'prep': voice()
    elif m == 'cruz': voice_cruz()
    elif m == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0] + [round((s['s'] + s['e']) / 2 + 0.3, 2) for s in T['segs']])
    else: render(CFG)
