import sys
sys.path.insert(0, '/home/claude/jose')
import pov
pov.VIDS['navword'] = dict(id='v22', out='22 Navidad significa.mp4', title=("Cada vez que decís \"Navidad\"…", "DECÍS NACIMIENTO"), verse_label="Lucas 2:11", stickers=[("¿sabías?", 0, 1)],
   segs=[("¿Sabías qué estás diciendo, en realidad, cada vez que decís Navidad?", 'noche_belen'),
         ("Navidad viene del latín nativitas, que significa nacimiento.", 'navlat'),
         ("O sea que Feliz Navidad es, literalmente: feliz nacimiento. ¿El nacimiento de quién?", 'pesebre'),
         ("El ángel lo dijo:", 'pesebre_luz'),
         ("«Que os ha nacido hoy, en la ciudad de David, un Salvador, que es Cristo el Señor».", 'pverso2'),
         ("Este año, cuando digas Feliz Navidad… acordate de quién nació.", 'pesebre_luz')], verse_scene='pverso2')
from engine import tag, ramp, CX
def navlat(c, lt, d, t):
    pov.V.S_belen(c, lt, d, t); tag(c, "NAVIDAD = NACIMIENTO", CX, 520, ramp(lt, 0.6, 0.4), 44)
def pverso2(c, lt, d, t):
    pov.V.S_pesebre_luz(c, lt, d, t); tag(c, "«OS HA NACIDO UN SALVADOR»", CX, 520, ramp(lt, 0.6, 0.4), 38)
_cfg = pov.cfg
def cfg(k):
    C = _cfg(k)
    if k == 'navword': C['scenes'] = dict(navlat=navlat, pverso2=pverso2)
    return C
pov.cfg = cfg
if __name__ == '__main__':
    import json
    m = sys.argv[1]; C = cfg('navword')
    if m == 'voz':
        from cruz import tts
        tts(' '.join(t.replace('«', '').replace('»', '') for t, _ in C['segs']), f"/home/claude/jose/{C['id']}_cruz.wav")
    elif m == 'prep':
        import prep_short as P
        P.prep(f"/home/claude/jose/{C['id']}_cruz.wav", C['segs'], C['tl'], f"/home/claude/jose/{C['id']}.wav", SP=1.04, PAUSE=0.30)
    elif m == 'test':
        T = json.load(open(C['tl'])); pov.test(C, [0.0] + [round((s['s'] + s['e']) / 2 + 0.3, 2) for s in T['segs']])
    else: pov.render(C)
