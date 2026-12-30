"""声を1本の音にする。使い方: python3 mix.py <作業フォルダ>（plan.json と voice/ を読み、mix.wav を作る）"""
import json, sys, wave
import numpy as np
W = sys.argv[1]; R = 48000; P = json.load(open(W + "/plan.json")); o = np.zeros(int((P[-1]["start"] + P[-1]["dur"]) * R), np.float32); u = []
for s in P:
    for i, t in enumerate(s["at"]):
        w = wave.open(f"{W}/voice/{s['id']}_{i}.wav"); assert w.getframerate() == R and w.getnchannels() == 1
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; k = int(t * R); o[k:k + len(x)] += x; u.append((t, t + len(x) / R, s["id"], i))
for a, b in zip(u, u[1:]): assert b[0] >= a[1] - .02, ("重なり", a, b)
pk = abs(o).max(); o *= min(1, .89 / pk); w = wave.open(W + "/mix.wav", "wb"); w.setparams((1, 2, R, 0, "NONE", "")); w.writeframes((o * 32767).astype(np.int16).tobytes()); print("文", len(u), "長さ", round(len(o) / R, 2), "一番大きい音", round(float(pk), 2))
