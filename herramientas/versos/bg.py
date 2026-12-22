import cairocffi as cairo, numpy as np, math, json, sys, subprocess, random
import os
W, H, FPS = 1080, 1920, 30
T = 30

SERIF = "EB Garamond"
random.seed(3)
stars = [(random.uniform(0, W), random.uniform(0, 1100), random.uniform(1, 3), random.uniform(0, 6.28)) for _ in range(140)]
motes = [(random.uniform(0, W), random.uniform(0, H), random.uniform(2, 5), random.uniform(25, 70), random.uniform(0, 6.28)) for _ in range(45)]

def lerp(a, b, k): return a + (b - a) * k
def lc(c1, c2, k): return tuple(lerp(x, y, k) for x, y in zip(c1, c2))
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def fade(t, a, b, d=0.5): return ease((t - a) / d) * (1 - ease((t - b) / d))


def wrap(ctx, text, size, maxw):
    ctx.set_font_size(size)
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if ctx.text_extents(test)[4] > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = test
    lines.append(cur)
    if len(lines) > 1 and len(lines[-1].split()) <= 2:
        prev = lines[-2].split()
        while len(prev) > 2 and len(lines[-1].split()) < 3:
            lines[-1] = prev.pop() + " " + lines[-1]
        lines[-2] = " ".join(prev)
    return lines

def text_c(ctx, s, y, size, rgb, alpha, weight=cairo.FONT_WEIGHT_NORMAL, slant=cairo.FONT_SLANT_NORMAL, rise=0):
    if alpha <= 0.002: return
    ctx.select_font_face(SERIF, slant, weight); ctx.set_font_size(size)
    w = ctx.text_extents(s)[4]; x = (W - w) / 2; y = y + (1 - alpha) * rise
    for dx, dy, a in [(0, 4, 0.55), (0, 2, 0.5)]:
        ctx.set_source_rgba(0, 0, 0.05, a * alpha); ctx.move_to(x + dx, y + dy); ctx.show_text(s)
    ctx.set_source_rgba(*rgb, alpha); ctx.move_to(x, y); ctx.show_text(s)

def background(t):
    p = t / T
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    dawn = ease(p * 1.15)
    # sky
    g = cairo.LinearGradient(0, 0, 0, 1500)
    g.add_color_stop_rgb(0, *lc((0.03, 0.04, 0.12), (0.10, 0.16, 0.36), dawn))
    g.add_color_stop_rgb(0.55, *lc((0.10, 0.08, 0.25), (0.55, 0.36, 0.48), dawn))
    g.add_color_stop_rgb(1, *lc((0.30, 0.15, 0.25), (1.0, 0.68, 0.35), dawn))
    ctx.set_source(g); ctx.paint()
    # stars
    for x, y, r, ph in stars:
        a = (1 - dawn) * (0.5 + 0.5 * math.sin(t * 2 + ph)) * 0.9
        if a > 0.02:
            ctx.set_source_rgba(1, 1, 0.95, a); ctx.arc(x, y, r, 0, 6.283); ctx.fill()
    # sun + rays
    sx, sy = W / 2, lerp(1680, 1340, ease(p * 1.1))
    ctx.save(); ctx.translate(sx, sy); ctx.rotate(t * 0.04)
    for i in range(18):
        ctx.save(); ctx.rotate(i * 6.283 / 18)
        rg = cairo.LinearGradient(0, 0, 0, -1400)
        rg.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.16 * dawn); rg.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
        ctx.set_source(rg); ctx.move_to(0, 0); ctx.line_to(-55, -1400); ctx.line_to(55, -1400); ctx.close_path(); ctx.fill()
        ctx.restore()
    ctx.restore()
    rg = cairo.RadialGradient(sx, sy, 0, sx, sy, 520)
    rg.add_color_stop_rgba(0, 1, 0.97, 0.85, 1); rg.add_color_stop_rgba(0.18, 1, 0.88, 0.55, 0.85)
    rg.add_color_stop_rgba(0.45, 1, 0.7, 0.35, 0.25); rg.add_color_stop_rgba(1, 1, 0.6, 0.3, 0)
    ctx.set_source(rg); ctx.arc(sx, sy, 520, 0, 6.283); ctx.fill()
    # back hills
    ctx.set_source_rgb(*lc((0.06, 0.05, 0.12), (0.25, 0.16, 0.22), dawn))
    ctx.move_to(0, 1680); ctx.curve_to(250, 1590, 420, 1660, 600, 1620); ctx.curve_to(800, 1570, 950, 1640, W, 1600)
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    # front hill + cross
    dark = lc((0.02, 0.02, 0.05), (0.07, 0.04, 0.07), dawn)
    ctx.set_source_rgb(*dark)
    ctx.move_to(0, 1800); ctx.curve_to(300, 1750, 420, 1590, 540, 1590); ctx.curve_to(660, 1590, 780, 1750, W, 1790)
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    cx, base = 540, 1600
    ctx.rectangle(cx - 17, base - 430, 34, 440); ctx.fill()
    ctx.rectangle(cx - 130, base - 340, 260, 32); ctx.fill()
    # light motes
    for x, y, r, sp, ph in motes:
        yy = (y - t * sp) % H; xx = x + 18 * math.sin(t * 0.8 + ph)
        a = 0.35 * (0.5 + 0.5 * math.sin(t * 1.7 + ph)) * (0.4 + 0.6 * dawn)
        mg = cairo.RadialGradient(xx, yy, 0, xx, yy, r * 3)
        mg.add_color_stop_rgba(0, 1, 0.93, 0.7, a); mg.add_color_stop_rgba(1, 1, 0.93, 0.7, 0)
        ctx.set_source(mg); ctx.arc(xx, yy, r * 3, 0, 6.283); ctx.fill()
    # readability scrim behind text
    sg = cairo.LinearGradient(0, 200, 0, 1150)
    sg.add_color_stop_rgba(0, 0, 0, 0.08, 0); sg.add_color_stop_rgba(0.3, 0, 0, 0.08, 0.28)
    sg.add_color_stop_rgba(0.75, 0, 0, 0.08, 0.28); sg.add_color_stop_rgba(1, 0, 0, 0.08, 0)
    ctx.set_source(sg); ctx.rectangle(0, 200, W, 950); ctx.fill()

    return surf, ctx
