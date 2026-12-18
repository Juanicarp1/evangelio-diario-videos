import sys, os, json, math, subprocess, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/jose')
from lib import *
import render as RD
from PIL import Image, ImageDraw, ImageFont

CX = 960
def house(c, x, base, build=1.0, tilt=0.0, fall=0.0, night=0.0, t=0):
    if build <= 0: return
    c.save(); c.translate(x + 50 * fall, base + 70 * fall); c.rotate(tilt + 0.8 * fall)
    w, h = 190, 150 * build
    wall = mix((0.93, 0.85, 0.70), (0.35, 0.33, 0.40), night)
    c.set_source_rgb(*wall); c.rectangle(-w / 2, -h, w, h); c.fill()
    if build >= 1:
        c.set_source_rgb(*mix((0.70, 0.25, 0.20), (0.25, 0.12, 0.14), night)); c.move_to(-w / 2 - 25, -h); c.line_to(0, -h - 110); c.line_to(w / 2 + 25, -h); c.close_path(); c.fill()
        c.set_source_rgb(*mix((0.45, 0.28, 0.15), (0.15, 0.10, 0.08), night)); c.rectangle(-22, -80, 44, 80); c.fill()
        c.set_source_rgb(*mix((0.55, 0.78, 0.92), (1.0, 0.85, 0.45), night)); c.rectangle(40, -115, 40, 38); c.fill(); c.rectangle(-80, -115, 40, 38); c.fill()
    c.restore()

def ground_split(c, night=0.0):
    c.set_source_rgb(*mix((0.45, 0.47, 0.50), (0.18, 0.19, 0.22), night))
    c.move_to(560, GY + 200); c.line_to(600, GY - 10); c.curve_to(700, GY - 40, 860, GY - 40, 940, GY - 5); c.line_to(960, GY + 200); c.close_path(); c.fill()
    c.set_source_rgb(*mix((0.93, 0.82, 0.58), (0.30, 0.27, 0.22), night)); c.rectangle(960, GY - 5, 600, 300); c.fill()
    c.set_source_rgba(0.6, 0.5, 0.35, 0.5)
    for i in range(30): c.arc(980 + (i * 47) % 400, GY + 20 + (i * 31) % 150, 3, 0, 6.283); c.fill()

def storm(c, t, k, flash=0.0):
    c.set_source_rgba(0.75, 0.82, 0.95, 0.55 * k); c.set_line_width(3)
    for i in range(140):
        x = (i * 97 + t * 900) % 2200 - 140; y = (i * 173 + t * 1500) % 1100
        c.move_to(x, y); c.line_to(x - 18, y + 45); c.stroke()
    if flash > 0:
        c.set_source_rgba(1, 1, 1, 0.65 * flash); c.rectangle(0, 0, SW, SH); c.fill()
        c.set_source_rgba(1, 1, 0.9, flash); c.set_line_width(7)
        c.move_to(1100, 280); c.line_to(1060, 380); c.line_to(1100, 390); c.line_to(1040, 520); c.stroke()

def water(c, t, level):
    if level <= 0: return
    y0 = GY + 40 - 120 * level
    c.set_source_rgba(0.20, 0.32, 0.45, 0.9); c.move_to(940, SH)
    for x in range(940, 1600, 20): c.line_to(x, y0 + 10 * math.sin(x / 40.0 + t * 4))
    c.line_to(1600, SH); c.close_path(); c.fill()

def night_sky(c, t, k):
    sky(c, 'day', t)
    c.set_source_rgba(0.08, 0.09, 0.16, 0.92 * k); c.rectangle(0, 0, SW, SH); c.fill()
    if k > 0.3:
        c.set_source_rgba(0.25, 0.27, 0.35, 0.8 * k)
        for i in range(6): c.save(); c.translate(560 + i * 170 + 20 * math.sin(t * 0.5 + i), 330 + 30 * (i % 2)); c.scale(1.6, 0.6); c.arc(0, 0, 90, 0, 6.283); c.restore(); c.fill()

def builder(c, x, y, robe, **kw): return person(c, x, y, 0.75, robe=robe, **kw)
WISE = (0.30, 0.45, 0.65); FOOL = (0.70, 0.45, 0.25)

def c_hook(c, lt, d, t):
    night_sky(c, t, 1.0); ground_split(c, 1.0)
    f = ramp(lt, 1.2, 1.6); fl = max(0, 1 - abs(lt - 1.0) / 0.25)
    water(c, t, 0.6)
    house(c, 1180, GY, 1, tilt=0.05 * math.sin(t * 8) * (1 - f), fall=f, night=1)
    storm(c, t, 1.0, fl)

def c_two(c, lt, d, t):
    sky(c, 'day', t); sun(c, 1250, 360, 45); ground_split(c)
    k = ramp(lt, 0.3, d)
    house(c, 770, GY - 30, 0.15 + 0.5 * k); house(c, 1180, GY, 0.15 + 0.5 * k)
    builder(c, 650, GY - 20, WISE, face=1, arms=((0.3, 0.2), (-1.4 - 0.4 * math.sin(t * 6), -0.3)))
    builder(c, 1285, GY + 20, FOOL, face=-1, arms=((1.4 + 0.4 * math.sin(t * 6), 0.3), (-0.3, -0.2)))

def c_found(c, lt, d, t):
    sky(c, 'day', t); sun(c, 1250, 360, 45); ground_split(c)
    dig = ramp(lt, 0, d * 0.5)
    c.set_source_rgb(0.30, 0.31, 0.34); c.rectangle(690, GY - 30, 160, 40 + 140 * dig); c.fill()
    c.set_source_rgb(0.60, 0.62, 0.66); c.rectangle(680, GY - 30 + 40 + 140 * dig, 180, 16); c.fill()
    builder(c, 640, GY - 20, WISE, face=1, arms=((0.3, 0.2), (-0.8 - 0.8 * abs(math.sin(t * 4)), -0.6)))
    c.set_source_rgb(0.4, 0.3, 0.2); c.set_line_width(6); a = 0.8 * abs(math.sin(t * 4)); c.move_to(680, GY - 120); c.line_to(700 + 40 * a, GY - 10); c.stroke()
    house(c, 1180, GY, 0.65 + 0.35 * ramp(lt, d * 0.4, d * 0.5))
    builder(c, 1285, GY + 20, FOOL, face=-1, arms=((1.4 + 0.4 * math.sin(t * 9), 0.3), (-0.3, -0.2)))

def c_same(c, lt, d, t):
    sky(c, 'day', t); sun(c, 1250, 360, 45); ground_split(c)
    house(c, 770, GY - 30, 1); house(c, 1180, GY, 1)
    builder(c, 640, GY - 20, WISE, face=1, arms=((0.3, 0.2), (-2.3, -0.2)))
    builder(c, 1285, GY + 20, FOOL, face=-1, arms=((2.3, 0.2), (-0.3, -0.2)))
    a = ramp(lt, 0.5, 0.5)
    stage_text(c, "=", 975, 620, 140, (1, 1, 1), a)

def c_storm(c, lt, d, t):
    k = ramp(lt, 0, 1.2)
    night_sky(c, t, k); ground_split(c, k)
    water(c, t, 0.6 * ramp(lt, 0.6, d))
    house(c, 770, GY - 30, 1, night=k); house(c, 1180, GY, 1, tilt=0.03 * math.sin(t * 7) * k, night=k)
    storm(c, t, k, max(0, 1 - abs(lt - d * 0.6) / 0.2))

def c_fall(c, lt, d, t):
    night_sky(c, t, 1.0); ground_split(c, 1.0)
    water(c, t, 0.6 + 0.3 * ramp(lt, 0.5, d))
    rays(c, 770, GY - 200, 10, 500, 0.10 * ramp(lt, 0.5, 1.0), t)
    house(c, 770, GY - 30, 1, night=0.6)
    f = ramp(lt, d * 0.35, 1.4)
    house(c, 1180, GY, 1, tilt=0.06 * math.sin(t * 9) * (1 - f), fall=f, night=1)
    storm(c, t, 1.0, max(0, 1 - abs(lt - d * 0.33) / 0.2))

def c_after(c, lt, d, t, k=1.0):
    sky(c, 'dawn', t); sun(c, 960, 420, 60, glow=0.9)
    ground_split(c, 0.3)
    rays(c, 770, GY - 200, 14, 800, 0.18 * k, t)
    house(c, 770, GY - 30, 1, night=0.1)
    c.set_source_rgb(0.55, 0.45, 0.38)
    for i in range(7): c.rectangle(1080 + i * 40, GY - 10 - (i % 3) * 14, 34, 18); c.fill()
    c.set_source_rgb(0.45, 0.22, 0.18); c.move_to(1150, GY - 10); c.line_to(1260, GY - 60); c.line_to(1290, GY - 20); c.close_path(); c.fill()

def c_ref(c, lt, d, t): c_after(c, lt, d, t, 0.6)
def c_verse(c, lt, d, t): c_after(c, lt, d, t, 1.0)
def c_end(c, lt, d, t): c_after(c, lt, d, t, 1.0)

import scenes as S
S.SCENES.update(dict(c_hook=c_hook, c_two=c_two, c_found=c_found, c_same=c_same, c_storm=c_storm, c_fall=c_fall, c_ref=c_ref, c_verse=c_verse, c_end=c_end))

T = json.load(open('/home/claude/jose/casa_t.json'))
RD.TL = [T]
A = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def banner():
    im = Image.new('RGBA', (1080, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(330): d.line([(0, y), (1080, y)], fill=(10, 8, 20, int(225 if y < 290 else 225 * (330 - y) / 40)))
    f2 = ImageFont.truetype(A, 74)
    for k, (line, col) in enumerate((("Construyó la casa de sus sueños…", (255, 255, 255)), ("y en UNA noche la perdió", (255, 214, 0)))):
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
        tb = RD.text_block([("Entrá en nuestro perfil", 80, RD.WHITE), ("y seguinos para saber más", 56, (235, 225, 210)), ("sobre la fe cristiana", 56, (235, 225, 210)), ("@evangeliodiario97", 46, RD.GOLD)], 1000, 'cta3')
        RD.comp(fr, tb, 40, 420, k)
        return fr
    st, i = RD.stage_at(0, min(t, dur + 0.4), t)
    fr = make_vz(st)
    if t < T['segs'][-4]['s'] - 0.2: RD.comp(fr, BAN, 0, 0, 1.0)
    for j in (i - 1, i):
        if j < 0: continue
        sg = T['segs'][j]
        if j < i and t > T['segs'][i]['s'] - 0.1: continue
        if sg['s'] - 0.1 <= t <= sg['e'] + 0.5:
            a = min(1, (sg['e'] + 0.5 - t) / 0.3)
            big = sg['scene'] in ('c_end',)
            pv = RD.caption_img(sg, t, 940, 74 if big else 64); RD.comp(fr, pv, (1080 - pv.shape[1]) // 2, 1290, a)
            if sg['scene'] == 'c_verse':
                lab = RD.text_block([("Mateo 7:24 · RV1909", 50, RD.GOLD)], 900, 'rlab'); RD.comp(fr, lab, 90, 1205, a)
    return fr

if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(',')]
        cv2.imwrite('/home/claude/jose/chk_casa.png', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts]))
    else:
        out = '/home/claude/jose/Construyo la casa de sus suenos.mp4'
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                              "-i", T['audio'], "-i", "/home/claude/w2/cta.mp3", "-filter_complex",
                              f"[1:a]aresample=44100[a0];[2:a]aresample=44100,adelay={int((CTA_AT+0.3)*1000)}|{int((CTA_AT+0.3)*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0,apad[aout]",
                              "-map", "0:v", "-map", "[aout]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "160k", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for k in range(int(round(TOTAL * 30))): p.stdin.write(frame(k / 30).tobytes())
        p.stdin.close(); p.wait(); assert p.returncode == 0
        os.replace(out + ".tmp.mp4", out); print('ok', TOTAL)
