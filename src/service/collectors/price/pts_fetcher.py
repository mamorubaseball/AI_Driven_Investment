import urllib.request
import re
import concurrent.futures

def fetch_single_pts(item):
    name, code, is_us = item
    if not code: return name, (0.0, 0.0, "#")
    
    dod, pts = 0.0, 0.0
    url = f"https://us.kabutan.jp/stocks/{code}" if is_us else f"https://kabutan.jp/stock/?code={code}"
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req, timeout=5).read().decode('utf-8', errors='ignore')
        
        if is_us:
            # 米国株の通常取引 前日比(%)
            dod_match = re.search(r'<span class=[\'"](?:text-kabutan-down|text-kabutan-up|text-kabutan-even)[\'"]>([+\-0-9.,]+)</span>%', html)
            if dod_match: dod = float(dod_match.group(1).replace('+',''))
            
            # 米国株のPTS (After/Pre Market)
            ext_block = re.search(r'(<div class="bg-light-lavender.*?<div class="flex text-sm w-full">.*?)</div>\s*</div>', html, re.DOTALL)
            if ext_block:
                pct_match = re.search(r'\(\s*<span class=[\'"][^"\']+[\'"]>([+\-0-9.,]+)</span>%\s*\)', ext_block.group(1), re.DOTALL)
                if pct_match: pts = float(pct_match.group(1).replace('+',''))
        else:
            # 日本株の通常取引 前日比(%)
            dod_match = re.search(r'<dd class="floatless.+?>([+\-0-9.,]+)%</dd>', html)
            if not dod_match: dod_match = re.search(r'<span class="(?:up|down|even)">([+\-0-9.,]+)%</span>', html)
            if dod_match: dod = float(dod_match.group(1).replace('+','').replace(',',''))
            
            # 日本株のPTS
            reg_m = re.search(r'<span class="kabuka">([0-9,.]+)円</span>', html)
            pts_m = re.search(r'<div class="kabuka1">PTS</div>[\s\n]*<div class="kabuka2">([0-9,.]+)円</div>', html, re.DOTALL)
            if reg_m and pts_m:
                r_val = float(reg_m.group(1).replace(',', ''))
                p_val = float(pts_m.group(1).replace(',', ''))
                if r_val > 0: pts = ((p_val - r_val) / r_val) * 100
                
    except Exception as e:
        print(f"Error fetching {name}: {e}")
        pass
        
    return name, (dod, pts, url)

def get_live_prices_batch(stock_list):
    """
    stock_list: list of (name, code, is_us)
    returns: dict { name: (dod, pts, url) }
    """
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(fetch_single_pts, t) for t in stock_list]
        for f in concurrent.futures.as_completed(futures):
            name, vals = f.result()
            results[name] = vals
    return results
