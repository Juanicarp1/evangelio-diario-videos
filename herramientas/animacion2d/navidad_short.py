import sys, json, subprocess as SP
sys.path.insert(0, '/home/claude/jose'); sys.path.insert(0, '/home/claude/navidad')
from engine import *
import video as V
T0 = json.load(open('/home/claude/navidad/tl.json'))
segs = T0['segs'][26:32]
a, b = segs[0]['s'] - 0.12, segs[-1]['e'] + 0.45
SP.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', '/home/claude/navidad/voz.wav', '-af', 'afade=t=in:d=0.03,areverse,afade=t=in:d=0.15,areverse', '-ar', '44100', '/home/claude/jose/nav_s.wav'], check=True)
sc = {'pregunta': 'pesebre_luz'}
out = [dict(s=s['s'] - a, e=s['e'] - a, text=s['text'], scene=sc.get(s['scene'], s['scene']), gaps=[[x - a, y - a] for x, y in s.get('gaps', [])]) for s in segs]
json.dump(dict(title='navs', audio='/home/claude/jose/nav_s.wav', dur=out[-1]['e'], segs=out), open('/home/claude/jose/navs_t.json', 'w'))
CFG = dict(id='navs', out='16 Jesus no vino solo a ser un bebe.mp4', audio='nav_s.wav', title=("Jesús no vino solo a ser…", "UN BEBÉ EN UN PESEBRE"),
  stickers=[("¿para qué vino?", 2, 3)], verse_label="Mateo 1:21", segs=[], scenes={}, verse_scene='__none__',
  tl='/home/claude/jose/navs_t.json', cta_audio='/home/claude/navidad/cta.wav')
if __name__ == '__main__':
    if sys.argv[1] == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0] + [round((s['s'] + s['e']) / 2, 2) for s in T['segs']] + [T['dur'] + 1.5])
    else: render(CFG)
