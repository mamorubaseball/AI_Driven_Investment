import os
import json
import yaml
from http.server import BaseHTTPRequestHandler, HTTPServer

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
WATCHLIST_PATH = os.path.join(BASE_DIR, "data", "stock_data", "watchlist", "watchlist.yaml")

class WatchlistHandler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        # どのドメイン（カブタン等）からのリクエストも許可する
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def do_OPTIONS(self):
        # CORSのPreflightリクエスト対応
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()

    def do_POST(self):
        if self.path == '/add':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            try:
                data = json.loads(post_data.decode('utf-8'))
                ticker = data.get('ticker')
            except Exception as e:
                ticker = None

            if not ticker:
                self.send_response(400)
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(b'{"error": "No ticker provided"}')
                return

            # YAMLファイルの読み込み
            watchlist_data = {}
            if os.path.exists(WATCHLIST_PATH):
                with open(WATCHLIST_PATH, "r", encoding="utf-8") as f:
                    watchlist_data = yaml.safe_load(f) or {}
            
            watchlist = watchlist_data.get('watchlist', [])
            
            # まだ登録されていない場合のみ追加
            if ticker not in watchlist:
                watchlist.append(ticker)
                watchlist_data['watchlist'] = watchlist
                
                os.makedirs(os.path.dirname(WATCHLIST_PATH), exist_ok=True)
                with open(WATCHLIST_PATH, "w", encoding="utf-8") as f:
                    yaml.dump(watchlist_data, f, allow_unicode=True)
                message = "Added successfully"
            else:
                message = "Already in watchlist"

            self.send_response(200)
            self._send_cors_headers()
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            
            response = {"status": message, "ticker": ticker, "total": len(watchlist)}
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run(server_class=HTTPServer, handler_class=WatchlistHandler, port=8000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"🌟 AI Watchlist API Server is running on port {port}...")
    print(f"👉 Chrome拡張機能からのリクエストを待機しています (Ctrl+Cで終了)")
    httpd.serve_forever()

if __name__ == '__main__':
    run()
