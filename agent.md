# agent.md — 永無島的初次飛翔（第一部・低年級）

## 上次做到哪（2026-11-29）
- 完成日系 RPG 風格遊戲式測驗網站（index.html / css/style.css / js/*.js / assets/img/*.webp）
- **題庫全面更新與去重**：依 `D:\國小國語文能力指標總匯\低年級_國語文與成語題庫總匯.md` 重建題庫，共 162 題：
  - `bank_mc.js` 135 題（原 150 題刪除 15 題考點類似／重複題，含 3 篇新閱讀測驗 10 題；移除標點符號選項中易混淆的分隔頓號）
  - `bank_drag.js` 27 題（全面對應新題庫素材、3 篇新閱讀測驗與第二冊互動成語題）
- 生命值：小熊軟糖 25→5、40→7、50→10；HUD 顯示姓名、難度、得分/100、第幾題
- 作答當下不顯示正確答案與解析；題目/選項/短文用標楷體
- **學習診斷報告**：通關證書頁與失敗頁皆可開啟，含各能力指標表現條、答錯能力指標、簡短診斷摘要、錯題明細（含學生作答、正確答案與解析），支援「列印報告」（另存 PDF 預設檔名自動設為 `姓名-永無島1`，列印後自動還原網頁標題）、「複製摘要」，並已串接 Google Apps Script 自動寫入老師端 Google 試算表（設定說明見 `docs/google_sheets_setup.md`）
- **語音唸題目**：使用 Web Speech API（`zh-TW`、語速 0.85）提供「🔊 唸題目」「🔊 唸短文」；考注音題（`3-Ⅰ-1/2/3`）自動防爆雷停用
- **直式注音拼讀**：多符號或帶聲調注音自動轉為台灣課本標準直排（二三四聲在右側、輕聲點在上方）
- 證書顯示得分；按鈕「學習診斷報告」「列印證書」「重新闖關」
- 截圖與設計規範：`D:\永無島三部曲\畫面設計參考\`（給第二、三部統一風格）
- 目前資源版本號：`bank_mc.js?v=14`、`bank_drag.js?v=12`、`game.js?v=12`、`style.css?v=10`（改 CSS/JS 後要遞增）

## 部署（2026-10-26）
- Repo（公開）：https://github.com/grethel1988-ai/neverland-flight-1
- GitHub Pages：https://grethel1988-ai.github.io/neverland-flight-1/ （main 分支根目錄）
- 開發者快捷鍵 F2/F3/F4 保留（只在 localhost/file: 生效，線上版無效）

## 下一步
- 實機（平板／手機）試玩，確認直式注音、語音朗讀與試算表自動寫入皆正常
- 第二部（中年級）需中年級題庫，沿用「畫面設計參考」

## 踩坑
- PowerShell 背景執行時 `python` 指向 WindowsApps 假捷徑 → 用 `C:\Users\User\AppData\Local\Python\bin\python.exe`
- `npm` 被執行原則擋 → 用 `npm.cmd`
- docx 閱讀測驗標題與短文同段落，轉檔需以「】」切開
- 瀏覽器快取舊 JS → 在 index.html 加 `?v=N`
- 重新執行轉檔腳本會覆蓋手動修改的 bank_mc.js
- 列印彈窗報告時 `#app` 若只用 `visibility: hidden` 會佔掉第 1 頁空白 → 必須在 `@media print` 設 `#app { display: none !important; }`、改 `.report-card` 為 `display: block` 並以 `afterprint` 還原 class
