# short_face.py <raw> <lesson.json> <out(tl.json)> <modnet.onnx> <[[始め,終わり],…]> : 右のわくに入れる顔（うしろはぼかす）→ face/%05d.jpg
import sys,json,os,cv2,numpy as np,onnxruntime as o
from multiprocessing import Pool
R,C,O,M=sys.argv[1],json.load(open(sys.argv[2])),sys.argv[3],sys.argv[4];J=json.load(open(O+"/tl.json"));FPS=25;cv2.setNumThreads(1)
def src(t):
    for p,a,b,A,B in J["tl"]:
        if t<B:return p,a+(t-A)*(b-a)/max(B-A,1e-6)
    return p,b
def work(c):
    so=o.SessionOptions();so.intra_op_num_threads=1;s=o.InferenceSession(M,so);cap=cur=pm=im=None;pt=-1
    for k in c:
        p,t=src(k/FPS)
        if p!=cur or t<pt-.05 or t>pt+4:
            if p!=cur:cap=cv2.VideoCapture(f"{R}/p{p}.mov")
            cur=p;pm=None;cap.set(cv2.CAP_PROP_POS_MSEC,max(0,t-.3)*1000);pt=-1
        n=0
        while pt<t-.008:
            if not cap.grab():break
            n+=1;pt=cap.get(cv2.CAP_PROP_POS_MSEC)/1000
        if n or im is None:
            ok,f=cap.retrieve()
            if ok:x0=max(0,min(406,int(C["face"][str(p)]-437)));im=f[0:720,x0:x0+874].copy()
        H,W=im.shape[:2]
        x=(cv2.resize(im,(448,384),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/127.5-1).transpose(2,0,1)[None]
        m=np.squeeze(s.run(None,{"input":x})[0]);m=m if pm is None else .7*m+.3*pm;pm=m
        A=cv2.resize(np.clip((m-.15)/.75,0,1),(W,H))[...,None]
        sm=cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA);q=np.clip(1-cv2.resize(m,(W//8,H//8))*1.3,.002,1)[...,None]
        bg=cv2.GaussianBlur(sm*q,(0,0),3.5)/cv2.GaussianBlur(q,(0,0),3.5)[...,None];bg=cv2.resize(bg.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(f"{O}/face/{k:05d}.jpg",np.clip(im*A+bg*(1-A),0,255).astype(np.uint8),[1,94])
if __name__=="__main__":
    os.makedirs(O+"/face",exist_ok=True);L=sorted({int(a*FPS)+i for a,b in json.loads(sys.argv[5]) for i in range(-1,int((b-a)*FPS)+2)});L=[k for k in L if not os.path.exists(f"{O}/face/{k:05d}.jpg")];n=12
    Pool(4).map(work,[L[len(L)*i//n:len(L)*(i+1)//n] for i in range(n)],1);print(len(L))
