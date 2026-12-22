import sys, json
sys.path.insert(0, '/home/claude/jose'); sys.path.insert(0, '/home/claude/navidad')
from engine import *
import lazaro as L
import video as V
def W(x0, x1, lt, a, d): return lerp(x0, x1, ramp(lt, a, d))
MUJ = (0.55, 0.30, 0.38); MOM = [(0.50, 0.35, 0.40), (0.35, 0.45, 0.55), (0.55, 0.45, 0.30)]
KID = [(0.85, 0.55, 0.30), (0.40, 0.60, 0.45), (0.80, 0.40, 0.45), (0.45, 0.50, 0.75)]
def crowd(c, xs, t, face=1, away=False, s=0.85):
    for i, x in enumerate(xs):
        person(c, x, GY + 20 + (i % 2) * 15, s, robe=BRO[i % len(BRO)], female=i % 3 == 1, beard=i % 3 != 1, face=-face if away else face, t=t, step=0)
def kid(c, x, i, t, face=1, **kw): return person(c, x, GY + 40, 0.55, robe=KID[i % 4], female=i % 2 == 1, beard=False, face=face, t=t, **kw)
def woman(c, x, t, **kw): return person(c, x, GY + 40, 0.92, robe=MUJ, female=True, beard=False, t=t, **kw)
# ---- HIJA (TikTok)
def h_hook(c, lt, d, t):
    L.bethany(c, t); crowd(c, (640, 1260, 1330), t, face=-1)
    jesus(c, 900, s=1.1, face=-1, glow=0.3, arms=((0.9, 0.4), (-0.3, -0.2)), t=t)
    woman(c, 1080, t, face=-1, kneel=0.8, head_down=0.5)
def h_sola(c, lt, d, t):
    L.bethany(c, t, 0.6); woman(c, 960, t, face=1, head_down=0.7, tears=0.8)
    coins(c, 1110, GY + 20, 6, t, a=1 - ramp(lt, d * 0.5, 0.6))
    tag(c, "12 AÑOS ENFERMA", CX, 520, ramp(lt, 0.3, 0.4), 46)
def h_lejos(c, lt, d, t):
    L.bethany(c, t); crowd(c, (1020, 1130, 1240), t, face=1, away=True)
    woman(c, W(900, 760, lt, 0, d), t, face=1, head_down=0.6)
    tag(c, "«IMPURA»", CX, 520, ramp(lt, 0.4, 0.4), 50)
def h_toca(c, lt, d, t):
    L.bethany(c, t); crowd(c, (640, 1250), t, face=1)
    jesus(c, W(980, 1060, lt, 0, d), s=1.1, face=1, step=t * 4, t=t)
    k = ramp(lt, d * 0.4, 0.5)
    woman(c, 840, t, face=1, kneel=0.8, arms=((lerp(0.3, 1.4, k), 0.1), (-0.3, -0.2)), head_down=0.3)
    if k > 0.6: rays(c, 960, GY - 120, 12, 500, 0.25 * (k - 0.6) * 2.5, t)
def h_quien(c, lt, d, t):
    L.bethany(c, t); crowd(c, (640, 1250, 1320), t, face=-1)
    jesus(c, 1060, s=1.1, face=-1, glow=0.25, t=t, arms=((0.5, 0.4), (-0.3, -0.2)))
    woman(c, 820, t, face=1, kneel=0.8, head_down=0.8, shake=0.5)
    tag(c, "«¿QUIÉN HA TOCADO?»", CX, 520, ramp(lt, 0.3, 0.4), 44)
def h_verso(c, lt, d, t):
    L.bethany(c, t, 0.6); rays(c, 960, GY - 160, 14, 900, 0.18, t)
    jesus(c, 1040, s=1.15, face=-1, glow=0.4, t=t, arms=((0.9, 0.5), (-0.3, -0.2)))
    woman(c, 840, t, face=1, kneel=0.8, head_down=lerp(0.8, 0.0, ramp(lt, 0.3, 1.0)))
    tag(c, "«HIJA»", CX, 520, ramp(lt, 0.4, 0.4), 60)
def h_final(c, lt, d, t):
    L.bethany(c, t, 0.6); rays(c, 960, GY - 160, 14, 900, 0.2, t)
    jesus(c, 1040, s=1.1, face=-1, glow=0.4, t=t, arms=((1.0, 0.3), (-0.3, -0.2)))
    woman(c, 860, t, face=1, kneel=1 - ramp(lt, 0.2, 1.0), mood=1)
    heart(c, 950, 560, 32 + 3 * math.sin(t * 5), a=ramp(lt, 0.8, 0.5))
# ---- NIÑOS (Instagram)
def n_hook(c, lt, d, t):
    L.bethany(c, t); jesus(c, 820, s=1.1, face=1, mood=-1, t=t, arms=((0.6, 0.3), (-0.3, -0.2)))
    for i, x in enumerate((1020, 1130)): person(c, x, GY + 25, 0.9, robe=BRO[i], face=-1, head_down=0.4, t=t)
def n_madres(c, lt, d, t):
    L.bethany(c, t)
    for i in range(3):
        x = W(1300 + i * 0, 780 + i * 150, lt, 0, d) 
        person(c, x + i * 0, GY + 30, 0.9, robe=MOM[i], female=True, beard=False, face=-1, step=t * 5, t=t)
        kid(c, x + 70, i, t, face=-1, step=t * 6)
def n_rinen(c, lt, d, t):
    L.bethany(c, t)
    for i, x in enumerate((760, 860)): person(c, x, GY + 25, 0.95, robe=BRO[i], face=1, mood=-1, t=t, arms=((1.3, 0.2), (-0.3, -0.2)))
    for i, x in enumerate((1030, 1170)):
        person(c, x, GY + 30, 0.9, robe=MOM[i], female=True, beard=False, face=-1, head_down=0.4, t=t); kid(c, x - 60, i, t, face=-1, head_down=0.5, tears=0.6)
def n_enojo(c, lt, d, t):
    L.bethany(c, t)
    jesus(c, W(700, 800, lt, 0, 0.6), s=1.12, face=1, t=t, arms=((lerp(0.3, 1.5, ramp(lt, 0.3, 0.4)), 0.2), (-0.3, -0.2)))
    for i, x in enumerate((960, 1060)): person(c, x, GY + 25, 0.92, robe=BRO[i], face=-1, head_down=0.6 * ramp(lt, 0.4, 0.5), t=t)
    for i, x in enumerate((1200, 1290)): kid(c, x, i, t, face=-1)
def n_verso(c, lt, d, t):
    L.bethany(c, t, 0.6); rays(c, 960, GY - 150, 14, 900, 0.18, t)
    jesus(c, 960, s=1.12, face=1, glow=0.35, kneel=0.4, t=t, arms=((1.5, 0.3), (-1.5, -0.3)))
    for i, x in enumerate((740, 820, 1100, 1180)): kid(c, W(x + (300 if x < 960 else -300) * 0, x, lt, 0, 1), i, t, face=1 if x < 960 else -1, step=t * 6 if lt < 1 else 0)
    tag(c, "«DEJAD LOS NIÑOS VENIR»", CX, 520, ramp(lt, 0.4, 0.4), 40)
def n_ev(c, lt, d, t):
    if lt < 2.6: n_enojo(c, lt, d, t)
    else: n_verso(c, lt - 2.6, d, t)
def n_brazos(c, lt, d, t):
    L.bethany(c, t, 0.6); rays(c, 960, GY - 150, 14, 900, 0.2, t)
    jesus(c, 960, s=1.12, face=1, glow=0.4, kneel=0.6, t=t, arms=((0.9, 1.2), (-0.9, -1.2)))
    for i, x in enumerate((870, 1050)): kid(c, x, i, t, face=1 if x < 960 else -1, mood=1)
    for i, x in enumerate((720, 1200)): person(c, x, GY + 30, 0.9, robe=MOM[i], female=True, beard=False, face=1 if x < 960 else -1, mood=1, t=t)
def n_final(c, lt, d, t):
    n_brazos(c, lt, d, t); heart(c, 960, 560, 32 + 3 * math.sin(t * 5), a=ramp(lt, 0.6, 0.5))
# ---- ALELUYA (YouTube)
def clouds(c, t, y=560):
    for i, (x, r) in enumerate(((620, 70), (720, 90), (850, 75), (1080, 85), (1200, 95), (1320, 70))):
        c.set_source_rgba(1, 1, 1, 0.9); c.arc(x + 8 * math.sin(t * 0.5 + i), y + (i % 2) * 20, r, 0, 6.283); c.fill()
def praise(c, t, lt, n=5, y0=GY + 30):
    for i in range(n):
        x = 680 + i * 140; up = 0.5 + 0.5 * math.sin(t * 2 + i)
        person(c, x, y0 + (i % 2) * 12, 0.85, robe=BRO[i % 6], female=i % 2 == 1, beard=i % 2 == 0, face=1 if i < n / 2 else -1, mood=1, t=t, arms=((2.5 + 0.15 * up, 0.2), (-2.5 - 0.15 * up, -0.2)))
def a_hook(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, CX, GY - 120, 80); rays(c, CX, GY - 120, 16, 1100, 0.2, t); land(c, 'green'); praise(c, t, lt)
def a_heb(c, lt, d, t):
    sky(c, 'dawn', t); land(c, 'green'); praise(c, t, lt)
    tag(c, "HALLELU + YAH", CX, 520, ramp(lt, 0.4, 0.4), 52)
def a_alaben(c, lt, d, t):
    sky(c, 'dawn', t); sun(c, CX, GY - 120, 80); rays(c, CX, GY - 120, 16, 1100, 0.25, t); land(c, 'green'); praise(c, t, lt)
    tag(c, "¡ALABEN A JEHOVÁ!", CX, 520, ramp(lt, 0.3, 0.4), 48)
def a_mundo(c, lt, d, t):
    sky(c, 'day', t); land(c, 'green')
    for i, w in enumerate(("ALELUYA", "HALLELUJAH", "ALLELUIA", "ALLÉLUIA")):
        tag(c, w, CX + (-170 if i % 2 == 0 else 170), 500 + (i // 2) * 90, ramp(lt, 0.2 + i * 0.35, 0.3), 34)
    praise(c, t, lt)
def a_cielo(c, lt, d, t):
    sky(c, 'dawn', t); rays(c, CX, 420, 18, 1400, 0.3, t); clouds(c, t, GY - 60)
    for i, x in enumerate((700, 830, 960, 1090, 1220)): V.angel(c, x, GY - 130 - (i % 2) * 40 + 8 * math.sin(t * 2 + i), 0.75, t, ramp(lt, i * 0.15, 0.5))
def a_verso(c, lt, d, t):
    a_cielo(c, 2, d, t); tag(c, "APOCALIPSIS 19:1", CX, 520, ramp(lt, 0.3, 0.4), 40)
def a_final(c, lt, d, t):
    a_hook(c, lt, d, t)
    for i, x in enumerate((760, 1160)): V.angel(c, x, 560 + 8 * math.sin(t * 2 + i), 0.6, t, ramp(lt, 0.5 + i * 0.3, 0.6))
VIDS = {
 'hija': dict(id='v26', out='26 Por que le dijo hija.mp4', title=("Llevaba 12 años sola… y Jesús la llamó", "HIJA"), verse_label="Marcos 5:34", stickers=[("Marcos 5", 0, 1)], verse_scene='h_verso',
   scenes=dict(h_hook=h_hook, h_sola=h_sola, h_lejos=h_lejos, h_toca=h_toca, h_quien=h_quien, h_verso=h_verso, h_final=h_final),
   segs=[("¿Por qué Jesús le dijo «hija» a una mujer que ni conocía?", 'h_hook'),
         ("Hacía doce años que estaba enferma. Había gastado todo lo que tenía en médicos… y estaba peor.", 'h_sola'),
         ("Por su enfermedad, la ley la consideraba impura. Nadie la podía tocar.", 'h_lejos'),
         ("Igual se metió entre la multitud… y tocó el borde de su manto.", 'h_toca'),
         ("Jesús se detuvo y preguntó: «¿Quién ha tocado mis vestidos?»", 'h_quien'),
         ("Ella, temblando, le contó toda la verdad. Y Jesús le dijo: «Hija, tu fe te ha hecho salva: ve en paz».", 'h_verso'),
         ("La mujer que nadie podía tocar… escuchó de la boca de Jesús que era su hija.", 'h_final')]),
 'ninos': dict(id='v27', out='27 Dejad los ninos.mp4', title=("Los discípulos los echaban… pero Jesús dijo", "DEJADLOS VENIR"), verse_label="Marcos 10:14", stickers=[("Marcos 10", 0, 1)], verse_scene='n_ev',
   scenes=dict(n_hook=n_hook, n_madres=n_madres, n_rinen=n_rinen, n_enojo=n_enojo, n_verso=n_verso, n_ev=n_ev, n_brazos=n_brazos, n_final=n_final),
   segs=[("¿Por qué Jesús se enojó con sus propios discípulos?", 'n_hook'),
         ("Unas madres le traían a sus hijos para que Jesús los tocara.", 'n_madres'),
         ("Y los discípulos las reñían, y no los dejaban acercarse.", 'n_rinen'),
         ("Cuando Jesús lo vio, se enojó y les dijo: «Dejad los niños venir, y no se lo estorbéis; porque de los tales es el reino de Dios».", 'n_ev'),
         ("Y tomándolos en los brazos, los bendecía.", 'n_brazos'),
         ("Para Jesús, nadie es demasiado chico para acercarse a él.", 'n_final')]),
 'aleluya': dict(id='v28', out='28 Aleluya significa.mp4', title=("Cada vez que decís \"Aleluya\"…", "NOMBRÁS A DIOS"), verse_label="Apocalipsis 19:1", stickers=[("¿sabías?", 0, 1)], verse_scene='a_verso',
   scenes=dict(a_hook=a_hook, a_heb=a_heb, a_alaben=a_alaben, a_mundo=a_mundo, a_cielo=a_cielo, a_verso=a_verso, a_final=a_final),
   segs=[("¿Sabías qué significa, en realidad, la palabra Aleluya?", 'a_hook'),
         ("Viene del hebreo: hallelu, que significa alaben… y Yah, que es el nombre de Dios.", 'a_heb'),
         ("O sea que Aleluya quiere decir: ¡Alaben a Jehová!", 'a_alaben'),
         ("Y es una palabra que se dice casi igual en todos los idiomas del mundo.", 'a_mundo'),
         ("En el Apocalipsis, es lo que se escucha en el cielo:", 'a_cielo'),
         ("«Aleluya: Salvación y honra y gloria y potencia al Señor Dios nuestro».", 'a_verso'),
         ("Así que la próxima vez que digas Aleluya… estás haciendo lo mismo que se hace en el cielo.", 'a_final')]),
}
def cfg(k):
    v = VIDS[k]
    return dict(id=v['id'], out=v['out'], audio=v['id'] + '.wav', title=v['title'], stickers=v['stickers'], verse_label=v['verse_label'], segs=v['segs'],
                scenes=v['scenes'], verse_scene=v['verse_scene'], tl=f"/home/claude/jose/{v['id']}_t.json", cta_audio='/home/claude/navidad/cta.wav')
if __name__ == '__main__':
    k, m = sys.argv[1], sys.argv[2]; C = cfg(k)
    if m == 'voz':
        from cruz import tts
        tts(' '.join(t.replace('«', '').replace('»', '') for t, _ in C['segs']), f"/home/claude/jose/{C['id']}_cruz.wav")
    elif m == 'prep':
        import prep_short as P
        P.prep(f"/home/claude/jose/{C['id']}_cruz.wav", C['segs'], C['tl'], f"/home/claude/jose/{C['id']}.wav", SP=1.03, PAUSE=0.30)
    elif m == 'test':
        T = json.load(open(C['tl'])); test(C, [0.0] + [round((s['s'] + s['e']) / 2 + 0.4, 2) for s in T['segs']])
    else: render(C)
