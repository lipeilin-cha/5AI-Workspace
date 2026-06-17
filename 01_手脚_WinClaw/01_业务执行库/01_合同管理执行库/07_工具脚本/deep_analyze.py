import json
from collections import Counter
import re

with open(r'D:\5AI-Workspace\合同管理库\合同审阅结果.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

contracts = data['合同']

# --- 关键词风险扫描 ---
print('='*70)
print('一、关键词风险扫描（每条合同文本前8000字）')
print('='*70)

risk_keywords = {
    '违约金不对等': ['违约金', '违约赔偿', '违约责'],
    '管辖条款不利': ['管辖', '仲裁', '法院'],
    '验收标准模糊': ['验收', '交付标准', '质量要求'],
    '质保条款缺失': ['质保', '保修', '质量保证'],
    '知识产权归属不清': ['知识产权', '专利', '技术成果'],
    '保密条款': ['保密', '商业秘密', '保密义务'],
    '付款条款': ['付款', '支付', '结算方式'],
    '不可抗力': ['不可抗力', '免责'],
    '争议解决': ['争议', '仲裁', '诉讼'],
    '合同解除': ['合同解除', '终止合同', '解除合同'],
}

# 合同类型关键词细化
type_detail = {}
types_detail = Counter()
type_keywords = {
    '污泥处置': ['污泥处置', '污泥运输', '污泥脱水', '污泥倒运'],
    '水质检测': ['水质检测', '第三方检测', '环境检测', '流量计检'],
    '污水处理药剂': ['污水处理药剂', '聚丙烯酰胺', '药剂采购'],
    '管网维护': ['管网', '给排水', '清淤', '管道'],
    '劳务分包': ['劳务分包', '劳务服务', '人力'],
    '房屋租赁': ['房屋租赁', '宿舍租赁', '办公楼租赁', '租房'],
    '车辆租赁': ['车辆租赁', '机械租赁', '设备租赁'],
    '法律顾问': ['法律顾问', '法律顾问服务', '法律顾问合同'],
    '诉讼代理': ['诉讼代理', '纠纷案件', '诉讼案'],
    '设备采购': ['设备采购', '采购合同', '购销合同'],
    '办公采购': ['办公用品', '办公设备', '办公家具'],
    '工装劳保': ['工装', '劳保鞋', '劳保工装'],
    '保险': ['保险', '投保', '保单'],
    '食堂物业': ['食堂', '物业', '供餐'],
    '零星维修': ['零星维修', '维修维护', '维修工程'],
    '垃圾处置': ['垃圾', '渗滤液', '环卫'],
    '充': ['充'],
}

for c in contracts:
    text = c.get('文本预览', '')
    name = c['合同名称']
    
    # 细化类型
    matched = False
    for dtype, kws in type_keywords.items():
        for kw in kws:
            if kw in name or kw in text[:500]:
                types_detail[dtype] += 1
                matched = True
                break
        if matched:
            break
    if not matched:
        types_detail['其他'] += 1

for t, n in types_detail.most_common():
    print(f'  {t}: {n} 份')

print()
print('='*70)
print('二、风险关键词命中统计')
print('='*70)
risk_hits = {}
for risk, kws in risk_keywords.items():
    count = 0
    for c in contracts:
        text = c.get('文本预览', '')
        if any(kw in text for kw in kws):
            count += 1
    risk_hits[risk] = count
    rate = count / len(contracts) * 100
    print(f'  {risk}: {count}/{len(contracts)} = {rate:.1f}%')

# 3. 合同大类
print()
print('='*70)
print('三、合同大类归并')
print('='*70)
big_categories = Counter()
big_map = {
    '运维技术类': ['污泥处置', '水质检测', '污水处理药剂', '管网维护', '设备采购', '零星维修', '垃圾处置'],
    '人力劳务类': ['劳务分包'],
    '租赁类': ['房屋租赁', '车辆租赁'],
    '行政保障类': ['办公采购', '工装劳保', '食堂物业', '法律顾问', '诉讼代理'],
    '保险类': ['保险'],
}
for c, n in types_detail.items():
    for big, subs in big_map.items():
        if c in subs:
            big_categories[big] += n
            break
    else:
        big_categories['其他'] += n

for k, v in big_categories.most_common():
    print(f'  {k}: {v} 份 = {v/len(contracts)*100:.1f}%')

# 4. 诉讼相关合同
print()
print('='*70)
print('四、诉讼/纠纷相关合同')
print('='*70)
lawsuit = []
for c in contracts:
    name = c['合同名称']
    text = c.get('文本预览', '')
    if any(kw in name or kw in text[:500] for kw in ['诉讼', '纠纷', '检察监督', '二审', '仲裁']):
        lawsuit.append({
            '文件': c['文件名'],
            '公司': c['公司'],
            '年份': c['年份'],
            '类型': '诉讼代理' if '代理' in name else '诉讼相关'
        })
print(f'  共计 {len(lawsuit)} 份')
for l in lawsuit:
    print(f'  [{l["年份"]}] {l["公司"]} / {l["文件"][:50]}')

# 5. 年度趋势
print()
print('='*70)
print('五、年度合同数量趋势')
print('='*70)
yearly = Counter()
for c in contracts:
    yearly[c['年份']] += 1
for y in sorted(yearly):
    bar = '█' * (yearly[y] // 2)
    print(f'  {y}: {bar} {yearly[y]} 份')
