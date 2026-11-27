#!/usr/bin/env python3
"""IFRS 17 與 TW-ICS 精算實務講義：組版程式（共用設計規範 v5）

src/chNN.md  →  site/chNN.html；另產生首頁、測驗模式、我的重點與筆記、全站搜尋索引、名詞小辭典。
頁面外框與互動用 ui/（商業分析網站原始檔的母版，見規則 14.14），本講義自己的元件在 assets/ifrs.css、ifrs.js、sheet.js。
用法：python3 build.py
"""
import json, hashlib, html, re, sys, shutil
from pathlib import Path
import markdown

R = Path(__file__).resolve().parent
SRC, SITE = R / 'src', R / 'site'
sys.path.insert(0, str(R)); sys.path.insert(0, str(R / 'ui'))
from chapters import CHAPTERS, PARTS
import sheets as SH
import glossary as GL
import notes_ui as UI

COURSE, KEY = 'IFRS 17 與 TW-ICS 精算實務', 'ifrs17'
E = lambda s: html.escape(str(s), quote=True)
CH = {c['n']: c for c in CHAPTERS}
CHS = [(f'ch{c["n"]:02d}', f'第 {c["n"]} 章　{c["title"]}') for c in CHAPTERS]
PDFN = json.loads((R / 'tools' / 'titles.json').read_text(encoding='utf-8'))


def ver(f):
    p = SITE / 'assets' / f
    return hashlib.md5(p.read_bytes()).hexdigest()[:8] if p.exists() else '0'


# ------------------------------------------------------------ 數學保護（行內 \( \)、獨立 \[ \]，避開 Excel 的 $B$1）
MATH = []
CJK = re.compile(r'[\u3400-\u9fff\uf900-\ufaff，。、：；（）「」？！]+')


def cjk_text(t):
    out, i = [], 0
    for m in re.finditer(r'\\(?:text|mathrm|operatorname)\{[^{}]*\}', t):
        out.append(CJK.sub(lambda k: r'\text{' + k.group(0) + '}', t[i:m.start()])); out.append(m.group(0)); i = m.end()
    out.append(CJK.sub(lambda k: r'\text{' + k.group(0) + '}', t[i:]))
    return ''.join(out)


def stash_math(s):
    def disp(m):
        MATH.append('\\[' + cjk_text(m.group(1)) + '\\]'); return f'@@M{len(MATH)-1}@@'

    def inl(m):
        MATH.append('\\(' + cjk_text(m.group(1)) + '\\)'); return f'@@M{len(MATH)-1}@@'
    s = re.sub(r'\$\$(.+?)\$\$', disp, s, flags=re.S)
    s = re.sub(r'(?<![\\\w])\$(?!\s)([^$\n]+?)(?<!\s)\$', inl, s)
    return s


def unstash(h):
    return re.sub(r'@@M(\d+)@@', lambda m: E(MATH[int(m.group(1))]).replace('&#x27;', "'"), h)


def strip_math(h):
    return re.sub(r'@@M\d+@@', ' ', h)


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
QRAW = []   # 本章題目：(id, 標題)


def md(text):
    return markdown.markdown(text, extensions=['tables', 'md_in_html', 'attr_list', 'sane_lists'])


def blocks(s, cur):
    out, i, L = [], 0, s.split('\n')
    while i < len(L):
        ln = L[i]
        m = re.match(r'^:::(\w+)\s*(.*)$', ln)
        if m and (m.group(1) in BOXES or m.group(1) == 'q'):
            kind, title = m.group(1), m.group(2).strip()
            j = i + 1; body = []
            while j < len(L) and L[j].strip() != ':::': body.append(L[j]); j += 1
            if kind == 'q':
                QN[0] += 1
                txt = '\n'.join(body); qpart, _, apart = txt.partition('\n>>>')
                qid = f'q{cur}-{QN[0]}'
                QRAW.append((qid, title))
                out.append(f'<article class="q" id="{qid}" markdown="1"><div class="q-meta"><h4><a href="#{qid}">練習 {cur}-{QN[0]}</a></h4>'
                           f'<span class="q-title">{E(title)}</span></div>\n<div class="q-text" markdown="1">\n\n{qpart}\n\n</div>\n'
                           f'<button class="toggle" type="button" aria-expanded="false">顯示解答</button>\n<div class="sol" hidden markdown="1">\n\n{apart.strip()}\n\n</div>\n</article>')
            else:
                bt = f'<span class="bt">{E(title)}</span>' if title else ''
                out.append(f'<div class="box {kind}" markdown="1"><div class="bh"><span class="tag">{BOXES[kind]}</span>{bt}</div>\n\n' + '\n'.join(body) + '\n\n</div>')
            i = j + 1; continue
        m = re.match(r'^@sheet\s+(\S+)', ln)
        if m:
            out.append(SH.html_block(m.group(1))); i += 1; continue
        m = re.match(r'^@fig\s+(\S+)\s*\|\s*(.*)$', ln)
        if m:
            p = R / 'figs' / (m.group(1) + '.svg')
            svg = p.read_text() if p.exists() else f'<p style="color:var(--bad)">缺圖：{m.group(1)}</p>'
            svg = re.sub(r'<\?xml[^>]*>|<!DOCTYPE[^>]*>', '', svg)
            out.append(f'<figure id="fig-{m.group(1)}">{svg}<figcaption>{E(m.group(2))}</figcaption></figure>'); i += 1; continue
        out.append(ln); i += 1
    return '\n'.join(out)


def tables(h):
    h = h.replace('<table>', '<div class="table-wrap"><table>').replace('</table>', '</table></div>')
    return re.sub(r'<td>(\s*[-−+]?[\d,]+(?:\.\d+)?%?\s*)</td>', r'<td class="n">\1</td>', h)


def plain(h):
    return re.sub(r'<p>(即：.*?)</p>', r'<p class="plain">\1</p>', h, flags=re.S)


def text_of(h):
    h = re.sub(r'<(script|style|svg)\b.*?</\1>', ' ', h, flags=re.S)
    h = re.sub(r'<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(h)).strip()


def inner(h, tag_open, tag):
    """取出 tag_open 開始、對應的 </tag> 之前的內容（處理巢狀同名標籤）。"""
    i = h.find(tag_open)
    if i < 0: return ''
    j = i + len(tag_open); depth = 1
    for m in re.finditer(rf'<(/?){tag}\b[^>]*>', h[j:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return h[j:j + m.start()]
    return h[j:]


# ------------------------------------------------------------ 章節
def build_chapter(n):
    cid = f'ch{n:02d}'
    raw = (SRC / f'{cid}.md').read_text()
    MATH.clear(); QN[0] = 0; QRAW.clear()
    s = blocks(xref(stash_math(raw), n), n)
    secs = re.split(r'^## ', s, flags=re.M)
    intro, parts, toc = secs[0], [], []
    for k, chunk in enumerate(secs[1:], 1):
        head, _, body = chunk.partition('\n')
        m = re.match(r'(\d+\.\d+)\s+(.*?)\s*(?:\{#([\w-]+)\})?$', head.strip())
        no, t, sid = (m.group(1), m.group(2), m.group(3)) if m else (f'{n}.{k}', head.strip(), None)
        sid = sid or 's' + no.replace('.', '-')
        th = md(t)[3:-4]
        toc.append((sid, no, text_of(strip_math(th))))
        parts.append(f'<section class="sec" id="{sid}" data-label="{no} {E(text_of(strip_math(th)))}"><h2><span class="num">{no}</span>{th}</h2>\n{md(body)}</section>')
    pdf = PDFN[cid]
    has_pdf = (SITE / 'pdf' / f'{pdf}.pdf').exists()
    if not has_pdf:
        print(f'注意：{cid} 沒有 PDF（site/pdf/{pdf}.pdf），先跑 node tools/pdf.cjs {cid} 再重新 build')
    pdf_link = (f'<p class="pdf-dl"><a href="pdf/{E(pdf)}.pdf" download>下載本單元 PDF</a></p>' if has_pdf else '')
    h = pdf_link + f'<div class="ch-intro">{md(intro)}</div>' + ''.join(parts)
    h = GL.annotate(tables(plain(h)), n)
    # 搜尋索引與題庫（搜尋文字拿掉數學式，避免 LaTeX 原始碼進入結果）
    search = []
    for sid, no, t in toc:
        sec_html = inner(h, f'<section class="sec" id="{sid}"', 'section')
        search.append(dict(p=f'{cid}.html', a=sid, t=f'第 {n} 章・{no} {t}', x=text_of(strip_math(sec_html))[:1600]))
    qbank = []
    for qid, title in QRAW:
        art = inner(h, f'<article class="q" id="{qid}"', 'article')
        before = h[:h.find(f'<article class="q" id="{qid}"')]
        sm = list(re.finditer(r'<section class="sec" id="([^"]+)"', before))
        sid = sm[-1].group(1) if sm else ''
        sec_no = next((no for s2, no, _ in toc if s2 == sid), '')
        stem = inner(art, '<div class="q-text">', 'div')
        sol = inner(art, '<div class="sol" hidden', 'div')
        sol = re.sub(r'^(="hidden")?>', '', sol)
        qbank.append(dict(p=cid, id=qid, sid=sid, sec=sec_no, kind=(title if n == 19 else '練習'), level=f'第 {n} 章', title=title,
                          stem=unstash(stem), sol=unstash(sol)))
        search.append(dict(p=f'{cid}.html', a=qid, t=f'第 {n} 章・練習 {qid[1:]}　{title}', x=text_of(strip_math(art))[:900]))
    h = unstash(h)
    used = sorted(set(re.findall(r'data-sheet="([^"]+)"', h)))
    q_count = len(QRAW)
    mins = max(5, round(len(text_of(h)) / 450))
    meta = [f'{len(toc)} 節'] + ([f'{len(used)} 個 Excel 練習'] if used else []) + ([f'{q_count} 題練習'] if q_count else []) + [f'閱讀約 {mins} 分鐘']
    extra = (f'<link rel="stylesheet" href="assets/ifrs.css?v={ver("ifrs.css")}">'
             + (('<script>window.SHEETS=' + json.dumps({k: SH.web_def(k) for k in used}, ensure_ascii=False) + ';</script>') if used else '')
             + f'<script defer src="assets/sheet.js?v={ver("sheet.js")}"></script><script defer src="assets/ifrs.js?v={ver("ifrs.js")}"></script>')
    prev = CHS[n - 2] if n > 1 else ('index', '首頁')
    nxt = CHS[n] if n < len(CHS) else None
    return dict(cid=cid, title=CHS[n - 1][1], body=h, toc=toc, meta=meta, extra=extra, prev=prev, nxt=nxt,
                search=search, qbank=qbank, stats=dict(n=n, secs=len(toc), sheets=len(used), qs=q_count))


# ------------------------------------------------------------ 首頁
OLD_MAP = {1: 8, 2: 8, 3: 8, 4: 9, 5: 10, 6: 11, 7: 8, 8: 11, 9: 8, 10: 11, 11: 8, 12: 14, 13: 14, 14: 14, 15: 16, 16: 16, 17: 16,
           18: 17, 19: 17, 20: 17, 21: 17, 22: 17, 23: 18, 24: 18, 25: 18, 26: 18, 27: 18, 28: 18, 29: 19, 30: 19, 31: 19, 32: 19,
           33: 19, 34: 19, 35: 15}


def index_body(nq):
    allsheets = SH.load()
    stats = [(len(CHAPTERS), '章'), (len(allsheets), '個 Excel 練習'), (nq, '題練習與面試題'), (len(GL.TERMS), '個名詞')]
    hero = ('<section class="hero"><p class="eyebrow">精算實務講義</p><h1>IFRS 17 與 TW-ICS：從精算數學到 Excel 實作</h1>'
            '<p class="lead">從利率、債券、生命表與準備金出發，一步一步算到 IFRS 17 的 BEL、RA、CSM，再到 TW-ICS 的資本要求。每一章都有推導、數字例子，以及可以直接在網頁上輸入公式的 Excel 練習。</p>'
            '<ul class="stats">' + ''.join(f'<li><b>{n}</b>{E(l)}</li>' for n, l in stats) + '</ul>'
            '<div class="hero-actions"><a class="primary" href="ch01.html">從第 1 章開始讀</a><a href="exam.html">測驗模式</a><a href="notes.html">我的重點與筆記</a></div>'
            '</section><div class="resume-slot"></div>')
    MATH.clear()
    guide = unstash(tables(md(stash_math((SRC / 'index.md').read_text()))))
    guide = f'<section class="sec" id="guide">{guide}</section>'
    blurbs = {f'ch{c["n"]:02d}': c['summary'] for c in CHAPTERS}
    parts = ''
    for pid, pname in PARTS:
        items = [(f'ch{c["n"]:02d}', f'第 {c["n"]} 章　{c["title"]}') for c in CHAPTERS if c['part'] == pid]
        a, b = int(items[0][0][2:]), int(items[-1][0][2:])
        parts += f'<h2 class="part-h" id="{pid}">{E(pname)}<small>第 {a}～{b} 章</small></h2>' + UI.cards(items, blurbs)
    rows = ''.join(f'<tr><td>第 {int(k[2:4])} 章</td><td><a href="ch{k[2:4]}.html#xl-{k}">{E(d["title"])}</a></td>'
                   f'<td><a href="xlsx/{k}.xlsx" download>xlsx</a></td></tr>' for k, d in allsheets.items())
    xl = ('<section class="sec" id="xl-list"><h2>Excel 練習總覽</h2><p>每個練習都可以直接在網頁上輸入公式、按「檢查答案」，也可以下載 xlsx（含「說明」「練習」「解答」「對答案」四個工作表）在 Excel 裡做，「對答案」會自動判斷每一格對不對。</p>'
          f'<div class="table-wrap"><table><thead><tr><th>章</th><th>練習</th><th>下載</th></tr></thead><tbody>{rows}</tbody></table></div></section>')
    gls = f'<section class="sec" id="glossary"><h2>名詞小辭典</h2><p>正文裡加虛線的名詞，滑過或點一下就會顯示這裡的定義。</p>{GL.glossary_section()}</section>'
    return hero + guide + parts + xl + gls


def main():
    (SITE / 'assets').mkdir(parents=True, exist_ok=True)
    UI.install_assets(SITE)
    for f in ('ifrs.css', 'ifrs.js', 'sheet.js'):
        shutil.copy2(R / 'assets' / f, SITE / 'assets' / f)
    pages = [build_chapter(c['n']) for c in CHAPTERS if (SRC / f'ch{c["n"]:02d}.md').exists()]
    search = [x for p in pages for x in p['search']]
    (SITE / 'assets' / 'search.js').write_text('window.SEARCH=' + json.dumps(search, ensure_ascii=False) + ';', encoding='utf-8')
    (SITE / 'assets' / 'glossary.js').write_text(GL.glossary_js(), encoding='utf-8')
    UI.write_questions(SITE, [q for p in pages for q in p['qbank']], CHS)
    for p in pages:
        out = UI.shell(site=SITE, course=COURSE, short=COURSE, logo='17', key=KEY, cid=p['cid'], title=p['title'], body=p['body'],
                       chapters=CHS, toc=p['toc'], prev=p['prev'], nxt=p['nxt'], meta=p['meta'], extra_head=p['extra'])
        (SITE / f'{p["cid"]}.html').write_text(out, encoding='utf-8')
        print(p['stats'])
    nq = sum(p['stats']['qs'] for p in pages)
    redirect = ('<script>(function(){var m=location.hash.match(/^#s(\\d\\d)$/);if(!m)return;var M=' + json.dumps(OLD_MAP)
                + ';var n=M[parseInt(m[1],10)];if(n)location.replace("ch"+(n<10?"0":"")+n+".html");})();</script>')
    css = f'<link rel="stylesheet" href="assets/ifrs.css?v={ver("ifrs.css")}">'
    idx = UI.shell(site=SITE, course=COURSE, short=COURSE, logo='17', key=KEY, cid='index', title=COURSE, body=index_body(nq),
                   chapters=CHS, extra_head=css + redirect)
    (SITE / 'index.html').write_text(idx, encoding='utf-8')
    for cid, title, body in UI.tool_pages():
        out = UI.shell(site=SITE, course=COURSE, short=COURSE, logo='17', key=KEY, cid=cid, title=title, body=body, chapters=CHS, extra_head=css)
        (SITE / f'{cid}.html').write_text(out, encoding='utf-8')
    print('index ok', len(search), 'search entries', nq, 'questions')


if __name__ == '__main__':
    main()
