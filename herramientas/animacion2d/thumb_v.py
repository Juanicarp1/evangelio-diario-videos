import sys; sys.path.insert(0,'/home/claude/jose')
from lib import *
import numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
# top: pit
g = cairo.LinearGradient(0, 0, 0, 960); g.add_color_stop_rgb(0, 0.10, 0.12, 0.25); g.add_color_stop_rgb(1, 0.02, 0.02, 0.05)
c.set_source(g); c.rectangle(0, 0, W, 960); c.fill()
c.set_source_rgb(0.18, 0.12, 0.08); c.rectangle(230, 420, 620, 560); c.fill()
c.set_source_rgb(0.04, 0.03, 0.02); c.rectangle(280, 420, 520, 560); c.fill()
beam = cairo.LinearGradient(0, 0, 0, 960); beam.add_color_stop_rgba(0, 0.7, 0.8, 1, 0.35); beam.add_color_stop_rgba(1, 0.7, 0.8, 1, 0.05)
c.set_source(beam); c.move_to(480, 0); c.line_to(600, 0); c.line_to(720, 960); c.line_to(360, 960); c.close_path(); c.fill()
c.save(); c.rectangle(0, 0, W, 940); c.clip()
jose(c, 540, 1230, 2.4, 'plain', face=1, head_down=-0.9, tears=1.0, t=0.3, arms=((2.6, 0.1), (-2.6, -0.1)))
c.restore()
# bottom: glory
g = cairo.LinearGradient(0, 960, 0, H); g.add_color_stop_rgb(0, 0.98, 0.72, 0.25); g.add_color_stop_rgb(1, 1.0, 0.88, 0.50)
c.set_source(g); c.rectangle(0, 960, W, 960); c.fill()
c.save(); c.rectangle(0, 960, W, 960); c.clip()
rays(c, 540, 1300, 22, 1500, 0.35, 0.0, (1, 1, 0.85))
c.set_source_rgb(0.80, 0.55, 0.18); c.rectangle(0, 1760, W, 160); c.fill()
for i in range(4): person(c, 80 + i * 90, 1860, 0.95, robe=BRO[i] if i else JUDAH, face=1, kneel=1, bow=0.75)
jose(c, 720, 2080, 2.3, 'gov', face=-1, glow=1.0, arms=((0.4, 0.2), (-1.0, -0.2)))
c.restore()
c.set_source_rgb(1, 1, 1); c.move_to(0, 930); c.line_to(W, 990); c.line_to(W, 1030); c.line_to(0, 970); c.close_path(); c.fill()
img = np.ndarray((H, W, 4), np.uint8, s.get_data())[..., :3][..., ::-1].copy()
im = Image.fromarray(img); d = ImageDraw.Draw(im)
A = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def T(txt, xy, size, fill, stroke=12):
    d.text(xy, txt, font=ImageFont.truetype(A, size), fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor='mm')
T("ESCLAVO", (540, 330), 170, (230, 235, 255))
T("13 AÑOS", (540, 980), 230, (255, 214, 0), 18)
T("GOBERNADOR", (540, 1230), 150, (255, 255, 255))
T("LA HISTORIA DE JOSÉ", (540, 1500), 74, (255, 255, 255), 8)
im.save('/home/claude/jose/Portada TikTok Jose.jpg', quality=93)
