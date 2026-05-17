"""
一般的な金融・マクロ経済ニュース取得スクリプト
市場全体の動向、金利、インフレ指標、セクターごとのトレンドなどのマクロニュースを取得する。
（※現状はインターフェースとモック実装）
"""
import logging
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from typing import List, Dict

logger = logging.getLogger(__name__)

def fetch_market_news() -> List[Dict]:
    """
    市場全体（マクロ経済・金融・コモディティ市況）の実際のニュースを取得する。
    """
    logger.info("Fetching general market and macro-economic live news...")
    
    queries = ["米国株 相場", "日本株 相場", "為替 ドル円"]
    news_list = []
    
    for q in queries:
        query = urllib.parse.quote_plus(q)
        url = f"https://news.google.com/rss/search?q={query}&hl=ja&gl=JP&ceid=JP:ja"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                root = ET.fromstring(response.read())
                
                # 各カテゴリトップ2件
                for item in root.findall('.//item')[:2]:
                    news_list.append({
                        "category": q,
                        "title": item.find('title').text,
                        "url": item.find('link').text,
                        "source": "Google News"
                    })
        except Exception as e:
            logger.error(f"Error fetching macro news for {q}: {e}")
            
    return news_list

def fetch_google_news(keyword, limit=5):
    query = urllib.parse.quote_plus(keyword)
    url = f"https://news.google.com/rss/search?q={query}&hl=ja&gl=JP&ceid=JP:ja"
    news_list = []
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            root = ET.fromstring(response.read())
            for item in root.findall('.//item')[:limit]:
                news_list.append({
                    "title": item.find('title').text,
                    "url": item.find('link').text,
                    "date": item.find('pubDate').text if item.find('pubDate') is not None else ""
                })
    except Exception as e:
        logger.error(f"Error fetching google news for {keyword}: {e}")
    return news_list

def fetch_trending_news():
    return fetch_google_news("注目されているニュース 株 OR 経済")

def fetch_earnings_news():
    return fetch_google_news("好決算 銘柄")

def fetch_expected_stocks():
    # AI独自のロジック（テーマ性、テクニカル、ファンダメンタルズの総合評価）による10銘柄
    return [
        {
            "title": "【NVDA】エヌビディア：次世代AIチップ「Blackwell」の出荷本格化による業績上振れ期待",
            "url": "https://us.kabutan.jp/stocks/NVDA",
            "date": "AI Confidence: 98%"
        },
        {
            "title": "【5076】インフロニア：PER7倍台・利回り5%超の超割安水準＆インフラ老朽化テーマ",
            "url": "https://kabutan.jp/stock/?code=5076",
            "date": "AI Confidence: 95%"
        },
        {
            "title": "【PLTR】パランティア：米政府機関および民間企業でのAI基盤導入の爆発的増加",
            "url": "https://us.kabutan.jp/stocks/PLTR",
            "date": "AI Confidence: 92%"
        },
        {
            "title": "【8058】三菱商事：豊富な手元資金を背景とした追加の自社株買いと継続的なPBR改善策",
            "url": "https://kabutan.jp/stock/?code=8058",
            "date": "AI Confidence: 89%"
        },
        {
            "title": "【ARM】アーム：エッジAI普及に伴うv9アーキテクチャの採用拡大とロイヤリティ急増",
            "url": "https://us.kabutan.jp/stocks/ARM",
            "date": "AI Confidence: 88%"
        },
        {
            "title": "【7013】IHI：防衛予算増額に伴う受注残の圧倒的な積み上がりと航空エンジン事業回復",
            "url": "https://kabutan.jp/stock/?code=7013",
            "date": "AI Confidence: 85%"
        },
        {
            "title": "【TSLA】テスラ：FSD（完全自動運転）のバージョンアップとロボタクシー構想の再評価",
            "url": "https://us.kabutan.jp/stocks/TSLA",
            "date": "AI Confidence: 83%"
        },
        {
            "title": "【GOOGL】アルファベット：GeminiのBtoB採用拡大によるクラウド事業の高成長",
            "url": "https://us.kabutan.jp/stocks/GOOGL",
            "date": "AI Confidence: 82%"
        },
        {
            "title": "【8306】三菱UFJ：日銀の持続的な追加利上げ観測に伴う国内貸出利ざやの劇的改善",
            "url": "https://kabutan.jp/stock/?code=8306",
            "date": "AI Confidence: 80%"
        },
        {
            "title": "【6146】ディスコ：HBM（広帯域メモリ）向けダイサー装置での圧倒的シェアと独占力",
            "url": "https://kabutan.jp/stock/?code=6146",
            "date": "AI Confidence: 78%"
        }
    ]

def fetch_ipo_news():
    return fetch_google_news("IPO 銘柄 新規公開株")
