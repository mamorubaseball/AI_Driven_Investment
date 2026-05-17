# AI-Driven Investment ディレクトリ構成 (一元管理)

本システムのディレクトリ構成と各ファイル・モジュールの役割を定義します。システム拡張（DDD移行など）に合わせて、このファイルを正として一元管理します。

```text
AI-Driven_Investment/
├── data/
│   ├── stock_data/       # 投資先データ・ETF参考資料など
│   ├── raw/              # 収集した生データ（JSON/CSV）
│   │   └── holdings.json # moneyforward-loginで取得した保有銘柄データ
│   ├── processed/        # 特徴量エンジニアリング後のデータ
│   └── database/         # SQLite DB ファイル
├── src/        
│   ├── interfaces/       # インターフェース層（UI・外部からの入力）
│   │   ├── web/          # ダッシュボードUI (Streamlit等)
│   │   │   └── dashboard.py
│   │   └── cli/          # コマンドライン実行用
│   ├── application/      # アプリケーション層（ユースケース）
│   │   └── batch_workflow.py # バッチ処理の流れ・進行制御
│   ├── service/          # サービス層（外部連携・ドメイン操作等）
│   │   ├── collectors/   # データ収集モジュール
│   │   │   ├── moneyforward-login/ # 保有資産データ取得
│   │   │   ├── price/
│   │   │   │   └── price_collector.py
│   │   │   ├── text/
│   │   │   │   └── text_collector.py
│   │   │   ├── news/             # ニュースデータ取得
│   │   │   │   ├── stock_news.py # 銘柄ごとの個別ニュース取得
│   │   │   │   └── market_news.py# 市場全体のマクロニュース取得
│   │   │   └── fundamental/
│   │   │       └── fundamental_collector.py
│   │   └── analysis/     # 分析エンジン
│   │       ├── sentiment_analyzer.py
│   │       ├── technical_indicators.py
│   │       ├── ml_predictor.py
│   │       └── stock_review/     # 投資の振り返り・レビュー用レポート格納用（HTML等）
│   │           └── stock_analyze/# 銘柄分析ノート・資料（自動生成や手動メモ）
│   ├── strategy/         # 戦略決定モジュール
│   │   ├── strategy_classifier.py
│   │   └── signal_generator.py
│   ├── portfolio/        # ポートフォリオ管理
│   │   ├── portfolio_manager.py
│   │   └── position_filter.py
│   └── notification/     # 通知モジュール
│       ├── slack_notifier.py
│       └── commodity_alert.py
├── models/               # 学習済みMLモデル（pkl/joblib）
├── notebooks/            # 分析用Jupyter Notebook
├── tests/                # ユニットテスト
├── config/
│   ├── settings.yaml         # 設定ファイル（API Keys等は.envで管理）
│   ├── strategy_rules.yaml   # 長期目標（2026年）・投資ルール設定
│   ├── dashboard_theme.yaml  # ダッシュボードのデザイン設定（3D・モダンUI等）
│   ├── watchlist.yaml        # ウォッチリスト銘柄（分析・監視対象）
│   ├── blacklist.yaml        # BL/WLリスト
│   └── commodity_alerts.yaml # 節目価格設定
├── .github/workflows/        # GitHub Actions（日次バッチ）
├── main.py               # エントリーポイント
├── requirements.txt
└── README.md
```
