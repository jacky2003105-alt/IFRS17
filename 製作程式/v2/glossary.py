"""名詞小辭典（共用設計規範 v5，規則 14.14）：每個名詞在每頁第一次出現處加虛線，滑過或點一下顯示定義與「詳見」連結。

資料在 glossary_data.py：(id, 名稱（英文）, 別名清單, 是什麼, 為什麼重要)。DEF_CH 指出定義所在的章。
輸出的標記與 site.js 相容：<span class="gl" data-g="名稱">，window.GLOSSARY=[{t,en,d,h,l}]。
"""
import html, json, re
from glossary_data import ITEMS

DEF_CH = {'pv': 1, 'df': 1, 'spot': 1, 'fwd': 1, 'annuity': 1, 'ytm': 2, 'dur': 2, 'conv': 2, 'tpx': 3, 'mu': 3, 'ae': 3,
          'apv': 4, 'equiv': 5, 'nar': 6, 'reserve': 6, 'pvr': 6, 'fpt': 6, 'zill': 6, 'lapse': 7, 'bel': 8, 'fcf': 8, 'lrc': 8,
          'ic': 8, 'ufr': 9, 'locked': 9, 'tvog': 9, 'llp': 9, 'ilp': 9, 'ra': 10, 'csm': 11, 'cu': 11, 'lc': 11, 'onerous': 11,
          'iacf': 11, 'lic': 12, 'ibnr': 12, 'cl': 12, 'vfee': 13, 'oci': 14, 'ifie': 14, 'ics': 16, 'mav': 16, 'moce': 16,
          'cr': 16, 'ndsr': 16, 'nw': 16, 'alm': 17}


def _split(name):
    m = re.match(r'^(.*?)（(.*)）$', name)
    return (m.group(1), m.group(2)) if m else (name, '')


TERMS = []          # (canonical, en, d, ch, aliases)
for gid, name, aliases, d, w in ITEMS:
    t, en = _split(name)
    TERMS.append(dict(id=gid, t=t, en=en, d=d + (f'為什麼重要：{w}' if w else ''), ch=DEF_CH.get(gid, 0), a=sorted(set(aliases + [t]), key=len, reverse=True)))

_SKIP_TAGS = {'code', 'pre', 'a', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'script', 'style', 'button', 'summary', 'select', 'option',
              'kbd', 'mark', 'nav', 'figure', 'figcaption', 'th'}
_SKIP_CLASS = re.compile(r'\b(q|xl-block|xl|katex|ch-toc|crumbs|stats|card|gl|pdf-dl)\b')
_VOID = {'br', 'img', 'input', 'hr', 'meta', 'link', 'source', 'col', 'wbr', 'path', 'line', 'circle', 'rect'}


def _pattern():
    pats = sorted(((al, i) for i, T in enumerate(TERMS) for al in T['a']), key=lambda x: -len(x[0]))
    parts = []
    for al, _ in pats:
        e = re.escape(al)
        parts.append(r'(?<![A-Za-z0-9_])' + e + r'(?![A-Za-z0-9_])' if re.fullmatch(r'[A-Za-z0-9/\- ]+', al) else e)
    return re.compile('|'.join(parts)), {al: i for al, i in pats}


_RX, _AMAP = _pattern()


def annotate(h, cur_ch=0):
    """每個名詞在這一頁第一次出現時加上提示（程式碼、標題、連結、題目、試算表、圖內不標；一段文字最多標 3 個）。"""
    done, out, stack = set(), [], []
    for tok in re.split(r'(<[^>]+>)', h):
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
                stack.append((tag, tag in _SKIP_TAGS or bool(cls and _SKIP_CLASS.search(cls.group(1)))))
            continue
        if not tok.strip() or any(s for _, s in stack):
            out.append(tok); continue
        n = [0]

        def rep(m):
            i = _AMAP[m.group(0)]
            if i in done or n[0] >= 3:
                return m.group(0)
            done.add(i); n[0] += 1
            return f'<span class="gl" tabindex="0" role="button" data-g="{html.escape(TERMS[i]["t"])}">{m.group(0)}</span>'
        out.append(_RX.sub(rep, tok))
    return ''.join(out)


def _link(T, chapters):
    n = T['ch']
    return (f'ch{n:02d}.html', f'第 {n} 章') if n else ('index.html#glossary', '名詞小辭典')


def glossary_js():
    data = [dict(t=T['t'], en=T['en'], d=T['d'], h=_link(T, None)[0], l=_link(T, None)[1]) for T in TERMS]
    return 'window.GLOSSARY=' + json.dumps(data, ensure_ascii=False) + ';'


def glossary_section():
    rows = sorted(TERMS, key=lambda T: (T['ch'], T['t']))
    E = lambda s: html.escape(s, quote=True)
    items = ''.join(f'<div class="gl-row" id="gl-{E(T["id"])}"><dt>{E(T["t"])}<small>{E(T["en"])}</small></dt>'
                    f'<dd>{E(T["d"])} <a href="{_link(T, None)[0]}">詳見 {_link(T, None)[1]} →</a></dd></div>' for T in rows)
    return ('<input class="gl-filter" type="search" placeholder="篩選名詞，例如 CSM、準備金" aria-label="篩選名詞">'
            f'<dl class="glossary">{items}</dl>')
