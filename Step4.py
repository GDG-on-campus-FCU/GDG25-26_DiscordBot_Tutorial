import discord
import os
import yfinance as yf
import matplotlib.pyplot as plt
import io
from discord.ext import commands
from dotenv import load_dotenv

# 1. 載入 .env 檔案中的環境變數
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

# 2. 設定機器人的權限 (Intents)
intents = discord.Intents.default()
intents.message_content = True 

# 3. 初始化機器人
bot = commands.Bot(command_prefix='!', intents=intents)

# 4. 事件：啟動成功
@bot.event
async def on_ready():
    print(f'機器人名稱：{bot.user}')
    print('Bot已上線，準備好理財了！')

# 5. 指令：!ping
@bot.command()
async def ping(ctx):
    """測試連線狀況"""
    await ctx.send('Pong! 網路連線正常。')

# 6. 修改指令：!price <股票代號> (加入走勢圖)
@bot.command()
async def price(ctx, symbol: str):
    """
    查詢股票最新收盤價及近一個月走勢圖
    用法: !price 2330.TW 或 !price AAPL
    """
    await ctx.send(f'正在查詢 {symbol.upper()} 的資料，請稍候...')
    try:
        # 使用 yfinance 取得股票資訊，設定 period 為 '1mo' (一個月)
        stock = yf.Ticker(symbol)
        data = stock.history(period='1mo')
        
        if not data.empty:
            # 取得最新一筆的收盤價 (Close)
            latest_price = round(data['Close'].iloc[-1], 2)
            
            # --- 開始畫圖 ---
            plt.figure(figsize=(10, 5))  # 設定圖表大小
            plt.plot(data.index, data['Close'], marker='o', linestyle='-', color='b') # 畫折線圖
            plt.title(f'{symbol.upper()} - 1 Month Close Price') # 設定標題
            plt.xlabel('Date') # 設定 X 軸標籤
            plt.ylabel('Close Price') # 設定 Y 軸標籤
            plt.grid(True) # 顯示格線
            plt.xticks(rotation=45) # X 軸文字旋轉 45 度，避免重疊
            plt.tight_layout() # 自動調整佈局，確保所有元素不重疊

            # 將圖片儲存到 BytesIO 記憶體物件中
            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            buf.seek(0)  # 將指標移到開頭，準備讀取
            plt.close() # 關閉 plt 物件，釋放資源

            # --- 建立 discord.File 物件 ---
            file = discord.File(buf, filename=f'{symbol}_chart.png')

            # --- 傳送訊息與圖片 ---
            await ctx.send(f'{symbol.upper()} 的最新價格為：{latest_price}', file=file)

        else:
            await ctx.send(f'找不到代號 {symbol} 的資料，請確認輸入是否正確。')
            
    except Exception as e:
        await ctx.send(f'查詢時發生錯誤：{str(e)}')

# 7. 啟動機器人
if __name__ == "__main__":
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("錯誤：找不到 DISCORD_TOKEN，請檢查 .env 檔案。")