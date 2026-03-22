import discord
import os
import yfinance as yf
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as patches
import pandas as pd
import pandas_ta as ta
import io
import asyncio
from matplotlib import dates as mdates
from discord.ext import commands
from discord import ui
from dotenv import load_dotenv

# 1. 載入環境變數
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

# 2. 設定機器人權限
intents = discord.Intents.default()
intents.message_content = True 
bot = commands.Bot(command_prefix='!', intents=intents)

# --- 核心繪圖邏輯 (封裝成通用函數) ---
async def generate_stock_dashboard(symbol: str):
    symbol = symbol.upper()
    try:
        # 抓取資料 (確保 3個月 數據)
        stock = yf.Ticker(symbol)
        df = stock.history(period='3mo')
        
        if df.empty:
            return None, f'❌ 找不到代號 {symbol} 的資料。'

        # 技術指標計算
        df['MA5'] = ta.sma(df['Close'], length=5)
        df['MA20'] = ta.sma(df['Close'], length=20)
        df['RSI'] = ta.rsi(df['Close'], length=14)
        macd = ta.macd(df['Close'])
        df = pd.concat([df, macd], axis=1)
        
        latest = df.iloc[-1]
        prev_close = df.iloc[-2]['Close']
        change_pct = ((latest['Close'] - prev_close) / prev_close) * 100
        
        macd_val = latest['MACD_12_26_9']
        signal_val = latest['MACDs_12_26_9']
        macd_status = "金叉 🚀" if macd_val > signal_val else "死叉 ⚠️"
        
        # 繪圖樣式設定 (相容廣泛系統)
        plt.style.use('dark_background')
        plt.rcParams['font.sans-serif'] = ['Heiti TC', 'PingFang TC', 'Microsoft JhengHei', 'Arial Unicode MS', 'sans-serif']
        plt.rcParams['axes.unicode_minus'] = False
        
        BG_COLOR = '#121212'
        CARD_BG = '#1e1e1e'
        VALUE_BOX_BG = '#0a0a0a'
        LABEL_COLOR = '#aaaaaa'
        CYAN, YELLOW, MAGENTA = '#00e5ff', '#ffea00', '#ff00ff'
        UP_COLOR, DOWN_COLOR = '#00c853', '#ff1744'

        fig = plt.figure(figsize=(12, 10.5), facecolor=BG_COLOR)
        gs = gridspec.GridSpec(3, 1, height_ratios=[1.3, 3, 1], hspace=0.4)
        
        # --- TOP: 數據卡區域 ---
        ax_card = fig.add_subplot(gs[0])
        ax_card.set_axis_off()
        
        def draw_card(x, y, w, h, label, value, val_color='white'):
            ax_card.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01", facecolor=CARD_BG, edgecolor='#333333', linewidth=0.8, transform=ax_card.transAxes, clip_on=False))
            ax_card.text(x + 0.02, y + h - 0.08, label, color=LABEL_COLOR, fontsize=11, ha='left', transform=ax_card.transAxes)
            val_h = h * 0.5
            ax_card.add_patch(patches.FancyBboxPatch((x + 0.015, y + 0.03), w - 0.03, val_h, boxstyle="round,pad=0.01", facecolor=VALUE_BOX_BG, transform=ax_card.transAxes, clip_on=False))
            ax_card.text(x + w/2, y + val_h/2 + 0.03, value, color=val_color, fontsize=15, fontweight='bold', ha='center', va='center', transform=ax_card.transAxes)

        ax_card.text(0.0, 0.95, f'📈 {symbol}', color='white', fontsize=26, fontweight='bold', transform=ax_card.transAxes)
        cw, ch = 0.31, 0.38
        draw_card(0.0, 0.45, cw, ch, "現價", f"{latest['Close']:.0f}")
        draw_card(0.345, 0.45, cw, ch, "今日", f"{change_pct:+.2f}%", DOWN_COLOR if change_pct < 0 else UP_COLOR)
        draw_card(0.69, 0.45, cw, ch, "RSI", f"{latest['RSI']:.1f}")
        draw_card(0.0, 0.0, cw, ch, "MA5/20", f"{latest['MA5']:.0f} / {latest['MA20']:.0f}")
        draw_card(0.345, 0.0, cw, ch, "量能", f"{(latest['Volume']/df['Volume'].mean()):.1f}x")
        draw_card(0.69, 0.0, cw, ch, "MACD", macd_status, 'orange' if "死叉" in macd_status else UP_COLOR)

        # --- MIDDLE: 價格走勢圖 ---
        ax_price = fig.add_subplot(gs[1])
        ax_price.set_facecolor(BG_COLOR)
        ax_price.plot(df.index, df['Close'], color=CYAN, label='Close', linewidth=2.5)
        ax_price.plot(df.index, df['MA5'], color=YELLOW, label='MA5', linestyle='--', linewidth=1.2, alpha=0.9)
        ax_price.plot(df.index, df['MA20'], color=MAGENTA, label='MA20', linestyle='--', linewidth=1.2, alpha=0.9)
        ax_price.fill_between(df.index, df['MA5'], df['MA20'], where=(df['MA5'] >= df['MA20']), interpolate=True, color=CYAN, alpha=0.15)
        ax_price.fill_between(df.index, df['MA5'], df['MA20'], where=(df['MA5'] < df['MA20']), interpolate=True, color=MAGENTA, alpha=0.1)
        ax_price.set_title(f'{symbol} 走勢圖', color='white', loc='left', fontsize=14, pad=10)
        ax_price.grid(True, color='#333333', linewidth=0.5, alpha=0.8)
        ax_price.legend(loc='upper left', frameon=False, fontsize=10)
        ax_price.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
        ax_price.xaxis.set_major_locator(mdates.DayLocator(interval=14))
        ax_price.yaxis.set_major_locator(plt.MaxNLocator(integer=True, nbins=8))
        ax_price.tick_params(colors='#888888', labelsize=9)

        # --- BOTTOM: 成交量圖 ---
        ax_vol = fig.add_subplot(gs[2], sharex=ax_price)
        ax_vol.set_facecolor(BG_COLOR)
        v_colors = [UP_COLOR if c >= o else DOWN_COLOR for c, o in zip(df['Close'], df['Open'])]
        ax_vol.bar(df.index, df['Volume'], color=v_colors, alpha=0.8, width=0.6)
        ax_vol.grid(True, color='#333333', linewidth=0.5, alpha=0.5)
        ax_vol.yaxis.set_major_locator(plt.MaxNLocator(nbins=4))
        ax_vol.tick_params(colors='#888888', labelsize=9)
        plt.setp(ax_price.get_xticklabels(), visible=False)

        # 輸出記憶體無痕繪圖
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=120, facecolor=BG_COLOR, bbox_inches='tight')
        buf.seek(0)
        plt.close(fig)
        
        return discord.File(buf, filename=f'{symbol}_dashboard.png'), None
    except Exception as e:
        return None, f'❌ 發生錯誤：{str(e)}'

# --- 互動介面組件 ---
class StockModal(ui.Modal, title='🔍 輸入股票代號'):
    symbol_input = ui.TextInput(label='股票代號 (如: 2330.TW, AAPL, NVDA)', placeholder='請輸入代號...', required=True)

    async def on_submit(self, interaction: discord.Interaction):
        # 因為畫圖耗時，先回覆狀態
        await interaction.response.send_message(f'正在為您生成 {self.symbol_input.value} 的專業儀表板...', ephemeral=True)
        file, error = await generate_stock_dashboard(self.symbol_input.value)
        if error:
            await interaction.followup.send(error, ephemeral=True)
        else:
            await interaction.followup.send(file=file)

class DashboardView(ui.View):
    def __init__(self):
        super().__init__(timeout=None) # 永不過期
    
    @ui.button(label='大盤走勢 (0050)', style=discord.ButtonStyle.primary, custom_id='btn_0050')
    async def btn_0050(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.defer() # 告知 Discord 正處理中，避免互動失敗
        file, error = await generate_stock_dashboard('0050.TW')
        if error: await interaction.followup.send(error, ephemeral=True)
        else: await interaction.followup.send(file=file)

    @ui.button(label='護國神山 (2330)', style=discord.ButtonStyle.success, custom_id='btn_2330')
    async def btn_2330(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.defer()
        file, error = await generate_stock_dashboard('2330.TW')
        if error: await interaction.followup.send(error, ephemeral=True)
        else: await interaction.followup.send(file=file)

    @ui.button(label='🔍 自訂股票', style=discord.ButtonStyle.secondary, custom_id='btn_custom')
    async def btn_custom(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(StockModal())

    @ui.button(label='⚡ 菁英機會掃描', style=discord.ButtonStyle.secondary, custom_id='btn_scan')
    async def btn_scan(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.defer() # 進入長時處理
        
        # 菁英掃描名單
        scan_list = [
            '2330.TW', '2317.TW', '2454.TW', '2308.TW', '2382.TW', 
            '2881.TW', '2882.TW', '2412.TW', '2886.TW', '2303.TW', 
            '1301.TW', '2603.TW', '2609.TW', '2409.TW', '3481.TW', 
            '2891.TW', '2884.TW', '3711.TW', '2357.TW', '2379.TW'
        ]
        
        qualified_stocks = []
        
        for symbol in scan_list:
            try:
                stock = yf.Ticker(symbol)
                df = stock.history(period='1mo')
                if df.empty or len(df) < 5: continue
                
                # 指標計算
                df['MA5'] = ta.sma(df['Close'], length=5)
                df['RSI'] = ta.rsi(df['Close'], length=14)
                
                latest = df.iloc[-1]
                prev_close = df.iloc[-2]['Close']
                change_pct = ((latest['Close'] - prev_close) / prev_close) * 100
                
                # --- 放寬篩選邏輯 (確保盤後或低波動日也有內容) ---
                # 只要漲幅 > 0% 且 RSI > 45 (中性偏多) 或 價格穩定在MA5之上
                if (change_pct > 0) and (latest['RSI'] > 45 or latest['Close'] > latest['MA5']):
                    qualified_stocks.append({
                        'symbol': symbol,
                        'price': latest['Close'],
                        'change': change_pct,
                        'rsi': latest['RSI']
                    })
                await asyncio.sleep(0.1)
            except: continue

        if not qualified_stocks:
            # 輔助提示：如果真的都跌，顯示前三名「相對抗跌」的
            await interaction.followup.send('⚠️ 目前市場波動較弱，菁英股無明顯強勢訊號。', ephemeral=True)
            return

        # 排序：按漲幅排序取前 8 名
        qualified_stocks.sort(key=lambda x: x['change'], reverse=True)

        embed = discord.Embed(
            title="⚡ 菁英機會掃描結果", 
            description="根據以下指標篩選出的相對強勢個股：\n🔹 漲幅 > 0%  🔹 RSI > 45 或 站上 MA5", 
            color=0xffd700
        )
        
        for s in qualified_stocks[:8]:
            emoji = "🚀" if s['change'] > 1.0 else "📈"
            embed.add_field(
                name=f"{emoji} {s['symbol']}", 
                value=f"價格：`{s['price']:.1f}`\n漲幅：`{s['change']:+.2f}%`", 
                inline=True
            )
        
        embed.set_footer(text="數據更新：台北時間 盤後統計 | 投資有風險請審慎評估")
        await interaction.followup.send(embed=embed)

# --- 指令與事件 ---
@bot.event
async def on_ready():
    print(f'機器人名稱：{bot.user}\n系統介面已準備就緒，可以使用 !start 指令。')

@bot.command()
async def start(ctx):
    embed = discord.Embed(
        title="📊 歡迎使用 AI 理財儀表板",
        description="請點擊下方按鈕以獲取即時股票分析與專業圖表走勢。",
        color=0x00e5ff
    )
    embed.add_field(name="快速查詢", value="0050：台灣大盤走勢\n2330：台積電行情", inline=True)
    embed.add_field(name="進階功能", value="🔍 自訂：輸入股票代號\n⚡ 掃描：菁英機會篩選", inline=True)
    embed.set_footer(text="數據來源：Yahoo Finance | Powered by GDG Bot Workshop")
    
    await ctx.send(embed=embed, view=DashboardView())

# 啟動
if __name__ == "__main__":
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("錯誤：找不到 DISCORD_TOKEN，請檢查 .env 檔案。")
