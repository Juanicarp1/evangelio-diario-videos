import sys, time, os
sys.path.insert(0, '/home/claude/jose'); sys.path.insert(0, '/home/claude/navidad')
from cruz import tts
from guion import P, CTA
from guion import GROUPS
jobs = [('p'+''.join(map(str,g))+'.wav', ' '.join(s for i in g for s, _ in P[i])) for g in GROUPS] + [('cta.wav', CTA)]
for f, txt in jobs:
    if os.path.exists(f): continue
    for k in range(3):
        try: tts(txt, f); break
        except SystemExit as e:
            if 'per day' in str(e) or 'PerDay' in str(e): print('LIMITE DIARIO'); sys.exit(2)
            time.sleep(40)
    time.sleep(22)
print('listo', sorted(x for x in os.listdir('.') if x.endswith('.wav')))
