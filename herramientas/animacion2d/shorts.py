import sys; sys.path.insert(0,'/home/claude/jose')
import render as RD, numpy as np, cv2, subprocess
from PIL import Image, ImageDraw, ImageFont
A = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
HOOKS = ["Sus hermanos lo vendieron\ncomo esclavo 😳", "Hizo lo correcto…\ny terminó preso", "Lo olvidaron 2 años\nen la cárcel… hasta que", "13 años después,\nlos tuvo de rodillas…"]
HOOKS = [h.replace(' 😳', '') for h in HOOKS]
def banner(i):
    im = Image.new('RGBA', (1080, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(340): d.line([(0, y), (1080, y)], fill=(10, 8, 20, int(235 if y < 300 else 235 * (340 - y) / 40)))
    f1 = ImageFont.truetype(A, 44); t = f"JOSÉ · PARTE {i+1}/4"
    w = d.textlength(t, font=f1); d.rounded_rectangle(((1080-w)/2-26, 40, (1080+w)/2+26, 104), 32, fill=(240, 200, 110, 255))
    d.text(((1080-w)/2, 44), t, font=f1, fill=(20, 15, 10))
    f2 = ImageFont.truetype(A, 78)
    for k, line in enumerate(HOOKS[i].split('\n')):
        w = d.textlength(line, font=f2)
        d.text(((1080-w)/2, 120 + k * 92), line, font=f2, fill=(255, 255, 255) if k == 0 else (255, 214, 0), stroke_width=5, stroke_fill=(0, 0, 0))
    im.save(f'banner{i+1}.png')
def endcard(i):
    st = RD.cta_stage(0.0); ov = {'v': []}
    nxt = f"La PARTE {i+2} ya está" if i < 3 else ""
    tb = RD.text_block([(f"Parte {i+2} de 4 👉".replace(' 👉',''), 96, RD.GOLD), ("en nuestro perfil", 70, RD.WHITE), ("Seguinos para no perdértela", 52, (235, 225, 210)), ("@evangeliodiario97", 44, RD.GOLD)], 1000, f'end{i}')
    ov['v'].append((tb, 40, 520, 1.0))
    v = RD.make_v(st, ov); cv2.imwrite(f'end{i+1}.png', v)
for i in range(4):
    banner(i)
    if i < 3: endcard(i)
