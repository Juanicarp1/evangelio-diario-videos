import sys, os, json, math, subprocess, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/jose')
from lib import *
import render as RD
from PIL import Image, ImageDraw, ImageFont

CX = 960
SHEP = (0.55, 0.42, 0.30)
def shepherd(c, x, y, s=0.95, carry=0.0, lantern=0.0, t=0, **kw):
    if carry > 0:
        c.save(); c.translate(x, y - 178 * s); c.scale(s, s)
        c.set_source_rgb(0.97, 0.97, 0.94)
        for dx in (-80, -55, -30, 30, 55, 80): c.arc(dx, 0, 26, 0, 6.283); c.fill()
        c.rectangle(-80, -26, 160, 52); c.fill()
        c.set_source_rgb(0.2, 0.2, 0.2); c.arc(108, -8, 16, 0, 6.283); c.fill()
        c.restore()
    p = person(c, x, y, s, robe=SHEP, hair=(0.25, 0.16, 0.09), beard=(0.30, 0.20, 0.12), headband=False, **kw)
    c.set_source_rgb(0.45, 0.30, 0.15); c.set_line_width(7)
    hx, hy = p['hr']; c.move_to(hx, hy - 120); c.line_to(hx + 4, hy + 90); c.stroke()
    c.arc(hx - 14, hy - 120, 14, 3.14, 6.28); c.stroke()
    if lantern > 0:
        lx, ly = p['hl']
        rg = cairo.RadialGradient(lx, ly + 20, 0, lx, ly + 20, 260); rg.add_color_stop_rgba(0, 1, 0.8, 0.4, 0.55 * lantern); rg.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
        c.set_source(rg); c.arc(lx, ly + 20, 260, 0, 6.283); c.fill()
        c.set_source_rgb(0.3, 0.25, 0.2); c.rectangle(lx - 12, ly + 5, 24, 32); c.fill()
        c.set_source_rgba(1, 0.85, 0.4, lantern); c.rectangle(lx - 8, ly + 10, 16, 22); c.fill()
    return p

def flock(c, x0, y0, n, t, s=0.55, cols=8):
    for i in range(n):
        sheep(c, x0 + (i % cols) * 52 + (i // cols % 2) * 20 + 4 * math.sin(t + i), y0 + (i // cols) * 26, s, t + i)

def big_num(c, txt_, x, y, a, rgb=(1, 1, 1), size=110):
    stage_text(c, txt_, x, y, size, rgb, a)

def o_hook(c, lt, d, t):
    sky(c, 'dusk', t); sun(c, 1250, 620, 55); land(c, 'green')
    flock(c, 610, GY - 40, 24, t, 0.45, 6)
    k = ramp(lt, 0.5, d)
    shepherd(c, lerp(980, 1150, k), GY + 30, face=1, step=t * 6)
    c.set_source_rgb(0.45, 0.42, 0.40); c.move_to(1220, GY - 60); c.line_to(1330, GY - 60); c.line_to(1310, GY - 140); c.line_to(1240, GY - 140); c.close_path(); c.fill()
    sheep(c, 1280, GY - 140, 0.55, t)
    big_num(c, "99", 760, 560, ramp(lt, 0.2, 0.4), (1, 1, 1)); big_num(c, "1", 1270, 560, ramp(lt, 1.2, 0.4), (1, 0.85, 0.3))

def o_count(c, lt, d, t):
    sky(c, 'day', t); sun(c, 1250, 330, 45); land(c, 'green')
    n = min(99, int(lt / max(0.5, d - 0.8) * 99))
    flock(c, 620, GY - 30, min(30, n // 3 + 1), t, 0.45, 6)
    shepherd(c, 1150, GY + 30, face=-1, arms=((1.2, 0.3), (-0.3, -0.2)))
    big_num(c, str(n), 960, 560, 1.0)
    if lt > d - 0.8: big_num(c, "?", 1240, 660, ramp(lt, d - 0.8, 0.3), (1, 0.4, 0.3), 120)

def o_ninety(c, lt, d, t):
    sky(c, 'day', t); land(c, 'green'); flock(c, 620, GY - 30, 30, t, 0.45, 6)
    shepherd(c, 1150, GY + 30, face=1, arms=((0.3, 0.2), (-2.4, -2.4)), head_down=-0.4)
    big_num(c, "99 / 100", 960, 560, ramp(lt, 0.2, 0.4))

def o_search(c, lt, d, t):
    sky(c, 'night', t); moon_shape(c, 1250, 330, 34)
    c.save(); c.translate(-(lt * 60) % 700, 0); hills(c, (0.10, 0.12, 0.18), GY - 40, 90, 1.2, 0.5); c.restore()
    land(c, 'night')
    shepherd(c, lerp(700, 1000, lt / max(1, d)), GY + 30, face=1, step=t * 6, lantern=1.0)
    c.set_source_rgb(0.20, 0.30, 0.18)
    for i in range(4): c.arc(1250 + i * 25, GY + 10 - (i % 2) * 20, 30, 0, 6.283); c.fill()
    sheep(c, 1270, GY - 10, 0.5, t)

def o_found(c, lt, d, t):
    sky(c, 'night', t); land(c, 'night')
    k = ramp(lt, 0.8, 0.8)
    rays(c, 960, GY - 150, 14, 700, 0.16 * k, t, (1, 0.85, 0.5))
    if k < 0.5:
        shepherd(c, 900, GY + 30, face=1, lantern=1.0, kneel=ramp(lt, 0.0, 0.6), arms=((0.3, 0.2), (-1.3, -0.3)))
        sheep(c, 1080, GY + 20, 0.55, t)
    else:
        shepherd(c, 960, GY + 30, face=1, carry=1.0, lantern=0.8, arms=((2.6, 1.0), (-2.6, -1.0)), glow=0.5 * k)

def o_friends(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, 960, 640, 60); land(c, 'green')
    shepherd(c, 960, GY + 30, face=1, carry=1.0, arms=((2.6, 1.0), (-2.6, -1.0)))
    for i, x in enumerate((700, 800, 1150, 1250)):
        up = 0.5 + 0.5 * math.sin(t * 5 + i)
        person(c, x, GY + 40 - 20 * up, 0.75, robe=BRO[i], face=1 if x < 960 else -1, arms=((2.4, 0.2), (-2.4, -0.2)))
    for i in range(14):
        ph = (t * 0.6 + i * 0.07) % 1; star(c, 700 + (i * 53) % 560, 380 + 300 * ph, 8, 1 - ph)

def o_after(c, lt, d, t, k=1.0):
    sky(c, 'dawn', t); sun(c, 960, 600, 70); rays(c, 960, 600, 18, 1200, 0.2 * k, t)
    hills(c, (0.12, 0.10, 0.12), GY, 60, 1.5, 1.0)
    shepherd(c, lerp(820, 1000, ramp(lt, 0, d)), GY + 20, face=1, carry=1.0, step=t * 5, arms=((2.6, 1.0), (-2.6, -1.0)))
def o_ref(c, lt, d, t): o_after(c, lt, d, t, 0.6)
def o_verse(c, lt, d, t): o_after(c, lt, d, t, 1.0)
def o_end(c, lt, d, t): o_after(c, lt, d, t, 1.0)

import scenes as S
S.SCENES.update(dict(o_hook=o_hook, o_count=o_count, o_ninety=o_ninety, o_search=o_search, o_found=o_found, o_friends=o_friends, o_ref=o_ref, o_verse=o_verse, o_end=o_end))

T = json.load(open('/home/claude/jose/oveja_t.json'))
RD.TL = [T]
A = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def banner():
    im = Image.new('RGBA', (1080, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(330): d.line([(0, y), (1080, y)], fill=(10, 8, 20, int(225 if y < 290 else 225 * (330 - y) / 40)))
    f2 = ImageFont.truetype(A, 80)
    for k, (line, col) in enumerate((("Tenía 100 ovejas…", (255, 255, 255)), ("y dejó 99 por UNA", (255, 214, 0)))):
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
        tb = RD.text_block([("Entrá en nuestro perfil", 80, RD.WHITE), ("y seguinos para saber más", 56, (235, 225, 210)), ("sobre la fe cristiana", 56, (235, 225, 210)), ("@evangeliodiario97", 46, RD.GOLD)], 1000, 'cta4')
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
            if sg['scene'] == 'o_verse':
                lab = RD.text_block([("Lucas 19:10 · RV1909", 50, RD.GOLD)], 900, 'rlab'); RD.comp(fr, lab, 90, 1205, a)
    return fr

if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(',')]
        cv2.imwrite('/home/claude/jose/chk_oveja.png', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts]))
    else:
        out = '/home/claude/jose/Tenia 100 ovejas.mp4'
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                              "-i", T['audio'], "-i", "/home/claude/w2/cta.mp3", "-filter_complex",
                              f"[1:a]aresample=44100[a0];[2:a]aresample=44100,adelay={int((CTA_AT+0.3)*1000)}|{int((CTA_AT+0.3)*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0,apad[aout]",
                              "-map", "0:v", "-map", "[aout]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "160k", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for k in range(int(round(TOTAL * 30))): p.stdin.write(frame(k / 30).tobytes())
        p.stdin.close(); p.wait(); assert p.returncode == 0
        os.replace(out + ".tmp.mp4", out); print('ok', TOTAL)
