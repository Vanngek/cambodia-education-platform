# asr.py km|ja <raw> <n> <threads> : km=静かな所で6秒くらいに分けて聞き取り / ja=28秒ずつ
import sys,json,wave,subprocess,time,numpy as np
from faster_whisper import WhisperModel
L,R,n,TH=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"{R}/v{n}.wav","-af","highpass=f=80","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
h=160;r=np.array([np.sqrt((x[k:k+h]**2).mean()) for k in range(0,len(x)-h,h)]);r=20*np.log10(np.convolve(r,np.ones(9)/9,"same")+1e-6)
T=(3.5,7) if L=="km" else (20,28)
cuts=[0]
while cuts[-1]<len(r)-T[1]*100:
    a=cuts[-1]+int(T[0]*100);b=cuts[-1]+int(T[1]*100);s=np.convolve(r,np.ones(25)/25,"same");cuts.append(a+int(np.argmin(s[a:b])))
cuts.append(len(r))
m=WhisperModel(R+"/../../kmw_ct2" if L=="km" else "large-v3-turbo",compute_type="int8",cpu_threads=TH,**({} if L=="km" else dict(local_files_only=True)))
out=[];F=open(f"{R}/{L}{n}.txt","w")
for a,b in zip(cuts,cuts[1:]):
    if np.percentile(r[a:b],95)<-38:continue
    g=list(m.transcribe(np.pad(x[a*h:b*h],(1600,3200)),language=L,beam_size=1 if L=="km" else 2,no_repeat_ngram_size=14 if L=="km" else 0,temperature=0.0,word_timestamps=True,condition_on_previous_text=False,max_new_tokens=215 if L=="km" else 200,initial_prompt=None if L=="km" else "JLPT N4の文法。例文と作り方。")[0])
    w=[(round(a/100-.1+q.start,2),round(a/100-.1+q.end,2),q.word) for s in g for q in s.words];out+=w
    if L=="km":print(f"{a/100:.1f}-{b/100:.1f} "+"".join(q[2] for q in w),file=F,flush=True)
    else:
        for s in g:print(f"{a/100-.1+s.start:.1f}-{a/100-.1+s.end:.1f} ({s.avg_logprob:.2f}) {s.text}",file=F,flush=True)
json.dump(out,open(f"{R}/{L}{n}.json","w"),ensure_ascii=False);print("done",file=F)
