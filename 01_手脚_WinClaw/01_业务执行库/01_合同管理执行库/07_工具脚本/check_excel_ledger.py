# -*- coding: utf-8 -*-
"""从公司台账Excel中读取合同到期数据"""
import openpyxl
import re
from datetime import datetime, timedelta

today = datetime(2026, 6, 12)

def parse_amount(amount_text):
    if not amount_text or str(amount_text).strip() == '':
        return 0, str(amount_text) if amount_text else '未明确'
    s = str(amount_text)
    match = re.search(r'[\d,]+\.?\d*', s)
    if match:
        return float(match.group().replace(',', '')), s.strip()
    return 0, s.strip()

def parse_period(period_text):
    if not period_text or str(period_text).strip() == '':
        return None, None
    s = str(period_text)
    # YYYY年MM月DD日至YYYY年MM月DD日
    m = re.search(r'(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})?\s*日?\s*至\s*(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})?\s*日?', s)
    if m:
        start = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3) or 1))
        end = datetime(int(m.group(4)), int(m.group(5)), int(m.group(6) or 1))
        return start, end
    # YYYY-MM-DD to YYYY-MM-DD
    m = re.search(r'(\d{4}-\d{1,2}-\d{1,2})\s*[-~至到]+\s*(\d{4}-\d{1,2}-\d{1,2})', s)
    if m:
        try:
            start = datetime.strptime(m.group(1), "%Y-%m-%d")
            end = datetime.strptime(m.group(2), "%Y-%m-%d")
            return start, end
        except:
            pass
    return None, None

excel_files = [
    ('D:/4bendiku/合同管理库/01_台账与模板/雄安北排公司/河北雄安北排水环境科技有限公司合同签订台账(3).xlsx', '雄安北排'),
    ('D:/4bendiku/合同管理库/01_台账与模板/雄安京水公司/河北雄安京水环境科技有限公司合同签订台账(2).xlsx', '雄安京水'),
]

all_contracts = []

for excel_path, company_name in excel_files:
    try:
        wb = openpyxl.load_workbook(excel_path, data_only=True)
    except Exception as e:
        print(f"❌ 打开失败: {excel_path} ({e})")
        continue
    
    ws = wb.active
    rows_list = list(ws.iter_rows(values_only=True))
    
    if not rows_list:
        print(f"⚠️ 无数据: {excel_path}")
        continue
    
    header = rows_list[0]
    print(f"\n{'='*80}")
    print(f"📁 文件: {excel_path}")
    print(f"📊 Sheet: {ws.title}, 表头: {header}, 总行数: {len(rows_list)-1}")
    
    # Find column indices
    col_idx = {}
    for i, h in enumerate(header):
        if h:
            col_idx[str(h).strip()] = i
    
    print(f"列映射: {col_idx}")
    
    for row in rows_list[1:]:
        contract_name = row[col_idx.get('合同名称', 2)] if '合同名称' in col_idx else row[2] if len(row) > 2 else None
        period = row[col_idx.get('合同期限', 7)] if '合同期限' in col_idx else row[7] if len(row) > 7 else None
        amount = row[col_idx.get('金额/价格', 6)] if '金额/价格' in col_idx else row[6] if len(row) > 6 else None
        status = row[col_idx.get('状态', -1)] if '状态' in col_idx and col_idx.get('状态', -1) < len(row) else None
        contract_type = row[col_idx.get('合同类型', 3)] if '合同类型' in col_idx else row[3] if len(row) > 3 else None
        party_b = row[col_idx.get('乙方', 5)] if '乙方' in col_idx else row[5] if len(row) > 5 else None
        
        if not period or str(period).strip() == '':
            continue
        
        start, end = parse_period(period)
        if end is None:
            print(f"  ⚠️ 无法解析期限: {contract_name}")
            print(f"     期限原文: {str(period)[:150]}")
            continue
        
        remaining = (end - today).days
        
        # Get amount
        amount_val, amount_str = parse_amount(amount)
        
        # Get status text from various fields
        status_text = '正常'
        if status and str(status).strip():
            status_text = str(status).strip()
        elif period and '已终止' in str(period):
            status_text = '已终止'
        elif period and '已归档' in str(period):
            status_text = '已归档'
        
        all_contracts.append({
            'name': str(contract_name) if contract_name else '未命名',
            'company': company_name,
            'type': str(contract_type) if contract_type else '',
            'start': start,
            'end': end,
            'remaining': remaining,
            'status': status_text,
            'amount_val': amount_val,
            'amount_str': amount_str,
            'party_b': str(party_b) if party_b else '',
            'source': f"{excel_path}"
        })

print(f"\n\n{'='*80}")
print(f"📋 总计从Excel台账中解析出 {len(all_contracts)} 份有期限的合同")
print(f"{'='*80}")

# Show all
print("\n所有有期限的合同：")
for c in sorted(all_contracts, key=lambda x: x['remaining']):
    start_str = c['start'].strftime('%Y-%m-%d') if c['start'] else '未明确'
    if c['remaining'] <= 0:
        remain_text = f"已过期{abs(c['remaining'])}天"
    else:
        remain_text = f"剩余{c['remaining']}天"
    print(f"  {c['name']}")
    print(f"    公司: {c['company']} | 类型: {c['type']}")
    print(f"    期限: {start_str} ~ {c['end'].strftime('%Y-%m-%d')}")
    print(f"    状态: {remain_text} | 状态: {c['status']}")
    print(f"    金额: {c['amount_str']}")
    print()

# Filter upcoming
print(f"\n{'='*80}")
print("筛选结果（剩余 1-30 天）：")
print()
upcoming = [c for c in all_contracts if 0 < c['remaining'] <= 30]
if upcoming:
    for c in upcoming:
        start_str = c['start'].strftime('%Y-%m-%d') if c['start'] else '未明确'
        print(f"- {c['name']}")
        print(f"  到期日: {c['end'].strftime('%Y-%m-%d')}")
        print(f"  剩余: {c['remaining']}天")
        print(f"  公司: {c['company']}")
        print(f"  类型: {c['type']}")
        print(f"  金额: {c['amount_str']}")
        print(f"  乙方: {c['party_b']}")
        print(f"  状态: {c['status']}")
        print()
else:
    print("今日无合同即将到期")
    
    # Near-miss within 60 days
    near = [c for c in all_contracts if 0 < c['remaining'] <= 90]
    if near:
        print(f"\n（附：以下 {len(near)} 份合同在90天内到期，供参考）")
        for c in near:
            print(f"  - {c['name']} | 到期{c['end'].strftime('%Y-%m-%d')} | 剩余{c['remaining']}天")

# Also show expired count
expired = [c for c in all_contracts if c['remaining'] <= 0]
if expired:
    print(f"\n📌 已过期合同: {len(expired)} 份")
