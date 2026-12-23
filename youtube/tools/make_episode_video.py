"""第1回のビデオを作る：スライド画像 + 声 + 字幕 + 話に合わせて動く枠 + 携帯の録画。

使い方: python3 -I make_episode_video.py <作業フォルダ> <スライドpdf> <携帯の録画mp4> <出力(拡張子なし)> [作るスライド番号,...]
作業フォルダに align_episode.py の a01.wav… と times.json があること。
"""
import json, math, os, re, subprocess, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
W, PDF, REC, OUT = sys.argv[1:5]; ONLY = [int(k) for k in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
K, BY, FPS = 192, 918, 25
RED, GOLD, DEEP = (0xFF, 0x3B, 0x3B, 255), (0xF2, 0xB3, 0x3D, 255), (0x05, 0x0D, 0x1E)
T = {int(k): v for k, v in json.load(open(f"{W}/times.json")).items()}
clean = lambda s: re.sub(r"[\s、。「」&＆・,\.%]", "", re.sub("app ?store", "アップストア", re.sub("google ?play", "グーグルプレイ", s, flags=re.I), flags=re.I)).lower().replace("gemini", "ジェミニ").replace("google", "グーグル")
run = lambda *c: subprocess.run([str(x) for x in c], check=True)
c3 = lambda k, y, h: (.6 + k * 2.68, y, 2.4, h)
ln = lambda k: (2.95, 1.55 + k * .33, 5.4, .33)
st4 = lambda k: (4.1, 1.12 + k * .89, 4.4, .81)
# スライド: [(この言葉から, 枠の位置インチ / None = 枠を消す)]
HL = {
 2: [("ここ、気をつけてね", (.6, 1.25, 4.7, .85)), ("はい、分かりました", (.6, 2.25, 4.7, .85)), ("でも次の日", (.6, 3.25, 4.7, .85)), ("こんなこと、", None), ("43.9", (5.75, 1.6, 3.7, 1.1)), ("困りごとの1番", (6.3, 2.68, 2.6, .4)), ("あなたの会社", None)],
 3: [("社長と、", (.6, 1.25, 3.8, 2.0)), ("通訳がいても", (4.65, 1.25, 3.8, 2.0)), ("だから、", (.5, 3.55, 4.8, .8))],
 4: [("言葉の壁", (.6, 1.6, 3.7, 2.05)), ("そこで、", (4.75, 1.6, 3.7, 2.05)), ("この会社が使った", (.5, 4.28, 7.95, .36)), ("でも、大事な", (.5, 3.8, 4.85, .46)), ("今日は、これ", None)],
 5: [("キズ。", (.5, 1.5, 1.4, .88)), ("部品のまちがい", (.5, 2.52, 1.5, .88)), ("数のまちがい", (.5, 3.54, 1.4, .88)), ("このとき", (2.05, 1.45, 2.4, 2.98)), ("両手で、", (5.0, 1.5, 3.5, .88)), ("この写真と", (5.0, 2.52, 3.5, .88)), ("10個ずつ", (5.0, 3.54, 3.5, .88)), ("することを", None)],
 6: [("目飛び。", (.6, 1.2, 2.45, 2.25)), ("縫い代が", (3.25, 1.2, 2.45, 2.25)), ("しわ。", (5.9, 1.2, 2.45, 2.25)), ("どれも、", None), ("それから、", (.6, 3.65, 7.75, .85))],
 7: [("1、とる", c3(0, 1.3, 2.75)), ("2、頼む", c3(1, 1.3, 2.75)), ("3、見せる", c3(2, 1.3, 2.75)), ("携帯の画面が", None)],
 8: [("1、携帯に", c3(0, 1.2, 1.95)), ("2、", c3(1, 1.2, 1.95)), ("3、", c3(2, 1.2, 1.95)), ("これだけ", None), ("まずは、", (.6, 3.4, 4.1, 1.1)), ("もっと使いたい", (5.1, 3.4, 3.35, 1.1))],
 9: [("まず、App Storeを", st4(0)), ("検索の", st4(1)), ("はじめての方は", st4(2)), ("はじめて使うとき", st4(3)), ("もう使っている方も", None)],
 10: [("左にある", st4(0)), ("「写真」を押して", st4(1)), ("写真が入ったら", st4(2)), ("最後に、送る", st4(3)), ("では、どんな", None)],
 11: [("1つ目", (4.33, 1.08, 1.66, .35)), ("2つ目", (6.03, 1.08, 1.9, .35)), ("不良の写真を入れて", (.95, 1.55, 1.45, .85)), ("写真は、プラ", (2.98, 1.92, 5.4, .7)), ("1、何が", (2.98, 2.64, 5.4, .33)), ("やさしい日本語で、短い", (2.98, 3.0, 5.4, .33)), ("次に、同じ文", (2.98, 3.35, 5.4, .33)), ("「キズ」や", (2.85, 4.2, 5.6, .4)), ("この文は、概要", None)],
 12: [("1番、", ln(0)), ("2番、", ln(1)), ("3番、", ln(2)), ("母国語でも", (2.95, 2.68, 5.42, 1.82)), ("番号を指で", None)],
 13: [("写真と、不良の", (.68, 1.25, 2.15, 3.2)), ("1番、", ln(0)), ("2番、", ln(1)), ("3番、", ln(2)), ("やり方は", None)],
 14: [("分かりましたか", (.6, 1.3, 3.6, 2.9)), ("代わりに", (4.5, 1.3, 3.95, 2.9)), ("ちがっていたら", None)],
 15: [("紙に、", (.6, 1.2, 5.3, 2.9)), ("一番多い", (.7, 1.98, 5.1, .62)), ("次の週に", (6.5, 1.8, 2.75, .9)), ("数字は、例", (.5, 4.2, 1.7, .35)), ("あなたの会社の", None)],
 16: [("1、とる", (.6, 1.2, 7.85, .78)), ("2、頼む", (.6, 2.08, 7.85, .78)), ("3、見せる", (.6, 2.96, 7.85, .78)), ("1つだけ、", (.6, 3.95, 7.85, .55)), ("Geminiに送る", None)],
 17: [("ぜひ、コメント", (.55, 1.1, 5.85, .95)), ("動画にできそう", (.6, 2.2, 5.75, .75)), ("動画にするのが", (.6, 3.05, 5.75, .75)), ("お返事は、時間", (.55, 3.95, 5.7, .62)), ("よろしければ", None)],
}
# 録画: [(この言葉から, [(録画の開始, 終わり)], 切り取る上の位置, [ぼかす x,y,w,h], 赤い丸 x,y,w,h か None)]。録画が None なら login.png
AV, NAME, SHOTS = (498, 78, 80, 72), (30, 372, 190, 62), [(362, 612, 230, 192), (20, 560, 230, 66)]
REC_ON = {
 9: [(None, [(58.2, 60.9)], 75, [AV], None), ("検索の", [(63.3, 64.8), (69.4, 72.5)], 75, [], None), ("すると、", [(84.2, 87.4)], 95, [], (8, 582, 352, 104)), ("はじめての方は", [(84.2, 87.4)], 95, [], (450, 602, 128, 68)),
     ("はじめて使うとき", None, 0, [], None), ("私はもうログイン", [(91.5, 100)], 270, [NAME], None)],
 10: [(None, [(116, 126.4)], 270, [NAME], None), ("左にある", [(116, 126.4)], 270, [NAME], (36, 740, 70, 70)), ("「写真」を押して", [(128, 132.3)], 400, SHOTS, (30, 622, 166, 172)), ("その場で", [(128, 132.3)], 400, SHOTS, (198, 622, 166, 172)),
      ("写真が入ったら", [(149, 153)], 270, [NAME], (16, 724, 560, 102)), ("マイクを押して", [(149, 153)], 270, [NAME], (420, 740, 70, 70)), ("話すだけ", [(160, 166)], 632, [(20, 560, 230, 90)], None), ("最後に、送る", [(160, 166)], 632, [(20, 560, 230, 90)], (462, 1150, 72, 72))],
}

def at(t, phrase, end=False):
    i = clean(t["note"]).find(clean(phrase)); assert i >= 0, phrase
    return t["en"][i + len(clean(phrase)) - 1] if end else t["st"][i]
def caps(t):   # 字幕: 句点で分け、長い文は読点で分ける
    out = []; p = 0; txt = t["note"]
    for s in re.findall(r"[^。]+[。」]*", re.sub(r"(?<=」)(?=「)", "。", txt)):
        L = [s]; parts = re.findall(r"[^、]+、?|、", s)
        if len(s) > 27:
            n = math.ceil(len(s) / 25); L = [""]; goal = len(s) / n
            for q in parts:
                if L[-1] and (len(L[-1]) + len(q) > 28 or len(L[-1]) + len(q) / 2 > goal): L.append("")
                L[-1] += q
        for l in L:
            n = len(clean(l))
            if n: out.append([t["st"][p], t["en"][p + n - 1], l.strip("。、 ").replace("。", "")])
            p += n
    for c in out[1:]:
        for a, b in t["quiet"]:
            if a - .6 <= c[0] <= b: c[0] = b - .04; break
    for a, b in zip(out, out[1:] + [[t["dur"], 0, ""]]): a[1] = b[0] if b[0] - a[1] < .9 else a[1] + .6
    out[0][0] = max(0, out[0][0] - .15); assert p == len(clean(txt)), (p, len(clean(txt))); return out
def ring(rect, col, w, r, path, size=(1920, 1080), oval=False):
    A = 2; im = Image.new("RGBA", (size[0] * A, size[1] * A)); d = ImageDraw.Draw(im); b = [v * A for v in (rect[0], rect[1], rect[0] + rect[2], rect[1] + rect[3])]
    d.rounded_rectangle(b, min(r, rect[2] / 2, rect[3] / 2) * A, outline=col, width=w * A); im.resize(size, Image.LANCZOS).save(path)
F = lambda n: ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", n, index=0)
def login():
    im = Image.new("RGB", (592, 648), (0xF4, 0xF7, 0xFC)); d = ImageDraw.Draw(im); n = (0x0D, 0x1B, 0x36)
    d.text((296, 80), "はじめてのときだけ", font=F(30), fill=(0xB9, 0x7A, 0x00), anchor="mm"); d.text((296, 140), "ログインする", font=F(46), fill=n, anchor="mm")
    for y, a in ((215, "① Gmailのアドレス"), (320, "② パスワード")):
        d.rounded_rectangle((60, y, 532, y + 80), 14, fill="white", outline=(0x9A, 0xA8, 0xC2), width=3); d.text((85, y + 40), a, font=F(28), fill=(0x5A, 0x66, 0x80), anchor="lm")
    d.rounded_rectangle((180, 440, 412, 515), 37, fill=(0x2F, 0x62, 0xB5)); d.text((296, 477), "次へ", font=F(30), fill="white", anchor="mm")
    d.text((296, 590), "※ 説明のための絵です。本当の画面とはちがいます", font=F(21), fill=(0x5A, 0x66, 0x80), anchor="mm"); im.save(f"{W}/login.png")
def phone(k, t):   # 録画を切って、話の長さに合わせる
    segs = REC_ON[k]; s = [0] + [at(t, x[0]) - .1 for x in segs[1:]] + [t["dur"]]; out = []
    for i, (_, src, cy, blur, rg) in enumerate(segs):
        n = round(s[i + 1] * FPS) - round(s[i] * FPS); f = f"{W}/p{k}_{i}.mp4"; ph = f"{W}/pr{k}_{i}.png"; enc = ["-frames:v", n, "-r", FPS, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", 16, "-pix_fmt", "yuv420p", f]
        out.append(f)
        if src is None: run("ffmpeg", "-v", "error", "-y", "-loop", 1, "-framerate", FPS, "-i", f"{W}/login.png", "-vf", "scale=614:672", *enc); continue
        L = sum(b - a for a, b in src); sp = max(1, L / (n / FPS)); fc = ""
        for j, (a, b) in enumerate(src): fc += f"[{j}:v]fps={FPS},setpts=PTS-STARTPTS[s{j}];"
        fc += "".join(f"[s{j}]" for j in range(len(src))) + f"concat=n={len(src)}:v=1,setpts=PTS/{sp},fps={FPS}[v0];"
        for j, (x, y, w, h) in enumerate(blur): fc += f"[v{j}]split[m{j}][n{j}];[n{j}]crop={w}:{h}:{x}:{y},gblur=sigma=24:steps=3[o{j}];[m{j}][o{j}]overlay={x}:{y}[v{j + 1}];"
        fc += f"[v{len(blur)}]crop=592:648:0:{min(cy, 1280 - 648)},scale=614:672:flags=lanczos,tpad=stop_mode=clone:stop_duration=60[z]"; ins = []
        for a, b in src: ins += ["-ss", a, "-t", b - a, "-i", REC]
        if rg: ring(((rg[0]) * 614 / 592, (rg[1] - min(cy, 632)) * 672 / 648, rg[2] * 614 / 592, rg[3] * 672 / 648), RED, 7, 30, ph, (614, 672)); ins += ["-i", ph]; fc += f";[z][{len(src)}:v]overlay=0:0[y]"
        run("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[y]" if rg else "[z]", *enc)
    open(f"{W}/p{k}.txt", "w").write("".join(f"file '{f}'\n" for f in out)); run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", 0, "-i", f"{W}/p{k}.txt", "-c", "copy", f"{W}/phone{k}.mp4")
def ts(v): return f"{int(v // 3600)}:{int(v % 3600 // 60):02}:{v % 60:05.2f}"
def make(k):
    t = T[k]; n = round(t["dur"] * FPS); bg = Image.open(f"{W}/bg-{k:02}.png").convert("RGB"); ImageDraw.Draw(bg).rectangle((0, BY, 1920, 1080), fill=DEEP); bg.save(f"{W}/b{k}.png")
    if k in REC_ON: bg.paste(GOLD[:3], (119, 209, 745, 893)); bg.save(f"{W}/b{k}.png")
    H = HL.get(k, []); s = [max(0, at(t, p) - .12) for p, _ in H] + [t["dur"]]; assert s == sorted(s), (k, s)
    fr = [0] + [round(v * FPS) for v in s[:-1]] + [n]; L = []   # 枠つきの背景を先に絵にしておく（速い）
    for i, r in enumerate([None] + [r for _, r in H]):
        q = bg
        if r: ring((r[0] * K - 5, r[1] * K - 5, r[2] * K + 10, r[3] * K + 10), RED, 7, 16, f"{W}/h{k}_{i}.png"); q = Image.alpha_composite(bg.convert("RGBA"), Image.open(f"{W}/h{k}_{i}.png")).convert("RGB")
        q.save(f"{W}/f{k}_{i}.png")
        if fr[i + 1] > fr[i]: L.append(f"file '{W}/f{k}_{i}.png'\nduration {(fr[i + 1] - fr[i]) / FPS}\n")
    open(f"{W}/f{k}.txt", "w").write("".join(L) + L[-1].split("\n")[0] + "\n")
    ins = ["-f", "concat", "-safe", 0, "-i", f"{W}/f{k}.txt"]; fc = [f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=5[c0]"]; cur = "c0"; m = 1
    if k in REC_ON:
        phone(k, t); ins += ["-i", f"{W}/phone{k}.mp4"]; fc.append(f"[{cur}][1:v]overlay=125:215[c2]"); cur = "c2"; m = 2
    if k == 17:   # チャンネル登録ボタンを光らせる
        x0, y0, x1, y1 = 1225, 170, 1790, 655; c = bg.crop((x0, y0, x1, y1)); w, h = c.size
        for i in range(FPS):
            z = 1 + .055 * (.5 - .5 * math.cos(2 * math.pi * i / FPS)); q = c.resize((round(w * z), round(h * z)), Image.LANCZOS); a, b = (q.width - w) // 2, (q.height - h) // 2; q.crop((a, b, a + w, b + h)).save(f"{W}/btn{i:02}.png")
        ins += ["-stream_loop", -1, "-framerate", FPS, "-i", f"{W}/btn%02d.png"]; fc.append(f"[{cur}][{m}:v]overlay={x0}:{y0}[bt]"); cur = "bt"; m += 1
    C = caps(t)
    with open(f"{W}/c{k}.ass", "w", encoding="utf-8") as f:
        f.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: C,Noto Sans CJK JP,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,20,20,20,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        for a, b, l in C: f.write(f"Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{\\an5\\pos(960,{(BY + 1080) // 2})\\fs{min(84, int(84 * 1800 / max(1, F(58).getlength(l))))}}}{l}\n")
    fc.append(f"[{cur}]ass={W}/c{k}.ass" + (",fade=t=in:st=0:d=0.24:color=0x0D1B36" if k > 1 else "") + ",format=yuv420p[v]")
    run("ffmpeg", "-v", "error", "-y", *ins, "-i", f"{W}/a{k:02}.wav", "-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{m}:a", "-frames:v", n, "-r", FPS, "-c:v", "libx264", "-preset", "veryfast", "-crf", 18, "-threads", 1,
        "-af", "apad", "-shortest", "-c:a", "pcm_s16le", f"{W}/s{k:02}.mov")
    return k, n / FPS, C
if __name__ == "__main__":
    login(); run("pdftoppm", "-png", "-scale-to-x", 1920, "-scale-to-y", 1080, PDF, f"{W}/bg")
    ks = ONLY or sorted(T)
    with Pool(4) as p: R = dict((k, (d, C)) for k, d, C in p.imap_unordered(make, sorted(ks, key=lambda k: -T[k]["dur"]), chunksize=1))
    ks = sorted(T); R = {k: (round(T[k]["dur"] * FPS) / FPS, caps(T[k])) for k in ks}   # 一部だけ作り直しても、全部をつなぐ
    open(f"{W}/all.txt", "w").write("".join(f"file '{W}/s{k:02}.mov'\n" for k in ks))
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", 0, "-i", f"{W}/all.txt", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", 48000, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT + ".mp4")
    off = 0; n = 0; g = open(OUT + ".srt", "w", encoding="utf-8"); z = lambda v: f"{int(v // 3600):02}:{int(v % 3600 // 60):02}:{int(v % 60):02},{int(v % 1 * 1000):03}"
    for k in ks:
        print(f"{int(off // 60)}:{int(off % 60):02} スライド{k}")
        for a, b, l in R[k][1]: n += 1; g.write(f"{n}\n{z(off + a)} --> {z(off + b)}\n{l}\n\n")
        off += R[k][0]
