"""本編を紹介する縦長のショート（1080x1920）を作る。

使い方: python3 -I make_short.py <作業フォルダ> <実演の録画mp4> <サムネイルjpg> <出力mp4>
作業フォルダに a37.wav（声）、m37.mp4（move_mouth.py の顔）、kizu_ng.png、sheet.png があること。
"""
import subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
W, REC, TH, OUT = sys.argv[1:5]; FPS = 25
N, C, G, R, K = (9, 24, 52), (21, 42, 80), (242, 179, 61), (224, 40, 44), (24, 150, 70)
FT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; F = lambda z: ImageFont.truetype(FT, z, index=0)
S = [0, 6.35, 9.8, 12.95, 17.25, 19.65, 22.65]   # 場面の始まり（秒）
CAP = [(0, "「分かりました」と言ったのに"), (2.0, "また同じ不良"), (3.85, "こんなこと、ありませんか？"), (6.4, "通訳がいない会社でも"), (8.0, "携帯で伝えられます"), (9.85, "不良の写真をとって"), (11.36, "Geminiに送ります"),
       (12.96, "すると、やさしい日本語と"), (15.12, "ベトナム語の説明が出ます"), (17.28, "写真つきのマニュアルも、作れます"), (19.68, "実習生に見せて"), (21.04, "やって見せてもらいましょう"), (22.64, "まずは無料版で、試せます"), (24.9, "やり方は、本編の動画で"), (27.04, "全部見せています")]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{W}/a37.wav"], capture_output=True, text=True).stdout); T = int(dur * FPS)
def grab(t):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", REC, "-frames:v", "1", "-vf", "scale=1184:2560:flags=lanczos,unsharp=5:5:.6", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (1184, 2560), p)
def cut(im, x0, y0, x1, y1, w): b = im.crop([round(v * 4) for v in (x0, y0, x1, y1)]); return b.resize((w, round(w * (y1 - y0) / (x1 - x0))), Image.LANCZOS)
def rnd(im, p, xy, rad, col=G, w=8):
    m = Image.new("L", p.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, p.width - 1, p.height - 1), rad, fill=255); im.paste(p, xy, m)
    ImageDraw.Draw(im).rounded_rectangle((xy[0], xy[1], xy[0] + p.width, xy[1] + p.height), rad, outline=col, width=w)
def head(d, a, b, n=None):
    for i, (s, c) in enumerate(((a, "white"), (b, G))):
        z = 128
        while d.textlength(s, font=F(z)) > 930: z -= 4
        d.text((540, 265 + i * 150), s, font=F(z), fill=c, anchor="mm")
ASK, ANS, PDF = grab(99.5), grab(106), grab(256); NG = Image.open(f"{W}/kizu_ng.png").convert("RGB"); sh = Image.open(f"{W}/sheet.png").convert("RGB"); u = sh.width / 1500
SHT = sh.crop([round(v * u) for v in (62, 419, 1438, 1436)]).resize((960, 709), Image.LANCZOS); THM = Image.open(TH).convert("RGB").resize((960, 540), Image.LANCZOS)
ask, ans = cut(ASK, 5, 150, 291, 395, 960), cut(ANS, 5, 131, 291, 376, 960); q = 960 / 286
cap = cv2.VideoCapture(f"{W}/m37.mp4"); FC = []
while True:
    ok, f = cap.read()
    if not ok: break
    FC.append(Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)))
def circ(im, f, cx, cy, r):
    p = f.resize((2 * r, 2 * r), Image.LANCZOS); m = Image.new("L", (4 * r, 4 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 4 * r - 1, 4 * r - 1), fill=255); im.paste(p, (cx - r, cy - r), m.resize((2 * r, 2 * r)))
    ImageDraw.Draw(im).ellipse((cx - r, cy - r, cx + r, cy + r), outline=G, width=10)
def pop(t, t0): return min(1, max(0, (t - t0) / .16))
def frame(i, k, t):
    im = Image.new("RGB", (1080, 1920), N); d = ImageDraw.Draw(im); f = FC[min(i, len(FC) - 1)]
    if k == 0:
        d.rounded_rectangle((70, 200, 1010, 420), 60, fill="white"); d.polygon([(230, 415), (330, 415), (220, 490)], fill="white"); d.text((540, 306), "「分かりました！」", font=F(112), fill=N, anchor="mm")
        s = 1 + .05 * t / 6.35; w = round(960 * s); p = ImageOps.fit(NG, (w, round(620 * s)), Image.LANCZOS); a = (p.width - 960) // 2; b = (p.height - 620) // 2; rnd(im, p.crop((a, b, a + 960, b + 620)), (60, 760), 36, R, 14)
        e = pop(t, 2.0)
        if e: h = int(95 * (1.3 - .3 * e)); d.rounded_rectangle((540 - 480, 625 - h, 540 + 480, 625 + h), 30, fill=R); d.text((540, 619), "また同じ不良…", font=F(int(124 * (1.3 - .3 * e))), fill="white", anchor="mm")
    elif k == 1:
        head(d, "通訳なしでも", "携帯で伝わる"); circ(im, f, 540, 930, 380); d.rounded_rectangle((200, 1240, 880, 1370), 30, fill=R); d.text((540, 1300), "携帯＋Gemini", font=F(92), fill="white", anchor="mm")
    elif k == 2:
        head(d, "① 写真をとって", "Geminiに送る"); rnd(im, ask, (60, 550), 36); x, y = 60 + (260 - 5) * q, 550 + (364 - 150) * q; e = pop(t, 11.3)
        if e: r = 70 + 14 * np.sin((t - 11.3) * 9); d.ellipse((x - r, y - r, x + r, y + r), outline=R, width=14)
    elif k == 3:
        head(d, "② すぐに", "説明の文が出る"); rnd(im, ans, (60, 550), 36)
        a, b = ((138, 247) if t < 15.05 else (266, 373)); d.rounded_rectangle((72, 550 + (a - 131) * q, 1008, 550 + (b - 131) * q), 20, outline=R, width=10)
    elif k == 4:
        head(d, "③ 写真つきの", "マニュアルも作れる"); e = min(1, max(0, (t - 17.6) / 1.3)); e = e * e * (3 - 2 * e); y = 95 + 130 * e; rnd(im, cut(PDF, 11, y, 284, y + 236, 960), (60, 550), 36)
    elif k == 5:
        head(d, "実習生に見せて", "やってもらう"); rnd(im, SHT, (60, 550), 24)
        for j, (s, t0) in enumerate((("見せる", 19.65), ("やってもらう", 21.0))):
            x0, x1 = ((60, 440), (470, 1020))[j]; on = t >= t0 and (j or t < 21.0); d.rounded_rectangle((x0, 1265, x1, 1380), 26, fill=R if on else C); d.text(((x0 + x1) / 2, 1318), s, font=F(76), fill="white", anchor="mm")
    else:
        head(d, "まずは無料版で", "試せます") if t < 24.8 else head(d, "くわしいやり方は", "本編の動画へ"); rnd(im, THM, (60, 540), 30, G, 10)
        circ(im, f, 215, 1245, 135); d.text((395, 1200), "SME DX & AI", font=F(84), fill="white", anchor="lm"); d.text((395, 1300), "チャンネルから見られます", font=F(50), fill=G, anchor="lm")
    s = [c for c in CAP if c[0] <= t][-1][1]; z = 66
    while d.textlength(s, font=F(z)) > 940: z -= 2
    d.rounded_rectangle((30, 1410, 1050, 1530), 24, fill=(3, 9, 22)); d.text((540, 1466), s, font=F(z), fill="white", anchor="mm")
    return im
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-i", f"{W}/a37.wav", "-af", "loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
prev = None
for i in range(T):
    t = i / FPS; k = max(j for j, s in enumerate(S) if s <= t); im = frame(i, k, t); e = (t - S[k]) / .2
    if k and e < 1: im = Image.blend(prev, im, max(0, e))
    else: prev = im
    p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait() == 0; print("できた", T / FPS)
