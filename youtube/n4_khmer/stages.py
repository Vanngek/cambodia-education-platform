# stages.py <pptx> <out dir> <slide,…> : クリックごとの状態を1ページずつ作る → st.pptx, st.json
import sys,json,copy
from pptx import Presentation
P="{http://schemas.openxmlformats.org/presentationml/2006/main}";A="{http://schemas.openxmlformats.org/drawingml/2006/main}"
F,O,SL=sys.argv[1],sys.argv[2],[int(v) for v in sys.argv[3].split(",")]
import zipfile,os
p=Presentation(F);meta={}
for n in SL:
    s=p.slides[n-1];t=s._element.find(".//"+P+"timing");ev=[];c=-1
    for e in t.iter(P+"cTn"):
        ty=e.get("nodeType")
        if ty in("clickEffect","withEffect","afterEffect") and e.get("presetClass") in("entr","exit"):
            if ty=="clickEffect":c+=1
            sp=next(e.iter(P+"spTgt")).get("spid");d=[x.get("delay") for x in e.iter(P+"cond")][0]
            ev.append([c,int(d or 0),e.get("presetClass"),int(sp),int(e.get("presetID"))])
    meta[n]={"ev":ev,"sh":{h.shape_id:[h.name,h.left/6350,h.top/6350,h.width/6350,h.height/6350] for h in s.shapes}}
json.dump(meta,open(O+"/st.json","w"),ensure_ascii=False)
for n in SL:print(n,len(meta[n]["ev"]),max(e[0] for e in meta[n]["ev"])+1)
