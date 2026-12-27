"""声のファイルを、文ごとに切る。使い方: python3 split_voice.py <作業フォルダ> <声1.wav> <場面id,...> [<声2.wav> <場面id,...> ...]
出力: <作業フォルダ>/voice/場面_番号.wav と voice/voice.js（文の長さ）"""
import difflib, json, os, re, subprocess, sys, wave
import numpy as np
from multiprocessing import Pool
W = sys.argv[1]; P = {s["id"]: s for s in json.load(open(W + "/plan.json"))}
N = [("chatgpt", "チャットジーピーティー"), ("チャットgpt", "チャットジーピーティー"), ("muse", "ミューズ"), ("n5", "エヌファイブ"), ("appstore", "アップストア"), ("iphone", "アイフォーン"), ("アイフォン", "アイフォーン"), ("ai", "エーアイ"), ("usb", "ユーエスビー"), ("一", "1"), ("二", "2"), ("三", "3"), ("四", "4"), ("ひとつ", "1つ"), ("ふたつ", "2つ"), ("みっつ", "3つ"), ("よっつ", "4つ"), ("meta", "メタ"), ("from", "フロム"), ("line", "ライン"), ("facebook", "フェイスブック"), ("instagram", "インスタグラム"), ("gmail", "ジーメール")]
def norm(s):
    s = re.sub(r"（.*?）|[\s／、。「」？！・,.?!]", "", s).lower()
    for a, b in N: s = s.replace(a, b)
    return s
def hear(f):
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2); o = []
    w = wave.open(f); y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    for s in m.transcribe(y, language="ja", word_timestamps=True, condition_on_previous_text=False)[0]: o += [(w.word, w.start, w.end) for w in s.words]
    return o
def job(a):
    f, ids = a; lines = [(k, i, l) for k, _, w in (q.partition(":") for q in ids) for i, l in enumerate(P[k]["lines"]) if not (k == "end" and i > 1) and (not w or str(i) in w.split("+"))]   # "dl:1+2" = その番号の文だけ
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", f + ".48.wav"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f + ".48.wav", "-ar", "16000", f + ".16.wav"], check=True)
    H = hear(f + ".16.wav"); c = []; t = []
    for w, s, e in H:
        n = norm(w); c += n; t += [(s + (e - s) * j / max(1, len(n)), s + (e - s) * (j + 1) / max(1, len(n))) for j in range(len(n))]
    T = "".join(norm(l) for _, _, l in lines); M = {}
    for b in difflib.SequenceMatcher(None, T, "".join(c), autojunk=False).get_matching_blocks():
        for j in range(b.size): M[b.a + j] = b.b + j
    w = wave.open(f + ".48.wav"); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; h = 480
    db = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); q = db < -42; G = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i >= 12: G.append((i / 100, j / 100))
            i = j
        i += 1
    B = [(0, next(g[1] for g in G) if G[0][0] == 0 else 0)]; p = 0; rep = []
    for k, (a, b) in enumerate(zip(lines, lines[1:])):
        p += len(norm(a[2])); l = next((t[M[z]][1] for z in range(p - 1, p - 7, -1) if z in M), None); r = next((t[M[z]][0] for z in range(p, p + 6) if z in M), None)
        e = (l + r) / 2 if l and r else (l or r); g = max((g for g in G if g[0] > B[-1][1] + .3 and abs((g[0] + g[1]) / 2 - e) < 1.2), key=lambda g: min(g[1] - g[0], .8) - .5 * abs((g[0] + g[1]) / 2 - e)); B.append(g); rep.append(g[1] - g[0])
    end = max(i for i in range(len(q)) if not q[i]) / 100 + .05; o = {}
    for n, (k, i, l) in enumerate(lines):
        s = max(0, B[n][1] - .05); e = (B[n + 1][0] + .08) if n + 1 < len(B) else end; y = x[int(s * 48000):int(e * 48000)].copy(); y[:240] *= np.linspace(0, 1, 240); y[-960:] *= np.linspace(1, 0, 960)
        v = wave.open(f"{W}/voice/{k}_{i}.wav", "wb"); v.setparams((1, 2, 48000, 0, "NONE", "")); v.writeframes((y * 32767).astype(np.int16).tobytes()); v.close(); o[f"{k}/{i}"] = round(e - s, 3)
        got = "".join(w for w, a, b in H if s - .15 <= (a + b) / 2 <= e + .15); r = difflib.SequenceMatcher(None, norm(l), norm(got)).ratio(); print(f"{k}/{i} {e - s:.2f}s {len(norm(l)) / (e - s):.1f}字/秒 {'' if r > .85 else '★ ' + l + ' → ' + got}")
    return o
if __name__ == "__main__":
    os.makedirs(W + "/voice", exist_ok=True); v = W + "/voice/voice.js"; A = [(sys.argv[i], sys.argv[i + 1].split(",")) for i in range(2, len(sys.argv), 2)]; o = json.loads(open(v).read().split("=", 1)[1]) if os.path.exists(v) else {}   # 前に作った文は残す
    with Pool(2) as p:
        for r in p.map(job, A): o |= r
    open(W + "/voice/voice.js", "w").write("window.LD=" + json.dumps(o)); print(len(o), "文", round(sum(o.values()), 1), "秒")
