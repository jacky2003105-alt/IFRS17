#!/usr/bin/env python3
"""IFRS 17 與 TW-ICS 精算實務講義：組版程式

src/chNN.md  →  site/chNN.html，另產生 site/index.html。
用法：python3 build.py            （全部）
      python3 build.py 1 3        （只建第 1、3 章與首頁）
內容語法見 README_製作.md。
"""
import json, hashlib, html, re, sys
from pathlib import Path
import markdown

R = Path(__file__).resolve().parent
SRC, SITE = R / 'src', R / 'site'
sys.path.insert(0, str(R))
from chapters import CHAPTERS, PARTS
import sheets as SH
import glossary as GL

E = lambda s: html.escape(str(s), quote=True)
CH = {c['n']: c for c in CHAPTERS}

def ver(f):
    p = SITE / 'assets' / f
    return hashlib.md5(p.read_bytes()).hexdigest()[:8] if p.exists() else '0'

# ------------------------------------------------------------ 數學保護
MATH = []
CJK = re.compile(r'[\u3400-\u9fff\uf900-\ufaff，。、：；（）「」？！]+')
def cjk_text(t):
    out, i = [], 0
    # 已在 \text{...} 裡的中文不動
    for m in re.finditer(r'\\(?:text|mathrm|operatorname)\{[^{}]*\}', t):
        out.append(CJK.sub(lambda k: r'\text{' + k.group(0) + '}', t[i:m.start()])); out.append(m.group(0)); i = m.end()
    out.append(CJK.sub(lambda k: r'\text{' + k.group(0) + '}', t[i:]))
    return ''.join(out)

def stash_math(s):
    def disp(m):
        MATH.append('\\[' + cjk_text(m.group(1)) + '\\]'); return f'@@M{len(MATH)-1}@@'
    def inl(m):
        MATH.append('$' + cjk_text(m.group(1)) + '$'); return f'@@M{len(MATH)-1}@@'
    s = re.sub(r'\$\$(.+?)\$\$', disp, s, flags=re.S)
    s = re.sub(r'(?<![\\\w])\$(?!\s)([^$\n]+?)(?<!\s)\$', inl, s)
    return s

def unstash(h):
    return re.sub(r'@@M(\d+)@@', lambda m: E(MATH[int(m.group(1))]).replace('&#x27;', "'"), h)

# ------------------------------------------------------------ 交叉連結
def xref(s, cur):
    def ch(m):
        n = int(m.group(1))
        if n not in CH or n == cur: return m.group(0)
        return f'[{m.group(0)}](ch{n:02d}.html)'
    def sec(m):
        a, b = int(m.group(1)), int(m.group(2))
        if a not in CH: return m.group(0)
        href = (f'ch{a:02d}.html' if a != cur else '') + f'#s{a}-{b}'
        return f'[{m.group(0)}]({href})'
    lines = []
    for ln in s.split('\n'):
        if ln.startswith(('#', '@', ':::', '|')) or 'http' in ln: lines.append(ln); continue
        ln = re.sub(r'(?<![\[\d.])(\d{1,2})\.(\d{1,2}) 節', sec, ln)
        ln = re.sub(r'第 ?(\d{1,2}) ?章(?![^\[]*\])', ch, ln)
        lines.append(ln)
    return '\n'.join(lines)

# ------------------------------------------------------------ 區塊語法
BOXES = {'key': '重點', 'derive': '推導', 'ex': '例題', 'warn': '易錯提醒', 'excel': '在 Excel 裡做', 'std': '準則與法規',
         'tw': '台灣實務', 'sum': '本節總結', 'intuit': '直覺', 'interview': '面試這樣講'}
QN = [0]

def md(text):
    return markdown.markdown(text, extensions=['tables', 'md_in_html', 'attr_list', 'sane_lists'])

def blocks(s, cur):
    out, i, L = [], 0, s.split('\n')
    while i < len(L):
        ln = L[i]
        m = re.match(r'^:::(\w+)\s*(.*)$', ln)
        if m and m.group(1) in BOXES or (m and m.group(1) == 'q'):
            kind, title = m.group(1), m.group(2).strip()
            j = i + 1; body = []
            while j < len(L) and L[j].strip() != ':::': body.append(L[j]); j += 1
            if kind == 'q':
                QN[0] += 1
                txt = '\n'.join(body); qpart, _, apart = txt.partition('\n>>>')
                qid = f'q{cur}-{QN[0]}'
                out.append(f'<article class="q" id="{qid}" markdown="1"><div class="q-meta"><h4><a href="#{qid}">練習 {cur}-{QN[0]}</a></h4><span>{E(title)}</span></div>\n\n{qpart}\n\n'
                           f'<button class="toggle" type="button" aria-expanded="true">隱藏解答</button><div class="sol" markdown="1">\n\n{apart.strip()}\n\n</div></article>')
            else:
                head = title or BOXES[kind]
                out.append(f'<div class="box {kind}" markdown="1"><div class="bh">{E(head)}</div>\n\n' + '\n'.join(body) + '\n\n</div>')
            i = j + 1; continue
        m = re.match(r'^@sheet\s+(\S+)', ln)
        if m:
            out.append(SH.html_block(m.group(1))); i += 1; continue
        m = re.match(r'^@fig\s+(\S+)\s*\|\s*(.*)$', ln)
        if m:
            p = R / 'figs' / (m.group(1) + '.svg')
            svg = p.read_text() if p.exists() else f'<p style="color:#b4232c">缺圖：{m.group(1)}</p>'
            svg = re.sub(r'<\?xml[^>]*>|<!DOCTYPE[^>]*>', '', svg)
            out.append(f'<figure id="fig-{m.group(1)}">{svg}<figcaption>{E(m.group(2))}</figcaption></figure>'); i += 1; continue
        out.append(ln); i += 1
    return '\n'.join(out)

def tables(h):
    h = h.replace('<table>', '<div class="table-wrap"><table class="t">').replace('</table>', '</table></div>')
    # 數字欄靠右
    return re.sub(r'<td>(\s*[-−+]?[\d,]+(?:\.\d+)?%?\s*)</td>', r'<td class="n">\1</td>', h)

def plain(h):
    return re.sub(r'<p>(即：.*?)</p>', r'<p class="plain">\1</p>', h, flags=re.S)

# ------------------------------------------------------------ 頁面
def unit_select(cur):
    o = ['<select id="unitSelect" aria-label="選擇單元"><option value="index.html">首頁與學習路線</option>']
    for pid, pname in PARTS:
        o.append(f'<optgroup label="{E(pname)}">')
        for c in CHAPTERS:
            if c['part'] != pid: continue
            o.append(f'<option value="ch{c["n"]:02d}.html"{" selected" if c["n"] == cur else ""}>第 {c["n"]} 章　{E(c["title"])}</option>')
        o.append('</optgroup>')
    return ''.join(o) + '</select>'

def shell(title, body, cur=0, side='', extra=''):
    return f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}｜IFRS 17 與 TW-ICS 精算實務講義</title>
<link rel="stylesheet" href="assets/katex/katex.min.css"><link rel="stylesheet" href="assets/ifrs.css?v={ver('ifrs.css')}">
<script defer src="assets/katex/katex.min.js"></script><script defer src="assets/katex/auto-render.min.js"></script>
<script defer src="assets/sheet.js?v={ver('sheet.js')}"></script><script defer src="assets/ifrs.js?v={ver('ifrs.js')}"></script>{extra}
</head><body><div class="progress"></div>
<div class="topbar"><a class="brand" href="index.html">IFRS 17 與 TW-ICS｜精算實務講義</a><div class="pickers"><label for="unitSelect">選擇單元</label>{unit_select(cur)}<button class="toggle-all" type="button">隱藏全部解答</button></div></div>
<div class="layout"><aside class="side">{side}</aside><main class="doc">{body}</main></div>
<button class="toggle-all float" type="button">隱藏全部解答</button><a class="totop" href="#top" aria-label="回到頂端">↑</a>
<footer>IFRS 17 與 TW-ICS 精算實務講義 · 內容依 IFRS 17 準則、金管會與保發中心公開資料、政大精算數學講義、KPMG 與 PwC 教材整理</footer>
</body></html>'''

def build_chapter(n):
    c = CH[n]; p = SRC / f'ch{n:02d}.md'
    if not p.exists(): return None
    raw = p.read_text()
    MATH.clear(); QN[0] = 0
    s = stash_math(raw)
    s = xref(s, n)
    s = blocks(s, n)
    # 小節
    secs = re.split(r'^## ', s, flags=re.M)
    intro, parts, toc = secs[0], [], []
    for k, chunk in enumerate(secs[1:], 1):
        head, _, body = chunk.partition('\n')
        m = re.match(r'(\d+\.\d+)\s+(.*?)\s*(?:\{#([\w-]+)\})?$', head.strip())
        no, t, sid = (m.group(1), m.group(2), m.group(3)) if m else (f'{n}.{k}', head.strip(), None)
        sid = sid or 's' + no.replace('.', '-')
        toc.append((sid, no, t))
        parts.append(f'<section class="sec" id="{sid}"><h2><span class="no">{no}</span>{md(t)[3:-4]}</h2>\n{md(body)}</section>')
    h = md(intro) + ''.join(parts)
    h = tables(plain(h))
    h = GL.annotate(h)
    h = unstash(h)
    prev = CH.get(n - 1); nxt = CH.get(n + 1)
    pager = '<nav class="pager">' + (f'<a href="ch{n-1:02d}.html"><small>上一章</small>第 {n-1} 章　{E(prev["title"])}</a>' if prev else '<a href="index.html"><small>回到</small>首頁</a>') + \
            (f'<a class="next" href="ch{n+1:02d}.html"><small>下一章</small>第 {n+1} 章　{E(nxt["title"])}</a>' if nxt and (SRC / f'ch{n+1:02d}.md').exists() else '') + '</nav>'
    pname = dict(PARTS)[c['part']]
    xl_count = h.count('class="xl"'); q_count = h.count('class="q"')
    hero = (f'<div class="hero" id="top"><div class="part">{E(pname)}　·　第 {n} 章</div><h1>{E(c["title"])}</h1><p>{E(c["summary"])}</p>'
            f'<div class="meta"><span>{len(toc)} 節</span>' + (f'<span>{xl_count} 個 Excel 練習</span>' if xl_count else '') + (f'<span>{q_count} 題練習</span>' if q_count else '') +
            (f'<a href="pdf/{PDFN[f"ch{n:02d}"]}.pdf" download>下載本章 PDF</a>' if (SITE / 'pdf' / f'{PDFN[f"ch{n:02d}"]}.pdf').exists() else '') + '</div></div>')
    side = (f'<div class="ch-no">第 {n} 章</div><div class="ch-t">{E(c["title"])}</div><ol>' + ''.join(f'<li><a href="#{sid}">{no}　{E(re.sub(r"<[^>]+>", "", t))}</a></li>' for sid, no, t in toc) + '</ol>'
            '<div class="side-nav"><a href="index.html">← 回首頁</a></div>')
    used = sorted(set(re.findall(r'data-sheet="([^"]+)"', h)))
    extra = ('<script>window.SHEETS=' + json.dumps({k: SH.web_def(k) for k in used}, ensure_ascii=False) + ';</script>') if used else ''
    extra += '<script>window.GLOSSARY=' + json.dumps(GL.web(h), ensure_ascii=False) + ';</script>'
    out = shell(f'第 {n} 章 {c["title"]}', hero + h + pager, n, side, extra)
    (SITE / f'ch{n:02d}.html').write_text(out)
    return dict(n=n, secs=len(toc), sheets=len(used), qs=q_count, size=len(out))

PDFN = json.loads((R / 'tools' / 'titles.json').read_text(encoding='utf-8'))

OLD_MAP = {1: 8, 2: 8, 3: 8, 4: 9, 5: 10, 6: 11, 7: 8, 8: 11, 9: 8, 10: 11, 11: 8, 12: 14, 13: 14, 14: 14, 15: 16, 16: 16, 17: 16,
           18: 17, 19: 17, 20: 17, 21: 17, 22: 17, 23: 18, 24: 18, 25: 18, 26: 18, 27: 18, 28: 18, 29: 19, 30: 19, 31: 19, 32: 19,
           33: 19, 34: 19, 35: 15}

def build_index():
    rows = []
    for pid, pname in PARTS:
        items = []
        for c in CHAPTERS:
            if c['part'] != pid: continue
            done = (SRC / f'ch{c["n"]:02d}.md').exists()
            items.append(f'<li><a href="ch{c["n"]:02d}.html"><b>第 {c["n"]} 章　{E(c["title"])}</b><small>{E(c["summary"])}</small></a></li>'
                         if done else f'<li><a aria-disabled="true" style="opacity:.6"><span class="st">製作中</span><b>第 {c["n"]} 章　{E(c["title"])}</b><small>{E(c["summary"])}</small></a></li>')
        rows.append(f'<div class="part-card" id="{pid}"><h2>{E(pname)}</h2><ul class="ch-list">{"".join(items)}</ul></div>')
    # Excel 練習總覽：依章節列出每一個練習
    allsheets = SH.load()
    xl_rows = []
    for k, d in allsheets.items():
        n = int(k[2:4])
        xl_rows.append(f'<tr><td>第 {n} 章</td><td><a href="ch{n:02d}.html#xl-{k}">{E(d["title"])}</a></td>'
                       f'<td><a href="xlsx/{k}.xlsx" download>xlsx</a></td></tr>')
    nq = sum(len(re.findall(r'^:::q ', (SRC / f'ch{c["n"]:02d}.md').read_text(), re.M)) for c in CHAPTERS if (SRC / f'ch{c["n"]:02d}.md').exists())
    stats = (f'<div class="stats"><div><b>{len(CHAPTERS)}</b><span>章</span></div><div><b>{len(allsheets)}</b><span>個 Excel 練習</span></div>'
             f'<div><b>{nq}</b><span>題練習與面試題</span></div></div>')
    xl_table = ('<section class="sec" id="xl-list"><h2>Excel 練習總覽</h2><p>每個練習都可以直接在網頁上輸入公式、按「檢查答案」，也可以下載 xlsx（含「練習」與「解答」兩個工作表）在 Excel 裡做。</p>'
                '<div class="table-wrap"><table class="t"><thead><tr><th>章</th><th>練習</th><th>下載</th></tr></thead><tbody>'
                + ''.join(xl_rows) + '</tbody></table></div></section>')
    intro = (SRC / 'index.md').read_text() if (SRC / 'index.md').exists() else ''
    MATH.clear(); body_intro = unstash(tables(md(stash_math(intro))))
    hero = ('<div class="hero" id="top"><div class="part">精算實務講義</div><h1>IFRS 17 與 TW-ICS：從精算數學到 Excel 實作</h1>'
            '<p>從利率、債券、生命表與準備金出發，一步一步算到 IFRS 17 的 BEL、RA、CSM，再到 TW-ICS 的資本要求。每一章都有推導、數字例子，以及可以直接在網頁上輸入公式的 Excel 練習。</p>' + stats + '</div>')
    body = hero + f'<section class="sec" id="guide">{body_intro}</section>' + '<div class="parts">' + ''.join(rows) + '</div>' + xl_table
    side = ('<div class="ch-t">首頁</div><ol><li><a href="#guide">怎麼用這份講義</a></li>'
            + ''.join(f'<li><a href="#{pid}">{E(p)}</a></li>' for pid, p in PARTS) + '<li><a href="#xl-list">Excel 練習總覽</a></li></ol>')
    redirect = ('<script>(function(){var m=location.hash.match(/^#s(\\d\\d)$/);if(!m)return;var M=' + json.dumps(OLD_MAP)
                + ';var n=M[parseInt(m[1],10)];if(n)location.replace("ch"+(n<10?"0":"")+n+".html");})();</script>')
    (SITE / 'index.html').write_text(shell('首頁', body, 0, side, redirect))

if __name__ == '__main__':
    (SITE / 'assets').mkdir(parents=True, exist_ok=True)
    import shutil
    for f in ('ifrs.css', 'ifrs.js', 'sheet.js'):
        shutil.copy2(R / 'assets' / f, SITE / 'assets' / f)
    want = [int(a) for a in sys.argv[1:]] or [c['n'] for c in CHAPTERS]
    for n in want:
        r = build_chapter(n)
        if r: print(r)
    build_index(); print('index ok')
