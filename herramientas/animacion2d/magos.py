import sys, os, json, math, subprocess, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/jose')
from lib import *
import render as RD
from PIL import Image, ImageDraw, ImageFont

CX = 960
MAGI = [(0.55, 0.15, 0.20), (0.20, 0.35, 0.55), (0.75, 0.55, 0.15)]
MARY = (0.25, 0.40, 0.70)
def bigstar(c, x, y, t, k=1.0):
    rg = cairo.RadialGradient(x, y, 0, x, y, 260); rg.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.6 * k); rg.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
    c.set_source(rg); c.arc(x, y, 260, 0, 6.283); c.fill()
    star(c, x, y, 34 + 4 * math.sin(t * 3), k)
    c.set_source_rgba(1, 0.97, 0.85, 0.5 * k); c.set_line_width(4)
    for a_ in range(4): ang = a_ * math.pi / 2 + 0.1 * math.sin(t); c.move_to(x, y); c.line_to(x + 120 * math.cos(ang), y + 120 * math.sin(ang)); c.stroke()
def mago(c, x, y, i, s=0.95, **kw): return person(c, x, y, s, robe=MAGI[i % 3], hair=(0.15, 0.10, 0.06), beard=[(0.85, 0.85, 0.85), (0.15, 0.10, 0.06), (0.30, 0.20, 0.10)][i % 3], headband=True, collar=True, **kw)
def rider(c, x, y, i, s, t):
    camel(c, x, y, s, t); person(c, x - 10 * s, y - 135 * s, 0.6 * s / 0.6 * 0.75, robe=MAGI[i % 3], headband=True, collar=True, beard=False, kneel=1.0, face=1)
def night_desert(c, t):
    sky(c, 'night', t); land(c, 'desert')
    c.set_source_rgba(0.05, 0.05, 0.15, 0.55); c.rectangle(0, 0, SW, SH); c.fill()
def redx(c, x, y, r, k):
    if k <= 0: return
    c.set_source_rgba(0.90, 0.12, 0.12, k); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - r, y - r); c.line_to(x - r + 2 * r * min(1, k * 2), y - r + 2 * r * min(1, k * 2)); c.stroke()
    if k > 0.5: c.move_to(x + r, y - r); c.line_to(x + r - 2 * r * (k - 0.5) * 2, y - r + 2 * r * (k - 0.5) * 2); c.stroke()
def house(c, x, k_light=0.0):
    c.set_source_rgb(0.80, 0.68, 0.48); c.rectangle(x - 200, GY - 260, 400, 260); c.fill()
    c.set_source_rgb(0.62, 0.48, 0.30); c.rectangle(x - 215, GY - 280, 430, 30); c.fill()
    c.set_source_rgb(0.30, 0.20, 0.12); c.rectangle(x - 45, GY - 150, 90, 150); c.fill()
    c.set_source_rgba(1, 0.85, 0.5, 0.8 * k_light); c.rectangle(x - 45, GY - 150, 90, 150); c.fill()

def m_hook(c, lt, d, t):
    night_desert(c, t); bigstar(c, 1150, 500, t)
    for i in range(3): rider(c, lerp(560, 760, lt / max(1, d)) + i * 170, GY + 30, i, 0.55, t + i)
    stage_text(c, "?", 1220, 700, 150, (1, 0.85, 0.3), ramp(lt, 1.5, 0.4))

def m_magos(c, lt, d, t):
    night_desert(c, t); bigstar(c, 1200, 460, t, 0.7)
    for i in range(3): mago(c, 760 + i * 200, GY + 30, i, face=1)
    k = ramp(lt, 0.2, 0.4)
    cx_, cy_ = 960, 560
    c.set_source_rgba(0.95, 0.78, 0.25, k); c.move_to(cx_ - 90, cy_ + 40); c.line_to(cx_ - 90, cy_ - 30); c.line_to(cx_ - 45, cy_); c.line_to(cx_, cy_ - 50); c.line_to(cx_ + 45, cy_); c.line_to(cx_ + 90, cy_ - 30); c.line_to(cx_ + 90, cy_ + 40); c.close_path(); c.fill()
    redx(c, cx_, cy_, 90, ramp(lt, 1.0, 0.5))

def chest(c, x, y, col, label, k):
    if k <= 0: return
    c.set_source_rgba(*col, k); c.rectangle(x - 60, y - 70, 120, 70); c.fill()
    c.set_source_rgba(0.95, 0.80, 0.30, k); c.rectangle(x - 64, y - 80, 128, 16); c.fill(); c.rectangle(x - 8, y - 70, 16, 70); c.fill()
    stage_text(c, label, x, y - 100, 32, (1, 0.92, 0.6), k)

def m_gifts(c, lt, d, t):
    night_desert(c, t); bigstar(c, 1200, 460, t, 0.6)
    for i, (lab, col) in enumerate((("ORO", (0.75, 0.55, 0.15)), ("INCIENSO", (0.45, 0.30, 0.20)), ("MIRRA", (0.40, 0.18, 0.30)))):
        chest(c, 740 + i * 220, GY - 60, col, lab, ramp(lt, 0.8 + i * 0.6, 0.3))
    stage_text(c, "= 3", 960, 560, 120, (1, 0.85, 0.3), ramp(lt, 2.8, 0.4))

def m_pesebre(c, lt, d, t):
    night_desert(c, t)
    c.set_source_rgb(0.45, 0.32, 0.20); c.move_to(700, GY); c.line_to(700, GY - 260); c.line_to(960, GY - 380); c.line_to(1220, GY - 260); c.line_to(1220, GY); c.close_path(); c.fill()
    c.set_source_rgb(0.20, 0.13, 0.08); c.rectangle(780, GY - 230, 360, 230); c.fill()
    c.set_source_rgb(0.85, 0.70, 0.35); c.rectangle(880, GY - 70, 160, 50); c.fill()
    redx(c, 960, GY - 200, 170, ramp(lt, 0.6, 0.6))

def m_casa(c, lt, d, t):
    wall_room(c, (0.86, 0.74, 0.55), columns=False)
    k = ramp(lt, 0.3, 1.6)
    person(c, 1150, GY + 30, 0.95, robe=MARY, female=True, beard=False, hair=(0.15, 0.10, 0.06), kneel=0.5, face=-1, arms=((0.6, 0.6), (-0.3, -0.2)))
    person(c, 1040, GY + 30, 0.45, robe=(0.96, 0.94, 0.88), beard=False, hair=(0.25, 0.15, 0.07), face=-1, glow=0.6)
    for i in range(3): mago(c, lerp(500, 700, k) + i * 120, GY + 30, i, 0.85, face=1, step=t * 6 if k < 1 else 0)

def m_months(c, lt, d, t):
    sky(c, 'day', t); land(c, 'desert'); house(c, 960)
    ph = (lt / max(0.5, d)) * 3
    sx = 600 + (ph % 1) * 720
    sun(c, sx, 420 + 60 * math.sin((ph % 1) * math.pi) * -1 + 60, 40)
    stage_text(c, "+ meses", 960, 560, 90, (1, 0.9, 0.6), ramp(lt, 0.2, 0.3))

def m_what(c, lt, d, t, k2=0.0):
    wall_room(c, (0.86, 0.74, 0.55), columns=False)
    k = ramp(lt, 0.2, 1.0)
    rays(c, 1060, GY - 150, 16, 900, (0.10 + 0.12 * k2) * max(k, k2), t)
    person(c, 1180, GY + 30, 0.95, robe=MARY, female=True, beard=False, hair=(0.15, 0.10, 0.06), kneel=0.5, face=-1, arms=((0.6, 0.6), (-0.3, -0.2)))
    person(c, 1060, GY + 30, 0.45, robe=(0.96, 0.94, 0.88), beard=False, hair=(0.25, 0.15, 0.07), face=-1, glow=0.7)
    for i in range(3):
        b_ = max(k2, ramp(lt, 0.6 + 0.2 * i, 0.6)) if k2 > 0 else 0
        mago(c, 680 + i * 120, GY + 30, i, 0.85, face=1, kneel=max(b_, 0.0), bow=0.4 * b_)
def m_adoraron(c, lt, d, t): m_what(c, lt, d, t, 1.0)

def m_end(c, lt, d, t):
    sky(c, 'night', t); land(c, 'desert'); house(c, 960, 1.0)
    bigstar(c, 960, 480, t, 1.0)
    rays(c, 960, 480, 18, 900, 0.15, t, (1, 0.95, 0.75))

import scenes as S
S.SCENES.update(dict(m_hook=m_hook, m_magos=m_magos, m_gifts=m_gifts, m_pesebre=m_pesebre, m_casa=m_casa, m_months=m_months, m_what=m_what, m_adoraron=m_adoraron, m_end=m_end))

T = json.load(open('/home/claude/jose/magos_t.json'))
RD.TL = [T]
A = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def banner():
    im = Image.new('RGBA', (1080, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1080, 330), fill=(32, 22, 58, 240))
    for y in range(330, 360): d.line([(0, y), (1080, y)], fill=(32, 22, 58, int(240 * (360 - y) / 30)))
    f1 = ImageFont.truetype(A, 66); f2 = ImageFont.truetype(A, 170)
    t1 = "La Biblia NUNCA dice que eran"; w = d.textlength(t1, font=f1); d.text(((1080 - w) / 2, 22), t1, font=f1, fill=(255, 255, 255))
    t2 = "TRES"; w = d.textlength(t2, font=f2); d.text(((1080 - w) / 2, 92), t2, font=f2, fill=(235, 45, 45), stroke_width=4, stroke_fill=(90, 10, 10))
    return RD.to_pm(im)
def sticker(txt_):
    f = ImageFont.truetype(A, 58); d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10))); w = int(d0.textlength(txt_, font=f))
    im = Image.new('RGBA', (w + 80, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 74, 110), 18, fill=(20, 15, 10, 255)); d.rounded_rectangle((0, 4, w + 68, 104), 18, fill=(255, 214, 40, 255))
    d.text((34, 14), txt_, font=f, fill=(25, 20, 10))
    im = im.rotate(-3, expand=True, resample=Image.BICUBIC)
    return RD.to_pm(im)
STK = [sticker("¿entonces cuántos eran?"), sticker("¡ni llegaron al pesebre!")]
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
        tb = RD.text_block([("Entrá en nuestro perfil", 80, RD.WHITE), ("y seguinos para saber más", 56, (235, 225, 210)), ("sobre la fe cristiana", 56, (235, 225, 210)), ("@evangeliodiario97", 46, RD.GOLD)], 1000, 'cta8')
        RD.comp(fr, tb, 40, 520, k)
        return fr
    st, i = RD.stage_at(0, min(t, dur + 0.4), t)
    fr = make_vz(st)
    if t < T['segs'][-1]['e'] + 0.3: RD.comp(fr, BAN, 0, 200, 1.0)
    for (si, a0, a1) in ((0, T['segs'][1]['s'], T['segs'][2]['e']), (1, T['segs'][3]['s'], T['segs'][5]['e'])):
        if a0 - 0.1 <= t <= a1 + 0.3:
            pop = min(1, (t - a0 + 0.1) / 0.15); al = min(1, (a1 + 0.3 - t) / 0.25)
            pm = STK[si]; RD.comp(fr, pm, (1080 - pm.shape[1]) // 2, 1150 - int(20 * (1 - pop)), al * pop)
    for j in (i - 1, i):
        if j < 0: continue
        sg = T['segs'][j]
        if j < i and t > T['segs'][i]['s'] - 0.1: continue
        if sg['s'] - 0.1 <= t <= sg['e'] + 0.5:
            a = min(1, (sg['e'] + 0.5 - t) / 0.3)
            big = False
            pv = RD.caption_img(sg, t, 940, 74 if big else 64); RD.comp(fr, pv, (1080 - pv.shape[1]) // 2, 1290, a)
            if sg['scene'] == 'm_adoraron':
                lab = RD.text_block([("Mateo 2:11 · RV1909", 50, RD.GOLD)], 900, 'rlab'); RD.comp(fr, lab, 90, 1205, a)
    return fr

if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(',')]
        cv2.imwrite('/home/claude/jose/chk_mag.png', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts]))
    else:
        out = '/home/claude/jose/Reyes magos NUNCA dice tres.mp4'
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                              "-i", T['audio'], "-i", "/home/claude/w2/cta.mp3", "-filter_complex",
                              f"[1:a]aresample=44100[a0];[2:a]aresample=44100,adelay={int((CTA_AT+0.3)*1000)}|{int((CTA_AT+0.3)*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0,apad[aout]",
                              "-map", "0:v", "-map", "[aout]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "160k", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for k in range(int(round(TOTAL * 30))): p.stdin.write(frame(k / 30).tobytes())
        p.stdin.close(); p.wait(); assert p.returncode == 0
        os.replace(out + ".tmp.mp4", out); print('ok', TOTAL)
