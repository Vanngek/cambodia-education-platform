"""声（v1.wav…）と台本を合わせて、スライドごとの音声と文字の時刻を作る。

使い方: python3 -I align_episode.py <作業フォルダ> <台本txt> "1,2,3;4,5,6;..."（声1本ごとのスライド番号）
作業フォルダに v1.wav…（16kHz mono は自動で作る）を置く。出力: a01.wav…（48kHz）と times.json
"""
import difflib, json, re, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
W, TXT = sys.argv[1:3]; MAP = [[int(k) for k in g.split(",")] for g in sys.argv[3].split(";")]
clean = lambda s: re.sub(r"[\s、。「」&＆・,\.%]", "", s).lower().replace("gemini", "ジェミニ").replace("google", "グーグル").replace("app store", "アップストア")
norm = lambda s: clean(re.sub("app ?store", "アップストア", re.sub("google ?play", "グーグルプレイ", s, flags=re.I), flags=re.I))
note = {int(m[1]): m[2].strip() for m in re.finditer(r"【(\d+)】[^\n]*\n(.*?)(?=\n\n【|\Z)", open(TXT, encoding="utf-8").read(), re.S)}
def rd(p): w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
def job(n):
    from faster_whisper import WhisperModel
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/v{n}.wav", "-ar", "16000", "-ac", "1", f"{W}/w{n}.wav"], check=True)
    a = rd(f"{W}/w{n}.wav"); m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=1); out = []
    for s in m.transcribe(a, language="ja", beam_size=2, word_timestamps=True, condition_on_previous_text=False)[0]:
        out += [(x.word, float(x.start), float(x.end)) for x in s.words]
    return out
if __name__ == "__main__":
    with Pool(4) as p: res = p.map(job, range(1, len(MAP) + 1), chunksize=1)
    T = {}
    for n, (words, sl) in enumerate(zip(res, MAP), 1):
        ch, tm = [], []
        for w, s, e in words:
            t = norm(w)
            for i, c in enumerate(t): ch.append(c); tm.append((s + (e - s) * i / len(t), s + (e - s) * (i + 1) / len(t)))
        ref = "".join(norm(note[k]) for k in sl); hit = {}
        for b in difflib.SequenceMatcher(None, ref, "".join(ch), autojunk=False).get_matching_blocks():
            for k in range(b.size): hit[b.a + k] = tm[b.b + k]
        ks = sorted(hit); st = np.interp(range(len(ref)), ks, [hit[k][0] for k in ks]); en = np.interp(range(len(ref)), ks, [hit[k][1] for k in ks])
        a = rd(f"{W}/w{n}.wav"); dur = len(a) / 16000
        db = 20 * np.log10(np.sqrt(np.convolve(a ** 2, np.ones(480) / 480, "same"))[::160] + 1e-9); q = []; s0 = None
        for i, z in enumerate(np.append(db < -40, False)):
            if z and s0 is None: s0 = i
            if not z and s0 is not None:
                if i - s0 >= 12: q.append((s0 / 100, i / 100))
                s0 = None
        print(f"--- 声{n} {dur:.1f}秒 一致 {len(hit) / len(ref):.2f}"); print("".join(w for w, *_ in words))
        cut = [0.0]; p = 0
        for k in sl[:-1]:
            p += len(norm(note[k])); mid = (en[p - 1] + st[p]) / 2
            c = max((x for x in q if x[1] > en[p - 1] - .8 and x[0] < st[p] + .8), key=lambda x: x[1] - x[0], default=(mid, mid)); cut.append((c[0] + c[1]) / 2)
            print("  切れ目", k, "間", round(c[1] - c[0], 2))
        cut.append(dur); p = 0
        for k, c0, c1 in zip(sl, cut, cut[1:]):
            L = len(norm(note[k]))
            v = [i for i in np.where(db[int(c0 * 100):int(c1 * 100)] > -40)[0]]; b0 = max(c0, c0 + v[0] / 100 - .1); b1 = min(c1, c0 + v[-1] / 100 + .15)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{b0}", "-to", f"{b1}", "-i", f"{W}/v{n}.wav", "-af", "adelay=350:all=1,apad=pad_dur=0.65", "-ar", "48000", "-ac", "1", f"{W}/a{k:02}.wav"], check=True)
            off = .35 - b0
            qq = [(x + off, y + off) for x, y in q if x > b0 and y < b1]
            T[k] = dict(note=note[k], dur=b1 - b0 + 1.0, st=[round(float(x + off), 3) for x in st[p:p + L]], en=[round(float(x + off), 3) for x in en[p:p + L]], quiet=qq); p += L
    json.dump(T, open(f"{W}/times.json", "w"), ensure_ascii=False); print("合計", round(sum(t["dur"] for t in T.values())), "秒")
