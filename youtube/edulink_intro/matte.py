# 人だけを残して、うしろをぼかす。 matte.py <作業フォルダ> → person/00001.jpg …（25コマ/秒、新しい時間）
import sys,json,os,cv2,numpy as np,onnxruntime as o
from multiprocessing import Pool
S=sys.argv[1];J=json.load(open(S+"/tl.json"));FPS=25;cv2.setNumThreads(1)
def src(t):
    for p,a,b,A,B in J["tl"]:
        if t<B:return p,a+(t-A)*(b-a)/max(B-A,1e-6)
    return p,b
def work(c):
    so=o.SessionOptions();so.intra_op_num_threads=1;s=o.InferenceSession(S+"/seg/modnet.onnx",so);cap=None;cur=None;pm=None;pt=-1;im=None
    for k in c:
        p,t=src(k/FPS)
        if p!=cur:
            cap=cv2.VideoCapture(f"{S}/raw/p{p}.mov");cur=p;pm=None;cap.set(cv2.CAP_PROP_POS_MSEC,max(0,t-.5)*1000);pt=-1
        while pt<t-.01:
            ok=cap.grab()
            if not ok:break
            pt=cap.get(cv2.CAP_PROP_POS_MSEC)/1000
        ok,f=cap.retrieve()
        if ok:im=f
        H,W=im.shape[:2];w=448 if W*3<H*5 else 672;h=int(round(w*H/W/32))*32
        x=(cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/127.5-1).transpose(2,0,1)[None]
        m=np.squeeze(s.run(None,{"input":x})[0]);m=m if pm is None or pm.shape!=m.shape else .7*m+.3*pm;pm=m
        M=cv2.resize(np.clip((m-.15)/.75,0,1),(W,H))[...,None]
        sm=cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA);sw=cv2.resize(m,(W//8,H//8));q=np.clip(1-sw*1.3,0.002,1)[...,None]
        bg=cv2.GaussianBlur(sm*q,(0,0),3.2)/cv2.GaussianBlur(q,(0,0),3.2)[...,None];bg=cv2.resize(bg.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(f"{S}/person/{k:05d}.jpg",np.clip(im*M+bg*(1-M),0,255).astype(np.uint8),[1,94])
if __name__=="__main__":
    os.makedirs(S+"/person",exist_ok=True);N=int(J["total"]*FPS);ks=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else None
    if ks:work(ks)
    else:
        n=8;a=int(float(os.environ.get("FROM","0"))*FPS);Pool(4).map(work,[range(a+(N-a)*i//n,a+(N-a)*(i+1)//n) for i in range(n)],1);print(N)
