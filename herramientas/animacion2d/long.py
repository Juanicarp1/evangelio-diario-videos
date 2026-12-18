import sys, json, numpy as np
sys.path.insert(0, '/home/claude/evangelio-diario-videos/herramientas')
import render as R
from PIL import ImageFont
FD = '/usr/share/fonts/opentype/ebgaramond/'
def myfont(path, size, wght):
    f = ImageFont.truetype('/home/claude/w2/EBG-' + ('italic' if path == 'ital' else 'normal') + '.ttf', size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f
R.font = myfont; R.SERIF = 'reg'; R.ITAL = 'ital'
S, I = 'reg', 'ital'
W, G = R.WHITE, R.GOLD

def big(t): return R.card([(t, S, 70, 650, W, 0)], 600)
def refcard(ref): return R.card([(ref.upper(), S, 120, 700, G, 10), ("Reina-Valera 1909", I, 40, 400, (225, 205, 170), 0)], 700)
def versecard(ref, txt): return R.card([(ref.upper(), S, 60, 700, G, 4), ("Reina-Valera 1909", I, 30, 400, (225, 205, 170), 36), (txt, S, 58, 500, W, 0)], 560)
def cover(lines):
    blocks = []
    for i, (t, size, col) in enumerate(lines):
        blocks.append((t, S, size, 700, tuple(col), 14))
    return R.card(blocks, 640)

def make_long(cfg):
    o = 1.4  # cover first
    segs = [(0.0, o - 0.05, cover(cfg['cover']))]
    for s, e, t in cfg['story']: segs.append((o + s, o + e, big(t)))
    rs, re_ = cfg['ref_t']; segs.append((o + rs, o + re_, refcard(cfg['ref'])))
    vs = cfg['verse_t']; segs.append((o + vs, o + cfg['narr_dur'] + 0.4, versecard(cfg['ref'], cfg['verse'])))
    cta_start = o + cfg['narr_dur'] + 0.9
    segs.append((cta_start + 0.2, 99, R.cta_card()))
    dur = cta_start + 4.8
    night_end = o + cfg['dawn_from']
    dawn = lambda t: float(np.clip((t - night_end) / 12.0, 0, 1)) ** 0.9 if t > 1.2 else 0.55
    R.render(cfg['out'], segs, dur, dawn, [(cfg['narr'], o), ('/home/claude/w2/cta.mp3', cta_start + 0.3)])

def make_cover_clip(lines, out, dur=1.3):
    cd = cover(lines)
    R.render(out, [(0.0, 99, cd)], dur, lambda t: 0.55, [('/home/claude/w2/silence.wav', 0)])

if __name__ == '__main__':
    mode = sys.argv[1]
    cfgs = json.load(open(sys.argv[2]))
    for c in cfgs:
        if mode == 'long': make_long(c)
        else: make_cover_clip(c['cover'], c['out'])
        print('ok', c['out'])
