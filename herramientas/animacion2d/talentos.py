import sys, os, json, math, subprocess, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/jose')
from lib import *
import render as RD
from PIL import Image, ImageDraw, ImageFont

CX = 960
MASTER = (0.45, 0.20, 0.50); S1 = (0.30, 0.45, 0.65); S2 = (0.35, 0.55, 0.35); S3 = (0.65, 0.50, 0.35)
def bag(c, x, y, s=1.0, label=None, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0.62, 0.45, 0.22, a); c.move_to(-34, 0); c.curve_to(-46, -40, -26, -62, -12, -64); c.line_to(12, -64); c.curve_to(26, -62, 46, -40, 34, 0); c.close_path(); c.fill()
    c.set_source_rgba(0.40, 0.26, 0.12, a); c.rectangle(-16, -66, 32, 8); c.fill()
    c.set_source_rgba(1, 0.85, 0.3, a); c.arc(0, -28, 12, 0, 6.283); c.fill()
    c.restore()
    if label: stage_text(c, label, x, y - 80 * s, 52 * s, (1, 0.88, 0.35), a)

def town(c, t):
    sky(c, 'day', t); sun(c, 1250, 330, 45); land(c, 'desert')
    c.set_source_rgb(0.85, 0.72, 0.52); c.rectangle(560, GY - 260, 230, 260); c.fill(); c.rectangle(1180, GY - 220, 200, 220); c.fill()
    c.set_source_rgb(0.40, 0.30, 0.22); c.rectangle(640, GY - 120, 60, 120); c.fill(); c.rectangle(1250, GY - 110, 56, 110); c.fill()

def t_hook(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    dig = ramp(lt, 0.2, 1.4)
    c.set_source_rgb(0.35, 0.24, 0.12); c.save(); c.translate(1080, GY + 30); c.scale(1, 0.3); c.arc(0, 0, 90, 0, 6.283); c.restore(); c.fill()
    bag(c, 1080, lerp(GY + 10, GY + 50, dig), 0.9, a=1 - dig)
    person(c, 900, GY + 30, 1.0, robe=S3, face=1, kneel=0.6, mood=-1, shake=0.4, t=t, head_down=0.3 * math.sin(t * 3), arms=((0.3, 0.2), (-1.2 - 0.3 * math.sin(t * 6), -0.5)))
    for i in range(6):
        ph = (t * 0.8 + i * 0.17) % 1; c.set_source_rgba(1, 0.85, 0.3, (1 - ph) * (1 - dig)); c.arc(1080 + 40 * math.cos(i), GY - 30 - 80 * ph, 5, 0, 6.283); c.fill()

def t_split(c, lt, d, t):
    town(c, t)
    person(c, 1220, GY + 30, 1.05, robe=MASTER, collar=True, face=-1, beard=GRAY, hair=GRAY, arms=((lerp(0.3, 1.3, ramp(lt, 0.5, 0.4)), 0.2), (-0.3, -0.2)))
    for i, col in enumerate((S1, S2, S3)): person(c, 720 + i * 130, GY + 40, 0.9, robe=col, face=1)

def t_amounts(c, lt, d, t):
    town(c, t)
    for i, (col, n, lab) in enumerate(((S1, 5, "5"), (S2, 2, "2"), (S3, 1, "1"))):
        x = 730 + i * 230; k = ramp(lt, 0.3 + i * 0.9, 0.4)
        person(c, x, GY + 40, 0.9, robe=col, face=1, arms=((0.3, 0.2), (-1.0 * k, -0.6)))
        bag(c, x + 30, GY - 40, 0.7, lab, k)

def t_double(c, lt, d, t):
    town(c, t)
    k = ramp(lt, 0.3, d - 0.6)
    for i, (col, a0) in enumerate(((S1, 5), (S2, 2))):
        x = 760 + i * 330
        person(c, x, GY + 40, 0.9, robe=col, face=1, arms=((0.3, 0.2), (-1.3 - 0.3 * math.sin(t * 5 + i), -0.4)))
        n = a0 + int(round(a0 * k))
        for j in range(min(n, 10)): c.set_source_rgb(1, 0.85, 0.3); c.arc(x + 60 + (j % 5) * 26, GY - 20 - (j // 5) * 26, 11, 0, 6.283); c.fill()
        stage_text(c, str(n), x + 110, GY - 200, 100, (1, 0.88, 0.35))

def t_bury(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    dig = ramp(lt, 1.5, 2.0)
    c.set_source_rgb(0.35, 0.24, 0.12); c.save(); c.translate(1080, GY + 30); c.scale(1, 0.3); c.arc(0, 0, 90, 0, 6.283); c.restore(); c.fill()
    bag(c, 1080, lerp(GY + 10, GY + 50, dig), 0.9, a=1 - dig)
    c.set_source_rgb(0.55, 0.40, 0.22); c.save(); c.translate(1180, GY + 20); c.scale(1, 0.4); c.arc(0, 0, 60 + 40 * dig, 0, 6.283); c.restore(); c.fill()
    person(c, 900, GY + 30, 1.0, robe=S3, face=1, kneel=0.6, mood=-1, shake=0.6, t=t, arms=((0.3, 0.2), (-1.2 - 0.3 * math.sin(t * 6), -0.5)))

def t_return(c, lt, d, t):
    town(c, t)
    k = ramp(lt, 0.0, 1.2)
    rays(c, 1180, GY - 200, 14, 800, 0.14 * ramp(lt, 1.2, 0.6), t)
    person(c, lerp(1450, 1200, k), GY + 30, 1.05, robe=MASTER, collar=True, beard=GRAY, hair=GRAY, face=-1, step=t * 6 if k < 1 else 0, arms=((lerp(0.3, 1.6, ramp(lt, 1.3, 0.4)), 0.1), (-0.3, -0.2)))
    for i, col in enumerate((S1, S2)):
        x = 800 + i * 150
        person(c, x, GY + 40, 0.9, robe=col, face=1, arms=((0.3, 0.2), (-1.4, -0.4)))
        bag(c, x + 50, GY - 90, 0.6, "10" if i == 0 else "4")
    person(c, 640, GY + 40, 0.85, robe=S3, face=1, head_down=0.8)

def t_after(c, lt, d, t, k=1.0):
    sky(c, 'dawn', t); sun(c, 960, 560, 70); rays(c, 960, 560, 18, 1200, 0.2 * k, t)
    land(c, 'desert')
    person(c, 1060, GY + 30, 1.05, robe=MASTER, collar=True, beard=GRAY, hair=GRAY, face=-1, arms=((1.3, 0.5), (-0.3, -0.2)))
    person(c, 880, GY + 40, 0.95, robe=S1, face=1, glow=0.5 * k, kneel=0.4)
def t_ref(c, lt, d, t): t_after(c, lt, d, t, 0.6)
def t_verse(c, lt, d, t): t_after(c, lt, d, t, 1.0)
def t_end(c, lt, d, t):
    sky(c, 'dawn', t); land(c, 'desert')
    k = ramp(lt, 0.3, 1.0)
    rays(c, 960, 560, 18, 1200, 0.25 * k, t)
    person(c, 960, GY + 30, 1.3, robe=S3, face=1, head_down=-0.4 * k, glow=0.6 * k, arms=((0.6, 1.4), (-0.6, -1.4)))
    sun(c, 960, GY - 360 - 10 * math.sin(t * 2), 24, (1, 0.85, 0.3), glow=0.8 * k)

import scenes as S
S.SCENES.update(dict(t_hook=t_hook, t_split=t_split, t_amounts=t_amounts, t_double=t_double, t_bury=t_bury, t_return=t_return, t_ref=t_ref, t_verse=t_verse, t_end=t_end))

T = json.load(open('/home/claude/jose/talentos_t.json'))
RD.TL = [T]
A = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def banner():
    im = Image.new('RGBA', (1080, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(330): d.line([(0, y), (1080, y)], fill=(10, 8, 20, int(225 if y < 290 else 225 * (330 - y) / 40)))
    f2 = ImageFont.truetype(A, 80)
    for k, (line, col) in enumerate((("Le dieron una FORTUNA…", (255, 255, 255)), ("y la enterró", (255, 214, 0)))):
        w = d.textlength(line, font=f2); d.text(((1080 - w) / 2, 50 + k * 104), line, font=f2, fill=col, stroke_width=5, stroke_fill=(0, 0, 0))
    return RD.to_pm(im)
BAN = banner()

def make_vz(stage):
    crop = stage[280:1080, 600:1320]
    big = cv2.resize(crop, (1080, 1200), interpolation=cv2.INTER_LINEAR)
    top = np.repeat(big[:1], 360, axis=0)
    bot = (np.repeat(big[-1:].astype(np.float32), 360, axis=0) * np.linspace(1, 0.3, 360)[:, None, None]).astype(np.uint8)
    return np.concatenate([top, big, bot], axis=0)

dur = T['dur']; CTA_AT = dur + 0.5; TOTAL = CTA_AT + 4.8
def frame(t):
    if t >= CTA_AT:
        st = RD.cta_stage(t); fr = make_vz(st)
        k = min(1, (t - CTA_AT) / 0.4)
        tb = RD.text_block([("Entrá en nuestro perfil", 80, RD.WHITE), ("y seguinos para saber más", 56, (235, 225, 210)), ("sobre la fe cristiana", 56, (235, 225, 210)), ("@evangeliodiario97", 46, RD.GOLD)], 1000, 'cta5')
        RD.comp(fr, tb, 40, 520, k)
        return fr
    st, i = RD.stage_at(0, min(t, dur + 0.4), t)
    fr = make_vz(st)
    if t < T['segs'][-4]['s'] - 0.2: RD.comp(fr, BAN, 0, 210, 1.0)
    for j in (i - 1, i):
        if j < 0: continue
        sg = T['segs'][j]
        if j < i and t > T['segs'][i]['s'] - 0.1: continue
        if sg['s'] - 0.1 <= t <= sg['e'] + 0.5:
            a = min(1, (sg['e'] + 0.5 - t) / 0.3)
            big = False
            pv = RD.caption_img(sg, t, 940, 74 if big else 64); RD.comp(fr, pv, (1080 - pv.shape[1]) // 2, 1290, a)
            if sg['scene'] == 't_verse':
                lab = RD.text_block([("Mateo 25:21 · RV1909", 50, RD.GOLD)], 900, 'rlab'); RD.comp(fr, lab, 90, 1205, a)
    return fr

if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(',')]
        cv2.imwrite('/home/claude/jose/chk_tal.png', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts]))
    else:
        out = '/home/claude/jose/Le dieron una fortuna.mp4'
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                              "-i", T['audio'], "-i", "/home/claude/w2/cta.mp3", "-filter_complex",
                              f"[1:a]aresample=44100[a0];[2:a]aresample=44100,adelay={int((CTA_AT+0.3)*1000)}|{int((CTA_AT+0.3)*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0,apad[aout]",
                              "-map", "0:v", "-map", "[aout]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "160k", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for k in range(int(round(TOTAL * 30))): p.stdin.write(frame(k / 30).tobytes())
        p.stdin.close(); p.wait(); assert p.returncode == 0
        os.replace(out + ".tmp.mp4", out); print('ok', TOTAL)
