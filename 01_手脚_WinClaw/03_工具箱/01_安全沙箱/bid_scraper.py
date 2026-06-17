#!/usr/bin/env python3
# bid_scraper.py — 标标达自动招标信息抓取器
# 用法: uv run python D:\5AI-Workspace\tools\bid_scraper.py
# 在 Cron 中配置每天 08:00 执行

import requests
import json
import os
import re
from datetime import datetime

OUTPUT_DIR = r"D:\5AI-Workspace\投标管理库\招标监控"
BBDA_URL = "https://www.bbda.com"

def fetch_bbda_highlights():
    """抓取标标达首页高亮招标信息（预计 5 条）"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml'
        }
        resp = requests.get(BBDA_URL, headers=headers, timeout=15)
        content = resp.text
        
        # 简单提取：查找招标信息块
        results = []
        # 匹配常见招标信息格式
        patterns = [
            r'<a[^>]*href="([^"]*)"[^>]*title="([^"]*)"[^>]*>([^<]*)</a>',
        ]
        for p in patterns:
            matches = re.findall(p, content)
            for m in matches:
                if any(k in m[1].lower() for k in ['招标', '采购', '中标', '公告']):
                    results.append({'url': m[0] if m[0].startswith('http') else BBDA_URL + m[0], 'title': m[1][:100]})
        
        return results[:10]
    except Exception as e:
        print(f'[bid_scraper] Error: {e}')
        return []

def save_results(results):
    today = datetime.now().strftime('%Y-%m-%d')
    out_file = os.path.join(OUTPUT_DIR, f'标标达快讯_{today}.json')
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    with open(out_file, 'w', encoding='utf-8') as f:
        json.dump({
            'date': today,
            'source': '标标达',
            'count': len(results),
            'items': results
        }, f, ensure_ascii=False, indent=2)
    
    print(f'[bid_scraper] Saved {len(results)} items to {out_file}')
    return out_file

if __name__ == '__main__':
    print(f'[bid_scraper] Starting at {datetime.now()}')
    results = fetch_bbda_highlights()
    if results:
        save_results(results)
    else:
        print('[bid_scraper] No results found')
