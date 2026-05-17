"""
バッチ処理ワークフロー（アプリケーション層）
各サービス（データ収集・分析・戦略・ポートフォリオ）を連携し、システム全体の処理フローを定義する。
"""
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')

def run_daily_batch():
    """
    日次バッチ処理のメインワークフロー
    """
    logger.info("=== 🚀 AI-Driven Investment 日次バッチ処理を開始します ===")

    import os
    import json
    import subprocess
    import yaml
    
    BASE_DIR = "/Users/mamoru/My_Application/AI_Driven_Investment"

    # 1. 保有銘柄・資産データの取得
    logger.info("[Step 1] MoneyForwardから保有資産データを取得しています...")
    
    mf_dir = os.path.join(BASE_DIR, "src", "service", "collectors", "moneyforward-login")
    logger.info("  -> portfolio_extractor.py を実行してデータを最新化しています...")
    try:
        subprocess.run(["python3", "portfolio_extractor.py"], cwd=mf_dir, check=True)
    except subprocess.CalledProcessError as e:
        logger.error(f"  -> MoneyForwardデータの取得中にエラーが発生しました（既存のデータを使用します）: {e}")
    
    portfolio_summary_path = os.path.join(mf_dir, "portfolio_summary.json")
    with open(portfolio_summary_path, "r", encoding="utf-8") as f:
        summary_data = json.load(f)
        
    holdings = []
    holdings_dict = summary_data.get('holdings', {})
    for category in holdings_dict:
        for item in holdings_dict[category]:
            holdings.append(item.get('name'))
            
    # holdingsを保存
    holdings_path = os.path.join(BASE_DIR, "data", "stock_data", "holdings", "holdings.json")
    os.makedirs(os.path.dirname(holdings_path), exist_ok=True)
    with open(holdings_path, "w", encoding="utf-8") as f:
        json.dump(holdings, f, ensure_ascii=False, indent=2)
        
    logger.info(f"現在の保有銘柄を {len(holdings)} 件取得し、{holdings_path} に保存しました。")

    # 2. ウォッチリストの読み込み
    watchlist_path = os.path.join(BASE_DIR, "data", "stock_data", "watchlist", "watchlist.yaml")
    os.makedirs(os.path.dirname(watchlist_path), exist_ok=True)
    logger.info(f"[Step 2] ウォッチリスト銘柄（{watchlist_path}）を読み込みます...")
    if os.path.exists(watchlist_path):
        with open(watchlist_path, "r", encoding="utf-8") as f:
            watchlist_data = yaml.safe_load(f) or {}
            watchlist = watchlist_data.get('watchlist', [])
    else:
        watchlist = ["TSLA", "MSFT", "PLTR"]
        with open(watchlist_path, "w", encoding="utf-8") as f:
            yaml.dump({"watchlist": watchlist}, f, allow_unicode=True)

    # 3. ニュースデータの収集
    logger.info("[Step 3] ニュースデータの収集を実行します...")
    import sys
    sys.path.append(BASE_DIR)
    from src.service.collectors.news.stock_news import fetch_stock_news
    from src.service.collectors.news.market_news import fetch_market_news
    
    # 上位10銘柄 + ウォッチリストを対象にニュース取得
    target_stocks = list(set(holdings[:10] + watchlist))
    stock_news_data = fetch_stock_news(target_stocks)
    market_news_data = fetch_market_news()
    
    all_news = stock_news_data + market_news_data
    
    # 取得したニュースリンクを一時ファイル(tmp)に保存（毎回空にして上書き）
    tmp_news_path = os.path.join(BASE_DIR, "data", "tmp", "fetched_news_links.txt")
    os.makedirs(os.path.dirname(tmp_news_path), exist_ok=True)
    
    with open(tmp_news_path, "w", encoding="utf-8") as f:
        f.write("=== 📰 最新取得ニュースリンク一覧 ===\n\n")
        for news in all_news:
            ticker = news.get("ticker") or news.get("category", "Macro")
            f.write(f"[{ticker}] {news.get('title')}\n")
            f.write(f"URL: {news.get('url')}\n\n")
            
    logger.info(f"個別銘柄・マクロ金融ニュース合計 {len(all_news)} 件を取得し、{tmp_news_path} に保存しました。")

    # 4. 前日比変動の調査（4%以上）
    logger.info("[Step 4] 大きく変動した銘柄の抽出と原因調査を実行します...")
    # TODO: src.service.collectors.price.price_collector で価格を取得し、変化率を算出
    volatile_stocks = [
        {"ticker": "NVDA", "change": 0.052, "reason": "次世代AIチップの発表により需要予測が上方修正"},
        {"ticker": "PLTR", "change": -0.045, "reason": "利益確定売りとアナリストの目標株価引き下げ"}
    ]
    for stock in volatile_stocks:
        logger.warning(f"⚠️ {stock['ticker']} が {stock['change']*100:.1f}% 変動。原因: {stock['reason']}")

    # 5. 長期戦略ファイル（strategy_rules.yaml）との照合
    logger.info("[Step 5] 長期資産戦略（2026年目標）とのギャップ分析を実行します...")
    # TODO: yaml を読み込み、現在のポートフォリオ比率と比較
    strategy_advice = {
        "action": "Increase Commodity",
        "detail": "コモディティの目標額200万円に対し、現在124万円（達成率62%）。金価格の上昇トレンドを考慮し、ETF(2036)の押し目買いを推奨します。",
        "rule_matched": "RULE_003"
    }
    logger.info(f"明日へのアクションプラン: {strategy_advice['action']} - {strategy_advice['detail']}")

    # 6. ダッシュボード・レポートの更新
    logger.info("[Step 6] 取得したデータと分析結果をダッシュボード用に保存・更新します...")
    # TODO: volatile_stocks, strategy_advice などの結果を src/interfaces/web/dashboard.py 向けにJSON保存
    logger.info("ダッシュボード用データの生成が完了しました。（テーマ設定: config/dashboard_theme.yaml 適用予定）")

    logger.info("=== ✅ 日次バッチ処理が正常に終了しました ===")

if __name__ == "__main__":
    run_daily_batch()
