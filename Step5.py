import discord
import os
import yfinance as yf
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as patches
import pandas as pd
import pandas_ta as ta
import io
from matplotlib import dates as mdates
from discord.ext import commands
from dotenv import load_dotenv

# 1. 載入環境變數
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

# 2. 設定機器人權限
intents = discord.Intents.default()
intents.message_content = True 
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'機器人名稱：{bot.user}\nBot已上線，準備好理財了！')

# 3. 核心指令：!price
@bot.command()
async def price(ctx, symbol: str):
    symbol = symbol.upper()
    status_msg = await ctx.send(f'📊 正在為您生成 {symbol} 專業分析儀表板...')
    
    try:
        # 抓取資料 (取 60 天確保指標計算準確)
        stock = yf.Ticker(symbol)
        df = stock.history(period='3mo')
        
        if df.empty:
            await status_msg.edit(content=f'❌ 找不到代號 {symbol} 的資料。')
            return

        # --- 技術指標計算 ---
        df['MA5'] = ta.sma(df['Close'], length=5)
        df['MA20'] = ta.sma(df['Close'], length=20)
        df['RSI'] = ta.rsi(df['Close'], length=14)
        macd = ta.macd(df['Close'])
        df = pd.concat([df, macd], axis=1)
        
        # 取得最新數值
        latest = df.iloc[-1]
        prev_close = df.iloc[-2]['Close']
        change_pct = ((latest['Close'] - prev_close) / prev_close) * 100
        
        # MACD 狀態判斷
        macd_val = latest['MACD_12_26_9']
        signal_val = latest['MACDs_12_26_9']
        macd_status = "金叉 🚀" if macd_val > signal_val else "死叉 ⚠️"
        
        # --- 繪圖設定 (Premium Dark Dashboard) ---
        plt.style.use('dark_background')
        plt.rcParams['font.sans-serif'] = ['Heiti TC', 'PingFang TC', 'Microsoft JhengHei', 'Arial Unicode MS', 'sans-serif']
        plt.rcParams['axes.unicode_minus'] = False
        BG_COLOR = '#121212'
        CARD_BG = '#1e1e1e'
        VALUE_BOX_BG = '#0a0a0a'
        LABEL_COLOR = '#aaaaaa'
        VALUE_COLOR = '#ffffff'
        CYAN = '#00e5ff'
        YELLOW = '#ffea00'
        MAGENTA = '#ff00ff'
        UP_COLOR = '#00c853'
        DOWN_COLOR = '#ff1744'

        fig = plt.figure(figsize=(12, 10.5), facecolor=BG_COLOR)
        # 增加頂部間距給數據卡區
        gs = gridspec.GridSpec(3, 1, height_ratios=[1.3, 3, 1], hspace=0.4)
        
        # --- TOP: 數據卡區域 ---
        ax_card = fig.add_subplot(gs[0])
        ax_card.set_axis_off()
        
        def draw_card(x, y, w, h, label, value, val_color='white'):
            # 外部背景卡片
            rect = patches.FancyBboxPatch(
                (x, y), w, h,
                boxstyle="round,pad=0.01",
                facecolor=CARD_BG, edgecolor='#333333',
                linewidth=0.8,
                transform=ax_card.transAxes, clip_on=False
            )
            ax_card.add_patch(rect)
            
            # 標籤文字 (左上角)
            ax_card.text(x + 0.02, y + h - 0.08, label, color=LABEL_COLOR, 
                         fontsize=11, ha='left', transform=ax_card.transAxes)
            
            # 數值強調框 (深色背景)
            val_h = h * 0.5
            val_rect = patches.FancyBboxPatch(
                (x + 0.015, y + 0.03), w - 0.03, val_h,
                boxstyle="round,pad=0.01",
                facecolor=VALUE_BOX_BG,
                transform=ax_card.transAxes, clip_on=False
            )
            ax_card.add_patch(val_rect)
            
            # 數值文字
            ax_card.text(x + w/2, y + val_h/2 + 0.03, value, color=val_color, 
                         fontsize=15, fontweight='bold', ha='center', va='center', transform=ax_card.transAxes)

        # 標題 (第一行)
        ax_card.text(0.0, 0.95, f'📈 {symbol}', color='white', fontsize=26, fontweight='bold', transform=ax_card.transAxes)
        
        # 第二行卡片 (橫跨三欄)
        cw = 0.31 # Card width
        ch = 0.38 # Card height
        draw_card(0.0, 0.45, cw, ch, "現價", f"{latest['Close']:.0f}")
        draw_card(0.345, 0.45, cw, ch, "今日", f"{change_pct:+.2f}%", DOWN_COLOR if change_pct < 0 else UP_COLOR)
        draw_card(0.69, 0.45, cw, ch, "RSI", f"{latest['RSI']:.1f}")
        
        # 第三行卡片
        draw_card(0.0, 0.0, cw, ch, "MA5/20", f"{latest['MA5']:.0f} / {latest['MA20']:.0f}")
        draw_card(0.345, 0.0, cw, ch, "量能", f"{(latest['Volume']/df['Volume'].mean()):.1f}x")
        draw_card(0.69, 0.0, cw, ch, "MACD", macd_status, 'orange' if "死叉" in macd_status else UP_COLOR)

        # --- MIDDLE: 價格走勢圖 ---
        ax_price = fig.add_subplot(gs[1])
        ax_price.set_facecolor(BG_COLOR)
        
        # 繪製線條
        ax_price.plot(df.index, df['Close'], color=CYAN, label='Close', linewidth=2.5)
        ax_price.plot(df.index, df['MA5'], color=YELLOW, label='MA5', linestyle='--', linewidth=1.2, alpha=0.9)
        ax_price.plot(df.index, df['MA20'], color=MAGENTA, label='MA20', linestyle='--', linewidth=1.2, alpha=0.9)
        
        # MA 交叉陰影填滿
        # 基於 MA 交叉改變色調
        ax_price.fill_between(df.index, df['MA5'], df['MA20'], 
                             where=(df['MA5'] >= df['MA20']), 
                             interpolate=True, color=CYAN, alpha=0.15)
        ax_price.fill_between(df.index, df['MA5'], df['MA20'], 
                             where=(df['MA5'] < df['MA20']), 
                             interpolate=True, color=MAGENTA, alpha=0.1)
        
        # 標題與網格
        ax_price.set_title(f'{symbol} 走勢圖', color='white', loc='left', fontsize=14, pad=10)
        ax_price.grid(True, color='#333333', linestyle='-', linewidth=0.5, alpha=0.8)
        ax_price.legend(loc='upper left', frameon=False, fontsize=10)
        
        # 座標軸刻度優化
        ax_price.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
        ax_price.xaxis.set_major_locator(mdates.DayLocator(interval=14)) # 每兩週顯示一次
        
        # 為了滿足用戶對特定刻度的期望，我們讓 Y 軸更整齊 (但仍需動態適應量級)
        ax_price.yaxis.set_major_locator(plt.MaxNLocator(integer=True, nbins=8))
        ax_price.tick_params(colors='#888888', labelsize=9)

        # --- BOTTOM: 成交量圖 ---
        ax_vol = fig.add_subplot(gs[2], sharex=ax_price)
        ax_vol.set_facecolor(BG_COLOR)
        
        # 條形圖顏色與漲跌連動
        v_colors = [UP_COLOR if c >= o else DOWN_COLOR for c, o in zip(df['Close'], df['Open'])]
        ax_vol.bar(df.index, df['Volume'], color=v_colors, alpha=0.8, width=0.6)
        
        # 網格與刻度
        ax_vol.grid(True, color='#333333', linestyle='-', linewidth=0.5, alpha=0.5)
        ax_vol.yaxis.set_major_locator(plt.MaxNLocator(nbins=4)) # 顯示約 4 個刻度
        ax_vol.tick_params(colors='#888888', labelsize=9)
        
        # 隱藏價格圖的 X 軸標籤
        plt.setp(ax_price.get_xticklabels(), visible=False)

        # 輸出處理
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=120, facecolor=BG_COLOR, bbox_inches='tight')
        buf.seek(0)
        plt.close(fig)

        file = discord.File(buf, filename=f'{symbol}_dashboard.png')
        await status_msg.delete()
        await ctx.send(file=file)

    except Exception as e:
        await ctx.send(f'❌ 儀表板生成失敗：{str(e)}')

# 4. 啟動機器人
if __name__ == "__main__":
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("錯誤：找不到 DISCORD_TOKEN，請檢查 .env 檔案。")