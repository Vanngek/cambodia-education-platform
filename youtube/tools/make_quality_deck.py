"""「外国人スタッフに品質が伝わる」回の PowerPoint を作る。
使い方: python3 -I make_quality_deck.py <元の第1回pptx> <顔写真png> <出力pptx> <台本txt出力>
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
SRC, FACE, OUT, TXT = sys.argv[1:5]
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

# 1 表紙
s = p.slides.add_slide(p.slide_layouts[1]); note = "こんにちは。SME DX & AIです。今日は、外国人スタッフに、品質の話をきちんと伝える方法をお話しします。使うのは、スマートフォンと、GoogleのAI、Geminiだけです。"
ph = [h for h in s.placeholders]; ph[0].text = "外国人スタッフに\n「品質」が伝わる"; ph[1].text = "録音 → Gemini → 母国語の1枚 → 確認"
for r in [r for g in ph[0].text_frame.paragraphs for r in g.runs]: r.font.size = Pt(38)
text(s, .6, 1.05, 5.9, .35, "SME DX & AI ｜ 第1回", 14, GOLD, True)
ICON["logo"].seek(0); s.shapes.add_picture(ICON["logo"], I(7.0), I(.65), I(2.4), I(2.4)); box(s, 6.93, .58, 2.54, 2.54, None, GOLD, S.OVAL)
box(s, .6, 4.05, 4.6, .42, RED); text(s, .6, 4.05, 4.6, .42, "通訳がいない日でも、できます", 14, bold=True, al=A.CENTER)
band(s, "使うのは、スマホとGeminiだけ"); notes(s, note); script.append(("表紙", note))

# 2 問題
s = slide("こんなこと、ありませんか", "現場の困りごと", "「はい」は、「分かりました」とは限りません",
 "朝のミーティングで、「キズの不良が出ています。気をつけてください」と話しました。外国人スタッフは「はい、分かりました」と答えます。でも次の日、また同じ不良が出てしまう。こんなこと、ありませんか。まじめに聞いていても、日本語が難しくて、内容が伝わっていないことがあります。")
for x, h, a, c in ((.6, "朝のミーティング", "「キズの不良が\n出ています。\n気をつけて！」", GOLD), (3.3, "スタッフの返事", "「はい、\n分かりました」", GOLD), (6.0, "次の日", "また、\n同じキズの不良", RED)):
    box(s, x, 1.3, 2.35, 2.0, CARD, c); text(s, x, 1.42, 2.35, .35, h, 14, SOFT, al=A.CENTER); text(s, x, 1.8, 2.35, 1.4, a.split("\n"), 18, bold=True, al=A.CENTER)
for x in (3.0, 5.7): line(s, x - .02, 2.3, x + .27, 2.3, arrow=True)
text(s, .6, 3.65, 7.8, .7, [[("本当の問題は、", WHITE, True), ("「伝わったつもり」", GOLD, True), ("です", WHITE, True)]], 24)

# 3 なぜ
s = slide("なぜ、伝わらないのか", "原因は3つ", "本人の努力だけでは、解決できません",
 "伝わらない原因は、大きく3つあります。1つ目は、話し言葉が難しいこと。「治具の当たり、見といて」と言われても、外国人には分かりにくいです。2つ目は、通訳がいつもいるわけではないこと。3つ目は、話しただけで、紙に残っていないこと。あとで見直すことができません。")
for k, (ic, h, a) in enumerate((("mic", "言葉が難しい", ["「治具の当たり、", "見といて」"]), ("person", "通訳がいない", ["急な不良のとき、", "すぐに呼べない"]), ("manual", "紙に残らない", ["話しただけでは、", "見直せない"]))):
    x = .6 + k * 2.65; box(s, x, 1.3, 2.45, 2.95); icon(s, ic, x + .85, 1.45, .75); text(s, x, 2.35, 2.45, .5, h, 20, GOLD, True, A.CENTER); text(s, x, 2.95, 2.45, .9, a, 16, al=A.CENTER)

# 4 全体の流れ
s = slide("今日のやり方は、4つ", "全体の流れ", "議事録を作るだけで、終わりません",
 "そこで、今日のやり方です。1、数える。どんな不良が多いかをデータで見て、原因を考えます。2、話す。やさしい日本語で説明して、録音します。3、作る。Geminiで議事録にして、母国語の1枚にします。4、確かめる。本当に伝わったか、不良が減ったかを確認します。議事録を作って終わりではありません。品質がよくなるところまでが、目的です。")
for k, (h, a) in enumerate((("数える", ["多い不良と", "原因を見つける"]), ("話す", ["やさしい日本語で", "話して、録音"]), ("作る", ["Geminiで", "母国語の1枚に"]), ("確かめる", ["伝わったか", "減ったか"]))):
    x = .6 + k * 2.0; box(s, x, 1.35, 1.75, 2.65, CARD, GOLD if k == 2 else None); box(s, x + .55, 1.5, .65, .65, GOLD, shape=S.OVAL)
    text(s, x + .55, 1.5, .65, .65, str(k + 1), 24, NAVY, True, A.CENTER); text(s, x, 2.3, 1.75, .5, h, 22, bold=True, al=A.CENTER); text(s, x, 2.9, 1.75, .8, a, 14, SOFT, al=A.CENTER)
    if k < 3: line(s, x + 1.77, 2.65, x + 1.98, 2.65, arrow=True)

# 5 パレート図
s = slide("① 数える：どの不良が多い？", "パレート図", "全部ではなく、一番多い「キズ」から",
 "まず、数えます。使うのは、QC七つ道具のパレート図です。チェックシートで不良の数を数えて、多い順に並べます。これは架空の例ですが、全部で22件のうち、キズが12件。半分以上がキズです。全部を一度に話すと、伝わりません。だから今日は、一番多いキズの話だけをします。")
cats, v = ["キズ", "汚れ", "寸法", "その他"], [12, 5, 3, 2]; cd = CategoryChartData(); cd.categories = cats; cd.add_series("件数", v); tot = sum(v); cum = [sum(v[:i + 1]) for i in range(4)]; cd.add_series("累積の件数", cum)
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, I(.5), I(1.1), I(5.3), I(3.4), cd); gf.name = "パレート図"; ch = gf.chart
def style(ch):
    ch.has_legend = False; ch.has_title = False; ch.font.size = Pt(13); color(ch.font.color, WHITE)
    ch.value_axis.has_major_gridlines = False; ch.value_axis.visible = False; color(ch.category_axis.format.line.color, SOFT)
style(ch); ch.value_axis.maximum_scale = tot; ch.value_axis.minimum_scale = 0; ch.plots[0].gap_width = 25
b = ch.plots[0].series[0]; b.format.fill.solid(); color(b.format.fill.fore_color, BLUE); b.points[0].format.fill.solid(); color(b.points[0].format.fill.fore_color, GOLD)
b.data_labels.show_value = True; b.data_labels.number_format = '0"件"'; b.data_labels.number_format_is_linked = False; b.data_labels.position = XL_LABEL_POSITION.INSIDE_END; b.data_labels.font.size = Pt(13); b.data_labels.font.bold = True
color(b.data_labels.font.color, WHITE); b.points[0].data_label.font.size = Pt(16); b.points[0].data_label.font.bold = True; color(b.points[0].data_label.font.color, NAVY); b.points[0].data_label.position = XL_LABEL_POSITION.INSIDE_END
pa = ch._chartSpace.chart.plotArea; bar = pa.find(qn("c:barChart")); ser = bar.findall(qn("c:ser"))[1]; bar.remove(ser)
inv = ser.find(qn("c:invertIfNegative")); ser.remove(inv) if inv is not None else None
C = 'xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
frag = parse_xml
tx = ser.find(qn("c:tx")); at = list(ser).index(tx) + 1
for k, e in enumerate((f'<c:spPr {C}><a:ln w="28575"><a:solidFill><a:schemeClr val="bg1"/></a:solidFill></a:ln></c:spPr>',
  f'<c:marker {C}><c:symbol val="circle"/><c:size val="8"/><c:spPr><a:solidFill><a:schemeClr val="bg1"/></a:solidFill></c:spPr></c:marker>',
  f'<c:dLbls {C}><c:numFmt formatCode="0%" sourceLinked="0"/><c:spPr><a:noFill/></c:spPr><c:txPr><a:bodyPr/><a:p><a:pPr><a:defRPr sz="1200" b="1"><a:solidFill><a:schemeClr val="bg1"/></a:solidFill></a:defRPr></a:pPr><a:endParaRPr lang="ja-JP"/></a:p></c:txPr><c:dLblPos val="t"/><c:showLegendKey val="0"/><c:showVal val="1"/><c:showCatName val="0"/><c:showSerName val="0"/><c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>')): ser.insert(at + k, frag(e))
ln = frag(f'<c:lineChart {C}><c:grouping val="standard"/><c:varyColors val="0"/><c:marker val="1"/></c:lineChart>'); ln.insert(2, ser); ch.plots[1].series[0].smooth = False; [ln.append(copy.deepcopy(e)) for e in bar.findall(qn("c:axId"))]; bar.addnext(ln)
for i, n in enumerate(cum):   # 線のラベルは割合で書く
    d = ch.plots[1].series[0].points[i].data_label; d.position = XL_LABEL_POSITION.ABOVE; r = d.text_frame.paragraphs[0].add_run(); r.text = f"{n / tot:.0%}"; r.font.size = Pt(13); r.font.bold = True; color(r.font.color, WHITE)
ch.value_axis.maximum_scale = 25
box(s, 6.0, 1.3, 3.6, 1.9); text(s, 6.2, 1.4, 3.2, 1.7, [[("今週の不良 22件", SOFT, False)], [("キズが ", WHITE, True), ("12件", GOLD, True)], [("半分以上（55%）", WHITE, True)]], 20, gap=4)
text(s, 6.0, 3.5, 2.5, .8, ["棒＝件数", "線＝累積の割合", "※架空の例です"], 12, SOFT)

# 6 特性要因図
s = slide("① 数える：なぜキズが出る？", "特性要因図", "「だれが悪い」ではなく、「なぜ」を探す",
 "次に、なぜキズが出るのかを考えます。ここでは、特性要因図、魚の骨の図を使います。人、機械、材料、方法の4つに分けて、原因の候補を出します。大事なのは、だれが悪いかを探すのではなく、なぜ起きたかを探すことです。外国人スタッフにも聞いてみてください。現場で作業している人が、一番よく知っています。今回の例では、部品を置くときに治具に当たっている、ということが分かりました。")
line(s, .7, 2.75, 6.9, 2.75, WHITE, 4, True); box(s, 7.0, 2.3, 1.45, .9, RED); text(s, 7.0, 2.3, 1.45, .9, "キズ", 26, bold=True, al=A.CENTER)
for x, y, h, a, hi in ((1.0, 1.15, "人", "置き方を習っていない", 0), (3.9, 1.15, "機械・道具", "治具の角が硬い", 0), (1.0, 3.95, "材料", "表面がやわらかい", 0), (3.9, 3.95, "方法", "置くとき治具に当たる", 1)):
    up = y < 2; box(s, x, y, 1.5, .42, GOLD if hi else BLUE); text(s, x, y, 1.5, .42, h, 16, NAVY if hi else WHITE, True, A.CENTER)
    line(s, x + .75, y + .42 if up else y, x + 1.75, 2.75, GOLD if hi else SOFT, 2.5); ty = 1.85 if up else 3.2
    text(s, x + (1.45 if up else 1.45) + .1, ty, 2.3, .4, a, 14, GOLD if hi else WHITE, bool(hi))

# 7 やさしい日本語
s = slide("② 話す：やさしい日本語で", "話し方のコツ", "短く・はっきり・一つずつ",
 "原因が分かったら、ミーティングで話します。ここで使うのが、やさしい日本語です。コツは3つ。短く言う。はっきり言う。一つずつ言う。たとえば、「治具の当たり、見といて」は、「部品が、治具に当たっていないか、見てください」と言いかえます。「気をつけて」は、「両手で、ゆっくり置いてください」。何をするのかが、はっきり分かります。やさしい日本語で話すと、AIの文字起こしや翻訳も、まちがいが少なくなりやすいです。")
text(s, .6, 1.12, 3.5, .35, "いつもの言い方", 14, SOFT, al=A.CENTER); text(s, 4.75, 1.12, 3.65, .35, "やさしい日本語", 14, GOLD, True, A.CENTER)
for k, (a, c) in enumerate((("治具の当たり、見といて", ["部品が 治具に 当たっていないか、", "見てください"]), ("キズに気をつけて", ["両手で、ゆっくり", "置いてください"]), ("何かあったら報告して", ["キズを 見つけたら、すぐ", "リーダーに 言ってください"]))):
    y = 1.5 + k * 1.03; box(s, .6, y, 3.5, .9); text(s, .75, y, 3.2, .9, a, 16, SOFT); line(s, 4.17, y + .45, 4.65, y + .45, arrow=True); box(s, 4.75, y, 3.7, .9, CARD, GOLD); text(s, 4.9, y, 3.45, .9, c, 16, bold=True)

# 8 録音・文字起こし
s = slide("② 話す：スマホで録音する", "実際の画面", "録音の前に、「録音します」とひとこと",
 "話すときは、スマートフォンで録音します。始める前に、「あとで翻訳するために、録音します」と、みんなに伝えて、了解をとってください。終わったら、Geminiを開いて、録音のファイルを添付します。そして、「この録音を、文字にしてください」と送ります。これで、話した内容が文字になります。無料で使うなら、録音は10分より短くしておくのがおすすめです。")
box(s, .75, 1.12, 1.85, 3.5, CARD, GOLD, dash=True, r=.2, name="スマホ録画の枠"); text(s, .85, 2.3, 1.65, 1.1, ["ここに", "スマホの", "画面録画"], 14, SOFT, al=A.CENTER)
for k, (h, a) in enumerate((("録音する", "机の真ん中に置いて、短く話す"), ("Geminiに録音を添付", "「＋」から音声ファイルを選ぶ"), ("「この録音を、文字にしてください」", "と書いて送る"))):
    y = 1.2 + k * 1.1; box(s, 3.0, y, 5.45, .95); box(s, 3.15, y + .2, .55, .55, GOLD, shape=S.OVAL); text(s, 3.15, y + .2, .55, .55, str(k + 1), 20, NAVY, True, A.CENTER)
    text(s, 3.9, y + .08, 4.5, .45, h, 18, bold=True); text(s, 3.9, y + .52, 4.5, .35, a, 13, SOFT)

# 9 議事録プロンプト
def prompt(s, rows, hi):
    text(s, .6, 1.1, 7.8, .35, "Geminiへのお願いの文（コピーして使えます）", 14, GOLD, True); box(s, .6, 1.5, 7.85, 3.05, DEEP, SOFT, lw=1)
    text(s, .85, 1.6, 7.4, 2.85, [[(r, GOLD if k in hi else WHITE, k in hi)] for k, r in enumerate(rows)], 16, gap=3)
s = slide("③ 作る：品質の議事録にする", "Geminiに頼む", "「何が・なぜ・どうする・だれが」でまとめる",
 "文字になったら、続けて、議事録をお願いします。ふつうの議事録ではなく、品質のための形にするのがポイントです。どんな不良が、何件あったか。なぜ起きたか。これからどうするか。だれが、いつまでにするか。この4つでまとめてもらいます。録音にないことは書かないで、分からないことは「要確認」と書いてもらいます。AIが想像で書いてしまうのを、防ぎやすくなります。")
prompt(s, ["上の文字起こしを、品質の議事録にしてください。", "① どんな不良が、何件あったか", "② なぜ起きたか（原因）", "③ これから、どうするか（対策）", "④ だれが、いつまでにするか", "・録音にないことは、書かないでください", "・分からないことは「要確認」と書いてください"], (1, 2, 3, 4))

# 10 前後
s = slide("③ 作る：話した内容が、こうなる", "使う前と後", "長い話が、4つに整理されます",
 "左が、話した内容をそのまま文字にしたもの。右が、Geminiがまとめた議事録の例です。不良はキズが12件。原因は、部品を置くときに治具に当たること。対策は、両手でゆっくり置くことと、治具の角にゴムを貼ること。ゴムは、グエンさんが金曜日までに貼る。これなら、何をすればいいのか、すぐに分かります。")
box(s, .6, 1.2, 3.2, 3.3); text(s, .8, 1.3, 2.8, .35, "文字起こし（そのまま）", 13, SOFT, True)
text(s, .8, 1.7, 2.8, 2.7, "えーと、今週キズが12件ありました。部品を置くときに、治具に当たっていますね。なので、両手でゆっくり置いてください。あと角にゴムを貼りましょうか。グエンさん、金曜日までにお願いできますか…", 14, SOFT, va=MSO_ANCHOR.TOP)
line(s, 3.9, 2.85, 4.3, 2.85, arrow=True, w=3); box(s, 4.4, 1.2, 4.05, 3.3, CARD, GOLD)
text(s, 4.6, 1.3, 3.75, 3.1, [[("不良　", GOLD, True), ("キズ 12件", WHITE, True)], [("原因　", GOLD, True), ("置くとき、治具に当たる", WHITE, True)], [("対策　", GOLD, True), ("① 両手で、ゆっくり置く", WHITE, True)], [("　　　", GOLD, True), ("② 治具の角にゴムを貼る", WHITE, True)], [("担当　", GOLD, True), ("②グエンさん・金曜まで", WHITE, True)]], 16, gap=8)
text(s, 8.6, 1.2, 1.2, .6, ["※架空の", "例です"], 11, SOFT)

# 11 母国語プロンプト
s = slide("③ 作る：母国語の1枚にする", "Geminiに頼む", "日本語も、いっしょに残すのがコツ",
 "ここからが、今日の一番大事なところです。この議事録を、外国人スタッフのための1枚にします。「A4の紙1枚に、やさしい日本語と、ベトナム語、タイ語、ミャンマー語で書いてください」とお願いします。コツは、日本語もいっしょに残すこと。日本人のリーダーが指をさして説明できますし、スタッフの日本語の勉強にもなります。最後に、「翻訳を、もう一度やさしい日本語に戻してください」と頼むと、意味が変わっていないか、日本人でも確かめられます。")
prompt(s, ["この議事録を、現場にはる紙（A4・1枚）にしてください。", "・やさしい日本語、ベトナム語、タイ語、ミャンマー語で", "・4つの短い文にする（1文に、することは1つ）", "・番号をつけて、同じ番号は同じ意味にする", "・日本語には、ふりがなをつける", "続けて：", "「翻訳を、もう一度やさしい日本語に戻してください」"], (1, 6))

# 12 完成例
s = slide("③ 作る：完成した1枚", "印刷してはる", "同じ番号を、指でさして説明できます",
 "完成した1枚の例です。1番、キズが12個ありました。2番、部品を置くとき、治具に当たります。3番、両手で、ゆっくり置いてください。4番、キズを見たら、すぐリーダーに言ってください。4つの言葉が、同じ番号でならんでいます。これを印刷して、ミーティングで配ったり、作業場所にはったりします。通訳がいなくても、番号を指でさせば、同じ内容をみんなで確認できます。")
L = [("やさしい日本語", None, "ja-JP", ["キズが 12こ ありました。", "部品を おくとき、治具に 当たります。", "両手で、ゆっくり おいてください。", "キズを 見たら、すぐ リーダーに 言ってください。"]),
 ("Tiếng Việt", None, "vi-VN", ["Có 12 sản phẩm bị xước.", "Khi đặt xuống, linh kiện va vào đồ gá.", "Hãy đặt bằng hai tay, thật chậm.", "Nếu thấy vết xước, hãy báo ngay cho trưởng nhóm."]),
 ("ภาษาไทย", "Leelawadee UI", "th-TH", ["พบชิ้นงานเป็นรอย 12 ชิ้น", "ตอนวาง ชิ้นงานไปกระแทกกับจิ๊ก", "กรุณาวางช้า ๆ ด้วยสองมือ", "ถ้าพบรอย ให้แจ้งหัวหน้าทันที"]),
 ("မြန်မာ", "Myanmar Text", "my-MM", ["ခြစ်ရာပါသော ပစ္စည်း 12 ခု ရှိခဲ့သည်။", "ချသည့်အခါ ပစ္စည်းက ဂျစ် (jig) ကို ထိမိသည်။", "လက်နှစ်ဖက်ဖြင့် ဖြည်းဖြည်း ချပါ။", "ခြစ်ရာတွေ့လျှင် ခေါင်းဆောင်ကို ချက်ချင်း ပြောပါ။"])]
box(s, .6, 1.08, 7.9, 3.6, T.ACCENT_5, r=.04, name="印刷する紙")
for k, (h, fo, la, rows) in enumerate(L):
    x, y = .72 + (k % 2) * 3.88, 1.17 + (k // 2) * 1.74; box(s, x, y, 3.78, 1.68, WHITE)
    text(s, x + .12, y + .05, 3.5, .3, h, 13, RED, True, font=fo, lang=la)
    for n, r in enumerate(rows):
        yy = y + .36 + n * .32; box(s, x + .1, yy + .04, .22, .22, GOLD, shape=S.OVAL); text(s, x + .1, yy + .04, .22, .22, str(n + 1), 10, NAVY, True, A.CENTER)
        text(s, x + .38, yy, 3.37, .31, r, 10 if k in (0, 2) else 9.5, NAVY, k == 0, font=fo, lang=la)

# 13 確認
s = slide("④ 確かめる：本当に伝わった？", "一番大事", "「分かりましたか？」と聞かない",
 "紙を配ったら、終わり、ではありません。伝わったかどうかを確かめます。このとき、「分かりましたか」と聞かないでください。ほとんどの人が「はい」と答えてしまいます。代わりに、「何をしますか」と聞いて、自分の言葉で言ってもらいます。そして、「やって見せてください」とお願いします。できていたら、「いいですね」とほめる。ちがっていたら、もう一度、紙の番号をさして、いっしょに確認します。")
box(s, .6, 1.25, 2.9, 3.1, CARD, RED); text(s, .6, 1.4, 2.9, .5, "✕ 聞かない", 18, RED, True, A.CENTER); text(s, .6, 2.1, 2.9, 1.6, ["「分かりましたか？」", "　", "→「はい」で終わる"], 18, al=A.CENTER)
for k, (h, a) in enumerate((("「何をしますか？」", "自分の言葉で、言ってもらう"), ("「やって見せてください」", "目の前で、やってもらう"), ("「いいですね！」", "ちがうときは、番号をさして もう一度"))):
    y = 1.25 + k * 1.05; box(s, 3.75, y, 4.7, .95, CARD, GOLD); text(s, 3.95, y + .08, 4.4, .45, h, 19, GOLD, True); text(s, 3.95, y + .52, 4.4, .35, a, 14)

# 14 効果
s = slide("④ 確かめる：不良は減った？", "グラフ", "減っていなければ、原因をもう一度考える",
 "最後に、不良が減ったかを確かめます。同じチェックシートで、毎週数えて、グラフにします。これも架空の例です。紙をはって、やり方を変えたあとに、数が減っていれば、対策に効果があったと考えられます。もし減っていなければ、原因がちがうのかもしれません。もう一度、魚の骨の図に戻って考えます。グラフは、言葉が分からなくても伝わります。外国人スタッフにも、ぜひ見せてあげてください。")
cd = CategoryChartData(); cd.categories = ["1週目", "2週目", "3週目", "4週目"]; cd.add_series("キズの件数", (12, 11, 5, 3))
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, I(.5), I(1.15), I(5.6), I(3.4), cd); gf.name = "キズの件数の折れ線グラフ"; ch = gf.chart; style(ch); ch.value_axis.minimum_scale = 0; ch.value_axis.maximum_scale = 15
b = ch.plots[0].series[0]; b.smooth = False; color(b.format.line.color, GOLD); b.format.line.width = Pt(4); b.marker.size = 12; b.marker.format.fill.solid(); color(b.marker.format.fill.fore_color, GOLD)
d = b.data_labels; d.show_value = True; d.position = XL_LABEL_POSITION.ABOVE; d.number_format = '0"件"'; d.number_format_is_linked = False; d.font.size = Pt(18); d.font.bold = True; color(d.font.color, WHITE)
k = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(3.3), I(1.25), I(3.3), I(4.15)); color(k.line.color, RED); k.line.width = Pt(2); k.line.dash_style = MSO_LINE.DASH; text(s, 3.4, 1.2, 2.2, .35, "ここで対策した", 14, bold=True)
box(s, 6.3, 1.35, 3.3, 1.75); text(s, 6.5, 1.42, 2.95, 1.6, [[("減った", GOLD, True), (" → 続ける", WHITE, True)], [("減らない", GOLD, True), (" → 原因を", WHITE, True)], [("　もう一度考える", WHITE, True)]], 18, gap=5)
text(s, 6.3, 3.3, 2.2, .3, "※架空の例です", 12, SOFT)

# 15 注意
s = slide("注意してほしいこと", "3つだけ", "翻訳は、必ず人が確認してから使う",
 "注意してほしいことが、3つあります。1つ目、録音する前に、必ずみんなの了解をとること。2つ目、お客様の名前や、図面などの社外秘は、会社のルールを確認してから使うこと。3つ目、AIの翻訳は、まちがうことがあります。はる前に、その言葉が分かる人に、見てもらってください。とくに、安全に関わる内容は、AIだけに任せないでください。")
for k, (ic, h, a) in enumerate((("person", "了解をとる", ["録音する前に", "全員に伝える"]), ("lock", "社外秘に注意", ["会社のルールを", "先に確認する"]), ("eye", "人が確認する", ["その言葉が分かる", "人に見てもらう"]))):
    x = .6 + k * 2.65; box(s, x, 1.3, 2.45, 2.95); icon(s, ic, x + .85, 1.45, .75); text(s, x, 2.35, 2.45, .5, h, 20, GOLD, True, A.CENTER); text(s, x, 2.95, 2.45, .9, a, 16, al=A.CENTER)

# 16 まとめ
s = slide("まとめ", "今日の4つ", "まずは、一番多い不良を1つだけ",
 "今日のまとめです。数える、話す、作る、確かめる。この4つで、外国人スタッフに品質の話が伝わりやすくなります。まずは、一番多い不良を1つだけ選んで、明日のミーティングで試してみてください。Geminiへのお願いの文は、概要欄に貼っておきます。役に立ったと思ったら、チャンネル登録をお願いします。みなさんの現場の困りごとも、ぜひコメントで教えてください。それでは、また次回。")
for k, (h, a) in enumerate((("数える", "パレート図で、一番多い不良を1つ選ぶ"), ("話す", "やさしい日本語で話して、録音する"), ("作る", "Geminiで議事録 → 母国語の1枚に"), ("確かめる", "やって見せてもらう・グラフで見る"))):
    y = 1.2 + k * .64; box(s, .6, y, 7.85, .55); box(s, .7, y + .06, .43, .43, GOLD, shape=S.OVAL); text(s, .7, y + .06, .43, .43, str(k + 1), 16, NAVY, True, A.CENTER); text(s, 1.3, y, 1.4, .55, h, 19, GOLD, True); text(s, 2.75, y, 5.6, .55, a, 16)
box(s, .6, 3.95, 2.5, .5, RED); text(s, .6, 3.95, 2.5, .5, "チャンネル登録", 17, bold=True, al=A.CENTER); text(s, 3.3, 3.95, 5.1, .5, "困りごとを、コメントで教えてください", 15, SOFT)

ids = p.slides._sldIdLst
for e in list(ids)[:len(old)]: p.part.drop_rel(e.rId); ids.remove(e)
for sec in p.element.findall(".//" + qn("p:extLst")): p.element.remove(sec)   # 古いスライドを指すセクション情報
p.core_properties.title = "外国人スタッフに品質が伝わる（SME DX & AI 第1回）"
p.save(OUT)
open(TXT, "w", encoding="utf-8").write("\n\n".join(f"【{n}】{h}\n{t}" for n, (h, t) in enumerate(script, 1)) + "\n")
print(len(script), "枚", sum(len(t) for _, t in script), "文字")
