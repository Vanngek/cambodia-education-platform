// イラスト（すべて自作のSVG）
const B='#0b4ea2',G='#12855a',Y='#ffb81c',R='#e0393e',N='#17324d',W='#fff',K='#f2c9a0',L='#cfe3f5';
const el=(t,a,c='')=>`<${t} ${Object.entries(a).map(([k,v])=>`${k}="${v}"`).join(' ')}>${c}</${t}>`;
const r=(x,y,w,h,f,q=0,e={})=>el('rect',{x,y,width:w,height:h,fill:f,rx:q,...e}),c=(x,y,q,f,e={})=>el('circle',{cx:x,cy:y,r:q,fill:f,...e}),p=(d,f,e={})=>el('path',{d,fill:f,...e});
const ln=(d,s,w,e={})=>p(d,'none',{stroke:s,'stroke-width':w,'stroke-linecap':'round','stroke-linejoin':'round',...e});
const at=(x,y,s,i)=>`<g transform="translate(${x} ${y}) scale(${s})">${i}</g>`;
const t=(x,y,s,f,txt,e={})=>el('text',{x,y,'font-size':s,fill:f,'text-anchor':'middle','font-weight':800,...e},txt);
// 人（胸から上）0,0 = 首の下
const man=(shirt,hat='',hair=N,extra='')=>p('M-95 170c0-95 35-140 95-140s95 45 95 140z',shirt)+r(-20,-10,40,56,'#e2b489',16)+p('M-58-75c0-95 116-95 116 0v20c0 76-116 76-116 0z',K)+p('M-64-58c-14-118 142-118 128 0-10-30-26-42-64-42s-54 12-64 42z',hair)+c(-22,-48,6,N)+c(22,-48,6,N)+ln('M-20-20q20 18 40 0',N,6)+hat+extra;
const helmet=p('M-68-76c0-96 136-96 136 0z',Y)+r(-80,-82,160,16,'#e59a00',8)+r(-12,-150,24,70,'#ffd368',8);
const straw=p('M-105-78q105-36 210 0q-105 30-210 0z','#e8c46a')+p('M-55-88q0-62 55-62t55 62z','#f3d88c')+ln('M-54-90q54-16 108 0',G,10);
const gear=(q,f,h='#fff')=>Array.from({length:8},(_,i)=>`<rect x="${-q*.2}" y="${-q*1.25}" width="${q*.4}" height="${q*.5}" rx="${q*.08}" fill="${f}" transform="rotate(${i*45})"/>`).join('')+c(0,0,q,f)+c(0,0,q*.42,h);
const khFlag=r(0,0,240,160,'#032ea1',6)+r(0,40,240,80,'#e00025')+`<g fill="#fff"><path d="M70 108h100v-8H70zM78 100h84v-7H78z"/><path d="M111 93V72l9-20 9 20v21zM84 93V78l7-14 7 14v15zM142 93V78l7-14 7 14v15z"/><path d="M98 84h13v9H98zM129 84h13v9h-13z"/></g>`;
const jpFlag=r(0,0,240,160,W,6,{stroke:'#c9d3da','stroke-width':3})+c(120,80,46,'#bc002d');
const plane=p('M0 0l150-22q34 0 34 16t-34 16L0 26z',B)+p('M70 6L30 80h30l62-72zM78-10L50-66h24l50 50zM4 4L-18-40h20l34 38z',G)+p('M150-18q20 2 24 12h-30z',W);
const book=(a,b)=>p('M0 20q70-34 140 0v150q-70-34-140 0z',a)+p('M280 20q-70-34-140 0v150q70-34 140 0z',b)+ln('M30 52q45-16 84 0M30 84q45-16 84 0M30 116q45-16 84 0M166 52q45-16 84 0M166 84q45-16 84 0M166 116q45-16 84 0',W,7)+ln('M140 20v150',N,6);
const fuji=p('M0 260L170 20q30-24 60 0l170 240z','#3f78b5')+p('M124 84l46-64q30-24 60 0l46 64-34-12-26 30-26-30-30 32-18-34z',W);
const torii=r(-90,-150,180,22,R,6)+p('M-116-186q116 24 232 0l-10 30q-106 18-212 0z',R)+r(-70,-150,24,170,R)+r(46,-150,24,170,R);
const factory=p('M0 300V130l90 50v-50l90 50v-50l90 50V300z',B)+p('M290 300L304 20h46l14 280z',N)+r(0,290,420,20,N,4)+[30,115,200].map(x=>r(x,215,48,40,Y,4)).join('')+c(330,-10,26,'#b9c9d6')+c(372,-44,36,'#cdd9e2')+c(424,-76,46,'#dde6ec');
const car=p('M0 90q0-40 44-46l56-44h120l66 46q54 4 54 44v30H0z',R)+p('M112 10h44v36H70zM170 10h42l46 36h-88z',L)+c(80,120,36,N)+c(80,120,15,'#cdd9e2')+c(260,120,36,N)+c(260,120,15,'#cdd9e2')+c(326,72,9,Y);
const school=p('M200 0l60 50v40H140V50z',G)+r(20,90,360,170,'#fff4dc',4,{stroke:G,'stroke-width':8})+r(172,175,56,85,G,4)+[50,110,250,310].map(x=>r(x,125,40,46,L,3)+r(x,195,40,40,L,3)).join('')+c(200,55,18,W)+ln('M200 44v11l8 5',N,4);
const uni=p('M0 90L200 0l200 90z',B)+r(20,96,360,22,N)+[50,120,190,260,330].map(x=>r(x-5,124,34,120,'#9dbbd6')).join('')+r(6,246,388,22,N);
const cap=p('M0 60L160 0l160 60-160 62z',N)+p('M70 96v56q90 46 180 0V96l-90 36z',B)+ln('M290 66v76',Y,8)+c(290,150,13,Y);
const office=r(40,40,220,230,'#fff4dc',6,{stroke:B,'stroke-width':8})+[70,130,190].map(x=>r(x,76,40,44,L)+r(x,140,40,44,L)).join('')+r(125,205,50,65,B)+r(300,-20,10,290,N)+at(310,-20,.72,khFlag);
const chip=r(-85,-85,170,170,B,20)+r(-52,-52,104,104,N,12)+t(0,20,58,W,'AI',{'font-family':'Noto Sans CJK JP'})+[-50,0,50].map(k=>r(k-8,-115,16,30,Y)+r(k-8,85,16,30,Y)+r(-115,k-8,30,16,Y)+r(85,k-8,30,16,Y)).join('');
const arm=r(0,250,170,36,N,8)+ln('M85 250V150L190 60',Y,38)+c(85,150,27,N)+c(190,60,27,N)+ln('M190 60l86 66',Y,28)+ln('M262 158l10-36 40-2',N,13);
const shop=r(20,90,320,190,'#fff4dc',4,{stroke:N,'stroke-width':7})+p('M0 90L30 20h300l30 70z',G)+[0,1,2,3].map(i=>p(`M${i*90} 90h90q-4 40-45 40t-45-40z`,i%2?W:G,{stroke:G,'stroke-width':4})).join('')+r(60,160,110,80,L,4)+r(220,155,76,125,B,4);
const bubble=(f,x)=>p('M0 20Q0 0 20 0h260q20 0 20 20v130q0 20-20 20H110l-54 50v-50H20q-20 0-20-20z',f)+x;
const bell=p('M0-70q56 6 56 70v42l20 24H-76l20-24V0q0-64 56-70z',Y)+c(0,78,16,'#e59a00')+c(0,-76,10,Y);
const svg=i=>`<svg viewBox="0 0 1060 620" font-family="Noto Sans Khmer,Noto Sans CJK JP">${i}</svg>`;
const check=(x,y)=>c(x,y,26,G)+ln(`M${x-12} ${y}l9 10 16-19`,W,7);
const big=(x,y,z,i)=>`<g transform="translate(530 310) scale(${z}) translate(${-x} ${-y})">${i}</g>`;
module.exports={P:{at,c,p,r,ln,t,man,helmet,straw,gear,khFlag,jpFlag,plane,book,fuji,torii,factory,car,chip,bubble,bell,N,B,G,Y,R,W,L},svg,scenes:{
hello:at(30,300,1.15,khFlag)+at(754,300,1.15,jpFlag)+ln('M200 260Q530-20 860 260',B,7,{'stroke-dasharray':'4 24'})+at(440,118,1.05,plane),
who:[[180,Y&&'#1d6fc4',helmet],[530,G,straw],[880,'#d9587a','']].map(([x,s,h],i)=>at(x,330,1.35,man(s,h,i==2?'#3b2a22':N,i==2?ln('M-34 60l34 40 34-40',W,9)+p('M0 138c-36-24-26-50-10-50 7 0 10 7 10 7s3-7 10-7c16 0 26 26-10 50z',W):''))).join(''),
three:at(30,210,1,r(0,0,250,280,B,18)+r(0,0,34,280,N,10)+t(142,188,140,W,'あ',{'font-family':'Noto Sans CJK JP'}))+at(385,260,1.03,book(G,'#3aa67c'))+at(770,250,.66,fuji)+at(900,478,.62,torii),
reason:at(60,210,1.15,factory)+at(590,370,1,gear(66,G))+at(700,470,1,gear(44,Y))+ln('M640 290L780 200 860 240 1000 90',R,20)+p('M1030 50l-14 82-62-52z',R)+at(770,440,.9,khFlag),
tps:r(30,470,1000,34,N,17)+[90,250,410,570,730,890,990].map(x=>c(x,487,11,'#9fb3c3')).join('')+at(70,312,1.05,car)+at(470,312,1.05,`<g opacity=".0"></g>`+r(40,20,190,136,'#e4b774',6)+r(112,20,46,136,'#c98f45'))+at(850,250,1,ln('M-110 0A110 110 0 0 1 78-78',G,26)+p('M112-42L52-62l56-56z',G)+ln('M110 0A110 110 0 0 1-78 78',B,26)+p('M-112 42l60 20-56 56z',B)+t(0,24,64,R,'↑',{'font-family':'Noto Sans CJK JP'})),
name:at(70,120,1.6,fuji)+c(830,170,80,R)+at(840,500,1.25,torii),
school:big(200,130,1.9,school),uni:big(200,134,1.9,uni),office:big(260,125,1.85,office),cap:big(160,100,2.3,cap),
maker:big(530,330,1.55,at(330,290,1.1,car)+at(290,230,1,gear(56,B))+at(760,240,1,gear(44,Y))),
guide:big(570,345,1.45,at(310,370,1.05,man(B))+at(590,410,.88,man(G,helmet))+at(790,410,.88,man('#d9587a',helmet,'#3b2a22'))+at(390,140,.5,bubble(Y,check(150,86)))),
ai:at(60,230,1.25,arm)+at(590,330,1.15,chip)+at(890,270,1,r(-90,-130,180,290,N,20)+r(-74,-104,148,224,W,6)+r(-52,40,26,60,G)+r(-13,0,26,100,B)+r(26,-44,26,144,Y))+ln('M740 330h50',B,9,{'stroke-dasharray':'2 18'}),
shop:at(50,240,1.1,shop)+at(560,80,1.2,bubble(B,t(150,124,116,W,'?')))+at(740,390,.8,bubble(Y,ln('M60 60h180M60 105h120',N,14))),
sub:big(540,360,1.15,at(120,250,1,r(0,0,560,150,R,30)+p('M60 40l70 35-70 35z',W)+t(340,98,68,W,'Subscribe'))+at(840,330,1.35,bell)+at(560,385,1,p('M0 0l36 130 26-38 46 44 20-20-44-46 40-24z',W,{stroke:N,'stroke-width':9,'stroke-linejoin':'round'})))}};
