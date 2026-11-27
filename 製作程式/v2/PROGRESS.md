# IFRS 17 講義：製作進度

## 建置與測試

```bash
python3 figs.py                      # figs/*.svg
python3 make_xlsx.py [練習id ...]     # site/xlsx/*.xlsx，LibreOffice 重算並與 JS 引擎比對
python3 build.py                     # 全站 site/*.html、search/glossary/questions.js
node tools/check.cjs                 # 14.8 檢查：溢出、KaTeX、殘留語法、連結、主控台錯誤、解答切換、試算表解答
node tools/pdf.cjs [ch01 …]          # 每章 PDF（兩輪量測頁高）
./sync_pack.sh                       # 原始碼打包到 /mnt/user-data/outputs/ifrs_src.tgz
```

部署：`tar czf /mnt/user-data/outputs/ifrs_site.tgz -C site .` → commit 到 `~/Documents/IFRS17/製作程式/v2/_site.tgz` → 在電腦上解到 $HOME 暫存再 `cp -r` 到 repo 根目錄（不能刪檔，tar 直接覆蓋會失敗）。commit 後先比對 md5：剛寫入 outputs 的檔案可能被讀到舊版。

## 狀態（2026-11-27 04:10）

- 19 章、38 個 Excel 練習、115 題、47 個名詞。每個 xlsx 有「說明／練習／解答／對答案」四個工作表，「對答案」自動比對（誤差 0.01%）。改用共用設計 v5（`ui/`）：搜尋、名詞表、測驗模式、畫重點與筆記、深色模式、不熟標記。
- 檢查：`node tools/check.cjs`（1366 淺色、390 深色）全部通過；38 個試算表「顯示解答→檢查答案」全對；把解答抄進練習後「對答案」全部顯示正確（selftest）；LibreOffice 重算一致。
- PDF：`node tools/pdf.cjs`。先把每個單元印在 5000mm 高的頁面，用 pdftoppm 量實際列印高度，再設定每頁高度（螢幕量測比列印矮約一成，直接用螢幕高度會溢出成兩頁）；太寬的表格與試算表在列印時縮放到頁寬。19 份 PDF 的頁數都等於單元數。
- 已部署 v5 到 `~/Documents/IFRS17`（md5 全部一致），原始碼在 `製作程式/v2`；README 已更新。

## 05:40 審閱紀錄

- 術語改官方譯名：保費分攤法、變動收費法、合約界限、修正式追溯法；章節摘要依實際內容重寫。
- 第 11 章損益表加四捨五入說明、試算表步驟 530.56／150.56；第 12 章 PAA 練習的解釋修正；第 4 章補 Woolhouse 第三項。
- 第 16 章依《保險業自有資本與風險資本之計算方法說明》（行政院公報 2026/9）補：資本組成上限、表 8／17／39 相關係數、各項壓力係數、利率三情境與跨幣別合計、NDSR、作業風險、稅務影響；ch16-ics 改用正式參數（資本適足率 197.0%；第二類上限用過渡前風險資本），新增 ch16-bond（計算方法說明的公司債範例 106.39）。
- 第 14、17、18、19 章補 2026 前三季／前十月數字與外價金四桶 10 月底 1 兆 1,212 億元。
- 第 10 章 z 值改精確值；第 16 章 TIS 名稱、折現曲線（表 3 LOT／LTFR、Smith–Wilson 參數）、信用風險係數（表 26 摘錄）。
- 06:40 起：第 16 章補資產集中度（關聯交易對手集團、第 347 段公式、不動產 3% 門檻×25%）與巨災風險（恐攻 5 噸炸藥情境、傳染病每千人多死 1 人、四情境獨立合計），新增 ch16-cat；Nelson–Siegel 三因子圖。第 19 章更正舊筆記擬答：第一年末負債漏 CSM 計息（改為 819.25）、虧損性定義、AC＋OCI 的 OCI 正負號、UPR 十二分之九、VFA 例子（CSM 80→90）。pdf.cjs：接近滿版（>88%）的展示式列印時再縮小。
- 12:10：第 16 章補三分籃（Top／Middle／General 條件、風險修正、WAMP、TOM、調節因子 ω、Middle Bucket 貼水公式）與資產集中度公式的由來（IAIS 校準文件：顆粒度調整），新增 ch16-bucket（重現計算方法說明的 M＝14、TOM＝87.5%）與 ch16-conc。make_xlsx 加「對答案」工作表，node_expect 改用暫存檔（避免參數過長）。
- 裝置上舊名 PDF（第12章_保費分配法PAA、第13章_變動費用法VFA）移到 `_to_delete/`（已加入 .gitignore）。

## 下一步（審閱）

- 逐章檢查數字一致、推導步驟、術語統一。
- 計算方法說明可再補：管理行動（MA）的限制、非保險實體的風險資本。
