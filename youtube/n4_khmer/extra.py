# extra.py <元のpptx> <出力pptx> <stage フォルダ> : 足すページ36〜42（同じデザイン）と、その動き（st.json に足す）
import os,sys,json,copy
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
F,O,ST=sys.argv[1:4];p=Presentation(F);S=list(p.slides);m=json.load(open(ST+"/st.json")) if os.path.exists(ST+"/st.json") else {};nid=[500]
def dup(n):
    s=S[n-1];q=p.slides.add_slide(s.slide_layout)
    for h in list(q.shapes):h._element.getparent().remove(h._element)
    for h in s.shapes:q.shapes._spTree.append(copy.deepcopy(h._element))
    return q
def g(q,name):return next(h for h in q.shapes if h.name==name)
def txt(h,*parts):                                           # 文字を入れ替える（1つ目の書式を使う）。(文字, 色)
    P=h.text_frame.paragraphs[0];r=P.runs;base=r[0]
    for x in r[1:]:x._r.getparent().remove(x._r)
    for i,t in enumerate(parts):
        c=None
        if isinstance(t,tuple):t,c=t
        if i==0:k=base
        else:e=copy.deepcopy(base._r);P._p.append(e);k=P.runs[-1]
        k.text=t
        if c:k.font.color.rgb=RGBColor.from_string(c)
def size(h,pt):
    for r in h.text_frame.paragraphs[0].runs:r.font.size=Pt(pt)
def put(q,src,x,y,w=None,h=None,name=None):                  # 部品を写して置く
    e=copy.deepcopy(src._element);q.shapes._spTree.append(e);k=q.shapes[-1]
    for c in e.iter():
        if c.tag.endswith("}cNvPr"):nid[0]+=1;c.set("id",str(nid[0]))
    k.left,k.top=Pt(x),Pt(y)
    if w:k.width=Pt(w)
    if h:k.height=Pt(h)
    if name:k.name=name
    return k
def gmove(h,dx,dy):h.left+=Pt(dx);h.top+=Pt(dy)
def reg(q,n,order):                                          # 動きの順番
    ids={h.name:h.shape_id for h in q.shapes};ev=[[c,d,"entr",ids[k],10] for c,d,k in order]
    m[str(n)]={"ev":ev,"sh":{str(h.shape_id):[h.name,h.left/6350,h.top/6350,h.width/6350,h.height/6350] for h in q.shapes}}
def drop(q,*names):
    for h in list(q.shapes):
        if h.name in names:h._element.getparent().remove(h._element)
def fit(h):h.text_frame.word_wrap=False
def setbox(k,*rects):                                        # グループの中を、ページの座標で置き直す
    for c,(x,y,w,h) in zip(k.shapes,rects):c.left,c.top,c.width,c.height=Pt(x),Pt(y),Pt(w),Pt(h)
    flat(k)
def flat(k):                                                 # グループの拡大・縮小をなくす
    c=list(k.shapes);x=min(a.left for a in c);y=min(a.top for a in c);w=max(a.left+a.width for a in c)-x;h=max(a.top+a.height for a in c)-y
    f=k._element.grpSpPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}xfrm")
    for e in f:
        t=e.tag.split("}")[1]
        for a,v in zip(("x","y") if t in("off","chOff") else ("cx","cy"),(x,y) if t in("off","chOff") else (w,h)):e.set(a,str(int(v)))
def noun(src,no,base,form,formk,noun_,nk,join,res,resk,sent,sentk,km):
    q=dup(src);a=list(g(q,"意味（日本語）").shapes);txt(a[1],"名詞の とき");txt(a[2],"めいしの とき")
    txt(list(g(q,"意味（クメール語）").shapes)[2],"ពេលប្រើជាមួយនាម")
    b=list(g(q,"作り方").shapes);txt(b[2],form);txt(b[3],formk)
    o=[h for h in q.shapes][-5:];dy=-62                       # 元の5つの部品：語 ＋ 形 → 結果
    X=((54,192),(255,39),(301,90),(399,39),(446,264)) if src==27 else ((50,150),(207,39),(252,136),(394,39),(440,272))
    for h,(x,wd) in zip(o,X):
        setbox(h,(x,312,wd,56),(x,371,wd,18));[size(c,32) for c in list(h.shapes)[:1]]
    w=list(o[0].shapes);txt(w[0],noun_);txt(w[1],nk);r=list(o[4].shapes);txt(r[0],res);txt(r[1],resk);o[0].name="語";o[2].name="形";o[4].name="結果"
    e=next(h for h in S[27].shapes if h.name=="例文");k=put(q,e,46,398,672,72,"文");c=list(k.shapes);txt(c[1],*sent);txt(c[2],sentk)
    t=put(q,list(g(S[26],"意味（クメール語）").shapes)[2],60,470,650,40,"訳") if False else None
    t=copy.deepcopy(list(next(h for h in S[26].shapes if h.name=="意味（クメール語）").shapes)[2]._element);q.shapes._spTree.append(t);t=q.shapes[-1];nid[0]+=1;t._element.nvSpPr.cNvPr.set("id",str(nid[0]));t.name="訳";t.left,t.top,t.width,t.height=Pt(60),Pt(471),Pt(650),Pt(40);txt(t,km)
    reg(q,no,[(0,0,"意味（日本語）"),(0,200,"意味（クメール語）"),(1,0,"作り方"),(2,0,"語"),(2,300,"記号 ＋"),(2,600,"形"),(2,1000,"記号 →"),(2,1300,"結果"),(3,0,"文"),(3,500,"訳")]);return q
R_="E11D2E"
noun(27,36,"はず","名詞 ＋ の ＋ はず","めいし ＋ の ＋ はず","休み の","やすみ の",None,"休みの はず","やすみの はず",["田中さんは 今日 ",("休みの はずです",R_),("。","1F1750")],"たなかさんは きょう やすみの はずです。","តាណាកា ប្រាកដជាឈប់សម្រាកថ្ងៃនេះ។")
noun(30,37,"ために","名詞 ＋ の ＋ ために","めいし ＋ の ＋ ために","試験 の","しけん の",None,"試験の ために","しけんの ために",[("試験の ために",R_),("、毎日 勉強して います。","1F1750")],"しけんの ために、まいにち べんきょうして います。","ខ្ញុំរៀនរាល់ថ្ងៃ ដើម្បីប្រឡង។")
# 38：辞書形と普通形の違い
q=dup(30);t=g(q,"Title 1");txt(t,"辞書形と 普通形の 違い");size(t,32)
a=list(g(q,"意味（日本語）").shapes);txt(a[1],"辞書形は 普通形の 1つです。");txt(a[2],"じしょけいは ふつうけいの ひとつです。")
k=g(q,"意味（クメール語）");c=list(k.shapes);txt(c[2],"辞書形 គឺជាផ្នែកមួយនៃ 普通形។")
box=g(q,"作り方")
drop(q,*[h.name for h in list(q.shapes)[-5:]])
def card(y,h,ja,kana,body,bodyk,km,use,name):
    k=put(q,box,32,y,None,None,name);b=list(k.shapes);txt(b[1],ja);size(b[1],17);b[1].left,b[1].top,b[1].width,b[1].height=Pt(46),Pt(y+12),Pt(110),Pt(32)
    b[0].top,b[0].height=Pt(y),Pt(h)
    txt(b[2],body);size(b[2],24);b[2].top=Pt(y+8);b[2].left=Pt(172);b[2].width=Pt(548);txt(b[3],bodyk);b[3].top=Pt(y+41);b[3].left=Pt(173);b[3].width=Pt(540)
    for z,(s,yy,col) in enumerate(((km,y+62,"6A2FC3"),(use,y+92,"1F1750"))):
        e=copy.deepcopy(c[2]._element);b[0]._element.getparent().append(e);nid[0]+=1;e.nvSpPr.cNvPr.set("id",str(nid[0]));v=list(k.shapes)[-1];v.left,v.top,v.width,v.height=Pt(172),Pt(yy),Pt(548),Pt(30);txt(v,(s,col));size(v,18 if z==0 else 16)
    flat(k)
for h,dy in((g(q,"意味（日本語）"),274),(k,275)):gmove(h,0,dy)
card(134,125,"辞書形","",["食べる"][0],"たべる","ទម្រង់ដែលមានក្នុងវចនានុក្រម","វេយ្យាករណ៍ដែលប្រើ 辞書形 មាន ៣៖ ように する・ように なる・ために","辞書")
card(265,125,"普通形","","食べる・食べない・食べた・食べなかった","たべる・たべない・たべた・たべなかった","ទម្រង់ធម្មតា (មិនប្រើ ます / です)","វេយ្យាករណ៍ដែលប្រើ 普通形 មាន ៤៖ そうだ・らしい・みたいだ・はずだ","普通")
drop(q,"作り方")
def tx(x,y,w,h,s_,pt,col,name,src=None,mid=False):           # 文字だけの箱
    e=copy.deepcopy((src or c[2])._element);q.shapes._spTree.append(e);nid[0]+=1;e.nvSpPr.cNvPr.set("id",str(nid[0]));v=q.shapes[-1];v.name=name;v.left,v.top,v.width,v.height=Pt(x),Pt(y),Pt(w),Pt(h);txt(v,(s_,col) if col else s_);size(v,pt)
    if mid:v.text_frame.paragraphs[0].alignment=2
    return v
d1,d2=g(q,"辞書"),g(q,"普通");kn=list(d1.shapes)[3];bd=list(d1.shapes)[2]
tx(450,97,275,24,"（じしょけいと ふつうけいの ちがい）",14,None,"題のかな",kn)
for d,y,t in((d1,134,"じしょけい"),(d2,265,"ふつうけい")):
    e=copy.deepcopy(kn._element);list(d.shapes)[0]._element.getparent().append(e);nid[0]+=1;e.nvSpPr.cNvPr.set("id",str(nid[0]));v=list(d.shapes)[-1];v.left,v.top,v.width,v.height=Pt(46),Pt(y+46),Pt(110),Pt(18);txt(v,t);size(v,13);v.text_frame.paragraphs[0].alignment=2
W_=[]
for z,(w_,k_,x) in enumerate((("食べる","たべる",172),("・寝る","　・ねる",244),("・歩く","　・あるく",316))):
    a_=tx(x,142,90,30,w_,24,None,f"語{z}",bd);b_=tx(x+(1 if z==0 else 12),175,90,16,k_.replace("　・",""),12,None,f"かな{z}",kn);W_.append((f"語{z}",f"かな{z}"))
for h in(bd,kn):h._element.getparent().remove(h._element)
UL=json.loads(open(os.path.dirname(os.path.abspath(__file__))+"/lines_38.json").read()) if os.path.exists(os.path.dirname(os.path.abspath(__file__))+"/lines_38.json") else []
from pptx.enum.shapes import MSO_SHAPE
for z,(x,y,w) in enumerate(UL):                              # 話に合わせて引く赤い線
    v=q.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Pt(x),Pt(y),Pt(w),Pt(3));v.fill.solid();v.fill.fore_color.rgb=RGBColor.from_string("E11D2E");v.line.fill.background();v.shadow.inherit=False;v.name=f"線{z}";nid[0]+=1;v._element.nvSpPr.cNvPr.set("id",str(nid[0]))
od=[(0,0,"辞書")]+[(1+z,0,n) for z in range(3) for n in W_[z]]+[(4+z,0,f"線{z}") for z in range(3)]+[(7,0,"普通")]+[(8+z,0,f"線{3+z}") for z in range(10)]+[(18,0,"意味（日本語）"),(18,300,"意味（クメール語）")]
reg(q,38,[o for o in od if UL or not o[2].startswith("線")])
# 32：「貯金」の字とふりがな（声で言うところ）
q=S[31];k=put(q,g(q,"ことば"),448,338,None,None,"ことば2");b=list(k.shapes);b[1]._element.getparent().remove(b[1]._element)
for h,(x,y,w,t) in zip((b[0],b[2],b[3]),((448,458,284,64),(464,462,254,32),(464,492,254,28))):h.left,h.top,h.width,h.height=Pt(x),Pt(y),Pt(w),Pt(t)
r=b[2].text_frame.paragraphs[0].runs;r[0].text="貯金  ";r[1].text="ちょきん";[x._r.getparent().remove(x._r) for x in r[2:]];r[0].font.size=Pt(24);r[1].font.size=Pt(16);size(b[3],18);flat(k)
if "32" in m:m["32"]["ev"]+=[[0,1200,"entr",k.shape_id,53],[2,0,"exit",k.shape_id,10]];m["32"]["sh"][str(k.shape_id)]=["ことば2",896.0,916.0,568.0,128.0]
# 18：普通形が はじめて 出る所の お知らせ（大きい文字）
q=S[17];k=put(q,g(S[31],"ことば"),448,338,None,None,"お知らせ");b=list(k.shapes);b[1]._element.getparent().remove(b[1]._element);tb,kb=b[2],b[3]
kz=list(next(h for h in S[26].shapes if h.name=="意味（クメール語）").shapes)[2]._element;e=copy.deepcopy(kz);tb._element.getparent().append(e);nid[0]+=1;e.nvSpPr.cNvPr.set("id",str(nid[0]));kb._element.getparent().remove(kb._element);kb=list(k.shapes)[-1]
T_=[tb]+[None]*3
for z in(1,2,3):e=copy.deepcopy(tb._element);tb._element.getparent().append(e);nid[0]+=1;e.nvSpPr.cNvPr.set("id",str(nid[0]));T_[z]=list(k.shapes)[-1]
K_="6B6690";N_="1F1750"
for h,y,ht,pt,parts in((T_[0],318,40,32,[("普通形と 辞書形の 違いは、",N_)]),(T_[1],357,18,14,[("ふつうけいと じしょけいの ちがいは、",K_)]),(T_[2],379,40,32,[("最後に",R_),(" 説明します！",N_)]),(T_[3],418,18,14,[("さいごに せつめいします！",K_)]),(kb,447,44,19,[("ភាពខុសគ្នារវាង 普通形 និង 辞書形 ខ្ញុំនឹងពន្យល់នៅចុងវីដេអូ។","6A2FC3")])):
    h.left,h.top,h.width,h.height=Pt(56),Pt(y),Pt(652),Pt(ht);txt(h,*parts);size(h,pt);h.text_frame.paragraphs[0].alignment=2
b[0].left,b[0].top,b[0].width,b[0].height=Pt(46),Pt(312),Pt(672),Pt(188);flat(k)
if "18" in m:m["18"]["ev"]+=[[7,0,"entr",k.shape_id,53],[8,0,"exit",k.shape_id,10]];m["18"]["sh"][str(k.shape_id)]=["お知らせ",92.0,624.0,1344.0,376.0]
# 39：〜ようにする に「ない形」の行を足す。 40：可能形の例
def row(q,src,y,ws,xs,texts,names,pt,h=46,kana=14):          # 語 ＋ 形 → 結果 の1行
    for o,x,w,t,nm in zip(src,xs,ws,texts,names):
        k=put(q,o,x,y,None,None,nm);c=list(k.shapes);setbox(k,(x,y,w,h),(x-14,y+h+2,w+28,18));txt(c[0],t[0]);size(c[0],pt)
        if len(c)>1:txt(c[1],t[1]);size(c[1],kana)
q=dup(9);old=list(q.shapes)[-5:]
for y,sf,w1,k1,tag in((312,"","書く","かく","辞書形"),(414,"2","書かない","かかない","ない形")):
    row(q,old,y,(138,34,170,34,278),(54,196,234,408,446),((w1,f"{k1}（{tag}）"),("＋",),("ように する",),("→",),(w1+" ように する",k1+" ように する")),[n+sf for n in("語","＋","形","→","結果")],26,52)
for h in old:h._element.getparent().remove(h._element)
reg(q,39,[(0,0,"意味（日本語）"),(1,0,"意味（クメール語）"),(2,0,"作り方"),(3,0,"語"),(3,700,"＋"),(3,1300,"形"),(4,0,"→"),(4,300,"結果"),(5,0,"語2"),(6,0,"＋2"),(6,500,"形2"),(7,0,"→2"),(7,300,"結果2")])
q=dup(12);old=list(q.shapes)[-5:];a=g(q,"意味（日本語）");c=list(a.shapes);txt(c[-1],"可能形（かのうけい）の 例");txt(list(g(q,"意味（クメール語）").shapes)[2],"ទម្រង់ «អាច ~ បាន»")
c=list(g(q,"作り方").shapes);txt(c[2],"可能形 ＋ ように なる");txt(c[3],"かのうけい ＋ ように なる")
ord_=[(0,0,"意味（日本語）"),(0,300,"意味（クメール語）"),(1,0,"作り方")];kmt=list(next(h for h in S[26].shapes if h.name=="意味（クメール語）").shapes)[2]
for i,(d,dk,f_,fk,km) in enumerate((("話す","はなす","話せる","はなせる","អាចនិយាយបាន"),("書く","かく","書ける","かける","អាចសរសេរបាន"),("食べる","たべる","食べられる","たべられる","អាចញ៉ាំបាន"),("する","する","できる","できる","អាចធ្វើបាន"))):
    y=311+i*50;n0=len(list(q.shapes))
    row(q,[old[0],old[3],old[2],old[3],old[4]],y,(84,26,126,26,232),(50,138,168,298,328),((d,dk),("→",),(f_,),("→",),(f_+" ように なる",fk+" ように なる")),[f"{n}{i}" for n in("語","→","可能形","→→","結果")],20,31,11)
    e=copy.deepcopy(kmt._element);q.shapes._spTree.append(e);v=q.shapes[-1];nid[0]+=1;v._element.nvSpPr.cNvPr.set("id",str(nid[0]));v.name=f"訳{i}";v.left,v.top,v.width,v.height=Pt(566),Pt(y-1),Pt(164),Pt(32);txt(v,km);size(v,16)
    ord_+=[(2+i,0,h.name) for h in list(q.shapes)[n0:]]
for h in old:h._element.getparent().remove(h._element)
reg(q,40,ord_)
# 41・42：名詞 ＋ の の例を足す（声なし）
def more(src,no,L):
    q=dup(src);drop(q,"作り方",*[h.name for h in list(q.shapes)[-5:]]);a=list(g(q,"意味（日本語）").shapes);txt(a[1],"名詞の とき：もっと 例を 見ましょう");txt(a[2],"めいしの とき：もっと れいを みましょう")
    b=list(g(q,"意味（クメール語）").shapes);txt(b[1],"例");txt(b[2],"ឧទាហរណ៍បន្ថែម (ប្រើជាមួយនាម)");e=next(h for h in S[27].shapes if h.name=="例文");od=[(0,0,"意味（日本語）"),(0,200,"意味（クメール語）")]
    for i,(sent,kana,km) in enumerate(L):
        y=250+i*88;k=put(q,e,32,y,None,None,f"例{i}");c=list(k.shapes);setbox(k,(32,y,700,82),(50,y+2,670,34),(51,y+35,670,16));txt(c[1],*[(t,R_ if j==red else "1F1750") for j,t in enumerate(sent) for red in [next(z for z,u in enumerate(sent) if "の " in u and ("はず" in u or "ために" in u))]]);size(c[1],24);txt(c[2],kana);size(c[2],12)
        t=copy.deepcopy(kmt._element);c[0]._element.getparent().append(t);nid[0]+=1;t.nvSpPr.cNvPr.set("id",str(nid[0]));v=list(k.shapes)[-1];v.left,v.top,v.width,v.height=Pt(50),Pt(y+50),Pt(670),Pt(29);txt(v,km);size(v,17);flat(k);od.append((1+i,0,f"例{i}"))
    reg(q,no,od)
more(27,41,[(["あの 人は ","先生の はずです","。"],"あの ひとは せんせいの はずです。","អ្នកនោះ ប្រាកដជាគ្រូ។"),(["試験は ","明日の はずです","。"],"しけんは あしたの はずです。","ការប្រឡង ប្រាកដជាថ្ងៃស្អែក។"),(["電車は ","9時の はずです","。"],"でんしゃは くじの はずです。","រថភ្លើង ប្រាកដជាម៉ោង ៩។")])
more(30,42,[(["健康の ために","、毎朝 歩いて います。"],"けんこうの ために、まいあさ あるいて います。","ខ្ញុំដើររាល់ព្រឹក ដើម្បីសុខភាព។"),(["家族の ために","、日本で 働いて います。"],"かぞくの ために、にほんで はたらいて います。","ខ្ញុំធ្វើការនៅជប៉ុន ដើម្បីគ្រួសារ។"),(["仕事の ために","、日本語を 勉強して います。"],"しごとの ために、にほんごを べんきょうして います。","ខ្ញុំរៀនភាសាជប៉ុន ដើម្បីការងារ។")])
p.save(O);json.dump(m,open(ST+"/st.json","w"),ensure_ascii=False);print("ページ",len(p.slides))
