import sys, os, json, math, subprocess, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/jose')
from lib import *
import render as RD
from PIL import Image, ImageDraw, ImageFont

CX = 960
AB = (0.45, 0.32, 0.22); ISA = (0.55, 0.70, 0.85)
def abraham(c, x, y, s=1.15, **kw): return person(c, x, y, s, robe=AB, hair=GRAY, beard=GRAY, **kw)
def isaac(c, x, y, s=0.85, **kw): return person(c, x, y, s, robe=ISA, hair=(0.25, 0.15, 0.07), beard=False, **kw)

def wood(c, x, y, s=1.0, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    for k in range(4):
        c.set_source_rgb(0.50 - 0.04 * k, 0.32, 0.17); c.rectangle(-60, -k * 14, 120, 12); c.fill()
    c.set_source_rgb(0.30, 0.20, 0.10); c.rectangle(-8, -50, 6, 56); c.fill(); c.rectangle(30, -50, 6, 56); c.fill()
    c.restore()

def ram(c, x, y, s=1.0, t=0, a=1.0):
    c.push_group(); c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.80, 0.72, 0.58)
    for dx, dy in ((-24, -44), (0, -52), (24, -44), (-10, -32), (14, -32)): c.arc(dx, dy, 22, 0, 6.283); c.fill()
    c.set_source_rgb(0.35, 0.28, 0.22); c.arc(40, -50, 14, 0, 6.283); c.fill()
    c.set_source_rgb(0.55, 0.45, 0.30); c.set_line_width(7); c.arc(36, -58, 13, 3.4, 8.8); c.stroke()
    c.set_source_rgb(0.25, 0.2, 0.15); c.set_line_width(7); c.move_to(-16, -22); c.line_to(-16, 0); c.move_to(16, -22); c.line_to(16, 0); c.stroke()
    c.restore(); c.pop_group_to_source(); c.paint_with_alpha(a)

def bush(c, x, y, s=1.0):
    c.set_source_rgb(0.30, 0.42, 0.22)
    for dx, dy, r in ((-60, -30, 40), (-20, -55, 45), (30, -45, 42), (65, -25, 35), (0, -20, 45)): c.arc(x + dx * s, y + dy * s, r * s, 0, 6.283); c.fill()
    c.set_source_rgb(0.35, 0.25, 0.15); c.set_line_width(3)
    for k in range(6): c.move_to(x - 70 * s + k * 28 * s, y - 10); c.line_to(x - 60 * s + k * 28 * s, y - 70 * s); c.stroke()

def mountain(c, col=(0.55, 0.45, 0.35)):
    c.set_source_rgb(*col); c.move_to(300, GY + 60); c.line_to(1150, 380); c.line_to(1700, GY + 60); c.close_path(); c.fill()

def sc_hook(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night')
    k = ramp(lt, 0.2, 1.0)
    rays(c, CX + 60, -80, 16, 1100, 0.20 * k, t, (1, 0.95, 0.75))
    beam = cairo.LinearGradient(0, 0, 0, GY); beam.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.45 * k); beam.add_color_stop_rgba(1, 1, 0.95, 0.75, 0.05)
    c.set_source(beam); c.move_to(CX - 20, 0); c.line_to(CX + 140, 0); c.line_to(CX + 260, GY + 40); c.line_to(CX - 160, GY + 40); c.close_path(); c.fill()
    abraham(c, CX + 40, GY + 30, kneel=0.8, head_down=-0.7, face=1, arms=((lerp(0.3, 2.4, k), 0.2), (lerp(-0.3, -2.4, k), -0.2)), glow=0.5 * k)
    isaac(c, CX + 250, GY + 30, face=-1, head_down=0.3)

def sc_obey(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, 760, GY - 60 - 20 * lt, 60)
    c.save(); c.translate(-(lt * 50) % 700, 0); hills(c, (0.35, 0.30, 0.38), GY - 50, 70, 1.4, 1.0); c.restore()
    land(c, 'desert')
    x = lerp(700, 1050, lt / max(1, d))
    abraham(c, x, GY + 40, face=1, step=t * 6, arms=((0.3, 0.2), (-0.6, -0.4)))
    p = isaac(c, x + 200, GY + 40, face=1, step=t * 6 + 1)
    wood(c, x + 190, GY - 150, 0.8, 0.2)

def sc_climb(c, lt, d, t):
    sky(c, 'day', t); sun(c, 1500, 180, 50); land(c, 'desert'); mountain(c)
    k = lt / max(1, d)
    x = lerp(620, 860, k); y = lerp(GY + 30, GY - 160, k)
    abraham(c, x + 110, y - 40, face=1 if lt < d * 0.45 else -1, step=t * 6)
    isaac(c, x - 30, y + 20, face=1 if lt < d * 0.35 else 1, step=t * 6 + 1, head_down=-0.5 * ramp(lt, d * 0.35, 0.3))
    wood(c, x - 40, y - 130, 0.7, 0.3)
    a = ramp(lt, d * 0.4, 0.4)
    if a > 0:
        bubble(c, x - 60, y - 330, 150, 110, a); stage_text(c, "?", x - 60, y - 300, 90, (0.3, 0.2, 0.1), a)

def sc_provide(c, lt, d, t):
    sky(c, 'day', t); land(c, 'desert'); mountain(c)
    k = ramp(lt, 0.5, 1.0)
    rays(c, 1100, 0, 12, 900, 0.12 * k, t)
    abraham(c, 1040, GY - 140, face=-1, head_down=-0.6 * k, arms=((lerp(0.3, 1.0, k), 0.6), (-0.3, -0.2)))
    isaac(c, 880, GY - 110, face=1, head_down=-0.7)
    wood(c, 860, GY - 250, 0.7, 0.3)

def altar(c, x, y):
    for r in range(3):
        for k in range(4 - r):
            c.set_source_rgb(0.55 - 0.04 * ((k + r) % 2), 0.50, 0.44); c.rectangle(x - 120 + r * 30 + k * 62, y - 40 - r * 38, 58, 36); c.fill()
    wood(c, x + 10, y - 125, 0.9)

def sc_stop(c, lt, d, t):
    sky(c, 'day', t); sun(c, 1500, 180, 50)
    c.set_source_rgb(0.55, 0.45, 0.35); c.rectangle(0, GY - 20, SW, SH); c.fill()
    flash = ramp(lt, 1.0, 0.3)
    altar(c, 1020, GY)
    isaac(c, 1030, GY - 140, face=-1, kneel=1.0, head_down=0.5 * (1 - flash))
    arm = 1 - ramp(lt, 1.6, 0.5)
    kneel = ramp(lt, 2.0, 0.6)
    abraham(c, 780, GY, face=1, kneel=kneel, head_down=-0.6 * flash, arms=((0.3, 0.2), (lerp(-0.3, -2.7, arm * (1 - kneel)), -0.1)))
    if flash > 0:
        rays(c, 900, -100, 18, 1400, 0.35 * flash * (1 - 0.4 * ramp(lt, 2.0, 1.0)), t, (1, 1, 0.9))
        c.set_source_rgba(1, 1, 0.95, 0.55 * flash * (1 - ramp(lt, 1.4, 0.8))); c.rectangle(0, 0, SW, SH); c.fill()
    a = ramp(lt, d * 0.55, 0.7)
    bush(c, 1250, GY + 10, 0.9)
    ram(c, 1240, GY, 1.0, t, a)

def sc_notson(c, lt, d, t):
    sky(c, 'dusk', t); sun(c, 960, 560, 80)
    c.set_source_rgb(0.45, 0.36, 0.30); c.rectangle(0, GY - 20, SW, SH); c.fill()
    k = ramp(lt, 0.2, 0.8)
    isaac(c, lerp(1100, 1010, k), GY, face=-1, arms=((1.2 * k, 0.8), (-0.3, -0.2)))
    abraham(c, lerp(820, 930, k), GY, face=1, arms=((0.3, 0.2), (-1.3 * k, -0.9 * k)), tears=1.0, t=t)
    bush(c, 1300, GY + 10, 0.8); ram(c, 1290, GY, 0.9, t)

def sc_cross(c, lt, d, t, bright=0.0):
    k = ramp(lt, 0.5, max(1, d - 0.5))
    sky(c, 'night', t)
    c.set_source_rgba(1, 0.70, 0.40, (0.25 + 0.5 * bright) * k + 0.4 * bright); c.rectangle(0, 0, SW, SH); c.fill()
    sun(c, CX, GY - 140, 70, glow=0.4 + 0.6 * max(k, bright))
    if bright > 0: rays(c, CX, GY - 140, 18, 1300, 0.2 * bright, t)
    hills(c, (0.06, 0.04, 0.06), GY + 20, 110, 2.0, 0.0); cross(c, CX, GY - 60, 1.3)

def sc_ref(c, lt, d, t): sc_cross(c, lt, d, t, 0.6)
def sc_verse(c, lt, d, t): sc_cross(c, lt, d, t, 1.0)

import scenes as S
S.SCENES.update(dict(a_hook=sc_hook, a_obey=sc_obey, a_climb=sc_climb, a_provide=sc_provide, a_stop=sc_stop, a_notson=sc_notson, a_cross=sc_cross, a_ref=sc_ref, a_verse=sc_verse))

T = json.load(open('/home/claude/jose/ab_t.json'))
RD.TL = [T]
A = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def banner():
    im = Image.new('RGBA', (1080, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(330): d.line([(0, y), (1080, y)], fill=(10, 8, 20, int(225 if y < 290 else 225 * (330 - y) / 40)))
    f2 = ImageFont.truetype(A, 84)
    for k, (line, col) in enumerate((("Dios le pidió lo que", (255, 255, 255)), ("MÁS AMABA…", (255, 214, 0)))):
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
        tb = RD.text_block([("Entrá en nuestro perfil", 80, RD.WHITE), ("y seguinos para saber más", 56, (235, 225, 210)), ("sobre la fe cristiana", 56, (235, 225, 210)), ("@evangeliodiario97", 46, RD.GOLD)], 1000, 'cta2')
        RD.comp(fr, tb, 40, 420, k)
        return fr
    st, i = RD.stage_at(0, min(t, dur + 0.4), t)
    fr = make_vz(st)
    if t < T['segs'][-3]['s'] - 0.2: RD.comp(fr, BAN, 0, 0, 1.0)
    sgc = T['segs'][-3]
    if sgc['s'] - 0.2 <= t <= sgc['e'] + 0.4:
        tb = RD.text_block([("2.000 años después…", 96, RD.GOLD)], 1000, 'dosmil')
        RD.comp(fr, tb, 40, 430, min(1, (t - sgc['s'] + 0.2) / 0.4, (sgc['e'] + 0.4 - t) / 0.3))
    for j in (i - 1, i):
        if j < 0: continue
        sg = T['segs'][j]
        if j < i and t > T['segs'][i]['s'] - 0.1: continue
        if sg['s'] - 0.1 <= t <= sg['e'] + 0.5:
            a = min(1, (sg['e'] + 0.5 - t) / 0.3)
            big = sg['scene'] in ('a_verse',)
            pv = RD.caption_img(sg, t, 940, 74 if big else 64); RD.comp(fr, pv, (1080 - pv.shape[1]) // 2, 1290, a)
            if sg['scene'] == 'a_verse':
                lab = RD.text_block([("Romanos 8:32 · RV1909", 50, RD.GOLD)], 900, 'rlab'); RD.comp(fr, lab, 90, 1205, a)
    return fr

if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(',')]
        cv2.imwrite('/home/claude/jose/chk_ab.png', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts]))
    else:
        out = '/home/claude/jose/Dios le pidio lo que mas amaba.mp4'
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                              "-i", T['audio'], "-i", "/home/claude/w2/cta.mp3", "-filter_complex",
                              f"[1:a]aresample=44100[a0];[2:a]aresample=44100,adelay={int((CTA_AT+0.3)*1000)}|{int((CTA_AT+0.3)*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0,apad[aout]",
                              "-map", "0:v", "-map", "[aout]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "160k", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for k in range(int(round(TOTAL * 30))): p.stdin.write(frame(k / 30).tobytes())
        p.stdin.close(); p.wait(); assert p.returncode == 0
        os.replace(out + ".tmp.mp4", out); print('ok', TOTAL)
