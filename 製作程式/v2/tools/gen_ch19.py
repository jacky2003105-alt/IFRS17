#!/usr/bin/env python3
"""由舊筆記第 29～34 節產生 src/ch19.md（題庫、英文速查、來源），並加上新題目。"""
import re
from pathlib import Path
R = Path(__file__).resolve().parents[1]
old = (R / 'old' / 'notes.md').read_text(encoding='utf-8')
new_q = (R / 'tools' / 'ch19_new.md').read_text(encoding='utf-8')

TERMS = [('可變費用法', '變動收費法'), ('可變費用', '變動收費'), ('契約服務邊際', '合約服務邊際'), ('投資成分', '投資組成部分'),
         ('剩餘保險責任', '剩餘保障負債'), ('一般衡量模式', '一般衡量模型'), ('虧損合約', '虧損性合約'), ('虧損性性', '虧損性')]

def fix(t):
    for a, b in TERMS:
        t = t.replace(a, b)
    return t

def section(n):
    m = re.search(rf'^## {n}｜.*?$(.*?)(?=^## \d\d｜)', old, re.S | re.M)
    return m.group(1)

def qa(body, label, skip=()):
    out = []
    for blk in re.findall(r'^Q｜(.*?)\n中｜(.*?)\n英｜(.*?)(?=\n\n|\Z)', body, re.S | re.M):
        q, zh, en = (s.strip() for s in blk)
        if any(k in q for k in skip):
            continue
        out.append(f':::q {label}\n{fix(q)}\n>>>\n**中文**　{fix(zh)}\n\n**English**　{en}\n:::\n')
    return '\n'.join(out)

RA_FIX = ''':::q 計算
風險調整怎麼算？請舉一個簡單的例子。
>>>
**中文**　RA 是承擔非財務風險要求的補償，準則不指定方法。信賴水準法取理賠現值分布的某個分位數減期望值，常態近似下等於 $z_\\alpha\\times$ 標準差；TVaR 法取超過分位數的平均減期望值；資本成本法把未來每年所需資本乘上資本成本率再折現。例如一萬張三年期定期壽險，理賠現值標準差約 883.6 萬，75% 信賴水準的 RA 約 $0.6745\\times883.6=596$ 萬，占 BEL 約 7.1%（第 10 章）。不論用哪一種方法，都要揭露相當的信賴水準。

**English**　The risk adjustment is the compensation the company requires for bearing non-financial risk, and the standard does not prescribe a method. With the confidence level method you take a percentile of the claims distribution minus its mean, which under a normal approximation is z times the standard deviation. TVaR takes the average beyond that percentile minus the mean. The cost of capital method projects the capital needed each year, multiplies by a cost of capital rate and discounts it. For ten thousand three-year term policies with a standard deviation of about 8.84 million, a 75 per cent confidence level gives about 0.6745 times 8.84 million, roughly 5.96 million, or 7.1 per cent of the BEL. Whatever the method, the company must disclose the equivalent confidence level.
:::
'''

# 時事題的數字更新（舊筆記寫於 2026 上半年）
PERF_Q = """:::q 時事
2026 年接軌後，台灣壽險業的表現如何？你怎麼解讀？
>>>
**中文**　表面上非常好。依金管會統計，前三季壽險業稅前淨利 3,523 億元，保險業合計 3,977 億元，都是同期新高；20 家壽險全數獲利。上半年六大壽險的 CSM 餘額合計突破 2 兆 829 億元，10 月底壽險淨值 4 兆 4,551 億元，創歷史新高。但要看結構：前十月保險服務結果 1,763 億元，財務結果 2,483 億元，獲利主力仍然是投資；10 月單月稅前虧損 112 億元，前十月匯兌淨損 2,508 億元，靠外價金吸收。去年同期是 IFRS 4 的數字，年增率不能直接比。我的解讀是，首年平穩過關，但股市好的時候看不出誰的體質差，真正的考驗在市場回檔或新台幣急升的時候，以及未來 15 年能不能逐年把過渡措施打折的資本補上。

**English**　On the surface it looks very strong. According to the FSC, life insurers made pre-tax profit of about 352 billion NT dollars in the first three quarters, and the whole insurance industry about 398 billion, both records for that period. All twenty life insurers were profitable. The six largest had a combined CSM of over two trillion at mid-year, and industry equity reached a record of about 4.46 trillion at the end of October. But you need to look at the mix. For the first ten months the insurance service result was about 176 billion and the finance result about 248 billion, so investment is still the main driver. October alone was a pre-tax loss of about 11 billion, and net foreign exchange losses for the ten months were about 251 billion, absorbed by the FX reserves. Last year's figures were under IFRS 4, so the growth rates are not directly comparable. My reading is that the first year went smoothly, but in a strong market you cannot tell which companies are weak. The real test comes when markets turn or the NT dollar rises sharply, and whether companies can build back the capital that the transition measures are currently discounting.
:::
"""

def update_perf(t):
    t2 = re.sub(r':::q 時事\n2026 年上半年台灣壽險業的表現如何？.*?\n:::\n', lambda m: PERF_Q, t, count=1, flags=re.S)
    assert t2 != t, '找不到上半年表現題'
    return t2

def tip(body):
    return [fix(m.strip()) for m in re.findall(r'^面試｜(.*?)$', body, re.M)]

s29, s30, s31, s32, s33, s34 = (section(n) for n in (29, 30, 31, 32, 33, 34))
glossary = s33.split('### 可以直接套用的句型')
gl_table = fix(glossary[0].split('### 核心詞彙')[1].strip())
phrases = fix(glossary[1].split('面試｜')[0].strip())
src = s34.split('陷阱｜')[0].strip()

parts = ['面試準備的最後一站。題目分成六類：IFRS 17 觀念、技術與計算、精算與模型（對應本講義第 1～7 章與 Excel 練習）、時事與判斷、行為與動機，最後是英文詞彙與句型。每題都有中文與英文擬答，可以單題或全部隱藏解答自我測驗。英文擬答刻意用短句與常見單字，目標是現場講得出來。',
         '## 19.1 觀念題', qa(s29, '觀念'),
         '即：觀念題要先講結構，再講地位與互動，最後用一句話收尾。',
         '## 19.2 技術與計算題', '這一類題目通常會給紙筆或白板。重點是講清楚每一步在做什麼。',
         qa(s30, '計算', skip=('風險調整怎麼算',)), RA_FIX,
         '即：計算題的關鍵是說出每一步的會計意義，而不只是數字。',
         '## 19.3 精算與模型題', new_q.strip(),
         '即：精算題要把公式、Excel 作法與 IFRS 17 的用途連起來講。',
         '## 19.4 時事與判斷題', '時事題的數字截至 2026 年 11 月；面試前請更新最新資料，並說明數字的期間。', update_perf(qa(s31, '時事')),
         '即：時事題先講好消息，再講保留，最後提出自己的判斷。',
         '## 19.5 行為與動機題', '這一類要換成你自己的經歷，下面是結構示範。', qa(s32, '動機'),
         ':::key 行為題的通則\n具體勝過抽象。準備一個「做錯過、後來怎麼修正」的例子，幾乎每場面試都會問到。\n:::',
         '即：行為題用具體的經驗與數字回答。',
         '## 19.6 英文速查', '### 核心詞彙', gl_table, '''### 精算與模型詞彙

| 中文 | English |
|---|---|
| 精算現值 | actuarial present value (APV) |
| 等價原則 | equivalence principle |
| 責任準備金 | policy reserve |
| 危險保額 | net amount at risk |
| 一年定期修正制 | full preliminary term (FPT) |
| 保單價值準備金 | policy value reserve |
| 解約金 | cash surrender value |
| 已發生未報案 | incurred but not reported (IBNR) |
| 鏈梯法 | chain ladder method |
| 終極遠期利率 | ultimate forward rate (UFR) |
| 最後流動性點 | last liquid point (LLP) |
| 流動性貼水 | illiquidity premium |
| 選擇權與保證的時間價值 | time value of options and guarantees (TVOG) |
| 資本成本法 | cost of capital approach |
| 信賴水準 | confidence level |
| 現時估計 | current estimate |
| 現時估計邊際 | margin over current estimate (MOCE) |
| 非違約利差風險 | non-default spread risk (NDSR) |
| 免疫 | immunisation |
| 避險成本 | hedging cost |
| 拋補利率平價 | covered interest parity |''', '### 可以直接套用的句型', phrases,
         '即：一個想法一句話，短句勝過長句。',
         '## 19.7 來源清單', '本講義的數字與法規依據。課堂教材為上課講義，其餘為公開資料。', src,
         '''### 本版新增的來源

- 《保險業各種準備金提存辦法》（2025/4/25 修正，2026/1/1 施行），全國法規資料庫——第 4、5、20、22、25、33 條（第 6、12 章）
- 《保險業資本適足性管理辦法》修正條文，行政院公報第 31 卷第 243 期（2025/12/24，金管保財字第 11404948751 號）——第 2～9 條（第 16 章）
- [《保險業自有資本與風險資本之計算方法說明及相關報表》，行政院公報（2026 年 9 月刊登）](https://gazette.nat.gov.tw/EG_FileManager/eguploadpub/eg032167/ch04/type2/gov36/num6/images/BB.pdf)——資本組成上限、相關係數矩陣、各項壓力係數、利率與 NDSR 加壓方法、作業風險、稅務影響（第 16 章）
- 財團法人台北外匯市場發展基金會專題研究：〈壽險業的經營挑戰分析～清償能力制度變革對我國壽險業發展之影響〉（2024/5/20）——ICS 2.0 的 MAV、MOCE、折現曲線參數（第 16 章）
- 中央社：〈新台幣強升 壽險業首當其衝〉（2025/5/31）；〈外價金新制 4 桶金〉（2026/2/12）——第 17 章
- 經濟日報：外價金餘額與各家水位（2026/4/9）——第 17 章
- [工商時報：〈保險業前 3 季大賺 3977 億元 創同期新高〉（2026/10/28）](https://www.ctee.com.tw/news/20261028700505-430301)——第 18 章
- [太報：〈保險業前三季賺 3977 億 壽險業外價金 4 桶金約 1.1 兆〉（2026/10/27）](https://www.taisounds.com/news/content/79/296391)——第 17、18 章
- [經濟日報：〈壽險淨值連四月站穩 4 兆元〉（2026/11/17）](https://money.udn.com/money/story/5613/9882622)——第 18 章
- [經濟日報：〈壽險保費大爆發！2026 年新契約保費估上看 1.6 兆元〉（2026/10/26）](https://money.udn.com/money/story/5613/9836940)——第 18 章
- [工商時報：〈抗新台幣匯率波動 壽險外價金累計逾 1.1 兆元〉（2026/11/27）](https://www.ctee.com.tw/news/20261127700137-439901)——第 17、18 章
- 政治大學精算數學授課摘要第 1～7 章（2025），張士傑教授——第 3～6 章的符號與修正制、選擇終極表例題
- 金管會：臺灣壽險業第六回經驗生命表（2021 年起適用）；內政部 110 年簡易生命表——第 3 章''',
         ':::sum\n- 觀念題：結構 → 地位 → 互動，一句話收尾。\n- 計算題：每一步說出會計意義；RA 要能講三種方法與揭露。\n- 精算題：公式、Excel 作法、IFRS 17 用途三者連起來。\n- 時事題：說明數字期間，先講好消息再講保留。\n- 英文：短句、結構化（First, Second, Third）。\n:::']
(R / 'src' / 'ch19.md').write_text('\n\n'.join(parts) + '\n', encoding='utf-8')
print('ok', sum(1 for _ in re.finditer(r'^:::q ', '\n\n'.join(parts), re.M)))
