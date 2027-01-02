# 英語字幕を作る: subs_en.py <出す場所> → .srt（YouTube用）と 確認用.txt（英語＋日本語）
import sys
O=sys.argv[1]
P=[(0,[(0.5,2.9,"Hello to all my fellow Cambodians,","カンボジアのみなさん、こんにちは"),
(2.9,8.7,"to the technical trainees and skilled workers\nstudying and working in Japan.","日本で勉強し働いている技能実習生、特定技能のみなさん"),
(9.0,13.8,"Happy New Year! I wish all of you success,","明けましておめでとうございます。みなさんの成功と"),
(13.9,18.5,"good fortune, and good health always.","幸運と、健康をいつも願っています"),
(18.9,24.7,"This is a channel I have just created,\ncalled EduLink Japan.","これは私が新しく作ったチャンネル EduLink Japan です"),
(25.0,29.9,"Its goal is to share knowledge","目的は、知識をみなさんに伝えることです"),
(30.0,35.9,"about the Japanese language and how to work,\nespecially in manufacturing,","日本語と働き方、特に生産（ものづくり）について"),
(36.1,41.8,"where I have more than 20 years\nof experience in Japan.","私は日本で20年以上の経験があります"),
(42.1,48.2,"This channel is made especially for technical trainees,\nskilled workers, and Ikusei Shuro workers,","特に、技能実習生、特定技能、育成就労の人のためのチャンネルです"),
(48.3,51.1,"a new program that starts this April.","育成就労は今年の4月に始まります"),
(51.3,57.6,"Others are welcome too: if you want\nto learn Japanese,","ほかの人も大丈夫です。日本語を勉強したい人"),
(57.7,64.6,"or learn about working in Japan,\nyou can learn here as well.","日本での働き方を知りたい人も、ここで学べます"),
(65.0,68.2,"I will teach three programs on this channel.","このチャンネルで3つのことを教えます"),
(68.3,71.9,"First, Japanese at the N5 and N4 levels.","1つ目、日本語 N5 と N4"),
(72.0,76.9,"Second, summaries in Khmer\nof books I have read.","2つ目、私が読んだ本のまとめ（カンボジア語）"),
(77.0,83.6,"Third, my experience of working in Japan\nfor more than 20 years.","3つ目、日本で20年以上働いた経験")]),
(83.8,[(0.1,6.0,"The main goal of this channel is to share","このチャンネルの一番の目的は、伝えることです"),
(6.1,12.4,"my experience with production lines\nand managing small manufacturing businesses,","生産ラインと、小さい製造会社の管理の経験を"),
(12.5,17.0,"which I gained here in Japan.","日本で経験したことです"),
(17.3,23.9,"I will also include lessons about\nthe Toyota Production System,","トヨタ生産方式の授業も入れます"),
(24.1,29.1,"known as TPS, Kaizen,\nand other important points.","TPS、カイゼン、ほかの大切なポイント"),
(29.6,32.9,"Before we start, let me introduce myself a little.","始める前に、少し自己紹介をします"),
(33.1,39.7,"I came to Japan about 25 years ago.","私は約25年前に日本へ来ました")]),
(123.64,[(0.1,5.4,"First, I studied Japanese in Shizuoka\nfor about a year and a half.","最初に静岡で約1年半、日本語を勉強しました"),
(5.6,10.2,"After finishing the Japanese language school\nin Shizuoka,","静岡の日本語学校を卒業したあと"),
(10.3,15.5,"I continued my studies at Chubu University\nin Aichi Prefecture,","愛知県の中部大学で勉強を続けました"),
(15.6,17.6,"majoring in international relations.","国際関係を勉強しました"),
(17.8,20.6,"After graduating from Chubu University,","中部大学を卒業したあと"),
(20.7,25.6,"I worked at the Honorary Consulate\nof Cambodia in Nagoya.","名古屋のカンボジア名誉領事館で働きました"),
(25.7,32.1,"The work was connected with\nthe Embassy of Cambodia in Tokyo.","東京のカンボジア大使館に関係する仕事です")]),
(156.0,[(0.1,4.3,"After about five years at the consulate in Nagoya,","名古屋の領事館で約5年働いたあと"),
(4.4,12.7,"I went on to a master's degree at Hiroshima University,\nin Higashi-Hiroshima.","東広島の広島大学の修士で勉強しました"),
(13.0,18.9,"In 2012, after finishing at Hiroshima University,","2012年、広島大学を卒業して"),
(19.0,24.5,"I joined a company that makes car parts for Mazda.","マツダの自動車部品を作る会社に入りました"),
(24.7,30.8,"My job was managing foreign staff\nand quality control on the production line.","仕事は外国人社員の管理と、生産ラインの品質管理です"),
(31.1,35.8,"In 2019, I went back to live in Cambodia\nfor almost a year.","2019年、カンボジアに帰って約1年くらしました"),
(35.9,39.0,"Then I returned to Japan to work","そのあと、また日本に来て働きました"),
(39.1,46.0,"at a \"Kumiai\", an association that supervises\ntechnical trainees and skilled workers,","「組合」です。実習生と特定技能の人を管理する団体です"),
(46.1,50.3,"in Aichi Prefecture, where I still work today.","愛知県で、今も働いています")]),
(206.52,[(0.1,6.4,"So let's all learn together: the Japanese language\nand Japanese manufacturing,","みんなで一緒に学びましょう。日本語と、日本の生産"),
(6.5,12.1,"combined with AI,\na powerful tool of our time.","そして、今の時代の強い道具、AIも一緒に"),
(12.4,18.8,"Finally, a message to companies\nand small businesses in Cambodia.","最後に、カンボジアの会社、小さい会社のみなさんへ"),
(19.0,23.6,"If you have any problems or questions,","困っていること、聞きたいことがあれば"),
(23.7,29.5,"please leave a comment on our channel.","このチャンネルにコメントを書いてください"),
(29.7,36.0,"Your comments can give me ideas\nand references for my research,","コメントは、私の研究のアイデアと参考になります"),
(36.1,40.1,"and help me create content in the future.","これからコンテンツを作るときに役立ちます"),
(40.6,42.6,"This is getting a little long, so...","少し長くなりましたね"),
(42.7,46.8,"let's start learning Japanese together!","では、一緒に日本語の勉強を始めましょう！")])]
f=lambda t:"%02d:%02d:%02d,%03d"%(t//3600,t//60%60,t%60,round(t*1000)%1000)
n=0;last=0;a=[];b=[]
for o,L in P:
    for s,e,en,ja in L:
        s,e=round(o+s,3),round(o+e,3);n+=1;assert s>=last-1e-6 and e>s,(n,s,last);last=e
        cps=len(en)/(e-s);m=max(map(len,en.split("\n")))
        if cps>20 or m>56:print("見直し",n,round(cps,1),m,en)
        a.append(f"{n}\n{f(s)} --> {f(e)}\n{en}\n");b.append(f"{int(s//60)}:{int(s%60):02d}  {en.replace(chr(10),' ')}\n      {ja}\n")
open(O+"/EduLink_自己紹介_英語字幕.srt","w",encoding="utf8").write("\n".join(a));open(O+"/EduLink_英語字幕_確認用.txt","w",encoding="utf8").write("\n".join(b));print(n,"枚 最後",last)
