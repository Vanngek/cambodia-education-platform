# ショート: short.py <n4k> <作業フォルダ> <出す.mp4>
import sys,json,re,subprocess,cv2,numpy as np
from PIL import Image,ImageSequence
W,O,OUT=sys.argv[1:4];SR=48000;F=25;cv2.setNumThreads(2)
# 出番: (元の時間 始め, 終わり, 後の間)
S=[(8.2,9.66,.1),(34.95,36.45,.75),(9.8,21.4,.12),(21.5,43.9,.25),(98.99,104.39,.5)]
CAP=[]
tl=json.load(open(W+"/o11/tl.json"))["tl"]
def m(t):
    for q in tl:
        if q[1]-.01<=t<=q[2]+.01:return q[3]+(t-q[1])*(q[4]-q[3])/(q[2]-q[1])
    return min(q[3] for q in tl if q[1]>t)
import wave
w=wave.open(W+"/o11/voice.wav");V=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
A=[];T0=[];t=0
for a,b,g in S:
    x=V[int(a*SR):int(b*SR)].copy();n=int(.012*SR);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);T0.append(t);A+=[x,np.zeros(int(g*SR),np.float32)];t+=b-a+g
A=np.concatenate(A);N=int(t*F)
CAP.append([0,T0[2]-.05,"Furi sou? Furu sou?\nWhat is the difference?"])
for l in open(sys.argv[4]):
    h,_,x=l.rstrip("\n").partition("|")
    if not h.startswith("12 "):continue
    _,a,b=h.split();a,b=m(float(a)),m(float(b))
    for (s,e,g),o in list(zip(S,T0))[2:]:
        if s-.3<=a<e:CAP.append([o+a-s,min(o+b-s,o+e-s),(x if CAP and CAP[-1][2][-1] not in ".?!," else x[0].upper()+x[1:]).replace(" / ","\n")])
if len(sys.argv)>5:json.dump([c[2] for c in CAP],open(O+"/caps.json","w"));print(len(CAP),"長さ",round(t,1),T0);sys.exit()
im=lambda n:np.array(Image.open(f"{O}/{n}.png").convert("RGBA")).astype(np.float32)
L={n:im(n) for n in("bg","title","A","B","cta","q")};CP=[im(f"cap{i}") for i in range(len(CAP))]
def gif(n):return [np.array(f.convert("RGB").resize((404,321),Image.LANCZOS)) for f in ImageSequence.Iterator(Image.open(f"{W}/x/ppt/media/{n}.gif"))]
G={"A":(gif("image15"),76),"B":(gif("image10"),600)}
def put(c,l,a=1.,s=1.,cy=585,cx=540):
    if s!=1:
        M=cv2.getRotationMatrix2D((cx,cy),0,s);l=cv2.warpAffine(l,M,(1080,1920))
    y=np.flatnonzero(l[...,3].any(1))
    if not len(y):return
    y0,y1=y[0],y[-1]+1;k=l[y0:y1,:,3:]/255*a;c[y0:y1]=c[y0:y1]*(1-k)+l[y0:y1,:,:3]*k
pop=lambda d:1 if d>.3 else (.5+.62*np.sin(min(d/.3,1)*np.pi*.62)/np.sin(np.pi*.62)*.806 if d>0 else 0)
def pp(d):
    if d>=.28:return 1.
    u=max(d,0)/.28;return 1+2.2*(u-1)**3+1.2*(u-1)**2 if u>0 else .01
def full(k):
    l=L[k].copy();return l
# 音
tt=np.arange(int(.35*SR))/SR;def_=lambda f,g:(np.sin(2*np.pi*(f*tt+700*tt*tt))*np.exp(-tt*16)*g).astype(np.float32)
hook=T0[1]+1.5
for a,f,g in((0,520,.16),(.3,620,.16),(hook+.05,820,.2),(T0[2],520,.08),(T0[3]+1.7,620,.08),(T0[4],700,.14)):
    i=int(a*SR);y=def_(f,g)[:len(A)-i];A[i:i+len(y)]+=y
A.tofile(O+"/a.f32")
B0=L["bg"][...,:3];cta=T0[4]
def fr(t):
    for (s,e,g),o in zip(S,T0):
        if t<o+e-s+g:return s+min(t-o,e-s-.03)
    return S[-1][1]-.03
def draw(k):
    t=k/F;c=B0.copy()
    f=cv2.imread(f"{O}/face/{int(fr(t)*F):05d}.jpg")[...,::-1];c[1030:1920]=cv2.resize(f,(1080,890),interpolation=cv2.INTER_LANCZOS4);c[1024:1030]=255
    if t>=cta:put(c,L["cta"],1,pp(t-cta),600)
    else:
        put(c,L["title"],1,pp(t+.16),180)
        act="A" if t<T0[1] else "B" if t<hook else None if t<T0[2] else "A" if t<T0[3]+.9 else "B"
        for n,x in(("A",290),("B",814)):
            d=t+.12 if n=="A" else t-.3
            if d<=0:continue
            l=full(n);g,gx=G[n];q=g[int(t*12.5)%len(g)];l[470:791,gx:gx+404]=np.dstack([q,np.full(q.shape[:2],255)])
            on=act in(n,None);s=pp(d)*(1.03 if act==n else 1.);put(c,l,1 if on or t<T0[2] else .5,s,585,x)
        if hook<=t<T0[2]:put(c,L["q"],1,pp(t-hook)*(1+.04*np.sin(t*18)),590)
    for (a,b,_),l in zip(CAP,CP):
        if a<=t<b and a<cta:put(c,l)
    return c.clip(0,255).astype(np.uint8)
def part(q):
    i,a,b=q;p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 25 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -threads 1 -preset veryfast -crf 19 -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {O}/part{i}.mp4".split(),stdin=subprocess.PIPE)
    for k in range(a,b):p.stdin.write(draw(k).tobytes())
    p.stdin.close();p.wait()
import os
if os.environ.get("FR"):
    for x in os.environ["FR"].split():Image.fromarray(draw(int(float(x)*F))).resize((360,640)).save(f"{O}/f{x}.jpg")
    sys.exit()
from multiprocessing import Pool
with Pool(4) as P:P.map(part,[(i,N*i//4,N*(i+1)//4) for i in range(4)],1)
open(O+"/parts.txt","w").write("".join(f"file 'part{i}.mp4'\n" for i in range(4)))
subprocess.run(f"ffmpeg -v error -y -f concat -safe 0 -i {O}/parts.txt -f f32le -ar 48000 -ac 1 -i {O}/a.f32 -af loudnorm=I=-15:TP=-1.5:LRA=11 -ar 48000 -c:v copy -c:a aac -b:a 160k -movflags +faststart -shortest {OUT}".split(),check=True)
print("できた",round(N/F,1))
