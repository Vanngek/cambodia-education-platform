"""携帯の録画から、使うところだけを切って、1コマずつの絵にする。使い方: python3 cut_recording.py <録画1> <録画2> <録画3> <録画4> <完成ビデオ> <作業フォルダ>
CLIPS: 名前 → [(はじまり秒, おわり秒, 速さ, [(隠す場所 x,y,幅,高さ)...])]"""
import os, shutil, subprocess, sys
from multiprocessing.pool import ThreadPool
V, V2, V3, V4, V5, W = sys.argv[1:7]     # V=ChatGPTとMuseの録画、V2=Museのサンプルの録画（s…）、V3=直してもらう録画（f…）、V4=保存の録画（g1）、V5=Museが作った30秒のファイル（k…）
TOP = (0, 40, 592, 100); CHAT1, CHAT2, NAME = (0, 50, 296, 282), (0, 50, 296, 166), (8, 304, 46, 24)      # 前のチャット、名前は見せない
CLIPS = {"c1": [(65, 70, 1, []), (84, 100, 5, []), (104.6, 109, 1, [])],
         "c2": [(113.6, 118.6, 1, []), (119, 129, 3, [])],
         "c3": [(164, 168, 1, []), (173.6, 176, 1, []), (179.8, 184.8, 1, [])],
         "c4": [(195.8, 198, 1, [])],
         "m1": [(223, 225.6, 1, []), (230, 233, 1, []), (284, 285.3, 1, [])],
         "m2": [(301, 303.4, 1, [CHAT1]), (303.6, 304.6, 1, [CHAT2]), (311, 312.3, 1, [CHAT2]), (313, 314.6, 1, [])],
         "m3": [(314.6, 317, 1, []), (317, 324.4, 4, []), (325.6, 329, 1, [NAME]), (329, 384, 16, [NAME])],
         "s1": [(21.5, 24.3, 1, [TOP]), (24.3, 25.3, 1, [])],
         "s2": [(35.4, 42.4, 1, [])],
         "s4": [(98.6, 99.2, 1, [])],
         "s3": [(99.2, 101.8, 2, []), (111, 114.3, 1, []), (114.6, 116.5, 1, []), (122.2, 125, 1, []), (125, 140, 8, [])],
         "f1": [(9, 11.2, 1, [TOP]), (11.2, 13, 1, [])],
         "f2": [(26.5, 32.7, 1, [])],
         "f3": [(71, 73.4, 1, [(0, 600, 592, 456)]), (74, 92, 6, [(0, 600, 592, 300)]), (92.6, 94, 1, [(0, 600, 592, 185)]), (99, 103.2, 1, [(0, 600, 592, 72)])],
         "g1": [(22, 22.9, 1, []), (23.4, 24.7, .5, []), (25, 25.6, 1, []), (26.4, 28.6, 1, [])],
         "k2": [(0, 30, 1, [])], "k4": [(10, 30, 1, [])],
         "k3": [(2.5, 6, 1, []), (11, 15, 1, []), (21, 24, 1, []), (28, 29.9, 1, [])]}
def seg(a):
    f, (s, e, v, hide) = a; g = f"[0:v]fps=60,setpts=PTS/{v},fps=25{',scale=720:-2' if os.path.basename(f)[0] == 'k' else ''}[v0]"
    for i, (x, y, w, h) in enumerate(hide): g += f";[v{i}]split[a{i}][b{i}];[b{i}]crop={w}:{h}:{x}:{y},boxblur=9:3:5:3[c{i}];[a{i}][c{i}]overlay={x}:{y}[v{i + 1}]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", str(e - s), "-i", {"s": V2, "f": V3, "g": V4, "k": V5}.get(os.path.basename(f)[0], V), "-filter_complex", g, "-map", f"[v{len(hide)}]", "-q:v", "2", f + "_%04d.jpg"], check=True)
os.makedirs(W + "/seg", exist_ok=True); jobs = [(f"{W}/seg/{k}{i}", s) for k, l in CLIPS.items() for i, s in enumerate(l)]
for f in os.listdir(W + "/seg"): os.remove(f"{W}/seg/{f}")
with ThreadPool(4) as p: p.map(seg, jobs)
for k, l in CLIPS.items():
    d = f"{W}/clips/{k}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); n = 0
    for i in range(len(l)):
        for f in sorted(x for x in os.listdir(W + "/seg") if x.startswith(f"{k}{i}_")): n += 1; shutil.copy(f"{W}/seg/{f}", f"{d}/{n:04}.jpg")
    print(k, n, n / 25)
open(W + "/clips/list.js", "w").write("window.CLIPN=" + str({k: len(os.listdir(f"{W}/clips/{k}")) for k in CLIPS}))
