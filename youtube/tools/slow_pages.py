"""声をゆっくりにする：速さを少し落とし、文と文の間をのばす。声は作り直さない（クレジット0）。

使い方: python3 -I slow_pages.py <元フォルダ> <新しいフォルダ> "8:0.93:0.6,9:0.93:0.9,…"（番号:速さ:のばす秒） [ページの終わりに足す秒]
"""
import json, os, shutil, subprocess, sys
import numpy as np
A, B, SPEC = sys.argv[1:4]; os.makedirs(B, exist_ok=True); T = json.load(open(f"{A}/times.json")); END = float(sys.argv[4]) if len(sys.argv) > 4 else 0; S = {int(k): (float(v), float(p)) for k, v, p in (x.split(":") for x in SPEC.split(","))}
for k in map(int, list(T)):
    f = f"{A}/a{k:02}.wav"; g = f"{B}/a{k:02}.wav"
    if k not in S: shutil.copy(f, g); continue
    v, add = S[k]; t = T[str(k)]; R = 48000
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", f"rubberband=tempo={v}:pitchq=quality", "-ac", "1", "-ar", str(R), "-f", "s16le", "-"], capture_output=True, check=True).stdout, np.int16)
    cut = [((a + b) / 2 / v) for a, b in t["quiet"] if b - a >= .55]; out = []; p = 0
    for c in cut: i = int(c * R); out += [x[p:i], np.zeros(int(add * R), np.int16)]; p = i
    out += [x[p:], np.zeros(int(END * R), np.int16)]; y = np.concatenate(out); m = lambda s: round(s / v + add * sum(c < s / v for c in cut), 3)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(R), "-ac", "1", "-i", "-", g], input=y.tobytes(), check=True)
    print(k, t["dur"], "→", round(len(y) / R, 2)); t.update(st=[m(s) for s in t["st"]], en=[m(s) for s in t["en"]], quiet=[[m(a), m(b)] for a, b in t["quiet"]], dur=len(y) / R)
json.dump(T, open(f"{B}/times.json", "w"), ensure_ascii=False)
