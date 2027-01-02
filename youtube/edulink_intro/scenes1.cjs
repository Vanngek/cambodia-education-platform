// 1〜3ページ。時間は「元の録画の秒」。p=ページ、full=顔を大きく、items=順番に出る絵
const {P,scenes}=require('./art.cjs');const {at,c,p,r,ln,t,man,helmet,straw,gear,book,fuji,torii,factory,N,B,G,Y,R,W}=P;
const face=(s,h,x='')=>at(160,175,1.12,man(s,h,N,x));
const heart=p('M0 110c-36-24-26-50-10-50 7 0 10 7 10 7s3-7 10-7c16 0 26 26-10 50z',W);
const abook=at(50,20,1.05,r(0,0,210,250,B,16)+r(0,0,30,250,N,10)+t(120,168,120,W,'あ',{'font-family':'Noto Sans CJK JP'}));
const work=at(160,175,1.12,man(G,helmet))+at(262,262,1,gear(34,Y));
const lotus=[-62,-34,0,34,62].map((a,i)=>`<path d="M0 0C-52-60-34-130 0-170C34-130 52-60 0 0z" fill="${['#f28fb0','#f7a9c3','#ffd0df','#f7a9c3','#f28fb0'][i]}" transform="translate(160 250) rotate(${a})"/>`).join('')+ln('M50 262q110 36 220 0',G,14);
const health=p('M160 262C20 170 20 50 100 50c40 0 60 36 60 36s20-36 60-36c80 0 80 120-60 212z',R)+ln('M52 150h62l22-44 36 88 22-44h74',W,11);
const burst=(x,y,q,f)=>Array.from({length:12},(_,i)=>{const a=i*Math.PI/6;return ln(`M${x+q*.35*Math.cos(a)} ${y+q*.35*Math.sin(a)}L${x+q*Math.cos(a)} ${y+q*Math.sin(a)}`,f,11)}).join('')+c(x,y,q*.14,f);
const newyear=burst(190,170,130,R)+burst(880,190,140,B)+burst(540,110,95,G)+t(530,520,250,R,'២០២៧');
const bulb=at(530,265,1.3,c(0,-30,105,Y)+p('M-46 55h92l-10 44h-72z',N)+ln('M-30 20l30-44 30 44M0-24v70',W,9)+[-150,-120,-90,-60,-30].map(a=>{const q=a*Math.PI/180;return ln(`M${130*Math.cos(q)} ${-30+130*Math.sin(q)}L${165*Math.cos(q)} ${-30+165*Math.sin(q)}`,Y,13)}).join(''))+at(150,370,.95,man('#1d6fc4'))+at(910,370,.95,man('#d9587a'));
module.exports=[
{p:1,a:1.9,full:1,lower:["ជម្រាបសួរ!","EduLink Japan"]},
{p:1,a:5.6,k:"ជម្រាបសួរបងប្អូន",items:[[6.3,"សិក្ខាកាម",face('#1d6fc4',helmet)],[7.3,"ពលករជំនាញ",face('#d9587a','',heart)]]},
{p:1,a:12.9,k:"សួស្តីឆ្នាំថ្មី!",fx:1,hold:newyear,items:[[20.9,"សុភមង្គល",lotus],[22.7,"សុខភាពល្អ",health]],wait:1},
{p:1,a:25.0,k:"ឆានែលថ្មី",num:[30.3,"EduLink Japan",""],art:scenes.hello},
{p:1,a:32.3,k:"ចែករំលែកចំណេះដឹង",hold:bulb,items:[[38.4,"ភាសាជប៉ុន",abook],[39.9,"របៀបធ្វើការ",work],[42.9,"ផលិតកម្ម",at(8,95,.62,factory)]]},
{p:1,a:45.3,k:"បទពិសោធន៍នៅជប៉ុន",num:[48.5,"ជាង ២០","ឆ្នាំ"],art:scenes.name},
{p:2,a:1.1,k:"សម្រាប់អ្នកណា?",items:[[4.7,"សិក្ខាកាម",face('#1d6fc4',helmet)],[5.6,"ពលករជំនាញ",face('#d9587a','',heart)],[7.2,"Ikusei Shuro",face(G,straw)]],badge:[10.3,"ចាប់ផ្តើម មេសា ២០២៧"]},
{p:2,a:11.8,k:"អ្នកផ្សេង ក៏រៀនបាន!",hold:scenes.who,items:[[14.9,"រៀនភាសាជប៉ុន",abook],[19.3,"ការងារនៅជប៉ុន",work]]},
{p:3,a:1.05,k:"រៀន ៣ យ៉ាង",num:[1.6,"៣","កម្មវិធី"],big:1},
{p:3,a:4.9,k:"រៀន ៣ យ៉ាង",items:[[5.4,"ភាសាជប៉ុន",abook,"N5・N4",7.6],[10,"សង្ខេបសៀវភៅ",at(22,70,1,book(G,'#3aa67c')),"ជាភាសាខ្មែរ",11.8],[16.1,"បទពិសោធន៍",at(18,50,.68,fuji)+at(190,262,.6,torii),"ជាង ២០ឆ្នាំ",20.2]],n:1},
];
