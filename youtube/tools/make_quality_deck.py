"""「通訳がいなくても、不良の話が伝わる」回の PowerPoint を作る。
使い方: python3 -I make_quality_deck.py <元の第1回pptx> <顔写真png> <出力pptx> <台本txt出力> <録画の静止画1> <録画の静止画2>
元のデッキのテーマ・レイアウト・ロゴ・アイコンを使う。数字は架空の例。"""
import copy, io, sys
from lxml import etree
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.dml import MSO_LINE, MSO_THEME_COLOR as T
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE as S
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN as A
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Inches as I, Pt
SRC, FACE, OUT, TXT, SHOT1, SHOT2 = sys.argv[1:7]
p = Presentation(SRC)
GOLD, WHITE, CARD, SOFT, RED, BLUE = T.ACCENT_1, T.BACKGROUND_1, T.TEXT_2, T.BACKGROUND_2, RGBColor(0xD7, 0x28, 0x2F), T.ACCENT_3
NAVY, DEEP = T.TEXT_1, RGBColor(0x05, 0x0D, 0x1E)
old = list(p.slides)
pic = lambda n, k: io.BytesIO([h for h in old[n - 1].shapes if h.shape_type == 13][k].image.blob)
ICON = dict(logo=pic(1, 0), manual=pic(3, 0), video=pic(3, 2), arrow=pic(4, 0), mic=pic(6, 0), keys=pic(7, 0), globe=pic(11, 0), person=pic(12, 0), lock=pic(12, 1), eye=pic(12, 2))
f = Image.open(FACE).convert("RGB"); f = f.crop((65, 175, 895, 1005)).resize((480, 480))
m = Image.new("L", (1920, 1920)); ImageDraw.Draw(m).ellipse((0, 0, 1919, 1919), fill=255); f.putalpha(m.resize((480, 480)))
fb = io.BytesIO(); f.save(fb, "PNG")
for k in ("manual", "mic", "person", "lock", "eye"):   # 金色の丸にのせるアイコンは紺色にする
    im = Image.open(ICON[k]).convert("RGBA"); n = Image.new("RGBA", im.size, (0x0D, 0x1B, 0x36, 255)); n.putalpha(im.getchannel("A")); ICON[k] = io.BytesIO(); n.save(ICON[k], "PNG")

def color(c, v):
    if isinstance(v, RGBColor): c.rgb = v
    else: c.theme_color = v
def box(s, x, y, w, h, fill=CARD, line=None, shape=S.ROUNDED_RECTANGLE, lw=1.5, dash=False, r=.06, name=None):
    b = s.shapes.add_shape(shape, I(x), I(y), I(w), I(h)); b.shadow.inherit = False
    if shape == S.ROUNDED_RECTANGLE: b.adjustments[0] = min(.5, r / min(w, h))
    if fill is None: b.fill.background()
    else: b.fill.solid(); color(b.fill.fore_color, fill)
    if line is None: b.line.fill.background()
    else: color(b.line.color, line); b.line.width = Pt(lw)
    if dash: b.line.dash_style = MSO_LINE.DASH
    if name: b.name = name
    return b
def text(s, x, y, w, h, t, size=16, c=WHITE, bold=False, al=A.LEFT, va=MSO_ANCHOR.MIDDLE, font=None, gap=0, lang="ja-JP", name=None):
    """t: 文字列、または段落のリスト。段落は文字列か [(文字, 色, 太字)] """
    b = s.shapes.add_textbox(I(x), I(y), I(w), I(h)); q = b.text_frame; q.word_wrap = True; q.vertical_anchor = va
    q.margin_left = q.margin_right = q.margin_top = q.margin_bottom = 0
    for n, para in enumerate(t if isinstance(t, list) else [t]):
        g = q.paragraphs[0] if n == 0 else q.add_paragraph(); g.alignment = al
        if gap: g.space_after = Pt(gap)
        for run in ([(para, c, bold)] if isinstance(para, str) else para):
            r = g.add_run(); r.text = run[0]; r.font.size = Pt(size); r.font.bold = run[2]; color(r.font.color, run[1])
            e = r._r.get_or_add_rPr(); e.set("lang", lang)
            if font:
                for tag in ("latin", "cs"): etree.SubElement(e, qn(f"a:{tag}")).set("typeface", font)
    if name: b.name = name
    return b
def line(s, x1, y1, x2, y2, c=GOLD, w=2, arrow=False):
    k = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x1), I(y1), I(x2), I(y2)); color(k.line.color, c); k.line.width = Pt(w)
    if arrow: etree.SubElement(k.line._get_or_add_ln(), qn("a:tailEnd")).set("type", "triangle")
def icon(s, k, x, y, d, ring=True):
    if ring: box(s, x, y, d, d, GOLD, shape=S.OVAL)
    ICON[k].seek(0); s.shapes.add_picture(ICON[k], I(x + d * .24), I(y + d * .24), I(d * .52), I(d * .52))
script = []
def notes(s, t):   # 元デッキのノートの形をコピーする（ノートマスターに本文枠がないため）
    n = s.notes_slide
    if n.notes_text_frame is None:
        for e in old[2].notes_slide.shapes._spTree.findall(qn("p:sp")): n.shapes._spTree.append(copy.deepcopy(e))
    n.notes_text_frame.text = t
def slide(title, ribbon, cap, note, face=True):
    s = p.slides.add_slide(p.slide_layouts[2]); h = list(s.placeholders)[0]; h.text = title
    h.left, h.top, h.width, h.height = I(.6), I(.3), I(7), I(.7)
    b = box(s, 7.75, .42, 1.95, .42, RED, shape=S.PENTAGON, name="見出しリボン"); b.rotation = 0
    text(s, 7.8, .42, 1.7, .42, ribbon, 13, bold=True, al=A.CENTER)
    band(s, cap, face); notes(s, note); script.append((title.replace("\n", ""), note)); return s
def band(s, cap, face=True):
    box(s, 0, 4.78, 10, .845, DEEP, shape=S.RECTANGLE, name="字幕の帯")
    text(s, .4, 4.78, 9.2, .845, cap, 20, bold=True, al=A.CENTER, name="字幕（ビデオでは話に合わせて変わる）")
    if face:
        box(s, 8.62, 3.45, 1.2, 1.2, GOLD, shape=S.OVAL, name="顔の枠")
        fb.seek(0); s.shapes.add_picture(fb, I(8.66), I(3.49), I(1.12), I(1.12)).name = "顔（ビデオでは動く）"

# ---- 絵の部品 ----
CLOTH, THREAD = RGBColor(0x8A, 0x93, 0xA6), WHITE
def seam(s, x, y, w, n=9, skip=(), c=THREAD, lw=4.5):
    st = w / n
    for k in range(n):
        if k not in skip: line(s, x + k * st + st * .18, y, x + k * st + st * .82, y, c, lw)
def cloth(s, x, y, w, h): box(s, x, y, w, h, CLOTH, shape=S.RECTANGLE)
def mark(s, x, y, w, h): box(s, x, y, w, h, None, RED, S.OVAL, 3.5)
def phone(s, x, y, w, h, t, size=14):
    box(s, x, y, w, h, DEEP, GOLD, lw=2.5, r=.18); text(s, x + .1, y + .2, w - .2, h - .4, t, size, bold=True, al=A.CENTER)

# 1 表紙
s = p.slides.add_slide(p.slide_layouts[1]); note = "こんにちは。SME DX & AIです。私は、下請けの会社の、プラスチック成形の現場で、外国人スタッフに、成形作業や検査などを教えていました。技術の専門家ではありませんが、外国人への伝え方なら、お役に立てるかもしれません。今日は、通訳がいない会社のためのお話です。携帯1台で、外国人スタッフに、不良のことを分かりやすく伝える方法を紹介します。パソコンは使いません。"
ph = list(s.placeholders); ph[0].text = "通訳がいなくても\n不良の話が伝わる"; ph[1].text = "Geminiと携帯1台で、できます"
for r in [r for g in ph[0].text_frame.paragraphs for r in g.runs]: r.font.size = Pt(38)
text(s, .6, 1.05, 5.9, .35, "SME DX & AI ｜ 第1回", 14, GOLD, True)
ICON["logo"].seek(0); s.shapes.add_picture(ICON["logo"], I(7.0), I(.65), I(2.4), I(2.4)); box(s, 6.93, .58, 2.54, 2.54, None, GOLD, S.OVAL)
box(s, .6, 4.05, 4.6, .42, RED); text(s, .6, 4.05, 4.6, .42, "社長と、スタッフ2〜3人の会社へ", 14, bold=True, al=A.CENTER)
text(s, .6, 4.5, 7.8, .26, "話す人：プラスチック成形の現場で、外国人スタッフに作業を教えていました", 11.5, SOFT)
band(s, "パソコンは、使いません"); notes(s, note); script.append(("表紙", note))

# 2 困りごと
s = slide("こんなこと、ありませんか", "困りごと", "「分かりました」なのに、また同じ不良",
 "「ここ、気をつけてね」と言うと、「はい、分かりました」。でも次の日、また同じ不良。こんなこと、ありませんか。厚生労働省の令和6年の調査では、外国人が働く会社や工場の43.9%が、「言葉が通じにくい」ことに困っています。困りごとの1番です。あなたの会社だけでは、ありません。")
for y, who, a, c in ((1.25, "社長", "「ここ、気をつけてね」", SOFT), (2.25, "実習生", "「はい、分かりました」", GOLD), (3.25, "次の日", "また、同じ不良…", RED)):
    box(s, .6, y, 4.7, .85, CARD, c); text(s, .75, y, 1.1, .85, who, 14, SOFT); text(s, 1.8, y, 3.4, .85, a, 19, bold=True)
text(s, 5.6, 1.2, 4.0, .4, "言葉が通じにくくて、困っている", 15, SOFT, al=A.CENTER); text(s, 5.6, 1.6, 4.0, 1.1, "43.9%", 60, GOLD, True, A.CENTER); text(s, 5.6, 2.7, 4.0, .35, "困りごとの1番", 18, bold=True, al=A.CENTER)
text(s, 5.6, 3.12, 3.0, .5, ["出典：厚生労働省", "「令和6年 外国人雇用実態調査」"], 10.5, SOFT)

# 3 小さな会社
s = slide("管理する人も、通訳もいない", "なぜ？", "通訳がいても、専門の言葉は難しい",
 "社長と、スタッフが、2、3人だけ。そんな小さな会社では、外国人スタッフを管理する人も、通訳の人も、いないことが多いです。通訳がいても、うまく伝わらないことがあります。「目飛び」や「縫い代」のような、現場の専門の言葉は、通訳の人も知らないことがあるからです。だから、言葉だけではなく、写真で見せるのが一番早いです。")
box(s, .6, 1.25, 3.8, 2.0)
for k, (d, l, c) in enumerate(((.85, "社長", GOLD), (.65, "スタッフ", BLUE), (.65, "スタッフ", BLUE))):
    x = .95 + k * 1.12; box(s, x + (.9 - d) / 2, 1.5 + (.85 - d) / 2, d * .5, d * .5, c, shape=S.OVAL).left = I(x + .45 - d * .25); box(s, x + .45 - d / 2, 1.5 + (.85 - d) / 2 + d * .55, d, d * .5, c, r=.2); text(s, x - .1, 2.65, 1.1, .4, l, 14, bold=True, al=A.CENTER)
box(s, 4.65, 1.25, 3.8, 2.0, CARD, RED); text(s, 4.8, 1.35, 3.5, .5, "通訳でも、難しい言葉", 15, SOFT, al=A.CENTER); text(s, 4.8, 1.9, 3.5, 1.2, ["「目飛び」「縫い代」", "「バリ」「治具」"], 22, bold=True, al=A.CENTER)
text(s, .6, 3.55, 7.8, .8, [[("言葉より、", WHITE, True), ("写真", GOLD, True), ("で見せる", WHITE, True)]], 30)

# 3.5 本当の例
s = slide("本当に、不良が減った会社", "実例", "母国語で見せたら、キズが3分の1に",
 "母国語で見せると、本当に不良は減るのでしょうか。実際に減った会社があります。自動車の内装部品を作っている会社です。言葉の壁があって、紙の手順書では、部品の正しい持ち方などが伝わりませんでした。そこで、作業のビデオに母国語の字幕をつけて、作業する場所で見せました。すると、キズの不良は、4.5%から1.5%に減ったそうです。3分の1です。この会社が使ったのは、会社向けの専用のサービスです。でも、大事なポイントは同じです。母国語で、目で見せること。今日は、これを携帯とGeminiで、小さく始めます。")
text(s, .6, 1.12, 7.8, .4, "自動車の内装部品の会社：キズの不良", 17, SOFT)
for x_, h, n, a, c in ((.6, "前", "4.5%", "紙の手順書で教えた", SOFT), (4.75, "後", "1.5%", "母国語の字幕つきビデオで見せた", GOLD)):
    box(s, x_, 1.6, 3.7, 2.05, CARD, c, lw=2.5); text(s, x_, 1.68, 3.7, .35, h, 16, c, True, A.CENTER); text(s, x_, 2.0, 3.7, 1.0, n, 54, WHITE if c == SOFT else GOLD, True, A.CENTER); text(s, x_, 3.1, 3.7, .4, a, 14, al=A.CENTER)
line(s, 4.35, 2.6, 4.7, 2.6, arrow=True, w=3)
text(s, .6, 3.8, 7.8, .45, [[("ポイントは　", WHITE, True), ("母国語で、目で見せる", GOLD, True)]], 20)
text(s, .6, 4.3, 7.8, .3, "出典：Tebiki社 導入事例（明和工業）。会社向けの動画サービスを使った例で、Geminiの例ではありません", 10.5, SOFT)

# 4 一般の製造
s = slide("よくある不良：ふつうの工場", "例 1", "「気をつけて」では、分からない",
 "まず、いろいろな工場で、よくある例です。キズ。部品のまちがい。数のまちがい。このとき、「気をつけて」と言っても、何をすればいいか分かりません。「両手で、置いてください」「この写真と、くらべてください」「10個ずつ、数えてください」。することを、1つだけ、はっきり言います。")
text(s, 2.0, 1.1, 2.4, .35, "伝わらない", 14, SOFT, al=A.CENTER); text(s, 5.0, 1.1, 3.4, .35, "伝わる", 14, GOLD, True, A.CENTER)
for k, (h, a, c) in enumerate((("キズ", "「気をつけて」", "「両手で、置いてください」"), ("部品ちがい", "「よく見て」", "「写真と、くらべてください」"), ("数ちがい", "「ちゃんと数えて」", "「10個ずつ、数えてください」"))):
    y = 1.5 + k * 1.02; text(s, .6, y, 1.4, .88, h, 18, bold=True); box(s, 2.05, y, 2.4, .88); text(s, 2.05, y, 2.4, .88, a, 15, SOFT, al=A.CENTER); line(s, 4.52, y + .44, 4.9, y + .44, arrow=True); box(s, 5.0, y, 3.5, .88, CARD, GOLD); text(s, 5.0, y, 3.5, .88, c, 16, bold=True, al=A.CENTER)

# 5 縫製
s = slide("よくある不良：シートの縫製", "例 2", "言葉は難しい。写真なら、すぐ分かる",
 "次は、車のシートなどの、縫製の例です。目飛び。糸の目が、とんでいます。縫い代が足りない。はしに近すぎて、あとでほどけやすくなります。しわ。布が寄っています。どれも、言葉で説明すると難しいです。でも、写真に赤い丸をつけて見せれば、すぐに分かります。それから、針が折れたときは、すぐにミシンを止めて、折れた針を全部さがしてください。製品の中に残ると、とても危ないです。")
for k, (h, a) in enumerate((("目飛び", "糸の目が、とんでいる"), ("縫い代が足りない", "はしに、近すぎる"), ("しわ", "布が、寄っている"))):
    x = .6 + k * 2.65; box(s, x, 1.2, 2.45, 2.25); cloth(s, x + .15, 1.35, 2.15, 1.0); text(s, x, 2.45, 2.45, .45, h, 18, GOLD, True, A.CENTER); text(s, x, 2.9, 2.45, .4, a, 14, al=A.CENTER)
seam(s, .8, 1.85, 2.05, 9, (4, 5)); mark(s, 1.55, 1.6, .75, .5)
seam(s, 3.45, 2.05, 1.05, 5); [line(s, 4.54 + k * .23, 2.07 + k * .06, 4.69 + k * .23, 2.11 + k * .06, THREAD, 4.5) for k in range(4)]; mark(s, 4.65, 1.95, .95, .5)
seam(s, 6.1, 1.85, 2.05, 9)
for k in range(3): line(s, 6.8 + k * .2, 1.5, 6.95 + k * .2, 2.22, RGBColor(0x4A, 0x52, 0x66), 3)
mark(s, 6.6, 1.42, .95, .88)
box(s, .6, 3.65, 7.75, .85, CARD, RED); text(s, .8, 3.65, 7.4, .85, [[("針が折れたら　", RED, True), ("ミシンを止める → 針を全部さがす", WHITE, True)]], 18)

text(s, .6, 4.52, 7.75, .24, "参考：QTEC「検品の基礎知識」「縫製の知識」　絵は当チャンネル作成", 10, SOFT)

# 6 3つ
s = slide("やることは、3つだけ", "やり方", "使うのは、携帯かタブレット1台",
 "やることは、3つだけです。1、とる。不良の写真を、携帯でとります。2、頼む。GoogleのAI、Geminiに写真を送って、「この不良を説明する、短い文を作って」と頼みます。やさしい日本語と、実習生の母国語で作ってもらいます。3、見せる。できた文を見せて、一緒にやってみます。携帯の画面が小さければ、タブレットを1台、作業場所に置くのもいい方法です。")
for k, (h, a) in enumerate((("とる", ["不良の写真を", "携帯でとる"]), ("頼む", ["Geminiに、説明の", "文を作ってもらう"]), ("見せる", ["画面を見せて", "一緒にやる"]))):
    x = .6 + k * 2.68; box(s, x, 1.3, 2.4, 2.75, CARD, GOLD); box(s, x + .8, 1.45, .8, .8, GOLD, shape=S.OVAL); text(s, x + .8, 1.45, .8, .8, str(k + 1), 30, NAVY, True, A.CENTER)
    text(s, x, 2.35, 2.4, .6, h, 28, bold=True, al=A.CENTER); text(s, x, 3.05, 2.4, .8, a, 16, SOFT, al=A.CENTER)
    if k < 2: line(s, x + 2.42, 2.65, x + 2.66, 2.65, arrow=True, w=3)

# 6.5 使い方
s = slide("Geminiの使い方は、かんたん", "無料でOK", "まずは、無料版を使いたおす",
 "Geminiを使ったことがない方のために、簡単に説明します。1、携帯に、アプリを入れます。2、Googleのアカウントで、ログインします。3、写真と文を送ります。これだけです。Geminiには、無料版と有料版があります。まずは、無料版で十分です。無料でも、かなり使えますので、ぜひ活用してください。無料版を使いたおして、「もっと使いたい」「足りないな」と思ったら、そのときに、有料版を考えればいいと思います。")
for k, (h, a) in enumerate((("入れる", ["携帯に、Geminiの", "アプリを入れる"]), ("ログイン", ["Googleの", "アカウントで入る"]), ("送る", ["「＋」で写真を入れ", "文を書いて送る"]))):
    x = .6 + k * 2.68; box(s, x, 1.2, 2.4, 1.95); box(s, x + .12, 1.32, .5, .5, GOLD, shape=S.OVAL); text(s, x + .12, 1.32, .5, .5, str(k + 1), 19, NAVY, True, A.CENTER)
    text(s, x + .72, 1.32, 1.6, .5, h, 20, GOLD, True); text(s, x, 2.0, 2.4, .95, a, 15.5, al=A.CENTER)
    if k < 2: line(s, x + 2.42, 2.2, x + 2.66, 2.2, arrow=True, w=3)
box(s, .6, 3.4, 4.1, 1.1, CARD, GOLD, lw=3); text(s, .6, 3.45, 4.1, 1.0, [[("まず、無料版", GOLD, True)], [("無料でも、かなり使えます", WHITE, True)]], 19, al=A.CENTER, gap=3)
line(s, 4.74, 3.95, 5.06, 3.95, arrow=True, w=3)
box(s, 5.1, 3.4, 3.35, 1.1); text(s, 5.1, 3.45, 3.35, 1.0, [[("足りなくなったら", SOFT, False)], [("有料版を考える", WHITE, True)]], 16, al=A.CENTER, gap=3)

# 6.6 / 6.7 実際の画面（ビデオでは左の枠に録画が流れる）
def screen(title, cap, note, shot, steps):
    s = slide(title, "実際の画面", cap, note)
    s.shapes.add_picture(shot, I(.65), I(1.12), I(3.2), I(3.5)).name = "携帯の画面"; box(s, .65, 1.12, 3.2, 3.5, None, GOLD, S.RECTANGLE, 3, name="携帯の画面の枠")
    for k, (h, a) in enumerate(steps):
        y = 1.12 + k * .89; box(s, 4.1, y, 4.4, .81); box(s, 4.22, y + .18, .45, .45, GOLD, shape=S.OVAL); text(s, 4.22, y + .18, .45, .45, str(k + 1), 17, NAVY, True, A.CENTER)
        text(s, 4.85, y + .08, 3.6, .36, h, 17, bold=True); text(s, 4.85, y + .46, 3.6, .28, a, 11.5, SOFT)
    return s
screen("Geminiのアプリを入れる", "iPhoneは App Store、Androidは Google Play",
 "実際の画面で、見てみましょう。今回は、iPhoneの画面です。まず、App Storeを開きます。Androidの方は、Google Playです。検索のところに、Geminiと入れます。すると、Google Geminiが出てきます。このマークが、目印です。はじめての方は、「入手」を押します。私はもう入れてあるので、「開く」のボタンになっています。はじめて使うときは、Googleのアカウントで、ログインします。Gmailを使っている方は、同じアカウントで大丈夫です。私はもうログインしているので、すぐにこの画面が出ます。もう使っている方も、いらっしゃるかと思います。もし分からないところがあれば、コメントで聞いてください。",
 SHOT1, (("App Storeを開く", "Androidの方は、Google Play"), ("「Gemini」と検索する", "Google Gemini のマークが目印"), ("「入手」を押す", "英語では「Get」。入っていれば「開く」"), ("Googleのアカウントで入る", "Gmailと同じアカウントでOK")))
screen("写真を入れる", "「＋」から、写真を入れる",
 "次に、写真を入れます。左にある、プラスのボタンを押します。「写真」を押して、不良の写真をえらびます。その場でとるときは、「カメラ」です。写真が入ったら、文を書きます。文字を打つのが大変なら、マイクを押して、話すだけでも大丈夫です。最後に、送るボタンを押します。では、どんな文を書けばいいか、見てみましょう。",
 SHOT2, (("「＋」を押す", "文を書くところの、左にあります"), ("「写真」を押して、えらぶ", "その場でとるときは「カメラ」"), ("文を書く", "マイクを押して、話すだけでもOK"), ("送る", "↑のボタンを押す")))

# 7 画面
s = slide("Geminiに、こう頼む", "送る文", "写真を入れて、この文を送るだけ",
 "Geminiにしてもらうことは、2つです。1つ目、写真の不良を、やさしい日本語で説明する文を作ってもらいます。2つ目、その文を、実習生の母国語に翻訳してもらいます。不良の写真を入れて、この文を送ります。「写真は、プラスチック部品の不良、キズです。外国人スタッフに見せる、説明の文を作ってください。1、何が悪いか。2、どうすればいいか。やさしい日本語で、短い文を3つ。次に、同じ文を、ベトナム語に翻訳してください」。「キズ」や「ベトナム語」のところは、皆さまの会社に合わせて、変えてください。この文は、概要欄にもありますので、コピーして使ってください。")
box(s, .75, 1.12, 1.85, 3.5, CARD, GOLD, r=.2, name="携帯のイメージ"); text(s, .85, 1.2, 1.65, .25, "送る前のイメージ", 10, SOFT, al=A.CENTER)
box(s, .95, 1.55, 1.45, .85, CLOTH, shape=S.RECTANGLE); box(s, 1.1, 1.67, 1.15, .6, RGBColor(0x2B, 0x31, 0x3F), r=.12)
for k in range(2): line(s, 1.55 + k * .09, 1.8, 1.82 + k * .09, 2.08, WHITE, 2)
box(s, .95, 2.55, 1.45, 1.35, WHITE, r=.1); text(s, 1.05, 2.6, 1.25, 1.25, ["写真は、プラス", "チック部品の不良", "（キズ）です。", "外国人スタッフに", "見せる、説明の…"], 9, NAVY)
box(s, 1.95, 4.03, .45, .45, GOLD, shape=S.OVAL); text(s, 1.95, 4.03, .45, .45, "↑", 16, NAVY, True, A.CENTER)
text(s, 2.9, 1.08, 5.55, .35, [[("してもらうこと　", GOLD, True), ("① 説明の文を作る　② 実習生の母国語に翻訳", WHITE, True)]], 13.5)
box(s, 2.9, 1.5, 5.55, 2.6, DEEP, GOLD); text(s, 3.1, 1.55, 5.25, 2.5, ["写真は、プラスチック部品の不良（キズ）です。", "外国人スタッフに見せる、説明の文を作ってください。", "・何が悪いか　・どうすればいいか", [("① やさしい日本語で、短い文を3つ", GOLD, True)], [("② 同じ文を、ベトナム語に翻訳", GOLD, True)]], 14.5, gap=8)
text(s, 2.9, 4.2, 5.55, .4, [[("「キズ」「ベトナム語」は、自分の会社に合わせて変える", WHITE, True)]], 14)

# 8 完成（成形と縫製の2枚。同じ形で見せる）
def lang(s, x, y, w, h, row, size, st, jp=False):
    n, fo, la, rows = row; box(s, x, y, w, h, WHITE); text(s, x + .12, y + .05, w - .2, .3, n, 13, RED, True, font=fo, lang=la)
    for i, t_ in enumerate(rows):
        yy = y + .38 + i * st; box(s, x + .1, yy + .03, .24, .24, GOLD, shape=S.OVAL); text(s, x + .1, yy + .03, .24, .24, str(i + 1), 11, NAVY, True, A.CENTER); text(s, x + .42, yy, w - .48, .3, t_, size, NAVY, jp, font=fo, lang=la)
def sheet(title, ribbon, cap, note, draw, jp, vi, th, my):
    s = slide(title, ribbon, cap, note); box(s, .6, 1.1, 7.9, 3.5, T.ACCENT_5, r=.04, name="見せる紙")
    for y, h, c, ng in ((1.25, "○ よい", RGBColor(0x1E, 0x7A, 0x46), False), (2.92, "✕ 不良", RED, True)):
        text(s, .75, y, 2.0, .35, h, 17, c, True); draw(s, .75, y + .4, ng)
    lang(s, 2.95, 1.2, 5.42, 1.4, ("やさしい日本語", None, "ja-JP", jp), 15, .33, True)
    for k, (row, z) in enumerate(((("Tiếng Việt", None, "vi-VN", vi), 10), (("ภาษาไทย", "Leelawadee UI", "th-TH", th), 10), (("မြန်မာ", "Myanmar Text", "my-MM", my), 9))): lang(s, 2.95 + k * 1.83, 2.68, 1.76, 1.82, row, z, .42)
def part(s, x, y, ng):
    box(s, x, y, 2.0, 1.05, CLOTH, shape=S.RECTANGLE); box(s, x + .25, y + .17, 1.5, .7, RGBColor(0x2B, 0x31, 0x3F), r=.15); box(s, x + .4, y + .27, .3, .1, RGBColor(0x5A, 0x63, 0x76), r=.05)
    if ng:
        for k in range(2): line(s, x + .95 + k * .1, y + .38, x + 1.3 + k * .1, y + .7, WHITE, 2.5)
        mark(s, x + .82, y + .27, .75, .55)
def sew(s, x, y, ng):
    cloth(s, x, y, 2.0, 1.05); seam(s, x + .07, y + .52, 1.86, 8, (3, 4) if ng else ())
    if ng: mark(s, x + .67, y + .23, .75, .55)
sheet("できあがり：成形のキズ", "例 1", "番号を、指でさして見せる",
 "たとえば、こんな形になります。1番、キズがあります。2番、これは不良です。3番、両手で持って、ゆっくり置いてください。母国語でも、同じ番号で書いてあります。番号を指でさせば、通訳がいなくても、同じ話ができます。携帯で見せてもいいですし、印刷して、作業する場所にはってもいいです。", part,
 ["キズが あります。", "これは 不良です。", "両手で 持って、ゆっくり おいてください。"], ["Có vết xước.", "Đây là hàng lỗi.", "Hãy cầm bằng hai tay, đặt xuống từ từ."],
 ["มีรอยขีดข่วน", "นี่คืองานเสีย", "กรุณาถือสองมือ แล้ววางช้า ๆ"], ["ခြစ်ရာ ရှိသည်။", "ဒါက ချို့ယွင်းပစ္စည်း ဖြစ်သည်။", "လက်နှစ်ဖက်ဖြင့် ကိုင်ပြီး ဖြည်းဖြည်း ချပါ။"])
sheet("できあがり：縫製の目飛び", "例 2", "写真と言葉を変えれば、どの会社でも使える",
 "縫製の会社なら、こうなります。写真と、不良の名前を変えるだけです。1番、縫い目がとんでいます。2番、これは不良です。3番、ミシンを止めて、リーダーを呼んでください。やり方は、まったく同じです。だから、どんな会社でも使えます。ただし、AIの翻訳は、まちがうこともあります。使う前に、その言葉が分かる人に、一度見てもらってください。", sew,
 ["ぬい目が とんでいます。", "これは 不良です。", "ミシンを 止めて、リーダーを よんでください。"], ["Đường may bị bỏ mũi.", "Đây là hàng lỗi.", "Hãy dừng máy và gọi trưởng nhóm."],
 ["ฝีเข็มกระโดด", "นี่คืองานเสีย", "กรุณาหยุดจักร แล้วเรียกหัวหน้า"], ["ချုပ်ရိုး ခုန်နေသည်။", "ဒါက ချို့ယွင်းပစ္စည်း ဖြစ်သည်။", "စက်ကို ရပ်ပြီး ခေါင်းဆောင်ကို ခေါ်ပါ။"])

# 9 確認
s = slide("最後に、やって見せてもらう", "一番大事", "「分かりましたか？」とは、聞かない",
 "ここが、一番大事です。「分かりましたか」とは、聞かないでください。「はい」と言って、終わってしまいます。代わりに、「やって見せてください」と言います。目の前でできたら、「いいですね」。ちがっていたら、もう一度、写真を見せます。")
box(s, .6, 1.3, 3.6, 2.9, CARD, RED); text(s, .6, 1.45, 3.6, .7, "✕", 36, RED, True, A.CENTER); text(s, .6, 2.3, 3.6, .7, "「分かりましたか？」", 20, bold=True, al=A.CENTER); text(s, .6, 3.1, 3.6, .7, "→「はい」で終わる", 16, SOFT, al=A.CENTER)
box(s, 4.5, 1.3, 3.95, 2.9, CARD, GOLD, lw=3); text(s, 4.5, 1.45, 3.95, .7, "○", 36, GOLD, True, A.CENTER); text(s, 4.5, 2.3, 3.95, .7, "「やって見せてください」", 20, GOLD, True, A.CENTER); text(s, 4.5, 3.1, 3.95, .7, "→ できたら「いいですね！」", 16, al=A.CENTER)

# 10 数える
s = slide("不良の数を、数える", "チェックシート", "紙に「正」を書くだけで、できる",
 "うまくいったかどうかは、数で見ます。難しいことは要りません。紙に、不良の名前を書いて、出たら「正」の字を書くだけです。これは、QC七つ道具の1つ、チェックシートです。一番多い不良から、1つずつ直します。この例では、キズです。次の週に数が減っていたら、伝わっています。減っていなかったら、もう一度、写真を見せて話します。数字は、例です。あなたの会社の数字で、ぜひ試してください。")
box(s, .6, 1.2, 5.3, 2.9, T.ACCENT_5, r=.04)
for k, (a, b_, c) in enumerate((("不良", "今週", "次の週"), ("キズ", "正 正 丅", "下"), ("バリ", "正", "正"), ("汚れ", "下", "丅"))):
    y = 1.3 + k * .68; hi = k == 1
    if hi: box(s, .7, y, 5.1, .62, RGBColor(0xFF, 0xE3, 0xA6), r=.04)
    text(s, .9, y, 1.5, .62, a, 18 if k else 14, NAVY, True); text(s, 2.4, y, 1.9, .62, b_, 20 if k else 14, NAVY, True); text(s, 4.4, y, 1.3, .62, c, 20 if k else 14, NAVY, True)
    if k: line(s, .8, y - .03, 5.7, y - .03, SOFT, 1)
text(s, 6.15, 1.3, 3.4, .5, "キズ", 20, bold=True, al=A.CENTER); text(s, 6.15, 1.8, 3.4, .9, [[("12", WHITE, True), (" → ", SOFT, True), ("3", GOLD, True)]], 48, al=A.CENTER); text(s, 6.15, 2.75, 3.4, .4, "減ったら、伝わっている", 17, bold=True, al=A.CENTER)
text(s, .6, 4.2, 5, .35, "※数字は例です", 12, SOFT)

# 11 まとめ
s = slide("まとめ：明日、1つだけやる", "まとめ", "まず、不良の写真を1枚とってみる",
 "まとめです。1、とる。不良の写真を、携帯で1枚とります。2、頼む。Geminiに、写真を説明する文を、やさしい日本語と、実習生の母国語で作ってもらいます。3、見せる。番号を指でさして見せて、やって見せてもらいます。1つだけ、注意があります。お客様の名前や図面、人の顔は、写真に入れないでください。会社のルールも、先に確認してください。Geminiに送る文は、概要欄にあります。")
for k, (h, a) in enumerate((("とる", ["不良の写真を、携帯で1枚とる"]), ("頼む", ["Geminiに写真を送り、説明の文を作ってもらう", "（やさしい日本語 ＋ 実習生の母国語）"]), ("見せる", ["番号を指でさして見せる", "→ やって見せてもらう"]))):
    y = 1.2 + k * .88; box(s, .6, y, 7.85, .78); box(s, .74, y + .16, .46, .46, GOLD, shape=S.OVAL); text(s, .74, y + .16, .46, .46, str(k + 1), 18, NAVY, True, A.CENTER); text(s, 1.38, y, 1.3, .78, h, 22, GOLD, True); text(s, 2.7, y, 5.65, .78, a, 16)
box(s, .6, 3.95, 7.85, .55, None, RED); text(s, .8, 3.95, 7.5, .55, [[("注意　", RED, True), ("お客様の名前・図面・人の顔は、写さない", WHITE, True)]], 16)

# 12 おわりに
def pulse(s, ids):   # 開いたら自動で、ボタンと星がくり返し大きくなったり小さくなったりする
    P = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'; n = [4]; e = ""
    for k, i in enumerate(ids):
        a, b_ = n[0] + 1, n[0] + 2; n[0] += 2
        e += (f'<p:par><p:cTn id="{a}" presetID="6" presetClass="emph" presetSubtype="0" repeatCount="indefinite" autoRev="1" fill="hold" nodeType="withEffect"><p:stCondLst><p:cond delay="{k * 150}"/></p:stCondLst><p:childTnLst>'
              f'<p:animScale><p:cBhvr><p:cTn id="{b_}" dur="600" fill="hold"/><p:tgtEl><p:spTgt spid="{i}"/></p:tgtEl></p:cBhvr><p:by x="{112000 if k < 1 else 160000}" y="{112000 if k < 1 else 160000}"/></p:animScale></p:childTnLst></p:cTn></p:par>')
    s._element.append(parse_xml(f'<p:timing {P}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
        f'<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{e}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
        '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'))
s = slide("皆さま、いかがでしたか？", "おわりに", "それでは、また次回お会いしましょう",
 "皆さま、いかがでしたでしょうか。皆さまの会社で、困っていることや、トラブルはありませんか。ぜひ、コメントで教えてください。動画にできそうな内容は、なるべく、次の動画で取り上げます。動画にするのが難しい内容は、コメントでお返事します。お返事は、時間があるときになります。すべてのコメントにお答えするのは難しいので、ご了承ください。よろしければ、チャンネル登録もお願いいたします。それでは、また次回、お会いしましょう。")
text(s, .65, 1.1, 5.8, .95, [[("困っていることや、トラブルはありませんか？", GOLD, True)], [("ぜひ、コメントで教えてください。", WHITE, True)]], 19, gap=4)
for k, (h, a) in enumerate((("動画にできそうな内容", "なるべく、次の動画で取り上げます"), ("動画にするのが難しい内容", "コメントでお返事します"))):
    y = 2.2 + k * .85; box(s, .6, y, 5.75, .75); text(s, .8, y + .06, 5.4, .3, h, 13, SOFT); text(s, .8, y + .34, 5.4, .36, "→ " + a, 17, bold=True)
text(s, .65, 3.95, 7.6, .62, ["お返事は、時間があるときになります。", "すべてのコメントにお答えするのは難しいので、ご了承ください。"], 13.5, SOFT, gap=2)
b = box(s, 6.75, 1.2, 1.95, 1.95, RED, GOLD, S.OVAL, 5, name="チャンネル登録ボタン")
q = b.text_frame; q.word_wrap = False; q.vertical_anchor = MSO_ANCHOR.MIDDLE; q.margin_left = q.margin_right = 0
for n, t_ in enumerate(("チャンネル", "登録")):
    g = q.paragraphs[0] if n == 0 else q.add_paragraph(); g.alignment = A.CENTER; r = g.add_run(); r.text = t_; r.font.size = Pt(20 if n == 0 else 26); r.font.bold = True; color(r.font.color, WHITE)
sp = b._element.spPr; old_e = sp.find(qn("a:effectLst")); sp.remove(old_e) if old_e is not None else None
sp.append(parse_xml('<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:glow rad="228600"><a:schemeClr val="accent1"><a:alpha val="55000"/></a:schemeClr></a:glow></a:effectLst>'))
stars = [box(s, *v, GOLD if k % 2 else WHITE, shape=S.STAR_4_POINT, name="きらきら") for k, v in enumerate(((6.5, 1.1, .42, .42), (8.6, 1.35, .5, .5), (8.45, 2.75, .32, .32), (6.55, 2.85, .4, .4)))]
pulse(s, [b.shape_id] + [k.shape_id for k in stars])

# 出典
s = slide("出典・参考にした資料", "出典", "くわしいリンクは、概要欄にあります",
 "このビデオで使った数字と、参考にした資料です。リンクは、概要欄にあります。")
for k, (n, a, b_) in enumerate((("2番", "43.9%（言葉が通じにくい）", "厚生労働省「令和6年 外国人雇用実態調査」2025年8月公表（『日本の人事部』の記事で確認）"),
  ("2番", "「分かりました」と不良の話", "ソフトバンク「外国人労働者が活躍できる現場へ」を参考に作成"),
  ("4番", "4.5% → 1.5%（キズの不良）", "Tebiki株式会社 導入事例「明和工業」、同社プレスリリース（PR TIMES）"),
  ("6番", "縫製の不良の種類", "QTEC「検品の基礎知識」「縫製の知識」を参考に作成"))):
    y = 1.15 + k * .73; box(s, .6, y, 7.85, .65); text(s, .75, y, .6, .65, n, 13, GOLD, True); text(s, 1.4, y + .05, 6.9, .3, a, 14, bold=True); text(s, 1.4, y + .34, 6.9, .27, b_, 10.5, SOFT)
text(s, .6, 4.12, 7.85, .5, ["絵と文は、このチャンネルで作りました。「例」と書いた数字は、説明のための数字です。", "Geminiは、Google LLCの商標です。"], 11, SOFT)

ids = p.slides._sldIdLst
for e in list(ids)[:len(old)]: p.part.drop_rel(e.rId); ids.remove(e)
for sec in p.element.findall(".//" + qn("p:extLst")): p.element.remove(sec)   # 古いスライドを指すセクション情報
p.core_properties.title = "通訳がいなくても不良の話が伝わる（SME DX & AI 第1回）"
p.save(OUT)
open(TXT, "w", encoding="utf-8").write("\n\n".join(f"【{n}】{h}\n{t}" for n, (h, t) in enumerate(script, 1)) + "\n")
print(len(script), "枚", sum(len(t) for _, t in script), "文字")
