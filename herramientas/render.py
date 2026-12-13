"""Renderer for Evangelio Diario cards: dawn sky, cross on hill, serif text.

Usage:
  python3 render.py cta OUT.mp4 CTA_AUDIO
  python3 render.py largo OUT.mp4 NARRATION CTA_AUDIO
"""
import sys, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
import os
FONTDIR = os.environ.get("FONTDIR", os.path.expanduser("~/.fonts/"))
SERIF = FONTDIR + "EBGaramond%5Bwght%5D.ttf"
ITAL = FONTDIR + "EBGaramond-Italic%5Bwght%5D.ttf"
GOLD = (240, 200, 110)
WHITE = (255, 250, 240)

def font(path, size, wght):
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f

rng = np.random.default_rng(7)

def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

# ---------- static layers (float32, 0..1) ----------
yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
SUN = (540, 1430)
# glow (computed at quarter size, upscaled)
qy, qx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
d = np.sqrt((qx * 4 - SUN[0]) ** 2 + ((qy * 4 - SUN[1]) * 1.15) ** 2)
glow_q = np.exp(-(d / 260.0) ** 2) * 1.0 + np.exp(-(d / 700.0) ** 2) * 0.45
ang = np.arctan2(qy * 4 - SUN[1], qx * 4 - SUN[0])
rays_q = (0.5 + 0.5 * np.cos(ang * 26)) ** 6 * np.exp(-(d / 1100.0)) * (qy * 4 < SUN[1])
glow = cv2.resize(glow_q, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
rays = cv2.GaussianBlur(cv2.resize(rays_q.astype(np.float32), (W, H)), (0, 0), 6)[..., None]
# stars
stars = np.zeros((H, W), np.float32)
for _ in range(260):
    x, y = rng.integers(0, W), rng.integers(0, int(H * 0.6))
    cv2.circle(stars, (int(x), int(y)), int(rng.choice([1, 1, 2])), float(rng.uniform(0.3, 1.0)), -1, cv2.LINE_AA)
stars = stars[..., None]
# silhouette: hills + cross
sil = np.zeros((H, W), np.uint8)
pts = [(x, int(1560 - 230 * math.exp(-((x - 540) / 330.0) ** 2) + 18 * math.sin(x / 90.0))) for x in range(0, W + 1, 6)]
cv2.fillPoly(sil, [np.array(pts + [(W, H), (0, H)], np.int32)], 255, cv2.LINE_AA)
pts2 = [(x, int(1700 - 60 * math.sin(x / 210.0 + 1.3))) for x in range(0, W + 1, 6)]
sil2 = np.zeros((H, W), np.uint8)
cv2.fillPoly(sil2, [np.array(pts2 + [(W, H), (0, H)], np.int32)], 255, cv2.LINE_AA)
cv2.rectangle(sil, (527, 1060), (553, 1350), 255, -1, cv2.LINE_AA)
cv2.rectangle(sil, (445, 1135), (635, 1160), 255, -1, cv2.LINE_AA)
silA = (sil.astype(np.float32) / 255)[..., None]
sil2A = (sil2.astype(np.float32) / 255)[..., None]

NIGHT_TOP, NIGHT_BOT = (16, 16, 44), (48, 38, 84)
DAWN_TOP, DAWN_BOT = (40, 40, 92), (245, 160, 80)
_cache = {}

def background(dawn):
    k = int(round(dawn * 63))
    if k in _cache:
        return _cache[k]
    t = k / 63
    top = np.array(lerp(NIGHT_TOP, DAWN_TOP, t), np.float32) / 255
    bot = np.array(lerp(NIGHT_BOT, DAWN_BOT, t), np.float32) / 255
    g = yy[..., None] ** 1.6
    img = top * (1 - g) + bot * g
    img = np.broadcast_to(img, (H, W, 3)).copy()
    img += stars * (1 - t) * 0.9
    sunc = np.array([1.0, 0.82, 0.55], np.float32)
    img += glow * sunc * (0.25 + 0.75 * t)
    img += rays * sunc * 0.17 * t
    img = np.clip(img, 0, 1)
    hill = np.array(lerp((22, 16, 36), (52, 30, 44), t), np.float32) / 255
    img = img * (1 - silA) + np.array([0.06, 0.04, 0.07], np.float32) * silA
    img = img * (1 - sil2A) + hill * 0.6 * sil2A
    out = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    _cache[k] = out
    return out

# ---------- text cards ----------
def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if draw.textlength(test, font=f) <= maxw:
            cur = test
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines

def card(blocks, center_y):
    """blocks: list of (text, fontpath, size, wght, color, gap_after). Returns BGRA uint8."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    laid, total = [], 0
    for text, fp, size, wg, col, gap in blocks:
        f = font(fp, size, wg)
        lines = []
        for para in text.split("\n"):
            lines += wrap(dr, para, f, W - 170)
        lh = int(size * 1.28)
        laid.append((lines, f, lh, col, gap))
        total += lh * len(lines) + gap
    y = center_y - total // 2
    for lines, f, lh, col, gap in laid:
        for ln in lines:
            tw = dr.textlength(ln, font=f)
            x = (W - tw) / 2
            dr.text((x + 3, y + 4), ln, font=f, fill=(0, 0, 0, 150))
            dr.text((x, y), ln, font=f, fill=col + (255,))
            y += lh
        y += gap
    a = np.array(im)
    # soft shadow: blur the shadow-only contribution lightly
    return cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA)

def comp(bg, cd, alpha):
    if cd is None or alpha <= 0:
        return bg
    a = cd[..., 3:4].astype(np.float32) / 255 * alpha
    return (bg.astype(np.float32) * (1 - a) + cd[..., :3].astype(np.float32) * a).astype(np.uint8)

def cta_card():
    return card([
        ("Entrá en nuestro perfil", SERIF, 84, 700, WHITE, 6),
        ("y seguinos para saber más\nsobre la fe cristiana", SERIF, 70, 600, WHITE, 40),
        ("@evangeliodiario97", ITAL, 54, 500, GOLD, 0),
    ], 640)

def render(out, segments, dur, dawn_fn, audio_inputs, fade_in=0.0):
    """segments: list of (start, end, card). audio_inputs: list of (path, delay_s)."""
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    for p, _ in audio_inputs:
        cmd += ["-i", p]
    fl = []
    for i, (_, dl) in enumerate(audio_inputs):
        ms = int(dl * 1000)
        fl.append(f"[{i+1}:a]aresample=44100,adelay={ms}|{ms}[a{i}]")
    fl.append("".join(f"[a{i}]" for i in range(len(audio_inputs))) + f"amix=inputs={len(audio_inputs)}:normalize=0,apad[aout]")
    cmd += ["-filter_complex", ";".join(fl), "-map", "0:v", "-map", "[aout]", "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(dur * FPS))
    F = 0.4
    for i in range(n):
        t = i / FPS
        frame = background(dawn_fn(t))
        for s, e, cd in segments:
            if s - F <= t <= e:
                al = min(1, (t - s + F) / F, (e - t) / F)
                frame = comp(frame, cd, max(0, al))
        if fade_in and t < fade_in:
            frame = (frame.astype(np.float32) * (t / fade_in)).astype(np.uint8)
        p.stdin.write(frame.tobytes())
    p.stdin.close(); p.wait()
    assert p.returncode == 0

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "cta":
        out, cta = sys.argv[2], sys.argv[3]
        render(out, [(0.35, 9, cta_card())], 4.9, lambda t: 1.0, [(cta, 0.4)], fade_in=0.45)
    elif mode == "largo":
        out, narr, cta = sys.argv[2], sys.argv[3], sys.argv[4]
        o = 0.5  # narration offset
        big = lambda txt: [(txt, SERIF, 70, 650, WHITE, 0)]
        verse = card([
            ("JONÁS 2:9", SERIF, 64, 700, GOLD, 4),
            ("Reina-Valera 1909", ITAL, 30, 400, (225, 205, 170), 36),
            ("Yo empero con voz de alabanza te sacrificaré; pagaré lo que prometí. La salvación pertenece a Jehová.", SERIF, 62, 500, WHITE, 0),
        ], 560)
        ref = card([
            ("JONÁS 2:9", SERIF, 130, 700, GOLD, 10),
            ("Reina-Valera 1909", ITAL, 40, 400, (225, 205, 170), 0),
        ], 700)
        segs = [
            (o + 0.0, o + 5.4, card(big("Huyó de Dios en un barco.\nLo tiraron al mar, y un gran pez se lo tragó."), 600)),
            (o + 5.7, o + 10.6, card(big("Tres días en lo más hondo, sin salida y sin nada que ofrecer."), 600)),
            (o + 11.0, o + 19.1, card(big("Y ahí, en la oscuridad, Jonás oró.\nNo prometió ser mejor: reconoció la verdad que lo cambia todo."), 600)),
            (o + 19.4, o + 26.9, verse),
            (o + 27.2, o + 30.3, ref),
        ]
        cta_start = o + 30.6
        segs.append((cta_start + 0.2, 99, cta_card()))
        dur = cta_start + 4.8
        def dawn(t):
            # night while in the fish, dawn rises with the prayer and the verse
            return float(np.clip((t - (o + 10.5)) / 14.0, 0, 1)) ** 0.9
        render(out, segs, dur, dawn, [(narr, o), (cta, cta_start + 0.3)], fade_in=0.4)
