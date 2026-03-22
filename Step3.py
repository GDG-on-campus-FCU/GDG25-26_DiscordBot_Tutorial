import discord
import os
import yfinance as yf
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

# 6. 新增指令：!price <股票代號>
@bot.command()
async def price(ctx, symbol: str):
    """
    查詢股票最新收盤價
    用法: !price 2330.TW 或 !price AAPL
    """
    try:
        # 使用 yfinance 取得股票資訊
        stock = yf.Ticker(symbol)
        
        # 取得歷史資料（只需最後一天的資料）
        data = stock.history(period='1d')
        
        if not data.empty:
            # 取得最新一筆的收盤價 (Close)
            latest_price = round(data['Close'].iloc[-1], 2)
            await ctx.send(f'{symbol.upper()} 的最新價格為：{latest_price}')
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