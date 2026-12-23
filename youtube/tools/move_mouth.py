"""顔のビデオ（話している実写）の口の動きを、新しい声に合わせて選んでつなぐ。顔・目・頭は元の映像のまま、口のまわりだけ替える。

使い方: python3 -I move_mouth.py <作業フォルダ> <話している顔mp4> <a01.wav などのフォルダ> <出力フォルダ> [番号,...]
"""
import os, subprocess, sys, wave
import cv2, numpy as np
from multiprocessing import Pool
W, SRC, AUD, OUT = sys.argv[1:5]; FPS = 25; SIZE = 480
Z = .6; CX, CY, CW = 18, 114, 480       # 小さくしてから切り取る位置
MOUTH = (257, 510, 88, 71)             # 口の中心と、替える広さ
def read(f):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.int16).astype(np.float32) / 32768
def feat(x, n):   # 1コマごとの声の形（メル）
    N, hop = 1024, 640; x = np.pad(x, (N // 2, N + hop * 2)); w = np.hanning(N); f = np.fft.rfftfreq(N, 1 / 16000); m = lambda h: 2595 * np.log10(1 + h / 700)
    e = np.linspace(m(80), m(7000), 26); B = np.array([np.clip(np.minimum((m(f) - e[i]) / (e[i + 1] - e[i]), (e[i + 2] - m(f)) / (e[i + 2] - e[i + 1])), 0, None) for i in range(24)])
    L = np.array([np.log(B @ (np.abs(np.fft.rfft(x[i * hop:i * hop + N] * w)) ** 2) + 1e-4) if i * hop + N <= len(x) else np.full(24, np.log(1e-4)) for i in range(n)])
    return L
def frames():
    c = cv2.VideoCapture(SRC); out = []
    while True:
        ok, f = c.read()
        if not ok: return out
        out.append(cv2.resize(f, None, fx=Z, fy=Z, interpolation=cv2.INTER_AREA))
def align(F):     # 目と鼻の位置を1コマ目に合わせる変換
    r = (138, 270, 246, 180); g = lambda f: cv2.GaussianBlur(cv2.resize(cv2.cvtColor(f[r[1]:r[1] + r[3], r[0]:r[0] + r[2]], cv2.COLOR_BGR2GRAY), None, fx=.8, fy=.8), (5, 5), 0)
    ref = g(F[0]); M = np.eye(2, 3, dtype=np.float32); out = []
    for f in F:
        try: _, M = cv2.findTransformECC(ref, g(f), M.copy(), cv2.MOTION_EUCLIDEAN, (3, 60, 1e-4), None, 5)
        except cv2.error: pass
        A = np.eye(3); A[:2] = M; S = np.array([[.8, 0, -r[0] * .8], [0, .8, -r[1] * .8], [0, 0, 1]]); out.append(np.linalg.inv(S) @ A @ S)   # 1コマ目の座標 → このコマの座標
    return np.array(out)
def make(k):
    x = read(f"{AUD}/a{k:02}.wav"); n = round(len(x) / 16000 * FPS); A = (feat(x, n) - MU) / SD; S = (SF - MU) / SD
    ea, es = A.mean(1), S.mean(1); D = np.stack([((S - a) ** 2).mean(1) for a in A]) + .8 * (ea[:, None] - es) ** 2
    qa = np.stack([len(x) and np.sqrt((x[i * 640:i * 640 + 640] ** 2).mean() + 1e-12) if i * 640 < len(x) else 0 for i in range(n)]) < .008
    D[qa] += 6 * OPEN[None] ** 2                          # 声がないときは、閉じた口を選ぶ
    J = JUMP; N = len(S); D = D.astype(np.float32); c = D[0].copy(); bk = np.zeros((n, N), np.int32); idx = np.arange(N)
    for t in range(1, n):
        g = c + 0; stay = np.r_[np.inf, c[:-1]]           # 続きのコマは無料、とぶときは口の形の差だけ損
        T = g[:, None] + J; b = T.argmin(0); v = T[b, idx]; u = stay <= v; bk[t] = np.where(u, idx - 1, b); c = np.where(u, stay, v) + D[t]
    p = [int(c.argmin())]
    for t in range(n - 1, 0, -1): p.append(int(bk[t][p[-1]]))
    p = p[::-1]; off = (k * 211) % N; H, Wd = F[0].shape[:2]; cx, cy, rx, ry = MOUTH; yy, xx = np.mgrid[:H, :Wd].astype(np.float32)
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2); mk = np.clip((1 - d) / .38, 0, 1); mk = (mk * mk * (3 - 2 * mk)).astype(np.float32)
    o = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{SIZE}x{SIZE}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-threads", "1", "-pix_fmt", "yuv420p", f"{OUT}/m{k:02}.mp4"], stdin=subprocess.PIPE)
    prev = None; crop = (slice(CY, CY + CW), slice(CX, CX + CW)); jumps = 0
    for t in range(n):
        q = (off + t) % (2 * N - 2); q = q if q < N else 2 * N - 2 - q; base = F[q]           # 顔は元の映像を行ったり来たり
        m = cv2.warpAffine(F[p[t]], TR[p[t]][:2], (Wd, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP).astype(np.float32)
        if t and p[t] != p[t - 1] + 1: jumps += 1; m = .5 * m + .5 * prev
        prev = m; I = np.linalg.inv(TR[q])[:2]
        w = cv2.warpAffine(m, I, (Wd, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); a = cv2.warpAffine(mk, I, (Wd, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)[..., None]
        ring = (a[..., 0] > .02) & (a[..., 0] < .5); w += np.clip((base[ring].mean(0) - w[ring].mean(0)), -12, 12)   # 肌の明るさを合わせる
        o.stdin.write((base * (1 - a) + w * a).clip(0, 255).astype(np.uint8)[crop].tobytes())
    o.stdin.close(); assert o.wait() == 0
    e = np.sqrt([(x[i * 640:i * 640 + 640] ** 2).mean() if (i + 1) * 640 <= len(x) else 0 for i in range(n)])
    return k, n, jumps, float(np.corrcoef(e, OPEN[p])[0, 1])
cv2.setNumThreads(1); os.makedirs(OUT, exist_ok=True)
F = frames(); sx = read(SRC); N = len(F); C = f"{W}/align.npy"
if os.path.exists(C): TR = np.load(C)
else: TR = align(F); np.save(C, TR)
SF = feat(sx, N); cx, cy, rx, ry = MOUTH; P = []; GAP = []
for f, t in zip(F, TR):
    g = cv2.warpAffine(f, t[:2], (f.shape[1], f.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)[cy - 34:cy + 40, cx - 54:cx + 54]; P.append(cv2.resize(g, (54, 37), interpolation=cv2.INTER_AREA).astype(np.float32))
    s = cv2.cvtColor(g[:, 38:70], cv2.COLOR_BGR2LAB).astype(np.float32); s = s[..., 1] - .12 * (128 - s[..., 0]).clip(0); s = s.mean(1); lip = np.where(s > np.percentile(s, 60))[0]; lo, hi = lip[0], lip[-1]; GAP.append(np.clip(s[lo:hi + 1].max() - s[lo:hi + 1], 0, None).sum())
P = np.array(P); V = P.reshape(N, -1); G = (V ** 2).sum(1); DD = np.sqrt(np.clip(G[:, None] + G - 2 * V @ V.T, 0, None) / V.shape[1])
sil = np.array([np.sqrt((sx[i * 640:i * 640 + 640] ** 2).mean()) if (i + 1) * 640 <= len(sx) else 0 for i in range(N)])
OPEN = np.array(GAP); a, b = np.percentile(OPEN, (5, 95)); OPEN = np.clip((OPEN - a) / (b - a), 0, 1).astype(np.float32); rest = int(OPEN.argmin())   # 口のあき
JUMP = np.roll(DD, -1, axis=0); JUMP[-1] = DD[-1]; JUMP = (.9 + .22 * JUMP).astype(np.float32); MU, SD = SF.mean(0), SF.std(0)
if __name__ == "__main__":
    if os.environ.get("CHECK"):
        cv2.imwrite(f"{W}/mouths.png", np.vstack([np.hstack([cv2.resize(P[i], (216, 148)) for i in np.argsort(OPEN)[a::N // 10][:10]]) for a in (0, 40)])); print("rest", rest, "corr src", np.corrcoef(sil, OPEN)[0, 1], "shift", np.abs(TR[:, :2, 2]).max(0))
        b = F[0].copy(); cv2.ellipse(b, (cx, cy), (rx, ry), 0, 0, 360, (0, 0, 255), 3); cv2.rectangle(b, (CX, CY), (CX + CW, CY + CW), (0, 255, 0), 3); cv2.imwrite(f"{W}/area.png", b)
    ks = [int(k) for k in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(1, 19)
    with Pool(4) as p:
        for r in p.imap_unordered(make, ks, chunksize=1): print(r, flush=True)
