// カブタンのURLから銘柄コードを抽出する関数
function getTickerFromUrl() {
    const url = window.location.href;
    
    // 日本株のカブタン: https://kabutan.jp/stock/?code=7013
    if (url.includes('kabutan.jp/stock/')) {
        const urlParams = new URLSearchParams(window.location.search);
        return urlParams.get('code');
    }
    
    // 米国株のカブタン: https://us.kabutan.jp/stocks/TSLA
    if (url.includes('us.kabutan.jp/stocks/')) {
        const parts = url.split('/');
        return parts[parts.length - 1].split('?')[0]; // クエリパラメータなどを除去
    }
    return null;
}

function init() {
    const ticker = getTickerFromUrl();
    if (!ticker) return;

    // ボタンの作成
    const btn = document.createElement('button');
    btn.id = 'ai-watchlist-btn';
    btn.innerHTML = `<span>🌟 AIウォッチリストに追加 [${ticker}]</span>`;
    
    btn.addEventListener('click', async () => {
        // ローディング状態
        btn.innerHTML = `<span>⏳ 送信中...</span>`;
        btn.style.background = 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)';

        try {
            // ローカルAPIサーバーにPOSTリクエストを送信
            const response = await fetch('http://localhost:8000/add', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ ticker: ticker })
            });

            const result = await response.json();
            
            if (response.ok) {
                if (result.status === "Already in watchlist") {
                    btn.innerHTML = `<span>✅ 登録済み (${result.total}銘柄)</span>`;
                    btn.style.background = 'linear-gradient(135deg, #64748b 0%, #475569 100%)';
                } else {
                    btn.innerHTML = `<span>✅ 登録完了！ (${result.total}銘柄)</span>`;
                    btn.style.background = 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)';
                }
            } else {
                throw new Error("Server error");
            }
        } catch (error) {
            btn.innerHTML = `<span>❌ 接続エラー（API起動確認）</span>`;
            btn.style.background = 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)';
            console.error('Watchlist API Error:', error);
        }
        
        // 3秒後に元のデザインに戻す
        setTimeout(() => {
            btn.innerHTML = `<span>🌟 AIウォッチリストに追加 [${ticker}]</span>`;
            btn.style.background = ''; // CSSのデフォルトに戻す
        }, 3000);
    });

    // 画面のBodyにボタンを追加
    document.body.appendChild(btn);
}

// ページ読み込み完了後に実行
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
