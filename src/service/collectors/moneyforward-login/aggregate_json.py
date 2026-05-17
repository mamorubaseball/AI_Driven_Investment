import json
import os

with open("portfolio_summary.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for key in ["stock_spot_domestic", "stock_spot_us", "stock_margin", "investment_trust", "margin_stocks_detail"]:
    if key not in data["holdings"]: continue
    new_list = []
    for item in data["holdings"][key]:
        found = False
        for n_item in new_list:
            if n_item["name"] == item["name"]:
                n_item["valuation"] += item["valuation"]
                if "pl" in item:
                    n_item["pl"] += item["pl"]
                if "pl_str" in n_item:
                    prefix = "+" if n_item["pl"] > 0 else ""
                    n_item["pl_str"] = f"{prefix}{n_item['pl']:,}円"
                found = True
                break
        if not found:
            new_list.append(item)
    data["holdings"][key] = new_list

with open("portfolio_summary.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("Aggregated JSON successfully.")
