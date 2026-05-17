import streamlit as st
import yaml
import json
import os
import pandas as pd
import plotly.express as px

# ページ設定
st.set_page_config(
    page_title="AI-Driven Investment Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

def load_yaml(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except Exception as e:
        st.error(f"Failed to load {filepath}: {e}")
        return {}

def load_json(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Failed to load {filepath}: {e}")
        return {}

# テーマと戦略・ポートフォリオの読み込み
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
THEME_PATH = os.path.join(os.path.dirname(__file__), 'dashboard_theme.yaml')
STRATEGY_PATH = os.path.join(BASE_DIR, 'config', 'strategy_rules.yaml')
PORTFOLIO_SUMMARY_PATH = os.path.join(BASE_DIR, 'src', 'service', 'collectors', 'moneyforward-login', 'portfolio_summary.json')

theme = load_yaml(THEME_PATH).get('theme', {})
strategy = load_yaml(STRATEGY_PATH)
portfolio_data = load_json(PORTFOLIO_SUMMARY_PATH)

# ポートフォリオの集計
totals = portfolio_data.get('totals', {})
total_valuation = (
    totals.get("stock_spot_domestic", 0) + 
    totals.get("stock_spot_us", 0) + 
    totals.get("stock_margin", 0) + 
    totals.get("investment_trust", 0) + 
    totals.get("cash", 0) + 
    totals.get("crypto", 0)
)
total_pl = (
    totals.get("stock_spot_domestic_pl", 0) + 
    totals.get("stock_spot_us_pl", 0) + 
    totals.get("investment_trust_pl", 0)
)
cash_ratio = (totals.get("cash", 0) / total_valuation) * 100 if total_valuation > 0 else 0


# --- CSS 注入 (Futuristic 3D Glassmorphism) ---
if theme:
    colors = theme.get('colors', {})
    effects = theme.get('effects', {})
    
    custom_css = f"""
    <style>
    /* アプリ全体の背景 */
    .stApp {{
        background: linear-gradient(135deg, {colors.get('background', '#0f172a')} 0%, #000000 100%);
        color: {colors.get('text_main', '#f8fafc')};
        font-family: {theme.get('typography', {}).get('font_family', 'sans-serif')};
    }}
    
    /* ヘッダーの非表示化（スッキリ見せるため） */
    header {{
        background: transparent !important;
    }}
    
    /* グラスモーフィズム・カード（3D感） */
    .glass-card {{
        background: {colors.get('surface', 'rgba(30, 41, 59, 0.7)')};
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: {effects.get('border', '1px solid rgba(255, 255, 255, 0.1)')};
        border-radius: {effects.get('border_radius', '16px')};
        box-shadow: {effects.get('box_shadow', '0 8px 32px 0 rgba(0, 0, 0, 0.37)')};
        padding: 20px;
        margin-bottom: 20px;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }}
    .glass-card:hover {{
        transform: translateY(-5px);
        box-shadow: 0 12px 40px 0 rgba(59, 130, 246, 0.3);
        border-color: rgba(255, 255, 255, 0.2);
    }}
    
    /* 3D Heatmap Tiles */
    .heatmap-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
        gap: 20px;
        margin-top: 15px;
    }}
    
    .heatmap-tile {{
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9));
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.4), inset 0 1px 1px rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.05);
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        position: relative;
        overflow: hidden;
    }}
    
    .heatmap-tile::before {{
        content: '';
        position: absolute;
        top: 0; left: 0; width: 4px; height: 100%;
        background: var(--tile-color, #94a3b8);
        box-shadow: 0 0 10px var(--tile-color, #94a3b8);
    }}
    
    .heatmap-tile:hover {{
        transform: translateY(-6px) scale(1.02);
        box-shadow: 0 15px 35px rgba(0,0,0,0.5), 0 0 20px var(--tile-color, rgba(255,255,255,0.2));
        border-color: rgba(255, 255, 255, 0.15);
        z-index: 10;
    }}
    
    .tile-header {{
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 12px;
    }}
    
    .tile-title {{
        font-size: 1.05em;
        font-weight: 700;
        color: #f8fafc;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        max-width: 65%;
    }}
    
    .tile-title a {{
        color: #f8fafc !important;
    }}
    
    .tile-title a:hover {{
        color: #3b82f6 !important;
    }}
    
    .tile-category {{
        font-size: 0.7em;
        background: rgba(255, 255, 255, 0.1);
        padding: 4px 8px;
        border-radius: 12px;
        color: #cbd5e1;
        letter-spacing: 0.5px;
        white-space: nowrap;
    }}
    
    .tile-val-label {{
        font-size: 0.8em;
        color: #94a3b8;
        margin-bottom: 2px;
    }}
    
    .tile-val {{
        font-size: 1.25em;
        font-weight: 600;
        color: #e2e8f0;
        text-shadow: 0 2px 4px rgba(0,0,0,0.5);
    }}
    
    .tile-pl {{
        font-size: 1.15em;
        font-weight: 700;
        margin-top: 10px;
        text-align: right;
        text-shadow: 0 0 10px rgba(0,0,0,0.5);
    }}
    
    /* 見出し装飾 */
    h1, h2, h3 {{
        color: {colors.get('text_main', '#f8fafc')} !important;
        font-weight: {theme.get('typography', {}).get('heading_weight', '700')} !important;
    }}
    
    /* プログレスバーのカスタマイズ */
    .stProgress > div > div > div > div {{
        background-image: linear-gradient(90deg, {colors.get('primary', '#3b82f6')}, {colors.get('success', '#10b981')});
    }}
    
    /* リンクの装飾 */
    a {{
        color: {colors.get('primary', '#3b82f6')};
        text-decoration: none;
    }}
    a:hover {{
        text-decoration: underline;
    }}
    
    /* 強調テキスト */
    .text-success {{ color: {colors.get('success', '#10b981')}; font-weight: bold; }}
    .text-danger {{ color: {colors.get('danger', '#ef4444')}; font-weight: bold; }}
    .text-warning {{ color: {colors.get('warning', '#f59e0b')}; font-weight: bold; }}
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)


# --- タイトル ---
st.title("🌐 AI-Driven Investment Dashboard")
st.markdown("<p style='color: #94a3b8;'>最先端のAI市場センチメント分析と長期戦略に基づいた統合ポートフォリオ管理</p>", unsafe_allow_html=True)

# --- 1. サマリーメトリクス (Top Section) ---
st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("総資産額", f"¥{total_valuation:,.0f}")
with col2:
    sign = "+" if total_pl >= 0 else ""
    st.metric("含み損益", f"{sign}¥{total_pl:,.0f}")
with col3:
    st.metric("AI市場センチメント", "Bullish 🟢", "Score: +0.75")
with col4:
    st.metric("現金比率", f"{cash_ratio:.1f}%")
st.markdown("</div>", unsafe_allow_html=True)

# --- 1.2 資産アロケーション (Asset Allocation) ---
st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
st.subheader("🥧 資産アロケーション（割合・評価損益）")

# Asset Allocation values from totals and holdings
current_commodity_val = 0
current_commodity_pl = 0
for item in portfolio_data.get("holdings", {}).get("stock_spot_domestic", []):
    name = item.get("name", "")
    if "金" in name or "銀" in name or "プラチナ" in name or "コモディティ" in name:
        current_commodity_val += item.get("valuation", 0)
        current_commodity_pl += item.get("pl", 0)

domestic_val = totals.get("stock_spot_domestic", 0) - current_commodity_val
domestic_pl = totals.get("stock_spot_domestic_pl", 0) - current_commodity_pl

asset_allocation = {
    "米国株": {"val": totals.get("stock_spot_us", 0), "pl": totals.get("stock_spot_us_pl", 0), "color": "#3b82f6"},
    "日本株": {"val": domestic_val, "pl": domestic_pl, "color": "#ef4444"},
    "投資信託": {"val": totals.get("investment_trust", 0), "pl": totals.get("investment_trust_pl", 0), "color": "#10b981"},
    "コモディティ": {"val": current_commodity_val, "pl": current_commodity_pl, "color": "#f59e0b"},
    "信用取引": {"val": totals.get("stock_margin", 0), "pl": 0, "color": "#ec4899"},
    "暗号資産": {"val": totals.get("crypto", 0), "pl": 0, "color": "#8b5cf6"},
    "現金・預金": {"val": totals.get("cash", 0), "pl": 0, "color": "#0ea5e9"}
}

total_alloc = sum(v["val"] for v in asset_allocation.values())

cards_html = "<div style='display: flex; flex-wrap: wrap; gap: 15px; margin-bottom: 20px;'>"
for name, data in asset_allocation.items():
    if data["val"] == 0 and data["pl"] == 0: continue
    pct = (data["val"] / total_alloc) * 100 if total_alloc > 0 else 0
    if (data["val"] - data["pl"]) > 0:
        pl_pct = (data["pl"] / (data["val"] - data["pl"])) * 100
    else:
        pl_pct = 0
    
    pl_color = "#10b981" if data["pl"] >= 0 else "#ef4444"
    pl_sign = "+" if data["pl"] > 0 else ""
    
    if name in ["現金・預金", "暗号資産", "信用取引"]:
        pl_str = f"<div style='color:{asset_allocation[name]['color']}; font-size:1.1em; font-weight:bold; margin-bottom:10px;'>({pct:.1f}%)</div><div style='font-size:0.85em; margin-top:5px;'>&nbsp;</div>"
    else:
        pl_str = f"<div style='color:{asset_allocation[name]['color']}; font-size:1.1em; font-weight:bold; margin-bottom:10px;'>({pct:.1f}%)</div><div style='color:{pl_color}; font-size:0.85em; margin-top:5px;'>{pl_sign}{data['pl']:,} 円 ({pl_sign}{pl_pct:.1f}%)</div>"
        
    cards_html += f"""
    <div style='background: rgba(30,41,59,0.5); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 15px; width: calc(25% - 12px); min-width: 150px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.1);'>
        <div style='color: #94a3b8; font-size: 0.9em; margin-bottom: 8px;'>{name}</div>
        <div style='color: {data["color"]}; font-size: 1.5em; font-weight: bold; margin-bottom: 4px;'>{data["val"]:,} 円</div>
        {pl_str}
    </div>
    """
cards_html += "</div>"
st.markdown(cards_html, unsafe_allow_html=True)

df_alloc = pd.DataFrame([{"Asset": k, "Value": v["val"], "Color": v["color"]} for k, v in asset_allocation.items() if v["val"] > 0])
if not df_alloc.empty:
    fig_donut = px.pie(
        df_alloc, values="Value", names="Asset", hole=0.6,
        color="Asset", color_discrete_map={k: v["color"] for k,v in asset_allocation.items()}
    )
    fig_donut.update_traces(textposition='none', hovertemplate="<b>%{label}</b><br>¥%{value:,.0f} (%{percent})")
    fig_donut.update_layout(
        showlegend=True, 
        paper_bgcolor="rgba(0,0,0,0)", 
        plot_bgcolor="rgba(0,0,0,0)", 
        margin=dict(t=10, b=10, l=10, r=10),
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.0, font=dict(color="#e2e8f0"))
    )
    st.plotly_chart(fig_donut, use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)


# --- 1.5 資産推移グラフ ---
st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
st.subheader("📈 資産推移グラフ")
history_file = os.path.join(BASE_DIR, "src", "service", "collectors", "moneyforward-login", "portfolio_history.json")
if os.path.exists(history_file):
    try:
        with open(history_file, "r") as f:
            history_data = json.load(f)
        if history_data:
            df_hist = pd.DataFrame(history_data)
            df_hist["date"] = pd.to_datetime(df_hist["date"])
            
            # Top Line Chart (Total Assets)
            fig_line = px.line(
                df_hist, x="date", y="total_assets", markers=True,
                labels={"total_assets": "総資産額 (円)", "date": "日付"}
            )
            fig_line.update_traces(line=dict(color="#0ea5e9", width=2), marker=dict(size=4, color="#0ea5e9"), hovertemplate="¥%{y:,.0f}")
            fig_line.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e2e8f0"), margin=dict(t=10, l=10, r=10, b=0),
                xaxis=dict(showgrid=False, title="", showticklabels=False), 
                yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.1)", title=""),
                hovermode="x unified", height=250
            )
            st.plotly_chart(fig_line, use_container_width=True)
            
            # Bottom Stacked Bar Chart (Composition)
            value_vars = [col for col in ["us", "trust", "domestic", "commodity", "cash", "crypto", "margin"] if col in df_hist.columns]
            df_melt = df_hist.melt(id_vars=["date"], value_vars=value_vars, var_name="Asset", value_name="Value")
            
            asset_map = {"domestic": "日本株", "us": "米国株", "trust": "投資信託", "commodity": "コモディティ", "cash": "現金・預金", "crypto": "暗号資産", "margin": "信用取引"}
            df_melt["Asset"] = df_melt["Asset"].map(asset_map)
            
            fig_bar = px.bar(
                df_melt, x="date", y="Value", color="Asset",
                color_discrete_map={k: v["color"] for k,v in asset_allocation.items()},
                labels={"Value": "評価額 (円)", "date": "日付"}
            )
            fig_bar.update_layout(
                barmode="stack", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e2e8f0"), margin=dict(t=0, l=10, r=10, b=10),
                xaxis=dict(showgrid=False, title="", tickangle=45), 
                yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.1)", title=""),
                hovermode="x unified", height=350,
                legend=dict(orientation="h", yanchor="bottom", y=1.05, xanchor="center", x=0.5, title="")
            )
            fig_bar.update_traces(marker_line_width=0, hovertemplate="%{label}<br>¥%{y:,.0f}")
            st.plotly_chart(fig_bar, use_container_width=True)
            
    except Exception as e:
        st.warning(f"資産推移データの読み込みに失敗しました: {e}")
else:
    st.info("資産推移データが見つかりません。")
st.markdown("</div>", unsafe_allow_html=True)


# --- 2. 2026年目標進捗 (Left Column) & アラート (Right Column) ---
col_left, col_right = st.columns([1.5, 1])

with col_left:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("🎯 2026年 目標進捗状況")
    
    # 資産クラスごとに現在値を推計
    # （※コモディティは日本株の一部として入っているが、名前から推測するか、ここではモックとして固定または簡易集計）
    # portfolio_summary.jsonの情報をベースに分類
    current_assets = {
        "投資信託": totals.get("investment_trust", 0),
        "米国株": totals.get("stock_spot_us", 0),
        "現金": totals.get("cash", 0),
        "日本株": totals.get("stock_spot_domestic", 0) # コモディティETFも日本株として計算されているため
    }
    
    # コモディティ（純金、純銀など）を日本株から分離する簡易ロジック
    commodity_val = 0
    domestic_val = current_assets["日本株"]
    for item in portfolio_data.get("holdings", {}).get("stock_spot_domestic", []):
        name = item.get("name", "")
        if "金" in name or "銀" in name or "プラチナ" in name or "コモディティ" in name:
            commodity_val += item.get("valuation", 0)
    
    current_assets["コモディティ"] = commodity_val
    current_assets["日本株"] -= commodity_val # コモディティ分を引く
    
    targets = strategy.get('targets', {}).get('assets', [])
    for tgt in targets:
        name = tgt['name']
        target_amt = tgt['target_amount']
        current_amt = current_assets.get(name, 0)
        progress = min(current_amt / target_amt, 1.0) if target_amt > 0 else 1.0
        
        st.markdown(f"**{name}**")
        st.markdown(f"<span style='color: #94a3b8;'>¥{current_amt:,.0f} / ¥{target_amt:,.0f} ({progress*100:.1f}%)</span>", unsafe_allow_html=True)
        st.progress(progress)
    st.markdown("</div>", unsafe_allow_html=True)

with col_right:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("🔔 注目シグナル & 変動アラート")
    alert_col1, alert_col2, alert_col3 = st.columns(3)
    
    with alert_col1:
        st.info("[NVDA] +5.2% : [次世代AIチップの需要予測上方修正](https://news.google.com/search?q=NVDA+AI&hl=ja&gl=JP&ceid=JP:ja)")
    with alert_col2:
        st.error("[PLTR] -4.5% : [利益確定売りと目標株価引き下げ](https://news.google.com/search?q=PLTR&hl=ja&gl=JP&ceid=JP:ja)")
    with alert_col3:
        st.warning("[Macro] : [中東情勢緊迫化による資金流入](https://news.google.com/search?q=中東情勢+原油&hl=ja&gl=JP&ceid=JP:ja)")
        
    st.markdown("---")
    
    # 📰 マーケット・インサイト (AI抽出)
    st.subheader("📰 マーケット・インサイト (AI抽出ニュース)")
    
    try:
        import sys, os
        sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
        from src.service.collectors.news.market_news import fetch_trending_news, fetch_earnings_news, fetch_expected_stocks, fetch_ipo_news
        
        @st.cache_data(ttl=3600)
        def get_all_insights():
            return {
                "trending": fetch_trending_news(),
                "earnings": fetch_earnings_news(),
                "expected": fetch_expected_stocks(),
                "ipo": fetch_ipo_news()
            }
        
        insights = get_all_insights()
        
        col_news1, col_news2 = st.columns(2)
        with col_news1:
            with st.expander("🔥 注目されているニュース", expanded=True):
                for n in insights["trending"]:
                    st.markdown(f"- [{n['title']}]({n['url']}) <span style='color:#64748b;font-size:0.8em;'>{n['date']}</span>", unsafe_allow_html=True)
            with st.expander("📈 今週上がりそうな銘柄10個"):
                for n in insights["expected"]:
                    st.markdown(f"- [{n['title']}]({n['url']}) <span style='color:#64748b;font-size:0.8em;'>{n['date']}</span>", unsafe_allow_html=True)
        with col_news2:
            with st.expander("💰 好決算銘柄リスト", expanded=True):
                for n in insights["earnings"]:
                    st.markdown(f"- [{n['title']}]({n['url']}) <span style='color:#64748b;font-size:0.8em;'>{n['date']}</span>", unsafe_allow_html=True)
            with st.expander("🚀 IPO銘柄"):
                for n in insights["ipo"]:
                    st.markdown(f"- [{n['title']}]({n['url']}) <span style='color:#64748b;font-size:0.8em;'>{n['date']}</span>", unsafe_allow_html=True)
    except Exception as e:
        st.warning(f"ニュースの取得に失敗しました: {e}")
        
    st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("🤖 明日へのAIアクションプラン")
    st.info("**推奨アクション: コモディティの買い増し (Increase Commodity)**")
    st.markdown("<p style='font-size: 0.9em; color: #cbd5e1;'>コモディティの目標額に対し未達の状況です。金価格の上昇トレンドを考慮し、ETFの押し目買いを推奨します。</p>", unsafe_allow_html=True)
    st.markdown("<p style='font-size: 0.8em; color: #94a3b8;'>適用ルール: RULE_003 (インフレヘッジ継続積立)</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


# --- 3. ポートフォリオ内訳 (Bottom Section) ---
st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
st.subheader("📊 ポートフォリオの詳細ビュー")

# JSONからDataFrameを構築
import urllib.parse
import plotly.express as px
import plotly.graph_objects as go
rows = []
holdings_dict = portfolio_data.get('holdings', {})

# 銘柄名からコード(ティッカー)へのマッピング
TICKER_MAP = {
    "SPDRゴールド・シェア": "1326",
    "純金上場信託": "1540",
    "純プラチナ上場信託": "1541",
    "純銀上場信託": "1542",
    "日経平均ブル2倍": "1579",
    "東急不動産HD": "3289",
    "楽天グループ": "4755",
    "富士通": "6702",
    "ソニーグループ": "6758",
    "IHI": "7013",
    "三菱商事": "8058",
    "ジャパン・ホテル・リート": "8985",
    "ソフトバンク": "9434",
    "北海道電力": "9509",
    "東急建設": "1720",
    "四電工": "1939",
    "フィットイージー": "212A",
    "インフロニアHD": "5076",
    "SBIホールディングス": "8473",
    "テスラ": "TSLA",
    "エヌビディア": "NVDA",
    "スーパー・マイクロ・コンピューター": "SMCI",
    "パランティア・テクノロジーズ": "PLTR",
    "ASTスペースモバイル": "ASTS",
    "ソーファイ・テクノロジーズ": "SOFI",
    "オン・ホールディング": "ONON",
    "マーベル・テクノロジー・グループ": "MRVL",
    "ファイザー": "PFE",
    "サウンドハウンド・エーアイ": "SOUN",
    "アルファベット クラスA": "GOOGL",
    "コーマイニング": "CDE"
}

# 銘柄名からセクター(業界)へのマッピング
SECTOR_MAP = {
    "SPDRゴールド・シェア": "コモディティ",
    "純金上場信託": "コモディティ",
    "純プラチナ上場信託": "コモディティ",
    "純銀上場信託": "コモディティ",
    "日経平均ブル2倍": "インデックスETF",
    "東急不動産HD": "不動産",
    "楽天グループ": "情報・通信",
    "富士通": "情報・通信",
    "ソニーグループ": "電気機器",
    "IHI": "機械",
    "三菱商事": "卸売業",
    "ジャパン・ホテル・リート": "不動産",
    "ソフトバンク": "情報・通信",
    "北海道電力": "電気・ガス",
    "東急建設": "建設業",
    "四電工": "建設業",
    "フィットイージー": "サービス業",
    "インフロニアHD": "建設業",
    "SBIホールディングス": "証券・金融",
    "テスラ": "一般消費財(自動車)",
    "エヌビディア": "半導体",
    "スーパー・マイクロ・コンピューター": "ITハードウェア",
    "パランティア・テクノロジーズ": "ソフトウェア",
    "ASTスペースモバイル": "通信サービス",
    "ソーファイ・テクノロジーズ": "金融・フィンテック",
    "オン・ホールディング": "アパレル",
    "マーベル・テクノロジー・グループ": "半導体",
    "ファイザー": "ヘルスケア",
    "サウンドハウンド・エーアイ": "ソフトウェア",
    "アルファベット クラスA": "通信サービス",
    "コーマイニング": "素材・鉱業"
}

def calculate_pl_pct(val, pl):
    if val == 0 or (val - pl) <= 0:
        return 0
    return (pl / (val - pl)) * 100

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
from src.service.collectors.price.pts_fetcher import get_live_prices_batch
import urllib.parse

@st.cache_data(ttl=300)
def fetch_cached_pts(stock_tuples):
    return get_live_prices_batch(stock_tuples)

NOTES_PATH = os.path.join(BASE_DIR, "data", "stock_data", "strategy_notes.json")
notes_dict = {}
if os.path.exists(NOTES_PATH):
    with open(NOTES_PATH, "r", encoding="utf-8") as f:
        try:
            notes_dict = json.load(f)
        except:
            pass

def add_row(item, category_name, is_us=False, is_trust=False, pts_dict=None):
    if pts_dict is None: pts_dict = {}
    name = item.get('name')
    val = item.get('valuation', 0)
    pl = item.get('pl', 0)
    code = TICKER_MAP.get(name)
    sector = SECTOR_MAP.get(name, "その他")
    
    dod_pct, pts_pct, link_url = pts_dict.get(name, (0.0, 0.0, "#"))
    earnings = False # 決算日データは今後実装
    
    if is_trust:
        html_link = name
        sector = "投資信託"
        link_url = "#"
    else:
        if link_url == "#":
            if code:
                link_url = f"https://us.kabutan.jp/stocks/{code}" if is_us else f"https://kabutan.jp/stock/?code={code}"
            else:
                encoded_name = urllib.parse.quote_plus(name)
                link_url = f"https://us.kabutan.jp/search?q={encoded_name}" if is_us else f"https://kabutan.jp/search/?q={encoded_name}"
        html_link = f"<a href='{link_url}' target='_blank'>{name}</a>"
        
    note = notes_dict.get(name, {})
    
    rows.append({
        "銘柄名": html_link,
        "銘柄名_純粋": name,
        "ティッカー": code if code else name,
        "カテゴリ": category_name,
        "セクター": sector,
        "評価額 (円)": val,
        "含み損益 (円)": pl,
        "含み損益 (%)": calculate_pl_pct(val, pl),
        "前日比 (%)": dod_pct if not is_trust else 0.0,
        "PTS比 (%)": pts_pct if not is_trust else 0.0,
        "決算間近": earnings,
        "link_url": link_url,
        "コメント": note.get("コメント", ""),
        "目標価格": note.get("目標価格", ""),
        "損切り価格": note.get("損切り価格", "")
    })

# 事前にPTS取得用リストを作成
stock_list_for_pts = []
for item in holdings_dict.get('stock_spot_domestic', []) + holdings_dict.get('margin_stocks_detail', []):
    stock_list_for_pts.append((item.get('name'), TICKER_MAP.get(item.get('name')), False))
for item in holdings_dict.get('stock_spot_us', []):
    stock_list_for_pts.append((item.get('name'), TICKER_MAP.get(item.get('name')), True))

# キャッシュを使って高速に全件PTS取得
pts_data = fetch_cached_pts(tuple(stock_list_for_pts))

# 各カテゴリのループ
for item in holdings_dict.get('stock_spot_domestic', []):
    add_row(item, "日本株", is_us=False, pts_dict=pts_data)

for item in holdings_dict.get('margin_stocks_detail', []):
    add_row(item, "日本株", is_us=False, pts_dict=pts_data)

for item in holdings_dict.get('stock_spot_us', []):
    add_row(item, "米国株", is_us=True, pts_dict=pts_data)

for item in holdings_dict.get('investment_trust', []):
    add_row(item, "投資信託", is_trust=True, pts_dict=pts_data)

df = pd.DataFrame(rows)
if not df.empty:
    df = df.sort_values(by="評価額 (円)", ascending=False)
    
    st.markdown("<p style='margin-bottom: 5px; font-weight: bold;'>🎨 メイン指標の切り替え（ヒートマップ・カード連動）</p>", unsafe_allow_html=True)
    metric_mode = st.radio(
        "メイン指標", 
        ["全体の含み損益 (%)", "前日比 (1Day)"], 
        horizontal=True,
        label_visibility="collapsed"
    )
    is_dod = "前日比" in metric_mode
    target_col = "前日比 (%)" if is_dod else "含み損益 (%)"
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🗺️ 全体ヒートマップ", "🇯🇵 日本株", "🇺🇸 米国株", "🏦 投資信託", "📅 決算間近"])
    
    with tab1:
        col_msg, col_slider = st.columns([3, 1])
        with col_msg:
            st.markdown("<p style='color: #94a3b8; font-size: 0.9em; margin-top: 15px;'>※四角の大きさが評価額（投資規模）、色が含み損益（緑:プラス、赤:マイナス）を表します。</p>", unsafe_allow_html=True)
        with col_slider:
            if is_dod:
                color_limit = st.slider("色のグラデーション上限(%)", min_value=1.0, max_value=20.0, value=5.0, step=1.0)
            else:
                color_limit = st.slider("色のグラデーション上限(%)", min_value=10, max_value=500, value=200, step=10)
            
        df_tree = df[df["評価額 (円)"] > 0].copy()
        df_tree["含み損益 (%)"] = df_tree["含み損益 (%)"].fillna(0)
        df_tree["前日比 (%)"] = df_tree["前日比 (%)"].fillna(0)
        
        # セクター階層を追加、ティッカーではなく銘柄名を表示
        fig = px.treemap(
            df_tree,
            path=[px.Constant("全資産"), "カテゴリ", "セクター", "銘柄名_純粋"],
            values="評価額 (円)",
            color=target_col,
            color_continuous_scale=["#ef4444", "#1e293b", "#10b981"], # Red -> Dark Blue -> Green
            color_continuous_midpoint=0,
            range_color=[-color_limit, color_limit], # スライダーで上限を動的変更
            custom_data=["銘柄名_純粋", "含み損益 (円)", "含み損益 (%)", "評価額 (円)", "前日比 (%)"]
        )
        
        hovertemplate = "<b>%{customdata[0]}</b><br>評価額: ¥%{customdata[3]:,.0f}<br>損益: ¥%{customdata[1]:,.0f} (%{customdata[2]:.2f}%)<br>前日比: %{customdata[4]:.1f}%"
        texttemplate = "<b>%{label}</b><br>%{customdata[4]:.1f}%" if is_dod else "<b>%{label}</b><br>%{customdata[2]:.1f}%"
        
        fig.update_traces(
            texttemplate=texttemplate,
            hovertemplate=hovertemplate,
            textposition="middle center",
            textfont=dict(color="white", size=14),
            marker=dict(line=dict(color='rgba(0,0,0,0.5)', width=1))
        )
        
        fig.update_layout(
            margin=dict(t=10, l=0, r=0, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=650,
            coloraxis_colorbar=dict(title="損益(%)", ticksuffix="%")
        )
        st.plotly_chart(fig, use_container_width=True)

    def render_grid(filtered_df, tab_key):
        if filtered_df.empty:
            st.markdown("<p style='color: #94a3b8;'>該当する保有銘柄がありません</p>", unsafe_allow_html=True)
            return
            
        # UIコントロール (ソートと表示モード)
        col1, col2, col3 = st.columns([2, 3, 5])
        with col1:
            view_mode = st.radio("表示", ["タイル", "リスト"], horizontal=True, key=f"view_{tab_key}", label_visibility="collapsed")
        with col2:
            sort_order = st.selectbox("並び替え", ["評価額が高い順", "含み益(%)が高い順", "含み損(%)が大きい順"], key=f"sort_{tab_key}", label_visibility="collapsed")
            
        # ソート処理
        if sort_order == "評価額が高い順":
            filtered_df = filtered_df.sort_values(by="評価額 (円)", ascending=False)
        elif sort_order == "含み益(%)が高い順":
            filtered_df = filtered_df.sort_values(by="含み損益 (%)", ascending=False)
        elif sort_order == "含み損(%)が大きい順":
            filtered_df = filtered_df.sort_values(by="含み損益 (%)", ascending=True)

        if view_mode == "タイル":
            html_grid = "<div class='heatmap-grid'>"
            for _, row in filtered_df.iterrows():
                val = int(row['評価額 (円)']) if pd.notna(row['評価額 (円)']) else 0
                pl = int(row['含み損益 (円)']) if pd.notna(row['含み損益 (円)']) else 0
                dod = row.get("前日比 (%)", 0.0)
                pts = row.get("PTS比 (%)", 0.0)
                
                pl_color = '#10b981' if pl > 0 else '#ef4444' if pl < 0 else '#94a3b8'
                dod_color = '#10b981' if dod > 0 else '#ef4444' if dod < 0 else '#94a3b8'
                
                if is_dod:
                    main_color = dod_color
                    main_text = f"{'+' if dod>0 else ''}{dod:.1f}%"
                    sub_left = f"<span style='color:#94a3b8'>含み損益:</span> <span style='color:{pl_color}'>{'+' if pl>0 else ''}¥{pl:,}</span>"
                else:
                    main_color = pl_color
                    pl_pct = row.get("含み損益 (%)", 0.0)
                    main_text = f"{'+' if pl>0 else ''}¥{pl:,} <span style='font-size:0.7em;'>({'+' if pl>0 else ''}{pl_pct:.2f}%)</span>" if pl != 0 else "-"
                    sub_left = f"<span style='color:#94a3b8'>前日比:</span> <span style='color:{dod_color}'>{'+' if dod>0 else ''}{dod:.1f}%</span>"
                
                pts_color = '#10b981' if pts > 0 else '#ef4444' if pts < 0 else '#94a3b8'
                link_url = row.get("link_url", "#")
                pts_label = f"<a href='{link_url}' target='_blank' style='color:#94a3b8; text-decoration:none; border-bottom:1px dashed #94a3b8;'>PTS:</a>"
                
                # カードのHTML生成
                html_grid += f"""<div class="heatmap-tile" style="--tile-color: {main_color};">
<div class="tile-header">
<div class="tile-title">{row['銘柄名']}</div>
<div class="tile-category">{row['セクター']}</div>
</div>
<div>
<div class="tile-val-label">評価額</div>
<div class="tile-val">¥{val:,}</div>
</div>
<div style="display:flex; justify-content:space-between; margin-top:8px; font-size:0.8em;">
    <div>{sub_left}</div>
    <div>{pts_label} <span style="color:{pts_color}">{'+' if pts>0 else ''}{pts:.1f}%</span></div>
</div>
<div class="tile-pl" style="color: {main_color};">
{main_text}
</div>
</div>"""
                
            html_grid += "</div>"
            st.markdown(html_grid, unsafe_allow_html=True)
            
        else:
            # リスト表示モード（データエディタで編集可能）
            st.markdown("<p style='color: #64748b; font-size:0.85em;'>※ コメント・目標価格・損切り価格の列をダブルクリックすると編集・保存できます。</p>", unsafe_allow_html=True)
            
            display_df = filtered_df[["銘柄名_純粋", "セクター", "評価額 (円)", "含み損益 (%)", "前日比 (%)", "コメント", "目標価格", "損切り価格"]].copy()
            
            edited_df = st.data_editor(
                display_df,
                use_container_width=True,
                hide_index=True,
                disabled=["銘柄名_純粋", "セクター", "評価額 (円)", "含み損益 (%)", "前日比 (%)"],
                key=f"editor_{tab_key}",
                column_config={
                    "評価額 (円)": st.column_config.NumberColumn("評価額(円)", format="¥%d"),
                    "含み損益 (%)": st.column_config.NumberColumn("含み損益(%)", format="%.2f%%"),
                    "前日比 (%)": st.column_config.NumberColumn("前日比(%)", format="%.1f%%"),
                    "コメント": st.column_config.TextColumn("戦略コメント (編集可)"),
                    "目標価格": st.column_config.TextColumn("目標価格 (編集可)"),
                    "損切り価格": st.column_config.TextColumn("損切価格 (編集可)")
                }
            )
            
            # 差分があれば保存
            if not edited_df.equals(display_df):
                import json
                for _, row in edited_df.iterrows():
                    stock_name = row["銘柄名_純粋"]
                    if stock_name not in notes_dict:
                        notes_dict[stock_name] = {}
                    notes_dict[stock_name]["コメント"] = row["コメント"] if pd.notna(row["コメント"]) else ""
                    notes_dict[stock_name]["目標価格"] = row["目標価格"] if pd.notna(row["目標価格"]) else ""
                    notes_dict[stock_name]["損切り価格"] = row["損切り価格"] if pd.notna(row["損切り価格"]) else ""
                
                os.makedirs(os.path.dirname(NOTES_PATH), exist_ok=True)
                with open(NOTES_PATH, "w", encoding="utf-8") as f:
                    json.dump(notes_dict, f, ensure_ascii=False, indent=2)
                st.success("変更を保存しました。")

    with tab2:
        render_grid(df[df["カテゴリ"] == "日本株"], "tab2")
    with tab3:
        render_grid(df[df["カテゴリ"] == "米国株"], "tab3")
    with tab4:
        render_grid(df[df["カテゴリ"] == "投資信託"], "tab4")
    with tab5:
        render_grid(df[df["決算間近"] == True], "tab5")

st.markdown("</div>", unsafe_allow_html=True)
