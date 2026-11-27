# -*- coding: utf-8 -*-
"""縮寫小辭典（2026/11/14 使用者要求：看的過程中不能出現看不懂、要另外查的地方）。

財報分析與貨幣銀行學的筆記裡有大量英文縮寫（WACC、EBITDA、NII、FDIC……），有些只在第一次出現時解釋過。
這支程式在頁面上把每一頁第一次出現的縮寫加上虛線，滑過或點一下就跳出全名與一句白話說明；不改原本的版面寬度。
用法：組版最後呼叫 abbrev.inject(html 路徑, 'fsa' 或 'mb')；可重複執行。
"""
import re, json
from pathlib import Path

COMMON = {
    'ROE': ('Return on Equity', '股東權益報酬率＝淨利 ÷ 股東權益，股東每投入 1 元一年賺多少。'),
    'ROA': ('Return on Assets', '資產報酬率＝淨利 ÷ 總資產，衡量資產整體的獲利能力。'),
    'GDP': ('Gross Domestic Product', '國內生產毛額，一個國家一年內生產的最終商品與服務總值，用來衡量經濟規模。'),
    'CPI': ('Consumer Price Index', '消費者物價指數，衡量一籃子消費品價格的變化；它的年增率就是通膨率。'),
    'IPO': ('Initial Public Offering', '首次公開發行：公司第一次把股票賣給一般投資人並上市。'),
    'ETF': ('Exchange-Traded Fund', '指數股票型基金，在交易所像股票一樣買賣，通常追蹤某個指數。'),
    'CAPM': ('Capital Asset Pricing Model', '資本資產定價模型：要求報酬＝無風險利率＋beta × 市場風險溢酬。'),
    'NPV': ('Net Present Value', '淨現值：未來現金流的現值減掉期初投入，大於 0 代表值得投資。'),
    'S&P': ('Standard & Poor’s', '標準普爾，美國主要的信用評等機構與指數編製公司（例如 S&P 500 指數）。'),
    'AAA': ('信用評等最高等級', '違約風險最低。評等由高到低大致是 AAA、AA、A、BBB（以上為投資等級）、BB、B、CCC……'),
    'AA': ('信用評等第二等級', '違約風險很低，僅次於 AAA。'),
    'BBB': ('信用評等的最低投資等級', 'BBB 以上叫投資等級，以下（BB、B……）叫高收益債或垃圾債，違約利差明顯變大。'),
    'BB': ('信用評等的投機等級', '低於 BBB，屬於高收益（垃圾）債，違約風險較高。'),
    'GAAP': ('Generally Accepted Accounting Principles', '一般公認會計原則，美國的會計準則。'),
    'IFRS': ('International Financial Reporting Standards', '國際財務報導準則，台灣與多數國家採用的會計準則。'),
    'IMF': ('International Monetary Fund', '國際貨幣基金，提供各國經濟資料與危機時的貸款。'),
    'FOMC': ('Federal Open Market Committee', '聯邦公開市場委員會，美國聯準會決定政策利率的會議。'),
    'SEC': ('Securities and Exchange Commission', '美國證券交易委員會，監管證券市場與上市公司揭露。'),
    'CFO': ('Chief Financial Officer', '財務長，負責公司財務規劃、資金與財報。'),
    'CEO': ('Chief Executive Officer', '執行長，公司最高經營者。'),
    'R&D': ('Research and Development', '研究與發展支出。會計上當費用，但本質上是為未來投資，估值時常把它資本化。'),
}

FSA = {
    'DCF': ('Discounted Cash Flow', '現金流折現法：把預期的未來現金流以適當的折現率折回今天加總，得到內在價值。'),
    'WACC': ('Weighted Average Cost of Capital', '加權平均資金成本：股權成本與稅後負債成本依市值加權，是 FCFF 的折現率。'),
    'FCFF': ('Free Cash Flow to the Firm', '公司自由現金流：EBIT(1−t)＋折舊−資本支出−營運資金增加，屬於股東與債權人全體。'),
    'FCFE': ('Free Cash Flow to Equity', '股東自由現金流：FCFF 再減掉稅後利息、加上淨借款，只屬於股東，用股權成本折現。'),
    'FCF': ('Free Cash Flow', '自由現金流，依上下文指 FCFF 或 FCFE。'),
    'ERP': ('Equity Risk Premium', '股權風險溢酬：投資股市比無風險資產多要求的報酬，常見 4%～6%。'),
    'CRP': ('Country Risk Premium', '國家風險溢酬：在風險較高的國家營運，股權成本要多加的溢酬。'),
    'EV': ('Enterprise Value', '企業價值：股權市值＋負債−現金，代表整個營業資產的價值。'),
    'EBITDA': ('Earnings Before Interest, Taxes, Depreciation and Amortization', '稅前息前折舊攤銷前盈餘，常用來近似營業現金流，配 EV 做倍數。'),
    'EBIT': ('Earnings Before Interest and Taxes', '稅前息前盈餘（營業利益），FCFF 的起點。'),
    'EBT': ('Earnings Before Taxes', '稅前盈餘＝EBIT−利息費用。'),
    'EPS': ('Earnings Per Share', '每股盈餘＝淨利 ÷ 流通股數。'),
    'DPS': ('Dividends Per Share', '每股股利。'),
    'NI': ('Net Income', '淨利（稅後淨利）。'),
    'PE': ('Price-Earnings Ratio', '本益比＝股價 ÷ 每股盈餘。'),
    'P/E': ('Price-Earnings Ratio', '本益比＝股價 ÷ 每股盈餘，投資人願意為每 1 元盈餘付多少錢。'),
    'PEG': ('PE-to-Growth Ratio', '本益比 ÷ 預期成長率（以百分比的數字），用來比較不同成長公司的本益比。'),
    'PBV': ('Price-to-Book Value Ratio', '股價淨值比＝股價 ÷ 每股帳面權益，和 ROE 關係最密切。'),
    'P/BV': ('Price-to-Book Value Ratio', '股價淨值比＝股價 ÷ 每股帳面權益。'),
    'P/B': ('Price-to-Book Ratio', '股價淨值比＝股價 ÷ 每股帳面權益。'),
    'P/S': ('Price-to-Sales Ratio', '股價營收比＝市值 ÷ 營收，獲利為負的公司常用。'),
    'EV/IC': ('EV to Invested Capital', '企業價值 ÷ 投入資本，和 ROIC 對應的倍數。'),
    'ROC': ('Return on Capital', '資本報酬率＝稅後營業利益 ÷ 投入資本（帳面負債＋權益−現金）。'),
    'ROIC': ('Return on Invested Capital', '投入資本報酬率，和 ROC 同義；大於 WACC 時成長才會創造價值。'),
    'TV': ('Terminal Value', '終值：預測期最後一年之後所有現金流在那一年的價值，常用成長永續年金估算。'),
    'NWC': ('Net Working Capital', '（非現金）營運資金＝存貨＋應收帳款−應付帳款等，增加時代表錢被卡在營運中。'),
    'WC': ('Working Capital', '營運資金。'),
    'COGS': ('Cost of Goods Sold', '銷貨成本。'),
    'SG&A': ('Selling, General and Administrative Expenses', '銷售及管理費用。'),
    'D&A': ('Depreciation and Amortization', '折舊與攤銷，非現金費用，計算現金流時要加回。'),
    'PP&E': ('Property, Plant and Equipment', '不動產、廠房及設備（固定資產）。'),
    'AR': ('Accounts Receivable', '應收帳款：已認列收入但尚未收到的錢。'),
    'AP': ('Accounts Payable', '應付帳款：已取得貨物但尚未付款的錢。'),
    'NOL': ('Net Operating Loss', '營業虧損扣抵：過去的虧損可以抵減未來的應稅所得，讓未來幾年少繳稅。'),
    'ROU': ('Right-of-Use Asset', '使用權資產：租賃資本化後列在資產負債表上的資產。'),
    'RSU': ('Restricted Stock Unit', '限制型股票單位：員工在條件達成後可取得的股票，屬於股權報酬。'),
    'TTM': ('Trailing Twelve Months', '最近十二個月，把最近四季加總，比上一個完整年度更即時。'),
    'LTM': ('Last Twelve Months', '最近十二個月，同 TTM。'),
    'CAPE': ('Cyclically Adjusted PE', '景氣循環調整本益比（席勒本益比）：用過去十年平均實質盈餘計算的本益比。'),
    'VIX': ('CBOE Volatility Index', '芝加哥選擇權交易所波動率指數，由 S&P 500 選擇權推算的預期波動，俗稱恐慌指數。'),
    'VSTOXX': ('EURO STOXX 50 Volatility Index', '歐洲版的 VIX，衡量歐洲股市的預期波動。'),
    'IRR': ('Internal Rate of Return', '內部報酬率：使淨現值等於 0 的折現率。'),
    'D/E': ('Debt-to-Equity Ratio', '負債權益比，用來調整槓桿 beta：βL = βU[1 + (1−t)D/E]。'),
    'CDS': ('Credit Default Swap', '信用違約交換：為債務違約買保險的契約，價差可用來衡量國家或公司的違約風險。'),
    'SPV': ('Special Purpose Vehicle', '特殊目的機構：為特定交易成立的公司，常用來把資產或負債移出主體的資產負債表。'),
    'TAM': ('Total Addressable Market', '總潛在市場：產品理論上可以服務的整體市場規模，估營收上限時使用。'),
    'SAM': ('Serviceable Available Market', '可服務市場：在總潛在市場中，公司產品實際能觸及的部分。'),
    'S-1': ('Form S-1', '美國公司申請 IPO 時向 SEC 提交的註冊文件，揭露財務與風險。'),
    'SOTP': ('Sum of the Parts', '分部加總估值：把各事業分別估值再加總。'),
    'APT': ('Arbitrage Pricing Theory', '套利定價理論：用多個總體經濟因子解釋報酬的風險模型，是 CAPM 的延伸。'),
    'OECD': ('Organisation for Economic Co-operation and Development', '經濟合作暨發展組織，主要已開發國家組成，提供國際比較資料。'),
    'IIF': ('Institute of International Finance', '國際金融協會，全球金融機構組成的產業組織，常發布債務統計。'),
    'FSB': ('Financial Stability Board', '金融穩定委員會，協調各國金融監理。'),
    'LTCM': ('Long-Term Capital Management', '長期資本管理公司，1998 年因高槓桿交易虧損而倒閉的避險基金。'),
    'TPU': ('Tensor Processing Unit', 'Google 開發的 AI 運算晶片。'),
}

MB = {
    'M1': ('貨幣總計數 M1', '最狹義的貨幣：通貨＋活期存款等可以直接支付的資產。'),
    'M2': ('貨幣總計數 M2', 'M1 再加上儲蓄存款、定期存款等流動性稍低的資產。'),
    'M1A': ('台灣的 M1A', '通貨淨額＋支票存款＋活期存款。'),
    'M1B': ('台灣的 M1B', 'M1A＋活期儲蓄存款，常用來觀察股市資金動能。'),
    'YTM': ('Yield to Maturity', '到期殖利率：使債券所有現金流的現值等於市價的折現率。'),
    'MBS': ('Mortgage-Backed Securities', '房貸擔保證券：把很多房貸包在一起發行的證券，2008 年金融危機的核心。'),
    'TIPS': ('Treasury Inflation-Protected Securities', '美國抗通膨公債，本金隨 CPI 調整，殖利率接近實質利率。'),
    'SVB': ('Silicon Valley Bank', '矽谷銀行，2023 年因利率風險與存款擠兌倒閉。'),
    'RSA': ('Rate-Sensitive Assets', '利率敏感性資產：一段期間內會到期或重新訂價的資產。'),
    'RSL': ('Rate-Sensitive Liabilities', '利率敏感性負債：一段期間內會到期或重新訂價的負債。缺口＝RSA − RSL。'),
    'NII': ('Net Interest Income', '淨利息收入＝利息收入 − 利息支出，銀行最主要的收入。'),
    'NIF': ('Note Issuance Facility', '票券發行融資：銀行承諾在企業發行短期票券賣不出去時提供資金。'),
    'RUF': ('Revolving Underwriting Facility', '循環包銷融資：與 NIF 類似，銀行承諾承購企業循環發行的票券。'),
    'NCD': ('Negotiable Certificate of Deposit', '可轉讓定期存單：可以在市場上轉賣的大額定期存單。'),
    'CD': ('Certificate of Deposit', '定期存單。'),
    'RP': ('Repurchase Agreement', '附買回協議：賣出證券並約定日後買回，本質上是以證券為擔保的短期借款。'),
    'FDIC': ('Federal Deposit Insurance Corporation', '美國聯邦存款保險公司，保障存款人在銀行倒閉時的存款。'),
    'CDIC': ('Central Deposit Insurance Corporation', '台灣的中央存款保險公司。'),
    'JCIC': ('Joint Credit Information Center', '財團法人金融聯合徵信中心（聯徵中心），彙集個人與企業的信用紀錄。'),
    'TEJ': ('Taiwan Economic Journal', '台灣經濟新報資料庫，常用的台灣財務與市場資料來源。'),
    'ALCO': ('Asset-Liability Committee', '資產負債管理委員會：銀行內部管理利率與流動性風險的單位。'),
    'CAR': ('Capital Adequacy Ratio', '資本適足率＝自有資本 ÷ 風險性資產，衡量銀行承受損失的能力。'),
    'CBDC': ('Central Bank Digital Currency', '央行數位貨幣：由中央銀行發行的數位形式法定貨幣。'),
    'FHLB': ('Federal Home Loan Banks', '美國聯邦住宅貸款銀行，提供會員銀行以房貸為擔保的融資。'),
    'ECB': ('European Central Bank', '歐洲中央銀行，負責歐元區的貨幣政策。'),
    'QE': ('Quantitative Easing', '量化寬鬆：央行大量購買債券，增加貨幣供給、壓低長期利率。'),
    'P2P': ('Peer-to-Peer Lending', '個人對個人借貸平台：借款人與出借人直接在網路平台撮合，不經過銀行。'),
    'BAA': ('穆迪信用評等 Baa', '相當於標準普爾的 BBB，是最低的投資等級；Baa 公司債與公債的利差常用來衡量風險溢酬。'),
    'CFA': ('Chartered Financial Analyst', '特許金融分析師，國際投資專業證照。'),
}

FSA_ZH = {
    '殖利率': ('yield', '債券的到期殖利率：使未來票息與本金的現值等於債券價格的折現率；估值時常拿長期公債殖利率當無風險利率。'),
    '新興市場': ('emerging markets', '經濟與金融市場還在發展中的國家（例如巴西、印度）；股權成本通常要再加國家風險溢酬。'),
    '成熟市場': ('mature markets', '經濟與金融市場發展成熟的國家（例如美國、德國）；它的股權風險溢酬是其他國家加溢酬的基準。'),
    '使用權資產': ('right-of-use asset', '租賃資本化後，承租人把「使用租賃標的的權利」列為資產，同時列一筆租賃負債。'),
    '公允價值': ('fair value', '在正常交易下，市場參與者願意買賣該資產或負債的價格；會計上用來重新衡量部分資產。'),
    '周轉率': ('turnover ratio', '營收 ÷ 某項資產（例如總資產、存貨）；衡量每一元資產帶來多少營收。'),
    '會計準則': ('accounting standards', '規定公司怎麼認列與表達財務資訊的規則，例如 IFRS、US GAAP。'),
    '相關係數': ('correlation coefficient', '介於 −1 到 1，衡量兩個變數同向變動的程度；越接近 ±1 關係越強。'),
    '票面利率': ('coupon rate', '債券每年付息 ÷ 面額；和殖利率不同，殖利率會隨市價變動。'),
    '流動負債': ('current liabilities', '一年內要償還的負債，例如應付帳款、短期借款。'),
    '固定資產': ('fixed assets', '長期使用的有形資產（廠房、設備），即 PP&E；每年提列折舊。'),
    '既有資產': ('assets in place', '公司已經投資、正在產生現金流的資產；價值＝既有資產＋未來成長。'),
    '超額報酬': ('excess return', '實際或預期報酬超過要求報酬（資金成本）的部分；成長只有在有超額報酬時才創造價值。'),
    '虛擬變數': ('dummy variable', '只取 0 或 1 的變數，用來在迴歸裡表示「是不是某一類」，例如新興市場填 1、其他填 0。'),
    '兩階段成長模型': ('two-stage growth model', '先有一段高成長期，之後進入永續穩定成長；價值＝高成長期現金流現值＋終值現值。'),
    '銷售資本比': ('sales-to-capital ratio', '營收變動 ÷ 再投資；每投入一元資本能多帶來多少營收，用來從營收成長反推需要的再投資。'),
    '閒置資產': ('idle assets', '沒有用在營運、沒有產生營業現金流的資產（例如閒置土地）；不在 DCF 的營運資產價值裡，要另外加。'),
    '會計報酬率': ('accounting return', '用盈餘除以帳面投入資本算出的報酬率，例如 ROE、ROC。'),
    '股權再投資率': ('equity reinvestment rate', '（淨資本支出＋營運資金增加−淨借款）÷ 淨利；淨利中有多少被股東拿去再投資。'),
    '公司違約利差': ('company default spread', '公司依信用評等（或合成評等）要比無風險利率多付的利率。'),
    '國家違約利差': ('country default spread', '政府債券依國家評等或 CDS 要比無風險利率多付的利率；常用來推估國家風險溢酬。'),
    '隱含股權風險溢酬': ('implied ERP', '從目前的指數水準與預期現金流反推出來的股權風險溢酬，反映市場當下的定價。'),
    '歷史股權風險溢酬': ('historical ERP', '過去很長一段期間股票報酬減無風險利率的平均；結果受期間與平均方法影響很大。'),
    '市占率': ('market share', '公司營收占整個市場營收的比例。'),
    '固定成本': ('fixed costs', '不隨產量變動的成本（租金、薪資）；固定成本比重越高，營運槓桿越大。'),
    '可比公司': ('comparable firms', '和被估公司現金流、成長、風險相近的公司，倍數法拿它們的倍數來比；不一定要同產業。'),
    '生命週期': ('corporate life cycle', '公司從新創、高成長、成熟到衰退的階段；不同階段的價值來源與估值難點不同。'),
    '少數股權': ('minority interest／非控制權益', '合併子公司裡不屬於母公司的那部分股權；算母公司股權價值時要扣掉。'),
    '減損': ('impairment', '資產（例如商譽）的帳面價值高於可回收金額時，一次認列的損失；不是現金流出。'),
    '股權橋': ('equity bridge', '從營運資產價值走到股權價值：＋現金與非營運資產 − 負債 − 少數股權 − 員工選擇權等。'),
    '判定係數': ('R²', '迴歸能解釋被解釋變數變異的比例，介於 0 到 1，越高代表配適越好。'),
    '期限溢酬': ('term premium', '借得越久、投資人要求的額外報酬；長天期利率通常比短天期高的原因之一。'),
    '均值回歸': ('mean reversion', '數值長期會往平均拉回，例如異常高的利潤率或成長率會慢慢回到產業水準。'),
    '控制權溢價': ('control premium', '買下足以控制公司的股權時多付的價格，反映換掉經營方式可增加的價值。'),
    '重置成本': ('replacement cost', '今天重新買或重建同樣資產要花的錢。'),
}
MB_ZH = {
    '均衡利率': ('equilibrium interest rate', '債券（或可貸資金）供給等於需求時的利率。'),
    '信用工具': ('credit instruments', '借貸契約的四種基本形式：普通貸款、固定付款貸款、附息債券、貼現債券。'),
    '年增率': ('year-over-year growth', '和去年同期相比的成長率。'),
    '零售型貨幣市場基金': ('retail money market funds', '一般投資人可買的貨幣市場基金，投資短期票券，流動性高；算在 M2 不算在 M1。'),
    '資產組合選擇理論': ('theory of portfolio choice', '影響資產需求的因素：財富、相對預期報酬、相對風險、相對流動性。'),
    '偏好棲息地理論': ('preferred habitat theory', '投資人偏好某個期限，要換到其他期限必須有期限溢酬；長期利率＝預期短率平均＋期限溢酬。'),
    '私募負債': ('private debt', '不公開發行、直接賣給少數機構投資人的債務，例如私募債。'),
    '二項分配': ('binomial distribution', 'n 次獨立試驗中成功次數的分配；每次成功機率 p，平均 np、變異數 np(1−p)。'),
    '事前實質利率': ('ex ante real rate', '名目利率減「預期」通膨；決定借貸當下的誘因。'),
    '事後實質利率': ('ex post real rate', '名目利率減「實際」通膨；衡量事後真正實現的購買力變化。'),
    '貨幣需求曲線': ('money demand curve', '利率與想持有貨幣數量的關係；利率越高，持有貨幣的機會成本越高，需求越少。'),
    '機會成本': ('opportunity cost', '做了某個選擇而放棄的最好替代方案的報酬；持有貨幣的機會成本是放棄的債券利息。'),
    '信評機構': ('credit rating agencies', '評估債務違約風險並給出評等的機構，例如穆迪、標準普爾、惠譽。'),
    '契約性儲蓄機構': ('contractual savings institutions', '依契約定期收取資金的機構，例如保險公司、退休基金；資金來源穩定，適合投資長期資產。'),
    '再投資風險': ('reinvestment risk', '持有期間比債券期限長時，收到的票息與本金要以未來不確定的利率再投資的風險。'),
    '當期收益率': ('current yield', '年票息 ÷ 債券價格；只看利息，不含價格變動。'),
    '委託監督': ('delegated monitoring', '眾多存款人把監督借款人的工作交給銀行，省去重複監督的成本。'),
    '流動資產': ('current assets', '一年內可以變現的資產，例如現金、短期證券、應收款。'),
    '無風險利率': ('risk-free rate', '沒有違約風險的利率，通常用政府公債殖利率代表。'),
    '大數法則': ('law of large numbers', '獨立事件的次數越多，樣本平均越接近期望值；銀行分散放款的道理。'),
    '擠兌': ('bank run', '存款人擔心銀行倒閉而同時去提款；銀行資產大多是放款、不能馬上變現，所以健康的銀行也可能被擠垮。'),
    '修正存續期間': ('modified duration', '存續期間 ÷ (1 + 殖利率)；利率變動 1 個百分點，債券價格約變動多少百分比。'),
    '凸性': ('convexity', '價格與殖利率的關係是彎曲的；只用存續期間估價格變動，利率變動大時會有誤差。'),
    '流動性風險': ('liquidity risk', '需要用錢時無法以合理價格及時取得資金或賣出資產的風險。'),
    '市場風險': ('market risk', '利率、匯率、股價等市場價格變動造成損失的風險。'),
    '作業風險': ('operational risk', '內部流程、人員、系統出錯或外部事件造成損失的風險。'),
    '權益乘數': ('equity multiplier', '總資產 ÷ 股東權益；ROE ＝ ROA × 權益乘數，槓桿越高乘數越大。'),
    '預期通膨效果': ('expected-inflation effect', '貨幣供給增加使大家預期通膨上升，名目利率跟著上升（費雪效果）。'),
    '預期通膨': ('expected inflation', '大家預期未來的物價上漲率；名目利率 ≈ 實質利率 ＋ 預期通膨。'),
    '效率市場': ('efficient market', '價格已反映所有可得資訊，無法靠公開資訊穩定賺到超額報酬。'),
    '投資組合': ('portfolio', '同時持有的一組資產；分散持有可以降低個別資產的風險。'),
    '證券化': ('securitization', '把一堆貸款（例如房貸）包在一起，切成證券賣給投資人。'),
    '影子銀行': ('shadow banking', '在銀行監理體系外、做類似銀行借短放長業務的機構，例如貨幣市場基金、投資銀行。'),
    '去槓桿': ('deleveraging', '降低負債比例：還債、賣資產或增資；大家同時去槓桿會讓資產價格下跌、信用緊縮。'),
    '監督成本': ('monitoring cost', '確認借款人有照約定使用資金、沒有偷懶或冒險所花的成本。'),
    '公開市場操作': ('open market operations', '央行在市場上買賣債券來調整準備金與利率，是最常用的貨幣政策工具。'),
}

JS = r"""(function(){var A=window.ABBR||{};var keys=Object.keys(A).sort(function(a,b){return b.length-a.length;});if(!keys.length)return;
var esc=function(s){return s.replace(/[.*+?^${}()|[\]\\\/&]/g,'\\$&');};
var re=new RegExp('(^|[^A-Za-z0-9&/])('+keys.map(esc).join('|')+')(?![A-Za-z0-9])','g');
var SKIP='a,script,style,code,pre,h1,h2,.katex,.math,button,select,option,.ab,.q-en,.opts,figure,.page-head span,label';
function run(sec){if(sec.__ab)return;sec.__ab=1;var seen={};[].slice.call(sec.querySelectorAll('a')).forEach(function(a){keys.forEach(function(k){if(/[^\x00-\x7f]/.test(k)&&a.textContent.indexOf(k)>=0)seen[k]=1;});});var w=document.createTreeWalker(sec,NodeFilter.SHOW_TEXT,{acceptNode:function(n){return n.parentNode.closest(SKIP)?2:1;}}),nodes=[];
 while(w.nextNode())nodes.push(w.currentNode);
 nodes.forEach(function(n){var v=n.nodeValue,m,out=[],last=0,hit=false;re.lastIndex=0;
  while((m=re.exec(v))){var k=m[2],s=m.index+m[1].length;if(seen[k])continue;seen[k]=1;hit=true;out.push(document.createTextNode(v.slice(last,s)));
   var sp=document.createElement('span');sp.className='ab';sp.tabIndex=0;sp.setAttribute('data-a',k);sp.textContent=k;out.push(sp);last=s+k.length;}
  if(!hit)return;out.push(document.createTextNode(v.slice(last)));var f=document.createDocumentFragment();out.forEach(function(x){f.appendChild(x);});n.parentNode.replaceChild(f,n);});}
var secs=[].slice.call(document.querySelectorAll('section.page,.page'));
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){run(e.target);io.unobserve(e.target);}});},{rootMargin:'600px'});secs.forEach(function(s){io.observe(s);});}
else secs.forEach(run);
var pop=document.createElement('div');pop.className='ab-pop';pop.hidden=true;document.body.appendChild(pop);var t=null;
function show(el){var d=A[el.getAttribute('data-a')];if(!d)return;clearTimeout(t);pop.innerHTML='<b></b><small></small><p></p>';pop.querySelector('b').textContent=el.getAttribute('data-a');
 pop.querySelector('small').textContent=d[0];pop.querySelector('p').textContent=d[1];pop.hidden=false;var r=el.getBoundingClientRect();
 var x=Math.min(Math.max(8,r.left+scrollX),scrollX+document.documentElement.clientWidth-pop.offsetWidth-8);pop.style.left=x+'px';pop.style.top=(r.bottom+scrollY+8)+'px';}
function hide(){t=setTimeout(function(){pop.hidden=true;},150);}
document.addEventListener('mouseover',function(e){var el=e.target.closest&&e.target.closest('.ab');if(el)show(el);});
document.addEventListener('mouseout',function(e){if(e.target.closest&&e.target.closest('.ab'))hide();});
document.addEventListener('click',function(e){var el=e.target.closest&&e.target.closest('.ab');if(el){show(el);e.stopPropagation();}else if(!e.target.closest('.ab-pop'))pop.hidden=true;});
document.addEventListener('focusin',function(e){if(e.target.classList&&e.target.classList.contains('ab'))show(e.target);});
})();"""

CSS = ('.ab{text-decoration:underline dotted #6b7c8d;text-decoration-thickness:1.5px;text-underline-offset:3px;cursor:help}'
       '.ab-pop{position:absolute;z-index:80;width:min(340px,calc(100vw - 16px));padding:10px 14px;background:#fff;color:#1c2a39;border:1px solid #cdd7e2;'
       'border-radius:12px;box-shadow:0 10px 30px #0f1d2e26;font-size:14.5px;line-height:1.65}.ab-pop[hidden]{display:none}'
       '.ab-pop small{display:block;color:#728396;font-size:12.5px;margin:1px 0 4px}.ab-pop p{margin:0}@media print{.ab{text-decoration:none}.ab-pop{display:none!important}}')


def inject(path, key):
    data = dict(COMMON); data.update(FSA if key == 'fsa' else MB); data.update(FSA_ZH if key == 'fsa' else MB_ZH)
    p = Path(path); s = p.read_text(encoding='utf-8')
    s = re.sub(r'<style id="abbr-css">.*?</style>|<script id="abbr-js">.*?</script>', '', s, flags=re.S)
    blob = (f'<style id="abbr-css">{CSS}</style><script id="abbr-js">window.ABBR={json.dumps(data, ensure_ascii=False)};'
            f'(function(){{function go(){{{JS}}}if(document.readyState!=="loading")go();else document.addEventListener("DOMContentLoaded",go);}})();</script>')
    i = s.rfind('</body>')
    s = s[:i] + blob + s[i:] if i >= 0 else s + blob
    p.write_text(s, encoding='utf-8')
    return len(data)
