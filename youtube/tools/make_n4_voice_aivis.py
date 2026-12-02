"""AivisSpeech でナレーション音声を作り、字幕入り動画に重ねる。

前提: AivisSpeech Engine が http://127.0.0.1:10101 で起動していること。
Usage: python3 -I youtube/tools/make_n4_voice_aivis.py youtube/output [style_id]  （男性: 阿井田 茂 Calm = 1310138977）
入力: n4_grammar30_vi_my.mp4, timeline.json, sfx.wav
出力: n4_grammar30_vi_my_voice.mp4, narration.wav
"""
import io, json, os, subprocess, sys, urllib.parse, urllib.request, wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_n4_narration import line_for  # noqa: E402

ENGINE = "http://127.0.0.1:10101"
SR = 44100
LEAD = 0.4       # 場面が始まってから話し始めるまでの秒数
TAIL = 0.5       # 場面の終わりに残す余白
BASE_SPEED = 1.0
COUNT = ["ご", "よん", "さん", "に", "いち"]


def post(path, params, body=None):
    url = f"{ENGINE}{path}?{urllib.parse.urlencode(params)}"
    data = json.dumps(body).encode() if body is not None else b""
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    return urllib.request.urlopen(req, timeout=300).read()


def default_style():
    speakers = json.loads(urllib.request.urlopen(f"{ENGINE}/speakers", timeout=30).read())
    return speakers[0]["styles"][0]["id"], f'{speakers[0]["name"]}（{speakers[0]["styles"][0]["name"]}）'


def synth(text, style, speed):
    q = json.loads(post("/audio_query", {"text": text, "speaker": style}))
    q["speedScale"] = speed
    q["outputSamplingRate"] = SR
    q["outputStereo"] = False
    q["prePhonemeLength"] = 0.05
    q["postPhonemeLength"] = 0.1
    wav = post("/synthesis", {"speaker": style}, q)
    with wave.open(io.BytesIO(wav)) as w:
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return pcm


def fit(text, style, slot):
    """slot 秒に収まるよう、必要なら話す速さを上げる。"""
    speed = BASE_SPEED
    pcm = synth(text, style, speed)
    while len(pcm) / SR > slot and speed < 1.5:
        speed = min(1.5, speed * (len(pcm) / SR) / slot * 1.03)
        pcm = synth(text, style, speed)
    return pcm, speed


SPOKEN_FIX = [("〜", ""), ("（", "、"), ("）", ""), ("／", "、"), ("N4", "エヌよん"), ("N3", "エヌさん"),
              ("ふつう形", "ふつうけい"), ("来月 国に", "来月 くにに")]


# スペースを消したあと、ひらがなの区切りをまちがえやすい語を漢字にする
KANJI_FIX = [("いみは", "意味は"), ("きもち", "気持ち"), ("ちがい", "違い"), ("のんだ", "飲んだ"), ("よそう", "予想"),
             ("しえきけい", "使役形"), ("うけみけい", "受身形"), ("めいれいけい", "命令形"), ("つよいめいれい", "強い命令")]
ENGINE_PY = os.environ.get("AIVIS_PY", "/home/user/aivis-project/aivisspeech-engine/.venv/bin/python")


def spoken(text):
    """読み上げ用に、記号や読み間違えやすい語を直す（画面・台本の文字はそのまま）。"""
    for a, b in SPOKEN_FIX:
        text = text.replace(a, b)
    text = text.replace(" ", "").replace("\u3000", "")  # やさしい日本語の分かち書きは形態素解析をまどわせる
    for a, b in KANJI_FIX:
        text = text.replace(a, b)
    return text


def particles(texts):
    """助詞の「は」「へ」を「わ」「え」に書きかえる（AivisSpeech の venv の pyopenjtalk を使う）。"""
    tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jp_particles.py")
    r = subprocess.run([ENGINE_PY, "-I", tool], input=json.dumps(texts, ensure_ascii=False), capture_output=True,
                       text=True, check=True, cwd="/")
    return [x["text"] for x in json.loads(r.stdout)]


def place(track, pcm, t):
    i = int(t * SR)
    track[i:i + len(pcm)] += pcm[: max(0, len(track) - i)]


def main(out_dir, style=None):
    if style is None:
        style, label = default_style()
    else:
        style, label = int(style), f"style {style}"
    print("voice:", label)
    tl = json.load(open(os.path.join(out_dir, "timeline.json"), encoding="utf-8"))
    merged = []
    for seg in tl:
        if merged and merged[-1]["tag"] == seg["tag"]:
            merged[-1]["dur"] += seg["dur"]
        else:
            merged.append(dict(seg))
    total = merged[-1]["start"] + merged[-1]["dur"]
    voice = np.zeros(int(SR * (total + 1)), dtype=np.float32)
    count_pcm = [synth(c, style, 1.1) for c in COUNT]
    fast = []
    texts = particles([spoken(line_for(seg["tag"])[1].split("……")[0].strip()) for seg in merged])
    for seg, text in zip(merged, texts):
        is_quiz = seg["tag"].startswith("quiz")
        slot = (seg["dur"] - 5 if is_quiz else seg["dur"]) - LEAD - TAIL
        pcm, speed = fit(text, style, slot)
        if speed > BASE_SPEED + 0.01:
            fast.append(f'{seg["tag"]} x{speed:.2f}')
        place(voice, pcm, seg["start"] + LEAD)
        if is_quiz:
            for k, c in enumerate(count_pcm):  # 5 seconds countdown in the last 5s
                place(voice, c, seg["start"] + seg["dur"] - 5 + k + 0.05)
    with wave.open(os.path.join(out_dir, "sfx.wav")) as w:
        sfx = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    mix = voice.copy()
    n = min(len(mix), len(sfx))
    mix[:n] += sfx[:n] * 0.5
    peak = np.max(np.abs(mix)) or 1
    mix = mix / peak * 0.9
    wav_path = os.path.join(out_dir, "narration.wav")
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    src = os.path.join(out_dir, "n4_grammar30_vi_my.mp4")
    out = os.path.join(out_dir, "n4_grammar30_vi_my_voice.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", wav_path, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart", out],
                   check=True)
    print(out)
    print(f"{len(fast)} segments sped up:", ", ".join(fast) if fast else "none")


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "youtube/output"),
         sys.argv[2] if len(sys.argv) > 2 else None)
