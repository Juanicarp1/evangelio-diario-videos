import json, subprocess
C = json.load(open('script.json'))
out = []
for ci, (title, segs) in enumerate(C):
    n = ci + 1
    dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'a{n}.mp3']))
    sil = [tuple(map(float, l.split())) for l in open(f'sil{n}.txt') if l.strip()]
    start = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
    end = sil[-1][0] if sil and sil[-1][1] > dur - 0.05 else dur
    inner = [s for s in sil if s[0] > start + 0.1 and s[1] < end - 0.1]
    lens = [len(s) for s, _ in segs]; tot = sum(lens)
    P = 0.75  # assumed pause length
    speech = (end - start) - P * (len(segs) - 1)
    exp = []; acc = 0
    for i in range(len(segs) - 1):
        acc += lens[i]; exp.append(start + speech * acc / tot + P * i + P / 2)
    # DP: assign boundaries to silences monotonically
    m = len(inner); B = len(exp); NEG = -1e9
    score = lambda b, j: -abs(exp[b] - (inner[j][0] + inner[j][1]) / 2) / 1.5 + 2.5 * (inner[j][1] - inner[j][0])
    dp = [[NEG] * m for _ in range(B)]; bp = [[-1] * m for _ in range(B)]
    for j in range(m): dp[0][j] = score(0, j)
    for b in range(1, B):
        best, bj = NEG, -1
        for j in range(m):
            if j > 0 and dp[b-1][j-1] > best: best, bj = dp[b-1][j-1], j-1
            if best > NEG: dp[b][j] = best + score(b, j); bp[b][j] = bj
    j = max(range(m), key=lambda j: dp[B-1][j]); pick = [0] * B
    for b in range(B - 1, -1, -1): pick[b] = j; j = bp[b][j]
    times = []; s0 = start
    for b in range(B):
        si = inner[pick[b]]; times.append((s0, si[0])); s0 = si[1]
    times.append((s0, end))
    print(f'--- cap {n} dur {dur:.1f}')
    for (a, b), (txt, sc) in zip(times, segs):
        print(f'{a:6.2f} {b:6.2f}  {len(txt)/(b-a):5.1f} c/s  {sc:16s} {txt[:50]}')
    # internal silences per segment for word timing
    segs_out = []
    for (a, b), (txt, sc) in zip(times, segs):
        parts = [x for x in inner if x[0] > a + 0.05 and x[1] < b - 0.05]
        segs_out.append(dict(s=round(a, 2), e=round(b, 2), text=txt, scene=sc, gaps=parts))
    out.append(dict(title=title, audio=f'/home/claude/jose/a{n}.mp3', dur=dur, segs=segs_out))
json.dump(out, open('timeline.json', 'w'), ensure_ascii=False, indent=1)
