# 間をちぢめて、少し速くする。 cut.py <作業フォルダ> → tl.json（元の時間→新しい時間）, voice.wav
import sys,json,subprocess,wave,numpy as np
S=sys.argv[1];C=json.load(open(sys.argv[2]));SPEED=C["speed"];GAP=C["gap"];SR=48000
tl=[];out=[];T=0
for n,(p,a,b,pad) in enumerate(C["clips"]):
    f=f"{S}/raw/p{p}.wav"
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-af","highpass=f=75,afftdn=nr=14:nf=-42","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)
    h=SR//100;r=np.array([np.sqrt((x[k:k+h]**2).mean()) for k in range(0,len(x)-h,h)]);r=20*np.log10(np.convolve(r,np.ones(5)/5,"same")+1e-6)
    sp=r>np.percentile(r,60)-16
    i0,i1=int(a*100),int(b*100);segs=[];k=i0
    while k<i1:
        j=k
        while j<i1 and sp[j]==sp[k]:j+=1
        segs.append([k/100,j/100,bool(sp[k])]);k=j
    m=[]                                   # 短いすき間は声の一部にする
    for s in segs:
        if not s[2] and s[1]-s[0]<.3:s[2]=True
        if m and m[-1][2]==s[2]:m[-1][1]=s[1]
        else:m.append(s)
    for q,s in enumerate(m):               # 声の前後に0.07秒のこす
        if not s[2]:
            if q:s[0]+=.07;m[q-1][1]=s[0]
            if q<len(m)-1:s[1]-=.07;m[q+1][0]=s[1]
    t0=T
    for s in m:
        L=s[1]-s[0]
        if s[2]:
            y=x[int(s[0]*SR):int(s[1]*SR)].tobytes()
            y=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",f"rubberband=tempo={SPEED}:formant=preserved:pitchq=quality" if C.get("rb") else f"atempo={SPEED}","-f","f32le","-"],input=y,capture_output=True).stdout,np.float32).copy();d=L/SPEED
            N=int(round((T+d)*SR))-int(round(T*SR));y=np.pad(y[:N],(0,max(0,N-len(y))));e=min(360,len(y)//4);w=np.linspace(0,1,e);y[:e]*=w;y[-e:]*=w[::-1]
        else:
            d=min(GAP,L/SPEED);N=int(round((T+d)*SR))-int(round(T*SR));y=np.zeros(N,np.float32)
        tl.append([p,s[0],s[1],T,T+d]);out.append(y);T+=d
    N=int(round((T+pad)*SR))-int(round(T*SR));tl.append([p,b,b+min(pad,.25),T,T+pad]);out.append(np.zeros(N,np.float32));T+=pad
    print(p,"元",round(b-a,1),"→",round(T-t0,1))
z=np.concatenate(out);w=wave.open(S+"/voice.wav","wb");w.setparams((1,2,SR,0,"NONE",""));w.writeframes((np.clip(z,-1,1)*32767).astype(np.int16).tobytes())
json.dump({"tl":tl,"total":T},open(S+"/tl.json","w"));print("合計",round(T,1))
