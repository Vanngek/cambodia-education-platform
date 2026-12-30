"""ショートの声（本編の声を並べる）。使い方: python3 short_audio.py <作業フォルダ> <第2回ショートの声 v.wav> → short.wav と site/short_times.js"""
import sys,json,wave,numpy as np
W,V=sys.argv[1:];R=48000
def rd(f):
    w=wave.open(f);assert w.getframerate()==R and w.getnchannels()==1;return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
X=[rd(f"{W}/voice/{n}.wav") for n in "hook_0 hook_1 hook_2 words_1 words_2 words_7 gpt_0 result_0 result_1 result_2 result_10".split()]
v=rd(V)[int(21.7*R):];i=np.flatnonzero(abs(v)>.02);v=v[max(0,i[0]-1500):i[-1]+4000];rm=lambda a:np.sqrt(np.mean(a[abs(a)>.02]**2))
X.append(v*(np.mean([rm(x) for x in X])/rm(v)))
G=[.3,.35,.3,.35,.4,.3,.25,.3,.2,.45,.3,1.6];t=.1;A=[];D=[]
for x,g in zip(X,G):A.append(round(t,3));D.append(round(len(x)/R,3));t+=len(x)/R+g
E=round(t*25)/25;o=np.zeros(int(E*R),np.float32)
for a,x in zip(A,X):k=int(a*R);o[k:k+len(x)]+=x[:len(o)-k]
o*=min(1,.89/abs(o).max());w=wave.open(W+"/short.wav","wb");w.setparams((1,2,R,0,"NONE",""));w.writeframes((o*32767).astype(np.int16).tobytes())
open(W+"/site/short_times.js","w").write(f"const A={json.dumps(A+[E])},D={json.dumps(D)};");print(A,E)
