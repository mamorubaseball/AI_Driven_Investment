# AI駆動投資システム (AI-Driven Investment) 実装手順書

本ドキュメントは、「AI_Investment_Design_v1.docx.md」の設計仕様に基づき、システムをゼロから構築するための具体的な実装ステップをまとめた手順書です。

---

## 0. 事前準備 (環境構築・APIキー取得)

開発を始める前に、以下のインフラ・外部サービスのアカウントおよびAPIキーを準備します。

### 1. 必要なAPIキーとトークン
- **LLM API**: Gemini API または OpenAI API (GPT-4o) のキー取得
- **金融データ**: 
  - J-Quants API (日本株データ取得用・アカウント登録)
  - Alpha Vantage (オプション：米国株詳細データ)
- **通知用**: Slack Webhook URL または LINE Notify トークン

### 2. ローカル開発環境のセットアップ
```bash
# プロジェクトルートに移動
cd /Users/mamoru/My_Application/AI_Driven_Investment

# Python仮想環境の構築
python -m venv venv
source venv/bin/activate

# requirements.txt の作成とインストール
touch requirements.txt
# (後述のパッケージリストを記載して pip install -r requirements.txt を実行)
```

**必要な主要パッケージ (`requirements.txt`)**:
```text
pandas
numpy
yfinance
jquants-api
feedparser
beautifulsoup4
lightgbm
xgboost
scikit-learn
google-generativeai # Gemini用
requests
python-dotenv
streamlit
plotly
optuna
```

---

## 1. プロジェクトの初期設定 (ディレクトリと構成ファイル)

設計書「8.2 ディレクトリ構成」に従い、ディレクトリと空ファイルを作成します。

```bash
mkdir -p data/raw data/processed data/database
mkdir -p src/collectors src/analysis src/strategy src/portfolio src/notification
mkdir -p models notebooks tests config .github/workflows

# 空ファイルの作成 (設定ファイル等)
touch config/settings.yaml config/blacklist.yaml config/commodity_alerts.yaml
touch .env # APIキー保存用 (Gitにはコミットしない)
touch main.py
```

---

## 2. フェーズ1: データ基盤構築 (DB・データ収集)
**目標**: データベースの基盤を作り、価格データが取れるようにする。

1. **データベース設計 (`data/database/schema.sql` などの作成)**
   - `portfolio` テーブル、`daily_pnl` テーブル、`trade_history` テーブルの作成スクリプトを実装。
2. **価格データの収集 (`src/service/collectors/price/price_collector.py`)**
   - 米国株・コモディティ: `yfinance` を用いて日足データを取得。
   - 日本株: `jquants-api` を用いて株価を取得。
   - 取得したデータを `data/raw/` または SQLite DB に保存する処理を実装。
3. **フェーズ1のテスト**: `price_collector.py` を単体で動かし、データが正しく保存されることを確認する。

---

## 3. フェーズ2: LLM統合 (センチメント分析)
**目標**: ニュースを集め、LLMに評価させ、スコアをデータベースに記録する。

1. **テキストデータの収集 (`src/service/collectors/text/text_collector.py`)**
   - `feedparser` や `beautifulsoup4` を使い、設定ファイルに定義したRSSフィード（Reuters, 日経等）から記事タイトルと本文を取得。
2. **LLMセンチメント評価 (`src/analysis/sentiment_analyzer.py`)**
   - 設計書「4.2.2 プロンプト設計」のプロンプトを実装。
   - Gemini APIを呼び出し、記事ごとに `-1.0 ~ 1.0` のスコアとJSONを返させる。
3. **ブラックリスト/ホワイトリスト適用**
   - `config/blacklist.yaml` を読み込み、特定のソースや一時的なノイズに対するスコア補正（手動オーバーライド）ロジックを実装。
   - 銘柄ごとの日次加重平均スコアを計算し、DBに保存。

---

## 4. フェーズ3: ポートフォリオ統合と初期戦略判定 (LLMベース)
**目標**: 現在の保有資産を考慮し、まずはLLMのセンチメント分析結果のみを利用して「買い・売り・保留」の判断を下す基盤を作る。

1. **保有資産データの自動取得 (`src/service/collectors/moneyforward-login/`)**
   - 既存の連携スキルを利用し、証券口座の保有銘柄・現金比率・含み損益をMoneyForward経由で取得するスクリプトを設定。
2. **ポートフォリオ管理 (`src/portfolio/portfolio_manager.py`)**
   - 取得したデータ（JSON等）を読み込み、システム内で利用できる形（SQLiteへの同期など）に整形・計算する処理。
3. **投資戦略・初期ロジック (`src/strategy/strategy_classifier.py` / `signal_generator.py`)**
   - 当初はMLモデルを使用せず、**LLMのセンチメントスコア**をそのままシグナル判定に用いる。
   - 同一セクターへの集中リスクや現金比率違反があればシグナルを棄却するなどのポートフォリオフィルターを実装する。
4. **ダッシュボード構築 (`src/interfaces/web/dashboard.py` - オプション)**
   - `Streamlit` を使って、現在のポートフォリオ状態や各銘柄の最新LLMセンチメントをブラウザで可視化するUIを作成。

---

## 5. フェーズ4: 特徴量エンジニアリングと機械学習モデル学習 (ML)
**目標**: テクニカル・ファンダメンタル指標を計算し、LightGBMモデルを学習させて、LLMベースの初期戦略を本格的な統合予測モデルへアップグレードする。

1. **テクニカル・ファンダメンタル指標の計算 (`src/analysis/technical_indicators.py`)**
   - 価格データから RSI, MACD, ボリンジャーバンド, VWAP 等を `pandas` で計算。
   - LLMで求めたセンチメントスコアとマージし、機械学習用の入力データフレーム（特徴量）を作成する。
2. **MLモデルの学習とバックテスト (`notebooks/ml_training.ipynb` 等で実験)**
   - 過去3年分のデータを用い、ターゲット変数（5日後の3%以上上昇フラグ等）を作成。
   - LightGBMモデルを学習し、Feature Importance（特徴量重要度）やAUCを確認。
   - 期待値がプラスになることを確認できたら、モデルを `models/lightgbm_v1.pkl` として保存。
3. **本番推論と戦略のアップグレード (`src/analysis/ml_predictor.py`)**
   - センチメントスコア単体での判定から、MLが算出した騰落確率スコア（0.0 ~ 1.0）を用いたより高度な判定ロジックへ移行する。

---

## 6. フェーズ5: 通知・統合と自動化 (バッチ処理)
**目標**: 通知基盤を実装し、すべてのモジュールを連結して毎朝自動で実行されるようにする。

1. **通知基盤の実装 (`src/notification/slack_notifier.py`)**
   - Webhookを用いて、指定したテキストやブロックメッセージをSlackに送信する汎用クラスを実装。
2. **メイン処理の実装 (`main.py`)**
   - 以下の順序で呼び出すパイプラインを構築。
     `価格収集 -> ニュース収集 -> センチメント分析 -> 特徴量計算 -> ML推論 -> ポートフォリオ確認 -> シグナル判定 -> Slack通知`
3. **コモディティ節目アラートの実装 (`src/notification/commodity_alert.py`)**
   - ML予測とは独立し、銀や金が指定の価格（例: 70ドル）にタッチしたかを検知して即時通知する軽量スクリプトを記述。
4. **定期実行設定 (`.github/workflows/daily_batch.yml` または OSのcron)**
   - GitHub Actions を用いて毎朝 5:00 に `main.py` を実行するようスケジュール設定。

---

## 7. フェーズ6: 運用と継続的改善 (フィードバックループ)

1. **トレード履歴の蓄積と投資レビュー (`stock_review/` ディレクトリの活用)**
   - 実際に売買を行った結果（エグジット時の価格、勝敗）を `trade_history` テーブルに記録。
   - `stock_review/` 配下に定期的なレビューレポート（HTML/MDなど）を保存し、自動生成された分析と実際の投資判断の答え合わせを行う。
2. **月次再学習とレビュー**
   - 月に1回、勝率と最大ドローダウンを確認。
   - 最新のデータを学習データに加えてLightGBMモデルを再学習（再デプロイ）。
   - プロンプトの改善（Geminiがニュースを誤認識したケースの修正）。

---

## 次のステップ (Next Action)

まずは **「ディレクトリ・構成ファイルの作成」** と **「Pythonパッケージ (`requirements.txt`) のインストール」** から着手することをお勧めします。その後、フェーズ1の「価格データ収集プログラム」の実装に進みましょう。


## **8.2　ディレクトリ構成**

※ ディレクトリ構成はプロジェクト拡張に伴い一元管理化されました。
最新のディレクトリ構造については、プロジェクト直下の `DIRECTORY_STRUCTURE.md` を参照してください。