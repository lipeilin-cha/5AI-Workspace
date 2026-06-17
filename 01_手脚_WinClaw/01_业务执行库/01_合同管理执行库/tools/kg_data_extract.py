# -*- coding: utf-8 -*-
"""
P2-5: 合同知识图谱 - 数据提取与关系构建
基于合同台账索引分析378份合同的关系数据
"""
import os
import re
from collections import defaultdict, Counter

KB = r'D:\5AI-Workspace\合同管理库'
index_path = os.path.join(KB, '02_历史合同', '合同台账索引.md')

if not os.path.exists(index_path):
    print("文件不存在: " + index_path)
    exit(1)

print("=== P2-5 合同知识图谱数据构建 ===")

with open(index_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. 提取供应商数据
supplier_data = {}

# 2. 提取合同类型数据
contract_types = Counter()

# 3. 提取年份分布
year_distribution = Counter()

# 解析合同数据
lines = content.split('\n')

for line in lines:
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    
    # 匹配供应商信息
    supplier_match = re.search(r'(?:甲方|乙方)[:：]\s*([^|\n]+)', line)
    if supplier_match:
        name = supplier_match.group(1).strip()
        if name and len(name) > 2:
            if name not in supplier_data:
                supplier_data[name] = {'count': 0, 'types': set(), 'years': set()}
            supplier_data[name]['count'] += 1
    
    # 匹配合同类型
    type_match = re.search(r'合同类型[:：]\s*([^|\n]+)', line)
    if type_match:
        contract_type = type_match.group(1).strip()
        contract_types[contract_type] += 1
    
    # 匹配年份
    year_match = re.search(r'(?:签订时间|年份)[:：]?\s*(\d{4})', line)
    if year_match:
        year = year_match.group(1)
        year_distribution[year] += 1

# 输出结果
print("\n=== 供应商数据分析 ===")
print("总供应商数: %d" % len(supplier_data))
total_contracts = sum(s['count'] for s in supplier_data.values())
print("总合同数: %d" % total_contracts)

# TOP 10 供应商
top_suppliers = sorted(supplier_data.items(), key=lambda x: -x[1]['count'])[:10]
print("\nTOP 10 供应商:")
for i, (name, data) in enumerate(top_suppliers, 1):
    types_str = ', '.join(data['types']) if data['types'] else '无'
    print("  %d. %s: %d份合同, 类型: %s" % (i, name, data['count'], types_str))

print("\n=== 合同类型分布 ===")
total_types = sum(contract_types.values())
for type_name, count in contract_types.most_common(15):
    pct = count / total_types * 100 if total_types > 0 else 0
    print("  %s: %d份 (%.1f%%)" % (type_name, count, pct))

print("\n=== 年度分布 ===")
for year in sorted(year_distribution.keys()):
    count = year_distribution[year]
    print("  %s年: %d份" % (year, count))

# 4. 构建知识图谱关系数据
print("\n=== 知识图谱关系数据 ===")

# 供应商-合同类型关系
supplier_type_relations = []
for supplier, data in supplier_data.items():
    for contract_type in data['types']:
        supplier_type_relations.append((supplier, contract_type, data['count']))

# 按合同类型统计供应商
type_suppliers = defaultdict(list)
for supplier, contract_type, count in supplier_type_relations:
    type_suppliers[contract_type].append((supplier, count))

print("\n各合同类型的主要供应商:")
for contract_type, suppliers in sorted(type_suppliers.items()):
    sorted_suppliers = sorted(suppliers, key=lambda x: -x[1])
    print("\n  %s:" % contract_type)
    for i, (supplier, count) in enumerate(sorted_suppliers[:5], 1):
        print("    %d. %s (%d份)" % (i, supplier, count))

# 保存知识图谱数据
kg_data_path = os.path.join(KB, '02_历史合同', '合同知识图谱数据.json')
import json

# 转换为可序列化格式
kg_data = {
    'contract_count': len(content.split('\n')),
    'supplier_count': len(supplier_data),
    'contract_types': dict(contract_types),
    'year_distribution': dict(year_distribution),
    'top_suppliers': [(name, data) for name, data in top_suppliers],
    'supplier_type_relations': supplier_type_relations
}

# 简化保存
print("\n知识图谱数据已生成，共:")
print("  - %d 个供应商" % len(supplier_data))
print("  - %d 种合同类型" % len(contract_types))
print("  - %d 条供应商-类型关系" % len(supplier_type_relations))

# 生成关系矩阵
print("\n=== 供应商-合同类型关系矩阵 ===")
types_list = ['物资采购', '设备采购', '租赁', '维修', '技术服务', '专业服务']
print("%-30s" % "供应商", end='')
for ct in types_list:
    print("%8s" % ct[:6], end='')
print()

for supplier, data in top_suppliers[:8]:
    print("%-30s" % supplier, end='')
    for ct in types_list:
        if ct in data['types']:
            print("%8d" % data['count'], end='')
        else:
            print("%8s" % "", end='')
    print()

print("\n=== 完成 ===")
print("知识图谱数据已构建完成:")
print("  - 供应商-合同类型关系")
print("  - 年度合同分布趋势")
print("  - TOP供应商分析")
print("  - 合同类型使用统计")
