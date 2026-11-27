"""手寫 SVG 圖表：線圖、長條圖、時間軸。顏色用講義的色票，字型繼承頁面。
用法：from figlib import line, bars, save
"""
import math
from pathlib import Path
from html import escape as E

R = Path(__file__).resolve().parent
COL = ['#176b63', '#2b6cb0', '#9a6b1f', '#b4232c', '#5b6b7a', '#1f7a4a', '#7c3aed']
INK, MUTE, LINE = '#1d2a36', '#5b6b7a', '#d7dee6'


def nice_ticks(lo, hi, n=5):
    span = hi - lo
    step = 10 ** math.floor(math.log10(span / n))
    for m in (1, 2, 2.5, 5, 10):
        if span / (step * m) <= n: step *= m; break
    t = math.ceil(lo / step) * step; out = []
    while t <= hi + 1e-12: out.append(round(t, 10)); t += step
    return out


def _fmt(v, f):
    if callable(f): return f(v)
    return format(v, f)


class Frame:
    def __init__(self, w, h, xr, yr, logy=False, pad=(56, 18, 24, 48)):
        self.w, self.h, self.xr, self.yr, self.logy = w, h, xr, yr, logy
        self.L, self.R_, self.T, self.B = pad
        self.parts = []

    def X(self, x): return self.L + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * (self.w - self.L - self.R_)

    def Y(self, y):
        lo, hi = self.yr
        if self.logy: y, lo, hi = math.log10(y), math.log10(lo), math.log10(hi)
        return self.h - self.B - (y - lo) / (hi - lo) * (self.h - self.T - self.B)

    def axes(self, xt, yt, xf='g', yf='g', xlabel='', ylabel=''):
        p = self.parts
        for y in yt:
            p.append(f'<line x1="{self.L}" x2="{self.w-self.R_}" y1="{self.Y(y):.1f}" y2="{self.Y(y):.1f}" stroke="{LINE}" stroke-width="1"/>')
            p.append(f'<text x="{self.L-6}" y="{self.Y(y)+4:.1f}" text-anchor="end" font-size="12" fill="{MUTE}">{E(_fmt(y, yf))}</text>')
        for x in xt:
            p.append(f'<line x1="{self.X(x):.1f}" x2="{self.X(x):.1f}" y1="{self.h-self.B}" y2="{self.h-self.B+4}" stroke="{MUTE}"/>')
            p.append(f'<text x="{self.X(x):.1f}" y="{self.h-self.B+18}" text-anchor="middle" font-size="12" fill="{MUTE}">{E(_fmt(x, xf))}</text>')
        p.append(f'<line x1="{self.L}" x2="{self.w-self.R_}" y1="{self.h-self.B}" y2="{self.h-self.B}" stroke="{MUTE}"/>')
        if xlabel: p.append(f'<text x="{(self.L+self.w-self.R_)/2:.0f}" y="{self.h-8}" text-anchor="middle" font-size="13" fill="{INK}">{E(xlabel)}</text>')
        if ylabel: p.append(f'<text x="{self.L}" y="{self.T-8}" text-anchor="start" font-size="13" fill="{INK}">{E(ylabel)}</text>')

    def path(self, xs, ys, color, width=2.2, dash=None):
        d = ' '.join(('M' if i == 0 else 'L') + f'{self.X(x):.1f},{self.Y(y):.1f}' for i, (x, y) in enumerate(zip(xs, ys)))
        da = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"{da} clip-path="url(#CLIPID)"/>')

    def dots(self, xs, ys, color, r=3.2):
        for x, y in zip(xs, ys):
            self.parts.append(f'<circle cx="{self.X(x):.1f}" cy="{self.Y(y):.1f}" r="{r}" fill="{color}"/>')

    def text(self, x, y, s, color=INK, anchor='start', size=12.5, dx=0, dy=0, bold=False):
        b = ' font-weight="700"' if bold else ''
        self.parts.append(f'<text x="{self.X(x)+dx:.1f}" y="{self.Y(y)+dy:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{color}"{b}>{E(s)}</text>')

    def vline(self, x, color=MUTE, dash='4 4', label=None):
        self.parts.append(f'<line x1="{self.X(x):.1f}" x2="{self.X(x):.1f}" y1="{self.T}" y2="{self.h-self.B}" stroke="{color}" stroke-dasharray="{dash}"/>')
        if label: self.parts.append(f'<text x="{self.X(x)+4:.1f}" y="{self.T+12}" font-size="12" fill="{color}">{E(label)}</text>')

    def hline(self, y, color=MUTE, dash='4 4', label=None):
        self.parts.append(f'<line x1="{self.L}" x2="{self.w-self.R_}" y1="{self.Y(y):.1f}" y2="{self.Y(y):.1f}" stroke="{color}" stroke-dasharray="{dash}"/>')
        if label: self.parts.append(f'<text x="{self.w-self.R_-4}" y="{self.Y(y)-5:.1f}" text-anchor="end" font-size="12" fill="{color}">{E(label)}</text>')

    def rect(self, x0, x1, y0, y1, color, op=0.85):
        X0, X1 = sorted((self.X(x0), self.X(x1))); Y0, Y1 = sorted((self.Y(y0), self.Y(y1)))
        self.parts.append(f'<rect x="{X0:.1f}" y="{Y0:.1f}" width="{X1-X0:.1f}" height="{Y1-Y0:.1f}" fill="{color}" fill-opacity="{op}"/>')

    def legend(self, items, x=None, y=None):
        x = self.L + 10 if x is None else x; y = self.T + 6 if y is None else y
        for i, (lab, col, dash) in enumerate(items):
            yy = y + i * 18
            da = f' stroke-dasharray="{dash}"' if dash else ''
            self.parts.append(f'<line x1="{x}" x2="{x+22}" y1="{yy}" y2="{yy}" stroke="{col}" stroke-width="2.4"{da}/>')
            self.parts.append(f'<text x="{x+28}" y="{yy+4}" font-size="12.5" fill="{INK}">{E(lab)}</text>')

    def svg(self, title):
        import hashlib
        cid = 'c' + hashlib.md5(title.encode()).hexdigest()[:8]
        clip = f'<defs><clipPath id="{cid}"><rect x="{self.L}" y="{self.T-2}" width="{self.w-self.L-self.R_}" height="{self.h-self.T-self.B+4}"/></clipPath></defs>'
        self.parts = [clip] + [p.replace('CLIPID', cid) for p in self.parts]
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{E(title)}" '
                f'style="font-family:inherit;max-width:{self.w}px;width:100%">' + ''.join(self.parts) + '</svg>')


def save(name, svg):
    (R / 'figs').mkdir(exist_ok=True)
    (R / 'figs' / f'{name}.svg').write_text(svg, encoding='utf-8')
