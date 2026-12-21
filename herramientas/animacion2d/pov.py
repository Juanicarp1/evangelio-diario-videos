import sys, json
sys.path.insert(0, '/home/claude/jose'); sys.path.insert(0, '/home/claude/navidad')
from engine import *
import video as V
VIDS = {
 'jose': dict(id='v18', out='18 POV Jose.mp4', title=("POV: sos José y tu prometida…", "ESTÁ EMBARAZADA"), verse_label="Mateo 1:20", stickers=[("Mateo 1", 0, 1)],
   segs=[("Estoy comprometido con María. Ya tengo todo planeado.", 'jose'),
         ("Y un día me entero… de que está embarazada. Y el hijo no es mío.", 'jose'),
         ("No quiero avergonzarla. Pienso dejarla en secreto.", 'jose'),
         ("Esa noche, un ángel me habla en sueños:", 'sueno'),
         ("«José, hijo de David, no temas de recibir a María tu mujer, porque lo que en ella es engendrado, del Espíritu Santo es».", 'sueno_nombre'),
         ("Me despierto… y hago exactamente lo que Dios me dijo.", 'viaje'),
         ("A veces obedecer es confiar, aunque no entiendas nada.", 'pesebre_luz')], verse_scene='sueno_nombre'),
 'maria': dict(id='v19', out='19 POV Maria.mp4', title=("POV: sos María y un ángel…", "APARECE EN TU CASA"), verse_label="Lucas 1:38", stickers=[("Lucas 1", 0, 1)],
   segs=[("Soy una joven de Nazaret. Es un día normal, estoy en casa.", 'nazaret'),
         ("Y de repente… hay un ángel frente a mí.", 'gabriel_luz'),
         ("Me dice que voy a tener un hijo. Y que va a ser llamado Hijo de Dios.", 'gabriel'),
         ("Tengo miedo. No entiendo cómo puede ser.", 'gabriel'),
         ("Pero le respondo: «He aquí la criada del Señor; hágame conforme a tu palabra».", 'gabriel_luz'),
         ("Meses después, en Belén… lo tengo en mis brazos.", 'pesebre_luz'),
         ("Dios no eligió a una reina. Eligió por gracia a una joven sencilla.", 'pesebre_luz')], verse_scene='__v'),
 'mago': dict(id='v20', out='20 POV Mago.mp4', title=("POV: sos uno de los magos que…", "SIGUIÓ LA ESTRELLA"), verse_label="Mateo 2:2", stickers=[("Mateo 2", 0, 1)],
   segs=[("Vengo de muy lejos, del oriente. Estudio las estrellas.", 'magos'),
         ("Una noche, vemos una estrella que nunca habíamos visto.", 'magos_n'),
         ("Dejamos todo y viajamos durante meses, siguiéndola.", 'magos'),
         ("En Jerusalén preguntamos: «¿Dónde está el Rey de los judíos, que ha nacido? porque su estrella hemos visto en el oriente, y venimos a adorarle».", 'magos_v'),
         ("La estrella se detiene sobre una casa en Belén.", 'magos_casa'),
         ("Y ahí está. Un niño. Y nosotros, que trajimos oro… caemos de rodillas.", 'magos_casa'),
         ("Viajamos para ver a un rey. Encontramos a Dios hecho hombre.", 'magos_casa')], verse_scene='magos_v'),
 'pan': dict(id='v21', out='21 Casa del pan.mp4', title=("Jesús nació en un pueblo que se llama…", "CASA DEL PAN"), verse_label="Juan 6:35", stickers=[("¿sabías?", 0, 1)],
   segs=[("¿Sabías que Jesús nació en un pueblo que se llama… casa del pan?", 'noche_belen'),
         ("Belén, en hebreo, significa exactamente eso: casa del pan.", 'belen'),
         ("Y cuando nació, lo acostaron en un pesebre… el lugar donde comen los animales.", 'pesebre'),
         ("No es casualidad.", 'pesebre_luz'),
         ("Años después, Jesús dijo: «Yo soy el pan de vida: el que a mí viene, nunca tendrá hambre».", 'pverso'),
         ("Dios puso el Pan de vida en un comedero… para que cualquiera pudiera acercarse.", 'pesebre_luz')], verse_scene='__v'),
}

def loaf(c, x, y, s=1.0):
    c.set_source_rgb(0.80, 0.55, 0.25); c.save(); c.translate(x, y); c.scale(1.6 * s, 0.9 * s); c.arc(0, 0, 40, 3.14, 6.283); c.restore(); c.fill()
    c.set_source_rgba(0.55, 0.33, 0.12, 0.8); c.set_line_width(4)
    for k in (-1, 0, 1): c.move_to(x + k * 22 * s - 8 * s, y - 28 * s); c.line_to(x + k * 22 * s + 8 * s, y - 12 * s); c.stroke()
def p_belen(c, lt, d, t):
    V.S_belen(c, lt, d, t)
    k = ramp(lt, 0.4, 0.4)
    for i, x in enumerate((790, 960, 1130)):
        if k > 0: c.save(); c.translate(0, (1 - k) * 40); loaf(c, x, 770, 1.7); c.restore()
    tag(c, "BELÉN = CASA DEL PAN", CX, 520, ramp(lt, 1.0, 0.4), 44)
def p_verso(c, lt, d, t):
    V.S_pesebre_luz(c, lt, d, t); tag(c, "«YO SOY EL PAN DE VIDA»", CX, 520, ramp(lt, 0.8, 0.4), 40)

MAG = [(0.55, 0.2, 0.3), (0.2, 0.3, 0.55), (0.3, 0.5, 0.35)]
def m_viaje(c, lt, d, t, k=1.0):
    sky(c, 'night', t); V.big_star(c, t, 1180, 520, k); hills(c, (0.10, 0.08, 0.14), GY - 30, 70, 1.2, lt * 0.1); land(c, 'night')
    for i in range(3):
        x = 720 + i * 190 + lt * 12
        person(c, x - 8, GY - 120, 0.62, robe=MAG[i], face=1, crown_alpha=1.0, t=t)
        camel(c, x, GY + 20, 0.75, t + i)
def m_noche(c, lt, d, t): m_viaje(c, lt, d, t, ramp(lt, 0.3, 1.2))
def m_casa(c, lt, d, t):
    sky(c, 'night', t); V.wall_room(c, t=t)
    V.maria(c, 720, face=1, kneel=0.5); V.baby(c, 800, GY - 70, 0.9, 0.6)
    for i, x in enumerate([1000, 1130, 1260]):
        person(c, x, GY + 30, 0.9, robe=MAG[i], face=-1, kneel=ramp(lt, 0.3 + i * 0.3, 0.5), head_down=0.5)
    for i, (x, col) in enumerate([(880, (0.95, 0.80, 0.25)), (920, (0.85, 0.85, 0.80)), (960, (0.55, 0.35, 0.20))]):
        c.set_source_rgba(*col, ramp(lt, d * 0.4, 0.4)); c.rectangle(x - 15, GY - 10, 30, 26); c.fill()
SCX = dict(magos=m_viaje, magos_n=m_noche, magos_v=m_viaje, magos_casa=m_casa)
def cfg(k):
    v = VIDS[k]
    return dict(id=v['id'], out=v['out'], audio=v['id'] + '.wav', title=v['title'], stickers=v['stickers'], verse_label=v['verse_label'],
                segs=v['segs'], scenes=(SCX if k == 'mago' else dict(belen=p_belen, pverso=p_verso) if k == 'pan' else {}), verse_scene=v['verse_scene'],
                tl=f"/home/claude/jose/{v['id']}_t.json", cta_audio='/home/claude/navidad/cta.wav')
if __name__ == '__main__':
    k, m = sys.argv[1], sys.argv[2]; C = cfg(k)
    if m == 'voz':
        from cruz import tts
        tts(' '.join(t.replace('«', '').replace('»', '') for t, _ in C['segs']), f"/home/claude/jose/{C['id']}_cruz.wav")
    elif m == 'prep':
        import prep_short as P
        P.prep(f"/home/claude/jose/{C['id']}_cruz.wav", C['segs'], C['tl'], f"/home/claude/jose/{C['id']}.wav", SP=1.04, PAUSE=0.30)
    elif m == 'test':
        T = json.load(open(C['tl'])); test(C, [0.0] + [round((s['s'] + s['e']) / 2 + 0.3, 2) for s in T['segs']])
    else: render(C)
