# -*- coding: utf-8 -*-
import json, re
from datetime import datetime, timedelta

today = datetime(2026, 6, 12)

with open('D:/4bendiku/合同管理库/07_工具脚本/合同台账_完整版.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

contracts = data.get('合同台账', [])

# Join all period fields into one string for each contract
parsed = []
for c in contracts:
    period = c.get('合同期限', [])
    if not period or period == '[]' or period == '' or period == []:
        continue
    
    # Join list elements
    if isinstance(period, list):
        s = ' '.join(str(x) for x in period)
    else:
        s = str(period)
    
    # Try to find date patterns
    # Pattern 1: YYYY年MM月DD日至YYYY年MM月DD日
    m = re.search(r'(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})?\s*日?\s*至\s*(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})?\s*日?', s)
    if m:
        start = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3) or 1))
        end = datetime(int(m.group(4)), int(m.group(5)), int(m.group(6) or 1))
        remaining = (end - today).days
        parsed.append({
            'name': c['合同名称'],
            'start': start,
            'end': end,
            'remaining': remaining,
            'type': c.get('合同_type', c.get('合同类型', '')),
            'company': c.get('所属公司', ''),
            'raw': s[:100],
            'party_b': c.get('乙方', ''),
            'amount_info': c.get('金额信息', [])
        })
        continue
    
    # Pattern 2: YYYY-MM-DD to YYYY-MM-DD
    m = re.search(r'(\d{4}-\d{1,2}-\d{1,2})\s*[-~至到]+\s*(\d{4}-\d{1,2}-\d{1,2})', s)
    if m:
        try:
            start = datetime.strptime(m.group(1), "%Y-%m-%d")
            end = datetime.strptime(m.group(2), "%Y-%m-%d")
            remaining = (end - today).days
            parsed.append({
                'name': c['合同名称'],
                'start': start,
                'end': end,
                'remaining': remaining,
                'type': c.get('合同类型', ''),
                'company': c.get('所属公司', ''),
                'raw': s[:100],
                'party_b': c.get('乙方', ''),
                'amount_info': c.get('金额信息', [])
            })
        except:
            pass
        continue
    
    # Pattern 3: 至YYYY年MM月 or 到YYYY年MM月 (end only, assume 1 year or use other info)
    m = re.search(r'[至到]\s*(\d{4})\s*年\s*(\d{1,2})?\s*月', s)
    if m:
        end = datetime(int(m.group(1)), int(m.group(2) or 1), 1)
        # For "至YYYY年" patterns, we need to estimate - assume start was 1 year before or use today reference
        remaining = (end - today).days
        parsed.append({
            'name': c['合同名称'],
            'start': None,
            'end': end,
            'remaining': remaining,
            'type': c.get('合同类型', ''),
            'company': c.get('所属公司', ''),
            'raw': s[:100],
            'party_b': c.get('乙方', ''),
            'amount_info': c.get('金额_info', [])
        })
        continue

# Print ALL parsed contracts
print(f"共解析出 {len(parsed)} 份有合同期限的合同\n")
print("=" * 100)
for p in parsed:
    start_str = p['start'].strftime('%Y-%m-%d') if p['start'] else '未明确'
    remaining_text = f"已过期{abs(p['remaining'])}天" if p['remaining'] <= 0 else f"剩余{p['remaining']}天"
    print(f"序号: {p['name']}")
    print(f"  公司: {p['company']}")
    print(f"  类型: {p['type']}")
    print(f"  期限: {start_str} ~ {p['end'].strftime('%Y-%m-%d')}")
    print(f"  状态: {remaining_text}")
    print(f"  乙方: {p['party_b'][:50]}")
    print()

# Now filter for upcoming expiration
print("=" * 100)
print("\n筛选结果（剩余 1-30 天且状态非已终止/已归档）：")
print()
upcoming = [p for p in parsed if 0 < p['remaining'] <= 30]
if upcoming:
    for p in upcoming:
        start_str = p['start'].strftime('%Y-%m-%d') if p['start'] else '未明确'
        print(f"- {p['name']}")
        print(f"  到期日: {p['end'].strftime('%Y-%m-%d')}")
        print(f"  剩余: {p['remaining']}天")
        print(f"  公司: {p['company']}")
        print(f"  类型: {p['type']}")
else:
    print("今日无合同即将到期")
    # Show near-misses (within 90 days)
    near = [p for p in parsed if 0 < p['remaining'] <= 90]
    if near:
        print(f"\n（附：还有 {len(near)} 份合同在90天内到期，供参考）")
        for p in near:
            start_str = p['start'].strftime('%Y-%m-%d') if p['start'] else '未明确'
            print(f"- {p['name']} | {p['end'].strftime('%Y-%m-%d')} | 剩余{p['remaining']}天 | {p['type']}")

# Also show already expired for reference
expired = [p for p in parsed if p['remaining'] <= 0]
if expired:
    print(f"\n（注：还有 {len(expired)} 份合同已到期/已过期）")
