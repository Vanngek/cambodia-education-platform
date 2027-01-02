# patch.py <dn/vN.wav> <新しい声.mp3> <表.json> <速さ> : 読みまちがいだけ、新しい声に入れ替える（長さは変えない）
# 表: [[元の始まり,元の終わり, 声の始まり,声の終わり, 置く所], …]
import sys,json,os,shutil,subprocess,wave,numpy as np
F,M,T,SP=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]),float(sys.argv[4]);B=F.replace(".wav","_orig.wav")
if not os.path.exists(B):shutil.copy(F,B)
w=wave.open(B);SR=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;x=x.copy()
def rms(v):
    h=SR//50;r=np.array([np.sqrt((v[i:i+h]**2).mean()) for i in range(0,len(v)-h,h)]);return np.sqrt((r[r>r.max()*.1]**2).mean())
for a,b,c,d,p in T:
    y=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(c),"-t",str(d-c),"-i",M,"-af",f"atempo={1/SP}","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).copy()
    i,j=int(a*SR),int(b*SR);y*=rms(x[i:j])/rms(y);e=SR//100;y[:e]*=np.linspace(0,1,e);y[-e:]*=np.linspace(1,0,e);x[i-e:i]*=np.linspace(1,0,e);x[j:j+e]*=np.linspace(0,1,e);x[i:j]=0;q=int(p*SR);assert q+len(y)<=j+e*3,(len(y)/SR,b-p);x[q:q+len(y)]=y
    print(a,b,"→",round(len(y)/SR,2))
o=wave.open(F,"wb");o.setparams((1,2,SR,0,"NONE",""));o.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes())
