import json
import re

with open(r'D:\5AI-Workspace\合同管理库\合同台账_完整版.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 1. 识别非合同文件
non_contract = []
contracts = []
non_keywords = ['管理办法', '制度', '请示', '通知', '备忘录', '移交', '回复']

for item in data['合同台账']:
    name = item['合同名称']
    is_non = False
    for kw in non_keywords:
        if kw in name:
            is_non = True
            non_contract.append(item)
            break
    if not is_non:
        contracts.append(item)

print(f'=== 非合同文件 ({len(non_contract)}份) ===')
for item in non_contract:
    print(f'  [{item["合同类型"]}] {item["合同名称"][:70]}')

print(f'\n=== 有效合同 ({len(contracts)}份) ===')

# 2. 识别公司为乙方的合同
company_names = ['河北雄安北排水环境科技有限公司', '河北雄安京水环境科技有限公司']
as_party_b = []
as_party_a = []
unknown = []

for item in contracts:
    party_a = item.get('甲方', '')
    party_b = item.get('乙方', '')
    name = item.get('合同名称', '')
    
    is_b_self = any(c in party_b for c in company_names)
    
    if is_b_self:
        as_party_b.append(item)
    else:
        as_party_a.append(item)

print(f'\n公司为甲方合同: {len(as_party_a)}')
print(f'公司为乙方合同: {len(as_party_b)}')

if as_party_b:
    print('\n=== 公司作为乙方的合同（不参与分类）===')
    for item in as_party_b:
        print(f'  {item["合同名称"][:70]}')

# 3. 金额分布
print('\n=== 甲方合同金额分布 ===')
money_ranges = {'<10万': 0, '10-40万': 0, '>=40万(重大)': 0, '未明确': 0}
for item in as_party_a:
    money_info = item.get('金额信息', [])
    if not money_info:
        money_ranges['未明确'] += 1
        continue
    max_val = 0
    found = False
    for m in money_info:
        content = m.get('内容', '')
        nums = re.findall(r'[\d,]+\.?\d*', content)
        for n in nums:
            try:
                val = float(n.replace(',', ''))
                if '万' in content:
                    val *= 10000
                max_val = max(max_val, val)
                found = True
            except:
                pass
    if not found:
        money_ranges['未明确'] += 1
    elif max_val >= 400000:
        money_ranges['>=40万(重大)'] += 1
    elif max_val >= 100000:
        money_ranges['10-40万'] += 1
    else:
        money_ranges['<10万'] += 1

for k, v in money_ranges.items():
    print(f'  {k}: {v}份')

# 4. 列出甲方合同的类型分布
from collections import Counter
type_cnt = Counter()
for item in as_party_a:
    type_cnt[item.get('合同类型', '未分类')] += 1
print('\n=== 甲方合同类型分布 ===')
for t, c in type_cnt.most_common():
    print(f'  {t}: {c}')

# 5. 列出金额>=40万和10-40万的具体合同
print('\n=== 金额>=40万（重大合同）==='),
for item in as_party_a:
    for m in item.get('金额信息', []):
        content = m.get('内容', '')
        nums = re.findall(r'[\d,]+\.?\d*', content)
        for n in nums:
            try:
                val = float(n.replace(',', ''))
                if '万' in content:
                    val *= 10000
                if val >= 400000:
                    print(f'  {item["合同名称"][:60]} | {content[:60]}')
                    break
            except:
                pass
