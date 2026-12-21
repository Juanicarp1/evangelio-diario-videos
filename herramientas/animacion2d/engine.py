import sys, os, json, math, subprocess, numpy as np, cv2, cairocffi as cairo
sys.path.insert(0, '/home/claude/jose')
from lib import *
import render as RD
import scenes as S
from PIL import Image, ImageDraw, ImageFont
A = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
CX = 960

def fit_font(d, txt_, maxw, size):
    while size > 30:
        f = ImageFont.truetype(A, size)
        if d.textlength(txt_, font=f) <= maxw: return f
        size -= 4
    return ImageFont.truetype(A, size)

def banner(l1, l2):
    im = Image.new('RGBA', (1080, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1080, 330), fill=(32, 22, 58, 240))
    for y in range(330, 360): d.line([(0, y), (1080, y)], fill=(32, 22, 58, int(240 * (360 - y) / 30)))
    f1 = fit_font(d, l1, 880, 62); w = d.textlength(l1, font=f1); d.text(((1080 - w) / 2, 22), l1, font=f1, fill=(255, 255, 255))
    f2 = fit_font(d, l2, 880, 150); w = d.textlength(l2, font=f2)
    d.text(((1080 - w) / 2, 98 + (165 - f2.size) // 2), l2, font=f2, fill=(235, 45, 45), stroke_width=4, stroke_fill=(90, 10, 10))
    return RD.to_pm(im)

def sticker(txt_):
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10))); f = fit_font(d0, txt_, 820, 56); w = int(d0.textlength(txt_, font=f))
    im = Image.new('RGBA', (w + 80, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 74, 110), 18, fill=(20, 15, 10, 255)); d.rounded_rectangle((0, 4, w + 68, 104), 18, fill=(255, 214, 40, 255))
    d.text((34, 14), txt_, font=f, fill=(25, 20, 10))
    return RD.to_pm(im.rotate(-3, expand=True, resample=Image.BICUBIC))

def make_vz(stage):
    crop = stage[280:1080, 600:1320]
    big = cv2.resize(crop, (1080, 1200), interpolation=cv2.INTER_LINEAR)
    top = np.repeat(big[:1], 360, axis=0)
    bot = (np.repeat(big[-1:].astype(np.float32), 360, axis=0) * np.linspace(1, 0.3, 360)[:, None, None]).astype(np.uint8)
    return np.concatenate([top, big, bot], axis=0)

# ---------- shared drawing helpers ----------
def redx(c, x, y, r, k):
    if k <= 0: return
    c.set_source_rgba(0.90, 0.12, 0.12, min(1, k * 1.5)); c.set_line_width(24); c.set_line_cap(cairo.LINE_CAP_ROUND)
    k1 = min(1, k * 2); c.move_to(x - r, y - r); c.line_to(x - r + 2 * r * k1, y - r + 2 * r * k1); c.stroke()
    if k > 0.5:
        k2 = (k - 0.5) * 2; c.move_to(x + r, y - r); c.line_to(x + r - 2 * r * k2, y - r + 2 * r * k2); c.stroke()

def tag(c, txt_, x, y, a, size=34, w=None):
    if a <= 0: return
    c.select_font_face("DejaVu Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    tw = c.text_extents(txt_)[4] if w is None else w
    c.set_source_rgba(0.95, 0.78, 0.30, 0.92 * a); c.rectangle(x - tw / 2 - 18, y - size - 8, tw + 36, size + 24); c.fill()
    stage_text(c, txt_, x, y, size, (0.25, 0.15, 0.05), a)

def heart(c, x, y, r, col=(0.85, 0.15, 0.20), a=1.0):
    c.set_source_rgba(*col, a); c.move_to(x, y + r)
    c.curve_to(x - r * 1.6, y - r * 0.2, x - r * 0.8, y - r * 1.4, x, y - r * 0.5)
    c.curve_to(x + r * 0.8, y - r * 1.4, x + r * 1.6, y - r * 0.2, x, y + r); c.close_path(); c.fill()

def sky_hand(c, x, y, k, t):
    if k <= 0: return
    g = cairo.LinearGradient(0, 0, 0, y); g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.6 * k); g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0.15 * k)
    c.set_source(g); c.move_to(x - 70, 0); c.line_to(x + 70, 0); c.line_to(x + 140, y + 40); c.line_to(x - 140, y + 40); c.close_path(); c.fill()
    c.set_source_rgba(1, 0.92, 0.75, k); c.set_line_width(46); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(x, -20); c.line_to(x, y - 40); c.stroke()
    c.arc(x, y - 30, 42, 0, 6.283); c.fill()
    c.set_line_width(16)
    for dx in (-30, -10, 10, 30): c.move_to(x + dx, y - 20); c.line_to(x + dx * 1.2, y + 30); c.stroke()

def end_cross(c, lt, d, t, k=1.0):
    sky(c, 'dawn', t); sun(c, CX, GY - 140, 70); rays(c, CX, GY - 140, 18, 1300, 0.22 * k, t)
    hills(c, (0.08, 0.05, 0.07), GY + 20, 110, 2.0, 0.0); cross(c, CX, GY - 60, 1.3)

def garden(c, t, dusk=0.0):
    sky(c, 'day' if dusk < 0.5 else 'dusk', t); land(c, 'green')
    for x, s in ((640, 0.9), (1290, 1.0)):
        c.set_source_rgb(0.40, 0.28, 0.16); c.rectangle(x - 14, GY - 230 * s, 28, 230 * s); c.fill()
        c.set_source_rgb(0.22, 0.50, 0.25)
        for dx, dy, r in ((-60, -260, 70), (0, -300, 80), (60, -260, 70)): c.arc(x + dx * s, GY + dy * s, r * s, 0, 6.283); c.fill()
    for i in range(14):
        c.set_source_rgb(*[(0.95, 0.4, 0.5), (1, 0.85, 0.3), (0.7, 0.5, 0.95)][i % 3]); c.arc(620 + (i * 53) % 720, GY + 30 + (i * 37) % 60, 8, 0, 6.283); c.fill()

def big_tree(c, x, t, fruits=True, fcol=(0.95, 0.55, 0.20)):
    c.set_source_rgb(0.40, 0.26, 0.14); c.move_to(x - 40, GY + 20); c.line_to(x - 22, GY - 220); c.line_to(x + 22, GY - 220); c.line_to(x + 40, GY + 20); c.close_path(); c.fill()
    c.set_source_rgb(0.18, 0.45, 0.22)
    for dx, dy, r in ((-150, -300, 95), (-60, -370, 110), (70, -370, 110), (160, -300, 95), (0, -280, 110)): c.arc(x + dx, GY + dy + 40, r, 0, 6.283); c.fill()
    if fruits:
        for i in range(9):
            fx = x - 170 + (i * 47) % 340; fy = GY - 330 + (i * 61) % 170
            c.set_source_rgb(*fcol); c.arc(fx, fy + 3 * math.sin(t * 2 + i), 16, 0, 6.283); c.fill()

def apple(c, x, y, r):
    c.set_source_rgb(0.85, 0.12, 0.15); c.arc(x - r * 0.35, y, r, 0, 6.283); c.fill(); c.arc(x + r * 0.35, y, r, 0, 6.283); c.fill()
    c.set_source_rgb(0.35, 0.22, 0.10); c.set_line_width(r * 0.15); c.move_to(x, y - r * 0.8); c.line_to(x + r * 0.1, y - r * 1.3); c.stroke()
    c.set_source_rgb(0.25, 0.55, 0.20); c.save(); c.translate(x + r * 0.35, y - r * 1.2); c.rotate(-0.5); c.scale(1, 0.5); c.arc(0, 0, r * 0.4, 0, 6.283); c.restore(); c.fill()
    c.set_source_rgba(1, 1, 1, 0.35); c.arc(x - r * 0.6, y - r * 0.4, r * 0.25, 0, 6.283); c.fill()

def snake(c, x, y, t, s=1.0):
    c.set_source_rgb(0.25, 0.45, 0.20); c.set_line_width(22 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - 120 * s, y)
    for k in range(1, 9): c.line_to(x - 120 * s + k * 30 * s, y + 18 * s * math.sin(k * 1.2 + t * 3))
    c.stroke(); c.set_source_rgb(0.20, 0.38, 0.16); c.arc(x + 130 * s, y + 18 * s * math.sin(9 * 1.2 + t * 3), 20 * s, 0, 6.283); c.fill()
    c.set_source_rgb(1, 0.9, 0.2); c.arc(x + 138 * s, y - 6 * s + 18 * s * math.sin(9 * 1.2 + t * 3), 4 * s, 0, 6.283); c.fill()

def frame_picture(c, x, y, w, h):
    c.set_source_rgb(0.75, 0.55, 0.20); c.rectangle(x - w / 2 - 20, y - h / 2 - 20, w + 40, h + 40); c.fill()
    c.set_source_rgb(0.35, 0.30, 0.25); c.rectangle(x - w / 2, y - h / 2, w, h); c.fill()

def wall_climb(c, t):
    sky(c, 'dusk', t); land(c, 'desert')
    c.set_source_rgb(0.50, 0.42, 0.38); c.rectangle(1000, GY - 420, 400, 420); c.fill()
    c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(3)
    for r in range(0, 420, 50): c.move_to(1000, GY - r); c.line_to(1400, GY - r); c.stroke()

def boxes(c, x, y, n, t, shake=0.0):
    for i in range(n):
        c.set_source_rgb(0.65 - 0.03 * (i % 3), 0.48, 0.28); bx = x - 55 + 3 * math.sin(t * 20 + i) * shake
        c.rectangle(bx, y - (i + 1) * 46, 110, 42); c.fill()
        c.set_source_rgba(0, 0, 0, 0.2); c.rectangle(bx + 50, y - (i + 1) * 46, 10, 42); c.fill()

def pig(c, x, y, s, t):
    c.set_source_rgb(0.95, 0.70, 0.72); c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.scale(1, 0.6); c.arc(0, -70, 60, 0, 6.283); c.restore(); c.fill(); c.arc(60, -50, 26, 0, 6.283); c.fill()
    c.set_source_rgb(0.85, 0.55, 0.58); c.arc(80, -48, 10, 0, 6.283); c.fill()
    c.set_line_width(10); c.set_source_rgb(0.95, 0.70, 0.72)
    for dx in (-30, 30): c.move_to(dx, -30); c.line_to(dx + 4 * math.sin(t * 4 + dx), 0); c.stroke()
    c.restore()

def tomb(c, x, open_=0.0, light=0.0):
    c.set_source_rgb(0.42, 0.38, 0.34); c.arc(x, GY, 190, math.pi, 2 * math.pi); c.fill()
    c.set_source_rgb(0.06, 0.05, 0.05); c.arc(x, GY, 80, math.pi, 2 * math.pi); c.fill()
    if light > 0: c.set_source_rgba(1, 0.95, 0.75, light); c.arc(x, GY, 78, math.pi, 2 * math.pi); c.fill()
    c.set_source_rgb(0.55, 0.50, 0.46); c.arc(x + 160 * open_, GY - 70, 85, 0, 6.283); c.fill()

def house_section(c, x, t):
    c.set_source_rgb(0.82, 0.70, 0.50); c.rectangle(x - 300, GY - 330, 600, 330); c.fill()
    c.set_source_rgb(0.60, 0.46, 0.30); c.rectangle(x - 320, GY - 350, 640, 26); c.fill(); c.rectangle(x - 300, GY - 170, 600, 14); c.fill()
    c.set_source_rgb(0.70, 0.58, 0.40); c.rectangle(x - 280, GY - 155, 560, 155); c.fill()

def manger(c, x, y, s=1.0):
    c.set_source_rgb(0.55, 0.40, 0.25); c.move_to(x - 80 * s, y - 60 * s); c.line_to(x + 80 * s, y - 60 * s); c.line_to(x + 60 * s, y); c.line_to(x - 60 * s, y); c.close_path(); c.fill()
    c.set_source_rgb(0.95, 0.82, 0.40)
    for k in range(9): c.move_to(x - 70 * s + k * 17 * s, y - 58 * s); c.line_to(x - 60 * s + k * 15 * s, y - 80 * s); c.set_line_width(4); c.stroke()

def cow(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.55, 0.40, 0.30); c.save(); c.scale(1, 0.55); c.arc(0, -130, 70, 0, 6.283); c.restore(); c.fill()
    c.arc(-75, -60 + 4 * math.sin(t * 2), 24, 0, 6.283); c.fill()
    c.set_line_width(12)
    for dx in (-40, -20, 25, 45): c.move_to(dx, -45); c.line_to(dx, 0); c.stroke()
    c.restore()

def coins(c, x, y, n, t, a=1.0):
    for j in range(n):
        c.set_source_rgba(1, 0.85, 0.3, a); c.arc(x - 90 + (j % 7) * 30 + (j // 7 % 2) * 15, y - (j // 7) * 22, 14, 0, 6.283); c.fill()
        c.set_source_rgba(0.85, 0.65, 0.15, a); c.arc(x - 90 + (j % 7) * 30 + (j // 7 % 2) * 15, y - (j // 7) * 22, 8, 0, 6.283); c.fill()

JES = (0.96, 0.94, 0.90)
def jesus(c, x, y=None, s=1.05, **kw): return person(c, x, GY + 30 if y is None else y, s, robe=JES, hair=(0.28, 0.18, 0.10), beard=(0.28, 0.18, 0.10), **kw)

# ---------- engine ----------
def build(cfg):
    T = json.load(open(cfg['tl']))
    RD.TL = [T]
    S.SCENES.update(cfg['scenes'])
    BAN = banner(*cfg['title'])
    STK = [(sticker(txt_), a, b) for txt_, a, b in cfg['stickers']]
    dur = T['dur']; CTA_AT = dur + 0.5; TOTAL = CTA_AT + 4.8
    def frame(t):
        if t >= CTA_AT:
            st = RD.cta_stage(t); fr = make_vz(st)
            k = min(1, (t - CTA_AT) / 0.4)
            tb = RD.text_block([("Entrá en nuestro perfil", 80, RD.WHITE), ("y seguinos para saber más", 56, (235, 225, 210)), ("sobre la fe cristiana", 56, (235, 225, 210)), ("@evangeliodiario97", 46, RD.GOLD)], 1000, 'ctaE')
            RD.comp(fr, tb, 40, 520, k); return fr
        st, i = RD.stage_at(0, min(t, dur + 0.4), t)
        fr = make_vz(st)
        RD.comp(fr, BAN, 0, 300, 1.0)
        cover = t < 0.15
        for pm, a, b in ([] if cover else STK):
            a0 = T['segs'][a]['s']; a1 = T['segs'][b]['e']
            if a0 - 0.1 <= t <= a1 + 0.3:
                pop = min(1, (t - a0 + 0.1) / 0.15); al = min(1, (a1 + 0.3 - t) / 0.25)
                RD.comp(fr, pm, (1080 - pm.shape[1]) // 2, 1150 - int(20 * (1 - pop)), al * pop)
        for j in ([] if cover else (i - 1, i)):
            if j < 0: continue
            sg = T['segs'][j]
            if j < i and t > T['segs'][i]['s'] - 0.1: continue
            if sg['s'] - 0.1 <= t <= sg['e'] + 0.5:
                a = min(1, (sg['e'] + 0.5 - t) / 0.3)
                pv = RD.caption_img(sg, t, 860, 62); RD.comp(fr, pv, (1080 - pv.shape[1]) // 2, 1290, a)
                if sg['scene'] == cfg['verse_scene']:
                    lab = RD.text_block([(cfg['verse_label'] + " · RV1909", 50, RD.GOLD)], 900, 'vl' + cfg['id']); RD.comp(fr, lab, 90, 1205, a)
        return fr
    return T, frame, CTA_AT, TOTAL

def test(cfg, ts):
    T, frame, _, _ = build(cfg)
    cv2.imwrite(f"/home/claude/jose/chk_{cfg['id']}.png", np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts]))

def render(cfg):
    T, frame, CTA_AT, TOTAL = build(cfg)
    out = '/home/claude/jose/out8/' + cfg['out']
    os.makedirs('/home/claude/jose/out8', exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                          "-i", T['audio'], "-i", cfg.get("cta_audio", "/home/claude/w2/cta.mp3"), "-filter_complex",
                          f"[1:a]aresample=44100[a0];[2:a]aresample=44100,adelay={int((CTA_AT+0.3)*1000)}|{int((CTA_AT+0.3)*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0,apad[aout]",
                          "-map", "0:v", "-map", "[aout]", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    for k in range(int(round(TOTAL * 30))): p.stdin.write(frame(k / 30).tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    os.replace(out + ".tmp.mp4", out); print('ok', cfg['out'], round(TOTAL, 1))
