# center.py <out> : 顔がわくの まん中より少し右に来るように、体のゆれを追いかける → cx.json（0.2秒ごと）
import sys,json,glob,cv2,numpy as np
from multiprocessing import Pool
O=sys.argv[1]
def c(k):
    im=cv2.imread(f"{O}/face/{k:05d}.jpg")
    if im is None:return np.nan
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)[100:330];x=np.where((g<75).sum(0)>12)[0];return (x[0]+x[-1])/2 if len(x)>40 else np.nan
if __name__=="__main__":
    n=len(glob.glob(O+"/face/*.jpg"))
    with Pool(4) as P:v=np.array(P.map(c,range(0,n,5),40))
    i=np.arange(len(v));g=~np.isnan(v);v=np.interp(i,i[g],v[g]);v=np.array([np.median(v[max(0,j-6):j+7]) for j in i])
    cut=json.load(open(O+"/tl.json"))["tl"];b=[0]+[int(q[3]*5) for p,q in zip(cut,cut[1:]) if p[0]!=q[0] or abs(q[1]-p[2])>1.5]+[len(v)];b=sorted({min(k,len(v)) for k in b})
    for a,e in zip(b,b[1:]):                                 # つなぎ目（1.5秒より大きく飛ぶ所）で分けて、なめらかにする
        w=np.exp(-np.linspace(-2.5,2.5,101)**2/2);w/=w.sum();v[a:e]=np.convolve(np.pad(v[a:e],50,"reflect" if e-a>60 else "edge"),w,"valid")
    json.dump([round(float(x),1) for x in v],open(O+"/cx.json","w"));print(len(v),v.min().round(),v.max().round())
