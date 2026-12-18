import sys, math, json, os, numpy as np, cairocffi as cairo
sys.argv = ['x']
exec(open('/home/claude/w2/long.py').read().split("if __name__")[0])
from PIL import Image, ImageDraw
W_, H_ = 1080, 1920
T = json.load(open('/home/claude/w2/serie1_t.json'))
O = 1.6

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def surf():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W_, H_); return s, cairo.Context(s)
def to_bgra(s): return np.ndarray((H_, W_, 4), np.uint8, s.get_data()).copy()
def comp_pm(bg, a, alpha=1.0):
    if alpha <= 0: return bg
    A = a[..., 3:4].astype(np.float32) / 255 * alpha
    return np.clip(bg.astype(np.float32) * (1 - A) + a[..., :3].astype(np.float32) * alpha, 0, 255).astype(np.uint8)
def pil_to_pm(im):
    a = np.asarray(im).astype(np.float32); al = a[..., 3:4] / 255
    out = np.zeros((im.height, im.width, 4), np.uint8)
    out[..., :3] = (a[..., [2, 1, 0]] * al).astype(np.uint8); out[..., 3] = a[..., 3].astype(np.uint8)
    return out

# ---------- characters ----------
SKIN = (0.90, 0.72, 0.54)
def limb(c, x0, y0, ang, l1, ang2, l2, col, w=15):
    x1 = x0 + l1 * math.sin(ang); y1 = y0 + l1 * math.cos(ang)
    x2 = x1 + l2 * math.sin(ang + ang2); y2 = y1 + l2 * math.cos(ang + ang2)
    c.set_source_rgb(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x0, y0); c.line_to(x1, y1); c.line_to(x2, y2); c.stroke()
    c.set_source_rgb(*SKIN); c.arc(x2, y2, w * 0.55, 0, 6.283); c.fill()

def figure(c, x, y, tunic, scale=1.0, hair=(0.25, 0.16, 0.09), beard=True, sash=None,
           arms=((0.3, 0.2), (-0.3, -0.2)), kneel=0.0, head_down=0.0, glow=0.0, face=1, step=0.0):
    """arms: ((shoulder_angle, elbow_bend) left, right) angles from straight down, + = towards right side"""
    c.save(); c.translate(x, y); c.scale(scale, scale)
    if glow > 0:
        rg = cairo.RadialGradient(0, -120, 0, 0, -120, 260)
        rg.add_color_stop_rgba(0, 1, 0.96, 0.82, 0.65 * glow); rg.add_color_stop_rgba(1, 1, 0.96, 0.82, 0)
        c.set_source(rg); c.arc(0, -120, 260, 0, 6.283); c.fill()
    h = 170 - 55 * kneel  # body height
    dark = tuple(v * 0.75 for v in tunic)
    # legs/feet
    c.set_source_rgb(0.35, 0.24, 0.15)
    if kneel < 0.5:
        sw = 10 * math.sin(step)
        c.rectangle(-22 + sw, -6, 18, 8); c.fill(); c.rectangle(4 - sw, -6, 18, 8); c.fill()
    # robe
    c.set_source_rgb(*tunic)
    c.move_to(-44 - 8 * kneel, 0); c.line_to(44 + 30 * kneel, 0); c.curve_to(36, -h * 0.5, 32, -h * 0.8, 28, -h)
    c.line_to(-28, -h); c.curve_to(-32, -h * 0.8, -38, -h * 0.5, -44 - 8 * kneel, 0); c.close_path(); c.fill()
    c.set_source_rgb(*dark); c.set_line_width(3); c.move_to(0, -h + 10); c.line_to(0, -4); c.stroke()
    if sash:
        c.set_source_rgb(*sash); c.move_to(28, -h); c.line_to(-36, -h * 0.35); c.line_to(-24, -h * 0.28); c.line_to(32, -h * 0.9); c.close_path(); c.fill()
    # arms (behind head order fine)
    sy = -h + 18
    (la, le), (ra, re_) = arms
    limb(c, -24, sy, -la, 62, -le, 56, dark)
    limb(c, 24, sy, -ra, 62, -re_, 56, dark)
    # head
    hx, hy = 6 * face * head_down, -h - 28 + 10 * head_down
    c.set_source_rgb(*SKIN); c.arc(hx, hy, 27, 0, 6.283); c.fill()
    c.set_source_rgb(*hair); c.arc(hx, hy - 6, 28, 3.25, 6.17); c.fill()
    c.arc(hx - 22 * face, hy - 2, 9, 0, 6.283); c.fill()
    if beard:
        c.move_to(hx - 24, hy + 2); c.curve_to(hx - 20, hy + 40, hx + 20, hy + 40, hx + 24, hy + 2)
        c.curve_to(hx + 10, hy + 14, hx - 10, hy + 14, hx - 24, hy + 2); c.fill()
    # eye
    c.set_source_rgb(0.15, 0.1, 0.08); c.arc(hx + 11 * face, hy - 3 + 3 * head_down, 3, 0, 6.283); c.fill()
    c.restore()

PEDRO = (0.33, 0.47, 0.62); JESUS = (0.96, 0.94, 0.90); SASH = (0.62, 0.16, 0.16)

# ---------- scenery ----------
WL = 1060  # water line
def lake(c, tt, day):
    # far shore hills
    c.set_source_rgba(lerp(0.10, 0.35, day), lerp(0.12, 0.30, day), lerp(0.20, 0.30, day), 0.95)
    c.move_to(0, WL)
    for x in range(0, 1081, 40): c.line_to(x, WL - 40 - 30 * math.sin(x / 170.0) - 18 * math.sin(x / 63.0))
    c.line_to(1080, WL); c.close_path(); c.fill()
    for layer in range(3):
        yb = WL + layer * 40
        g = cairo.LinearGradient(0, yb - 20, 0, yb + 380)
        r, gg, b = lerp(0.06, 0.13, day) + layer * 0.02, lerp(0.13, 0.30, day) + layer * 0.03, lerp(0.26, 0.45, day) + layer * 0.03
        g.add_color_stop_rgba(0, r, gg, b, 0.97); g.add_color_stop_rgba(0.7, r, gg, b, 0.75); g.add_color_stop_rgba(1, r, gg, b, 0.0)
        c.set_source(g); c.move_to(0, yb + 400)
        for x in range(0, 1081, 20):
            c.line_to(x, yb + 7 * math.sin(x / 60.0 + tt * 1.3 + layer * 1.7) + 3 * math.sin(x / 23.0 - tt * 2))
        c.line_to(1080, yb + 400); c.close_path(); c.fill()
    # shimmer
    c.set_source_rgba(1, 0.95, 0.8, 0.25 + 0.2 * day); c.set_line_width(3)
    for i in range(9):
        x0 = (i * 131 + tt * 25) % 1100 - 20; y0 = WL + 30 + (i * 47) % 150
        c.move_to(x0, y0); c.line_to(x0 + 40, y0); c.stroke()

def moon(c, a):
    if a <= 0: return
    rg = cairo.RadialGradient(820, 560, 0, 820, 560, 160)
    rg.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.35 * a); rg.add_color_stop_rgba(1, 1, 0.97, 0.85, 0)
    c.set_source(rg); c.arc(820, 560, 160, 0, 6.283); c.fill()
    c.set_source_rgba(0.98, 0.95, 0.85, a); c.arc(820, 560, 48, 0, 6.283); c.fill()

def boat(c, bx, by, rock, sink=0.0):
    c.save(); c.translate(bx, by + 18 * sink); c.rotate(rock)
    c.set_source_rgb(0.42, 0.27, 0.15)
    c.move_to(-230, -40); c.curve_to(-200, 30, 200, 30, 230, -40); c.line_to(-230, -40); c.close_path(); c.fill()
    c.set_source_rgb(0.55, 0.37, 0.20); c.rectangle(-232, -48, 464, 12); c.fill()
    c.set_source_rgba(0.25, 0.15, 0.08, 0.6); c.set_line_width(3)
    for k in (-10, 6): c.move_to(-210, k); c.curve_to(-100, k + 18, 100, k + 18, 210, k); c.stroke()
    c.restore()

def fish(c, x, y, ang, s=1.0, col=(0.78, 0.84, 0.90)):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.set_source_rgb(*col); c.save(); c.scale(1, 0.45); c.arc(0, 0, 22, 0, 6.283); c.restore(); c.fill()
    c.move_to(-18, 0); c.line_to(-34, -11); c.line_to(-34, 11); c.close_path(); c.fill()
    c.set_source_rgb(0.1, 0.1, 0.15); c.arc(11, -2, 2.5, 0, 6.283); c.fill()
    c.restore()

def net(c, x0, y0, x1, y1, depth, fullness, tt, tear=0.0):
    # net hanging from boat edge (x0,y0)->(x1,y1) down to depth
    pts = 9
    c.set_line_width(2.2)
    bottom = []
    for i in range(pts + 1):
        k = i / pts
        x = lerp(x0, x1, k); y = lerp(y0, y1, k)
        sag = depth * math.sin(math.pi * k) + 6 * math.sin(tt * 2 + k * 5)
        bottom.append((x + 10 * math.sin(tt + k * 3), y + sag + 40))
    # mesh
    c.set_source_rgba(0.85, 0.80, 0.65, 0.85)
    for i in range(pts + 1):
        k = i / pts; x = lerp(x0, x1, k); y = lerp(y0, y1, k)
        bx, by = bottom[i]
        if tear > 0 and i in (3, 6) and tear > 0.3: continue
        c.move_to(x, y); c.line_to(bx, by); c.stroke()
    for r in range(1, 6):
        q = r / 6
        c.move_to(lerp(x0, bottom[0][0], q), lerp(y0, bottom[0][1], q))
        for i in range(1, pts + 1):
            k = i / pts
            c.line_to(lerp(lerp(x0, x1, k), bottom[i][0], q), lerp(lerp(y0, y1, k), bottom[i][1], q))
        c.stroke()
    # fish inside
    n = int(40 * fullness)
    for j in range(n):
        k = ((j * 0.618) % 1) * 0.84 + 0.08
        i = int(k * pts); bx, by = bottom[i]
        x = lerp(lerp(x0, x1, k), bx, 0.6) + 18 * math.sin(j * 2.3)
        y = lerp(lerp(y0, y1, k), by, 0.35 + 0.6 * ((j * 0.37) % 1)) + 4 * math.sin(tt * 8 + j)
        fish(c, x, y, 0.6 * math.sin(tt * 6 + j * 1.7), 0.75)
    return bottom

# ---------- story stage ----------
st = T['story']
S0 = [x[0] for x in st]; E0 = [x[1] for x in st]

def stage(tt):
    s, c = surf()
    s1, s2, s3, s4, s5, s6 = S0[1:7]
    day = ease((tt - s2 + 0.3) / 2.2)
    moon(c, 1 - day)
    # sun glow rising at dawn
    if day > 0:
        rg = cairo.RadialGradient(540, WL - 40, 0, 540, WL - 40, 500)
        rg.add_color_stop_rgba(0, 1, 0.82, 0.55, 0.55 * day); rg.add_color_stop_rgba(1, 1, 0.82, 0.55, 0)
        c.set_source(rg); c.arc(540, WL - 40, 500, 0, 6.283); c.fill()
    lake(c, tt, day)
    walkaway = ease((tt - s6 - 2.2) / 3.0)
    rockamp = 0.025 + 0.06 * ease((tt - s4) / 0.8) * (1 - ease((tt - s5) / 0.8))
    rock = math.sin(tt * 1.6) * rockamp
    tilt = 0.10 * ease((tt - s4 - 0.3) / 1.2) * (1 - ease((tt - s5 + 0.2) / 0.8))
    bx, by = 520, WL + 70
    c.save(); c.translate(bx, by); c.scale(1.22, 1.22); c.translate(-bx, -by)
    # --- people in boat (drawn before hull so hull covers legs) ---
    # Jesus: arrives during s2 (walks in from right on shore line, then in boat)
    j_in = ease((tt - s2 - 0.4) / 1.6)
    if tt > s2:
        jx = lerp(1180, 700, j_in) + lerp(0, 120, walkaway) * 0
        point = ease((tt - s2 - 3.3) / 0.5) * (1 - ease((tt - s3 - 0.5) / 0.6))
        reach = ease((tt - s5 - 1.6) / 0.7)
        jarms = ((lerp(0.25, 1.35, reach), lerp(0.15, 0.1, reach)), (lerp(-0.25, -1.6, point), lerp(-0.2, 0.1, point)))
        if walkaway > 0:
            jx = lerp(700, 1250, walkaway)
            jarms = ((0.25, 0.15), (-0.25, -0.2))
        figure(c, jx, by - 30, JESUS, 0.95, hair=(0.28, 0.18, 0.10), sash=SASH, arms=jarms, glow=0.55 * j_in,
               face=-1, step=tt * 6 if (0 < j_in < 1 or 0 < walkaway < 1) else 0)
    # Pedro
    throw1 = (tt - s1 - 0.6) / 1.0  # throwing motion first night
    throw2 = (tt - s3 - 4.0) / 0.9  # obeys
    def throw_arms(k):
        k = max(0, min(1, k))
        a = math.sin(math.pi * k)
        return ((0.3 - 2.2 * a, -0.3), (-0.3 - 2.0 * a, 0.3))
    tired = ease((tt - s3) / 0.6) * (1 - ease((tt - s3 - 3.7) / 0.4))
    kneel = ease((tt - s5) / 0.6) * (1 - ease((tt - s6 - 0.9) / 0.6))
    pull = ease((tt - s4) / 0.4) * (1 - ease((tt - s5) / 0.4))
    arms = ((0.25, 0.2), (-0.25, -0.2))
    if 0 < throw1 < 1: arms = throw_arms(throw1)
    if 0 < throw2 < 1: arms = throw_arms(throw2)
    if tired > 0.5: arms = ((0.05, 0.05), (-0.05, -0.05))
    if pull > 0.5: arms = ((-0.9 + 0.2 * math.sin(tt * 9), -0.6), (-1.1 + 0.2 * math.sin(tt * 9 + 1), -0.5))
    if kneel > 0.5: arms = ((-0.9, -1.2), (-1.0, -1.1))
    px = 400
    if walkaway > 0: px = lerp(400, 1150, ease((tt - s6 - 2.5) / 3.0))
    figure(c, px, by - 30, PEDRO, 0.95, arms=arms, kneel=kneel, head_down=max(tired, kneel * 0.8, (1 - ease((tt - s1 - 1.8) / 0.4)) * ease((tt - s1 - 1.6) / 0.3) if False else max(tired, kneel * 0.8)),
           face=1, step=tt * 6 if 0 < walkaway < 1 else 0)
    # --- boat ---
    c.save(); c.translate(bx, by); c.rotate(rock + tilt); c.translate(-bx, -by)
    boat(c, bx, by, 0, sink=ease((tt - s4 - 0.3) / 1.2) * (1 - ease((tt - s5) / 0.8)))
    c.restore()
    # --- net ---
    empty_night = ease((tt - s1 - 1.3) / 0.6) * (1 - ease((tt - s2 - 0.2) / 0.6))
    full = ease((tt - s3 - 4.6) / 0.5) * (1 - ease((tt - s6 + 0.3) / 0.8))
    if empty_night > 0.01:
        c.push_group(); net(c, 700, by - 40, 900, by - 20, 160 * empty_night, 0, tt); c.pop_group_to_source(); c.paint_with_alpha(empty_night)
    if full > 0.01:
        f = ease((tt - s4) / 1.2)
        tear = ease((tt - s4 - 1.2) / 0.5)
        c.push_group(); net(c, 660, by - 40, 960, by - 10, 200 * full + 40 * f, f, tt, tear); c.pop_group_to_source(); c.paint_with_alpha(full)
        # jumping fish + splashes
        if f > 0.2:
            for j in range(6):
                ph = (tt * 0.9 + j * 0.37) % 1
                jx_ = 690 + j * 48; jy = by - 10 - 160 * math.sin(math.pi * ph)
                fish(c, jx_, jy, -1.2 + 2.4 * ph, 0.8, (0.85, 0.88, 0.95))
        if tear > 0.3:
            c.set_source_rgba(0.85, 0.80, 0.65, 0.9); c.set_line_width(2.2)
            for k in range(4):
                x = 760 + k * 50; y = by + 60 + 30 * math.sin(k)
                c.move_to(x, y); c.line_to(x + 12, y + 22 + 6 * math.sin(tt * 7 + k)); c.stroke()
    # night "empty" indicator: small "0" fish counter
    if empty_night > 0.3 and tt < s2:
        c.set_source_rgba(1, 1, 1, 0.0)
    c.restore()
    # walking away: footprints
    if walkaway > 0.05:
        for k in range(int(10 * walkaway)):
            c.set_source_rgba(0.9, 0.85, 0.7, 0.35); c.arc(460 + k * 60, by - 22 + (k % 2) * 8, 6, 0, 6.283); c.fill()
    return s

# ---------- captions (word by word) ----------
FONT_BIG = myfont('reg', 64, 650)
def wrap(words, font, maxw):
    lines, cur = [], []
    d = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    for w in words:
        test = ' '.join(cur + [w])
        if d.textlength(test, font=font) > maxw and cur: lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines

_lay = {}
def caption(text, y_top, k_start, k_end, tt, parts=None, back=True, font=FONT_BIG, col=(255, 255, 255), hi=(245, 205, 120), maxw=900):
    words = text.split()
    key = (text, y_top)
    if key not in _lay:
        lines = wrap(words, font, maxw)
        d = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
        lh = int(font.size * 1.25); pos = []
        for li, ln in enumerate(lines):
            lw = d.textlength(' '.join(ln), font=font); x = (W_ - lw) / 2
            for w in ln:
                pos.append((x, y_top + li * lh, w)); x += d.textlength(w + ' ', font=font)
        times = []
        for (ps, pe, ptxt) in (parts or [[k_start, k_end, text]]):
            pw = ptxt.split(); tot = sum(len(w) + 1 for w in pw); acc = 0
            for w in pw: times.append(ps + acc / tot * max(0.3, pe - ps - 0.1)); acc += len(w) + 1
        while len(times) < len(words): times.append(times[-1] if times else k_start)
        _lay[key] = (pos, times, y_top + len(lines) * lh)
    pos, cum, yb = _lay[key]
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if back:
        d.rounded_rectangle((70, y_top - 30, W_ - 70, yb + 25), 30, fill=(8, 10, 22, 120))
    for (x, y, w), tw in zip(pos, cum):
        a = ease((tt - tw + 0.05) / 0.18)
        if a <= 0: continue
        cur = 1 - ease((tt - tw - 0.35) / 0.3)  # gold while being spoken
        c = tuple(int(lerp(col[i], hi[i], cur)) for i in range(3))
        dy = int(8 * (1 - a))
        for ox, oy in ((3, 3), (0, 3), (3, 0)):
            d.text((x + ox, y + oy + dy), w, font=font, fill=(0, 0, 0, int(150 * a)))
        d.text((x, y + dy), w, font=font, fill=c + (int(255 * a),))
    return pil_to_pm(im)

# ---------- title banner ----------
def banner():
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f1 = myfont('reg', 46, 700); f2 = myfont('reg', 78, 700)
    d.rounded_rectangle((300, 150, 780, 222), 36, fill=(20, 16, 30, 170), outline=(240, 200, 110, 255), width=3)
    t1 = "PEDRO  ·  PARTE 1"; w1 = d.textlength(t1, font=f1); d.text(((W_ - w1) / 2, 160), t1, font=f1, fill=(240, 200, 110, 255))
    t2 = "La red vacía"; w2 = d.textlength(t2, font=f2)
    for ox, oy in ((3, 3), (0, 3)): d.text(((W_ - w2) / 2 + ox, 248 + oy), t2, font=f2, fill=(0, 0, 0, 150))
    d.text(((W_ - w2) / 2, 248), t2, font=f2, fill=(255, 255, 255, 255))
    return pil_to_pm(im)
BAN = banner()

cov = cover([["PEDRO", 170, (240, 200, 110)], ["Parte 1", 70, (255, 250, 240)], ["La red vacía", 110, (255, 250, 240)]])
ref_c = refcard(T['ref']); cta_c = R.cta_card()
narr_dur = T['narr_dur']
cta_start = O + narr_dur + 0.8
DUR = cta_start + 4.8
CAP_Y = 1330

def frame(t):
    dawn_from = O + S0[2]
    dawn = 0.10 if t < dawn_from else min(0.75, 0.10 + (t - dawn_from) / 4.0)
    if t >= O + T['ref_t'][0]: dawn = min(1.0, 0.75 + (t - O - T['ref_t'][0]) / 4.0)
    if t < O: dawn = 0.45
    bg = R.background(dawn)
    if t < O:
        return R.comp(bg, cov, 1.0 if t < O - 0.3 else (O - t) / 0.3)
    tt = t - O
    end_story = E0[-1] + 0.8
    if tt <= end_story:
        al = min(1, (tt + 0.3) / 0.5, (end_story - tt) / 0.6)
        bg = comp_pm(bg, to_bgra(stage(tt)), max(0, al))
    if tt < T['ref_t'][0] - 0.2:
        bg = comp_pm(bg, BAN, min(1, (tt + 0.2) / 0.5, (T['ref_t'][0] - 0.2 - tt) / 0.4))
    for i, item in enumerate(st):
        s_, e_, text = item[:3]
        if i == 0: continue  # title already on banner
        if s_ - 0.2 <= tt <= e_ + 0.25:
            al = min(1, (e_ + 0.25 - tt) / 0.3)
            bg = comp_pm(bg, caption(text, CAP_Y, s_, e_, tt, parts=item[3] if len(item) > 3 else None), max(0, al))
    rs, re_ = T['ref_t']
    if rs - 0.3 <= tt <= re_:
        bg = R.comp(bg, ref_c, max(0, min(1, (tt - rs + 0.3) / 0.3, (re_ - tt) / 0.3)))
    vs, ve = T['verse_t']
    if vs - 0.2 <= tt <= ve + 0.3:
        al = min(1, (ve + 0.3 - tt) / 0.3)
        bg = comp_pm(bg, caption("«" + T['verse'] + "»", 760, vs, ve - 0.1, tt, font=myfont('reg', 84, 650), maxw=880, back=False), max(0, al))
    ts_, te = T['teaser_t']
    if ts_ - 0.2 <= tt <= narr_dur + 0.6:
        al = min(1, (narr_dur + 0.6 - tt) / 0.3)
        bg = comp_pm(bg, caption("Parte 2, muy pronto…", 860, ts_, te, tt, font=myfont('reg', 90, 700), col=(240, 200, 110), back=False), max(0, al))
    if t >= cta_start:
        bg = R.comp(bg, cta_c, min(1, (t - cta_start) / 0.4))
    return bg

if __name__ == '__main__' or True:
    import subprocess
    mode = os.environ.get('MODE', 'render')
    if mode == 'test':
        import cv2
        ts = [float(x) for x in os.environ['TS'].split(',')]
        sc = float(os.environ.get('SC', '0.2'))
        cv2.imwrite('/home/claude/w2/dchk.png', np.hstack([cv2.resize(frame(t), (int(1080 * sc), int(1920 * sc))) for t in ts]))
    else:
        out = '/home/claude/w2/out/Pedro parte 1 La red vacia.mp4'
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
               "-i", T['narr'], "-i", "/home/claude/w2/cta.mp3", "-filter_complex",
               f"[1:a]aresample=44100,adelay={int(O*1000)}|{int(O*1000)}[a0];[2:a]aresample=44100,adelay={int((cta_start+0.3)*1000)}|{int((cta_start+0.3)*1000)}[a1];[a0][a1]amix=inputs=2:normalize=0,apad[aout]",
               "-map", "0:v", "-map", "[aout]", "-t", f"{DUR:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out + ".tmp.mp4"]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(int(round(DUR * 30))):
            p.stdin.write(frame(i / 30).tobytes())
        p.stdin.close(); p.wait(); assert p.returncode == 0
        os.replace(out + ".tmp.mp4", out); print('ok', out, DUR)
