# 全体の 英語字幕: make.py <n4k> <自己紹介.srt> <out.srt>
import sys,json,re
W,I,O=sys.argv[1:4]
P=[("o15",253.7),("o16",592.86),("o19",831.14),("o18",1215.38),("o11",1645.58)];SRC=1774.5
T=[json.load(open(f"{W}/{o}/tl.json"))["tl"] for o,_ in P]
def at(k,c,t,end):
    o=P[k][1];L=[q for q in T[k] if int(q[0])==c]
    for q in L:
        if q[1]-1e-3<=t<=q[2]+1e-3:
            if q[2]-q[1]<.05 and q[4]-q[3]>.3: return o+q[3]
            return o+q[3]+(t-q[1])*(q[4]-q[3])/max(q[2]-q[1],1e-6)
    if end: return max([o+q[4] for q in L if q[2]<t and (q[2]-q[1]>.05 or q[4]-q[3]<.3)],default=None) if any(q[1]>t for q in L) or t-max(q[2] for q in L)<1 else sys.exit(f"? {c} {t}")
    return min(o+q[3] for q in L if q[1]>t)
C=[];k=0
for l in open("en.txt"):
    l=l.rstrip("\n")
    m=re.match(r"#(\d)$",l)
    if m: k=int(m[1]);continue
    if l.startswith("#") or not l: continue
    h,x=l.split("|",1);c,a,b=h.split();a,b=float(a),float(b)
    if c[0]=="@": o=SRC if c[1]=="S" else P[int(c[1])][1];s,e=o+a,o+b
    else: s,e=at(k,int(c),a,0),at(k,int(c),b,1)
    C.append([s,e,x.replace(" / ","\n"),l])
C.sort(key=lambda q:q[0])
f=lambda t:"%02d:%02d:%02d,%03d"%(t//3600,t//60%60,t%60,min(999,round(t%1*1000)))
bad=0
for i,q in enumerate(C):
    n=C[i+1][0] if i+1<len(C) else 1781
    if q[1]>n+.02: print("重なり",round(q[1]-n,2),q[3][:70])
    q[1]=min(q[1],n-.04)
    need=max(1.2,len(q[2])/17);q[1]=max(q[1],min(q[0]+need,n-.04,))
    d=q[1]-q[0];r=len(q[2])/d;w=max(map(len,q[2].split("\n")))
    if r>20.5 or w>58 or d<.9 or q[2].count("\n")>1: bad+=1;print("見直し",round(r,1),w,round(d,1),q[3][:110])
S=open(I,encoding="utf8").read().strip().split("\n\n");n=len(S)
S+=[f"{n+i+1}\n{f(q[0])} --> {f(q[1])}\n{q[2]}" for i,q in enumerate(C)]
open(O,"w",encoding="utf8").write("\n\n".join(S)+"\n")
G=max((b[0]-a[1],a[1],a[3][:40]) for a,b in zip(C,C[1:]));print(len(S),"枚 見直し",bad,"最後",f(C[-1][1]))
for a,b in zip(C,C[1:]):
    if b[0]-a[1]>3.5: print("間",round(b[0]-a[1],1),f(a[1]),a[3][:30],"→",b[3][:20])
