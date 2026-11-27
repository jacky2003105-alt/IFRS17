# -*- coding: utf-8 -*-
"""課程筆記網站｜共用頁面外框 v5（2026/11/14）。

所有課程網站的組版程式都用這裡的 shell() 產生 <head>、頁首、麵包屑、章首、頁尾，
樣式與互動統一放在 assets/style.css、assets/site.js（同一資料夾的 style.css、site.js 是母版，
組版時用 install_assets() 複製過去）。設計規範見規則檔 14.14。
"""
import html, hashlib, shutil, re
from pathlib import Path

UI = Path(__file__).resolve().parent

TOOLS = [('exam', '工具：測驗模式'), ('notes', '工具：我的重點與筆記')]

THEME_BOOT = ("<script>try{var t=localStorage.getItem('notes:theme')||(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');"
              "document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>")


def ver(p):
    p = Path(p)
    return hashlib.md5(p.read_bytes()).hexdigest()[:8] if p.exists() else '0'


def install_assets(site):
    """把共用的 style.css、site.js 複製到 site/assets/。"""
    a = Path(site) / 'assets'
    a.mkdir(parents=True, exist_ok=True)
    for f in ('style.css', 'site.js', 'webr.js', 'tools.js'):
        shutil.copy2(UI / f, a / f)


def esc(s):
    return html.escape(s, quote=True)


def split_title(title):
    """「第 6 章　迴歸分析」→ ('第 6 章', '迴歸分析')；沒有全形空白就整串當標題。"""
    if '　' in title:
        a, b = title.split('　', 1)
        return a.strip(), b.strip()
    return '', title


def shell(*, site, course, short, logo, key, cid, title, body, chapters, homework=(), toc=(), prev=None, nxt=None,
          meta=None, crumbs=None, katex=True, extra_head='', foot=''):
    """產生完整 HTML。

    course   課程中文名（頁首、<title>）       short  手機頁首用的短名（目前與 course 相同即可）
    logo     頁首左邊方塊裡的 1～3 個字元       key    localStorage 前綴與 data-course
    chapters / homework：[(cid, 標題)]          toc    [(錨點, 編號, 小節名)]
    prev / nxt：(cid, 顯示名) 或 None           meta   章首資訊列，例如 ['6 節', '18 題']
    """
    site = Path(site)
    is_index = cid == 'index'
    hw = cid.startswith('hw')
    items = homework if hw else chapters
    first = '' if hw else (f'<option value="index.html"{" selected" if is_index else ""}>首頁：課程介紹與使用說明</option>'
                           + ''.join(f'<option value="{c}.html"{" selected" if c == cid else ""}>{t}</option>' for c, t in TOOLS))
    opts = first + ''.join(f'<option value="{c}.html"{" selected" if c == cid else ""}>{esc(t)}</option>' for c, t in items)
    mode = ''
    if homework:
        mode = (f'<nav class="mode" aria-label="切換課程或作業">'
                f'<a href="{chapters[0][0]}.html" data-mode="course"{" class=on" if not hw else ""}>課程</a>'
                f'<a href="{homework[0][0]}.html" data-mode="hw"{" class=on" if hw else ""}>作業</a></nav>')
    label = '選擇作業' if hw else '選擇單元'
    eyebrow, h1 = split_title(title)
    if is_index:
        head = ''
    else:
        if crumbs is None:
            crumbs = ([('index.html', '首頁'), (None, '學習工具'), (None, h1)] if cid in dict(TOOLS) else
                      [('index.html', '首頁'), (None, '作業' if hw else '課程筆記'), (None, eyebrow or h1)])
        cr = '<span class="sep">›</span>'.join(f'<a href="{u}">{esc(t)}</a>' if u else f'<span>{esc(t)}</span>' for u, t in crumbs)
        toc_html = ''.join(f'<li><a href="#{s}"><span>{esc(n)}</span>{esc(t)}</a></li>' for s, n, t in toc)
        head_toc = (f'<details class="ch-toc"><summary>{"本頁" if hw else "本章"}目錄（{len(toc)} 節）</summary><ol>{toc_html}</ol></details>'
                    if toc else '')
        meta_html = ('<p class="ch-meta">' + ''.join(f'<span>{esc(m)}</span>' for m in meta) + '</p>') if meta else ''
        head = (f'<nav class="crumbs" aria-label="目前位置">{cr}</nav>'
                f'<header class="ch-head">{f"<p class=eyebrow>{esc(eyebrow)}</p>" if eyebrow else ""}<h1>{esc(h1)}</h1>{meta_html}{head_toc}</header>')
    pager = ''
    if prev or nxt:
        lab = ('上一份', '下一份') if hw else ('上一章', '下一章')
        pager = '<nav class="pager" aria-label="上一頁與下一頁">' + \
            (f'<a class="prev" href="{prev[0]}.html"><small>← {lab[0]}</small>{esc(prev[1])}</a>' if prev else '') + \
            (f'<a class="next" href="{nxt[0]}.html"><small>{lab[1]} →</small>{esc(nxt[1])}</a>' if nxt else '') + '</nav>'
    kt = ''
    kt_js = ''
    if katex:
        kt = '<link rel="stylesheet" href="assets/katex/katex.min.css">'
        kt_js = '<script src="assets/katex/katex.min.js"></script><script src="assets/katex/auto-render.min.js"></script>'
    page_title = f'{course}｜課程筆記' if is_index else f'{title.replace("　", " ")}｜{course}'
    search = site / 'assets/search.js'
    glf = site / 'assets/glossary.js'
    gl = f'<script src="assets/glossary.js?v={ver(glf)}"></script>' if glf.exists() else ''
    return f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(page_title)}</title>
<meta name="color-scheme" content="light dark">
{THEME_BOOT}
{kt}
<link rel="stylesheet" href="assets/style.css?v={ver(site / "assets/style.css")}">
{extra_head}
</head><body data-page="{cid}" data-mode="{'hw' if hw else 'course'}" data-course="{key}" data-key="{key}">
<a class="skip" href="#main">跳到主要內容</a>
<header class="topbar"><a class="brand" href="index.html" aria-label="{esc(course)}｜課程筆記首頁"><span>{esc(course)}</span><span class="sub">｜課程筆記</span></a>
<div class="pickers">{mode}<label for="unitSelect">{label}</label><select id="unitSelect" aria-label="{label}">{opts}</select></div></header>
<main class="wrap" id="main">{head}
{body}
{pager}</main>
<footer class="site-foot"><span>{esc(course)}｜課程筆記</span>{foot}</footer>
{kt_js}
<script src="assets/search.js?v={ver(search)}"></script>
{gl}
<script src="assets/site.js?v={ver(site / "assets/site.js")}"></script>
</body></html>'''


def count_q(body):
    return len(re.findall(r'<article class="q"', body))


def cards(items, blurbs, done=None):
    """首頁卡片：上面小字是「第 n 章」，下面是章名與一句話說明。"""
    out = []
    for c, t in items:
        no, name = split_title(t)
        inner = (f'<span class="no">{esc(no)}</span>' if no else '') + f'<h3>{esc(name)}</h3><p>{esc(blurbs.get(c, ""))}</p>'
        if done is None or c in done:
            out.append(f'<a class="card" href="{c}.html">{inner}</a>')
        else:
            out.append(f'<div class="card" aria-disabled="true">{inner.replace("<p>", "<p>（製作中）", 1)}</div>')
    return '<div class="cards">' + ''.join(out) + '</div>'


def hero(site, course, lead, extra_stats=()):
    """首頁開頭：課程名、一段簡介、統計數字（章、題、作業）與「上次讀到」的位置。"""
    site = Path(site)
    ch = sorted(site.glob('ch*.html')); hw = sorted(site.glob('hw*.html'))
    nq = sum(count_q(f.read_text(encoding='utf-8')) for f in ch)
    stats = [(len(ch), '章'), (nq, '題 Concept Check')] + ([(len(hw), '份作業')] if hw else []) + list(extra_stats)
    st = ''.join(f'<li><b>{n}</b>{esc(l)}</li>' for n, l in stats)
    return (f'<section class="hero"><p class="eyebrow">課程筆記</p><h1>{esc(course)}</h1>'
            f'<p class="lead">{lead}</p><ul class="stats">{st}</ul>'
            '<div class="hero-actions"><a class="primary" href="ch01.html">從第 1 章開始讀</a><a href="exam.html">測驗模式</a><a href="notes.html">我的重點與筆記</a></div>'
            '</section><div class="resume-slot"></div>')


# ---------- 名詞小辭典：名詞第一次出現時加上虛線與說明（規則 14.14） ----------
_SKIP_TAGS = {'code', 'pre', 'a', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'script', 'style', 'button', 'summary', 'select', 'option', 'kbd', 'mark', 'nav'}
_SKIP_CLASS = re.compile(r'\b(cc|paste|katex|q|refbox|ch-toc|out|code|rfig|gl|card|crumbs|stats)\b')
_VOID = {'br', 'img', 'input', 'hr', 'meta', 'link', 'source', 'col', 'wbr'}


def locate_terms(terms, pages):
    """找每個名詞「以粗體定義」的第一個小節；找不到就指到 terms 裡寫的那一章。"""
    loc = {}
    for t, en, d, ch in terms:
        pat = re.compile(r'<strong>' + re.escape(t) + r'</strong>')
        for cid, title, body, toc in pages:
            m = pat.search(body)
            if m:
                secs = [x for x in re.finditer(r'<section class="sec" id="([^"]+)"', body) if x.start() < m.start()]
                sid = secs[-1].group(1) if secs else ''
                lab = split_title(title)[0] or title
                num = next((n for s, n, _ in toc if s == sid), '')
                loc[t] = (f'{cid}.html#{sid}' if sid else f'{cid}.html', f'{lab} {num}'.strip(), cid, sid)
                break
        else:
            title = next((tt for c, tt, *_ in pages if c == ch), ch)
            loc[t] = (f'{ch}.html', split_title(title)[0] or title, ch, '')
    return loc


def glossary_js(terms, loc):
    data = [dict(t=t, en=en, d=d, h=loc[t][0], l=loc[t][1]) for t, en, d, ch in terms]
    import json
    return 'window.GLOSSARY=' + json.dumps(data, ensure_ascii=False) + ';'


def annotate(cid, body, terms, loc, avoid=()):
    """在一頁的正文裡，每個名詞只標第一次出現（程式碼、標題、連結、題目、可貼段落內不標；定義所在的小節不標）。"""
    order = sorted(range(len(terms)), key=lambda i: -len(terms[i][0]))
    pats = []
    for i in order:
        t = terms[i][0]
        if re.fullmatch(r'[A-Za-z_][\w\-/ ]*', t):
            pats.append((i, re.compile(r'(?<![A-Za-z0-9_])' + re.escape(t) + r'(?![A-Za-z0-9_])')))
        else:
            pats.append((i, re.compile(re.escape(t))))
    done, out, stack, cur_sec = set(), [], [], ''
    for tok in re.split(r'(<[^>]+>)', body):
        if tok.startswith('<'):
            out.append(tok)
            m = re.match(r'<\s*(/)?\s*([a-zA-Z0-9]+)', tok)
            if not m:
                continue
            closing, tag = m.group(1), m.group(2).lower()
            if tag in _VOID or tok.endswith('/>'):
                continue
            if closing:
                while stack:
                    t0, _ = stack.pop()
                    if t0 == tag:
                        break
            else:
                cls = re.search(r'class="([^"]*)"', tok)
                skip = tag in _SKIP_TAGS or bool(cls and _SKIP_CLASS.search(cls.group(1)))
                stack.append((tag, skip))
                if tag == 'section' and cls and re.search(r'\bsec\b', cls.group(1)):
                    i2 = re.search(r'id="([^"]+)"', tok); cur_sec = i2.group(1) if i2 else ''
            continue
        if not tok.strip() or any(s for _, s in stack):
            out.append(tok); continue
        # 在這段文字中依序找還沒標過的名詞（一段文字最多標 3 個，避免整段都是虛線）
        blocks = [(m.start(), m.end(), w) for w in avoid for m in re.finditer(re.escape(w), tok)]   # 複合詞範圍
        spans = []
        for i, pat in pats:
            if i in done or len(spans) >= 3:
                continue
            t = terms[i][0]
            if loc[t][2] == cid and loc[t][3] in ('', cur_sec):
                continue
            for m in pat.finditer(tok):
                # 名詞落在比它長的複合詞裡（例如「虛擬函數」裡的「函數」）就不標；名詞本身就是那個複合詞則照標
                if any(a <= m.start() and m.end() <= b and len(w) > len(t) for a, b, w in blocks):
                    continue
                if not any(a < m.end() and m.start() < b for a, b, _ in spans):
                    spans.append((m.start(), m.end(), i)); done.add(i); break
        if not spans:
            out.append(tok); continue
        spans.sort(); pos = 0; buf = []
        for a, b, i in spans:
            buf.append(tok[pos:a])
            buf.append(f'<span class="gl" tabindex="0" role="button" data-g="{terms[i][0]}">{tok[a:b]}</span>')
            pos = b
        buf.append(tok[pos:]); out.append(''.join(buf))
    return ''.join(out)


def glossary_section(terms, loc):
    """首頁的「名詞小辭典」：依章排序的完整清單。"""
    rows = sorted(terms, key=lambda x: (loc[x[0]][2], x[0]))
    items = ''.join(f'<div class="gl-row" id="gl-{esc(t)}"><dt>{esc(t)}<small>{esc(en)}</small></dt>'
                    f'<dd>{esc(d)} <a href="{loc[t][0]}">詳見 {esc(loc[t][1])} →</a></dd></div>' for t, en, d, ch in rows)
    return f'<dl class="glossary">{items}</dl>'


# ---------- 學習工具頁：測驗模式、我的重點與筆記（規則 14.14） ----------
def write_questions(site, qbank, chapters):
    """把所有 Concept Check 寫成 assets/questions.js，給測驗模式用。"""
    import json
    names = {c: t for c, t in chapters}
    data = dict(ch=[[c, t] for c, t in chapters], q=[dict(q, ch=names.get(q['p'], q['p'])) for q in qbank])
    (Path(site) / 'assets/questions.js').write_text('window.QBANK=' + json.dumps(data, ensure_ascii=False) + ';', encoding='utf-8')
    install_tools(site)


def install_tools(site):
    shutil.copy2(UI / 'tools.js', Path(site) / 'assets/tools.js')


def tool_pages():
    exam = ('<div class="tool-intro ch-intro"><p>從你選的章節隨機抽題，作答時看不到答案；交卷後選擇題自動計分，填空、簡答、寫程式題看參考答案後自己判斷對錯。'
            '每一題都附上「回到教學」連結，答錯的題目可以一鍵加入「不熟」。成績只記在這台裝置的瀏覽器裡。</p></div>'
            '<div id="exam-app" class="exam"></div>'
            '<script src="assets/questions.js"></script><script src="assets/tools.js" defer></script>')
    notes = ('<div class="tool-intro ch-intro"><p>在任何章節頁選取一段文字，會出現「畫重點」與「加筆記」按鈕。這一頁把所有重點與筆記依章節整理在一起，點連結會跳回原處。'
             '資料只存在這台裝置的瀏覽器裡；要換裝置、備份或分享給同學，請用下面的「匯出」與「匯入」。</p></div>'
             '<div id="notes-app" class="notes-app"></div><script src="assets/tools.js" defer></script>')
    return [('exam', '學習工具　測驗模式', exam), ('notes', '學習工具　我的重點與筆記', notes)]
