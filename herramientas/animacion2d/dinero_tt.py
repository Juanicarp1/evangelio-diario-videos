import json, subprocess, sys
import dinero as D
from dinero import *
ORDER = [0, 4, 5, 6, 7]
GAP = 0.3
def make():
    T = json.load(open(D.CFG['tl'])); segs, parts, t = [], [], 0.0
    for n, k in enumerate(ORDER):
        s = T['segs'][k]; a, b = s['s'], s['e'] + 0.05
        parts.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,apad=pad_dur={GAP}[p{n}]")
        segs.append(dict(s=t, e=t + (s['e'] - a), text=s['text'], scene=s['scene'], gaps=[])); t += (b - a) + GAP
    fc = ";".join(parts) + ";" + "".join(f"[p{n}]" for n in range(len(ORDER))) + f"concat=n={len(ORDER)}:v=0:a=1[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", T['audio'], "-filter_complex", fc, "-map", "[o]", "/home/claude/jose/v15tt.mp3"], check=True)
    json.dump(dict(title='tt', audio='/home/claude/jose/v15tt.mp3', dur=segs[-1]['e'], segs=segs), open('/home/claude/jose/v15tt_t.json', 'w'))
CFG = dict(D.CFG, id='v15tt', out='15 TikTok Dinero.mp4', title=("¿Seguro que la Biblia dice esto?", "EL DINERO ES LA RAÍZ…"), stickers=[], tl='/home/claude/jose/v15tt_t.json')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'prep': make()
    elif m == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0, 0.5] + [round((s['s'] + s['e']) / 2 + 0.3, 2) for s in T['segs']])
    else: render(CFG)
