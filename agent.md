# agent.md — 永無島的初次飛翔（第一部・低年級）

## 上次做到哪（2026-11-29）
- 完成日系 RPG 風格遊戲式測驗網站（index.html / css/style.css / js/*.js / assets/img/*.webp）
- 題庫：bank_mc.js 150 題（由兩份 docx 轉出，含 3 篇閱讀測驗 10 題；已修正「滑梯」→「溜滑梯」，並對 `4-Ⅰ-3` 2 題注音查字法標記 `noTTS: true`）＋ bank_drag.js 26 題拖拉題
- 生命值：小熊軟糖 25→5、40→7、50→10；HUD 顯示姓名、難度、得分/100、第幾題
- 作答當下不顯示正確答案與解析；題目/選項/短文用標楷體
- **學習診斷報告（新增）**：通關證書頁與失敗頁皆可開啟，含各能力指標表現條、答錯能力指標、簡短診斷摘要、錯題明細（含學生作答、正確答案與解析），支援「列印報告」「複製摘要」，並已串接 Google Apps Script 自動寫入老師端 Google 試算表（設定說明見 `docs/google_sheets_setup.md`）
- **語音唸題目（新增）**：使用 Web Speech API（`zh-TW`、語速 0.85）提供「🔊 唸題目」「🔊 唸短文」；考注音題（`3-Ⅰ-1/2/3` 與 `4-Ⅰ-3` 注音查字法 2 題）自動防爆雷停用
- **直式注音拼讀（新增）**：多符號或帶聲調注音自動轉為台灣課本標準直排（二三四聲在右側、輕聲點在上方）
- 證書顯示得分；按鈕「學習診斷報告」「列印證書」「重新闖關」
- 截圖與設計規範：`D:\永無島三部曲\畫面設計參考\`（給第二、三部統一風格）
- 目前資源版本號：`?v=11`（改 CSS/JS 後要遞增）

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
