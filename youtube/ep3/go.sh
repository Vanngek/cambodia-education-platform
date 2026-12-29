# 使い方: bash go.sh <作業フォルダ> <出力名.mp4> [倍率 1=1080p]
W=$1; export EP=$(cd $(dirname $0);pwd); cd $W
node $EP/../ep2/render.cjs $W shots 1 >/dev/null && python3 $EP/mix.py $W && node $EP/../ep2/render.cjs $W $W/frame.mp4 ${3:-1} 4 || exit 1
ffmpeg -nostdin -v error -y -i frame.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:a aac -b:a 192k -ar 48000 -movflags +faststart $2 && ffmpeg -nostdin -v error -xerror -i $2 -f null - && ffprobe -v error -show_entries stream=codec_type,duration -of csv $2
