# face.py <raw> <lesson.json> <out> <modnet.onnx> : 右のわくに入れる顔（うしろはぼかす）→ face/%05d.jpg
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
            if ok:x0=int(C["face"][str(p)]-252);im=f[8:712,x0:x0+504].copy()
        H,W=im.shape[:2]
        x=(cv2.resize(im,(320,448),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/127.5-1).transpose(2,0,1)[None]
        m=np.squeeze(s.run(None,{"input":x})[0]);m=m if pm is None else .7*m+.3*pm;pm=m
        A=cv2.resize(np.clip((m-.15)/.75,0,1),(W,H))[...,None]
        sm=cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA);q=np.clip(1-cv2.resize(m,(W//8,H//8))*1.3,.002,1)[...,None]
        bg=cv2.GaussianBlur(sm*q,(0,0),3.5)/cv2.GaussianBlur(q,(0,0),3.5)[...,None];bg=cv2.resize(bg.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(f"{O}/face/{k:05d}.jpg",np.clip(im*A+bg*(1-A),0,255).astype(np.uint8),[1,94])
def reuse(old):                                              # 前の作業フォルダの、同じ時間の顔を使う
    K=json.load(open(old+"/tl.json"))["tl"];D={};n=0
    for p,a,b,A,B in K:
        for k in range(int(np.ceil(A*FPS)),int(np.ceil(B*FPS-1e-9))):D.setdefault(p,[]).append((a+(k/FPS-A)*(b-a)/max(B-A,1e-6),k))
    D={p:sorted(v) for p,v in D.items()};import bisect,shutil
    for k in range(int(J["total"]*FPS)):
        p,t=src(k/FPS)
        if p not in D:continue
        i=bisect.bisect(D[p],(t,0));c=min((D[p][j] for j in(i-1,i) if 0<=j<len(D[p])),key=lambda q:abs(q[0]-t));f=f"{old}/face/{c[1]:05d}.jpg"
        if abs(c[0]-t)<=.014 and os.path.exists(f):
            if not os.path.exists(f"{O}/face/{k:05d}.jpg"):os.link(f,f"{O}/face/{k:05d}.jpg")
            n+=1
    print("前の顔を使う",n,"/",int(J["total"]*FPS),flush=True)
if __name__=="__main__":
    if os.environ.get("OLD"):os.makedirs(O+"/face",exist_ok=True);reuse(os.environ["OLD"])
    os.makedirs(O+"/face",exist_ok=True);N=int(J["total"]*FPS);a,b=(int(float(v)*FPS) for v in sys.argv[5].split("-")) if len(sys.argv)>5 else (0,N);b=min(b,N);n=12
    L=[k for k in range(a,b) if not os.path.exists(f"{O}/face/{k:05d}.jpg") and src(k/FPS)[0] not in C.get("noface",[])];n=min(24,max(4,len(L)//60))
    Pool(4).map(work,[L[len(L)*i//n:len(L)*(i+1)//n] for i in range(n)],1);print(N)
