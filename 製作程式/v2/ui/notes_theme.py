# -*- coding: utf-8 -*-
"""課程筆記網站｜共用設計規範的「外觀層」（2026/11/14）。

給版面結構不同、已經上線的網站（財報分析、貨幣銀行學）使用：只統一頁首、按鈕、選單、
搜尋框、大綱、題目按鈕、字型與焦點樣式，**不改任何寬度與版面**（規則 14.12：新功能不能壓縮閱讀版面）。
用法：在組版程式最後呼叫 notes_theme.inject(html 檔路徑, key='fsa'|'mb', logo='財')；可重複執行。
完整的頁面外框（R、C++ 網站）見 notes_ui.py；規範見規則檔 14.14。
"""
import re
from pathlib import Path

CSS = r"""
:root{--nt-font:-apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Noto Sans CJK TC","Microsoft JhengHei",sans-serif;
  --nt-head:#0e1d30;--nt-head-2:#1c3858;--nt-line:#ffffff2e;--nt-muted:#a9bacd;--nt-accent:#2a6fb0}
body{font-family:var(--nt-font);-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
:focus-visible{outline:2px solid var(--nt-accent);outline-offset:2px;border-radius:4px}
.course-switcher{min-height:60px;padding-top:10px;padding-bottom:10px;background:var(--nt-head)!important;box-shadow:0 1px 0 #ffffff12,0 6px 20px #0000002b!important}
.course-switcher .brand{display:flex;align-items:center;gap:10px;font-size:16.5px;font-weight:800;letter-spacing:.04em}
.course-switcher label{font-size:13px!important;color:var(--nt-muted)!important}
.course-switcher select{height:38px!important;min-height:38px;padding:0 34px 0 12px!important;border:1px solid var(--nt-line)!important;border-radius:9px!important;
  background:var(--nt-head-2) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8'%3E%3Cpath d='M1 1l5 5 5-5' fill='none' stroke='%23c9d5e4' stroke-width='1.6'/%3E%3C/svg%3E") no-repeat right 12px center!important;
  color:#fff!important;font-size:14px!important;-webkit-appearance:none;appearance:none}
.course-switcher button,.course-switcher .rd-tools button,.course-switcher .rd-tools label.rd-weakonly{height:38px;display:inline-flex;align-items:center;justify-content:center;gap:6px;
  padding:0 12px!important;border:1px solid var(--nt-line)!important;border-radius:9px!important;background:transparent!important;color:#e8eef6!important;font:inherit;font-size:13.5px!important;cursor:pointer}
.course-switcher button:hover,.course-switcher .rd-tools label.rd-weakonly:hover{background:#ffffff14!important;border-color:#ffffff55!important}
.course-switcher button[aria-expanded="true"]{background:#fff!important;color:var(--nt-head)!important}
.rd-float{height:42px;padding:0 16px!important;border:0!important;border-radius:999px!important;background:var(--nt-head)!important;color:#fff!important;font-weight:600;box-shadow:0 6px 18px #0003!important}
.rd-search{border-radius:14px!important;border:1px solid #e1e7ee!important;box-shadow:0 10px 30px #0f1d2e26!important;overflow:hidden}
.rd-search .rd-bar{padding:12px 14px!important}
.rd-search input{border-radius:9px!important}
.rd-search li a{border-radius:9px!important}
.rd-search li a:hover,.rd-search li a:focus{background:#e8f1fa!important}
.rd-outline{border-radius:12px!important;box-shadow:0 10px 30px #0f1d2e26!important}
.rd-outline a.on{background:#e8f1fa!important;color:var(--nt-accent)!important;font-weight:700}
.rd-weak{height:28px;border-radius:999px!important;font-size:12.5px!important}
button.reveal,.toggle{border-radius:999px!important}
@media(max-width:650px){.course-switcher{min-height:0}.course-switcher .brand{font-size:15px}
  .course-switcher select{height:44px!important;font-size:16px!important}}
@media print{.course-switcher{display:none!important}}

.nt-mc li{cursor:pointer;border-radius:8px;transition:background .12s}
.nt-mc:not(.answered) li:hover{background:#e8f1fa}
.nt-mc li.is-key{background:#eaf6ef;box-shadow:inset 3px 0 0 #1f7a4a}
.nt-mc li.is-wrong{background:#fdf0f1;box-shadow:inset 3px 0 0 #b4232c}
.nt-mc li.is-key::after{content:" ✓";color:#1f7a4a;font-weight:700}
.nt-mc li.is-wrong::after{content:" ✗";color:#b4232c;font-weight:700}
.nt-mc.answered li:not(.is-key):not(.is-wrong){opacity:.6}
.nt-fb{margin:6px 0 10px;padding:8px 14px;border-radius:9px;font-weight:700;font-size:.92em}
.nt-fb.ok{background:#eaf6ef;color:#1f7a4a}.nt-fb.bad{background:#fdf0f1;color:#b4232c}
.nt-fb button{margin-left:10px;padding:2px 10px;border:1px solid currentColor;border-radius:7px;background:transparent;color:inherit;font:inherit;font-size:.85em;cursor:pointer}
.nt-hint{display:block;font-size:.8em;color:#728396;margin:2px 0}
@media print{.nt-fb,.nt-hint{display:none!important}}
.nt-calc{margin:10px 0 12px;padding:12px 14px;border:1px solid #cfe0ee;border-radius:10px;background:#f6fafd}
.nt-calc-h{margin:0 0 8px;font-weight:700;font-size:.92em;color:#1c3858}
.nt-calc-row{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:6px 0;font-size:.95em}
.nt-calc-lab{min-width:8em;color:#4b5d70}
.nt-calc-row input{width:9em;height:34px;padding:0 10px;border:1px solid #b9c7d6;border-radius:8px;font:inherit;background:#fff}
.nt-calc-row.ok input{border-color:#1f7a4a;background:#eaf6ef}.nt-calc-row.bad input{border-color:#b4232c;background:#fdf0f1}
.nt-calc-tip{font-size:.8em;color:#728396}.nt-calc-res{font-weight:700;font-size:.9em}.nt-calc-row.ok .nt-calc-res{color:#1f7a4a}.nt-calc-row.bad .nt-calc-res{color:#b4232c}
.nt-calc-go{margin-top:6px;height:34px;padding:0 16px;border:0;border-radius:8px;background:#1c3858;color:#fff;font:inherit;font-weight:700;cursor:pointer}
@media print{.nt-calc{display:none!important}}

/* ---------- 四站統一：單元標題與題目卡片（2026/11/14 使用者要求「四個網站的風格會幾乎一樣」） ---------- */
.course>header{background:none!important;color:#1c2a39!important;box-sizing:border-box;width:min(1220px,calc(100% - 24px));margin:0 auto!important;padding:34px 0 6px!important;min-height:0!important;display:flex;flex-direction:column;align-items:flex-start;gap:4px;box-shadow:none!important;border:0!important}
.course>header::before,.course>header::after{display:none!important}
.course>header h1{order:1;margin:0!important;font:700 13.5px/1.4 var(--nt-font)!important;letter-spacing:.04em;color:var(--nt-accent)!important;text-shadow:none!important}
.course>header p{order:2;margin:0!important;max-width:none!important;font:700 30px/1.35 var(--nt-font)!important;color:#1c2a39!important}
.course>header a,.chapter-head a.download{order:3;margin-top:8px;display:inline-flex;align-items:center;height:32px;padding:0 14px;border:1px solid #cdd7e2;border-radius:999px;background:#fff!important;color:#4b5d70!important;font:500 13.5px var(--nt-font)!important;text-decoration:none;box-shadow:none!important}
.course>header a:hover,.chapter-head a.download:hover{border-color:var(--nt-accent);color:var(--nt-accent)!important}
.chapter-head h1{font:700 30px/1.35 var(--nt-font)!important;color:#1c2a39!important}
@media(max-width:650px){.course>header{padding:22px 4px 4px!important}.course>header p,.chapter-head h1{font-size:24px!important}}
.nt-q{margin:0 0 16px!important;padding:18px 20px 14px!important;border:1px solid #e1e7ee!important;border-radius:12px!important;background:#fff!important;box-shadow:0 1px 2px #0f1d2e0d,0 1px 3px #0f1d2e0f!important;font-family:var(--nt-font)}
.nt-q .qtext{border:0!important;background:none!important;padding:0!important;margin:0!important;box-shadow:none!important;font-family:var(--nt-font)!important}
.nt-q .qtext p,.nt-q .q-en{font-family:var(--nt-font)!important;font-size:16.5px;line-height:1.75;color:#1c2a39}
h3.nt-qh{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0 0 10px!important;padding:0!important;border:0!important;font:700 16px/1.5 var(--nt-font)!important;color:#1c2a39!important}
h3.nt-qh::before,h3.nt-qh::after{display:none!important}
.nt-qno{font-variant-numeric:tabular-nums}
.nt-kind{font-size:12.5px;font-weight:600;padding:1px 9px;border-radius:999px;background:color-mix(in srgb,var(--nt-accent) 12%,#fff);color:var(--nt-accent)}
.nt-qt{font-weight:700}
h3.nt-qh .rd-weak{margin-left:auto;float:none!important;position:static!important}
.nt-q .rd-weak{float:right}
.nt-q ol.opts{list-style:none!important;padding:0!important;margin:8px 0 12px!important;display:grid;gap:6px;counter-reset:nto}
.nt-q ol.opts>li{counter-increment:nto;position:relative;margin:0!important;padding:7px 12px 7px 46px!important;border:1px solid #e1e7ee;border-radius:9px!important;background:#fff;font-family:var(--nt-font)!important;font-size:16px;line-height:1.7;box-shadow:none!important}
.nt-q ol.opts>li::before{content:"(" counter(nto,upper-alpha) ")";position:absolute;left:12px;top:7px;font-weight:700;color:#4b5d70}
.nt-q .nt-mc:not(.answered) li:hover{border-color:var(--nt-accent);background:color-mix(in srgb,var(--nt-accent) 7%,#fff)}
.nt-q .nt-mc li.is-key{border-color:#1f7a4a;background:#eaf6ef}
.nt-q .nt-mc li.is-wrong{border-color:#b4232c;background:#fdf0f1}
.nt-q .q-zh{margin:10px 0 8px!important;padding:8px 14px!important;background:#f7f9fc!important;border:1px solid #e1e7ee!important;border-radius:8px!important;font-family:var(--nt-font)!important;font-size:15px;color:#4b5d70}
.nt-q .zh-tag{background:none!important;color:#4b5d70!important;font-weight:700;padding:0 6px 0 0!important}
.nt-q button.reveal,.exercise button.reveal{height:32px;padding:0 14px!important;margin:4px 0 10px!important;border:1px solid #cdd7e2!important;border-radius:999px!important;background:#fff!important;color:#4b5d70!important;font:500 13.5px var(--nt-font)!important;cursor:pointer;box-shadow:none!important}
.nt-q button.reveal:hover,.exercise button.reveal:hover{border-color:var(--nt-accent)!important;color:var(--nt-accent)!important}
.nt-q .sol{border-top:1px dashed #e1e7ee;padding-top:8px;margin-top:0!important;font-family:var(--nt-font)}
.nt-q .ans{padding:10px 14px!important;border:0!important;border-left:4px solid #1f7a4a!important;background:#eaf6ef!important;border-radius:0 8px 8px 0!important}
.nt-q .nt-calc{background:#f7f9fc;border-color:#e1e7ee}
.nt-q .nt-calc-go{background:var(--nt-accent)}
article.exercise{margin:0 0 16px;padding:18px 20px 14px;border:1px solid #e1e7ee;border-radius:12px;background:#fff;box-shadow:0 1px 2px #0f1d2e0d,0 1px 3px #0f1d2e0f;font-family:var(--nt-font)}
/* KaTeX 的 MathML 備援層雖然看不見，寬度仍會撐出手機的橫向捲動 */
.katex .katex-mathml{width:1px!important;height:1px!important;overflow:hidden!important}
.katex-display{max-width:100%;overflow-x:auto;overflow-y:hidden}
.katex.nt-wide{display:inline-block;max-width:100%;overflow-x:auto;overflow-y:hidden;vertical-align:middle;padding-bottom:2px}
@media(max-width:650px){.nt-q,article.exercise{padding:14px 14px 10px!important}}
@media print{.nt-q,article.exercise{box-shadow:none!important;break-inside:avoid}}
"""


CALCJS = "var EXS={\"ex-2-1\": [[\"一年後要還的本息（歐元）\", 1900, 0], [\"還完後淨剩（歐元）\", 100, 0]], \"ex-4-2\": [[\"損益兩平利率\", 10, 0, 1]], \"ex-4-6\": [[\"原本的淨融資成本\", 2, 0, 1], [\"新的淨融資成本\", 1, 0, 1]], \"ex-4-12\": [[\"實質利率下限\", -1.7, 1, 1], [\"實質利率上限\", -1.1, 1, 1]], \"ex-8-21\": [[\"貸款成數 LTV\", 66.7, 1, 1]], \"ex-9-3\": [[\"流出後的準備金（萬美元）\", 2500, 0], [\"法定準備（萬美元）\", 4500, 0], [\"準備金短缺（萬美元）\", 2000, 0]], \"ex-9-4\": [[\"流出後的準備金（萬美元）\", 5000, 0], [\"法定準備（萬美元）\", 4500, 0], [\"超額準備（萬美元）\", 500, 0]], \"ex-9-10\": [[\"原本的 ROE\", 10, 0, 1], [\"資本加倍後的 ROE\", 5, 0, 1]]};var OVR={\"每股價值，以及 ROC 等於資金成本\": [[\"每股價值（美元）\", 27.75, 2], [\"ROC＝資金成本時的終值\", 1879.75, 2], [\"ROC＝資金成本時的每股價值\", 24.12, 2]], \"疫情期間的利差\": [[\"疫情前利差（百分點）\", 2.1, 1], [\"疫情期間利差（百分點）\", 3.4, 1]], \"銀行為什麼不提高利率\": [[\"利率 15% 時的預期總收益（元）\", 14200, 0], [\"利率 22% 時的總虧損（元）\", 18000, 0]], \"自有資本與計畫選擇\": [[\"F\", 250, 0], [\"選 B 的現值\", 222.7, 1], [\"選 A 的現值\", 209.1, 1]], \"委託監督省下的成本\": [[\"直接監督的成本\", 2000, 0], [\"銀行監督的成本\", 200, 0], [\"省下的成本\", 1800, 0]]};function calc(){[].slice.call(document.querySelectorAll(\"button.reveal\")).forEach(function(btn){ var q=btn.previousElementSibling;while(q&&!q.matches(\".qtext,h3,button.reveal\"))q=q.previousElementSibling; if(!q||!q.matches(\".qtext\")||q.__calc)return;var h=q.querySelector(\"h3\")||q.previousElementSibling;if(!h||!/〔計算|^計算/.test(h.getAttribute(\"data-kind\")||h.textContent))return; var n=btn.nextElementSibling,ans=null;while(n&&!n.matches(\".qtext,h3,button.reveal\")){ans=n.querySelector&&n.querySelector(\".ans-text,.ans-key\");if(ans)break;n=n.nextElementSibling;} if(!ans)return;var c=ans.cloneNode(true);[].slice.call(c.querySelectorAll(\".katex\")).forEach(function(k){var a=k.querySelector(\"annotation\");var tx=(a?a.textContent:k.textContent).replace(/\\\\approx/g,\"=\"),pp=tx.split(/=|\\\\approx/);if(pp.length>2)tx=pp[0]+\"=\"+pp[pp.length-1];k.replaceWith(document.createTextNode(\" \"+tx+\" \"));}); var t=c.textContent.replace(/[－−]/g,\"-\").replace(/＋/g,\"\").replace(/\\((\\d)\\)/g,\"第$1小題\").replace(/\\$/g,\"\").replace(/\\\\%/g,\"%\").replace(/\\\\beta/g,\"β\").replace(/\\\\sigma/g,\"σ\").replace(/\\\\Delta/g,\"Δ\").replace(/\\\\(?:bar|text|mathrm|dfrac|frac|left|right|,|;|quad)/g,\"\").replace(/\\\\[a-zA-Z]+/g,\"\").replace(/[{}_^]/g,\"\"); var re=/(-?\\d[\\d,]*(?:\\.\\d+)?)(\\s*%)?/g,m,items=[],last=0,base=\"答案\",cnt=0; while((m=re.exec(t))){var pre=t.slice(0,m.index).replace(/\\s+$/,\"\"),post=t.slice(re.lastIndex).replace(/^\\s+/,\"\");  if(/第$/.test(pre)||/^[年頁題期季章家組]/.test(post)&&/第\\s*$/.test(t.slice(0,m.index))||/[A-Za-zβσΔ]$/.test(t.slice(0,m.index))){continue;}  var seg=t.slice(last,m.index),parts=seg.split(/[，。；、：:,;／]/),lab=parts[parts.length-1].replace(/[=＝≈]/g,\" \").replace(/[－+＋\\-(（]\\s*$/,\"\").replace(/約\\s*$/,\"\").replace(/^[)）\\s]+/,\"\").trim();  if(lab){base=lab;cnt=0;}cnt++;  var raw=m[1].replace(/,/g,\"\"),d=(raw.split(\".\")[1]||\"\").length;items.push({base:base,n:cnt,v:parseFloat(raw),d:d,pct:!!m[2],txt:m[0].trim()});last=re.lastIndex;} items.forEach(function(it){var multi=items.filter(function(x){return x.base===it.base;}).length>1;it.lab=multi?it.base+\"（\"+it.n+\"）\":it.base;}); var title=h.textContent;Object.keys(OVR).forEach(function(k){if(title.indexOf(k)>=0)items=OVR[k].map(function(o){return {lab:o[0],v:o[1],d:o[2],pct:!!o[3],txt:(o[1].toLocaleString(\"en-US\",{minimumFractionDigits:o[2],maximumFractionDigits:o[2]}))+(o[3]?\"%\":\"\")};});}); if(!items.length||items.length>6)return;q.__calc=1; buildBox(btn,items,\"beforebegin\");});}function buildBox(btn,items,pos){ var box=document.createElement(\"div\");box.className=\"nt-calc\"; box.innerHTML='<p class=\"nt-calc-h\">輸入你算出的數字核對答案</p>'+items.map(function(it,i){return '<label class=\"nt-calc-row\"><span class=\"nt-calc-lab\"></span><input type=\"text\" inputmode=\"decimal\" autocomplete=\"off\"><span class=\"nt-calc-tip\">'+(it.d?\"四捨五入到小數第 \"+it.d+\" 位\":\"取到整數\")+'</span><span class=\"nt-calc-res\"></span></label>';}).join(\"\")+'<button type=\"button\" class=\"nt-calc-go\">核對答案</button>'; [].slice.call(box.querySelectorAll(\".nt-calc-lab\")).forEach(function(el,i){el.textContent=items[i].lab;}); btn.insertAdjacentElement(pos,box); var ins=[].slice.call(box.querySelectorAll(\"input\")); ins.forEach(function(x){x.addEventListener(\"keydown\",function(e){if(e.key===\"Enter\"){e.preventDefault();go();}});}); function go(){var all=true;ins.forEach(function(x,i){var it=items[i],r=x.parentNode.querySelector(\".nt-calc-res\"),s=x.value.replace(/[－−]/g,\"-\").replace(/[,%\\s＋+]/g,\"\");if(s===\"\"){r.textContent=\"\";all=false;return;}  var v=parseFloat(s),tol=0.51*Math.pow(10,-it.d)+1e-9,ok=isFinite(v)&&(Math.abs(v-it.v)<=tol||it.pct&&Math.abs(v*100-it.v)<=tol);  x.parentNode.classList.toggle(\"ok\",ok);x.parentNode.classList.toggle(\"bad\",!ok);r.textContent=ok?\"✓ 正確\":\"✗ 正確答案 \"+it.txt;if(!ok)all=false;});  if(btn.getAttribute(\"aria-expanded\")!==\"true\")btn.click();} box.querySelector(\".nt-calc-go\").onclick=go;}function exCalc(){Object.keys(EXS).forEach(function(id){var art=document.getElementById(id);if(!art||art.__calc)return;var btn=art.querySelector(\"button.reveal\");if(!btn)return;art.__calc=1; var items=EXS[id].map(function(o){return {lab:o[0],v:o[1],d:o[2],pct:!!o[3],txt:(o[1].toLocaleString(\"en-US\",{minimumFractionDigits:o[2],maximumFractionDigits:o[2]}))+(o[3]?\"%\":\"\")};}); buildBox(btn,items,\"beforebegin\");});}function unify(){[].slice.call(document.querySelectorAll(\"h3\")).forEach(function(h){if(h.__u)return; var t=h.firstChild;while(t&&t.nodeType!==3&&!(t.nodeType===1&&/Q\\d/.test(t.textContent)))t=t.nextSibling; var m=h.textContent.match(/^\\s*(?:[☆★]\\s*(?:標記)?不熟\\s*)?(Q\\d+)\\s*〔([^〕]+)〕\\s*/);if(!m)return;h.__u=1; var q=h.closest(\".cc-q\"); if(!q){var art=h.parentNode;if(!art.querySelector(\".qtext\"))return;var box=document.createElement(\"div\");box.className=\"nt-q\";art.insertBefore(box,h);var n=h;  while(n){var nx=n.nextSibling;box.appendChild(n);n=nx;if(n&&n.nodeType===1&&(/^H[1-3]$/.test(n.tagName)||n.tagName===\"HR\"||n.matches(\".cc-note,.nt-q\")))break;}q=box;} else q.classList.add(\"nt-q\"); var w=[].slice.call(h.querySelectorAll(\".rd-weak\"));w.forEach(function(b){h.removeChild(b);}); var tn=null,walk=document.createTreeWalker(h,NodeFilter.SHOW_TEXT);while(walk.nextNode()){if(/Q\\d/.test(walk.currentNode.nodeValue)){tn=walk.currentNode;break;}} if(!tn)return;var mm=tn.nodeValue.match(/^\\s*(Q\\d+)\\s*〔([^〕]+)〕\\s*/);if(!mm)return;tn.nodeValue=tn.nodeValue.slice(mm[0].length); var qt=document.createElement(\"span\");qt.className=\"nt-qt\";while(h.firstChild)qt.appendChild(h.firstChild); var no=document.createElement(\"span\");no.className=\"nt-qno\";no.textContent=mm[1];var kd=document.createElement(\"span\");kd.className=\"nt-kind\";kd.textContent=mm[2]; h.appendChild(no);h.appendChild(kd);h.appendChild(qt);h.classList.add(\"nt-qh\");h.setAttribute(\"data-kind\",mm[2]); var wb=q.querySelector(\".rd-weak\");if(wb)h.appendChild(wb);w.forEach(function(b){h.appendChild(b);});});}function ntFit(){[].slice.call(document.querySelectorAll(\".katex\")).forEach(function(k){if(k.closest(\".katex-display\"))return;var r=k.getBoundingClientRect();if(!r.width)return; var b=k.parentNode;while(b&&b!==document.body&&getComputedStyle(b).display.indexOf(\"inline\")===0)b=b.parentNode;if(!b)return;var br=b.getBoundingClientRect(); var wide=k.classList.contains(\"nt-wide\")?k.scrollWidth>br.width+1:r.right>br.right+1||r.width>br.width;k.classList.toggle(\"nt-wide\",wide);});}(function(){var t;function later(){clearTimeout(t);t=setTimeout(ntFit,250);}window.addEventListener(\"resize\",later);document.addEventListener(\"change\",function(e){if(e.target&&e.target.tagName===\"SELECT\")setTimeout(ntFit,400);}); window.addEventListener(\"load\",function(){setTimeout(ntFit,800);setTimeout(ntFit,2500);});})();"


def inject(path, key, logo):
    p = Path(path)
    s = p.read_text(encoding='utf-8')
    accent = {'fsa': '#0f766e', 'mb': '#b45309'}.get(key, '#2a6fb0')
    block = f'<style id="notes-theme">{CSS}:root{{--nt-accent:{accent}}}</style>'
    js = ('<script id="notes-theme-js">(function(){function go(){'   # 規則 14.4（2026/11/14）：解答預設隱藏；圖片的顯示按鈕不動
          'var bs=[].slice.call(document.querySelectorAll(\'button.reveal[aria-expanded="true"]\')).filter(function(b){'
          'var t=b.getAttribute("data-target");if(t==="figure")return false;var n=b.nextElementSibling;'
          'return t===".qa-item"||t===".worked"||t==="next"||(n&&/\\b(sol|answer)\\b/.test(n.className));});'
          'try{unify();}catch(e){console.error(e)}bs.forEach(function(b){b.click();});mc();try{calc();exCalc();}catch(e){console.error(e)}}'+CALCJS+'function mc(){[].slice.call(document.querySelectorAll("button.reveal")).forEach(function(btn){''var q=btn.previousElementSibling;while(q&&!q.matches(".qtext,h3,button.reveal"))q=q.previousElementSibling;''if(!q||!q.matches(".qtext"))return;var ol=q.querySelector("ol.opts");if(!ol||ol.classList.contains("nt-mc"))return;''var n=btn.nextElementSibling,key=null;while(n&&!n.matches(".qtext,h3,button.reveal")){var k=n.querySelector&&n.querySelector(".ans-key");if(k){key=k.textContent.trim().charAt(0);break;}n=n.nextElementSibling;}''if(!/^[A-E]$/.test(key||""))return;var lis=[].slice.call(ol.children).filter(function(x){return x.tagName==="LI";});''ol.classList.add("nt-mc");var h=document.createElement("span");h.className="nt-hint";h.textContent="點選一個選項作答";ol.parentNode.insertBefore(h,ol);''var fb=document.createElement("p");fb.className="nt-fb";fb.hidden=true;ol.insertAdjacentElement("afterend",fb);''lis.forEach(function(li,i){var L=String.fromCharCode(65+i);li.tabIndex=0;li.setAttribute("role","button");''function pick(){if(ol.classList.contains("answered"))return;ol.classList.add("answered");var ok=L===key;h.hidden=true;''lis.forEach(function(x,j){var X=String.fromCharCode(65+j);x.classList.toggle("is-key",X===key);x.classList.toggle("is-wrong",X===L&&!ok);});''fb.hidden=false;fb.className="nt-fb "+(ok?"ok":"bad");fb.textContent=ok?"答對了！":"答錯了，你選 ("+L+")，正確答案是 ("+key+")。";''var r=document.createElement("button");r.type="button";r.textContent="重新作答";fb.appendChild(r);''r.onclick=function(e){e.stopPropagation();ol.classList.remove("answered");fb.hidden=true;h.hidden=false;lis.forEach(function(x){x.classList.remove("is-key","is-wrong");});if(btn.getAttribute("aria-expanded")==="true")btn.click();};''if(btn.getAttribute("aria-expanded")!=="true")btn.click();}''li.addEventListener("click",function(e){if(e.target.closest("a"))return;pick();});li.addEventListener("keydown",function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();pick();}});});});}'
          'if(document.readyState!=="loading")setTimeout(go,0);else document.addEventListener("DOMContentLoaded",function(){setTimeout(go,0);});})();</script>')
    s = re.sub(r'<script id="notes-theme-js">.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<style id="notes-theme">.*?</style>', '', s, flags=re.S)
    # 外觀層放在最後一個 <style> 之後，才能覆蓋原本的樣式
    idx = s.rfind('</style>')
    s = s[:idx + 8] + block + s[idx + 8:] if idx >= 0 else s.replace('</head>', block + '</head>', 1)
    # body 標記課程，頁首課名加上 logo 字
    s = re.sub(r'<body(?![^>]*data-course)', f'<body data-course="{key}"', s, count=1)
    s = re.sub(r'(<div class="brand")(?![^>]*data-logo)', rf'\1 data-logo="{logo}"', s)
    i = s.rfind('</body>')
    s = s[:i] + js + s[i:] if i >= 0 else s + js
    p.write_text(s, encoding='utf-8')
    if key in ('fsa', 'mb'):   # 縮寫小辭典（2026/11/14）
        import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
        import abbrev; abbrev.inject(p, key)
    return p
