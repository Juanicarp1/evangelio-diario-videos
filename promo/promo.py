import json, math, subprocess as SP, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Wd, Ht, FPS = 1080, 1920, 30
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
SANS = sys.argv[2] if len(sys.argv) > 2 else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
NAVY, GOLD = (24, 47, 120), (245, 197, 66)
SEGS = [
 ("¿Querés leer la Biblia todos los días, pero nunca sabés por dónde empezar?", None, "¿Nunca sabés por dónde empezar?"),
 ("Te presento Encontrado: una app gratis para leer la Biblia y disfrutarla.", 'inicio', "ENCONTRADO"),
 ("Cada día, un versículo nuevo.", 'inicio', "Un versículo cada día"),
 ("La Biblia completa, en la Reina-Valera de 1909.", 'leer', "La Biblia completa"),
 ("Juegos bíblicos para aprender jugando, solo o con tus hijos.", 'juego', "Juegos bíblicos"),
 ("Más de treinta planes de lectura, para seguir solo o con tu iglesia.", 'planes', "Planes de lectura"),
 ("Buscá cualquier palabra y guardá tus versículos favoritos.", 'busqueda', "Buscá y guardá"),
 ("Es gratis y no hace falta descargar nada. Entrá desde el link de nuestro perfil.", None, "GRATIS"),
]
def voice():
    parts, tl, t = [], [], 0.0
    for i, (txt, scr, head) in enumerate(SEGS):
        f = f'v{i}.mp3'
        SP.run(['python3', '/home/claude/jose/tomas.py', txt, f, '+6%'], check=True)
        d = float(SP.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
        tl.append([t, t + d]); parts.append(f); t += d + 0.25
    fc = ''.join(f'[{i}:a]apad=pad_dur=0.25[a{i}];' for i in range(len(parts))) + ''.join(f'[a{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=0:a=1[o]'
    SP.run(['ffmpeg', '-v', 'error', '-y'] + sum([['-i', p] for p in parts], []) + ['-filter_complex', fc, '-map', '[o]', '-ar', '44100', 'voz.mp3'], check=True)
    json.dump(tl, open('tl.json', 'w')); print('dur', round(t, 1))
def font(p, s): return ImageFont.truetype(p, s)
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def bg():
    y = np.linspace(0, 1, Ht)[:, None]
    top, bot = np.array([60, 30, 20]), np.array([120, 50, 20])  # BGR navy-ish gradient
    g = (top * (1 - y) + bot * y)[:, None, :].repeat(Wd, 1).reshape(Ht, Wd, 3)
    return g.astype(np.uint8)
BG = bg()
SCR = {}
def phone(name):
    if name in SCR: return SCR[name]
    im = Image.open(f'{name}.png').convert('RGB')
    w = 470; h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    pad = 22; fr = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(fr); d.rounded_rectangle((0, 0, fr.width - 1, fr.height - 1), 70, fill=(15, 15, 20, 255))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 50, fill=255)
    fr.paste(im, (pad, pad), m)
    sh = Image.new('RGBA', (fr.width + 80, fr.height + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 50, fr.width + 40, fr.height + 50), 70, fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(25)); sh.alpha_composite(fr, (40, 40))
    SCR[name] = sh; return sh
def text_center(d, txt, y, f, fill, maxw=900):
    words, lines, cur = txt.split(), [], ''
    for w in words:
        if d.textlength((cur + ' ' + w).strip(), font=f) > maxw and cur: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur)
    for ln in lines:
        lw = d.textlength(ln, font=f); d.text(((Wd - lw) / 2 + 4, y + 4), ln, font=f, fill=(0, 0, 0, 120)); d.text(((Wd - lw) / 2, y), ln, font=f, fill=fill); y += int(f.size * 1.15)
    return y
ICON = Image.open('/home/claude/encontrado/icons/icon-512.png').convert('RGBA')
def frame(t, tl, total):
    i = max([k for k in range(len(tl)) if tl[k][0] - 0.05 <= t] or [0]); s, e = tl[i]; lt = t - s
    im = Image.fromarray(cv2.cvtColor(BG, cv2.COLOR_BGR2RGB)).convert('RGBA'); d = ImageDraw.Draw(im)
    # glow
    g = Image.new('RGBA', (Wd, Ht), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((140, 700, 940, 1500), fill=(245, 197, 66, 60)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    txt, scr, head = SEGS[i]
    if scr is None and i == 0:
        k = ease(lt / 0.4)
        f = font(ANTON, 104); y = 640
        y = text_center(d, "¿Querés leer la Biblia todos los días…", y, f, (255, 255, 255), 900)
        text_center(d, "y nunca sabés por dónde empezar?", y + 60, font(ANTON, 118), GOLD, 900)
        ic = ICON.resize((220, 220)); im.alpha_composite(ic, (430, 330 + int(10 * math.sin(t * 3))))
    elif scr is None:
        ic = ICON.resize((300, 300)); im.alpha_composite(ic, (390, 360))
        text_center(d, "ENCONTRADO", 700, font(ANTON, 150), (255, 255, 255))
        text_center(d, "GRATIS · sin descargar nada", 900, font(ANTON, 76), GOLD)
        k = ease((lt - 0.8) / 0.4)
        pill = Image.new('RGBA', (900, 130), (0, 0, 0, 0)); ImageDraw.Draw(pill).rounded_rectangle((0, 0, 899, 129), 65, fill=(245, 197, 66, int(255 * k)))
        im.alpha_composite(pill, (90, 1060)); text_center(ImageDraw.Draw(im), "encontrado-biblia.netlify.app", 1095, font(SANS, 50), (24, 47, 120, int(255 * k)))
        text_center(ImageDraw.Draw(im), "👉 Link en nuestro perfil" if False else "Link en nuestro perfil", 1260, font(ANTON, 80), (255, 255, 255, int(255 * ease((lt - 1.6) / 0.4))))
    else:
        f = font(ANTON, 104 if len(head) < 20 else 88)
        k = ease(lt / 0.35)
        hd = Image.new('RGBA', (Wd, 300), (0, 0, 0, 0)); text_center(ImageDraw.Draw(hd), head.upper(), 20, f, GOLD if i != 1 else (255, 255, 255))
        hd.putalpha(hd.getchannel('A').point(lambda a: int(a * k))); im.alpha_composite(hd, (0, 300 - int(30 * (1 - k))))
        ph = phone(scr); prev = SEGS[i - 1][1]
        if prev != scr:
            x = int(Wd / 2 - ph.width / 2 + (1 - ease(lt / 0.45)) * 900)
        else: x = int(Wd / 2 - ph.width / 2)
        y = 520 + int(12 * math.sin(t * 2.2))
        im.alpha_composite(ph, (x, y))
        if prev != scr and lt < 0.45 and prev is not None:
            po = phone(prev); im.alpha_composite(po, (int(Wd / 2 - po.width / 2 - ease(lt / 0.45) * 1000), y))
    # captions
    if i > 0:
        cf = font(SANS, 44); words = txt.split(); n = int(len(words) * min(1, (lt + 0.2) / max(0.1, e - s)))
        cap = ' '.join(words[:max(1, n)])
        cb = Image.new('RGBA', (Wd, 260), (0, 0, 0, 0)); cd = ImageDraw.Draw(cb)
        yy = text_center(cd, cap, 30, cf, (255, 255, 255), 900)
        if i not in (0, 7):
            box = Image.new('RGBA', (Wd, 260), (0, 0, 0, 0)); ImageDraw.Draw(box).rounded_rectangle((60, 10, Wd - 60, yy + 20), 30, fill=(10, 15, 40, 170)); im.alpha_composite(box, (0, 1630)); im.alpha_composite(cb, (0, 1630))
    if t < 0.12 and False: pass
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)
def render(test=False):
    tl = json.load(open('tl.json')); total = tl[-1][1] + 1.5
    if test:
        ts = [0.5] + [(a + b) / 2 for a, b in tl[1:]]
        cv2.imwrite('chk.png', np.hstack([cv2.resize(frame(x, tl, total), (270, 480)) for x in ts])); return
    p = SP.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{Wd}x{Ht}', '-r', str(FPS), '-i', '-', '-i', 'voz.mp3',
                  '-filter_complex', '[1:a]apad[a]', '-map', '0:v', '-map', '[a]', '-t', f'{total:.2f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', 'Encontrado promo.tmp.mp4'], stdin=SP.PIPE)
    for k in range(int(total * FPS)): p.stdin.write(frame(k / FPS, tl, total).tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    import os; os.replace('Encontrado promo.tmp.mp4', 'Encontrado promo.mp4'); print('ok', round(total, 1))
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'voice': voice()
    elif m == 'test': render(True)
    else: render()
