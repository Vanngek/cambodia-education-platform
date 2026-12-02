"""助詞の「は」「へ」を発音どおり「わ」「え」に書きかえる（AivisSpeech エンジンの venv の python で実行）。

stdin: JSON の文字列リスト / stdout: [{"text": 書きかえ後, "pron": 読み}] の JSON
"""
import json, sys

import pyopenjtalk

out = []
for text in json.load(sys.stdin):
    res, pron = [], []
    for w in pyopenjtalk.run_frontend(text):
        s = w["string"]
        if w["pos"] == "助詞" and s == "は" and w["pron"] == "ワ":
            s = "わ"
        elif w["pos"] == "助詞" and s == "へ" and w["pron"] == "エ":
            s = "え"
        res.append(s)
        pron.append(w["pron"].replace("’", ""))
    out.append({"text": "".join(res), "pron": "|".join(pron)})
json.dump(out, sys.stdout, ensure_ascii=False)
