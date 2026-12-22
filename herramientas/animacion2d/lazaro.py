import sys, json
sys.path.insert(0, '/home/claude/jose')
from engine import *
def W(x0, x1, lt, a, d): return lerp(x0, x1, ramp(lt, a, d))
MOURN = [(0.22, 0.20, 0.28), (0.30, 0.22, 0.20), (0.18, 0.22, 0.30), (0.28, 0.26, 0.22)]
MARTA, MARIA = (0.45, 0.28, 0.30), (0.25, 0.32, 0.50)
def olive(c, x, y, s=1.0, t=0):
    c.set_source_rgb(0.36, 0.27, 0.18); c.move_to(x - 10 * s, y); c.curve_to(x - 20 * s, y - 60 * s, x + 10 * s, y - 80 * s, x - 5 * s, y - 130 * s)
    c.line_to(x + 12 * s, y - 130 * s); c.curve_to(x + 25 * s, y - 80 * s, x + 5 * s, y - 50 * s, x + 14 * s, y); c.close_path(); c.fill()
    for i, (dx, dy, r) in enumerate(((-40, -150, 55), (30, -165, 60), (0, -200, 50), (-70, -190, 40), (65, -200, 42))):
        sw = 3 * math.sin(t * 1.3 + i)
        c.set_source_rgb(0.42 + 0.03 * (i % 2), 0.50, 0.36); c.arc(x + (dx + sw) * s, y + dy * s, r * s, 0, 6.283); c.fill()
def rockhill(c, x):
    c.set_source_rgb(0.66, 0.58, 0.46); c.move_to(x - 360, GY + 10); c.curve_to(x - 300, GY - 260, x + 280, GY - 300, x + 380, GY + 10); c.close_path(); c.fill()
    c.set_source_rgba(0.45, 0.38, 0.30, 0.6); c.set_line_width(5)
    for dx, dy in ((-200, -120), (150, -170), (60, -230), (-90, -200)): c.move_to(x + dx, GY + dy); c.line_to(x + dx + 50, GY + dy + 15); c.stroke()
def cave(c, x, open_=0.0, light=0.0):
    rockhill(c, x)
    c.set_source_rgb(0.08, 0.06, 0.05); c.save(); c.translate(x, GY - 5); c.scale(1, 1.25); c.arc(0, 0, 85, math.pi, 2 * math.pi); c.restore(); c.fill()
    if light > 0:
        rg = cairo.RadialGradient(x, GY - 60, 0, x, GY - 60, 160); rg.add_color_stop_rgba(0, 1, 0.96, 0.8, light); rg.add_color_stop_rgba(1, 1, 0.96, 0.8, 0)
        c.set_source(rg); c.arc(x, GY - 60, 160, 0, 6.283); c.fill()
    sx = x + 175 * open_
    c.set_source_rgb(0.58, 0.53, 0.47); c.arc(sx, GY - 80, 95, 0, 6.283); c.fill()
    c.set_source_rgba(0.40, 0.36, 0.32, 1); c.set_line_width(6); c.arc(sx, GY - 80, 95, 0, 6.283); c.stroke()
def bethany(c, t, dusk=0.0):
    sky(c, 'day' if dusk < 0.5 else 'dusk', t); sun(c, 1380, 470, 55, (1, 0.9, 0.6), 0.7)
    hills(c, (0.62, 0.66, 0.52), GY - 70, 45, 1.2, 0.7); hills(c, (0.70, 0.64, 0.46), GY - 20, 30, 1.6, 2.0)
    for x, w, h in ((560, 110, 120), (650, 90, 90), (1370, 120, 110)):
        c.set_source_rgb(0.86, 0.76, 0.58); c.rectangle(x - w / 2, GY - 60 - h, w, h); c.fill()
        c.set_source_rgb(0.40, 0.30, 0.22); c.rectangle(x - 12, GY - 60 - h * 0.55, 24, 34); c.fill()
    ground(c, (0.80, 0.70, 0.50), (0.55, 0.45, 0.30))
    olive(c, 640, GY + 20, 1.0, t); olive(c, 1290, GY + 30, 0.9, t + 2)
def lazarus(c, x, y, k):
    if k <= 0: return
    c.save(); c.translate(x, y)
    c.set_source_rgba(0.95, 0.93, 0.86, k); c.save(); c.scale(1, 1); c.move_to(-34, 0); c.curve_to(-40, -120, -30, -170, 0, -175); c.curve_to(30, -170, 40, -120, 34, 0); c.close_path(); c.restore(); c.fill()
    c.arc(0, -200, 30, 0, 6.283); c.fill()
    c.set_source_rgba(0.70, 0.66, 0.58, k); c.set_line_width(3)
    for yy in range(-160, 0, 22): c.move_to(-34, yy); c.line_to(34, yy + 8); c.stroke()
    c.restore()
def tears(c, p, k, t, s=1.0):
    if k <= 0 or not p: return
    hx, hy = p['head']
    for i, dx in enumerate((-9, 9)):
        ph = (t * 0.9 + i * 0.5) % 1.0
        y = hy + 4 + ph * 70 * s
        c.set_source_rgba(0.55, 0.78, 1.0, k * (1 - ph) * 0.95)
        c.move_to(hx + dx * s, y - 9 * s); c.curve_to(hx + dx * s + 7 * s, y, hx + dx * s + 6 * s, y + 8 * s, hx + dx * s, y + 8 * s)
        c.curve_to(hx + dx * s - 6 * s, y + 8 * s, hx + dx * s - 7 * s, y, hx + dx * s, y - 9 * s); c.fill()
def l_hook(c, lt, d, t):
    bethany(c, t); cave(c, 1150)
    for i, x in enumerate((690, 780)): person(c, x, GY + 40, 0.85, robe=MOURN[i], female=True, beard=False, face=1, head_down=0.6, tears=1.0, t=t)
    p = jesus(c, 960, s=1.15, face=1, head_down=0.55, tears=ramp(lt, 0.3, 0.8), t=t, arms=((0.3, 0.8), (-0.3, -0.2))); tears(c, p, ramp(lt, 0.3, 0.6), t, 1.15)
def l_tumba(c, lt, d, t):
    bethany(c, t); cave(c, 960)
    tag(c, "4 DÍAS EN LA TUMBA", CX, 520, ramp(lt, 0.4, 0.4), 44)
def l_llanto(c, lt, d, t):
    bethany(c, t); cave(c, 1230)
    person(c, 760, GY + 40, 0.95, robe=MARTA, female=True, beard=False, face=1, kneel=0.6, head_down=0.7, tears=1.0, t=t)
    person(c, 900, GY + 40, 0.95, robe=MARIA, female=True, beard=False, face=1, kneel=0.6, head_down=0.8, tears=1.0, t=t)
    for i, x in enumerate((1040, 1110)): person(c, x, GY + 20, 0.8, robe=MOURN[i + 2], female=i == 0, beard=i == 1, face=-1, head_down=0.5, tears=0.8, t=t)
def l_jesus(c, lt, d, t):
    bethany(c, t); cave(c, 1260)
    person(c, 1050, GY + 40, 0.95, robe=MARIA, female=True, beard=False, face=-1, kneel=0.8, head_down=0.8, tears=1.0, t=t)
    p = jesus(c, W(780, 880, lt, 0, d * 0.4), s=1.1, face=1, head_down=ramp(lt, d * 0.4, 0.6) * 0.6, tears=ramp(lt, d * 0.5, 0.6), t=t, step=t * 5 if lt < d * 0.4 else 0); tears(c, p, ramp(lt, d * 0.5, 0.6), t, 1.1)
def l_verso(c, lt, d, t):
    bethany(c, t, 0.6); cave(c, 1260)
    p = jesus(c, 930, s=1.25, face=1, head_down=0.6, tears=1.0, t=t, arms=((0.3, 0.9), (-0.3, -0.2))); tears(c, p, 1.0, t, 1.25)
    tag(c, "«Y LLORÓ JESÚS»", CX, 520, ramp(lt, 0.3, 0.4), 50)
def l_dolor(c, lt, d, t):
    bethany(c, t, 0.6); cave(c, 1270)
    rays(c, 900, GY - 150, 14, 900, 0.18 * ramp(lt, 0, 1), t)
    person(c, 1040, GY + 40, 0.95, robe=MARIA, female=True, beard=False, face=-1, kneel=0.8, head_down=lerp(0.8, 0.1, ramp(lt, 0.5, 1.0)), t=t)
    jesus(c, 880, s=1.1, face=1, glow=0.35, kneel=0.3, t=t, arms=((1.1, 0.4), (-0.3, -0.2)))
    heart(c, 960, 560, 30 + 3 * math.sin(t * 5), a=ramp(lt, 0.6, 0.5))
def l_ven(c, lt, d, t):
    bethany(c, t, 0.6); k = ramp(lt, 0.2, 0.8)
    cave(c, 1120, open_=k * 0.75, light=k * 0.8)
    rays(c, 1120, GY - 80, 16, 900, 0.22 * k, t)
    lazarus(c, 1120, GY + 10, ramp(lt, d * 0.3, 0.6))
    jesus(c, 790, s=1.1, face=1, glow=0.3 * k, t=t, arms=((lerp(0.3, 1.9, ramp(lt, 0, 0.5)), 0.2), (-0.3, -0.2)))
    person(c, 660, GY + 40, 0.85, robe=MARIA, female=True, beard=False, face=1, mood=1, t=t)
SEGS = [("¿Por qué Jesús lloró… si sabía que en unos minutos iba a resucitar a Lázaro?", 'l_hook'),
        ("Lázaro, su amigo, llevaba cuatro días en la tumba.", 'l_tumba'),
        ("Marta y María lloraban. Todos lloraban.", 'l_llanto'),
        ("Y Jesús, que sabía exactamente lo que iba a hacer… se detuvo y lloró con ellos.", 'l_jesus'),
        ("La Biblia lo dice en tres palabras: «Y lloró Jesús».", 'l_verso'),
        ("Jesús no solo tiene poder sobre la muerte. También le duele tu dolor.", 'l_dolor'),
        ("Y después gritó: «¡Lázaro, ven fuera!»… y el que estaba muerto, salió.", 'l_ven')]
CFG = dict(id='v25', out='25 Por que Jesus lloro.mp4', audio='v25.wav', title=("Sabía que iba a resucitarlo… y aun así", "LLORÓ"),
           stickers=[("Juan 11", 0, 1)], verse_label="Juan 11:35", segs=SEGS,
           scenes=dict(l_hook=l_hook, l_tumba=l_tumba, l_llanto=l_llanto, l_jesus=l_jesus, l_verso=l_verso, l_dolor=l_dolor, l_ven=l_ven),
           verse_scene='l_verso', tl='/home/claude/jose/v25_t.json', cta_audio='/home/claude/navidad/cta.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'voz':
        from cruz import tts
        tts(' '.join(t.replace('«', '').replace('»', '') for t, _ in SEGS), '/home/claude/jose/v25_cruz.wav')
    elif m == 'prep':
        import prep_short as P
        P.prep('/home/claude/jose/v25_cruz.wav', SEGS, CFG['tl'], '/home/claude/jose/v25.wav', SP=1.03, PAUSE=0.30)
    elif m == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0] + [round((s['s'] + s['e']) / 2 + 0.4, 2) for s in T['segs']] + [T['segs'][-1]['e'] - 0.3, T['dur'] + 2.0])
    else: render(CFG)
