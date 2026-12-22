"""スライド1に話している人のビデオ枠と字幕の帯を作り、PPTX と 1920x1080 の MP4 を書き出す。

使い方: python3 -I make_slide_talk.py <入力pptx> <顔ビデオmp4> <字幕srt> <作業フォルダ> <出力名> [文字txt]
文字txt: 4行 = 左上の表示 / 題名1行目 / 題名2行目 / 説明
"""
import glob, subprocess, sys
from lxml import etree
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

src, face, srt, work, name = sys.argv[1:6]
TEXT = open(sys.argv[6], encoding='utf-8').read().split('\n')[:4] if len(sys.argv) > 6 else None
FX, FY, FW, FH = 6.3, 0.27, 3.2, 4.27          # 顔の枠（インチ, 3:4）
BY = 4.75                                        # 字幕の帯の上の位置
GOLD, BAND = RGBColor(0xF2, 0xB3, 0x3D), RGBColor(0x05, 0x0C, 0x1C)
run = lambda *c: subprocess.run(c, check=True)

run("ffmpeg", "-v", "error", "-y", "-i", face, "-vf", "scale=720:960", "-c:v", "libx264", "-preset", "veryfast",
    "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", f"{work}/face720.mp4")
run("ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", f"{work}/face720.mp4", "-frames:v", "1", f"{work}/poster.png")

def place(s, x, y, w, h):
    s.left, s.top, s.width, s.height = (Inches(v) for v in (x, y, w, h))

def build(with_video, out):
    p = Presentation(src)
    s = p.slides[0]
    by = {}
    for h in s.shapes: by.setdefault(h.name, []).append(h)
    place(by["channel logo"][0], 0.6, 0.42, 0.72, 0.72)
    place(by["logo ring"][0], 0.57, 0.39, 0.78, 0.78)
    place(by["series label"][0], 1.52, 0.6, 4.4, 0.35)
    title, sub = by["Text 0"]
    place(title, 0.6, 1.4, 5.4, 1.6); place(sub, 0.6, 3.12, 5.4, 0.5)
    place(by["tagline pill"][0], 0.6, 3.92, 4.6, 0.42); place(by["Text 5"][0], 0.6, 3.92, 4.6, 0.42)
    if TEXT:
        by["series label"][0].text_frame.paragraphs[0].runs[0].text = TEXT[0]
        for para, v in zip(title.text_frame.paragraphs, TEXT[1:3]):
            para.runs[0].text = v; para.runs[0].font.size = Pt(34)
        sub.text_frame.paragraphs[0].runs[0].text = TEXT[3]
    b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(BY), p.slide_width, p.slide_height - Inches(BY))
    b.name = "字幕の帯"; b.fill.solid(); b.fill.fore_color.rgb = BAND; b.line.fill.background(); b.shadow.inherit = False
    if with_video:
        m = s.shapes.add_movie(f"{work}/face720.mp4", *(Inches(v) for v in (FX, FY, FW, FH)),
                               poster_frame_image=f"{work}/poster.png", mime_type="video/mp4")
        m.name = "顔のビデオ"
        g = m._element.spPr.find(qn("a:prstGeom")); g.set("prst", "roundRect")
        av = g.find(qn("a:avLst"))
        if av is None: av = etree.SubElement(g, qn("a:avLst"))
        gd = etree.SubElement(av, qn("a:gd")); gd.set("name", "adj"); gd.set("fmla", "val 6000")
        ln = etree.SubElement(m._element.spPr, qn("a:ln")); ln.set("w", "38100")
        etree.SubElement(etree.SubElement(ln, qn("a:solidFill")), qn("a:srgbClr")).set("val", str(GOLD))
    p.save(out)

build(True, f"{work}/{name}.pptx")
build(False, f"{work}/bg.pptx")
soffice = glob.glob("/root/.claude/skills/synced/*/pptx/scripts/office/soffice.py")[0]
subprocess.run(["python3", soffice, "--headless", "--convert-to", "pdf", "--outdir", work, f"{work}/bg.pptx"], check=True, stdout=subprocess.DEVNULL)
run("pdftoppm", "-f", "1", "-l", "1", "-png", "-scale-to-x", "1920", "-scale-to-y", "1080", "-singlefile", f"{work}/bg.pdf", f"{work}/bg")

K = 192
x, y, w, h = (round(v * K / 2) * 2 for v in (FX, FY, FW, FH))
A = 4
def rr(size, box, r, **k):
    im = Image.new(k.pop("mode"), (size[0] * A, size[1] * A), 0)
    ImageDraw.Draw(im).rounded_rectangle([v * A for v in box], r * A, **k)
    return im.resize(size, Image.LANCZOS)
r = round(w * 0.06)
rr((w, h), (0, 0, w - 1, h - 1), r, mode="L", fill=255).save(f"{work}/mask.png")
rr((1920, 1080), (x - 3, y - 3, x + w + 2, y + h + 2), r + 3, mode="RGBA", outline=(0xF2, 0xB3, 0x3D, 255), width=7 * A).save(f"{work}/ring.png")

def t(v): hh, mm, ss = v.replace(",", ".").split(":"); return f"{int(hh)}:{mm}:{float(ss):05.2f}"
ev = []
for blk in open(srt, encoding="utf-8").read().strip().split("\n\n"):
    L = blk.split("\n"); a, b = L[1].split(" --> ")
    ev.append(f"Dialogue: 0,{t(a)},{t(b)},C,,0,0,0,,{{\\an5\\pos(960,{round((BY * K + 1080) / 2)})}}{''.join(L[2:])}")
open(f"{work}/wide.ass", "w", encoding="utf-8").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Noto Sans CJK JP,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,20,20,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
run("ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "25", "-i", f"{work}/bg.png", "-i", face,
    "-loop", "1", "-framerate", "25", "-i", f"{work}/mask.png", "-loop", "1", "-framerate", "25", "-i", f"{work}/ring.png", "-filter_complex",
    f"[1:v]scale={w}:{h}:flags=lanczos,format=rgba[f];[2:v]format=gray[m];[f][m]alphamerge[fa];[0:v][fa]overlay={x}:{y}:shortest=1[a];"
    f"[a][3:v]overlay=0:0:shortest=1,ass={work}/wide.ass,format=yuv420p[v]",
    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
    "-movflags", "+faststart", "-shortest", f"{work}/{name}.mp4")
