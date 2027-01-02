// 10〜12ページ（大学院、自動車部品、組合）
const {P,scenes,face,heart}=require('./icons.cjs');const {at,c,ln,khFlag,jpFlag,plane,helmet,straw,man,N,B,G,Y,W}=P;
// 日本 → カンボジア（帰る飛行機）
const home=at(30,300,1.15,khFlag)+at(754,300,1.15,jpFlag)+ln('M200 260Q530-20 860 260',B,7,{'stroke-dasharray':'4 24'})+`<g transform="translate(620 118) scale(-1.05 1.05)">${plane}</g>`;
const team=at(85,190,.72,man('#1d6fc4',helmet))+at(235,190,.72,man('#d9587a','','#3b2a22'))+at(160,215,.85,man(G,straw));
const quality=c(140,130,92,'#dff1fb',{stroke:N,'stroke-width':18})+ln('M208 200l76 78',N,30)+ln('M98 132l32 34 56-66',G,20);
module.exports=[
{p:10,a:1.0,k:"កុងស៊ុលកិត្តិយសកម្ពុជា",kAt:2.6,s:"Nagoya・៥ឆ្នាំ",sAt:4.4,art:scenes.office},
{p:10,a:6.1,k:"អនុបណ្ឌិត",kAt:7.6,s:"សាកលវិទ្យាល័យ Hiroshima・២ឆ្នាំ",sAt:10.6,art:scenes.cap,badge:[14.0,"Higashi-Hiroshima"]},
{p:11,a:1.05,k:"ឆ្នាំ ២០១២",kAt:2.6,art:scenes.uni,badge:[5.3,"បញ្ចប់ការសិក្សា Hiroshima"]},
{p:11,a:8.6,k:"គ្រឿងបន្លាស់រថយន្ត",kAt:10.6,s:"ក្រុមហ៊ុនផលិត・៧ឆ្នាំ",sAt:9.8,art:scenes.maker},
{p:11,a:15.3,k:"តួនាទី៖ គ្រប់គ្រង",items:[[17.5,"បុគ្គលិកបរទេស",team],[19.9,"គុណភាព",quality,"ចង្វាក់ផលិតកម្ម",21.1]]},
{p:12,a:0.85,k:"ឆ្នាំ ២០១៩",kAt:1.2,s:"ត្រឡប់ទៅកម្ពុជា",sAt:2.9,art:home,badge:[5.0,"ប្រហែលជិត ១ឆ្នាំ"]},
{p:12,a:6.5,k:"មកជប៉ុនម្តងទៀត",kAt:6.8,art:scenes.hello},
{p:12,a:10.0,k:"Kumiai សហជីព",kAt:10.7,s:"ខេត្ត Aichi・៦ឆ្នាំ",sAt:20.3,art:scenes.guide,badge:[16.7,"សិក្ខាកាម・ពលករជំនាញ"]},
];
