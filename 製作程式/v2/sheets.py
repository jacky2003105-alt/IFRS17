"""Excel 練習的共用工具。各章的練習寫在 sh_chNN.py 的 S 字典，同一份定義產生網頁試算表與 xlsx。

定義欄位：
  title   標題            rows, cols  列數、欄數
  cells   題目給的資料（文字、數字或公式），鎖定不能改
  targets 要填的格子 → 參考公式（Excel 語法）
  fill    {'C2': 'C2:C11'}：C2 的參考公式向下（或向右）填滿到整個範圍，自動展開成 targets
  fmt     {'C2:C11': '0.0000'}  數字格式（0.00、#,##0、0.00%）
  style   {'A1:D1': 'head'}      head／label／bold
  widths  {'A': 120}             欄寬（px）
  hints   {'C2': '…'}            提示
  steps   ['…']                  操作步驟（顯示在試算表上方）
  intro   一句說明
"""
import html, importlib, re
from pathlib import Path

R = Path(__file__).resolve().parent
_ALL = {}

def col_name(c):
    s = ''; c += 1
    while c > 0:
        m = (c - 1) % 26; s = chr(65 + m) + s; c = (c - 1) // 26
    return s

def col_index(s):
    n = 0
    for ch in s: n = n * 26 + ord(ch) - 64
    return n - 1

def parse_addr(a):
    m = re.match(r'^\$?([A-Z]+)\$?(\d+)$', a)
    return (int(m.group(2)) - 1, col_index(m.group(1)))

def addr(r, c): return f'{col_name(c)}{r + 1}'

def expand(rng):
    a, _, b = rng.partition(':'); b = b or a
    (r0, c0), (r1, c1) = parse_addr(a), parse_addr(b)
    return [addr(r, c) for r in range(min(r0, r1), max(r0, r1) + 1) for c in range(min(c0, c1), max(c0, c1) + 1)]

def shift(f, dr, dc):
    if not isinstance(f, str) or not f.startswith('='): return f
    def rep(m):
        if m.group(1): return m.group(1)
        cd, col, rd, row = m.group(2), m.group(3).upper(), m.group(4), int(m.group(5))
        c, r = col_index(col), row - 1
        if not cd: c += dc
        if not rd: r += dr
        return f'{cd}{col_name(c)}{rd}{r + 1}'
    return re.sub(r'("(?:[^"]|"")*")|(\$?)([A-Za-z]{1,3})(\$?)(\d+)(?![A-Za-z0-9(])', rep, f)

def load():
    if _ALL: return _ALL
    for p in sorted(R.glob('sh_ch*.py')):
        mod = importlib.import_module(p.stem)
        for k, d in mod.S.items():
            d = dict(d); d['id'] = k
            t = dict(d.get('targets', {}))
            for src, rng in d.get('fill', {}).items():
                r0, c0 = parse_addr(src); base = t[src]
                for a in expand(rng):
                    r, c = parse_addr(a); t[a] = shift(base, r - r0, c - c0)
            d['targets'] = t
            _ALL[k] = d
    return _ALL

def web_def(k):
    d = load()[k]
    keep = {x: d.get(x) for x in ('id', 'title', 'rows', 'cols', 'cells', 'targets', 'fmt', 'style', 'widths', 'hints', 'intro', 'tol')}
    keep['xlsx'] = f'xlsx/{k}.xlsx'
    return {a: b for a, b in keep.items() if b is not None}

def html_block(k):
    d = load()[k]
    steps = ''.join(f'<li>{s}</li>' for s in d.get('steps', []))
    return (f'<div class="xl-block" id="xl-{k}"><div class="xl-head">Excel 練習　{html.escape(d["title"])}<small>（{k}）</small></div>'
            + (f'<ol class="xl-steps">{steps}</ol>' if steps else '') + f'<div class="xl" data-sheet="{k}"></div></div>')
