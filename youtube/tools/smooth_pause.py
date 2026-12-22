"""声のない「間」で口だけ動くコマを抜き、前後をオプティカルフローでなめらかにつなぐ。

使い方: python3 -I smooth_pause.py <入力mp4> <入力srt> <出力mp4> <出力srt> <i:j:n> [...]
i:j:n = コマ i の手前まで残し、つなぎを n コマ入れて、コマ j から再開（25fps、i:j は声のない所だけ）
"""
import re, subprocess, sys, tempfile, os
import cv2, numpy as np
SRC, SRT, OUT, OSRT = sys.argv[1:5]
J = sorted(tuple(map(int, a.split(":"))) for a in sys.argv[5:])
FPS = 25
W, H = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", SRC]).decode().strip().strip(",").split(","))

def frame(k):   # YUV のまま扱い、白い壁の色が変わらないようにする
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"trim=start_frame={k}:end_frame={k+1},setpts=PTS-STARTPTS", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "yuv444p", "-"], capture_output=True, check=True).stdout
    return np.ascontiguousarray(np.frombuffer(r, np.uint8).reshape(3, H, W).transpose(1, 2, 0))

X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
warp = lambda im, f, t: cv2.remap(im, X - t * f[..., 0], Y - t * f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
tmp = tempfile.mkdtemp()
inp, vf, af, vl, al, pos, cuts = [], [], [], "", "", 0, []
for n, (i, j, m) in enumerate(J):
    a, b = frame(i - 1), frame(j)
    ga, gb = (np.ascontiguousarray(z[..., 0]) for z in (a, b))
    f01, f10 = (cv2.GaussianBlur(dis.calc(p, q, None), (0, 0), 6) for p, q in ((ga, gb), (gb, ga)))
    raw = os.path.join(tmp, f"{n}.raw")
    with open(raw, "wb") as fh:
        for k in range(1, m + 1):
            t = k / (m + 1); t = t * t * (3 - 2 * t)
            z = np.clip((1 - t) * warp(a, f01, t) + t * warp(b, f10, 1 - t), 0, 255).round().astype(np.uint8)
            fh.write(np.ascontiguousarray(z.transpose(2, 0, 1)).tobytes())
    inp += ["-f", "rawvideo", "-pix_fmt", "yuv444p", "-s", f"{W}x{H}", "-r", str(FPS), "-i", raw]
    A, B = i / FPS, (j - m) / FPS
    a0 = cuts[-1][1] if cuts else 0
    vf += [f"[0:v]trim=start_frame={pos}:end_frame={i},setpts=PTS-STARTPTS,format=yuv420p[a{n}]", f"[{n+1}:v]format=yuv420p,setsar=1[m{n}]"]
    af.append(f"[0:a]atrim={a0}:{A},asetpts=PTS-STARTPTS[s{n}]")
    vl += f"[a{n}][m{n}]"; al += f"[s{n}]"; pos = j; cuts.append((A, B))
    print(f"{A:.2f}-{j/FPS:.2f}s: {B-A:.2f}s 短縮")
N = len(J)
vf.append(f"[0:v]trim=start_frame={pos},setpts=PTS-STARTPTS,format=yuv420p[z]"); af.append(f"[0:a]atrim={cuts[-1][1]},asetpts=PTS-STARTPTS[y]")
fc = ";".join(vf + af) + f";{vl}[z]concat=n={2*N+1}:v=1:a=0,fps={FPS}[v];{al}[y]concat=n={N+1}:v=0:a=1[o]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, *inp, "-filter_complex", fc, "-map", "[v]", "-map", "[o]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-c:a", "aac", "-b:a", "192k", OUT], check=True)

def shift(m):
    h, mi, s = m[0].replace(",", ".").split(":"); t0 = int(h) * 3600 + int(mi) * 60 + float(s)
    t = t0 - sum(min(max(t0 - A, 0), B - A) for A, B in cuts)
    t = round(t * 1000)
    return f"{t//3600000:02}:{t//60000%60:02}:{t//1000%60:02},{t%1000:03}"
open(OSRT, "w", encoding="utf-8").write(re.sub(r"\d\d:\d\d:\d\d,\d{3}", shift, open(SRT, encoding="utf-8").read()))
