// サムネイル 2まい: node thumb.cjs <人の切りぬき.png> <出す場所>
const fs=require('fs'),{chromium}=require('playwright');const [,,P,O]=process.argv;
const im='data:image/png;base64,'+fs.readFileSync(P).toString('base64');
const css=`*{margin:0;box-sizing:border-box}body{width:1280px;height:720px;overflow:hidden;position:relative;font-family:"Noto Sans Khmer","Noto Sans CJK JP",sans-serif;font-weight:700}
div,img{position:absolute;white-space:nowrap}.o{paint-order:stroke;-webkit-text-stroke:18px #1b0a4a}
#me{filter:drop-shadow(0 0 0 #fff) drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 10px 30px rgba(0,0,0,.45))}
.eng{background:#e11d48;color:#fff;border-radius:10px;padding:4px 16px;font-size:34px;font-weight:900;font-family:"Noto Sans CJK JP"}`;
const rays=(a,b)=>`background:repeating-conic-gradient(from 0deg at 76% 58%,${a} 0 9deg,${b} 9deg 18deg)`;
const A=`<body style="${rays('#4c1d95','#5b21b6')}">
<img id="me" src="${im}" style="left:232px;top:-22px;height:980px">
<div style="left:44px;top:30px;background:#e11d48;color:#fff;font-size:54px;line-height:84px;padding:0 30px;border-radius:18px">ចេញប្រឡងញឹកញាប់!</div>
<div class="o" style="left:36px;top:84px;font-size:330px;line-height:360px;color:#ffe14a;font-family:'Noto Sans CJK JP';font-weight:900;letter-spacing:-8px">N4</div>
<div style="left:506px;top:200px;background:#fff;color:#4c1d95;font-size:66px;line-height:140px;width:196px;height:196px;border-radius:50%;text-align:center;transform:rotate(-8deg);border:10px solid #ffe14a"><div style="left:0;right:0;top:-22px;font-size:104px;line-height:150px">១០</div><div style="left:0;right:0;top:96px;font-size:42px;line-height:70px">ចំណុច</div></div>
<div class="o" style="left:44px;top:420px;font-size:148px;line-height:230px;color:#fff">វេយ្យាករណ៍</div>
<div style="left:44px;top:626px;background:#ffe14a;color:#1b0a4a;font-size:40px;line-height:68px;padding:0 24px;border-radius:14px">ពន្យល់ជាភាសាខ្មែរ</div>
<div class="eng" style="left:404px;top:633px">ENG SUB</div></body>`;
const card=(t,c,j,k,ic)=>`<div style="left:40px;top:${t}px;width:690px;height:178px;background:#fff;border-radius:26px;border:8px solid ${c}"><div style="left:22px;top:22px;font-size:92px;line-height:120px;font-family:'Noto Emoji','Noto Color Emoji';font-weight:400">${ic}</div><div style="left:160px;top:2px;font-size:102px;line-height:110px;letter-spacing:4px;color:${c};font-weight:900;font-family:'Noto Sans CJK JP'">${j}</div><div style="left:164px;top:106px;font-size:36px;line-height:56px;color:#1b0a4a">${k}</div></div>`;
const B=`<body style="${rays('#0b3d91','#0f4cb0')}">
<img id="me" src="${im}" style="left:262px;top:10px;height:960px">
<div class="o" style="left:40px;top:2px;font-size:92px;line-height:150px;color:#ffe14a">ខុសគ្នាយ៉ាងណា?</div>
${card(158,'#e11d48','降りそう','មើលទៅដូចជានឹងភ្លៀង','👀')}${card(352,'#0c8a55','降るそう','ឮថានឹងភ្លៀង','👂')}
<div style="left:40px;top:556px;background:#ffe14a;color:#1b0a4a;border-radius:22px;height:128px;width:560px"><span style="position:absolute;left:24px;top:-8px;line-height:140px;font-size:104px;font-family:'Noto Sans CJK JP';font-weight:900">N4</span><span style="position:absolute;left:190px;top:2px;font-size:44px;line-height:62px">វេយ្យាករណ៍</span><span style="position:absolute;left:190px;top:60px;font-size:40px;line-height:60px">១០ ចំណុច + សំណួរ</span></div>
<div class="eng" style="left:618px;top:636px">ENG SUB</div></body>`;
(async()=>{const b=await chromium.launch(),g=await(await b.newContext({viewport:{width:1280,height:720}})).newPage();
for(const [n,h] of [['A',A],['B',B]]){await g.setContent(`<html lang="km"><meta charset="utf-8"><style>${css}</style>${h}</html>`);await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:`${O}/thumb_${n}.png`})}await b.close()})();
