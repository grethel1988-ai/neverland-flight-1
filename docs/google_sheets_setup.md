# 老師端自動蒐集測驗結果：Google 試算表串接指南

本網站支援將每位學生完成（或生命歸零結束）測驗時的**成績、答錯能力指標、簡短診斷報告與錯題明細**自動回傳至老師自己的 Google 試算表，完全免費、免架設伺服器。

> 若暫不設定，網站仍可正常運作，學生與老師可直接在網頁上檢視、列印、複製或下載診斷報告。

---

## 設定步驟（約 3 分鐘）

### 1. 建立試算表與 Apps Script
1. 開啟 [Google 試算表](https://sheets.google.com)，新增一份空白試算表（例如命名為「永無島第一部＿測驗結果紀錄」）。
2. 點選上方選單 **擴充功能 → Apps Script**。
3. 刪除編輯區內原本的 `myFunction`，貼上以下完整程式碼並按 `Ctrl + S` 儲存：

```javascript
function doPost(e) {
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
  var headers = [
    '提交時間', '姓名', '難度', '夥伴', '通關狀態',
    '得分', '答對題數', '總題數', '錯題數', '作答秒數',
    '答錯能力指標', '簡短診斷報告', '錯題明細'
  ];
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(headers);
    sheet.getRange(1, 1, 1, headers.length).setFontWeight('bold').setBackground('#f3e8ff');
    sheet.setFrozenRows(1);
  }
  var data = JSON.parse(e.postData.contents || '{}');
  sheet.appendRow([
    data.dateStr || new Date().toLocaleString('zh-TW'),
    data.name || '',
    data.diff || '',
    data.partner || '',
    data.status || '',
    data.score ?? '',
    data.right ?? '',
    data.total ?? '',
    data.wrongCount ?? '',
    data.durationSec ?? '',
    data.weakInds || '無',
    data.summary || '',
    data.wrongQuestions || '無'
  ]);
  return ContentService
    .createTextOutput(JSON.stringify({ ok: true }))
    .setMimeType(ContentService.MimeType.JSON);
}
```

### 2. 部署為網頁應用程式（Web App）
1. 點選右上角 **部署 → 新增部署作業**。
2. 左側齒輪選擇類型：**網頁應用程式**。
3. 設定如下：
   - **執行身分**：`我`
   - **誰可以存取**：`所有人`（讓學生不用登入 Google 帳號也能送出紀錄）
4. 點選 **部署**，首次部署依指示完成 Google 帳號授權。
5. 複製產生的 **網頁應用程式網址**（結尾為 `/exec`）。

### 3. 貼回專案設定
1. 開啟專案中的 `js/game.js`，找到：
   ```javascript
   const REPORT_ENDPOINT = '';
   ```
2. 將剛剛複製的網址填入引號內，例如：
   ```javascript
   const REPORT_ENDPOINT = 'https://script.google.com/macros/s/AKfycb.../exec';
   ```
3. 遞增 `index.html` 的資源版本號（例如 `?v=8` → `?v=9`）並推上 GitHub Pages，即可開始自動蒐集全班測驗結果。
