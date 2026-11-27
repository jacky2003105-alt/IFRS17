:::q 精算
怎麼算 40 歲、20 年期生死合險的年繳純保費？在 Excel 裡怎麼做？
>>>
**中文**　用等價原則：保費的精算現值等於給付的精算現值，$P=A_{40:\overline{20}\vert}/\ddot{a}_{40:\overline{20}\vert}$。Excel 裡一列一年：活到年初的機率 ${}_tp_{40}$、折現因子 $v^t$、死亡項 $v^{t+1}{}_tp\,q$、年金項 $v^t{}_tp$，加總後再加上滿期項 $v^{20}{}_{20}p_{40}$。以本講義的生命表、利率 2%，$A=0.675624$、$\ddot{a}=16.543154$，保額 100 萬的純保費約 40,840。可以用 $\ddot{a}=(1-A)/d$ 驗算（第 4、5 章）。

**English**　I use the equivalence principle: the present value of premiums equals the present value of benefits, so P equals the endowment insurance value divided by the annuity-due value. In Excel I build one row per year with the survival probability, the discount factor, the death term and the annuity term, sum them, and add the maturity term. With our table at 2 per cent, A is 0.6756 and the annuity is 16.54, so the net premium for one million is about 40,840. I check it with the identity that the annuity equals one minus A, divided by d.
:::

:::q 精算
請寫出準備金的遞迴公式，並解釋危險保額。
>>>
**中文**　$({}_kV+P)(1+i)=q_{x+k}\cdot S+p_{x+k}\cdot{}_{k+1}V$：年初的準備金加保費滾一年，要付死亡的人保額、留給活著的人下一年的準備金。整理後 $({}_kV+P)(1+i)-{}_{k+1}V=q(S-{}_{k+1}V)$，右邊的 $S-{}_{k+1}V$ 是危險保額：死亡的人本來就有準備金在公司，公司只需多付保額減準備金。所以死亡成本是死亡率乘危險保額，生死合險後期危險保額很小，死亡率變動的影響也小（第 6 章）。

**English**　The reserve at the start of the year plus the premium, rolled up with interest, must pay the sum insured to those who die and the next year's reserve to those who survive. Rearranged, the left side minus next year's reserve equals q times the sum insured minus next year's reserve. That bracket is the net amount at risk: a person who dies already has the reserve held for them, so the company only pays the difference. That is why the cost of insurance is the mortality rate times the net amount at risk, and why late in an endowment policy mortality hardly matters.
:::

:::q 精算
什麼是 Zillmer 制和一年定期修正制？為什麼需要修正制？
>>>
**中文**　首年佣金很高，平準純保費制下第一年就要提存大筆準備金，首年保費扣掉費用不夠，賣越多虧越多。修正制把首年的評價保費調低、續年調高，總現值不變。Zillmer 制用固定比例（例如保額 2%）作為首年補貼；FPT 把第一年當一年定期壽險，第一年末準備金為 0，第二年起像在 $x+1$ 歲重新投保。台灣舊制採 20 年繳費 20 年滿期生死合險修正制，以生死合險的 FPT 補貼為上限，避免短期繳費商品第一年幾乎不提準備金（第 6 章）。

**English**　First-year commission is high, so under a level net premium reserve the company must set up a large reserve in year one that the first premium cannot fund after expenses. Modified reserves lower the valuation premium in year one and raise it later, keeping the total present value the same. Zillmer uses a fixed allowance, such as 2 per cent of the sum insured. Full preliminary term treats year one as one-year term cover, so the first-year reserve is zero. Taiwan's old statutory method capped the allowance at what a twenty-year endowment would get under full preliminary term.
:::

:::q 精算
2026 年起，台灣壽險業的責任準備金怎麼提存？保單價值準備金還有用嗎？
>>>
**中文**　修正後的《保險業各種準備金提存辦法》自 2026 年起施行：適用一般衡量模型或變動收費法的群組，以 IFRS 17 的剩餘保障負債（與未來服務有關的履約現金流量加 CSM）提存責任準備金；折現率依主管機關指定方法並反映市場現時資訊。保單價值準備金仍依保單條款計算，用於解約金（不得低於其四分之三）與保單借款；若責任準備金小於保單價值準備金扣除保單借款，差額要提存保單價值差額準備金。

**English**　From 2026 the amended reserving rules say that for groups under the general model or the variable fee approach, the policy reserve is the IFRS 17 liability for remaining coverage, which is the fulfilment cash flows for future service plus the CSM, discounted with current market-based rates set by the regulator. The policy value reserve is still calculated on the contract basis. It drives surrender values, which must be at least three quarters of it, and policy loans. If the IFRS 17 reserve falls below the policy value reserve net of loans, the company must hold the difference as a separate reserve.
:::

:::q 精算
請說明用鏈梯法估計 IBNR 的步驟，以及它的弱點。
>>>
**中文**　把累計已付賠款依事故年度與發展年排成三角形；用加權平均算每一個發展年的發展因子；由右往左連乘成累積因子；每個事故年度的最新累計乘上累積因子得到最終賠款，減掉已付就是未付（含 IBNR）。再按支付時點折現、加上 RA 成為 LIC。弱點是最近的事故年度只有一兩年資料，乘上很大的累積因子會放大隨機波動，常改用 Bornhuetter–Ferguson 法，以事前預期損失率估未發展部分（第 12 章）。

**English**　I lay cumulative paid claims out in a triangle by accident year and development year, compute volume-weighted development factors, chain them from right to left into cumulative factors, and multiply each accident year's latest figure by its factor to get the ultimate. Ultimate minus paid is the reserve, including IBNR. Then I discount by expected payment year and add a risk adjustment to get the liability for incurred claims. The weakness is the most recent year: a large factor magnifies noise, so people often use Bornhuetter–Ferguson, which leans on a prior expected loss ratio.
:::

:::q 精算
利變型或投資型保單有最低保證時，為什麼不能只跑一個平均情境？
>>>
**中文**　保證只在壞情境有價值，給付函數 $\max(\text{帳戶},\text{保證})$ 是凸函數，由 Jensen 不等式，各情境給付的平均大於平均情境下的給付。差額是選擇權與保證的時間價值（TVOG）。所以 IFRS 17 的 BEL 要用多情境或隨機模擬取平均，財務情境要和市場一致，通常用風險中立情境（第 9 章）。

**English**　The guarantee only bites in bad scenarios. The payoff, the maximum of the account value and the guarantee, is convex, so by Jensen's inequality the average payoff across scenarios is higher than the payoff in the average scenario. The gap is the time value of options and guarantees. That is why the IFRS 17 best estimate is an average over many scenarios, usually market-consistent risk-neutral ones, rather than a single central projection.
:::

:::q 精算
折現曲線在最後流動性點之後怎麼處理？台灣怎麼規定？
>>>
**中文**　市場報價只到某個年期（最後流動性點），之後要外插，讓遠期利率逐漸收斂到終極遠期利率。常用 Smith–Wilson 法，它同時完成插補與外插，並用收斂速度參數控制多快接近 UFR。台灣依金管會 2025 年 3 月的規定：無風險利率用三段式（市場可觀察段、Smith–Wilson 外插、長期終極利率），加上依三桶法決定的流動性貼水，至少每季更新（第 9 章）。

**English**　Market quotes stop at the last liquid point, so beyond it we extrapolate and let forward rates converge to an ultimate forward rate. Smith–Wilson is the usual method; it interpolates and extrapolates in one go, and a speed parameter controls how fast it reaches the UFR. In Taiwan the regulator's March 2025 rules use a three-segment risk-free curve, market data, Smith–Wilson extrapolation and a long-term ultimate rate, plus an illiquidity premium from a three-bucket approach, updated at least quarterly.
:::

:::q 精算
保障單位怎麼決定？它為什麼重要？
>>>
**中文**　保障單位反映每一期提供的保障數量，考量保戶在事故發生時可以拿到的給付與預期保障期間，不考慮理賠機率或公司成本（B119）。定期壽險常用有效保額，即期年金用預期年金給付，投資型常結合帳戶價值。它決定 CSM 每期釋放多少：釋放＝釋放前 CSM × 當期單位 ÷（當期＋未來單位）。選法不同，利潤認列的快慢就不同，是分析師比較公司時要注意的判斷（第 11 章）。

**English**　Coverage units measure the quantity of cover provided in each period, based on the benefits the policyholder could receive and the expected coverage period, not on claim probabilities or the insurer's costs. Term life often uses the sum insured in force, an immediate annuity uses expected payments, and unit-linked business often blends in the account value. They drive the CSM release: the CSM before release times this period's units over this and all future units. A different choice changes how fast profit emerges, so analysts watch it.
:::

:::q 精算
如果要你在 Excel 建一個 IFRS 17 的 BEL 模型，你會怎麼設計？怎麼檢查它是對的？
>>>
**中文**　假設、資料、計算分開：所有假設（死亡率倍數、解約率、費用、折現曲線）放在表頭，現金流公式只參照它們。一列一期，欄位依序是有效保單、折現因子、保費、費用、死亡、解約、滿期與淨流出現值。檢查方法：(1) 機率合計為 1、有效保單逐期遞減；(2) 用封閉公式驗算，例如 $\ddot{a}=(1-A)/d$；(3) 把假設設成定價假設時，淨現值應為 0；(4) 遞迴與逐年加總結果一致；(5) 敏感度方向合理，例如利率下降 BEL 上升（第 7 章）。

**English**　I keep assumptions, data and calculations separate. All assumptions sit at the top, and the cash flow formulas only reference them. Each row is a period with in-force, discount factor, premiums, expenses, deaths, surrenders, maturities and the net present value. To check it: probabilities add to one and the in-force runs off; closed-form identities like the annuity formula hold; with pricing assumptions the net present value is zero; a backward recursion gives the same answer as the forward sum; and sensitivities move in the right direction, for example a lower discount rate raises the BEL.
:::

:::q 精算
TW-ICS 的利率風險資本怎麼算？為什麼它是台灣壽險業最大的風險資本？
>>>
**中文**　用壓力情境法：對利率加壓，重新計算資產與負債的現值，淨資產減少的金額就是利率風險資本。計算方法說明的正式作法是每個幣別三種曲線情境（均值回歸、水平上升、水平下降），曲線形狀用 Nelson–Siegel 的水準、斜率、曲率三個因子描述，幣別之間以相關係數 0.75 模擬合計到 99.5%。台灣壽險業負債存續期間比資產長，負債的金額存續期間大於資產，利率下降時負債增加得比資產多。例如債券 8,000（存續期間 9）、負債 8,700（存續期間 14），利率下降 1% 淨資產減少約 498。縮小存續期間缺口是提高資本適足率最有效的方法（第 16、17 章）。

**English**　It is a stress test: shock the interest rate curve, revalue assets and liabilities, and the fall in net assets is the capital charge. Under the official method each currency has three curve scenarios, mean reversion, level up and level down, built on the Nelson–Siegel level, slope and curvature factors, and the currencies are combined by simulation with a correlation of 0.75 at the 99.5 per cent level. Taiwanese life insurers have liabilities that are longer than their assets, so when rates fall the liabilities rise more than the assets. With bonds of 8,000 at duration 9 and liabilities of 8,700 at duration 14, a one per cent fall cuts net assets by about 498. Closing the duration gap is the most effective way to raise the ratio.
:::

:::q 精算
美元債券的避險成本從哪裡來？為什麼台灣壽險業不全額避險？
>>>
**中文**　依拋補利率平價，遠期匯率 $F=S(1+r_{\text{TWD}})/(1+r_{\text{USD}})$，美元利率較高時遠期低於即期，避險成本約等於美台利差。全額避險後，美元債券的超額收益大部分被吃掉。所以實務上部分避險、搭配代理避險與美元保單，剩下的曝險用外匯價格變動準備金平滑損益；2026 年起改為四桶制（第 17 章）。

**English**　Covered interest parity sets the forward rate at spot times one plus the Taiwan dollar rate over one plus the US dollar rate. When US rates are higher, the forward is below spot, so the hedging cost is roughly the rate differential. A full hedge eats most of the extra yield on US bonds, so insurers hedge partly, use proxy hedges and sell US dollar policies, and smooth the remaining FX swings through the foreign exchange volatility reserve, which became a four-bucket system in 2026.
:::
