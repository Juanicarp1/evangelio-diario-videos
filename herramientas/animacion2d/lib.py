import math, numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

SW, SH = 1920, 1080      # stage (horizontal) size
GY = 800                 # ground line on stage

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def mix(c1, c2, k): return tuple(lerp(a, b, k) for a, b in zip(c1, c2))
def ramp(t, a, d=0.6): return ease((t - a) / d)

_F = {}
def font(size, w=700, ital=False):
    k = (size, w, ital)
    if k not in _F:
        f = ImageFont.truetype('/home/claude/w2/EBG-' + ('italic' if ital else 'normal') + '.ttf', size)
        try: f.set_variation_by_axes([w])
        except Exception: pass
        _F[k] = f
    return _F[k]

# ---------------- backgrounds ----------------
SKIES = {
    'day': ((0.42, 0.65, 0.88), (0.93, 0.88, 0.74)),
    'dusk': ((0.22, 0.18, 0.42), (0.98, 0.60, 0.34)),
    'night': ((0.02, 0.03, 0.10), (0.10, 0.12, 0.27)),
    'egypt': ((0.50, 0.72, 0.92), (0.99, 0.88, 0.64)),
    'dream': ((0.10, 0.05, 0.25), (0.42, 0.24, 0.55)),
    'famine': ((0.85, 0.62, 0.30), (0.98, 0.86, 0.55)),
    'dawn': ((0.20, 0.22, 0.45), (1.0, 0.75, 0.45)),
}
def sky(c, kind, t=0, stars=None):
    a, b = SKIES[kind]
    g = cairo.LinearGradient(0, 0, 0, GY + 40)
    g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b)
    c.set_source(g); c.rectangle(0, 0, SW, SH); c.fill()
    if stars or kind in ('night', 'dream'):
        for i in range(120):
            x = (i * 397) % SW; y = (i * 211) % int(GY * 0.8)
            tw = 0.5 + 0.5 * math.sin(t * 2 + i)
            c.set_source_rgba(1, 1, 0.95, 0.35 + 0.5 * tw); c.arc(x, y, 1.5 + (i % 3) * 0.7, 0, 6.283); c.fill()

def sun(c, x, y, r, col=(1, 0.88, 0.55), glow=1.0):
    rg = cairo.RadialGradient(x, y, 0, x, y, r * 5)
    rg.add_color_stop_rgba(0, *col, 0.55 * glow); rg.add_color_stop_rgba(1, *col, 0)
    c.set_source(rg); c.arc(x, y, r * 5, 0, 6.283); c.fill()
    c.set_source_rgb(*col); c.arc(x, y, r, 0, 6.283); c.fill()

def hills(c, col, y0=GY, amp=40, f=1.0, ph=0.0, far=False):
    c.set_source_rgb(*col); c.move_to(0, SH)
    for x in range(0, SW + 1, 40):
        c.line_to(x, y0 - amp * (0.6 + 0.4 * math.sin(x / (260 * f) + ph)) - amp * 0.3 * math.sin(x / (97 * f) + ph * 2))
    c.line_to(SW, SH); c.close_path(); c.fill()

def ground(c, col, col2=None):
    col2 = col2 or tuple(v * 0.6 for v in col)
    g = cairo.LinearGradient(0, GY, 0, SH)
    g.add_color_stop_rgb(0, *col); g.add_color_stop_rgb(1, *col2)
    c.set_source(g); c.rectangle(0, GY, SW, SH - GY); c.fill()

def land(c, kind='green', t=0):
    if kind == 'green':
        hills(c, (0.45, 0.55, 0.38), GY - 60, 60, 1.3, 1.0)
        hills(c, (0.40, 0.58, 0.30), GY, 30, 1.0, 2.0)
        ground(c, (0.42, 0.60, 0.30), (0.22, 0.32, 0.16))
    elif kind == 'desert':
        hills(c, (0.90, 0.72, 0.48), GY - 40, 50, 1.5, 0.5)
        ground(c, (0.93, 0.78, 0.52), (0.62, 0.46, 0.28))
    elif kind == 'dry':
        ground(c, (0.78, 0.58, 0.36), (0.45, 0.30, 0.18))
        c.set_source_rgba(0.35, 0.22, 0.12, 0.7); c.set_line_width(3)
        for i in range(40):
            x = (i * 173) % SW; y = GY + 30 + (i * 59) % 240
            c.move_to(x, y); c.line_to(x + 40, y + 12); c.line_to(x + 60, y - 8); c.stroke()
    elif kind == 'night':
        hills(c, (0.08, 0.10, 0.16), GY - 50, 60, 1.3, 1.0)
        ground(c, (0.10, 0.13, 0.12), (0.04, 0.05, 0.06))

def pyramids(c, x0=1250, col=(0.88, 0.70, 0.44), shade=(0.70, 0.52, 0.32), s=1.0):
    for dx, h in ((0, 330), (300, 230), (-260, 180)):
        x = x0 + dx * s; hh = h * s
        c.set_source_rgb(*col); c.move_to(x - hh, GY - 30); c.line_to(x, GY - 30 - hh); c.line_to(x + hh, GY - 30); c.close_path(); c.fill()
        c.set_source_rgb(*shade); c.move_to(x, GY - 30 - hh); c.line_to(x + hh, GY - 30); c.line_to(x + hh * 0.25, GY - 30); c.close_path(); c.fill()

def palm(c, x, y, s=1.0, t=0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.45, 0.30, 0.16); c.set_line_width(16); c.move_to(0, 0); c.curve_to(10, -80, -10, -160, 8, -240); c.stroke()
    c.set_source_rgb(0.22, 0.48, 0.22)
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.5 + 0.05 * math.sin(t * 1.5 + k)
        c.save(); c.translate(8, -240); c.rotate(a)
        c.move_to(0, 0); c.curve_to(40, -20, 90, -10, 120, 30); c.curve_to(80, 0, 40, 5, 0, 0); c.fill(); c.restore()
    c.restore()

def wall_room(c, col=(0.86, 0.74, 0.56), floor=(0.62, 0.48, 0.32), columns=True, t=0):
    c.set_source_rgb(*col); c.rectangle(0, 0, SW, GY); c.fill()
    g = cairo.LinearGradient(0, GY, 0, SH); g.add_color_stop_rgb(0, *floor); g.add_color_stop_rgb(1, *(v * 0.55 for v in floor))
    c.set_source(g); c.rectangle(0, GY, SW, SH - GY); c.fill()
    c.set_source_rgba(0, 0, 0, 0.08)
    c.rectangle(0, GY - 30, SW, 30); c.fill()
    if columns:
        for x in (200, 620, 1300, 1720):
            c.set_source_rgb(*(v * 0.92 for v in col)); c.rectangle(x - 45, 60, 90, GY - 60); c.fill()
            c.set_source_rgb(0.55, 0.42, 0.25); c.rectangle(x - 60, 40, 120, 40); c.fill(); c.rectangle(x - 60, GY - 40, 120, 40); c.fill()
            c.set_source_rgba(0.2, 0.45, 0.55, 0.5); c.rectangle(x - 45, 120, 90, 14); c.fill(); c.rectangle(x - 45, 150, 90, 8); c.fill()

def prison_room(c, light=0.3, t=0):
    c.set_source_rgb(0.16 + 0.10 * light, 0.14 + 0.08 * light, 0.13 + 0.06 * light); c.rectangle(0, 0, SW, SH); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for r in range(0, GY, 60):
        c.move_to(0, r); c.line_to(SW, r); c.stroke()
        for x in range((r // 60 % 2) * 60, SW, 120): c.move_to(x, r); c.line_to(x, r + 60); c.stroke()
    g = cairo.LinearGradient(0, GY, 0, SH); g.add_color_stop_rgb(0, 0.22, 0.18, 0.15); g.add_color_stop_rgb(1, 0.08, 0.07, 0.06)
    c.set_source(g); c.rectangle(0, GY, SW, SH - GY); c.fill()
    # window + beam
    wx, wy = 960, 150
    c.set_source_rgb(0.05, 0.05, 0.08); c.rectangle(wx - 60, wy - 50, 120, 100); c.fill()
    c.set_source_rgba(0.95, 0.85, 0.6, 0.9 * light); c.rectangle(wx - 60, wy - 50, 120, 100); c.fill()
    c.set_source_rgb(0.1, 0.1, 0.1); c.set_line_width(8)
    for k in (-30, 0, 30): c.move_to(wx + k, wy - 50); c.line_to(wx + k, wy + 50); c.stroke()
    beam = cairo.LinearGradient(0, wy, 0, GY + 100)
    beam.add_color_stop_rgba(0, 1, 0.92, 0.7, 0.45 * light); beam.add_color_stop_rgba(1, 1, 0.92, 0.7, 0.0)
    c.set_source(beam); c.move_to(wx - 60, wy + 50); c.line_to(wx + 60, wy + 50); c.line_to(wx + 260, GY + 100); c.line_to(wx - 140, GY + 100); c.close_path(); c.fill()

def bars(c, x0, x1, k=1.0):
    c.set_source_rgba(0.12, 0.12, 0.14, k); c.set_line_width(14)
    top = lerp(-50, 180, k)
    for x in range(int(x0), int(x1), 70):
        c.move_to(x, top - 400 * (1 - k)); c.line_to(x, GY + 40); c.stroke()
    c.rectangle(x0 - 20, top - 400 * (1 - k) - 10, x1 - x0 + 20, 22); c.fill()

def throne(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.85, 0.66, 0.22); c.rectangle(-80, -260, 160, 260); c.fill()
    c.set_source_rgb(0.20, 0.35, 0.60); c.rectangle(-60, -240, 120, 120); c.fill()
    c.set_source_rgb(0.75, 0.55, 0.15); c.rectangle(-110, -90, 220, 30); c.fill()
    c.restore()

def dais(c, x, w=520, h=70):
    c.set_source_rgb(0.80, 0.64, 0.30); c.rectangle(x - w / 2, GY - h, w, h); c.fill()
    c.set_source_rgb(0.65, 0.48, 0.20); c.rectangle(x - w / 2 - 30, GY - 22, w + 60, 22); c.fill()

# ---------------- characters ----------------
SKIN = (0.88, 0.68, 0.50); SKIN_EG = (0.78, 0.56, 0.38)
STRIPES = [(0.82, 0.20, 0.22), (0.95, 0.70, 0.15), (0.20, 0.55, 0.35), (0.20, 0.40, 0.75), (0.55, 0.25, 0.60)]

def _limb(c, x0, y0, ang, l1, ang2, l2, col, skin, w=15):
    x1 = x0 + l1 * math.sin(ang); y1 = y0 + l1 * math.cos(ang)
    x2 = x1 + l2 * math.sin(ang + ang2); y2 = y1 + l2 * math.cos(ang + ang2)
    c.set_source_rgb(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x0, y0); c.line_to(x1, y1); c.line_to(x2, y2); c.stroke()
    c.set_source_rgb(*skin); c.arc(x2, y2, w * 0.55, 0, 6.283); c.fill()
    return x2, y2

def person(c, x, y, s=1.0, robe=(0.5, 0.4, 0.3), hair=(0.25, 0.16, 0.09), beard=True, skin=SKIN, female=False,
           stripes=False, nemes=False, collar=False, headband=False, arms=((0.25, 0.2), (-0.25, -0.2)),
           kneel=0.0, bow=0.0, face=1, step=0.0, head_down=0.0, tears=0.0, t=0.0, shake=0.0, glow=0.0,
           basket=False, cup=False, bound=False, crown_alpha=1.0, mood=0):
    """returns dict with hand positions (stage coords)"""
    c.save(); c.translate(x + shake * 4 * math.sin(t * 40), y); c.scale(s, s)
    if glow > 0:
        rg = cairo.RadialGradient(0, -120, 0, 0, -120, 280)
        rg.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.6 * glow); rg.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
        c.set_source(rg); c.arc(0, -120, 280, 0, 6.283); c.fill()
    # bow pivots around the knees
    c.translate(0, -10); c.rotate(face * bow * 1.15); c.translate(0, 10)
    h = 170 - 60 * kneel
    dark = tuple(v * 0.75 for v in robe)
    if kneel < 0.5:
        sw = 12 * math.sin(step)
        c.set_source_rgb(0.33, 0.22, 0.13); c.rectangle(-24 + sw, -7, 20, 9); c.fill(); c.rectangle(4 - sw, -7, 20, 9); c.fill()
    hem = 44 + (16 if female else 0)
    c.move_to(-hem - 8 * kneel, 0); c.line_to(hem + 30 * kneel, 0); c.curve_to(36, -h * 0.5, 32, -h * 0.8, 28, -h)
    c.line_to(-28, -h); c.curve_to(-32, -h * 0.8, -38, -h * 0.5, -hem - 8 * kneel, 0); c.close_path()
    if stripes:
        c.save(); c.clip_preserve(); c.new_path()
        for i in range(12):
            c.set_source_rgb(*STRIPES[i % 5]); c.rectangle(-70 + i * 14, -h - 10, 14, h + 20); c.fill()
        c.restore(); c.new_path()
    else:
        c.set_source_rgb(*robe); c.fill()
    c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(3); c.move_to(0, -h + 10); c.line_to(0, -4); c.stroke()
    if collar:
        c.set_source_rgb(0.95, 0.75, 0.20); c.move_to(-30, -h); c.curve_to(-30, -h + 40, 30, -h + 40, 30, -h); c.close_path(); c.fill()
        c.set_source_rgb(0.25, 0.45, 0.70); c.set_line_width(4); c.move_to(-22, -h + 8); c.curve_to(-20, -h + 28, 20, -h + 28, 22, -h + 8); c.stroke()
    sy = -h + 18
    (la, le), (ra, re_) = arms
    ac = (0.35, 0.25, 0.15) if stripes else dark
    if bound:
        la, le, ra, re_ = 0.5, -1.2, -0.5, 1.2
    hl = _limb(c, -24, sy, -la, 60, -le, 54, ac, skin)
    hr = _limb(c, 24, sy, -ra, 60, -re_, 54, ac, skin)
    if bound:
        c.set_source_rgb(0.55, 0.40, 0.20); c.set_line_width(5); c.arc(0, sy + 85, 14, 0, 6.283); c.stroke()
    if cup:
        c.set_source_rgb(0.95, 0.78, 0.25); c.move_to(hr[0] - 14, hr[1] - 30); c.line_to(hr[0] + 14, hr[1] - 30); c.line_to(hr[0] + 6, hr[1] - 6); c.line_to(hr[0] - 6, hr[1] - 6); c.close_path(); c.fill()
    hx, hy = 6 * face * head_down, -h - 28 + 10 * head_down
    if nemes:
        c.set_source_rgb(0.95, 0.78, 0.25)
        c.move_to(hx - 34, hy - 30); c.line_to(hx + 34, hy - 30); c.line_to(hx + 46, hy + 40); c.line_to(hx - 46, hy + 40); c.close_path(); c.fill()
        c.set_source_rgb(0.15, 0.30, 0.65); c.set_line_width(6)
        for k in range(-30, 40, 14): c.move_to(hx - 40, hy + k * 0.9 + 6); c.line_to(hx + 40, hy + k * 0.9 + 6); c.stroke()
    if female:
        c.set_source_rgb(*hair); c.move_to(hx - 30, hy - 10); c.curve_to(hx - 40, hy + 40, hx - 36, hy + 70, hx - 20, hy + 75)
        c.line_to(hx + 20, hy + 75); c.curve_to(hx + 36, hy + 70, hx + 40, hy + 40, hx + 30, hy - 10); c.close_path(); c.fill()
    c.set_source_rgb(*skin); c.arc(hx, hy, 27, 0, 6.283); c.fill()
    if not nemes:
        c.set_source_rgb(*hair); c.arc(hx, hy - 6, 28, 3.25, 6.17); c.fill()
        if not female: c.arc(hx - 22 * face, hy - 2, 9, 0, 6.283); c.fill()
    else:
        c.set_source_rgb(0.95, 0.78, 0.25); c.arc(hx, hy - 8, 29, 3.3, 6.1); c.fill()
        c.set_source_rgb(0.15, 0.30, 0.65); c.rectangle(hx - 29, hy - 16, 58, 6); c.fill()
    if headband:
        c.set_source_rgb(0.95, 0.78, 0.25); c.rectangle(hx - 28, hy - 18, 56, 7); c.fill()
    if beard:
        c.set_source_rgb(*(beard if isinstance(beard, tuple) else hair))
        c.move_to(hx - 24, hy + 2); c.curve_to(hx - 20, hy + 40, hx + 20, hy + 40, hx + 24, hy + 2)
        c.curve_to(hx + 10, hy + 14, hx - 10, hy + 14, hx - 24, hy + 2); c.fill()
    # eye + brow
    ex, ey = hx + 11 * face, hy - 3 + 3 * head_down
    c.set_source_rgb(0.12, 0.08, 0.06); c.arc(ex, ey, 3.2, 0, 6.283); c.fill()
    if mood:
        c.set_line_width(3.5); c.move_to(ex - 8 * face, ey - 9 - (3 if mood < 0 else -1) * face * 0); c.line_to(ex + 7 * face, ey - 9 + (5 if mood < 0 else -4)); c.stroke()
    if female:
        c.set_source_rgb(0.75, 0.25, 0.30); c.arc(hx + 14 * face, hy + 12, 3.5, 0, 6.283); c.fill()
    if tears > 0:
        for k in range(3):
            ph = (t * 1.2 + k / 3) % 1
            c.set_source_rgba(0.6, 0.8, 1.0, tears * (1 - ph)); c.arc(ex + 2 * face, ey + 8 + 50 * ph, 4, 0, 6.283); c.fill()
    if basket:
        c.set_source_rgb(0.75, 0.55, 0.30); c.rectangle(hx - 36, hy - 52, 72, 26); c.fill()
        c.set_source_rgb(0.90, 0.70, 0.40)
        for k in range(4): c.arc(hx - 24 + k * 16, hy - 54, 9, 0, 6.283); c.fill()
    c.restore()
    m = lambda p: (x + s * p[0], y + s * (p[1]))
    return {'hl': m(hl), 'hr': m(hr), 'head': m((hx, hy))}

BRO = [(0.55, 0.38, 0.22), (0.35, 0.45, 0.30), (0.50, 0.30, 0.25), (0.40, 0.36, 0.48), (0.60, 0.50, 0.30), (0.32, 0.30, 0.25)]
JUDAH = (0.70, 0.22, 0.18); REUBEN = (0.30, 0.50, 0.35)
JOSE_PLAIN = (0.70, 0.62, 0.48); EG_WHITE = (0.96, 0.94, 0.88)
JACOB = (0.42, 0.30, 0.22); GRAY = (0.80, 0.80, 0.80)

def jose(c, x, y, s=1.0, mode='coat', **kw):
    if mode == 'coat': return person(c, x, y, s, stripes=True, beard=False, hair=(0.20, 0.12, 0.06), **kw)
    if mode == 'plain': return person(c, x, y, s, robe=JOSE_PLAIN, beard=False, hair=(0.20, 0.12, 0.06), **kw)
    if mode == 'rags': return person(c, x, y, s, robe=(0.55, 0.50, 0.42), beard=False, hair=(0.20, 0.12, 0.06), **kw)
    if mode == 'egypt': return person(c, x, y, s, robe=EG_WHITE, beard=False, hair=(0.15, 0.10, 0.05), skin=SKIN, **kw)
    if mode == 'gov': return person(c, x, y, s, robe=EG_WHITE, beard=False, hair=(0.12, 0.08, 0.04), collar=True, headband=True, **kw)

def brothers(c, x0, y, n=5, s=0.9, gap=95, face=1, t=0, **kw):
    out = []
    for i in range(n):
        col = BRO[i % len(BRO)]
        if i == 0: col = JUDAH
        if i == 1: col = REUBEN
        ph = i * 0.7
        kk = dict(kw)
        if callable(kk.get('bow')): kk['bow'] = kk['bow'](i)
        if callable(kk.get('kneel')): kk['kneel'] = kk['kneel'](i)
        if callable(kk.get('arms')): kk['arms'] = kk['arms'](i)
        out.append(person(c, x0 + i * gap * (-face), y, s, robe=col, hair=(0.22 + 0.04 * (i % 3), 0.14, 0.08), face=face, t=t + ph, **kk))
    return out

def sheep(c, x, y, s=1.0, t=0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.95, 0.95, 0.92)
    for dx, dy in ((-20, -40), (0, -48), (20, -40), (-8, -30), (12, -30)): c.arc(dx, dy, 20, 0, 6.283); c.fill()
    c.set_source_rgb(0.2, 0.2, 0.2); c.arc(34, -44 + 2 * math.sin(t * 3), 11, 0, 6.283); c.fill()
    c.set_line_width(6); c.move_to(-14, -20); c.line_to(-14, 0); c.move_to(14, -20); c.line_to(14, 0); c.stroke()
    c.restore()

def camel(c, x, y, s=1.0, t=0, rider=None):
    c.save(); c.translate(x, y); c.scale(s, s)
    col = (0.76, 0.58, 0.36)
    c.set_source_rgb(*col); c.set_line_width(12)
    for k, dx in enumerate((-50, -30, 30, 50)):
        sw = 10 * math.sin(t * 4 + k * 1.6)
        c.move_to(dx, -90); c.line_to(dx + sw, 0); c.stroke()
    c.save(); c.scale(1, 0.55); c.arc(0, -190, 75, 0, 6.283); c.restore(); c.fill()
    c.arc(-5, -150, 38, 3.14, 6.28); c.fill()
    c.set_line_width(22); c.move_to(60, -110); c.curve_to(95, -130, 90, -170, 110, -180); c.stroke()
    c.arc(118, -182, 20, 0, 6.283); c.fill()
    c.set_source_rgb(0.65, 0.20, 0.22); c.rectangle(-45, -150, 70, 22); c.fill()
    c.restore()

def coin(c, x, y, r=14, a=1.0):
    c.set_source_rgba(0.85, 0.86, 0.90, a); c.arc(x, y, r, 0, 6.283); c.fill()
    c.set_source_rgba(1, 1, 1, a); c.arc(x - r * 0.3, y - r * 0.3, r * 0.3, 0, 6.283); c.fill()

def cow(c, x, y, s=1.0, fat=1.0, t=0, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    body = (lerp(0.55, 0.62, fat), lerp(0.40, 0.48, fat), lerp(0.30, 0.38, fat))
    c.push_group()
    c.set_source_rgb(*body); c.set_line_width(10)
    for k, dx in enumerate((-45, -25, 30, 48)):
        sw = 6 * math.sin(t * 4 + k * 1.6); c.move_to(dx, -60); c.line_to(dx + sw, 0); c.stroke()
    h = lerp(28, 50, fat)
    c.save(); c.translate(0, -85); c.scale(1, h / 70); c.arc(0, 0, 70, 0, 6.283); c.restore(); c.fill()
    if fat < 0.4:
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
        for k in range(4): c.move_to(-30 + k * 16, -100); c.line_to(-30 + k * 16, -72); c.stroke()
    c.set_source_rgb(*body); c.arc(78, -100, 24, 0, 6.283); c.fill()
    c.set_source_rgb(0.95, 0.92, 0.85); c.set_line_width(5); c.move_to(70, -120); c.line_to(62, -138); c.move_to(86, -120); c.line_to(94, -138); c.stroke()
    if fat > 0.6:
        c.set_source_rgb(0.95, 0.95, 0.92); c.arc(-20, -95, 16, 0, 6.283); c.fill(); c.arc(20, -78, 12, 0, 6.283); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def sheaf(c, x, y, s=1.0, ang=0.0, col=(0.95, 0.78, 0.30)):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.set_source_rgb(*col); c.set_line_width(5)
    for k in range(-4, 5):
        c.move_to(0, 0); c.curve_to(k * 3, -40, k * 6, -80, k * 9, -120); c.stroke()
        c.save(); c.translate(k * 9, -122); c.scale(1, 2.2); c.arc(0, 0, 5, 0, 6.283); c.restore(); c.fill()
    c.set_source_rgb(0.65, 0.42, 0.18); c.rectangle(-16, -60, 32, 10); c.fill()
    c.restore()

def star(c, x, y, r, a=1.0):
    c.set_source_rgba(1, 0.95, 0.70, a); c.move_to(x, y - r)
    for k in range(1, 10):
        ang = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
        c.line_to(x + rr * math.cos(ang), y + rr * math.sin(ang))
    c.close_path(); c.fill()

def moon_shape(c, x, y, r, a=1.0):
    c.set_source_rgba(0.98, 0.95, 0.85, a); c.arc(x, y, r, 0, 6.283); c.fill()

def bubble(c, x, y, w, h, a=1.0):
    c.set_source_rgba(1, 1, 1, 0.92 * a)
    c.save(); c.translate(x, y); c.scale(w / 2, h / 2); c.arc(0, 0, 1, 0, 6.283); c.restore(); c.fill()
    for k, r in enumerate((16, 10)):
        c.arc(x - w * 0.25 - k * 30, y + h / 2 + 20 + k * 26, r, 0, 6.283); c.fill()

def cross(c, x, y, s=1.0, col=(0.08, 0.06, 0.08)):
    c.set_source_rgb(*col); c.rectangle(x - 12 * s, y - 260 * s, 24 * s, 260 * s); c.fill(); c.rectangle(x - 80 * s, y - 210 * s, 160 * s, 22 * s); c.fill()

def rays(c, x, y, n=16, r=1400, a=0.25, t=0, col=(1, 0.9, 0.6)):
    for k in range(n):
        ang = k * 2 * math.pi / n + t * 0.05
        c.set_source_rgba(*col, a * (0.5 + 0.5 * math.sin(k * 1.7 + t)))
        c.move_to(x, y); c.line_to(x + r * math.cos(ang - 0.05), y + r * math.sin(ang - 0.05)); c.line_to(x + r * math.cos(ang + 0.05), y + r * math.sin(ang + 0.05)); c.close_path(); c.fill()

def stage_text(c, txt_, x, y, size, rgb=(1, 1, 1), a=1.0):
    c.select_font_face("DejaVu Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    w = c.text_extents(txt_)[4]
    c.set_source_rgba(0, 0, 0, 0.5 * a); c.move_to(x - w / 2 + 3, y + 3); c.show_text(txt_)
    c.set_source_rgba(*rgb, a); c.move_to(x - w / 2, y); c.show_text(txt_)
