import discord
import os
from discord.ext import commands
from dotenv import load_dotenv

# 1. 載入 .env 檔案中的環境變數
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

# 2. 設定機器人的權限 (Intents)
# 根據需求，必須開啟 message_content 才能讀取指令內容
intents = discord.Intents.default()
intents.message_content = True 

# 3. 初始化機器人，設定指令前綴為 !
bot = commands.Bot(command_prefix='!', intents=intents)

# 4. 事件：機器人準備就緒
@bot.event
async def on_ready():
    print(f'機器人名稱：{bot.user}')
    print('Bot已上線，準備好理財了！')

# 5. 指令：!ping
@bot.command()
async def ping(ctx):
    """當使用者輸入 !ping 時，回覆 Pong!"""
    await ctx.send('Pong! 網路連線正常。')

# 6. 啟動機器人
if __name__ == "__main__":
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("錯誤：找不到 DISCORD_TOKEN，請檢查 .env 檔案。")