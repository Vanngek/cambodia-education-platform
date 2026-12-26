"""口だけを替えないで、話している顔のビデオを丸ごと使い、速さと間だけを新しい声に合わせる（自然に見える）。
使い方: python3 natural_face.py <作業フォルダ> <元の顔mp4> <aud> <出力フォルダ> <番号,...>  （環境変数 FACE は move_mouth.py と同じ）
元のビデオの続きを 0.5〜1.5倍の速さで使い、声がない所だけで別の場面へ移る。"""
import os, subprocess, sys
import cv2, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import move_mouth as m
F, N, OPEN = m.F, m.N, m.OPEN; H, Wd = F[0].shape[:2]; O2 = np.interp(np.arange(2 * N - 1) / 2, np.arange(N), OPEN); M = len(O2)
SM = np.array([cv2.resize(cv2.cvtColor(F[i // 2], cv2.COLOR_BGR2GRAY), (45, 60), interpolation=cv2.INTER_AREA).astype(np.float32).ravel() for i in range(M)])
G = (SM ** 2).sum(1); DD = np.sqrt(np.clip(G[:, None] + G - 2 * SM @ SM.T, 0, None) / SM.shape[1])
U = [0] + [i for i in range(1, N) if np.abs(F[i].astype(np.int16)[::8, ::8] - F[i - 1][::8, ::8]).mean() > .35]   # 本当に新しい絵のコマ（元は16コマ/秒）
DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM) if __name__ == "__main__" else None
def at(s):     # 元の時刻 s（コマ）の絵を、前後の絵から動きを読んで作る
    j = int(np.searchsorted(U, s, "right")) - 1; a = U[j]
    if j + 1 >= len(U): return F[a]
    b = U[j + 1]; r = (s - a) / (b - a)
    if r < .06 or b - a > 4: return F[a]
    if r > .94: return F[b]
    A, B = F[a], F[b]; ga, gb = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (A, B)); fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f = fl.calc(ga, gb, None); g = fl.calc(gb, ga, None); r = np.float32(r)
    yy, xx = np.mgrid[:H, :Wd].astype(np.float32)
    p = cv2.remap(A, xx - r * f[..., 0], yy - r * f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); q = cv2.remap(B, xx - (1 - r) * g[..., 0], yy - (1 - r) * g[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(p, 1 - r, q, r, 0)
def path(k):
    x = m.read(f"{m.AUD}/a{k:02}.wav"); n = round(len(x) / 640); lv = np.array([20 * np.log10(np.sqrt((x[max(0, i * 640 - 160):i * 640 + 800] ** 2).mean() + 1e-12)) if i * 640 < len(x) else -90 for i in range(n)])
    top = np.percentile(lv[lv > -45], 92); want = np.clip((lv - (top - 24)) / 24, 0, 1) ** 1.3; want = np.r_[want[1:], want[-1]]; q = lv < top - 26; talk = np.where(~q)[0]; n = min(n, talk[-1] + 40)
    ST = [(1, .10), (2, 0), (3, .06)]; c = 4 * (want[0] - O2) ** 2; bk = np.zeros((n, M), np.int32); idx = np.arange(M)
    for t in range(1, n):
        best = np.full(M, np.inf); b = np.zeros(M, int)
        for s, w in ST:
            v = np.r_[np.full(s, np.inf), c[:-s] + w]; u = v < best; best = np.where(u, v, best); b = np.where(u, idx - s, b)
        pen = 1.8 if q[t] else (4 if want[t] < .25 else 12)
        T = c[:, None] + pen + .16 * DD; j = T.argmin(0); v = T[j, idx]; u = v < best; best = np.where(u, v, best); b = np.where(u, j, b)
        bk[t] = b; c = best + 4 * (want[t] - O2) ** 2
    p = [int(c.argmin())]
    for t in range(n - 1, 0, -1): p.append(int(bk[t][p[-1]]))
    p = np.array(p[::-1]); J = [t for t in range(1, n) if not 0 < p[t] - p[t - 1] < 4]
    s = p / 2.; e = [0] + J + [n]
    for a, b in zip(e, e[1:]):                                   # 速さをなめらかにする
        if b - a > 7: z = np.pad(s[a:b] - np.linspace(s[a], s[b - 1], b - a), 3, mode="edge"); s[a:b] = np.linspace(s[a], s[b - 1], b - a) + np.convolve(z, np.ones(7) / 7, "valid")
    cr = [round(float(np.corrcoef(np.roll(want, d)[5:n - 5], np.interp(s, np.arange(N), OPEN)[5:n - 5])[0, 1]), 2) for d in (-2, 0, 2)] if n <= len(want) else 0
    return s.clip(0, N - 1), J, n, cr
def draw(a):
    k, s, J, i0, i1 = a; o = []
    for t in range(i0, i1):
        f = at(s[t])
        for j in J:                                               # つなぎ目は 0.24秒かけて重ねる
            if j - 3 <= t < j + 3:
                r = (t - j + 3.5) / 6; o2 = s[j - 1] + (t - j + 1) if t >= j else s[j] + (t - j); g = at(float(np.clip(o2, 0, N - 1))); f = cv2.addWeighted(f, r if t >= j else 1 - r, g, 1 - r if t >= j else r, 0)
        cv2.imwrite(f"{m.OUT}/{k:02}_{t + 1:04}.jpg", f, [cv2.IMWRITE_JPEG_QUALITY, 93])
if __name__ == "__main__":
    print("本当のコマ", len(U), "/", N)
    for k in [int(v) for v in sys.argv[5].split(",")]:
        s, J, n, cr = path(k); print(k, "長さ", n / 25, "つなぎ目", [round(j / 25, 2) for j in J], "口と声の合い", cr, flush=True)
        if os.environ.get("DRY"): continue
        with Pool(4) as P: P.map(draw, [(k, s, J, a, min(n, a + 15)) for a in range(0, n, 15)], chunksize=1)
