import sys, os, json, math, subprocess, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/jose')
from lib import *
import render as RD
from PIL import Image, ImageDraw, ImageFont

CX = 960
PH = (0.92, 0.90, 0.85); PUB = (0.45, 0.38, 0.32)
def bag(c, x, y, s=1.0, label=None, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0.62, 0.45, 0.22, a); c.move_to(-34, 0); c.curve_to(-46, -40, -26, -62, -12, -64); c.line_to(12, -64); c.curve_to(26, -62, 46, -40, 34, 0); c.close_path(); c.fill()
    c.set_source_rgba(0.40, 0.26, 0.12, a); c.rectangle(-16, -66, 32, 8); c.fill()
    c.set_source_rgba(1, 0.85, 0.3, a); c.arc(0, -28, 12, 0, 6.283); c.fill()
    c.restore()
    if label: stage_text(c, label, x, y - 80 * s, 52 * s, (1, 0.88, 0.35), a)

def temple(c, t, dark=0.0):
    wall_room(c, mix((0.88, 0.78, 0.60), (0.40, 0.35, 0.32), dark), mix((0.60, 0.48, 0.32), (0.30, 0.24, 0.18), dark))
    c.set_source_rgb(*mix((0.70, 0.55, 0.30), (0.30, 0.24, 0.18), dark)); c.rectangle(1080, GY - 420, 260, 420); c.fill()
    c.set_source_rgb(*mix((0.85, 0.65, 0.25), (0.40, 0.30, 0.15), dark)); c.rectangle(1110, GY - 390, 200, 30); c.fill()
def pharisee(c, x, s=1.05, **kw): return person(c, x, GY + 30, s, robe=PH, hair=(0.18, 0.12, 0.08), beard=(0.18, 0.12, 0.08), collar=True, headband=True, **kw)
def publican(c, x, s=0.95, beat=0.0, t=0, **kw):
    arms = ((0.3, 0.2), (-0.9 - 0.25 * math.sin(t * 6) * beat, -1.6))
    return person(c, x, GY + 30, s, robe=PUB, hair=(0.25, 0.16, 0.09), beard=(0.25, 0.16, 0.09), arms=kw.pop('arms', arms), **kw)
def tag(c, txt_, x, y, a):
    if a <= 0: return
    c.set_source_rgba(0.95, 0.78, 0.30, 0.9 * a); c.rectangle(x - 125, y - 48, 250, 66); c.fill()
    stage_text(c, txt_, x, y, 34, (0.25, 0.15, 0.05), a)
def beam(c, x, k):
    if k <= 0: return
    g = cairo.LinearGradient(0, 0, 0, GY); g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.65 * k); g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0.10 * k)
    c.set_source(g); c.move_to(x - 40, 0); c.line_to(x + 40, 0); c.line_to(x + 170, GY + 40); c.line_to(x - 170, GY + 40); c.close_path(); c.fill()

def f_hook(c, lt, d, t):
    k = ramp(lt, 1.4, 0.6)
    temple(c, t, 0.3 * k)
    pharisee(c, 1150, face=-1, head_down=-0.5, arms=((1.9, 0.2), (-1.9, -0.2)))
    beam(c, 740, k)
    publican(c, 740, beat=1, t=t, face=1, head_down=0.8, glow=0.5 * k)

def f_phar(c, lt, d, t):
    temple(c, t)
    pharisee(c, 960, face=1, head_down=-0.5, arms=((0.3, 0.2), (-0.3, -0.2)))
    for i, w in enumerate(("RELIGIOSO", "RESPETADO", "CUMPLÍA TODO")):
        tag(c, w, 960 + (-170 if i == 0 else 170 if i == 1 else 0), (545 if i < 2 else 455), ramp(lt, 0.4 + i * 0.9, 0.3))

def f_pray(c, lt, d, t):
    temple(c, t)
    pharisee(c, 1080, face=-1, head_down=-0.6, arms=((1.9, 0.2), (-1.9, -0.2)))
    publican(c, 700, s=0.85, face=1, head_down=0.8)
    tag(c, "AYUNO", 840, 560, ramp(lt, d * 0.55, 0.3)); tag(c, "DIEZMO", 1110, 560, ramp(lt, d * 0.75, 0.3))

def f_pub(c, lt, d, t):
    temple(c, t)
    publican(c, 960, face=1, head_down=0.5, arms=((0.3, 0.2), (-1.0, -0.6)))
    bag(c, 1010, GY - 70, 0.6)
    k = ramp(lt, 1.0, 0.6)
    for i, x in enumerate((700, 1230)):
        person(c, x, GY + 30, 0.9, robe=BRO[i + 2], face=1 if (x < 960) == (k > 0.5) else -1, mood=-1,
               arms=((0.3, 0.2), (lerp(-0.3, -1.5, 1 - k), -0.1)) if x < 960 else ((lerp(0.3, 1.5, 1 - k), 0.1), (-0.3, -0.2)))

def f_back(c, lt, d, t):
    temple(c, t)
    c.set_source_rgb(0.25, 0.18, 0.12); c.rectangle(620, GY - 300, 150, 300); c.fill()
    pharisee(c, 1180, s=0.9, face=-1, head_down=-0.6, arms=((1.9, 0.2), (-1.9, -0.2)))
    publican(c, 760, beat=ramp(lt, d * 0.5, 0.3), t=t, face=1, head_down=0.9)

def f_prayer(c, lt, d, t):
    k = ramp(lt, 0.3, 1.2)
    temple(c, t, 0.4)
    beam(c, 960, k)
    publican(c, 960, s=1.15, beat=1, t=t, face=1, kneel=0.7, head_down=0.9, glow=0.6 * k)

def f_just(c, lt, d, t):
    temple(c, t, 0.5)
    beam(c, lerp(800, 700, ramp(lt, 1.0, 2.0)), 1.0)
    c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(1050, 0, 400, SH); c.fill()
    pharisee(c, 1200, s=0.9, face=-1, arms=((0.3, 0.2), (-0.3, -0.2)))
    w = ramp(lt, 1.0, 2.0)
    publican(c, lerp(820, 700, w), face=-1 if w > 0 else 1, step=t * 6 if 0 < w < 1 else 0, glow=0.7, head_down=-0.3, arms=((0.3, 0.2), (-0.3, -0.2)))

def f_after(c, lt, d, t, k=1.0):
    sky(c, 'dawn', t); sun(c, 960, 560, 70); rays(c, 960, 560, 18, 1200, 0.2 * k, t)
    land(c, 'desert')
    publican(c, lerp(880, 1020, ramp(lt, 0, d)), face=1, step=t * 5, glow=0.5 * k, head_down=-0.4, arms=((0.3, 0.2), (-0.3, -0.2)))
def f_ref(c, lt, d, t): f_after(c, lt, d, t, 0.6)
def f_verse(c, lt, d, t): f_after(c, lt, d, t, 1.0)
def f_end(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, 960, GY - 140, 70); rays(c, 960, GY - 140, 18, 1300, 0.22, t)
    hills(c, (0.08, 0.05, 0.07), GY + 20, 110, 2.0, 0.0); cross(c, 960, GY - 60, 1.3)

import scenes as S
S.SCENES.update(dict(f_hook=f_hook, f_phar=f_phar, f_pray=f_pray, f_pub=f_pub, f_back=f_back, f_prayer=f_prayer, f_just=f_just, f_ref=f_ref, f_verse=f_verse, f_end=f_end))

T = json.load(open('/home/claude/jose/fariseo_t.json'))
RD.TL = [T]
A = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def banner():
    im = Image.new('RGBA', (1080, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(330): d.line([(0, y), (1080, y)], fill=(10, 8, 20, int(225 if y < 290 else 225 * (330 - y) / 40)))
    f2 = ImageFont.truetype(A, 80)
    for k, (line, col) in enumerate((("Dos hombres oraron…", (255, 255, 255)), ("y Dios escuchó al PEOR", (255, 214, 0)))):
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
        tb = RD.text_block([("Entrá en nuestro perfil", 80, RD.WHITE), ("y seguinos para saber más", 56, (235, 225, 210)), ("sobre la fe cristiana", 56, (235, 225, 210)), ("@evangeliodiario97", 46, RD.GOLD)], 1000, 'cta6')
        RD.comp(fr, tb, 40, 520, k)
        return fr
    st, i = RD.stage_at(0, min(t, dur + 0.4), t)
    fr = make_vz(st)
    if t < T['segs'][-3]['s'] - 0.2: RD.comp(fr, BAN, 0, 210, 1.0)
    for j in (i - 1, i):
        if j < 0: continue
        sg = T['segs'][j]
        if j < i and t > T['segs'][i]['s'] - 0.1: continue
        if sg['s'] - 0.1 <= t <= sg['e'] + 0.5:
            a = min(1, (sg['e'] + 0.5 - t) / 0.3)
            big = False
            pv = RD.caption_img(sg, t, 940, 74 if big else 64); RD.comp(fr, pv, (1080 - pv.shape[1]) // 2, 1290, a)
            if sg['scene'] == 'f_verse':
                lab = RD.text_block([("Lucas 18:14 · RV1909", 50, RD.GOLD)], 900, 'rlab'); RD.comp(fr, lab, 90, 1205, a)
    return fr

if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1].split(',')]
        cv2.imwrite('/home/claude/jose/chk_far.png', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts]))
    else:
        out = '/home/claude/jose/Dos hombres oraron.mp4'
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                              "-i", T['audio'], "-i", "/home/claude/w2/cta.mp3", "-filter_complex",
                              f"[1:a]aresample=44100[a0];[2:a]aresample=44100,adelay={int((CTA_AT+0.3)*1000)}|{int((CTA_AT+0.3)*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0,apad[aout]",
                              "-map", "0:v", "-map", "[aout]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "160k", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for k in range(int(round(TOTAL * 30))): p.stdin.write(frame(k / 30).tobytes())
        p.stdin.close(); p.wait(); assert p.returncode == 0
        os.replace(out + ".tmp.mp4", out); print('ok', TOTAL)
