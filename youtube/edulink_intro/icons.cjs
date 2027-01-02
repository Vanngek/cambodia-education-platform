// 場面ファイルで共通に使う小さな絵
const {P,scenes}=require('./art.cjs');const {at,c,p,r,ln,t,man,helmet,straw,gear,book,fuji,torii,factory,N,B,G,Y,R,W}=P;
const face=(s,h,x='')=>at(160,175,1.12,man(s,h,N,x));
const heart=p('M0 110c-36-24-26-50-10-50 7 0 10 7 10 7s3-7 10-7c16 0 26 26-10 50z',W);
const abook=at(50,20,1.05,r(0,0,210,250,B,16)+r(0,0,30,250,N,10)+t(120,168,120,W,'あ',{'font-family':'Noto Sans CJK JP'}));
const work=at(160,175,1.12,man(G,helmet))+at(262,262,1,gear(34,Y));
const bulb=at(530,265,1.3,c(0,-30,105,Y)+p('M-46 55h92l-10 44h-72z',N)+ln('M-30 20l30-44 30 44M0-24v70',W,9)+[-150,-120,-90,-60,-30].map(a=>{const q=a*Math.PI/180;return ln(`M${130*Math.cos(q)} ${-30+130*Math.sin(q)}L${165*Math.cos(q)} ${-30+165*Math.sin(q)}`,Y,13)}).join(''))+at(150,370,.95,man('#1d6fc4'))+at(910,370,.95,man('#d9587a'));
module.exports={P,scenes,face,heart,abook,work,bulb};
