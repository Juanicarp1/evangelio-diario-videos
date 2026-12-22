import sys, json, subprocess as SP, numpy as np, wave, math
sys.path.insert(0, '/home/claude/hoy'); sys.path.insert(0, '/home/claude/jose')
import bg, cairocffi as cairo
from bg import ease, fade, wrap, text_c, W, H, FPS
import guiones as G
SR = 44100
gold, cream = (1.0, 0.85, 0.52), (1.0, 0.97, 0.9)
def audio(V):
    import prep_short as P
    segs = [(s[0], 'x') for s in V['segs']]
    P.prep(f"/home/claude/hoy/{V['id']}_cruz.wav", segs, f"/home/claude/hoy/{V['id']}_t.json", f"/home/claude/hoy/{V['id']}_v.wav", SP=1.0, PAUSE=0.32)
    T0 = json.load(open(f"/home/claude/hoy/{V['id']}_t.json")); T = T0['dur'] + V['T_extra']
    raw = SP.run(['ffmpeg', '-v', 'error', '-i', f"/home/claude/hoy/{V['id']}_v.wav", '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'], capture_output=True).stdout
    voice = np.zeros(int(SR * T)); v = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; voice[:len(v)] = v[:len(voice)]
    rev = np.zeros_like(voice)
    for d, g in [(0.031, .25), (0.047, .2), (0.071, .15), (0.113, .1)]:
        k = int(d * SR); rev[k:] += voice[:-k] * g
    voice = voice + rev * 0.35; voice /= np.abs(voice).max() + 1e-9; voice *= 0.85
    tt = np.arange(len(voice)) / SR; note = lambda n: 440 * 2 ** ((n - 69) / 12)
    chords = [[48, 55, 60, 64], [45, 52, 57, 64], [41, 48, 57, 65], [43, 50, 59, 62]]; music = np.zeros_like(voice); seg = 5.0
    for ci in range(int(T / seg) + 1):
        ch = chords[ci % 4]; a = int(ci * seg * SR); b = min(len(voice), int((ci + 1) * seg * SR + 1.5 * SR))
        if a >= b: continue
        x = tt[a:b] - tt[a]; env = np.minimum(1, x / 1.2) * np.minimum(1, np.maximum(0, (b - a) / SR - x) / 1.5)
        music[a:b] += sum(np.sin(2 * np.pi * note(n) * x) * 0.5 + np.sin(2 * np.pi * note(n) * 1.003 * x) * 0.5 for n in ch) * env
    music /= np.abs(music).max(); music *= np.minimum(1, tt / 1.0) * np.minimum(1, (T - tt) / 1.5)
    mix = voice + music * 0.12; mix /= max(1, np.abs(mix).max() / 0.95)
    with wave.open(f"/home/claude/hoy/{V['id']}_mix.wav", 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    print('T', round(T, 2))
def plan(V):
    T0 = json.load(open(f"/home/claude/hoy/{V['id']}_t.json")); T = T0['dur'] + V['T_extra']
    S = [dict(s=a['s'], e=a['e'], text=b[0], role=b[1], data=b[2]) for a, b in zip(T0['segs'], V['segs'])]
    blocks, cur = [], None
    for s in S:
        if s['role'] in ('hook', 'ref', 'msg'):
            cur = dict(kind=s['role'], s=s['s'], label=s['data'] or s['text'], verses=[]); blocks.append(cur)
        else: cur['verses'].append(s)
    for i, b in enumerate(blocks): b['end'] = blocks[i + 1]['s'] if i + 1 < len(blocks) else T + 5
    blocks[0]['s'] = -1
    return T, blocks
def frame(V, T, blocks, t):
    surf, ctx = bg.background(t * 30 / max(T, 1) if False else t)
    for b in blocks:
        a = fade(t, b['s'] - 0.05, b['end'] - 0.25, 0.35) if b['s'] > 0 else (1 - ease((t - b['end'] + 0.25) / 0.35))
        if a <= 0: continue
        if b['kind'] == 'hook':
            ctx.select_font_face(bg.SERIF, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ls = wrap(ctx, b['label'].upper(), 104, 960); y = 760 - (len(ls) - 1) * 64
            for ln in ls: text_c(ctx, ln, y, 104, gold if 'NO' in ln.split() or 'NO DAS' in ln else cream, a, cairo.FONT_WEIGHT_BOLD); y += 128
        elif b['kind'] == 'ref':
            text_c(ctx, b['label'].upper(), 340, 82, gold, a, cairo.FONT_WEIGHT_BOLD, rise=25)
            text_c(ctx, "Reina-Valera 1909", 405, 36, cream, a * 0.8, slant=cairo.FONT_SLANT_ITALIC)
            y = 540
            for v in b['verses']:
                va = ease((t - v['s'] + 0.15) / 0.45) * a
                for ln in wrap(ctx, v['text'], 72, 960): text_c(ctx, ln, y, 72, cream, va, rise=22); y += 90
                y += 14
        else:
            ctx.select_font_face(bg.SERIF, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ls = wrap(ctx, b['label'], 84, 920); y = 640 - (len(ls) - 1) * 52
            for ln in ls: text_c(ctx, ln, y, 84, cream, a, cairo.FONT_WEIGHT_BOLD, rise=30); y += 104
            text_c(ctx, "Soli Deo Gloria", y + 50, 60, gold, ease((t - b['s'] - 1.5) / 0.6), slant=cairo.FONT_SLANT_ITALIC)
    ga = 1 - ease((t - (T - 0.6)) / 0.6)
    if ga < 1: ctx.set_source_rgba(0, 0, 0, 1 - ga); ctx.paint()
    return surf
if __name__ == '__main__':
    V = getattr(G, sys.argv[1]); m = sys.argv[2]
    if m == 'voz':
        from cruz import tts
        tts(' '.join(s[0] for s in V['segs']), f"/home/claude/hoy/{V['id']}_cruz.wav")
    elif m == 'audio': audio(V)
    elif m == 'test':
        T, B = plan(V); import cv2
        ts = [0.0] + [b['s'] + 0.9 for b in B[1:]] + [b['verses'][-1]['e'] for b in B if b['verses']]
        ims = []
        for x in sorted(ts):
            s = frame(V, T, B, max(0, x)); s.flush(); a = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(H, W, 4)[:, :, :3]
            ims.append(cv2.resize(a, (270, 480)))
        cv2.imwrite(f"/home/claude/hoy/chk_{V['id']}.png", np.hstack(ims))
    else:
        T, B = plan(V); out = f"/home/claude/hoy/{V['id']}.mp4"
        ff = SP.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"/home/claude/hoy/{V['id']}_mix.wav",
                       "-c:v", "libx264", "-crf", "21", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out + '.tmp.mp4'], stdin=SP.PIPE)
        for i in range(int(T * FPS)):
            s = frame(V, T, B, i / FPS); s.flush(); ff.stdin.write(bytes(s.get_data()))
        ff.stdin.close(); assert ff.wait() == 0
        import os; os.replace(out + '.tmp.mp4', out); print('ok', round(T, 1))
