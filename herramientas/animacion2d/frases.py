from engine import *
def W(x0, x1, lt, a, d): return lerp(x0, x1, ramp(lt, a, d))
def badge(c, n, a=1.0):
    if a <= 0: return
    c.set_source_rgba(0.90, 0.15, 0.15, a); c.arc(720, 520, 58, 0, 6.283); c.fill()
    c.set_source_rgba(1, 1, 1, a); c.set_line_width(5); c.arc(720, 520, 58, 0, 6.283); c.stroke()
    stage_text(c, str(n), 720, 552, 84, (1, 1, 1), a)
def phrase(c, txt_, a, y=800): tag(c, txt_, 1060, 545, a, 28)
def basin(c, x, y):
    c.set_source_rgb(0.75, 0.70, 0.62); c.save(); c.translate(x, y); c.scale(1, 0.35); c.arc(0, 0, 80, 0, 3.1416); c.restore(); c.fill()
    c.set_source_rgb(0.40, 0.65, 0.85); c.save(); c.translate(x, y); c.scale(1, 0.2); c.arc(0, 0, 72, 0, 6.283); c.restore(); c.fill()
    c.set_source_rgb(0.55, 0.45, 0.35); c.rectangle(x - 10, y, 20, 90); c.fill()
def goat(c, x, y, s, t, load=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.85, 0.82, 0.76); c.save(); c.scale(1, 0.55); c.arc(0, -110, 60, 0, 6.283); c.restore(); c.fill()
    c.arc(-62, -82 + 3 * math.sin(t * 3), 22, 0, 6.283); c.fill()
    c.set_source_rgb(0.4, 0.35, 0.3); c.set_line_width(6); c.move_to(-70, -100); c.curve_to(-60, -130, -40, -130, -45, -110); c.stroke()
    c.set_source_rgb(0.85, 0.82, 0.76); c.set_line_width(10)
    for k, dx in enumerate((-35, -15, 20, 38)): c.move_to(dx, -40); c.line_to(dx + 6 * math.sin(t * 5 + k), 0); c.stroke()
    if load > 0:
        c.set_source_rgba(0.15, 0.12, 0.15, load); c.save(); c.translate(0, -105); c.scale(1.4, 0.8); c.arc(0, 0, 40, 0, 6.283); c.restore(); c.fill()
    c.restore()
def l_hook(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert')
    icons = [(700, 'basin'), (830, 'old'), (960, 'coin'), (1090, 'help'), (1220, 'goat')]
    for i, (x, kind) in enumerate(icons):
        a = 1.0
        if a <= 0: continue
        c.push_group()
        if kind == 'basin': basin(c, x, 660)
        elif kind == 'old': person(c, x, 760, 0.55, robe=(0.5, 0.4, 0.3), hair=(0.95, 0.95, 0.95), beard=(0.95, 0.95, 0.95))
        elif kind == 'coin': c.set_source_rgb(1, 0.82, 0.3); c.arc(x, 650, 45, 0, 6.283); c.fill(); c.set_source_rgb(0.85, 0.62, 0.15); c.arc(x, 650, 28, 0, 6.283); c.fill()
        elif kind == 'help': heart(c, x, 650, 38)
        else: goat(c, x + 10, 720, 0.6, t)
        c.pop_group_to_source(); c.paint_with_alpha(a)
def l_1(c, lt, d, t):
    wall_room(c, (0.88, 0.78, 0.60)); badge(c, 1)
    basin(c, CX + 40, GY - 90)
    p = person(c, CX - 80, GY + 30, 1.0, robe=(0.75, 0.15, 0.15), hair=(0.15, 0.10, 0.06), beard=False, collar=True, headband=True, face=1, arms=((0.3, 0.2), (-1.0 - 0.2 * math.sin(t * 6), -0.8)))
    for i in range(8):
        ph = (t * 1.5 + i / 8) % 1; c.set_source_rgba(0.6, 0.85, 1, 1 - ph); c.arc(CX + 20 + 10 * math.sin(i), GY - 170 + 80 * ph, 5, 0, 6.283); c.fill()
    for i, x in enumerate((1200, 1290)): person(c, x, GY + 40, 0.8, robe=BRO[i + 2], face=-1)
    phrase(c, "«LAVARSE LAS MANOS»", ramp(lt, 0.2, 0.3), 470)
def l_2(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert'); badge(c, 2)
    person(c, CX + 60, GY + 30, 1.15, robe=(0.50, 0.40, 0.30), hair=(0.95, 0.95, 0.95), beard=(0.95, 0.95, 0.95), face=-1, head_down=0.3, arms=((0.3, 0.2), (-0.6, -0.3)))
    c.set_source_rgb(0.45, 0.30, 0.15); c.set_line_width(8); c.move_to(CX - 10, GY - 140); c.line_to(CX - 20, GY + 30); c.stroke()
    n = int(969 * ramp(lt, 1.2, 2.5)); stage_text(c, str(n), 1180, 680, 110, (1, 0.88, 0.4), ramp(lt, 1.2, 0.3))
    phrase(c, "«MÁS VIEJO QUE MATUSALÉN»", ramp(lt, 0.2, 0.3), 470)
def l_3(c, lt, d, t):
    sky(c, 'day', t); land(c, 'desert'); badge(c, 3)
    k = ramp(lt, d * 0.5, 0.8)
    r = 110 * (1 - 0.5 * k)
    c.set_source_rgb(1, 0.82, 0.3); c.arc(lerp(CX, 1180, k), 640, r, 0, 6.283); c.fill(); c.set_source_rgb(0.85, 0.62, 0.15); c.arc(lerp(CX, 1180, k), 640, r * 0.62, 0, 6.283); c.fill()
    if k > 0: person(c, 860, GY + 30, 1.0, robe=(0.30, 0.45, 0.65), face=1, glow=0.6 * k, arms=((2.4 * k, 0.2), (-2.4 * k, -0.2)))
    phrase(c, "«TALENTO»", ramp(lt, 0.2, 0.3), 470)
def l_4(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert'); badge(c, 4)
    k = ramp(lt, d * 0.4, 1.2)
    person(c, 1060, GY + 30, 0.95, robe=(0.85, 0.82, 0.75), face=-1, kneel=1 - 0.6 * k, head_down=0.8 * (1 - k), arms=((-0.8, -1.0), (-0.3, -0.2)))
    person(c, 880, GY + 30, 1.0, robe=(0.35, 0.50, 0.40), face=1, kneel=0.4 * (1 - k), arms=((0.3, 0.2), (-1.3, -0.4)))
    phrase(c, "«BUEN SAMARITANO»", ramp(lt, 0.2, 0.3), 470)
def l_5(c, lt, d, t):
    sky(c, 'dusk', t); land(c, 'desert'); badge(c, 5)
    goat(c, W(860, 1220, lt, d * 0.3, d * 0.7), GY + 30, 1.0, t, ramp(lt, d * 0.2, 0.6))
    phrase(c, "«CHIVO EXPIATORIO»", ramp(lt, 0.2, 0.3), 470)
def l_jesus(c, lt, d, t, k2=0.0):
    k = max(k2, ramp(lt, 0.3, 1.2))
    sky(c, 'night', t); c.set_source_rgba(1, 0.72, 0.42, 0.65 * k); c.rectangle(0, 0, SW, SH); c.fill()
    sun(c, CX, GY - 140, 60, glow=k); rays(c, CX, GY - 140, 18, 1200, 0.22 * k, t)
    hills(c, (0.08, 0.05, 0.07), GY + 20, 110, 2.0, 0.0); cross(c, CX, GY - 60, 1.3)
    c.set_source_rgba(0.1, 0.08, 0.1, 0.8 * (1 - k)); c.save(); c.translate(CX, GY - 230); c.scale(1.6, 0.8); c.arc(0, 0, 60, 0, 6.283); c.restore(); c.fill()
def l_verse(c, lt, d, t): l_jesus(c, lt, d, t, 1.0)
def l_end(c, lt, d, t):
    l_hook(c, 5.0, d, t)
    stage_text(c, "?", CX, 590, 110, (1, 0.88, 0.4), ramp(lt, 0.3, 0.3))
CFG = dict(id='v11', out='11 5 frases que decis todos los dias y son de la Biblia.mp4', audio='v11.mp3', title=("5 frases que decís todos los días…", "Y SON DE LA BIBLIA"),
  stickers=[("la última te va a SORPRENDER", 0, 0), ("Jesús los cargó DE VERDAD", 6, 6)], verse_label="Isaías 53:6",
  segs=[("Cinco frases que decís todos los días… y vienen de la Biblia. La última te va a sorprender.", 'l_hook'),
        ("Uno: «lavarse las manos». Viene de Pilato, que se lavó las manos delante de todos, para no hacerse cargo de Jesús.", 'l_1'),
        ("Dos: «más viejo que Matusalén». Según el Génesis, vivió novecientos sesenta y nueve años. Nadie en la Biblia vivió más.", 'l_2'),
        ("Tres: «talento». Era una moneda enorme. Por la parábola de los talentos, pasó a significar lo que Dios te dio para usar.", 'l_3'),
        ("Cuatro: «ser un buen samaritano». Viene de la parábola de Jesús, sobre un hombre que ayudó a un herido que todos habían ignorado.", 'l_4'),
        ("Y cinco: «chivo expiatorio». En Israel, una vez al año, un macho cabrío era enviado al desierto, cargando simbólicamente los pecados del pueblo.", 'l_5'),
        ("Siglos después, Jesús los cargó de verdad.", 'l_jesus'), ("Isaías, capítulo cincuenta y tres, versículo seis.", 'l_ref'),
        ("«Mas Jehová cargó en él el pecado de todos nosotros».", 'l_verse'), ("¿Cuál de estas no sabías? Contame en los comentarios.", 'l_end')],
  scenes=dict(l_hook=l_hook, l_1=l_1, l_2=l_2, l_3=l_3, l_4=l_4, l_5=l_5, l_jesus=l_jesus, l_ref=l_verse, l_verse=l_verse, l_end=l_end), verse_scene='l_verse',
  tl='/home/claude/jose/v11_t.json')
if __name__ == '__main__':
    import prep_short as P
    m = sys.argv[1]
    if m == 'prep': P.prep('/home/claude/jose/v11.mp3', CFG['segs'], CFG['tl'], '/home/claude/jose/v11_fast.mp3', SP=1.05, PAUSE=0.34)
    elif m == 'test':
        T = json.load(open(CFG['tl'])); test(CFG, [0.0] + [round((s['s'] + s['e']) / 2 + 0.5, 2) for s in T['segs']])
    else: render(CFG)
