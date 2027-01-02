// 13〜15ページ（AIと生産、会社へのメッセージ、おわり）
const {P,scenes,abook}=require('./icons.cjs');const {at,c,p,r,ln,t,factory,chip,bubble,N,B,G,Y,R,W}=P;
const ask=at(70,60,1.5,bubble(B,t(150,124,116,W,'?')))+at(610,210,1.3,bubble(Y,ln('M50 55h200M50 100h200M50 140h120',N,15)));
const idea=c(160,120,82,Y)+p('M122 190h76l-8 46h-60z',N)+ln('M136 130l24-34 24 34M160 98v62',W,9)+ln('M160 8v-4M52 60l-14-10M268 60l14-10',Y,13);
const paper=r(60,16,200,256,W,14,{stroke:N,'stroke-width':9})+ln('M92 70h136M92 112h136M92 154h136M92 196h84',B,12)+p('M196 180h52v92l-26-22-26 22z',R);
const look=c(140,125,90,'#dff1fb',{stroke:N,'stroke-width':18})+ln('M206 194l76 78',N,30)+ln('M102 100h76M102 130h76M102 160h46',B,11);
const movie=r(20,40,280,190,R,30)+p('M126 88l84 47-84 47z',W)+ln('M110 264h100',N,14);
module.exports=[
{p:13,a:0.95,k:"រៀនទាំងអស់គ្នា",kAt:2.2,hold:scenes.who,items:[[5.2,"ភាសាជប៉ុន",abook],[7.2,"ផលិតកម្មជប៉ុន",at(8,95,.62,factory)],[10.8,"AI",at(160,150,1.12,chip),"មានឥទ្ធិពល",13.3]]},
{p:14,a:0.6,k:"ជូនចំពោះក្រុមហ៊ុន",kAt:1.3,s:"សហគ្រាសធុនតូច",sAt:3.8,art:scenes.shop,badge:[6.9,"នៅប្រទេសកម្ពុជា"]},
{p:14,a:8.2,k:"មានបញ្ហាអ្វី?",kAt:9.0,art:ask,badge:[13.6,"សូមសរសេរ Comment"]},
{p:14,a:20.35,k:"Comment របស់អ្នក",items:[[21.6,"គំនិត",idea],[24.7,"ឯកសារយោង",paper]]},
{p:14,a:25.7,k:"សម្រាប់ខ្ញុំ",items:[[26.5,"ស្រាវជ្រាវ",look],[28.9,"បង្កើតមាតិកា",movie,"ថ្ងៃអនាគត",30.5]]},
{p:15,a:1.5,k:"តោះ រៀនជាមួយគ្នា!",kAt:4.7,art:scenes.sub,badge:[6.2,"បន្ទាប់៖ វេយ្យាករណ៍ N4"]},
];
