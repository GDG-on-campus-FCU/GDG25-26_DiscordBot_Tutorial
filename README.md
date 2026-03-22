# GDG_DiscordBot
GDG on Campus Discord Bot 打造專屬自動化實戰 課程程式碼

## Step1：使用 Gemini 做出基本功能
**參考Prompt：**

```
請幫我寫一段 discord.py 的基礎機器人程式碼，名為bot.py，請滿足以下條件：

1. 使用 dotenv 套件讀取同目錄下 .env 檔案中的 DISCORD_TOKEN。
2. 必須開啟 Message Content Intent 權限。
3. 啟動成功後，在終端機印出『Bot已上線，準備好理財了！』。
4. 加入一個簡單的指令 !ping，機器人要回覆 Pong! 網路連線正常。
5. 程式碼請給完整，不要省略，並加上中文註解。
```

[程式碼檔案](https://github.com/KyleLin0501/GDG_DiscordBot/blob/main/Step1.py)


## Step2：建立快速啟動捷徑

**參考Prompt：**
```
請幫我在專案資料夾中，建立兩個可以『一鍵啟動機器人』的捷徑腳本，讓使用者不用每次都手動輸入指令：
1. 建立 Windows 專用腳本 (start_bot.bat)：
  - 內容只需包含啟動指令 python bot.py。
  - 為了方便除錯，請在下一行加上 pause，這樣如果機器人報錯崩潰，視窗才不會瞬間閃退，讓使用者能看到錯誤訊息。
2. 建立 Mac/Linux 專用腳本 (start_bot.command)：
 - 內容包含啟動指令 python3 bot.py。
3. 請直接在我的工作區建立這兩個檔案。建立完成後，請簡單告訴我該如何執行它們（例如 Windows 直接點擊，Mac 可能需要先更改執行權限）。
```

1. Windows 專用腳本 (start_bot.bat) 在 Windows 上，.bat 檔案是處理自動化任務的好幫手。

```
python bot.py
pause
```

2. Mac/Linux 專用腳本 (start_bot.command) 在類 Unix 系統中，使用 .command 擴充檔名。

```
Bash
#!/bin/bash
cd "$(dirname "$0")"
python3 bot.py
```

## Step3：yfinance 報價引擎

**參考Prompt：**
```
請在 bot.py 中新增一個 !price <股票代號> 的指令。
1. 引入 yfinance 套件。
2. 當使用者輸入代號（例如 2330.TW），去抓取該股票的『最新收盤價』。
3. 讓機器人在 Discord 回覆：『(股票代號) 的最新價格為：(價格)』。
```

[程式碼檔案](https://github.com/KyleLin0501/GDG_DiscordBot/blob/main/Step3.py)


## Step4：畫出走勢圖

**參考Prompt：**
```
請修改剛剛的 !price 指令，加入走勢圖功能。
1. 使用 matplotlib 畫出該股票近一個月的收盤價折線圖。
2. 重要：請使用 io.BytesIO() 將圖片暫存於記憶體中，不要輸出成實體圖檔。(為什麼不直接用plt.savefig('chart.png'))
3. 透過 discord.File 將暫存的圖片連同股價一起傳送到 Discord。
```

[程式碼檔案](https://github.com/KyleLin0501/GDG_DiscordBot/blob/main/Step4.py)


## Step5：美化走勢圖

**參考Prompt：**
```
我希望你幫我修改我的bot.py程式，讓我的程式能夠畫出一張專業且好看的 dark mode 股市走勢圖儀表板，完成後請給我完整的程式碼，
具體細節如下：
儀表板佈局 (Mimic image_1.png)：
上半部數據卡：一個 2x3 的網格佈局，帶有深灰色背景和深色數值強調框。文字標籤為淺灰色，數值為白色。
第一行：Ticker 標題「📈 2330.TW」
第二行，第一欄：「現價」框內含「1840」
第二行，第二欄：「今日」框內含「-0.54%」(數值應標示為紅色)
第二行，第三欄：「RSI」框內含「39.1」
第三行，第一欄：「MA5/20」框內含「1861 / 1896」
第三行，第二欄：「量能」框內含「1.6x」
第三行，第三欄：「MACD」框內含狀態「死叉 ⚠️」(包含警告圖示)
圖表區域 (與 image_1.png 一致)：深色網格。X 軸有清楚的時間日期標籤 (例如：「12/31」, 「01/14」, 「01/31」, 「02/14」, 「02/28」, 「03/14」)。Y 軸有清楚的價格與量能數值標籤。
圖表 1 (Mimic image_1.png 上半部)：大型價格趨勢線圖。標題「2330.TW 走勢圖」。青色 (Cyan) 的收盤價線條。疊加黃色虛線 MA5 與洋紅色虛線 MA20。線條下方有陰影填充區域 (光藍色填充，並隨 MA 交叉改變深淺色調，如 image_1.png)。左上角有清楚的圖例 (Close, MA5, MA20)。價格 Y 軸刻度：1400, 1500, 1600, 1700, 1800, 1900, 2000。
圖表 2 (Mimic image_1.png 下半部)：整合型的成交量條形圖，與上方的時間軸對齊。條形圖根據價格漲跌著色 (例如：上漲綠色，下跌紅色)。量能 Y 軸刻度：2e7, 4e7, 6e7, 8e7。
```

[程式碼檔案](https://github.com/KyleLin0501/GDG_DiscordBot/blob/main/Step5.py)

## Step6：更改為按鈕互動介面(Antigravity)

**參考Prompt：**
```
請幫我將目前的 bot.py 進行全面重構，將原本需要使用者記憶的文字指令，全部升級為 Discord 的 UI 按鈕互動介面，我希望我的所有的功能都變成按鈕互動的形式進行。請嚴格執行以下重構步驟：
按鈕互動入口：保留載入 .env 的設定。新增一個入口指令 !start。當使用者輸入 !start 時，機器人會回覆一個美化的 Embed 訊息『📊 歡迎使用 AI 理財儀表板』，並附上互動按鈕。
工程要求：
請妥善處理所有的 interaction.response.send_message 或 defer()，確保按鈕點擊後不會出現『互動失敗』。
畫圖功能請繼續維持使用 io.BytesIO() 的記憶體無痕繪圖技術。
請直接修改並覆寫目前的 bot.py 檔案，確保程式碼完整且可執行。
```

[程式碼檔案](https://github.com/KyleLin0501/GDG_DiscordBot/blob/main/Step6.py)


## Step7：自動掃描功能

```
請幫我在我的 UI 介面中，新增一個黃色的按鈕，標籤為『⚡ 菁英機會掃描』。 請實作以下量化掃描邏輯：
在程式碼中建立一個動態 List，每次按下這個按鈕時就去TWSE抓取最有機會的20檔股票。
當使用者點擊這個黃色按鈕時，請務必先使用 interaction.response.defer()，避免 Discord 逾時。
寫一個迴圈，使用 yfinance 快速抓取這 20 檔股票的『今日收盤價』與『昨日收盤價』，計算出今日的漲跌幅。
篩選條件：由你評估要如何分析這個股票是否值得購買，可以參考市場熱度、技術分析等指標。
將篩選出來的股票代號、最新價格與漲跌幅，整理成一個漂亮的 Embed 卡片，發送到 Discord 頻道中。如果都沒有符合條件的股票，請回覆『目前菁英股無明顯波動』。
為了避免被 Yahoo 阻擋 IP，請在迴圈抓取時加入微小的延遲（例如 await asyncio.sleep(0.1)）。
```

[程式碼檔案](https://github.com/KyleLin0501/GDG_DiscordBot/blob/main/Step7.py)


## Step8：由API Key 請 Gemini 當貼身分析師

**參考Prompt：**

```
請幫我修改 bot.py，加入「股票掃描功能」，要包含『勝率信心指數』與『API 限制保護機制』。請嚴格執行以下重構：
1. 擴充彈出表單 (Modal)：維持兩個輸入欄位：『股票代號 (如 2330.TW)』與『投資週期 (短期/長期)』，我希望投資週期可以讓使用者用按鈕方式選擇。
2. 計算技術指標：使用者送出表單後，先呼叫 await interaction.response.defer()。使用 yfinance 與 pandas 算出最新收盤價、5MA、20MA 與 14日 RSI。
3. 動態 RAG 與信心指數 (Prompt)：組合以下 Prompt 傳遞給 gemini-2.5-flash 模型： 『你是一位華爾街量化交易專家。使用者欲進行【{使用者輸入的投資週期}】操作。最新技術數據：收盤價={price}，5MA={ma5}，20MA={ma20}，14日RSI={rsi}。只需要明確列出：1. 建議進場點 2. 建議止盈點 3. 建議止損點 4. 勝率信心指數（請給出 0% ~ 100% 的具體數字，並說明原因）。』
4. 發送報告與免責聲明：將 AI 回傳內容包裝成紅色 discord.Embed，標題為『🤖 AI 【短/長期】交易策略』。**【重要】**請在 Embed 的 set_footer (頁尾) 加上這段備註文字：『⚠️ 備註：本系統使用 Gemini 免費版 API，僅供教學測試，非實質投資建議。』
5. API 上限與錯誤攔截 (Try-Except)：呼叫 Gemini API 的區塊必須使用嚴格的 try...except 包覆。若捕捉到任何錯誤（特別是 API 額度用盡或頻率限制 429 錯誤），請讓機器人回覆：『⚠️ 糟糕！目前伺服器太忙碌，或已達 Gemini 免費 API 呼叫上限，請稍後再試！』，絕對不能讓機器人崩潰。直接覆寫 bot.py。」
6. 我希望你幫我完整檢查程式碼，讓我可以在使用這個功能時不要撞到免費版本API Key的上限。

```


[程式碼檔案](https://github.com/KyleLin0501/GDG_DiscordBot/blob/main/Step8.py)
