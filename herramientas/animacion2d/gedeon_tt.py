import json, subprocess, sys
from gedeon import *
import gedeon as G
ORDER = [9, 0, 3, 4, 8, 7]
SCN = {9: 'g_300', 0: 'g_hook', 3: 'g_fear', 4: 'g_ten', 8: 'g_night', 7: 'g_verse'}
GAP = 0.35
def make():
    T = json.load(open('/home/claude/jose/v12_t.json'))
    segs, parts, t = [], [], 0.0
    for n, k in enumerate(ORDER):
        s = T['segs'][k]; a, b = s['s'], s['e'] + 0.08
        parts.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,apad=pad_dur={GAP}[p{n}]")
        off = t - a
        segs.append(dict(s=t, e=t + (s['e'] - a), text=s['text'], scene=SCN[k], gaps=[[g0 + off, g1 + off] for g0, g1 in s.get('gaps', [])]))
        t += (b - a) + GAP
    fc = ";".join(parts) + ";" + "".join(f"[p{n}]" for n in range(len(ORDER))) + f"concat=n={len(ORDER)}:v=0:a=1[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/home/claude/jose/v12_fast.mp3", "-filter_complex", fc, "-map", "[o]", "/home/claude/jose/v12tt.mp3"], check=True)
    json.dump(dict(title='tt', audio='/home/claude/jose/v12tt.mp3', dur=segs[-1]['e'], segs=segs), open('/home/claude/jose/v12tt_t.json', 'w'))
CFG = dict(G.CFG, id='v12tt', out='12 TikTok Gedeon 300.mp4', title=("¿Sentís que tenés muy poco?", "DIOS GANÓ CON 300"),
           stickers=[("¿¡demasiados!?", 1, 1)], tl='/home/claude/jose/v12tt_t.json')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'prep': make()
    elif m == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0, 0.5] + [round((s['s'] + s['e']) / 2 + 0.3, 2) for s in T['segs']])
    else: render(CFG)
