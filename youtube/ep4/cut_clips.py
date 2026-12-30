"""録画から、使うところだけを切る。使い方: python3 cut_clips.py <録画のフォルダ> <作業フォルダ>　CLIPS: 名前 → (録画の名前の一部, [(はじまり秒, おわり秒, 速さ)])。個人の情報や広告が写る時間は入れない"""
import glob, os, shutil, subprocess, sys
from multiprocessing.pool import ThreadPool
U, W = sys.argv[1:3]
CLIPS = {"fa": ("IMG_4968", [(0.2, 13.2, 1)]), "fb": ("IMG_4968", [(13.4, 26, 1)]),
         "ma": ("1798632287", [(4.4, 16, 1.5)]), "mb": ("1798632287", [(18.3, 24.4, 1.6)]),
         "ia": ("1798633048", [(11.8, 13, 1), (16.6, 27, 1)]), "sa": ("1798633207", [(6.2, 7.7, 1.2), (13.4, 19, 1.3)])}
def seg(a):
    k, i, f, (s, e, v) = a; x = ",crop=720:960:0:30" if k[0] == "f" else ""
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(s), "-t", str(e - s), "-i", f, "-an", "-vf", f"fps=60,setpts=PTS/{v},fps=25" + x, "-q:v", "2", f"{W}/clips/{k}/{i}_%04d.jpg"], check=True)
J = []
for k, (n, l) in CLIPS.items():
    d = f"{W}/clips/{k}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); f = glob.glob(f"{U}/*{n}*.mp4")[0]; J += [(k, i, f, s) for i, s in enumerate(l)]
with ThreadPool(4) as p: p.map(seg, J)
N = {}
for k in CLIPS:
    d = f"{W}/clips/{k}"; F = sorted(os.listdir(d)); N[k] = len(F)
    for n, f in enumerate(F, 1): os.rename(f"{d}/{f}", f"{d}/{n:04}.jpg")
open(W + "/clips/list.js", "w").write("window.CLIPN=" + str(N)); print({k: n / 25 for k, n in N.items()})
