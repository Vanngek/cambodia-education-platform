# 人と絵を重ねる。 comp.py <作業フォルダ> <出力mp4 | shots> … 音は voice.wav + 小さいポン音
import sys,json,cv2,numpy as np,subprocess,os,glob
from multiprocessing import Pool
S,OUT=sys.argv[1:3];J=json.load(open(S+"/tl.json"));V={int(k):v for k,v in json.load(open(S+"/view.json")).items()};cv2.setNumThreads(1)
CFG=json.load(open(sys.argv[3]));FACE=CFG["face"];PICS=json.load(open(S+"/pics.json"));IMG={};CIR=(190,1690,850)
def frame(k):
    p=next((q[0] for q in J["tl"] if k/25<q[4]),J["tl"][-1][0]);im=cv2.imread(f"{S}/person/{k:05d}.jpg");H,W=im.shape[:2];v=V[k];fx=FACE[str(p)]
    z1=1080/H;z0=max(1920/W,z1);z=z0+(z1-z0)*v;x0=-(W*z0-1920)/2;x1=1560-fx*z1;x1=max(1920-W*z1,x1);x=x0+(x1-x0)*v;y=0 if H*z<=1081 else -min(H*z-1080,(H*z-1080)*.1)
    o=cv2.warpAffine(im,np.float32([[z,0,x],[0,z,y]]),(1920,1080),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if v==1:o[:,:1200]=cv2.imread(f"{S}/gfx/{k:05d}.jpg")
    else:
        g=cv2.imread(f"{S}/gfx/{k:05d}.png",-1).astype(np.float32);a=g[...,3:]/255;o=(o*(1-a)+g[...,:3]*a).astype(np.uint8)
    for (A,Z),f in zip(PICS,CFG.get("pics",[])):
        t=k/25;a=min(1,max(0,(t-A+.15)/.3),max(0,(Z+.1-t)/.3))
        if a<=0:continue
        if f not in IMG:IMG[f]=cv2.imread(f"{S}/raw/{f}")
        g=IMG[f];h,w=g.shape[:2];q=max(1920/w,1080/h)*(1+.05*(t-A)/(Z-A));g=cv2.warpAffine(g,np.float32([[q,0,960-w*q/2],[0,q,540-h*q/2]]),(1920,1080),flags=cv2.INTER_AREA if q<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        # 右下の丸に話している人
        r,cx,cy=CIR;e=min(1,max(0,(t-A-.15)/.45));e=e*e*(3-2*e);rr=r*(.6+.4*e);fz=2*r/(H*.80);pp=cv2.warpAffine(im,np.float32([[fz,0,cx-fx*fz],[0,fz,cy-r+4]]),(1920,1080),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
        yy,xx=np.ogrid[:1080,:1920];d=np.sqrt((xx-cx)**2+(yy-cy)**2)
        for col,R2 in ((np.float32([72,160,205]),rr+12),(np.float32([250,253,255]),rr+7),(pp,rr)):
            m=(np.clip(R2-d,0,1)*e)[...,None].astype(np.float32);g=g*(1-m)+col*m
        o=(o*(1-a)+g*a).astype(np.uint8)
    return o
def part(a):
    i,ks=a;f=f"{S}/part{i}.mp4";q=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","25","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-threads","1",f],stdin=subprocess.PIPE)
    for k in ks:q.stdin.write(frame(k).tobytes())
    q.stdin.close();assert q.wait()==0;return f
if __name__=="__main__":
    K=sorted(V)
    if OUT=="shots":
        os.makedirs(S+"/shots",exist_ok=True);[os.remove(f) for f in glob.glob(S+"/shots/*.jpg")]
        for k in K:cv2.imwrite(f"{S}/shots/{k:05d}.jpg",frame(k))
        sys.exit()
    with Pool(4) as P:fs=P.map(part,[(i,K[len(K)*i//4:len(K)*(i+1)//4]) for i in range(4)],1)
    open(S+"/parts.txt","w").write("\n".join(f"file '{f}'" for f in fs))
    SR=48000;n=int(len(K)/25*SR);x=np.zeros(n,np.float32);t=np.arange(int(.16*SR))/SR;pop=(np.sin(2*np.pi*(520*t+900*t*t))*np.exp(-t*34)*.07).astype(np.float32)
    for a in json.load(open(S+"/pops.json")):
        i=int((a-.05)*SR)
        if 0<=i<n-len(pop):x[i:i+len(pop)]+=pop
    x.tofile(S+"/pop.f32")
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",S+"/parts.txt","-i",S+"/voice.wav","-f","f32le","-ar","48000","-ac","1","-i",S+"/pop.f32","-filter_complex","[1:a]equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=160:makeup=3[v];[v][2:a]amix=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=8,aresample=48000[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest",OUT],check=True)
