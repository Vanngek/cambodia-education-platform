# cut.py <raw> <lesson.json> <out> : いらない所を切り、間をちぢめ、少し速くする → tl.json, voice.wav
# clips: [名前, 始まり, 終わり, 後ろの間(秒)]
import sys,json,subprocess,wave,numpy as np
R,C,O=sys.argv[1],json.load(open(sys.argv[2])),sys.argv[3];SP=C["speed"];GAP=C["gap"];SR=48000;tl=[];out=[];T=0;X={}
def load(p):
    # dn/ = DeepFilterNet（deep-filter -D）で外の車・バイクの音を消した声。きれいな声なので、だまっている所が正しく分かる
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"{R}/../dn/v{p}.wav","-af","highpass=f=75","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)
    h=SR//100;r=np.array([np.sqrt((x[k:k+h]**2).mean()) for k in range(0,len(x)-h,h)]);r=20*np.log10(np.convolve(r,np.ones(5)/5,"same")+1e-6);v=r[r>-50];sp=r>np.percentile(v,80)-27
    i=0
    while i<len(sp):                                         # 0.12秒より短い小さな音は、声ではない
        j=i
        while j<len(sp) and sp[j]==sp[i]:j+=1
        if sp[i] and j-i<12:sp[i:j]=False
        i=j
    return x,sp
def wait(p,a,b,D):                          # だまっている a〜b を D 秒にする。長い時は a から使い、短い時は 絵を止めずに 行ったり来たり
    global T
    N=int(round((T+D)*SR))-int(round(T*SR));out.append(np.zeros(N,np.float32));u,d,left=a,1,D
    while left>1e-6:
        e=min(left,(b-a));v=u+d*e;tl.append([p,u,v,T,T+e]);T+=e;left-=e;u,d=v,-d
HOLD=C.get("hold",[])                       # [ビデオ, だまっている所の中の秒, 長さ]：ここだけ、間を長くする
for p,a,b,pad,*raw in C["clips"]:
    if raw:                                 # 見る人が声に出す時間：本当の「だまっている所」を、そのまま使う（raw の次の数＝長さ。たりない分は行ったり来たり）
        wait(p,a,b,raw[1] if len(raw)>1 else b-a)
        if pad:N=int(round((T+pad)*SR))-int(round(T*SR));tl.append([p,b-.02,b,T,T+pad]);out.append(np.zeros(N,np.float32));T+=pad  # たりない分は、最後の絵で待つ
        continue
    if p not in X:X[p]=load(p)
    x,sp=X[p];i0,i1=int(a*100),min(int(b*100),len(sp));on=np.where(sp[i0:i1])[0];i0,i1=max(i0,i0+on[0]-8),min(i1,i0+on[-1]+10);b=i1/100  # 話の前後の、手を伸ばす動きを入れない
    segs=[];k=i0
    while k<i1:
        j=k
        while j<i1 and sp[j]==sp[k]:j+=1
        segs.append([k/100,j/100,bool(sp[k])]);k=j
    m=[]
    for s in segs:
        if not s[2] and s[1]-s[0]<.24:s[2]=True
        if m and m[-1][2]==s[2]:m[-1][1]=s[1]
        else:m.append(s)
    for q,s in enumerate(m):
        if not s[2]:
            if q:s[0]+=.07;m[q-1][1]=s[0]
            if q<len(m)-1:s[1]-=.07;m[q+1][0]=s[1]
    for s in m:
        L=s[1]-s[0];hd=[q[2] for q in HOLD if q[0]==p and not s[2] and s[0]<=q[1]<=s[1]]
        if hd and hd[0]<L:k=hd[0]/2;wait(p,s[0],s[0]+k,k);wait(p,s[1]-k,s[1],k);continue
        if s[2]:
            y=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",f"atempo={SP}","-f","f32le","-"],input=x[int(s[0]*SR):int(s[1]*SR)].tobytes(),capture_output=True).stdout,np.float32).copy();d=L/SP
            N=int(round((T+d)*SR))-int(round(T*SR));y=np.pad(y[:N],(0,max(0,N-len(y))));e=min(480,len(y)//4);w=np.linspace(0,1,e);y[:e]*=w;y[-e:]*=w[::-1]
        else:d=min(GAP,L/SP);y=np.zeros(int(round((T+d)*SR))-int(round(T*SR)),np.float32)
        if s[2] or L/SP<=d+.001:tl.append([p,s[0],s[1],T,T+d])
        else:                                                # 顔を早送りにしない：だまっている所の まん中を切る
            k=d*SP/2;tl.append([p,s[0],s[0]+k,T,T+d/2]);tl.append([p,s[1]-k,s[1],T+d/2,T+d])
        out.append(y);T+=d
    N=int(round((T+pad)*SR))-int(round(T*SR));tl.append([p,b-.02,b,T,T+pad]);out.append(np.zeros(N,np.float32));T+=pad
z=np.concatenate(out)
for p,b,at,f,c,d in C.get("say",[]):                         # 足したページの声：まっている間に入れる [ビデオ, 間の前の秒, 間の中の秒, 声のファイル, 始まり, 終わり]
    t0=min((s for s in tl if s[0]==p and s[2]-s[1]<.03 and s[4]-s[3]>3),key=lambda s:abs(s[2]-b))[3]+at
    y=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(c),"-t",str(d-c),"-i",f"{R}/../{f}","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
    lv=lambda v:(lambda r:np.sqrt((r[r>r.max()*.1]**2).mean()))(np.array([np.sqrt((v[i:i+960]**2).mean()) for i in range(0,len(v)-960,960)]))
    y*=lv(z)/lv(y);e=480;y[:e]*=np.linspace(0,1,e);y[-e:]*=np.linspace(1,0,e);i=int(t0*SR);z[i:i+len(y)]+=y;print("声",p,round(t0,1),round(t0+len(y)/SR,1))
w=wave.open(O+"/voice.wav","wb");w.setparams((1,2,SR,0,"NONE",""));w.writeframes((np.clip(z,-1,1)*32767).astype(np.int16).tobytes())
json.dump({"tl":tl,"total":T},open(O+"/tl.json","w"));print("合計",round(T,1))
