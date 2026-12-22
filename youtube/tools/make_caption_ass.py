"""音声の単語タイミングに原稿の字幕を合わせて ASS / SRT を作る。

使い方: python3 -I make_caption_ass.py <16kHz mono wav> <字幕txt> <出力(拡張子なし)> <幅> <高さ>
字幕txt: 1行 = 1画面。「|」で画面の中の改行。文字は原稿どおりに表示し、時間だけ音声認識から取る。
"""
import difflib, re, sys, wave
import numpy as np
from faster_whisper import WhisperModel

wav, txt, out, W, H = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
FONT = "Noto Sans CJK JP"
clean = lambda s: re.sub(r"[\s、。「」&＆|・]", "", s).lower().replace("さまざま", "様々").replace("皆さま", "皆様")
lines = [l.strip() for l in open(txt, encoding="utf-8") if l.strip()]

w = wave.open(wav)
a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
dur = len(a) / 16000
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
chars, times = [], []
for s in m.transcribe(a, language="ja", beam_size=2, word_timestamps=True, condition_on_previous_text=False)[0]:
    for x in s.words:
        t = clean(x.word)
        for i, c in enumerate(t):
            chars.append(c)
            times.append((x.start + (x.end - x.start) * i / len(t), x.start + (x.end - x.start) * (i + 1) / len(t)))

ref = "".join(clean(l) for l in lines)
hit = {}
for b in difflib.SequenceMatcher(None, ref, "".join(chars), autojunk=False).get_matching_blocks():
    for k in range(b.size):
        hit[b.a + k] = times[b.b + k]
print("match", round(len(hit) / len(ref), 3))

cues, p = [], 0
for l in lines:
    n = len(clean(l))
    got = [hit[i] for i in range(p, p + n) if i in hit]
    cues.append([got[0][0], got[-1][1], l])
    p += n
# 認識の開始時刻は前の「間」をふくみやすいので、声が出る所まで開始をずらす
hop = 160
db = 20 * np.log10(np.sqrt(np.convolve(a ** 2, np.ones(480) / 480, "same"))[::hop] + 1e-9)
quiet, st = [], None
for i, q in enumerate(np.append(db < -38, False)):
    if q and st is None: st = i
    if not q and st is not None:
        if (i - st) * hop / 16000 >= 0.12: quiet.append((st * hop / 16000, i * hop / 16000))
        st = None
for c in cues[1:]:
    for s, e in quiet:
        if s - 0.6 <= c[0] <= e and e < dur - 0.3:
            c[0] = e - 0.05
            break
for i, c in enumerate(cues):          # 次の字幕まで表示をのばす（最大0.6秒）
    nxt = cues[i + 1][0] if i + 1 < len(cues) else dur
    c[1] = min(nxt, c[1] + 0.6) if nxt - c[1] > 0.6 else nxt

def ts(t, srt=False):
    h, r = divmod(max(t, 0), 3600); mi, s = divmod(r, 60)
    return f"{int(h):02}:{int(mi):02}:{int(s):02},{int(s % 1 * 1000):03}" if srt else f"{int(h)}:{int(mi):02}:{s:05.2f}"

size = round(W * 0.056)
with open(out + ".ass", "w", encoding="utf-8") as f:
    f.write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FONT},{size},&H00FFFFFF,&H00FFFFFF,&H005F3A1F,&H80000000,-1,0,0,0,100,100,0,0,1,5,1,2,30,30,{round(H * 0.05)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""")
    for s, e, l in cues:
        f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{l.replace('|', chr(92) + 'N')}\n")
with open(out + ".srt", "w", encoding="utf-8") as f:
    for i, (s, e, l) in enumerate(cues, 1):
        f.write(f"{i}\n{ts(s, True)} --> {ts(e, True)}\n{l.replace('|', chr(10))}\n\n")
for s, e, l in cues: print(f"{s:6.2f}-{e:6.2f} {e - s:4.1f}s {l}")
