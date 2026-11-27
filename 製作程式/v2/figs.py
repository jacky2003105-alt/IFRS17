#!/usr/bin/env python3
"""產生 figs/*.svg。用法：python3 figs.py"""
import math
from figlib import Frame, save, nice_ticks, COL, MUTE

MK = dict(A=0.00022, B=2.7e-6, c=1.124)


def mk_mu(x): return MK['A'] + MK['B'] * MK['c'] ** x


def mk_tp(x, t):
    A, B, c = MK['A'], MK['B'], MK['c']
    return math.exp(-A * t - B * c ** x * (c ** t - 1) / math.log(c))


def pct(v): return f'{v*100:.0f}%'


def ch01():
    f = Frame(640, 330, (0, 50), (0, 1))
    f.axes(range(0, 51, 10), [0, .2, .4, .6, .8, 1], 'g', pct, '年數 t', '折現因子 vᵗ')
    ts = [t / 2 for t in range(101)]
    for i, r in enumerate([0.01, 0.025, 0.04]):
        f.path(ts, [(1 + r) ** -t for t in ts], COL[i])
        f.text(50, (1 + r) ** -50, f'{r*100:g}%', COL[i], dx=-4, dy=-6, anchor='end', bold=True)
    f.vline(30, label='第 30 年')
    f.legend([('利率 1%', COL[0], None), ('利率 2.5%', COL[1], None), ('利率 4%', COL[2], None)], x=80, y=228)
    save('ch01-df', f.svg('三種利率下的折現因子'))


def ch02():
    C, F, n = 3, 100, 10
    P = lambda y: sum(C / (1 + y) ** t for t in range(1, n + 1)) + F / (1 + y) ** n
    y0 = 0.025; p0 = P(y0)
    dmac = sum(t * C / (1 + y0) ** t for t in range(1, n + 1)) / p0 + n * F / (1 + y0) ** n / p0
    dmod = dmac / (1 + y0)
    f = Frame(640, 340, (0, 0.06), (70, 135))
    f.axes([0, .01, .02, .03, .04, .05, .06], nice_ticks(70, 135, 6), lambda v: f'{v*100:g}%', 'g', '殖利率 y', '價格')
    ys = [i / 1000 for i in range(0, 61)]
    f.path(ys, [P(y) for y in ys], COL[0], 2.6)
    f.path([0, .06], [p0 * (1 - dmod * (0 - y0)), p0 * (1 - dmod * (.06 - y0))], COL[2], 2, '6 4')
    f.dots([y0], [p0], COL[3], 4.5)
    f.text(y0, p0, f'2.5% 時價格 {p0:.2f}', COL[3], dx=8, dy=-8)
    f.legend([('實際價格', COL[0], None), ('只用存續期間的直線估計', COL[2], '6 4')], x=330, y=36)
    f.text(0.052, P(0.052), '曲線在直線上方：凸性', MUTE, anchor='end', dx=-6, dy=24)
    save('ch02-convex', f.svg('債券價格與殖利率'))


def ch03():
    # 存活機率
    f = Frame(640, 330, (0, 70), (0, 1))
    f.axes(range(0, 71, 10), [0, .2, .4, .6, .8, 1], lambda v: f'{40+v:g}', pct, '年齡', '從 40 歲活到該年齡的機率 ₜp₄₀')
    ts = [t / 2 for t in range(141)]
    f.path(ts, [mk_tp(40, t) for t in ts], COL[0], 2.6)
    for t in (20, 40, 50):
        v = mk_tp(40, t); f.dots([t], [v], COL[3]); f.text(t, v, f'{40+t} 歲 {v*100:.1f}%', COL[3], **(dict(dx=8, dy=18) if t == 20 else dict(dx=-10, dy=4, anchor='end')))
    save('ch03-survival', f.svg('存活機率曲線'))
    # 死力（對數刻度）
    f = Frame(640, 330, (20, 100), (1e-4, 1), logy=True)
    f.axes(range(20, 101, 10), [1e-4, 1e-3, 1e-2, 1e-1, 1], 'g', lambda v: f'{v:g}', '年齡 x', '死力 μₓ（對數刻度）')
    xs = list(range(20, 101))
    f.path(xs, [mk_mu(x) for x in xs], COL[1], 2.6)
    f.path(xs, [MK['B'] * MK['c'] ** x for x in xs], COL[2], 1.8, '6 4')
    f.hline(MK['A'], MUTE, '3 4', 'A＝0.00022（與年齡無關的部分）')
    f.legend([('Makeham：A＋Bcˣ', COL[1], None), ('Gompertz 部分：Bcˣ', COL[2], '6 4')], x=70, y=40)
    save('ch03-mu', f.svg('死力隨年齡上升'))
    # 一年內的死力：三種分數年齡假設
    q = 0.3
    f = Frame(640, 320, (0, 1), (0.28, 0.45))
    f.axes([0, .25, .5, .75, 1], [.3, .35, .4, .45], lambda v: f'{v:g}', 'g', '年內時點 s', 'μₓ₊ₛ（qₓ＝0.3 的高齡示意）')
    ss = [i / 50 for i in range(51)]
    f.path(ss, [q / (1 - s * q) for s in ss], COL[0], 2.6)
    f.path(ss, [-math.log(1 - q)] * len(ss), COL[1], 2.6)
    f.path(ss, [q / (1 - (1 - s) * q) for s in ss], COL[2], 2.6, '6 4')
    f.legend([('UDD：遞增', COL[0], None), ('常數死力：水平', COL[1], None), ('Balducci：遞減', COL[2], '6 4')], x=70, y=34)
    save('ch03-frac', f.svg('三種分數年齡假設下的死力'))




def ch06():
    import importlib, sys
    sys.path.insert(0, '.')
    from sh_ch04 import Q
    i = 0.02; A = 0.6756244290713801; a = 16.54315411735958; P = A / a
    Z = 0.02; bZ = P + Z / a; aZ = bZ - Z; aF = Q[0] / (1 + i); bF = (A - aF) / (a - 1)
    def run(al, be):
        V = [0.0]
        for k in range(20):
            V.append(((V[-1] + (al if k == 0 else be)) * (1 + i) - Q[k]) / (1 - Q[k]))
        return V
    f = Frame(640, 340, (0, 20), (0, 1.0))
    f.axes(range(0, 21, 5), [0, .2, .4, .6, .8, 1], 'g', lambda v: f'{v*100:.0f} 萬', '保單年度末 t', '準備金（保額 100 萬）')
    ts = list(range(21))
    for (lab, V, col, da) in [('平準純保費制', run(P, P), COL[0], None), ('Zillmer（2%）', run(aZ, bZ), COL[1], '6 4'), ('一年定期修正制 FPT', run(aF, bF), COL[2], '2 3')]:
        f.path(ts, V, col, 2.4, da)
    f.legend([('平準純保費制', COL[0], None), ('Zillmer（2%）', COL[1], '6 4'), ('一年定期修正制 FPT', COL[2], '2 3')], x=80, y=40)
    f.text(7, 0.06, '第 1 年末：4.1 萬／2.2 萬／0；越後面差距越小，滿期都等於保額', MUTE)
    save('ch06-res', f.svg('三種制度的準備金'))
    # 自然保費 vs 平準保費（20 年定期）
    v = 1 / (1 + i); nat = [v * q * 1e6 for q in Q[:20]]; lev = 1267.73
    f = Frame(640, 320, (40, 60), (0, 3200))
    f.axes(range(40, 61, 5), [0, 1000, 2000, 3000], 'g', lambda v: f'{v:,.0f}', '年齡', '每年保費（保額 100 萬）')
    for k, n in enumerate(nat):
        f.rect(40 + k + 0.12, 40 + k + 0.88, 0, n, COL[1] if n > lev else '#9cc3e6', 0.9)
    f.hline(lev, COL[3], '6 4')
    f.text(40.2, lev, '20 年平準純保費 1,267.73', COL[3], dy=-7)
    f.text(40.2, 1700, '淺色：自然保費低於平準保費，多繳的部分存起來', COL[0], size=12.5)
    f.text(59, 3050, '後幾年不夠的部分由準備金補', COL[0], anchor='end', size=12.5)
    save('ch06-natural', f.svg('自然保費與平準保費'))


def ch07():
    from sh_ch07 import CV, W, COMM
    from sh_ch04 import Q
    def bel(r=0.025, mm=0.85, lm=1.0, exp=1000, inf=0.02, G=45793.26, S=1e6, tax=0.03):
        l = 1; tot = 0
        for t in range(20):
            q = Q[t] * mm; w = W[t] * lm; v = (1 + r) ** -t
            e = l * (exp * (1 + inf) ** t + (3000 if t == 0 else 0)); inflow = l * G * (1 - COMM[t] - tax)
            out = l * q * S + l * (1 - q) * w * CV[t] + (l * (1 - q) * (1 - w) * S if t == 19 else 0)
            tot += v * (e - inflow) + v / (1 + r) * out; l *= (1 - q) * (1 - w)
        return tot
    b = bel()
    items = [('折現率 ±0.5%', bel(r=0.02) - b, bel(r=0.03) - b), ('解約率 ×1.5／×0.5', bel(lm=1.5) - b, bel(lm=0.5) - b),
             ('費用 ±10%', bel(exp=1100) - b, bel(exp=900) - b), ('死亡率 ±10%', bel(mm=0.935) - b, bel(mm=0.765) - b)]
    f = Frame(640, 300, (-26000, 31000), (0, len(items)), pad=(150, 24, 30, 48))
    for x in range(-20000, 20001, 10000):
        f.parts.append(f'<line x1="{f.X(x):.1f}" x2="{f.X(x):.1f}" y1="{f.T}" y2="{f.h-f.B}" stroke="#d7dee6"/>')
        f.parts.append(f'<text x="{f.X(x):.1f}" y="{f.h-f.B+18}" text-anchor="middle" font-size="12" fill="{MUTE}">{x:+,.0f}</text>'.replace('+0', '0'))
    for k, (lab, up, dn) in enumerate(items):
        y0 = len(items) - k - 0.8; y1 = len(items) - k - 0.2
        f.rect(0, up, y0, y1, COL[3], 0.85); f.rect(0, dn, y0, y1, COL[1], 0.85)
        f.parts.append(f'<text x="{f.L-8}" y="{f.Y((y0+y1)/2)+4:.1f}" text-anchor="end" font-size="13" fill="#1d2a36">{lab}</text>')
        for val in (up, dn):
            anc = 'start' if val > 0 else 'end'; dx = 5 if val > 0 else -5
            f.parts.append(f'<text x="{f.X(val)+dx:.1f}" y="{f.Y((y0+y1)/2)+4:.1f}" text-anchor="{anc}" font-size="11.5" fill="{MUTE}">{val:+,.0f}</text>')
    f.parts.append(f'<line x1="{f.X(0):.1f}" x2="{f.X(0):.1f}" y1="{f.T}" y2="{f.h-f.B}" stroke="#1d2a36"/>')
    f.parts.append(f'<text x="{(f.L+f.w-f.R_)/2:.0f}" y="{f.h-8}" text-anchor="middle" font-size="13" fill="#1d2a36">BEL 變動（元，保額 100 萬）　紅：利率降、解約升、費用升、死亡率升</text>')
    save('ch07-tornado', f.svg('BEL 對各假設的敏感度'))



def ch09():
    from sh_ch09 import SP
    UFR, a = 0.035, 0.1
    DF = [(1 + SP[t - 1]) ** -t for t in range(1, 21)]
    fw = [1 / DF[0] - 1] + [DF[t - 2] / DF[t - 1] - 1 for t in range(2, 21)]
    for t in range(21, 61):
        f_ = UFR + (fw[19] - UFR) * math.exp(-a * (t - 20)); fw.append(f_); DF.append(DF[-1] / (1 + f_))
    spot = [DF[t - 1] ** (-1 / t) - 1 for t in range(1, 61)]
    f = Frame(640, 330, (0, 60), (0.01, 0.038))
    f.axes(range(0, 61, 10), [0.01, 0.015, 0.02, 0.025, 0.03, 0.035], 'g', lambda v: f'{v*100:.1f}%', '年期 t', '利率')
    ts = list(range(1, 61))
    f.path(ts, spot, COL[0], 2.6); f.path(ts, fw, COL[2], 2.2, '6 4')
    f.hline(UFR, COL[3], '3 4', 'UFR 3.5%（示意）')
    f.vline(20, MUTE, '4 4', 'LLP＝20 年')
    f.text(8, 0.012, '市場可觀察段', MUTE); f.text(38, 0.012, '外插段：遠期利率收斂到 UFR', MUTE)
    f.legend([('即期利率', COL[0], None), ('一年遠期利率', COL[2], '6 4')], x=330, y=180)
    save('ch09-curve', f.svg('折現率曲線與外插'))



def ch10():
    E, SD = 84.0617, 8.8362  # 百萬元
    from statistics import NormalDist
    N = NormalDist(E, SD)
    xs = [55 + k * 0.25 for k in range(241)]
    f = Frame(640, 320, (55, 115), (0, 0.05))
    f.axes(range(55, 116, 10), [], 'g', 'g', '理賠現值（百萬元）', '')
    z75 = N.inv_cdf(0.75); tv = E + SD * NormalDist().pdf(0.6745) / 0.25
    tail = [x for x in xs if x >= z75]
    d = 'M' + f'{f.X(tail[0]):.1f},{f.Y(0):.1f} ' + ' '.join(f'L{f.X(x):.1f},{f.Y(N.pdf(x)):.1f}' for x in tail) + f' L{f.X(tail[-1]):.1f},{f.Y(0):.1f} Z'
    f.parts.append(f'<path d="{d}" fill="#b4232c" fill-opacity="0.12"/>')
    f.path(xs, [N.pdf(x) for x in xs], COL[0], 2.6)
    f.vline(E, COL[1], '5 4'); f.text(E, 0.0475, f'BEL＝期望值 {E:.2f}', COL[1], anchor='end', dx=-4)
    f.vline(z75, COL[3], '5 4'); f.text(z75, 0.0425, f'75% 分位數 {z75:.2f}', COL[3], dx=4)
    f.vline(tv, COL[2], '5 4'); f.text(tv, 0.034, f'超過 75% 分位數的平均 {tv:.2f}', COL[2], dx=4)
    f.text(z75 + 6, 0.006, '尾端 25%', COL[3])
    save('ch10-dist', f.svg('理賠現值分布與風險調整'))


def ch16():
    lam = 0.73
    ts = [k / 10 for k in range(1, 301)]
    slope = [(1 - math.exp(-lam * t)) / (lam * t) for t in ts]
    curv = [sl - math.exp(-lam * t) for sl, t in zip(slope, ts)]
    f = Frame(640, 320, (0, 30), (0, 1.1))
    f.axes(range(0, 31, 5), [0, .2, .4, .6, .8, 1.0], 'g', lambda v: f'{v:.1f}', '年期 τ', '因子負荷')
    f.path(ts, [1] * len(ts), COL[0], 2.4)
    f.path(ts, slope, COL[2], 2.4, '6 4')
    f.path(ts, curv, COL[3], 2.4, '2 3')
    f.vline(10, MUTE, '4 4', '台幣 LOT＝10 年')
    f.text(29, 1.0, '水準：每個年期一樣', COL[0], anchor='end', dy=-8)
    f.text(2.2, 0.66, '斜率：短端大、長端小', COL[2])
    f.text(11, 0.27, '曲率：中段最大（約 2.5 年）', COL[3])
    save('ch16-ns', f.svg('Nelson–Siegel 的三個因子'))


if __name__ == '__main__':
    ch01(); ch02(); ch03(); ch06(); ch07(); ch09(); ch10(); ch16(); print('ok')
