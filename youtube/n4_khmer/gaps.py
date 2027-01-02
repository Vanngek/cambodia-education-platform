# gaps.py <out> : 0.6秒より長い、しゃべらない所を数える
import sys,wave,numpy as np
w=wave.open(sys.argv[1]+"/voice.wav");x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768;h=480
r=np.array([np.sqrt((x[k:k+h]**2).mean()) for k in range(0,len(x)-h,h)]);s=20*np.log10(r+1e-6)>-50;g=[];p=0
for i,v in enumerate(s):
    if v:
        if i-p>60:g.append((round(p/100,1),round((i-p)/100,1)))
        p=i
print(len(g),sum(b for _,b in g),g)
