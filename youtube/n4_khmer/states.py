# states.py <pptx> <st.json> <out.pptx> <slide,…> : 動きの1つ1つの状態を1ページにする（文字の直しもここ）
import sys,json,copy
from pptx import Presentation
F,J,O=sys.argv[1:4];SL=[int(v) for v in sys.argv[4].split(",")];m=json.load(open(J));p=Presentation(F);R="{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
FIX={"今日の 10個":"10個の 文法","ថ្ងៃនេះរៀន ១០ ចំណុច":"វេយ្យាករណ៍ ១០ ចំណុច"}
ORD=json.load(open(sys.argv[5])).get("order",{}) if len(sys.argv)>5 else {}
WORD={"ឆ័ត្រ":"ឆត្រ"}                                          # 王立アカデミーの辞書のつづりに直す
idx=[];src=list(p.slides)
for s in src:
    for t in s._element.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}t"):
        for a,b in WORD.items():
            if a in (t.text or ""):t.text=t.text.replace(a,b);print("直した",a,b)
def add(s,hide):
    q=p.slides.add_slide(s.slide_layout)
    for h in list(q.shapes):h._element.getparent().remove(h._element)
    for h in s.shapes:
        if h.shape_id in hide:continue
        e=copy.deepcopy(h._element);q.shapes._spTree.append(e)
        for x in e.iter():
            for k in(R+"embed",R+"link"):
                if x.get(k):
                    r=s.part.rels[x.get(k)];x.set(k,q.part.relate_to(r.target_part,r.reltype) if not r.is_external else x.get(k))
for n in SL:
    s=src[n-1]
    for h in s.shapes:
        if h.has_text_frame and h.text_frame.text in FIX:
            r=h.text_frame.paragraphs[0].runs;r[0].text=FIX[h.text_frame.text];[x._r.getparent().remove(x._r) for x in r[1:]]
    ev=sorted(m[str(n)]["ev"],key=lambda e:(e[0],e[1],e[2]=="entr"));first={}
    for e in ev:first.setdefault(e[3],e[2])
    hid={k for k,v in first.items() if v=="entr"};add(s,hid);idx.append([n,-1,0,[]])
    g=[]
    for e in ev:
        if g and g[-1][0]==e[0] and g[-1][1]==e[1]:g[-1][2].append(e)
        else:g.append([e[0],e[1],[e]])
    od=ORD.get(str(n),[]);g=sorted(g,key=lambda v:od.index(f"{v[0]}:{v[1]}") if f"{v[0]}:{v[1]}" in od else 999)
    for c,d,es in g:
        for e in es:(hid.discard if e[2]=="entr" else hid.add)(e[3])
        add(s,hid);idx.append([n,c,d,[[e[3],e[2],e[4]] for e in es]])
L=p.slides._sldIdLst
for x in list(L)[:len(src)]:p.part.drop_rel(x.rId);L.remove(x)
p.save(O);json.dump(idx,open(O+".json","w"));print(len(idx))
