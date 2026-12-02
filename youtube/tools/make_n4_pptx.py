"""N4文法30 をアニメーション付きパワーポイントにする（授業・チェック用）。

Usage: python3 -I youtube/tools/make_n4_pptx.py youtube/slides/N4文法30.pptx
- 文法1つにつき「説明」と「クイズ」の2枚。クリックするたびに、つくりかたが1ステップずつ出る。
- ノートには AivisSpeech と同じナレーション文を入れる。
"""
import os, sys
from copy import deepcopy

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from n4_grammar30_data import ITEMS, PAIRS  # noqa: E402
from n4_grammar30_form import FORMS  # noqa: E402
from make_n4_narration import line_for  # noqa: E402

FONT = "Yu Gothic"
NAVY, ORANGE, GREEN, RED = "1F3A5F", "E8792B", "2A9D63", "D64545"
GRAY, LIGHT, CARD, WHITE = "6B7785", "C9D3DE", "EEF3F8", "FFFFFF"
W, H = 13.333, 7.5


def rgb(h):
    return RGBColor.from_string(h)


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(W), Inches(H)
        self.blank = self.prs.slide_layouts[6]

    def slide(self, bg=WHITE, notes=""):
        s = self.prs.slides.add_slide(self.blank)
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = rgb(bg)
        if notes:
            s.notes_slide.notes_text_frame.text = notes
        s.anim = []  # [[shape, ...] per click]
        return s


def box(s, x, y, w, h, text="", size=24, color=NAVY, bold=False, align=PP_ALIGN.LEFT, fill=None, line=None,
        shape=MSO_SHAPE.RECTANGLE, name=None, anchor=MSO_ANCHOR.MIDDLE, runs=None, margin=0.08, radius=None):
    sp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sp.adjustments[0] = radius
    if fill:
        sp.fill.solid(); sp.fill.fore_color.rgb = rgb(fill)
    else:
        sp.fill.background()
    if line:
        sp.line.color.rgb = rgb(line); sp.line.width = Pt(2)
    else:
        sp.line.fill.background()
    sp.shadow.inherit = False
    if name:
        sp.name = name
    tf = sp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    lines = runs if runs is not None else [[(text, {})]]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        for t, o in ln:
            r = p.add_run()
            r.text = t
            f = r.font
            f.size = Pt(o.get("size", size)); f.bold = o.get("bold", bold)
            f.color.rgb = rgb(o.get("color", color))
            f.name = FONT
            rpr = r._r.get_or_add_rPr()
            ea = rpr.find(qn("a:ea"))
            if ea is None:
                ea = etree.SubElement(rpr, qn("a:ea"))
            ea.set("typeface", FONT)
    return sp


def xmark(s, x, y, w, h):
    lines = []
    for (x1, y1, x2, y2) in [(x, y, x + w, y + h), (x, y + h, x + w, y)]:
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        c.line.color.rgb = rgb(RED); c.line.width = Pt(6)
        lines.append(c)
    return lines


def tw(text, size):
    """だいたいの文字幅（インチ）。全角=1、半角・スペース=0.5。"""
    n = sum(0.5 if ord(ch) < 0x2000 else 1 for ch in text)
    return n * size / 72


# ---------------------------------------------------------------- slides

def title_slide(d):
    s = d.slide(NAVY, line_for("title")[1] + "\n\n" + line_for("howto")[1])
    box(s, 0.8, 1.6, 11.7, 0.6, "Nippon No Omoi", 22, LIGHT)
    box(s, 0.8, 2.3, 11.7, 1.4, "JLPT N4 よく出る文法30", 60, WHITE, True)
    box(s, 0.8, 3.8, 11.7, 0.7, "つくりかたを 1ステップずつ チェック！", 28, ORANGE, True)
    box(s, 0.8, 5.4, 11.7, 1.0, runs=[[("① 説明 → ② クイズ（5秒で考えよう）→ ③ こたえ", {})],
                                      [("クリックで 次の ステップが 出ます", {"size": 18, "color": LIGHT})]],
        size=22, color=WHITE)


def section_slide(d, a, b):
    s = d.slide(NAVY, line_for(f"section:{a}-{b}")[1])
    box(s, 0.8, 2.4, 11.7, 1.6, f"No.{a} 〜 No.{b}", 66, WHITE, True, PP_ALIGN.CENTER)
    names = [it[0] for it in ITEMS[a - 1:b]]
    box(s, 1.3, 4.3, 10.7, 1.6, runs=[[("　".join(names[:5]), {})], [("　".join(names[5:]), {})]], size=20,
        color=LIGHT, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP)


def header(s, i, label, label_color):
    box(s, 0.6, 0.45, 0.95, 0.95, str(i + 1), 34, WHITE, True, PP_ALIGN.CENTER, fill=NAVY, shape=MSO_SHAPE.OVAL,
        margin=0)
    box(s, 11.0, 0.55, 1.75, 0.6, label, 18, WHITE, True, PP_ALIGN.CENTER, fill=label_color,
        shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5, margin=0)


def form_row(s, y, row, size):
    keep, strike, change, plus, result = row
    parts = []  # (kind, text, width)
    pad = 0.35
    parts.append(("keep", keep, tw(keep, size) + pad))
    if strike:
        parts.append(("strike", strike, tw(strike, size) + pad))
    if change:
        parts.append(("change", change, tw(change, size) + pad))
    if plus:
        parts.append(("plus", "＋ " + plus, tw("＋ " + plus, size) + pad))
    parts.append(("arrow", "→", tw("→", size) + 0.2))
    parts.append(("result", result, tw(result, size) + pad + 0.2))
    gap = 0.12
    total = sum(p[2] for p in parts) + gap * (len(parts) - 1)
    x = 0.6 + (12.1 - total) / 2
    h = size / 72 + 0.35
    clicks, base = [], []
    for kind, text, w in parts:
        if kind == "keep":
            sp = box(s, x, y, w, h, text, size, NAVY, True, PP_ALIGN.CENTER, fill=WHITE, line=LIGHT,
                     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15, margin=0)
            base.append(sp)
        elif kind == "strike":
            sp = box(s, x, y, w, h, text, size, GRAY, True, PP_ALIGN.CENTER, fill=WHITE, line=LIGHT,
                     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15, margin=0)
            base.append(sp)
            clicks.append(base)
            clicks.append(xmark(s, x + 0.1, y + 0.06, w - 0.2, h - 0.12))
        elif kind == "change":
            if not strike:
                clicks.append(base)
            clicks.append([box(s, x, y, w, h, text, size, WHITE, True, PP_ALIGN.CENTER, fill=ORANGE,
                               shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15, margin=0)])
        elif kind == "plus":
            if not strike and not change:
                clicks.append(base)
            clicks.append([box(s, x, y, w, h, text, size, GREEN, True, PP_ALIGN.CENTER, fill="E6F4EC",
                               line=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15, margin=0)])
        elif kind == "arrow":
            arrow = box(s, x, y, w, h, text, size, GRAY, True, PP_ALIGN.CENTER, margin=0)
        else:
            clicks.append([arrow, box(s, x, y, w, h, text, size, WHITE, True, PP_ALIGN.CENTER, fill=GREEN,
                                      shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15, margin=0)])
        x += w + gap
    return clicks


def row_size(row, start):
    keep, strike, change, plus, result = row
    texts = [keep, strike, change, "＋ " + plus if plus else "", "→", result]
    size = start
    while size > 22:
        total = sum(tw(t, size) + 0.35 for t in texts if t) + 0.2 + 0.12 * 5
        if total <= 11.6:
            break
        size -= 2
    return size


def explain_slide(d, i):
    g, mean, en, ex, *_ = ITEMS[i]
    rule, rows = FORMS[i]
    s = d.slide(WHITE, line_for(f"explain:{i}")[1])
    header(s, i, "せつめい", NAVY)
    box(s, 1.75, 0.35, 9.1, 0.8, g, 40, NAVY, True)
    box(s, 1.75, 1.1, 9.1, 0.5, runs=[[(mean, {"size": 22, "color": NAVY}), ("　" + en, {"size": 16, "color": GRAY})]])
    box(s, 0.6, 1.85, 12.1, 3.35, fill=CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    box(s, 0.85, 1.98, 2.0, 0.45, "つくりかた", 18, ORANGE, True)
    rule_sp = box(s, 0.85, 2.42, 11.6, 0.6, rule, 24, NAVY, True)
    s.anim.append([rule_sp])
    size = min(row_size(r, 38 if len(rows) == 1 else 34) for r in rows)
    ys = [3.35] if len(rows) == 1 else [3.08, 4.1]
    for y, row in zip(ys, rows):
        s.anim.extend(form_row(s, y, row, size))
    ex_sp = box(s, 0.6, 5.45, 12.1, 1.55, runs=[[("れいぶん", {"size": 18, "color": ORANGE, "bold": True})],
                                                 [(ex, {"size": 28, "color": NAVY, "bold": True})]],
                fill=WHITE, line=LIGHT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, margin=0.25,
                anchor=MSO_ANCHOR.MIDDLE)
    s.anim.append([ex_sp])


def quiz_slide(d, i):
    g, mean, en, ex, quiz, choices, ans, tip = ITEMS[i]
    notes = line_for(f"quiz:{i}")[1].replace("（5秒カウントダウン：声なしでOK）", "（5秒 待つ）") + "\n" + line_for(f"answer:{i}")[1]
    s = d.slide(WHITE, notes)
    header(s, i, "クイズ", ORANGE)
    box(s, 1.75, 0.45, 9.1, 0.8, "（　　）に 入るのは どれ？", 26, GRAY, True)
    qsize = 34 if tw(quiz, 34) < 11.3 else 30
    box(s, 0.8, 1.55, 11.7, 1.45, quiz, qsize, NAVY, True, anchor=MSO_ANCHOR.MIDDLE)
    marks = "①②③"
    hl = None
    for k, c in enumerate(choices):
        y = 3.3 + k * 1.0
        box(s, 0.8, y, 6.6, 0.82, f"{marks[k]}  {c}", 28, NAVY, True, fill=CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
            radius=0.2, margin=0.3)
        if k == ans:
            hl = box(s, 0.8, y, 6.6, 0.82, f"{marks[k]}  {c}", 28, WHITE, True, fill=GREEN,
                     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2, margin=0.3)
    tip_runs = [[("こたえ  " + marks[ans], {"size": 26, "color": GREEN, "bold": True})]]
    for t in tip.split("\n"):
        tip_runs.append([(t, {"size": 20, "color": NAVY, "bold": True})])
    tip_runs.append([("", {"size": 8})])
    tip_runs.append([("つくりかた", {"size": 16, "color": ORANGE, "bold": True})])
    tip_runs.append([(FORMS[i][0], {"size": 17, "color": NAVY})])
    card = box(s, 7.75, 3.3, 4.95, 2.82, runs=tip_runs, fill="E6F4EC", shape=MSO_SHAPE.ROUNDED_RECTANGLE,
               radius=0.08, margin=0.25, anchor=MSO_ANCHOR.TOP)
    s.anim.append([hl, card])


def pairs_intro(d):
    s = d.slide(NAVY, line_for("pairs_intro")[1])
    box(s, 0.8, 2.5, 11.7, 1.4, "まちがえやすい ペア", 56, WHITE, True, PP_ALIGN.CENTER)
    box(s, 0.8, 3.9, 11.7, 0.8, "さいごに、にている 文法を くらべよう", 26, ORANGE, True, PP_ALIGN.CENTER)


def pair_slide(d, k):
    title, lines = PAIRS[k]
    s = d.slide(WHITE, line_for(f"pair:{k}")[1])
    box(s, 0.6, 0.45, 12.1, 0.9, title, 36, NAVY, True)
    n = len(lines)
    gap, top = 0.25, 1.75
    h = (7.0 - top - gap * (n - 1)) / n
    h = min(h, 1.5)
    for j, ln in enumerate(lines):
        left, _, right = ln.partition("→")
        sp = box(s, 0.6, top + j * (h + gap), 12.1, h,
                 runs=[[(left.strip(), {"size": 30, "color": NAVY, "bold": True}),
                        ("  →  ", {"size": 28, "color": ORANGE, "bold": True}),
                        (right.strip(), {"size": 26, "color": NAVY})]],
                 fill=CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12, margin=0.35)
        s.anim.append([sp])


def outro(d):
    s = d.slide(NAVY, line_for("outro")[1])
    box(s, 0.8, 2.2, 11.7, 1.4, "おつかれさまでした！", 56, WHITE, True, PP_ALIGN.CENTER)
    box(s, 0.8, 3.8, 11.7, 1.5, runs=[[("まちがえた 文法は もう一度 見よう", {})],
                                      [("チャンネル登録 ＆ 結果を コメントで 教えてね", {"color": ORANGE})]],
        size=26, color=WHITE, align=PP_ALIGN.CENTER, bold=True)


# ---------------------------------------------------------------- animation

P = "http://schemas.openxmlformats.org/presentationml/2006/main"


def add_timing(slide):
    if not slide.anim:
        return
    ids = iter(range(3, 10_000))
    clicks = []
    spids = []
    for grp in slide.anim:
        effs = []
        for j, sh in enumerate(grp):
            sid = sh.shape_id
            spids.append(sid)
            node = "clickEffect" if j == 0 else "withEffect"
            effs.append(f'''<p:par><p:cTn id="{next(ids)}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" nodeType="{node}">
<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
<p:set><p:cBhvr><p:cTn id="{next(ids)}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>
<p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>
<p:to><p:strVal val="visible"/></p:to></p:set>
<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{next(ids)}" dur="400"/><p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl></p:cBhvr></p:animEffect>
</p:childTnLst></p:cTn></p:par>''')
        clicks.append(f'''<p:par><p:cTn id="{next(ids)}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>
<p:par><p:cTn id="{next(ids)}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{"".join(effs)}</p:childTnLst></p:cTn></p:par>
</p:childTnLst></p:cTn></p:par>''')
    bld = "".join(f'<p:bldP spid="{sid}" grpId="0" animBg="1"/>' for sid in spids
                  if slide.shapes._spTree.xpath(f'.//p:sp/p:nvSpPr/p:cNvPr[@id="{sid}"]'))
    xml = f'''<p:timing xmlns:p="{P}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(clicks)}</p:childTnLst></p:cTn>
<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>
</p:childTnLst></p:cTn></p:par></p:tnLst>{f"<p:bldLst>{bld}</p:bldLst>" if bld else ""}</p:timing>'''
    el = etree.fromstring(xml)
    sld = slide._element
    clr = sld.find(qn("p:clrMapOvr"))
    (clr if clr is not None else sld.find(qn("p:cSld"))).addnext(el)


def main(out):
    d = Deck()
    title_slide(d)
    for a in (1, 11, 21):
        section_slide(d, a, a + 9)
        for i in range(a - 1, a + 9):
            explain_slide(d, i)
            quiz_slide(d, i)
    pairs_intro(d)
    for k in range(len(PAIRS)):
        pair_slide(d, k)
    outro(d)
    for s in d.prs.slides:
        add_timing(s)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    d.prs.save(out)
    print(out, len(d.prs.slides), "slides")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "youtube/slides/N4文法30.pptx")
