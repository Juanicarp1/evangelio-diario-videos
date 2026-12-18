import sys, os, json, math, subprocess, numpy as np, cairocffi as cairo
sys.path.insert(0, '/home/claude/jose')
from lib import *
import scenes as S
from PIL import Image, ImageDraw

TL = json.load(open('/home/claude/jose/timeline.json'))
FPS = 30
CARD = 2.2          # chapter card before chapters 2-4
CTA = 5.0
CH_NAMES = ["El favorito", "Esclavo y preso", "Los sueños del faraón", "Frente a sus hermanos"]

def to_pm(im):
    a = np.asarray(im).astype(np.float32); al = a[..., 3:4] / 255
    out = np.empty((im.height, im.width, 4), np.float32)
    out[..., :3] = a[..., [2, 1, 0]] * al; out[..., 3] = al[..., 0]
    return out

def comp(bg, pm, x, y, alpha=1.0):
    if alpha <= 0: return
    h, w = pm.shape[:2]
    H, W = bg.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    src = pm[y0 - y:y1 - y, x0 - x:x1 - x]
    reg = bg[y0:y1, x0:x1].astype(np.float32)
    A = src[..., 3:4] * alpha
    bg[y0:y1, x0:x1] = np.clip(reg * (1 - A) + src[..., :3] * alpha, 0, 255).astype(np.uint8)

# ---------- word timing ----------
def word_times(seg):
    words = seg['text'].split()
    a, b = seg['s'], seg['e']
    iv = []; cur = a
    for g0, g1 in seg['gaps']:
        iv.append((cur, g0)); cur = g1
    iv.append((cur, b))
    tot = sum(max(0.01, y - x) for x, y in iv)
    lens = [len(w) + 1 for w in words]; L = sum(lens); out = []; acc = 0
    for l in lens:
        p = acc / L * tot; acc += l
        for x, y in iv:
            dd = max(0.01, y - x)
            if p <= dd: out.append(x + p); break
            p -= dd
        else: out.append(iv[-1][1])
    return words, out

_lay = {}
def caption_img(seg, tt, maxw, fsize, back=True, col=(255, 255, 255), hi=(245, 205, 120)):
    key = (id(seg), maxw, fsize)
    f = font(fsize, 650)
    if key not in _lay:
        words, times = word_times(seg)
        d = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
        lines, cur = [], []
        for w in words:
            if d.textlength(' '.join(cur + [w]), font=f) > maxw and cur: lines.append(cur); cur = [w]
            else: cur.append(w)
        if cur: lines.append(cur)
        lh = int(fsize * 1.22); pos = []; W = maxw + 80
        for li, ln in enumerate(lines):
            lw = d.textlength(' '.join(ln), font=f); x = (W - lw) / 2
            for w in ln: pos.append((x, 22 + li * lh, w)); x += d.textlength(w + ' ', font=f)
        _lay[key] = (pos, times, W, 22 + len(lines) * lh + 22)
    pos, times, W, H = _lay[key]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if back: d.rounded_rectangle((0, 0, W - 1, H - 1), 28, fill=(8, 10, 22, 150))
    for (x, y, w), tw in zip(pos, times):
        a = ease((tt - tw + 0.05) / 0.15)
        if a <= 0: continue
        k = 1 - ease((tt - tw - 0.35) / 0.3)
        c = tuple(int(lerp(col[i], hi[i], k)) for i in range(3))
        dy = int(6 * (1 - a))
        d.text((x + 3, y + 3 + dy), w, font=f, fill=(0, 0, 0, int(150 * a)))
        d.text((x, y + dy), w, font=f, fill=c + (int(255 * a),))
    return to_pm(im)

_txt = {}
def text_block(lines, width, key):
    if key in _txt: return _txt[key]
    hs = [int(sz * 1.25) for _, sz, _ in lines]
    im = Image.new('RGBA', (width, sum(hs) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 10
    for (t, sz, col), h in zip(lines, hs):
        f = font(sz, 700); w = d.textlength(t, font=f)
        for ox, oy in ((3, 3), (0, 3), (3, 0)): d.text(((width - w) / 2 + ox, y + oy), t, font=f, fill=(0, 0, 0, 170))
        d.text(((width - w) / 2, y), t, font=f, fill=tuple(col) + (255,)); y += h
    _txt[key] = to_pm(im); return _txt[key]

GOLD = (240, 200, 110); WHITE = (255, 255, 255)

# ---------- stage ----------
def draw_scene(name, lt, d, t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH); c = cairo.Context(s)
    S.SCENES[name](c, lt, d, t)
    return np.ndarray((SH, SW, 4), np.uint8, s.get_data())[..., :3].copy()

def stage_at(ch, tt, t):
    segs = TL[ch]['segs']
    bnd = [sg['s'] - 0.25 for sg in segs] + [1e9]
    i = 0
    while i + 1 < len(segs) and tt >= bnd[i + 1]: i += 1
    def render(j):
        sg = segs[j]; d = (bnd[j + 1] if j + 1 < len(segs) else TL[ch]['dur'] + 1.0) - sg['s']
        return draw_scene(sg['scene'], tt - sg['s'], d, t)
    img = render(i)
    if i > 0 and tt < bnd[i] + 0.2:
        k = (tt - (bnd[i] - 0.2)) / 0.4
        if k < 1: img = (render(i - 1).astype(np.float32) * (1 - ease(k)) + img.astype(np.float32) * ease(k)).astype(np.uint8)
    if i + 1 < len(segs) and tt > bnd[i + 1] - 0.2:
        k = (tt - (bnd[i + 1] - 0.2)) / 0.4
        img = (img.astype(np.float32) * (1 - ease(k)) + render(i + 1).astype(np.float32) * ease(k)).astype(np.uint8)
    return img, i

def cta_stage(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH); c = cairo.Context(s)
    sky(c, 'dawn', t); sun(c, CX, GY - 120, 80); rays(c, CX, GY - 120, 18, 1300, 0.18, t)
    hills(c, (0.08, 0.05, 0.07), GY + 20, 120, 2.0, 0.0); cross(c, CX, GY - 60, 1.0)
    return np.ndarray((SH, SW, 4), np.uint8, s.get_data())[..., :3].copy()

CX = 960
def make_h(stage, overlays):
    fr = stage.copy()
    for pm, x, y, a in overlays.get('h', []): comp(fr, pm, x, y, a)
    return fr

def make_v(stage, overlays):
    crop = stage[:, 420:1500]
    top = np.repeat(crop[:1], 330, axis=0)
    bot_row = crop[-1:].astype(np.float32)
    grad = np.linspace(1.0, 0.25, 510)[:, None, None]
    bot = (np.repeat(bot_row, 510, axis=0) * grad).astype(np.uint8)
    fr = np.concatenate([top, crop, bot], axis=0)
    for pm, x, y, a in overlays.get('v', []): comp(fr, pm, x, y, a)
    return fr

def frame(ch, t_local, with_card, with_cta):
    """t_local: time from start of this chapter clip"""
    ov = {'h': [], 'v': []}
    off = CARD if with_card else 0.0
    tt = t_local - off
    dur = TL[ch]['dur']
    if with_cta and tt > dur + 0.6:
        st = cta_stage(t_local); k = min(1, (tt - dur - 0.6) / 0.5)
        tb = text_block([("Entrá en nuestro perfil", 76, WHITE), ("y seguinos para saber más", 54, (235, 225, 210)), ("sobre la fe cristiana", 54, (235, 225, 210)), ("@evangeliodiario97", 44, GOLD)], 1000, 'cta')
        ov['h'].append((tb, 460, 150, k)); ov['v'].append((tb, 40, 560, k))
        return make_h(st, ov), make_v(st, ov)
    if tt < 0:  # chapter card
        st, _ = stage_at(ch, 0.0, t_local)
        st = (st.astype(np.float32) * 0.45).astype(np.uint8)
        k = min(1, (t_local) / 0.4, (off - t_local) / 0.3)
        tb = text_block([(f"CAPÍTULO {ch + 1}", 64, GOLD), (CH_NAMES[ch], 110, WHITE)], 1300, f'card{ch}')
        ov['h'].append((tb, 310, 400, k)); ov['v'].append((tb, -110, 760, k))
        return make_h(st, ov), make_v(st, ov)
    st, i = stage_at(ch, min(tt, dur + 0.6), t_local)
    seg = TL[ch]['segs'][i]
    # title overlay
    if seg['scene'] == 'title':
        k = ease((tt - seg['s'] + 0.2) / 0.5)
        tb = text_block([("JOSÉ", 170, GOLD), ("de esclavo a gobernador", 84, WHITE)], 1300, 'title')
        ov['h'].append((tb, 310, 170, k)); ov['v'].append((tb, -110, 380, k))
    # header
    hv = text_block([("JOSÉ · de esclavo a gobernador", 46, GOLD), (f"Cap. {ch + 1}: {CH_NAMES[ch]}", 40, (235, 225, 210))], 1000, f'hv{ch}')
    ov['v'].append((hv, 40, 120, 1.0))
    hh = text_block([(f"JOSÉ · Cap. {ch + 1}: {CH_NAMES[ch]}", 36, GOLD)], 900, f'hh{ch}')
    ov['h'].append((hh, 20, 14, 0.9))
    # captions for current (and previous fading) segment
    for j in (i - 1, i):
        if j < 0: continue
        sg = TL[ch]['segs'][j]
        if sg['s'] - 0.1 <= tt <= sg['e'] + 0.5:
            a = min(1, (sg['e'] + 0.5 - tt) / 0.3)
            if j < i and tt > TL[ch]['segs'][i]['s'] - 0.1: continue
            ph = caption_img(sg, tt, 1440, 52); ov['h'].append((ph, (SW - ph.shape[1]) // 2, SH - ph.shape[0] - 40, a))
            pv = caption_img(sg, tt, 920, 60); ov['v'].append((pv, (1080 - pv.shape[1]) // 2, 1450, a))
            if sg['scene'] == 'verse':
                lab = text_block([("Génesis 50:20 · RV1909", 48, GOLD)], 900, 'vlab')
                ov['h'].append((lab, 510, SH - ph.shape[0] - 120, a)); ov['v'].append((lab, 90, 1380, a))
    return make_h(st, ov), make_v(st, ov)

def run(ch, test_ts=None):
    with_card = ch > 0; with_cta = ch == len(TL) - 1
    off = CARD if with_card else 0.0
    total = off + TL[ch]['dur'] + (0.6 + CTA if with_cta else 0.6)
    if test_ts is not None:
        import cv2
        hs, vs = [], []
        for t in test_ts:
            h, v = frame(ch, t, with_card, with_cta)
            hs.append(cv2.resize(h, (480, 270))); vs.append(cv2.resize(v, (270, 480)))
        cv2.imwrite(f'/home/claude/jose/chk_h{ch + 1}.png', np.vstack([np.hstack(hs[i:i + 4]) if len(hs[i:i + 4]) == 4 else np.hstack(hs[i:i + 4] + [np.zeros_like(hs[0])] * (4 - len(hs[i:i + 4]))) for i in range(0, len(hs), 4)]))
        cv2.imwrite(f'/home/claude/jose/chk_v{ch + 1}.png', np.hstack(vs))
        return
    n = ch + 1
    aud = f"[1:a]aresample=44100,adelay={int(off * 1000)}|{int(off * 1000)},apad[a0]"
    inputs = ["-i", TL[ch]['audio']]
    if with_cta:
        cs = off + TL[ch]['dur'] + 0.9
        inputs += ["-i", "/home/claude/w2/cta.mp3"]
        aud = f"[1:a]aresample=44100,adelay={int(off*1000)}|{int(off*1000)}[a0];[2:a]aresample=44100,adelay={int(cs*1000)}|{int(cs*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0,apad[aout]"
    else:
        aud = aud.replace('[a0]', '[aout]')
    def enc(size, out):
        return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", size, "-r", str(FPS), "-i", "-"] + inputs +
                                ["-filter_complex", aud, "-map", "0:v", "-map", "[aout]", "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                                 "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", out], stdin=subprocess.PIPE)
    ph = enc("1920x1080", f"/home/claude/jose/ch{n}_h.tmp.mp4"); pv = enc("1080x1920", f"/home/claude/jose/ch{n}_v.tmp.mp4")
    N = int(round(total * FPS))
    for k in range(N):
        h, v = frame(ch, k / FPS, with_card, with_cta)
        ph.stdin.write(h.tobytes()); pv.stdin.write(v.tobytes())
        if k % 300 == 0: print(n, k, N, flush=True)
    for p in (ph, pv): p.stdin.close(); p.wait(); assert p.returncode == 0
    os.replace(f"/home/claude/jose/ch{n}_h.tmp.mp4", f"/home/claude/jose/ch{n}_h.mp4")
    os.replace(f"/home/claude/jose/ch{n}_v.tmp.mp4", f"/home/claude/jose/ch{n}_v.mp4")
    print('done', n, total)

if __name__ == '__main__':
    ch = int(sys.argv[1]) - 1
    if len(sys.argv) > 2: run(ch, [float(x) for x in sys.argv[2].split(',')])
    else: run(ch)
