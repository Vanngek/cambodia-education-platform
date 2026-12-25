"""第1回のビデオを作る：スライド画像 + 声 + 字幕 + 話に合わせて動く枠 + 携帯の録画。

使い方: python3 -I make_episode_video.py <作業フォルダ> <スライドpdf> <携帯の録画mp4> <出力(拡張子なし)> [作るスライド番号,...]
作業フォルダに align_episode.py の a01.wav… と times.json があること。
"""
import json, math, os, re, subprocess, sys
import cv2, numpy as np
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
 11: [("1つ目", (4.33, 1.08, 1.66, .35)), ("2つ目", (6.03, 1.08, 2.3, .35)), ("不良の写真を入れて", (.95, 1.55, 1.45, .85)), ("写真は、プラ", (2.98, 1.92, 5.4, .7)), ("1、何が", (2.98, 2.64, 5.4, .33)), ("やさしい日本語で、短い", (2.98, 3.0, 5.4, .33)), ("次に、同じ文", (2.98, 3.35, 5.4, .33)), ("「キズ」や", (2.85, 4.2, 5.6, .4)), ("この文は、概要", None)],
 12: [("1番、", ln(0)), ("2番、", ln(1)), ("3番、", ln(2)), ("母国語でも", (2.95, 2.68, 5.42, 1.82)), ("番号を指で", None)],
 13: [("写真と、不良の", (.68, 1.25, 2.15, 3.2)), ("1番、", ln(0)), ("2番、", ln(1)), ("3番、", ln(2)), ("やり方は", None)],
 14: [("分かりましたか", (.6, 1.3, 3.6, 2.9)), ("代わりに", (4.5, 1.3, 3.95, 2.9)), ("ちがっていたら", None)],
 15: [("紙に、", (.6, 1.2, 5.3, 2.9)), ("一番多い", (.7, 1.98, 5.1, .62)), ("次の週に", (6.5, 1.8, 2.75, .9)), ("数字は、例", (.5, 4.2, 1.7, .35)), ("あなたの会社の", None)],
 16: [("1、とる", (.6, 1.2, 7.85, .78)), ("2、頼む", (.6, 2.08, 7.85, .78)), ("3、見せる", (.6, 2.96, 7.85, .78)), ("1つだけ、", (.6, 3.95, 7.85, .55)), ("Geminiに送る", None)],
 17: [("ぜひ、コメント", (.55, 1.1, 5.85, .95)), ("動画にできそう", (.6, 2.2, 5.75, .75)), ("動画にするのが", (.6, 3.05, 5.75, .75)), ("お返事は、時間", (.55, 3.95, 5.7, .62)), ("よろしければ", None)],
}
# 録画のページ。SHOW: (この言葉から, 何秒後, 録画の開始, 終わり, 速さ)＝動かす。終わったら止めて待つ。"login"・"photo" は説明の絵
SHOW = {
 9: [(None, 0, 49.6, 50.8, 1), ("開きます", .1, 50.85, 53.6, 1), ("検索の", .2, 57.2, 59.2, .8), ("検索の", 1.9, 64.2, 64.75, 1), ("検索の", 2.5, 70.2, 72.1, 1.6), ("すると、", -.9, 74.7, 77.6, 1), ("このマーク", -.7, 85.2, 87.2, 1),
     ("はじめて使うとき", 0, "login", 0, 1), ("私はもうログイン", .1, 88.4, 90.7, .8)],
 10: [(None, 0, 124.6, 126.0, 1), ("左にある", 3.3, 126.0, 126.55, 1), ("左にある", 3.95, 127.7, 129, 1), ("不良の写真をえらび", 0, "photo", 0, 1), ("その場で", 0, 129, 131, 1), ("写真が入ったら", 0, 148.2, 151, 1), ("マイクを押して", .7, 157.8, 166.4, 1)],
}
# 押す所: (この言葉から, 何秒後, x, y)。CUES: (この言葉から, 赤い枠 x,y,w,h か None, 大きく見せる所 中心x,y,幅 か None, 番号, 見出し, 説明)
TAP = {9: [("開きます", .1, 93, 602), ("検索の", .85, 500, 1205), ("すると、", -.65, 515, 1137)], 10: [("左にある", 3.7, 71, 775), ("「写真」を押して", .9, 113, 708), ("マイクを押して", 1.0, 455, 775)]}
CUES = {
 9: [(None, None, None, "", "実際の画面で|見てみましょう", "iPhoneの画面です"), ("まず、App Storeを", (42, 552, 102, 102), (93, 610, 230), "1", "App Store|を開く", "この青いマークです"), ("Androidの方は", None, None, "1", "App Store|を開く", "Androidの方は|Google Play"),
     ("検索の", None, (330, 1180, 520), "2", "「検索」で|Gemini と入れる", "下の虫めがねを押します"), ("Geminiと入れ", None, (300, 200, 600), "2", "「検索」で|Gemini と入れる", "英語で「Gemini」"), ("すると、", None, None, "3", "Google Gemini|が出てくる", ""), ("このマーク", (12, 584, 350, 104), (185, 640, 380), "3", "Google Gemini|が出てくる", "このマークが目印です"),
     ("はじめての方は", (450, 600, 130, 72), (440, 636, 330), "4", "「入手」を|押す", "Geminiの、右の|ボタンです"), ("はじめて使うとき", None, (296, 580, 592), "5", "Googleの|アカウントで入る", "Gmailと同じで|大丈夫です"), ("私はもうログイン", None, None, "✓", "Geminiが|開きました", "この画面が出れば|準備OK"), ("もし分からない", None, None, "?", "分からない|ときは", "コメントで|聞いてください")],
 10: [(None, None, None, "", "次に、写真を|入れます", ""), ("左にある", (36, 740, 70, 70), (170, 775, 340), "1", "「＋」を|押す", "左にあります"), ("「写真」を押して", (32, 624, 162, 166), (190, 708, 400), "2", "「写真」を|押す", ""), ("不良の写真をえらび", None, (296, 570, 592), "2", "不良の写真を|えらぶ", ""), ("その場で", (200, 624, 162, 166), (190, 708, 400), "2", "「カメラ」なら|その場でとれる", ""),
      ("写真が入ったら", (12, 724, 568, 102), (296, 775, 592), "3", "文を書く", "ここに書きます"), ("文字を打つ", (424, 744, 64, 64), (420, 775, 330), "3", "マイクでも|大丈夫", "話すだけで、文になります"), ("話すだけ", None, (296, 1187, 592), "3", "マイクでも|大丈夫", "話すだけで、文になります"), ("最後に、送る", (462, 1148, 76, 76), (440, 1187, 300), "4", "送るボタンを|押す", "青い矢印です"), ("では、どんな", None, None, "→", "どんな文を|書けばいい？", "次のページで|見てみましょう")],
}
# 実演のページ（2つ目の録画）
SHOW[31] = [(None, 0, 14, 15.5, 1), ("左の", 1.0, 18.0, 19.8, 1), ("写真をえらんで", 0, 27.0, 28.4, 1), ("1枚の", 1.2, 31.4, 33.4, 1), ("先ほどの文", 0, 37.9, 39.4, 1), ("青い矢印", .5, 100.0, 102.6, 1), ("すると、", -.1, 102.6, 104.1, 1), ("赤い丸の", -.6, 112, 113, 1)]
SHOW[32] = [(None, 0, 150, 151, 1), ("マイクを押して、こう", .1, 157.4, 159, 1), ("簡単なマニュアルとして", -.2, 160, 166.2, 1), ("すると、不良品", -.6, 166.7, 167.3, 1), ("すると、不良品", 0, 171.3, 171.9, 1), ("でも、まだ", 0, 181.5, 183, 1), ("もう一度", .6, 192.2, 194.4, 1), ("写真式の", -.2, 195, 205.5, 1), ("少し待つと", -.9, 206.9, 208.4, 1), ("少し待つと", .7, 213, 214.5, 1), ("PDFができます", .3, 222.8, 223.6, 1), ("PDFができます", 1.1, 230, 231, 1), ("「開く」を", .1, 236.0, 237.4, 1), ("写真が、大きく", -.5, 242.4, 243.4, 1), ("写真が、大きく", .7, 255.7, 257, 1), ("日本語とベトナム語", -.1, 276.96, 277.0, 1), ("2ページの", -.2, 243.9, 248.4, 1.2)]
SHOW[33] = [(None, 0, 256, 257, 1), ("右上の", -.3, 318.95, 321, .5), ("「エクスポート」を", .1, 321.6, 324, 1), ("「PDF」をえらび", 0, 324.1, 326, 1), ("ここで、", -.5, 329.4, 331.5, 1)]
TAP[31] = [("左の", 1.45, 72, 728), ("写真をえらんで", .6, 447, 708), ("1枚の", 1.65, 296, 1197), ("青い矢印", 1.2, 520, 730)]
TAP[32] = [("マイクを押して、こう", .8, 432, 1188), ("もう一度", 1.4, 432, 1188), ("「開く」を", .65, 495, 614)]
TAP[33] = [("右上の", 1.2, 533, 110), ("「エクスポート」を", .95, 377, 123), ("「PDF」をえらび", .65, 330, 224)]
JA, VN = (296, 490, 592), (296, 715, 592); MIC = ((398, 1154, 68, 68), (400, 1188, 330))
CUES[31] = [(None, None, None, "", "実際に、|やってみましょう", "本物のGeminiの|画面です"), ("左の", (36, 692, 72, 72), (170, 728, 340), "1", "「＋」を|押す", ""), ("今日は、この", (364, 624, 166, 168), (400, 708, 380), "2", "キズの写真を|えらぶ", "キズのところに|赤い丸をつけました"), ("1枚の", (62, 1166, 468, 62), (296, 1190, 592), "3", "「1枚の写真を|追加」を押す", ""),
    ("先ほどの文", None, (285, 535, 570), "4", "文を入れる", "概要欄から|コピーできます"), ("このような", (40, 404, 494, 264), (285, 535, 570), "4", "指示の文|＝プロンプト", "むずかしく|書かなくてOK"), ("青い矢印", (486, 696, 68, 68), (440, 730, 300), "5", "送るボタンを|押す", "青い矢印です"), ("すると、", None, None, "✓", "数秒で、|答えが出た", "Geminiの|本物の答えです"),
    ("赤い丸の", (30, 402, 530, 42), JA, "✓", "やさしい|日本語", "短い文が、3つ"), ("この部品は", (30, 448, 530, 42), JA, "✓", "やさしい|日本語", "短い文が、3つ"), ("リーダーに", (30, 494, 530, 72), JA, "✓", "やさしい|日本語", "短い文が、3つ"), ("その下に", (26, 606, 540, 216), VN, "✓", "ベトナム語の|翻訳", "同じ番号で出ます")]
CUES[32] = [(None, None, None, "", "次は、|マニュアルにする", ""), ("マイクを押して、こう", *MIC, "1", "マイクを|押す", "声で頼みます"), ("簡単なマニュアルとして", None, (296, 1187, 592), "1", "声で頼む", "「簡単なマニュアルとして|作成してください」"), ("すると、不良品", None, (296, 480, 592), "✓", "マニュアルが|できた", "日本語と|ベトナム語"), ("でも、まだ", None, None, "?", "まだ、|文字だけ", "写真も入れて|もらいます"),
    ("もう一度", *MIC, "2", "もう一度、|マイクを押す", ""), ("写真式の", None, (296, 1187, 592), "2", "PDFを頼む", "「写真式のPDFファイル|として出してください」"), ("実習生たちに", None, (296, 1187, 592), "2", "PDFを頼む", "「実習生たちに分かる|ように作成してください」"), ("少し待つと", None, None, "2", "少し待つ", "待つ時間は、|カットしました"),
    ("「開く」を", (456, 588, 78, 52), (400, 570, 380), "3", "「開く」を|押す", ""), ("写真が、大きく", None, None, "✓", "写真が、|大きく入った", "赤い丸も、|そのままです"), ("日本語とベトナム語", None, (296, 380, 592), "✓", "日本語と|ベトナム語", ""), ("2ページの", None, None, "✓", "2ページの|マニュアル", "")]
CUES[33] = [(None, None, None, "", "メールで送る|印刷する", ""), ("右上の", (500, 78, 66, 64), (440, 125, 300), "1", "「…」を|押す", "右上の、3つの点です"), ("「エクスポート」を", (246, 96, 300, 56), (390, 190, 400), "2", "「エクスポート」|を押す", ""), ("「PDF」をえらび", (258, 196, 280, 54), (390, 190, 400), "3", "「PDF」を|えらぶ", ""), ("ここで、", (312, 252, 98, 118), (296, 380, 592), "4", "「メール」を|えらぶ", "会社のメールにも|送れます"), ("パソコンで", None, (296, 380, 592), "5", "印刷して、|はる", "作業する場所に|はります")]
def hide2(r):
    V = (496, 72, 80, 80); NX = (531, 622, 61, 172)
    if r < 18.35: return [(20, 366, 190, 70), V]
    if r < 19: return [(0, 330, 592, 420), V]
    if r < 31.95: return [V, NX]
    if r < 32.6: return [(0, 160, 592, 640), V]
    return [V] if r < 101.2 else []
def hide(r):   # その時間に、ぼかす場所（名前・アイコン・自分の写真）
    if r < 50.95: return "home"
    if r < 51.8: return [(300, 0, 292, 400)]
    if r < 63.5: return [(470, 60, 122, 100)]
    if r < 87.7: return []
    if r < 88.3: return [(490, 60, 102, 100)]
    if r < 90.35: return [(0, 300, 592, 460), (490, 60, 102, 100)]
    if r < 91.5: return [(20, 320, 215, 120), (490, 60, 102, 100)]
    if r < 126.6: return [(26, 366, 200, 72), (490, 60, 102, 100)]
    if r < 146.6: return [(10, 570, 572, 33), (362, 606, 230, 200), (490, 60, 102, 100)]
    if r < 158.15: return [(26, 366, 200, 72), (490, 60, 102, 100)]
    if r < 159.1: return [(0, 330, 592, 430), (490, 60, 102, 100)]
    return [(20, 568, 215, 76), (490, 60, 102, 100)]

# 区切りのページ（番号 21〜）。CARD: 番号 → (大きい数字, 見出し, 小さい説明)、ORDER: ビデオの順番
CARD = {21: None, 29: None, 30: None, 22: ("1", "よくある困りごと", "皆さまの会社にも、ありませんか"), 23: ("2", "不良の例", "どう言えば、伝わる？"), 24: ("3", "Geminiの使い方", "携帯を見ながら、一緒にどうぞ"), 25: ("4", "実習生への見せ方", "できあがりの見本を、2つ紹介"), 26: ("★", "今日のまとめ", "ふり返りましょう"), 27: ("今回のテーマ", "Geminiの活用", "通訳がいなくても、|Geminiが手伝ってくれます"), 28: ("今日のポイント", "Geminiの活用", "写真をとって、Geminiに頼む|まずは、無料版でOK")}
ORDER = [1, 27, 21, 22, 2, 3, 4, 23, 5, 6, 24, 7, 29, 30, 8, 9, 10, 11, 31, 32, 36, 33, 34, 35, 25, 12, 13, 14, 15, 26, 16, 28, 17, 18]
AG = lambda k: (.6, 1.3 + k * .83, 7.6, .72)
HL[21] = [("1つ目", AG(0)), ("2つ目", AG(1)), ("3つ目", AG(2)), ("4つ目", AG(3)), ("それでは", None)]
WHY = [("Googleが作ったAI", "Google翻訳と、同じ会社です"), ("翻訳が得意", "私の経験です"), ("1つのアプリでできる", "写真を見る → 文を作る → 母国語に翻訳")]
HL[29] = [("Geminiは、Google", AG(0)), ("私の経験では", AG(1)), ("写真を見て", AG(2)), ("翻訳が心配", (.6, 3.9, 7.6, .72))]
HL[30] = [("ChatGPTでも、", (.6, 1.2, 7.6, 1.0)), ("このビデオでは", (.6, 2.4, 7.6, 1.4)), ("ChatGPTの使い方も", (.6, 4.0, 7.6, .7))]
PX_ = lambda *v: tuple(z / K for z in v)
HL[34] = [("実は、この絵", PX_(960, 24, 652, 870)), ("ただし、AIは", PX_(70, 610, 830, 270))]
HL[35] = [("これは、いい", PX_(115, 40, 444, 670)), ("これは、だめ", PX_(601, 40, 444, 670)), ("こうして", PX_(115, 735, 1110, 137)), ("まず、やって", PX_(1120, 210, 740, 150)), ("次に、やって", PX_(1120, 400, 740, 150)), ("この流れ", None)]
HL[36] = [("慣れないうちは", PX_(115, 205, 1500, 240)), ("慣れてきたら", PX_(115, 475, 1500, 405)), ("時間の短縮", None)]
def goal():   # 頼み方のコツ（何回かに分ける → ゴールをはじめに伝える）
    N, C_, g = (0x0D, 0x1B, 0x36), (0x15, 0x2A, 0x50), GOLD[:3]; im = Image.new("RGB", (1920, 1080), N); d = ImageDraw.Draw(im); t = lambda x, y, s, z, c="white", a="lm": d.text((x, y), s, font=F(z), fill=c, anchor=a)
    t(115, 115, "Geminiへの、頼み方のコツ", 76); d.rounded_rectangle((115, 205, 1615, 445), 16, fill=C_); d.rounded_rectangle((115, 475, 1615, 880), 16, fill=C_, outline=g, width=5)
    t(155, 265, "慣れないうちは", 44, g); t(560, 265, "何回かに分けて頼む", 56)
    for x, s, w in ((155, "マニュアルを作って", 600), (875, "写真つきのPDFにして", 660)): d.rounded_rectangle((x, 325, x + w, 415), 45, fill=N); t(x + w / 2, 368, s, 46, a="mm")
    t(815, 368, "→", 56, g, "mm"); t(155, 540, "慣れてきたら", 44, g); t(560, 540, "はじめに、ゴールを伝える", 56); d.rounded_rectangle((155, 600, 1575, 845), 24, fill=N)
    for i, s in enumerate(("この写真で、実習生に見せるマニュアルを、", "日本語とベトナム語で、PDFで作ってください。")): t(195, 678 + i * 88, s, 58)
    d.ellipse((1655, 662, 1885, 892), fill=g); im.save(f"{W}/bg-36.png")
def sheets():   # Geminiが作った「いい物・だめな物」の絵のページ（作業フォルダの sheet.png）
    q = Image.open(f"{W}/sheet.png").convert("RGB"); u = q.width / 1500; N, C_, g = (0x0D, 0x1B, 0x36), (0x15, 0x2A, 0x50), GOLD[:3]
    crop = lambda b, w, h: q.crop([round(v * u) for v in b]).resize((w, h), Image.LANCZOS)
    im = Image.new("RGB", (1920, 1080), N); d = ImageDraw.Draw(im); im.paste(q.resize((652, 870), Image.LANCZOS), (960, 24))
    d.rounded_rectangle((70, 62, 470, 122), 12, fill=(0xD9, 0x2B, 0x2B)); d.text((270, 91), "Geminiが作った絵", font=F(38), fill="white", anchor="mm")
    for i, l in enumerate(("いい物と、だめな物を", "ならべる")): d.text((70, 215 + i * 100), l, font=F(76), fill="white", anchor="lm")
    for i, l in enumerate(("Geminiに頼んだら、", "すぐに作ってくれました")): d.text((70, 440 + i * 68), l, font=F(50), fill=g, anchor="lm")
    d.rounded_rectangle((70, 610, 900, 880), 16, fill=C_); d.text((105, 665), "使う前に、自分の目で確認", font=F(56), fill="white", anchor="lm")
    for i, l in enumerate(("例：はじめの絵は、「良品」の写真にも", "キズが残っていました。直して使っています")): d.text((105, 757 + i * 56), l, font=F(39), fill=g, anchor="lm")
    d.ellipse((1655, 662, 1885, 892), fill=g); im.save(f"{W}/bg-34.png")
    im = Image.new("RGB", (1920, 1080), N); d = ImageDraw.Draw(im); im.paste(crop((62, 419, 1438, 1410), 930, 670), (115, 40)); im.paste(crop((62, 1780, 1438, 1950), 1110, 137), (115, 735))
    d.text((1120, 110), "実習生に見せる", font=F(72), fill=g, anchor="lm")
    for i, l in enumerate(("やって見せる", "やってもらう")): y = 210 + i * 190; d.rounded_rectangle((1120, y, 1860, y + 150), 16, fill=C_); d.ellipse((1145, y + 25, 1245, y + 125), fill=g); d.text((1195, y + 73), str(i + 1), font=F(58), fill=N, anchor="mm"); d.text((1280, y + 73), l, font=F(68), fill="white", anchor="lm")
    d.ellipse((1655, 662, 1885, 892), fill=g); im.save(f"{W}/bg-35.png")
def cards():
    sheets(); goal()
    for k in (31, 32, 33): Image.new("RGB", (1920, 1080), (0x0D, 0x1B, 0x36)).save(f"{W}/bg-{k}.png")
    names = [CARD[k][1] for k in (22, 23, 24, 25)]; N, C_ = (0x0D, 0x1B, 0x36), (0x15, 0x2A, 0x50)
    for k, v in CARD.items():
        im = Image.new("RGB", (1920, 1080), N); d = ImageDraw.Draw(im); g = GOLD[:3]
        if k == 29:
            d.text((115, 125), "なぜ、Geminiなのか", font=F(80), fill=g, anchor="lm")
            for i, (n, m) in enumerate(WHY): x, y, w, h = [z * K for z in AG(i)]; d.rounded_rectangle((x, y, x + w, y + h), 16, fill=C_); d.ellipse((x + 22, y + 20, x + 120, y + 118), fill=g); d.text((x + 71, y + 67), str(i + 1), font=F(56), fill=N, anchor="mm"); d.text((x + 150, y + h / 2 - 2), n, font=F(52), fill="white", anchor="lm"); u = x + 180 + F(52).getlength(n); d.text((u, y + h / 2), m, font=F(min(38, int(38 * (x + w - 25 - u) / F(38).getlength(m)))), fill=g, anchor="lm")
            d.text((140, 3.9 * K + 68), "心配なときは、Google翻訳で日本語にもどして確かめる", font=F(46), fill="white", anchor="lm")
        elif k == 30:
            d.text((115, 125), "ChatGPTでは、だめ？", font=F(80), fill="white", anchor="lm"); d.rounded_rectangle((.6 * K, 1.2 * K, 8.2 * K, 2.2 * K), 16, fill=C_); d.rounded_rectangle((.6 * K, 2.4 * K, 8.2 * K, 3.8 * K), 16, fill=C_, outline=g, width=5); d.rounded_rectangle((.6 * K, 4.0 * K, 8.2 * K, 4.7 * K), 16, fill=C_)
            d.text((155, 1.7 * K - 2), "ChatGPTでも、大丈夫です", font=F(64), fill="white", anchor="lm"); d.text((155, 2.82 * K), "このビデオは、Geminiで説明", font=F(64), fill=g, anchor="lm"); d.text((155, 3.42 * K), "Google翻訳やGmailを使う方が、始めやすいから", font=F(44), fill="white", anchor="lm"); d.text((155, 4.35 * K - 2), "ChatGPTは、これからのビデオで紹介したいです", font=F(46), fill="white", anchor="lm")
        elif v is None:
            d.text((115, 125), "今日お話しすること", font=F(72), fill="white", anchor="lm")
            for i, n in enumerate(names): x, y, w, h = [z * K for z in AG(i)]; d.rounded_rectangle((x, y, x + w, y + h), 16, fill=C_); d.ellipse((x + 22, y + 20, x + 120, y + 118), fill=g); d.text((x + 71, y + 67), str(i + 1), font=F(56), fill=N, anchor="mm"); d.text((x + 165, y + h / 2 - 2), n, font=F(60), fill="white", anchor="lm")
        elif k > 26:
            d.rounded_rectangle((115, 110, 555, 200), 14, fill=(0xD9, 0x2B, 0x2B)); d.text((335, 153), v[0], font=F(50), fill="white", anchor="mm"); d.text((110, 370), v[1], font=F(190), fill=g, anchor="lm"); d.rectangle((118, 500, 1400, 510), fill="white")
            for i, l in enumerate(v[2].split("|")): d.text((115, 600 + i * 105), l, font=F(70), fill="white", anchor="lm")
        else:
            d.ellipse((150, 230, 490, 570), fill=g); d.text((320, 392), v[0], font=F(210), fill=N, anchor="mm"); d.text((570, 340), v[1], font=F(min(118, int(118 * 1240 / F(118).getlength(v[1])))), fill="white", anchor="lm"); d.rectangle((574, 432, 1000, 440), fill=g); d.text((570, 520), v[2], font=F(56), fill=g, anchor="lm")
            for i in range(4): on = v[0] == str(i + 1); x = 150 + i * 370; d.rounded_rectangle((x, 760, x + 345, 830), 35, fill=g if on else C_); d.text((x + 172, 793), names[i], font=F(33), fill=N if on else (0xB8, 0xC4, 0xDC), anchor="mm")
        d.ellipse((1655, 662, 1885, 892), fill=g); im.save(f"{W}/bg-{k:02}.png")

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
def store():   # App Storeの日本語の画面（作業フォルダの store_ja.jpg と btn_get.jpg）。録画の英語の「Open」と入れかえる
    a = Image.open(f"{W}/store_ja.jpg").convert("RGB"); g = a.copy(); b = Image.open(f"{W}/btn_get.jpg").convert("RGB").crop((25, 64, 255, 168)); g.paste(b, (1004, 517))
    z = 592 / a.width; f = lambda q: np.asarray(q.resize((592, round(a.height * z)), Image.LANCZOS))[..., ::-1].copy(); return f(a), f(g), z
OPEN_AT = (85.4, 608, 662, 470, 562)   # 録画の「Open」ボタン（秒, y, y, x, x）
def fade(o, n): z = min(1, float(o.std()) / float(n.std()) * 1.15); o[:] = cv2.addWeighted(o, 1 - z, n, z, 0)   # 画面がうすく出てくる間は、同じうすさで重ねる
def japanese(im):   # 1コマの中の Gemini の行（「入手」）と、ほかの「Open」のボタンを日本語にする
    a, g, z = store(); v = lambda y: round(y * z); ic = a[v(484):v(652), v(64):v(238)]
    q = cv2.matchTemplate(im[130:], ic, cv2.TM_CCOEFF_NORMED); _, hi, _, (px, py) = cv2.minMaxLoc(q); top = None
    if hi > .8: top = py + 130 - (v(484) - v(470)); w = g[v(470):v(745)]; h = min(len(w), 1150 - top); fade(im[top:top + h, 24:568], w[:h, 24:568])
    B_ = [q[v(521):v(617), v(1008):v(1230)] for q in (a, g)]; p = B_[0]; o = japanese.open; q = cv2.matchTemplate(im[:, 440:], o, cv2.TM_CCOEFF_NORMED)
    for y in range(q.shape[0]):
        if q[y].max() > .72 and q[y].max() == q[max(0, y - 25):y + 26].max() and not (top is not None and top - 10 < y < top + 126): p = B_[y > 1000]; X = 440 + int(q[y].argmax()) + o.shape[1] // 2 - p.shape[1] // 2; Y = y + o.shape[0] // 2 - p.shape[0] // 2; fade(im[max(0, Y):Y + len(p), X:X + p.shape[1]], p[max(0, -Y):][:, :592 - X])
    return im
def rec_frames(k):   # 使うところだけ読む
    D = {}
    if k == 9:
        t_, y0, y1, x0, x1 = OPEN_AT; r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t_), "-i", REC.split(",")[0], "-frames:v", "1", "-vf", "scale=592:1280:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout; japanese.open = np.frombuffer(r, np.uint8).reshape(1280, 592, 3)[y0:y1, x0:x1].copy()
    for _, _, a, b, _ in SHOW[k]:
        if isinstance(a, str) or (a, b) in D: continue
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a + .08), "-i", REC.split(",")[k > 30], "-vf", "fps=25,scale=592:1280:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
        F_ = np.frombuffer(r, np.uint8).reshape(-1, 1280, 592, 3).copy(); D[a, b] = F_
        if k == 9 and a in (74.7, 85.2):
            for im in F_: japanese(im)
        for n, im in enumerate(F_):
            h = (hide2 if k > 30 else hide)(a + n / 25)
            if h == "home": b_ = cv2.GaussianBlur(im, (0, 0), 9); b_[540:690, 26:160] = im[540:690, 26:160]; im[70:] = b_[70:]; continue
            for x_, y_, w_, h_ in h: im[y_:y_ + h_, x_:x_ + w_] = cv2.GaussianBlur(im[y_:y_ + h_, x_:x_ + w_], (0, 0), 26)
    return D
def rmask(w, h, r):
    m = Image.new("L", (w * 2, h * 2)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255); return np.asarray(m.resize((w, h), Image.LANCZOS), np.float32)[..., None] / 255
def put(im, q, x, y, m): h, w = q.shape[:2]; r = im[y:y + h, x:x + w]; r[:] = (r * (1 - m) + q * m).astype(np.uint8)
def demo(k, t, n):   # 携帯の画面（左に説明、中央に携帯、右に大きく）
    PX, PY, PW, PH, LX, LY, LW, LH = 700, 14, 414, 890, 1175, 60, 680, 560; NAVY = (0x0D, 0x1B, 0x36); bgr = lambda c: tuple(c[:3][::-1])
    D = rec_frames(k); when = lambda p, d: 0 if p is None else at(t, p) + d
    lg = Image.new("RGB", (592, 1280), (0xF4, 0xF7, 0xFC)); lg.paste(Image.open(f"{W}/login.png"), (0, 300)); STILL = {"login": np.asarray(lg)[..., ::-1]}
    if k == 10:
        run("pdftoppm", "-png", "-r", 576, "-f", 11, "-l", 11, "-singlefile", PDF, f"{W}/big11"); q = Image.open(f"{W}/big11.png").convert("RGB"); u = q.width / 10; q = q.crop([int(v * u) for v in (.97, 1.57, 2.38, 2.38)]).resize((552, 317), Image.LANCZOS)
        ph = Image.new("RGB", (592, 1280), (0xF4, 0xF7, 0xFC)); d = ImageDraw.Draw(ph); d.text((296, 280), "例：不良の写真", font=F(46), fill=NAVY, anchor="mm"); ph.paste(q, (20, 410)); d.rounded_rectangle((16, 406, 576, 731), 12, outline=RED[:3], width=8); d.text((296, 860), "キズのところを、大きくとる", font=F(36), fill=NAVY, anchor="mm"); d.text((296, 1190), "※ 説明のための絵です", font=F(26), fill=(0x5A, 0x66, 0x80), anchor="mm"); STILL["photo"] = np.asarray(ph)[..., ::-1]
    sh = [(when(p, d), a, b, v) for p, d, a, b, v in SHOW[k]]; assert [s[0] for s in sh] == sorted(s[0] for s in sh), sh
    cu = [(max(0, when(p, -.15)), *c) for p, *c in CUES[k]]; cu[0] = (0, *cu[0][1:]); tp = [(when(p, d), x_, y_) for p, d, x_, y_ in TAP[k]]; assert [c[0] for c in cu] == sorted(c[0] for c in cu)
    L = []
    for (_, _, _, num, h, s), (p, *_) in zip(cu, CUES[k]):   # 左の説明
        im = Image.new("RGB", (1920, 1080), NAVY); d = ImageDraw.Draw(im); d.rectangle((0, BY, 1920, 1080), fill=DEEP); d.rounded_rectangle((70, 62, 300, 122), 12, fill=(0xD9, 0x2B, 0x2B)); d.text((185, 91), "説明の絵" if p in ("はじめて使うとき", "不良の写真をえらび") else "実際の画面", font=F(34), fill="white", anchor="mm"); y = 235
        if num: d.ellipse((70, 185, 170, 285), fill=GOLD[:3]); d.text((120, 233), num, font=F(58), fill=NAVY, anchor="mm"); y = 350
        for l in h.split("|"): d.text((70, y), l, font=F(min(70, int(70 * 590 / F(70).getlength(l)))), fill="white", anchor="lm"); y += 92
        y += 24
        for l in filter(None, s.split("|")): d.text((70, y), l, font=F(min(44, int(44 * 590 / F(44).getlength(l)))), fill=GOLD[:3], anchor="lm"); y += 62
        d.rounded_rectangle((PX - 7, PY - 7, PX + PW + 6, PY + PH + 6), 58, fill=GOLD[:3]); d.ellipse((1655, 662, 1885, 892), fill=GOLD[:3]); L.append(np.asarray(im)[..., ::-1].copy())
    pm = rmask(PW, PH, 52); lm = rmask(LW, LH, 36); lb = rmask(LW + 14, LH + 14, 42); gold = np.full((LH + 14, LW + 14, 3), bgr(GOLD), np.uint8)
    o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-threads", "1", "-pix_fmt", "yuv420p", f"{W}/demo{k}.mp4"], stdin=subprocess.PIPE)
    def screen(i, s):
        t0, a, b, v = sh[i]; return STILL[a] if isinstance(a, str) else D[a, b][min(len(D[a, b]) - 1, max(0, int((s - t0) * v * 25)))]
    cam = None
    for f in range(n):
        s = f / FPS; i = max(j for j, q in enumerate(sh) if q[0] <= s + 1e-6); c = max(j for j, q in enumerate(cu) if q[0] <= s + 1e-6); scr = screen(i, s)
        if i and s - sh[i][0] < .28 and sh[i][1] != sh[i - 1][2]: z = (s - sh[i][0]) / .28; scr = cv2.addWeighted(screen(i - 1, s), 1 - z, scr, z, 0)   # つなぎ目はゆっくり替える
        scr = scr.copy(); c0, box, fo, *_ = cu[c]; e = min(1, (s - c0) / .3)
        if any(c0 <= q[0] < s - .3 for q in tp): box = fo = None   # 押したあとは、枠を消す
        if box: x_, y_, w_, h_ = box; g = 6 + int(3 * math.sin(s * 5)); q = scr.copy(); cv2.rectangle(q, (x_ - g, y_ - g), (x_ + w_ + g, y_ + h_ + g), bgr(RED), 9, cv2.LINE_AA); scr = cv2.addWeighted(scr, 1 - e, q, e, 0)
        for tt, x_, y_ in tp:   # 押したところに丸
            z = s - tt
            if -.55 <= z <= .5: q = scr.copy(); r = int(60 - 24 * min(1, (z + .55) / .55)) if z < 0 else int(36 + 90 * z); cv2.circle(q, (x_, y_), r, bgr(RED), -1 if z < .12 else 8, cv2.LINE_AA); scr = cv2.addWeighted(scr, .45, q, .55, 0)
        im = L[c].copy()
        if c and s - c0 < .24: im = cv2.addWeighted(L[c - 1], 1 - (s - c0) / .24, im, (s - c0) / .24, 0)
        put(im, cv2.resize(scr, (PW, PH), interpolation=cv2.INTER_AREA), PX, PY, pm)
        if fo:
            cam = np.array(fo, float) if cam is None else cam + (np.array(fo, float) - cam) * .14; w_ = min(592, cam[2]); h_ = w_ * LH / LW; x_ = min(max(0, cam[0] - w_ / 2), 592 - w_); y_ = min(max(0, cam[1] - h_ / 2), 1280 - h_)
            q = cv2.warpAffine(scr, np.float32([[w_ / LW, 0, x_], [0, w_ / LW, y_]]), (LW, LH), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
            e2 = e if not (c and cu[c - 1][2]) else 1; put(im, gold, LX - 7, LY - 7, lb * e2); put(im, q, LX, LY, lm * e2)
        else: cam = None
        o.stdin.write(im.tobytes())
    o.stdin.close(); assert o.wait() == 0
def ts(v): return f"{int(v // 3600)}:{int(v % 3600 // 60):02}:{v % 60:05.2f}"
def make(k):
    t = T[k]; n = round(t["dur"] * FPS); bg = Image.open(f"{W}/bg-{k:02}.png").convert("RGB"); ImageDraw.Draw(bg).rectangle((0, BY, 1920, 1080), fill=DEEP); bg.save(f"{W}/b{k}.png")
    if k == 1:   # 表紙は、顔を大きく、マークを小さく
        a = bg.crop((1330, 111, 1819, 600)); m = Image.new("L", a.size); ImageDraw.Draw(m).ellipse((3, 3, 485, 485), fill=255); d = ImageDraw.Draw(bg); d.rectangle((1640, 650, 1900, 905), fill=bg.getpixel((1600, 700)))
        bg.paste(a.resize((232, 232), Image.LANCZOS), (1654, 661), m.resize((232, 232), Image.LANCZOS)); bg.save(f"{W}/b{k}.png")
    H = HL.get(k, []); s = [max(0, at(t, p) - .12) for p, _ in H] + [t["dur"]]; assert s == sorted(s), (k, s)
    fr = [0] + [round(v * FPS) for v in s[:-1]] + [n]; L = []   # 枠つきの背景を先に絵にしておく（速い）
    for i, r in enumerate([None] + [r for _, r in H]):
        q = bg
        if r: ring((r[0] * K - 5, r[1] * K - 5, r[2] * K + 10, r[3] * K + 10), RED, 7, 16, f"{W}/h{k}_{i}.png"); q = Image.alpha_composite(bg.convert("RGBA"), Image.open(f"{W}/h{k}_{i}.png")).convert("RGB")
        q.save(f"{W}/f{k}_{i}.png")
        if fr[i + 1] > fr[i]: L.append(f"file '{W}/f{k}_{i}.png'\nduration {(fr[i + 1] - fr[i]) / FPS}\n")
    open(f"{W}/f{k}.txt", "w").write("".join(L) + L[-1].split("\n")[0] + "\n")
    ins = ["-f", "concat", "-safe", 0, "-i", f"{W}/f{k}.txt"]; fc = [f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=5[c0]"]; cur = "c0"; m = 1
    if k in SHOW: demo(k, t, n); ins = ["-i", f"{W}/demo{k}.mp4"]; fc = ["[0:v]null[c0]"]
    if k == 17:   # チャンネル登録ボタンを光らせる
        x0, y0, x1, y1 = 1225, 170, 1790, 655; c = bg.crop((x0, y0, x1, y1)); w, h = c.size
        for i in range(FPS):
            z = 1 + .055 * (.5 - .5 * math.cos(2 * math.pi * i / FPS)); q = c.resize((round(w * z), round(h * z)), Image.LANCZOS); a, b = (q.width - w) // 2, (q.height - h) // 2; q.crop((a, b, a + w, b + h)).save(f"{W}/btn{i:02}.png")
        ins += ["-stream_loop", -1, "-framerate", FPS, "-i", f"{W}/btn%02d.png"]; fc.append(f"[{cur}][{m}:v]overlay={x0}:{y0}[bt]"); cur = "bt"; m += 1
    if os.path.exists(f"{W}/m{k:02}.mp4"):   # 口が動く顔
        z, fx, fy = (472, 1339, 120) if k == 1 else (216, 1662, 669); m_ = Image.new("L", (z * 4, z * 4)); ImageDraw.Draw(m_).ellipse((0, 0, z * 4 - 1, z * 4 - 1), fill=255); m_.resize((z, z), Image.LANCZOS).save(f"{W}/mask{k}.png")
        ins += ["-i", f"{W}/m{k:02}.mp4", "-loop", 1, "-framerate", FPS, "-i", f"{W}/mask{k}.png"]; fc.append(f"[{m}:v]scale={z}:{z}:flags=lanczos,format=yuva444p[fa];[{m + 1}:v]format=gray[fm];[fa][fm]alphamerge[fg];[{cur}][fg]overlay={fx}:{fy}:eof_action=repeat:shortest=0[fz]"); cur = "fz"; m += 2
    C = caps(t); G1 = r"{\c&H3DB3F2&}Gemini{\c&HFFFFFF&}"   # 字幕のGeminiは金色
    with open(f"{W}/c{k}.ass", "w", encoding="utf-8") as f:
        f.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: C,Noto Sans CJK JP,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,20,20,20,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        for a, b, l in C: f.write(f"Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{\\an5\\pos(960,{(BY + 1080) // 2})\\fs{min(84, int(84 * 1800 / max(1, F(58).getlength(l))))}}}{l.replace('Gemini', G1)}\n")
    fc.append(f"[{cur}]ass={W}/c{k}.ass" + (f",fade=t=in:st=0:d={.5 if k > 20 else .24}:color=0x0D1B36" if k > 1 else "") + ",format=yuv420p[v]")
    run("ffmpeg", "-v", "error", "-y", *ins, "-i", f"{W}/a{k:02}.wav", "-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{m}:a", "-frames:v", n, "-r", FPS, "-c:v", "libx264", "-preset", "veryfast", "-crf", 18, "-threads", 1,
        "-af", "apad", "-shortest", "-c:a", "pcm_s16le", f"{W}/s{k:02}.mov")
    return k, n / FPS, C
if __name__ == "__main__":
    cards(); login(); run("pdftoppm", "-png", "-scale-to-x", 1920, "-scale-to-y", 1080, PDF, f"{W}/bg")
    ks = ONLY or ORDER; assert sorted(ORDER) == sorted(T)
    with Pool(4) as p: R = dict((k, (d, C)) for k, d, C in p.imap_unordered(make, sorted(ks, key=lambda k: -T[k]["dur"]), chunksize=1))
    ks = ORDER; R = {k: (round(T[k]["dur"] * FPS) / FPS, caps(T[k])) for k in ks}   # 一部だけ作り直しても、全部をつなぐ
    open(f"{W}/all.txt", "w").write("".join(f"file '{W}/s{k:02}.mov'\n" for k in ks))
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", 0, "-i", f"{W}/all.txt", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", 48000, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT + ".mp4")
    off = 0; n = 0; g = open(OUT + ".srt", "w", encoding="utf-8"); z = lambda v: f"{int(v // 3600):02}:{int(v % 3600 // 60):02}:{int(v % 60):02},{int(v % 1 * 1000):03}"
    for k in ks:
        print(f"{int(off // 60)}:{int(off % 60):02} スライド{k}")
        for a, b, l in R[k][1]: n += 1; g.write(f"{n}\n{z(off + a)} --> {z(off + b)}\n{l}\n\n")
        off += R[k][0]
