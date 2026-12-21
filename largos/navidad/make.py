import sys, json, os, subprocess as SP, numpy as np, cv2
sys.path.insert(0, '/home/claude/jose'); sys.path.insert(0, '/home/claude/navidad')
import video
from engine import *
import render as RD, prep_short as P
from guion import P as PAR, GROUPS
SW_, SH_, FPS = 1920, 1080, 30
def audio():
    segs, parts, t = [], [], 0.0
    for g in GROUPS:
        i = ''.join(map(str, g)); p = [x for k in g for x in PAR[k]]
        P.prep(f'/home/claude/navidad/p{i}.wav', p, f'/home/claude/navidad/p{i}_t.json', f'/home/claude/navidad/p{i}_f.wav', SP=1.03, PAUSE=0.35)
        T = json.load(open(f'p{i}_t.json'))
        for s in T['segs']: segs.append(dict(s=s['s'] + t, e=s['e'] + t, text=s['text'], scene=s['scene'], gaps=[[a + t, b + t] for a, b in s.get('gaps', [])]))
        parts.append(f'p{i}_f.wav'); t += T['dur'] + 0.7
    fc = ''.join(f'[{i}:a]aresample=44100,apad=pad_dur=0.7[a{i}];' for i in range(len(parts))) + ''.join(f'[a{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[o]'
    SP.run(['ffmpeg', '-v', 'error', '-y'] + sum([['-i', p] for p in parts], []) + ['-filter_complex', fc, '-map', '[o]', '-ar', '44100', 'voz.wav'], check=True)
    json.dump(dict(title='nav', audio='/home/claude/navidad/voz.wav', dur=segs[-1]['e'], segs=segs), open('tl.json', 'w'))
    print('dur', round(segs[-1]['e'], 1))
def bursts(f):
    raw = SP.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 's16le', '-ac', '1', '-ar', '24000', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(float) / 32768; fr = 240; hits = []
    for k in range(0, len(a) - fr, fr):
        w = a[k:k + fr]; db = 20 * np.log10(np.sqrt((w ** 2).mean()) + 1e-9)
        prev = a[max(0, k - 2400):k]; pdb = 20 * np.log10(np.sqrt((prev ** 2).mean()) + 1e-9) if len(prev) else -99
        if db > -12 and pdb < -40:
            sp = np.abs(np.fft.rfft(w)); fq = np.fft.rfftfreq(fr, 1 / 24000)
            if (sp * fq).sum() / (sp.sum() + 1e-9) > 3500: hits.append(round(k / 24000, 2))
    return hits
VLAB = "Lucas 2:10-11 · RV1909"
def frame(T, t, CTA_AT):
    dur = T['dur']
    if t >= CTA_AT:
        st = RD.cta_stage(t); k = min(1, (t - CTA_AT) / 0.5)
        tb = RD.text_block([("Entrá en nuestro perfil", 76, RD.WHITE), ("y seguinos para saber más", 54, (235, 225, 210)), ("sobre la fe cristiana", 54, (235, 225, 210)), ("@evangeliodiario97", 44, RD.GOLD)], 1000, 'cta')
        RD.comp(st, tb, 460, 150, k); return st
    st, i = RD.stage_at(0, min(t, dur + 0.5), t)
    sg = T['segs'][i]
    if sg['scene'] == 'title':
        k = ease((t - 0.3) / 0.8)
        tb = RD.text_block([("EL NACIMIENTO", 120, RD.GOLD), ("DE JESÚS", 150, RD.WHITE), ("Lo que dice la Biblia", 52, (235, 225, 210))], 1300, 'navt')
        RD.comp(st, tb, 310, 300, k)
    else:
        hh = RD.text_block([("EL NACIMIENTO DE JESÚS", 36, RD.GOLD)], 900, 'navh'); RD.comp(st, hh, 20, 14, 0.9)
    for j in (i - 1, i):
        if j < 0: continue
        s = T['segs'][j]
        if j < i and t > T['segs'][i]['s'] - 0.1: continue
        if s['s'] - 0.1 <= t <= s['e'] + 0.5:
            a = min(1, (s['e'] + 0.5 - t) / 0.3)
            ph = RD.caption_img(s, t, 1440, 52); RD.comp(st, ph, (SW_ - ph.shape[1]) // 2, SH_ - ph.shape[0] - 40, a)
            if s['scene'] == 'verse':
                lab = RD.text_block([(VLAB, 48, RD.GOLD)], 900, 'vlab'); RD.comp(st, lab, 510, SH_ - ph.shape[0] - 120, a)
    return st
def render(test=False):
    T = json.load(open('tl.json')); RD.TL = [T]
    CTA_AT = T['dur'] + 0.8; cta_d = float(SP.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'cta.wav'])); TOTAL = CTA_AT + cta_d + 1.2
    if test:
        ts = [0.5] + [round((s['s'] + s['e']) / 2, 2) for s in T['segs'][::2]] + [CTA_AT + 1]
        ims = [cv2.resize(frame(T, x, CTA_AT), (480, 270)) for x in ts]
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite('chk.png', np.vstack([np.hstack(ims[k:k + 4]) for k in range(0, len(ims), 4)])); return
    out = '/home/claude/navidad/El nacimiento de Jesus.mp4'
    p = SP.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', str(FPS), '-i', '-', '-i', T['audio'], '-i', 'cta.wav',
                  '-filter_complex', f'[1:a]aresample=44100[a0];[2:a]aresample=44100,afade=t=in:d=0.05,adelay={int((CTA_AT+0.3)*1000)}|{int((CTA_AT+0.3)*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0,apad[o]',
                  '-map', '0:v', '-map', '[o]', '-t', f'{TOTAL:.2f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', out + '.tmp.mp4'], stdin=SP.PIPE)
    for k in range(int(TOTAL * FPS)):
        p.stdin.write(frame(T, k / FPS, CTA_AT).tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    os.replace(out + '.tmp.mp4', out); print('ok', round(TOTAL, 1))
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'audio': audio(); print('ruidos:', bursts('voz.wav'))
    elif m == 'test': render(True)
    else: render()
