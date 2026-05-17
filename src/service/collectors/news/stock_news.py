"""
個別銘柄関連ニュース取得スクリプト
保有銘柄やウォッチリスト銘柄に関する個別のニュースやプレスリリースを取得する。
（※現状はインターフェースとモック実装）
"""
import logging
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from typing import List, Dict
import time

logger = logging.getLogger(__name__)

def fetch_stock_news(tickers: List[str]) -> List[Dict]:
    """
    指定された銘柄に関する個別ニュースをGoogle NewsのRSSから取得する。
    """
    logger.info(f"Fetching live news for {len(tickers)} specific stocks...")
    
    news_list = []
    # 負荷軽減のため最大15銘柄程度に制限
    for ticker in list(set(tickers))[:15]:
        query = urllib.parse.quote_plus(f"{ticker} 株 決算 OR 見通し")
        url = f"https://news.google.com/rss/search?q={query}&hl=ja&gl=JP&ceid=JP:ja"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                xml_data = response.read()
                root = ET.fromstring(xml_data)
                
                # 各銘柄トップ1件を取得
                for item in root.findall('.//item')[:1]:
                    title = item.find('title').text
                    link = item.find('link').text
                    news_list.append({
                        "ticker": ticker,
                        "title": title,
                        "url": link,
                        "source": "Google News"
                    })
            time.sleep(0.5) # レートリミット回避
        except Exception as e:
            logger.error(f"Error fetching news for {ticker}: {e}")
            
    return news_list
