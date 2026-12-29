# 全部の文の画面を、一覧の絵にする。使い方: bash check.sh <作業フォルダ>
W=$1; export EP=$(cd $(dirname $0);pwd); cd $W; node $EP/../ep2/render.cjs $W shots 1 | tail -1; python3 $EP/mix.py $W || exit 1
python3 - > ts.txt <<'P'
import json
T=[]
for s in json.load(open('plan.json')):
    a=s['at']+[s['start']+s['dur']]
    if not s['at']: T.append(s['start']+2)
    T+=[round(a[i]+(a[i+1]-a[i])*.82,2) for i in range(len(s['at']))]
print(','.join(map(str,T)))
P
node $EP/../ep2/render.cjs $W shots $(cat ts.txt) >/dev/null; ls shots/*.png | split -l 20 - lst_
for f in lst_*; do montage $(cat $f) -tile 4x5 -geometry 640x360+4+4 sheet_$f.jpg & done; wait; ls shots | wc -l
