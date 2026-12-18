import json, subprocess, sys
def prep(A, segs, out_json, fast_mp3, SP=1.08, PAUSE=0.38):
    sil_txt = subprocess.run(['ffmpeg','-i',A,'-af','silencedetect=n=-38dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
    import re
    st=[float(x) for x in re.findall(r'silence_start: ([0-9.]+)',sil_txt)]; en=[float(x) for x in re.findall(r'silence_end: ([0-9.]+)',sil_txt)]
    sil=list(zip(st,en))
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',A]))
    start=sil[0][1] if sil and sil[0][0]<0.05 else 0.0
    end=sil[-1][0] if sil and sil[-1][1]>dur-0.05 else dur
    inner=[s for s in sil if s[0]>start+0.1 and s[1]<end-0.1]
    lens=[len(s) for s,_ in segs]; tot=sum(lens); P=0.75; speech=(end-start)-P*(len(segs)-1)
    exp=[];acc=0
    for i in range(len(segs)-1): acc+=lens[i]; exp.append(start+speech*acc/tot+P*i+P/2)
    m=len(inner);B=len(exp);NEG=-1e9
    sc=lambda b,j:-abs(exp[b]-(inner[j][0]+inner[j][1])/2)/1.5+2.5*(inner[j][1]-inner[j][0])
    dp=[[NEG]*m for _ in range(B)];bp=[[-1]*m for _ in range(B)]
    for j in range(m): dp[0][j]=sc(0,j)
    for b in range(1,B):
        best,bj=NEG,-1
        for j in range(m):
            if j>0 and dp[b-1][j-1]>best: best,bj=dp[b-1][j-1],j-1
            if best>NEG: dp[b][j]=best+sc(b,j); bp[b][j]=bj
    j=max(range(m),key=lambda j:dp[B-1][j]);pick=[0]*B
    for b in range(B-1,-1,-1): pick[b]=j; j=bp[b][j]
    times=[];s0=start
    for b in range(B): si=inner[pick[b]]; times.append((s0,si[0])); s0=si[1]
    times.append((s0,end))
    S=[]
    for (a,b),(txt,scn) in zip(times,segs):
        print(f'{a:6.2f} {b:6.2f} {len(txt)/(b-a):5.1f} {txt[:40]}')
        S.append(dict(s=a,e=b,text=txt,scene=scn,gaps=[x for x in inner if x[0]>a+0.05 and x[1]<b-0.05]))
    parts=[]; newt=0.0; out=[]
    for i,s in enumerate(S):
        a=max(0,s['s']-0.05); b=min(dur,s['e']+0.12); parts.append((a,b)); off=newt-a
        out.append(dict(s=(s['s']+off)/SP,e=(s['e']+off)/SP,text=s['text'],scene=s['scene'],gaps=[[(g0+off)/SP,(g1+off)/SP] for g0,g1 in s['gaps']]))
        newt+=(b-a)+(PAUSE*SP if i<len(S)-1 else 0)
    n=len(parts); fl=[f"[0:a]aresample=44100,aformat=channel_layouts=mono,atrim={a}:{b},asetpts=PTS-STARTPTS[s{i}]" for i,(a,b) in enumerate(parts)]
    fl.append(f"anullsrc=r=44100:cl=mono,atrim=0:{PAUSE*SP}[z]"); fl.append(f"[z]asplit={n-1}"+''.join(f'[z{i}]' for i in range(n-1)))
    fl.append(''.join(f'[s{i}]'+(f'[z{i}]' if i<n-1 else '') for i in range(n))+"concat=n=%d:v=0:a=1,atempo=%s[out]"%(2*n-1,SP))
    subprocess.run(['ffmpeg','-v','error','-y','-i',A,'-filter_complex',';'.join(fl),'-map','[out]',fast_mp3],check=True)
    d2=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',fast_mp3]))
    json.dump(dict(title='short',audio=fast_mp3,dur=d2,segs=out),open(out_json,'w'),ensure_ascii=False)
    print('dur',dur,'->',d2); print(','.join(str(round((s['s']+s['e'])/2+0.3,2)) for s in out))
