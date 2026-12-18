import sys, os, json, math, subprocess, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/jose')
from lib import *
import render as RD
from PIL import Image, ImageDraw, ImageFont

CX = 960
ZAQ = (0.50, 0.22, 0.48); JES = (0.96, 0.94, 0.90)
def jesus(c, x, **kw): return person(c, x, GY + 30, 1.05, robe=JES, hair=(0.28, 0.18, 0.10), beard=(0.28, 0.18, 0.10), **kw)
def zaq(c, x, y=None, **kw): return person(c, x, GY + 30 if y is None else y, 0.72, robe=ZAQ, hair=(0.15, 0.10, 0.06), beard=(0.15, 0.10, 0.06), collar=True, **kw)
def street(c, t):
    sky(c, 'day', t); sun(c, 700, 330, 45); land(c, 'desert')
    c.set_source_rgb(0.86, 0.74, 0.55); c.rectangle(560, GY - 300, 180, 300); c.fill(); c.rectangle(1340, GY - 260, 200, 260); c.fill()
def tree(c, x=1110, sway=0.0, t=0):
    c.set_source_rgb(0.42, 0.30, 0.18); c.move_to(x - 30, GY + 20); c.line_to(x - 18, GY - 200); c.line_to(x + 18, GY - 200); c.line_to(x + 30, GY + 20); c.close_path(); c.fill()
    c.set_line_width(16); c.move_to(x, GY - 160); c.line_to(x - 110, GY - 230); c.stroke(); c.move_to(x, GY - 180); c.line_to(x + 100, GY - 250); c.stroke()
def canopy(c, x=1110, t=0):
    c.set_source_rgb(0.25, 0.50, 0.25)
    for dx, dy, r in ((-140, -380, 80), (-60, -440, 95), (50, -450, 95), (140, -390, 80), (0, -360, 90), (-90, -320, 60), (100, -320, 60)):
        c.arc(x + dx + 3 * math.sin(t + dx), GY + dy + 130, r * 0.9, 0, 6.283); c.fill()
def crowd(c, t, n=6, x0=640, gap=95, face=1, angry=0.0, look_up=0.0):
    for i in range(n):
        x = x0 + i * gap
        up = angry * (0.5 + 0.5 * math.sin(t * 6 + i))
        person(c, x, GY + 60 + (i % 2) * 15, 0.92, robe=BRO[i % 6], face=face if i % 2 == 0 else -face, mood=-1 if angry > 0 else 0, head_down=-0.4 * look_up,
               arms=((0.3, 0.2), (-0.3 - 1.4 * up, -0.2)) if angry > 0 else ((0.3, 0.2), (-0.3, -0.2)))

def z_hook(c, lt, d, t):
    street(c, t); tree(c)
    canopy(c, t=t)
    zaq(c, 1090, GY - 170, face=-1, head_down=-0.3, arms=((0.6, 0.3), (-1.2, -0.5)))
    k = ramp(lt, 1.3, 0.6)
    rays(c, 860, GY - 200, 12, 700, 0.10 * k, t)
    jesus(c, 860, face=1, head_down=-0.7 * k, arms=((0.3, 0.2), (lerp(-0.3, -2.3, k), -0.1)), glow=0.4 * k)
    crowd(c, t, 4, 640, 260, angry=1.0 - k)

def tagz(c, txt_, x, y, a):
    if a <= 0: return
    c.set_source_rgba(0.95, 0.78, 0.30, 0.9 * a); c.rectangle(x - 150, y - 48, 300, 66); c.fill()
    stage_text(c, txt_, x, y, 34, (0.25, 0.15, 0.05), a)

def z_who(c, lt, d, t):
    street(c, t)
    person(c, 780, GY + 40, 1.0, robe=BRO[0], face=1, mood=-1); person(c, 1150, GY + 40, 1.0, robe=BRO[1], face=-1, mood=-1)
    zaq(c, 960, face=1, arms=((0.3, 0.2), (-1.0, -0.6)))
    c.set_source_rgb(1, 0.85, 0.3)
    for j in range(5): c.arc(1010 + (j % 3) * 18, GY - 60 - (j // 3) * 18, 9, 0, 6.283); c.fill()
    tagz(c, "COBRADOR", 960, 520, ramp(lt, 0.3, 0.3)); tagz(c, "RICO", 840, 610, ramp(lt, d * 0.55, 0.3)); tagz(c, "BAJITO", 1080, 610, ramp(lt, d * 0.75, 0.3))

def z_tree(c, lt, d, t):
    street(c, t); tree(c)
    k = ramp(lt, 0.8, 1.4)
    canopy(c, t=t)
    zx = lerp(860, 1090, ramp(lt, 0.2, 0.7)); zy = lerp(GY + 30, GY - 170, k)
    zaq(c, zx, zy, face=1, step=t * 8 if k < 1 else 0, arms=((2.4, 0.3), (-2.4, -0.3)) if 0 < k < 1 else ((0.6, 0.3), (-1.2, -0.5)), head_down=-0.3)
    crowd(c, t, 5, 650, 120)

def z_jesus(c, lt, d, t):
    street(c, t); tree(c)
    canopy(c, t=t)
    zaq(c, 1090, GY - 170, face=-1, head_down=0.3, arms=((0.6, 0.3), (-1.2, -0.5)))
    k = ramp(lt, 0.0, 1.6); st = ramp(lt, 1.8, 0.5)
    crowd(c, t, 3, 650, 110)
    jesus(c, lerp(700, 980, k), face=1, step=t * 6 if k < 1 else 0, head_down=-0.8 * st, arms=((0.3, 0.2), (lerp(-0.3, -2.3, st), -0.1)), glow=0.4 * st)
    rays(c, 1090, GY - 220, 12, 600, 0.12 * st, t)

def z_verse(c, lt, d, t):
    street(c, t); tree(c); canopy(c, t=t)
    k = ramp(lt, 1.0, 1.2)
    zaq(c, lerp(1090, 1060, k), lerp(GY - 170, GY + 30, k), face=-1, arms=((2.2, 0.4), (-2.2, -0.4)))
    jesus(c, 880, face=1, arms=((0.3, 0.2), (-1.3, -0.3)), glow=0.4)
    crowd(c, t, 2, 640, 100, look_up=1)

def z_return(c, lt, d, t):
    street(c, t)
    zaq(c, 960, face=1, arms=((0.3, 0.2), (-1.6, -0.2)))
    for i, x in enumerate((700, 1220)):
        person(c, x, GY + 40, 0.95, robe=BRO[i + 2], face=1 if x < 960 else -1, arms=((2.3, 0.2), (-2.3, -0.2)))
    for j in range(16):
        ph = (t * 0.9 + j / 16) % 1; tx = 700 if j % 2 else 1220
        c.set_source_rgba(1, 0.85, 0.3, 1 - ph * 0.3); c.arc(lerp(1000, tx, ph), GY - 120 - 160 * math.sin(math.pi * ph), 10, 0, 6.283); c.fill()
    stage_text(c, "x4", 960, 560, 130, (1, 0.88, 0.35), ramp(lt, 0.5, 0.4))

def z_end(c, lt, d, t):
    wall_room(c, (0.92, 0.80, 0.58), columns=False)
    k = ramp(lt, 0.3, 1.0)
    rays(c, 960, GY - 200, 16, 1000, 0.16 * k, t)
    c.set_source_rgb(0.50, 0.33, 0.18); c.rectangle(780, GY - 110, 360, 18); c.fill(); c.rectangle(800, GY - 92, 14, 92); c.fill(); c.rectangle(1105, GY - 92, 14, 92); c.fill()
    c.set_source_rgb(0.85, 0.60, 0.30); c.arc(900, GY - 122, 16, 0, 6.283); c.fill()
    c.set_source_rgb(0.6, 0.15, 0.25); c.arc(1010, GY - 122, 12, 0, 6.283); c.fill()
    jesus(c, 1200, face=-1, kneel=0.5, glow=0.4 * k, arms=((1.0, 0.6), (-0.3, -0.2)))
    zaq(c, 720, face=1, kneel=0.3, arms=((0.3, 0.2), (-1.0, -0.8)))

import scenes as S
S.SCENES.update(dict(z_hook=z_hook, z_who=z_who, z_tree=z_tree, z_jesus=z_jesus, z_verse=z_verse, z_return=z_return, z_end=z_end))

T = json.load(open('/home/claude/jose/zaqueo_t.json'))
RD.TL = [T]
A = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def banner():
    im = Image.new('RGBA', (1080, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(330): d.line([(0, y), (1080, y)], fill=(10, 8, 20, int(225 if y < 290 else 225 * (330 - y) / 40)))
    f2 = ImageFont.truetype(A, 72)
    for k, (line, col) in enumerate((("Era el más ODIADO de la ciudad…", (255, 255, 255)), ("y Jesús eligió SU casa", (255, 214, 0)))):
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
        tb = RD.text_block([("Entrá en nuestro perfil", 80, RD.WHITE), ("y seguinos para saber más", 56, (235, 225, 210)), ("sobre la fe cristiana", 56, (235, 225, 210)), ("@evangeliodiario97", 46, RD.GOLD)], 1000, 'cta7')
        RD.comp(fr, tb, 40, 520, k)
        return fr
    st, i = RD.stage_at(0, min(t, dur + 0.4), t)
    fr = make_vz(st)
    if t < T['segs'][-1]['e'] + 0.3: RD.comp(fr, BAN, 0, 210, 1.0)
    for j in (i - 1, i):
        if j < 0: continue
        sg = T['segs'][j]
        if j < i and t > T['segs'][i]['s'] - 0.1: continue
        if sg['s'] - 0.1 <= t <= sg['e'] + 0.5:
            a = min(1, (sg['e'] + 0.5 - t) / 0.3)
            big = False
            pv = RD.caption_img(sg, t, 940, 74 if big else 64); RD.comp(fr, pv, (1080 - pv.shape[1]) // 2, 1290, a)
            if sg['scene'] == 'z_verse':
                lab = RD.text_block([("Lucas 19:5 · RV1909", 50, RD.GOLD)], 900, 'rlab'); RD.comp(fr, lab, 90, 1205, a)
    return fr

if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(',')]
        cv2.imwrite('/home/claude/jose/chk_zaq.png', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts]))
    else:
        out = '/home/claude/jose/Era el mas odiado.mp4'
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                              "-i", T['audio'], "-i", "/home/claude/w2/cta.mp3", "-filter_complex",
                              f"[1:a]aresample=44100[a0];[2:a]aresample=44100,adelay={int((CTA_AT+0.3)*1000)}|{int((CTA_AT+0.3)*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0,apad[aout]",
                              "-map", "0:v", "-map", "[aout]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "160k", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for k in range(int(round(TOTAL * 30))): p.stdin.write(frame(k / 30).tobytes())
        p.stdin.close(); p.wait(); assert p.returncode == 0
        os.replace(out + ".tmp.mp4", out); print('ok', TOTAL)
