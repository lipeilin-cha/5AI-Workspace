import json
from collections import Counter

with open(r'D:\5AI-Workspace\合同管理库\合同审阅结果.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

contracts = data['合同']

print('='*60)
print('一、按公司+年份统计')
print('='*60)
company_year = Counter()
for c in contracts:
    key = f"{c['公司']}/{c['年份']}"
    company_year[key] += 1
for k, v in sorted(company_year.items()):
    print(f'  {k}: {v} 份')

print()
print('='*60)
print('二、合同类型分布')
print('='*60)
types = Counter(c['合同类型'] for c in contracts)
for t, n in types.most_common():
    print(f'  {t}: {n} 份')

print()
print('='*60)
print('三、高频对方单位 Top 30')
print('='*60)
parties = Counter(c['对方单位'] for c in contracts if c['对方单位'] and len(c['对方单位']) >= 4)
for p, n in parties.most_common(30):
    print(f'  {p}: {n} 份')

print()
print('='*60)
print('四、按公司汇总')
print('='*60)
companies = Counter(c['公司'] for c in contracts)
for k, v in companies.most_common():
    print(f'  {k}: {v} 份')

print()
print('='*60)
print('五、数据提取质量')
print('='*60)
has_amount = [c for c in contracts if c['合同金额']]
has_date = [c for c in contracts if c['签订日期']]
has_party = [c for c in contracts if c['对方单位']]
has_name = [c for c in contracts if c['合同名称']]
total = len(contracts)
print(f'  合同名称: {len(has_name)}/{total} = {len(has_name)/total*100:.1f}%')
print(f'  对方单位: {len(has_party)}/{total} = {len(has_party)/total*100:.1f}%')
print(f'  合同金额: {len(has_amount)}/{total} = {len(has_amount)/total*100:.1f}%')
print(f'  签订日期: {len(has_date)}/{total} = {len(has_date)/total*100:.1f}%')
