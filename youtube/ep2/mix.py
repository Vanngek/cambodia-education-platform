"""全部の声と、Museのビデオの音を、1本の音にする。使い方: python3 mix.py <作業フォルダ>（plan.json と voice/ を読み、mix.wav を作る）"""
import glob, json, os, sys, wave
import numpy as np
W = sys.argv[1]; R = 48000; P = json.load(open(W + "/plan.json")); S = {s["id"]: s for s in P}
def rd(f):
    w = wave.open(f); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    x = x.reshape(-1, w.getnchannels()).mean(1); r = w.getframerate()
    return x if r == R else np.interp(np.arange(int(len(x) * R / r)) * r / R, np.arange(len(x)), x)
def part(x, a, b, f=.06):
    y = x[int(a * R):int(b * R)].copy(); n = int(f * R); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); return y
o = np.zeros(int((P[-1]["start"] + P[-1]["dur"]) * R), np.float32); used = []
def put(x, t, n):
    i = int(t * R); x = x[:len(o) - i]; o[i:i + len(x)] += x; used.append((t, t + len(x) / R, n))
F = W + "/../face2/aud/"; v = [s for s in P if s["voice"] is not None]
put(rd(F + "a01.wav"), v[0]["start"], "a01"); put(rd(F + "a02.wav"), v[1]["voice"] - .5, "a02")
for s in P:
    for i, t in enumerate(s["at"]):
        f = f"{W}/voice/{s['id']}_{i}.wav"
        if os.path.exists(f): put(rd(f), t, f"{s['id']}/{i}")
put(part(rd(W + "/k2.wav"), .9, 5.5) * 1.2, S["sample"]["clips"]["s2"] + .5 + .9, "s2")  # 録画の音には人の声が入るので、同じ声のきれいなファイルを使う
put(rd(W + "/f2.wav"), S["fix"]["clips"]["f2"], "f2")
put(part(rd(W + "/k2.wav"), 10, 30) * 1.2, S["result"]["clips"]["k4"], "k4")  # 完成ビデオは場面2から見せる
miss = {"a01", "a02", "s2", "f2", "k4"} - {u[2] for u in used}; assert not miss, f"音がない: {miss}"
used.sort()
for a, b in zip(used, used[1:]):
    if b[0] < a[1] - .02: print("重なり", a, b)
pk = abs(o).max(); o *= min(1, .89 / pk)
w = wave.open(W + "/mix.wav", "wb"); w.setparams((1, 2, R, 0, "NONE", "")); w.writeframes((o * 32767).astype(np.int16).tobytes()); print("音の部品", len(used), "一番大きい音", round(float(pk), 2), "長さ", round(len(o) / R, 2))
