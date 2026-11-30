import json
G='/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/garbha/work/'
C=json.load(open(G+'cut.json')); keep=C['keep_mic']; FPS=C['fps']; fr=C['frames']
SPEED=C.get('speed',1.0); frn=C.get('frames_new',fr); TRIM=C.get('trim_head',[0.0]*len(fr))
_So=[]; _Sn=[]; _a=0; _b=0
for _x,_y in zip(fr,frn): _So.append(_a/FPS); _Sn.append(_b/FPS); _a+=_x; _b+=_y
def o2n(t):
    i=max(k for k in range(len(_So)) if _So[k]<=t+1e-9)
    return min(_Sn[i]+max(0.0,t-_So[i]-TRIM[i])/SPEED, _Sn[i]+frn[i]/FPS)
def n2o(t):
    i=max(k for k in range(len(_Sn)) if _Sn[k]<=t+1e-9)
    return min(_So[i]+TRIM[i]+(t-_Sn[i])*SPEED, _So[i]+fr[i]/FPS)
def cuts_new():
    out,acc=[],0
    for n in frn[:-1]: acc+=n/FPS; out.append(round(acc,4))
    return out
def m2o(m):
    acc=0
    for (a,b),n in zip(keep,fr):
        if a<=m<=b: return acc+(m-a)
        if m<a: return acc
        acc+=n/FPS
    return acc
def cuts():
    out,acc=[],0
    for n in fr[:-1]: acc+=n/FPS; out.append(round(acc,4))
    return out
if __name__=='__main__':
    for s in json.load(open(G+'mic_words.json')):
        print('%6.2f-%6.2f | '%(m2o(max(s['words'][0][0],1.0)),m2o(s['end']))+' '.join('%s@%.2f'%(w[2].strip(),m2o(w[0])) for w in s['words']))
    print('cuts', [round(c,2) for c in cuts()])
