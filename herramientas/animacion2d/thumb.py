import sys; sys.path.insert(0,'/home/claude/jose')
from lib import *
import numpy as np, cairocffi as cairo, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH); c = cairo.Context(s)
# left: dark pit
c.set_source_rgb(0.05, 0.05, 0.09); c.rectangle(0, 0, SW, SH); c.fill()
g = cairo.LinearGradient(0, 0, 0, SH); g.add_color_stop_rgb(0, 0.10, 0.12, 0.25); g.add_color_stop_rgb(1, 0.02, 0.02, 0.05)
c.set_source(g); c.rectangle(0, 0, 960, SH); c.fill()
c.set_source_rgb(0.18, 0.12, 0.08); c.rectangle(80, 380, 620, 700); c.fill()
c.set_source_rgb(0.04, 0.03, 0.02); c.rectangle(130, 380, 520, 700); c.fill()
beam = cairo.LinearGradient(0, 0, 0, SH); beam.add_color_stop_rgba(0, 0.7, 0.8, 1, 0.35); beam.add_color_stop_rgba(1, 0.7, 0.8, 1, 0.05)
c.set_source(beam); c.move_to(330, 0); c.line_to(450, 0); c.line_to(560, SH); c.line_to(220, SH); c.close_path(); c.fill()
jose(c, 390, 1240, 2.6, 'plain', face=1, head_down=-0.9, tears=1.0, t=0.3, arms=((2.6, 0.1), (-2.6, -0.1)))
# right: palace glory
g = cairo.LinearGradient(960, 0, SW, 0); g.add_color_stop_rgb(0, 0.98, 0.72, 0.25); g.add_color_stop_rgb(1, 1.0, 0.88, 0.50)
c.set_source(g); c.rectangle(960, 0, 960, SH); c.fill()
c.save(); c.rectangle(960, 0, 960, SH); c.clip()
rays(c, 1450, 330, 22, 1500, 0.35, 0.0, (1, 1, 0.85))
c.set_source_rgb(0.80, 0.55, 0.18); c.rectangle(960, 880, 960, 200); c.fill()
for i in range(5):
    person(c, 1080 + i * 95, 1010, 1.0, robe=BRO[i % 6] if i else JUDAH, face=1, kneel=1, bow=0.75)
jose(c, 1520, 1180, 2.5, 'gov', face=-1, glow=1.0, arms=((0.4, 0.2), (-1.1, -0.2)))
c.restore()
# divider: lightning-like diagonal
c.set_source_rgb(1, 1, 1); c.move_to(930, 0); c.line_to(1000, 0); c.line_to(950, 1080); c.line_to(880, 1080); c.close_path(); c.fill()
img = np.ndarray((SH, SW, 4), np.uint8, s.get_data())[..., :3][..., ::-1].copy()
im = Image.fromarray(img).convert('RGBA'); d = ImageDraw.Draw(im)
B = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def T(txt, xy, size, fill, stroke=14, anchor='mm'):
    f = ImageFont.truetype(B, size); d.text(xy, txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
T("ESCLAVO", (470, 150), 190, (230, 235, 255))
T("GOBERNADOR", (1450, 150), 170, (255, 255, 255))
# big 13 AÑOS badge center
f = ImageFont.truetype(B, 300)
d.text((960, 560), "13 AÑOS", font=f, fill=(255, 214, 0), stroke_width=22, stroke_fill=(0, 0, 0), anchor='mm')
# arrow
d.polygon([(700, 760), (1180, 760), (1180, 700), (1320, 800), (1180, 900), (1180, 840), (700, 840)], fill=(255, 40, 40), outline=(0, 0, 0), width=10)
im = im.convert('RGB').resize((1280, 720), Image.LANCZOS)
im.save('/home/claude/jose/Miniatura Jose.jpg', quality=93)
