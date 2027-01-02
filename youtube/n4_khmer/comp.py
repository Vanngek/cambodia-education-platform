# comp.py <lesson.json> <out> <stage画像フォルダ> <pptxのmedia> <出力mp4 | shots:秒,秒…> : スライド＋顔＋音
# cues: [元のビデオ名, 元の秒, スライド, クリック番号(-1=はじめ)]
import sys,json,os,glob,subprocess,cv2,numpy as np
from multiprocessing import Pool
from PIL import Image
C,O,ST,MD,OUT=json.load(open(sys.argv[1])),*sys.argv[2:6];O=os.path.abspath(O);J=json.load(open(O+"/tl.json"));IDX=json.load(open(ST+"/s.pptx.json"));META=json.load(open(ST+"/st.json"));cv2.setNumThreads(1)
NP=len(str(len(IDX)));FP=25;PX,PY,PW,PH=1526,414,368,640      # 右の顔のわく
def t2(p,t):
    L=[s for s in J["tl"] if s[0]==p]
    for _,a,b,A,B in L:
        if t<=b:return A+max(0,t-a)*(B-A)/max(b-a,1e-6)
    return L[-1][4]
def tpad(p,t):                                               # クイズの5秒の間の、はじまり
    return min((s for s in J["tl"] if s[0]==p and s[2]-s[1]<.03 and s[4]-s[3]>3),key=lambda s:abs(s[2]-t))[3]
EV=[]                                                        # [時間, 状態の番号, 新しい部品]
for c in C["cues"]:
    p,t,n,ck=c[:4];T=t2(p,t);only=c[4] if len(c)>4 else None
    for i,(sn,k,d,ch) in enumerate(IDX):
        if sn==n and k==ck and only in(None,d):EV.append([T+(0 if only is not None else d/1000),i,[x[0] for x in ch if x[1]=="entr"],ck<0])
for p,t,n in C.get("count",[]):                                 # 5秒のカウント
    for i,(sn,k,d,ch) in enumerate(IDX):
        if sn==n and k==1 and d>0:EV.append([tpad(p,t)+(d-200)/1000,i,[x[0] for x in ch if x[1]=="entr"],False])
for p,t,at,n,ck in C.get("at",[]):                              # まっている間に出すページ・部品 [ビデオ, 間の前の秒, 間の中の秒, スライド, クリック]
    for i,(sn,k,d,ch) in enumerate(IDX):
        if sn==n and k==ck:EV.append([tpad(p,t)+at+d/1000,i,[x[0] for x in ch if x[1]=="entr"],ck<0])
EV.sort(key=lambda e:e[0]);EV[0][0]=-1
IM={}
def page(i):
    if i not in IM:
        if len(IM)>6:IM.pop(next(iter(IM)))
        IM[i]=cv2.resize(cv2.imread(f"{ST}/q-{i+1:0{NP}d}.png"),(1920,1080))
    return IM[i]
GF={}
WIDE={1,2,33,34,35}                                          # 右のわくがないページ：スライドを小さくして、右に大きい顔
def gif(n,nm):
    q=C["gif"][str(n)];n=q if isinstance(q,str) else q[nm]
    if n not in GF:
        g=Image.open(f"{MD}/{n}");fs=[];du=[]
        for k in range(g.n_frames):g.seek(k);fs.append(cv2.cvtColor(np.array(g.convert("RGBA")),cv2.COLOR_RGBA2BGRA));du.append(g.info.get("duration",80)/1000)
        GF[n]=(fs,np.cumsum(du))
    return GF[n]
def box(n,ids):
    s=[META[str(n)]["sh"][str(k)] for k in ids if str(k) in META[str(n)]["sh"]]
    x0=min(a[1] for a in s)-14;y0=min(a[2] for a in s)-14;x1=max(a[1]+a[3] for a in s)+14;y1=max(a[2]+a[4] for a in s)+14
    return max(0,int(x0)),max(0,int(y0)),min(1920,int(x1)),min(1080,int(y1))
CX=json.load(open(O+"/cx.json")) if os.path.exists(O+"/cx.json") else None
def shift(t,fw,W):                                           # 顔の中心を、わくの54%の所に
    if not CX:return max(0,(fw-W)//2)
    q=min(len(CX)-1,t*5);a=int(q);c=CX[a]+(CX[min(a+1,len(CX)-1)]-CX[a])*(q-a);return int(round(min(max(0,c*fw/504-C.get("cx",.54)*W),fw-W)))
ease=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
RM=np.zeros((PH*2,PW*2),np.uint8);r=52
cv2.rectangle(RM,(r,0),(PW*2-r,PH*2),255,-1);cv2.rectangle(RM,(0,r),(PW*2,PH*2-r),255,-1)
for a,b in((r,r),(PW*2-r,r),(r,PH*2-r),(PW*2-r,PH*2-r)):cv2.circle(RM,(a,b),r,255,-1)
RM=cv2.resize(RM,(PW,PH),interpolation=cv2.INTER_AREA)[...,None].astype(np.float32)/255
def slide(t,face):
    k=max(i for i,e in enumerate(EV) if e[0]<=t);T,i,ids,new=EV[k];im=page(i).copy();n=IDX[i][0];u=(t-T)/.4
    sh=META[str(n)]["sh"]
    for q in sh:                                             # 動く絵（1ページに2つでもよい）
        if not sh[q][0].startswith("動く絵"):continue
        vis=[e for e in EV[:k+1] if IDX[e[1]][0]==n and int(q) in e[2]]
        if not vis or new:continue
        fs,cu=gif(n,sh[q][0]);tt=(t-vis[-1][0])%cu[-1];g=fs[min(len(fs)-1,int(np.searchsorted(cu,tt,"right")))]
        x,y,w,h=(int(round(v)) for v in sh[q][1:5]);g=cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32);a=(g[...,3:]/255);im[y:y+h,x:x+w]=(im[y:y+h,x:x+w]*(1-a)+g[...,:3]*a).astype(np.uint8)
    # 顔：考える5秒は、ひよこにする
    if face is not None and n not in WIDE:
        q=max([1-ease((min(abs(t-a),abs(t-b)) if not a<=t<=b else 0)/.25) for a,b in HIDE] or [0])
        if q<1:
            f=cv2.resize(face,(PW,int(round(face.shape[0]*PW/face.shape[1]))),interpolation=cv2.INTER_AREA) if face.shape[1]*PH<face.shape[0]*PW else cv2.resize(face,(int(round(face.shape[1]*PH/face.shape[0])),PH),interpolation=cv2.INTER_AREA)
            x=shift(t,f.shape[1],PW);y=0;m=RM*(1-q);R_=im[PY:PY+PH,PX:PX+PW];im[PY:PY+PH,PX:PX+PW]=(R_*(1-m)+f[y:y+PH,x:x+PW]*m).astype(np.uint8)
    return im,k,u,n,ids,new
def wide(im,face,n,t):                                       # スライド1・2：スライドを小さくして、右に大きい顔
    o=cv2.resize(im[:,:20].mean(1,keepdims=True).astype(np.uint8),(1920,1080)) if n==35 else BG.copy();s=.79;  # 最後のページは、上の帯がない
    x0,y0,x1,y1=(24,84,1896,1060) if n in(2,33,34) else (44,44,1876,1036);hd=68 if n in(2,33,34) else 0
    if hd:o[:hd]=im[:hd]                                     # 上の紫の帯は、そのままの大きさ
    g=im[y0:y1,x0:x1];w=int(g.shape[1]*s);h=int(g.shape[0]*s);g=cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA);y=hd+(1080-hd-h)//2;r=30
    k=np.zeros((h,w),np.float32);cv2.rectangle(k,(r,3),(w-r,h-4),1,-1);cv2.rectangle(k,(3,r),(w-4,h-r),1,-1);[cv2.circle(k,c,r-3,1,-1,cv2.LINE_AA) for c in((r,r),(w-1-r,r),(r,h-1-r),(w-1-r,h-1-r))];k=k[...,None];q=o[y:y+h,18:18+w];q[:]=(q*(1-k)+g*k).astype(np.uint8);w+=18
    X,Y,W,H=w+16,y+9,1920-w-40,h-18;fh=H;fw=int(round(face.shape[1]*fh/face.shape[0]));f=cv2.resize(face,(fw,fh),interpolation=cv2.INTER_CUBIC);x=shift(t,fw,W)
    m=cv2.resize(RM[...,0],(W,H));z=np.zeros((H,W),np.float32);cv2.rectangle(z,(26,0),(W-26,H),1,-1);cv2.rectangle(z,(0,26),(W,H-26),1,-1);[cv2.circle(z,c,26,1,-1,cv2.LINE_AA) for c in((26,26),(W-27,26),(26,H-27),(W-27,H-27))]
    b=6;ZZ=cv2.resize(z,(W+2*b,H+2*b))[...,None];q=o[Y-b:Y+H+b,X-b:X+W+b];q[:]=(q*(1-ZZ)+np.float32([178,45,98])*ZZ).astype(np.uint8);z=z[...,None];q=o[Y:Y+H,X:X+W];q[:]=(q*(1-z)+f[:,x:x+W]*z).astype(np.uint8);return o
def bgim():
    a=page(0);c=cv2.resize(a[:,:20].mean(1,keepdims=True).astype(np.uint8),(1920,1080));return c
BG=bgim();HIDE=[]
for n,a,b in C.get("think",[]):HIDE.append([tpad(n,a),tpad(n,a)+b])
for n,a,x,b in C.get("hide",[]):HIDE.append([tpad(n,a)+x,tpad(n,a)+b])
for n in C.get("noface",[]):                                 # 声だけを使うビデオ：顔の代わりに、ひよこ
    q=[s for s in J["tl"] if s[0]==n];HIDE.append([q[0][3],q[-1][4]])
JP=[q[3] for p,q in zip(J["tl"],J["tl"][1:]) if p[0]==q[0] and abs(q[1]-p[2])>.12]
def getface(k):
    f=cv2.imread(f"{O}/face/{k:05d}.jpg");t=k/FP
    for a in JP:
        if 0<=t-a<.16 and int(np.ceil(a*FP))>0:
            g=cv2.imread(f"{O}/face/{int(np.ceil(a*FP))-1:05d}.jpg");e=ease((t-a+.04)/.2);return f if g is None else cv2.addWeighted(f,e,g,1-e,0)
    return f
def line(n,ids):return all(META[str(n)]["sh"].get(str(q),[""])[0].startswith("線") for q in ids)
def frame(k):
    t=k/FP;face=getface(k);im,q,u,n,ids,new=slide(t,face)
    if u<1 and q:
        e=ease(u);pv=None if new else slide(EV[q][0]-.001,face)[0]
        if new:
            pv,_,_,pn,_,_=slide(EV[q][0]-.001,face)
            if pn in WIDE:pv=wide(pv,face,pn,t)
            if n in WIDE:im=wide(im,face,n,t)
            return cv2.addWeighted(im,e,pv,1-e,0)
        if ids and line(n,ids):x0,y0,x1,y1=box(n,ids);o=pv.copy();w=int((x1-x0)*e);o[y0:y1,x0:x0+w]=im[y0:y1,x0:x0+w];im=o      # 線は、左から右へ引く
        elif ids:
            x0,y0,x1,y1=box(n,ids);d=int(round((1-e)*22));o=pv.copy();h=y1-y0-d;s=im[y0:y0+h,x0:x1]
            o[y0+d:y1,x0:x1]=cv2.addWeighted(s,e,pv[y0+d:y1,x0:x1],1-e,0);im2=cv2.addWeighted(im,e,pv,1-e,0);im2[y0:y1,x0:x1]=o[y0:y1,x0:x1];im=im2
        else:im=cv2.addWeighted(im,e,pv,1-e,0)
    return wide(im,face,n,t) if n in WIDE else im
def part(a):
    i,ks=a;f=f"{O}/part{i}.mp4";q=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","25","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-threads","1",f],stdin=subprocess.PIPE)
    for k in ks:q.stdin.write(frame(k).tobytes())
    q.stdin.close();assert q.wait()==0;return f
if __name__=="__main__":
    if OUT.startswith("shots:"):
        os.makedirs(O+"/shots",exist_ok=True);[os.remove(f) for f in glob.glob(O+"/shots/*.jpg")];T=J["total"];v=OUT[6:]
        L=[float(z) for z in v.split(",")] if v else [min(e[0]+.9,T-.1) for e in EV if e[0]>=0]
        for z in L:cv2.imwrite(f"{O}/shots/{int(z*100):06d}.jpg",cv2.resize(frame(int(z*25)),(960,540),interpolation=cv2.INTER_AREA))
        sys.exit()
    N=int(J["total"]*25);N=N if C.get("noface") else min(N,len(glob.glob(O+"/face/*.jpg")))
    with Pool(4) as P:fs=P.map(part,[(i,range(N*i//4,N*(i+1)//4)) for i in range(4)],1)
    open(O+"/parts.txt","w").write("\n".join(f"file '{f}'" for f in fs));SR=48000;L=int(N/25*SR);x=np.zeros(L+SR,np.float32);t=np.arange(int(.16*SR))/SR
    pop=(np.sin(2*np.pi*(520*t+900*t*t))*np.exp(-t*34)*.05).astype(np.float32);tt=np.arange(int(.12*SR))/SR;tick=(np.sin(2*np.pi*1150*tt)*np.exp(-tt*45)*.09).astype(np.float32);dt=np.arange(int(.7*SR))/SR
    ding=((np.sin(2*np.pi*988*dt)*(dt<.14)+np.sin(2*np.pi*1319*dt)*(dt>=.14))*np.exp(-np.where(dt<.14,dt,dt-.14)*7)*.10).astype(np.float32)
    f_=lambda a,b_,d,k:(lambda u:np.sin(2*np.pi*np.cumsum(a+(b_-a)*(1-np.exp(-u*40)))/SR)*np.exp(-u*k))(np.arange(int(d*SR))/SR)   # ポコーン
    poko=np.zeros(int(.75*SR),np.float32);v=f_(330,520,.12,30);poko[:len(v)]+=.16*v;v=f_(560,880,.6,7);j=int(.11*SR);poko[j:j+len(v)]+=.15*v
    for T,i,ids,new in EV:
        if T<0 or new or not ids or line(IDX[i][0],ids):continue
        nm=[META[str(IDX[i][0])]["sh"][str(q)][0] for q in ids if str(q) in META[str(IDX[i][0])]["sh"]];s=poko if any(a.startswith("お知らせ") for a in nm) else ding if any(a.startswith("正解") for a in nm) else tick if any(a.startswith("カウント") or a=="時間です" for a in nm) else pop
        if nm and all(a.startswith("うすくする") or "問題" in a for a in nm):continue
        j=int(T*SR);x[j:j+len(s)]+=s[:max(0,len(x)-j)]
    x[:L].tofile(O+"/pop.f32")
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",O+"/parts.txt","-i",O+"/voice.wav","-f","f32le","-ar","48000","-ac","1","-i",O+"/pop.f32","-filter_complex","[1:a]equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=160:makeup=3[v];[v][2:a]amix=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=8,aresample=48000[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest",OUT],check=True);print("できた",N/25)
