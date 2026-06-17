import os
import re
import json
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime

base = Path(r"D:\5AI-Workspace\合同管理库\03_合同模板\5.律师审核合同")
output = Path(r"D:\5AI-Workspace\合同管理库\合同台账_完整版.json")
WORD_NS = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def extract_docx_text(path):
    try:
        with zipfile.ZipFile(path, 'r') as z:
            if 'word/document.xml' not in z.namelist():
                return ""
            xml_content = z.read('word/document.xml')
        root = ET.fromstring(xml_content)
        texts = []
        for elem in root.iter():
            if elem.tag == WORD_NS + 't':
                if elem.text:
                    texts.append(elem.text)
        return ' '.join(texts)
    except:
        return ""

# 读取全局合同数据
all_contracts = []  # {path, text, name, relative}

# 先收集所有 docx（包括刚转换的）
for f in base.rglob("*.docx"):
    rel = str(f.relative_to(base))
    text = extract_docx_text(str(f))
    all_contracts.append({
        "path": str(f),
        "relative": rel,
        "name": f.name,
        "text": text,
        "text_len": len(text)
    })

print(f"共 {len(all_contracts)} 个 docx 文件")

# === 版本整理 ===
# 规则：按序号+核心关键词分组，识别终版/初版/修改版
def normalize_name(name):
    """提取合同核心标识"""
    n = name.replace('.docx', '')
    # 去掉版本标记
    n = re.sub(r'[-_]\s*(修改|修正版|二次审核|最终版|终版|初稿|最终稿|最终单位|改版|审核版)\s*[\d.\-]*', '', n)
    n = re.sub(r'\(\d+\)', '', n)  # (1) (2)
    n = re.sub(r'\(盈科律师\d+\)', '', n)
    n = re.sub(r'[-_]\s*\d+\.\d+\.\d+', '', n)  # 日期
    n = re.sub(r'^\d+[\.\-\s]*', '', n)  # 序号
    n = re.sub(r'\s+', ' ', n).strip()
    return n

def is_final(name):
    """判断是否为终版"""
    finals = ['终版', '最终版', '最终稿', '终稿', '签订', '修订', '修改12-13', '修正版', '改版']
    for fw in finals:
        if fw in name:
            return True
    # 没有明确版本标记且不是"初稿"的，算终版
    drafts = ['初稿', '草稿', '二次审核', '回答']
    for dw in drafts:
        if dw in name:
            return False
    return True

# 分组
groups = {}
for c in all_contracts:
    key = normalize_name(c['name'])
    if key not in groups:
        groups[key] = []
    groups[key].append(c)

# 分类：终版 vs 草稿版
finals = []
drafts = []
for key, items in groups.items():
    # 该组内排序：终版优先
    f_list = [i for i in items if is_final(i['name'])]
    d_list = [i for i in items if not is_final(i['name'])]
    
    if f_list:
        # 终版取最新修改的（文件路径中有最新日期的）
        f_list.sort(key=lambda x: x['text_len'], reverse=True)  # 内容最丰富的
        finals.append(f_list[0])
    if d_list:
        drafts.extend(d_list)
    if not f_list and not d_list:
        finals.extend(items)

# 去重后的终版列表（去同名重复）
seen = set()
unique_finals = []
for c in finals:
    nkey = normalize_name(c['name'])
    if nkey not in seen:
        seen.add(nkey)
        unique_finals.append(c)

print(f"版本整理: 终版 {len(unique_finals)} 份, 草稿版 {len(drafts)} 份")

# === 全面阅读：提取关键信息 ===
def extract_party(text, name):
    """提取合同主体"""
    result = {"甲方": "", "乙方": "", "其他方": ""}
    patterns = [
        r'甲方[：:]\s*(.{2,30}?(?:有限公司|公司|服务中心|维修部|分公司))',
        r'采购方[（(]甲方[）)][：:]?\s*(.{2,30}?(?:有限公司|公司))',
        r'供货方[（(]乙方[）)][：:]?\s*(.{2,30}?(?:有限公司|公司))',
        r'乙方[：:]\s*(.{2,30}?(?:有限公司|公司|分公司|服务中心|维修部))',
        r'出租方[（(]甲方[）)][：:]?\s*(.{2,30})',
        r'承租方[（(]乙方[）)][：:]?\s*(.{2,30}?(?:有限公司|公司))',
        r'委托方[（(]甲方[）)][：:]?\s*(.{2,30})',
        r'受托方[（(]乙方[）)][：:]?\s*(.{2,30}?(?:有限公司|公司))',
    ]
    for p in patterns:
        m = re.search(p, text[:3000])
        if m:
            val = m.group(1).strip()
            if '甲方' in p or '采购方' in p or '出租方' in p or '委托方' in p:
                if not result["甲方"]:
                    result["甲方"] = val
            else:
                if not result["乙方"]:
                    result["乙方"] = val
    return result

def extract_money(text):
    """提取金额相关"""
    money_info = []
    patterns = [
        (r'(?:合同总价|合同总额|总金额|合同价款)[：:是为]?\s*[人民币]*\s*[\d,]+\.?\d*\s*(?:万元|元)', '总价'),
        (r'(?:服务费|采购总价)[：:是为]?\s*[\d,]+\.?\d*\s*(?:万元|元)', '服务费'),
        (r'单价[：:]\s*[\d,]+\.?\d*\s*元', '单价'),
        (r'(?:大写).{0,20}?[壹贰叁肆伍陆柒捌玖拾佰仟万亿].{0,30}?(?:元整|整)', '大写金额'),
        (r'[\d,]+\s*元\s*/\s*(?:吨|台|次|月|年|人)', '单价'),
    ]
    for p, label in patterns:
        ms = re.findall(p, text[:5000])
        for m in ms:
            money_info.append({"类型": label, "内容": m.strip()})
    return money_info[:5]  # 取前5个

def extract_period(text):
    """提取合同期限"""
    periods = []
    patterns = [
        r'(?:合同期限|服务期限|租赁期限|协议期限|合作期限|合同有效期)[：:是为]?\s*(.{0,50}?(?:年|月|日|止))',
        r'自.{0,30}至.{0,30}(?:日|止)',
        r'租期.{0,20}(?:年|月)',
        r'有效期为\s*.{0,30}(?:年|月)',
    ]
    for p in patterns:
        ms = re.findall(p, text[:3000])
        for m in ms:
            periods.append(m.strip()[:100])
    return list(set(periods))[:3]

def extract_payment(text):
    """提取付款方式"""
    pay_patterns = [
        (r'(?:付款|支付|结算|尾款|预付款|进度款).{0,80}?(?:。|；)', '付款条款'),
        (r'(?:支付方式|结算方式)[：:].{0,100}', '支付方式'),
    ]
    payments = []
    for p, label in pay_patterns:
        ms = re.findall(p, text[:8000])
        for m in ms:
            payments.append(m.strip()[:120])
    return payments[:5]

def extract_cost_items(text):
    """提取成本构成项"""
    cost_keywords = {
        "人工/劳务": ["劳务费", "人工费", "工资", "派遣", "劳务"],
        "设备/材料": ["设备", "材料", "配件", "管材", "管件", "药剂", "聚丙烯酰胺"],
        "运输/物流": ["运输", "倒运", "运费", "车辆"],
        "检测/监测": ["检测", "监测", "水质", "化验"],
        "维修/维保": ["维修", "维保", "保养", "维护"],
        "保险": ["保险", "投保", "保费"],
        "工程/施工": ["工程", "施工", "装修"],
        "技术服务": ["技术服务", "技术咨询", "论证"],
        "租赁": ["租赁", "租金", "租用"],
        "污泥处理": ["污泥", "脱水", "处置"],
        "水电/能源": ["电费", "水费", "燃气"],
        "通讯/网络": ["宽带", "专线", "互联网"],
        "广告/宣传": ["广告", "宣传", "印刷", "装饰"],
        "法律服务": ["诉讼", "代理", "法律"],
    }
    found = []
    for category, keywords in cost_keywords.items():
        for kw in keywords:
            if kw in text[:2000] or kw in name:
                found.append(category)
                break
    return list(set(found))

def extract_security(text):
    """提取保证金/担保"""
    securities = []
    patterns = [
        r'(?:保证金|履约保证金|质保金|押金).{0,60}?(?:。|；|\d+元|\d+万元)',
    ]
    for p in patterns:
        ms = re.findall(p, text[:5000])
        for m in ms:
            securities.append(m.strip()[:100])
    return securities[:3]

# 生成台账
ledger = []
for c in unique_finals:
    text = c['text']
    name = c['name']
    rel = c['relative']
    
    party = extract_party(text, name)
    money = extract_money(text)
    period = extract_period(text)
    payments = extract_payment(text)
    costs = extract_cost_items(text)
    securities = extract_security(text)
    
    # 确定公司归属
    if '京水' in c['relative'] or '京水' in name:
        company = '河北雄安京水环境科技有限公司'
    else:
        company = '河北雄安北排水环境科技有限公司'
    
    # 合同类型
    type_map = {
        '采购': '采购合同', '服务': '服务合同', '工程': '工程合同',
        '租赁': '租赁合同', '保险': '保险合同', '劳务': '劳务合同',
        '代理': '代理合同', '补充协议': '补充协议', '技术': '技术服务',
        '管理': '规章制度', '请示': '法律文书', '通知': '法律文书',
        '备忘录': '法律文书', '移交': '法律文书', '框架': '框架协议',
        '广告': '广告/宣传', '维修': '维修服务', '运输': '运输服务',
        '通讯': '通讯服务', '检测': '检测服务',
    }
    ctype = '其他'
    for kw, tp in type_map.items():
        if kw in name:
            ctype = tp
            break
    
    # 提取审核日期
    date_match = re.search(r'20\d{6}', name)
    review_date = date_match.group(0) if date_match else ""
    if review_date:
        review_date = f"{review_date[:4]}-{review_date[4:6]}-{review_date[6:8]}"
    
    ledger.append({
        "序号": len(ledger) + 1,
        "所属公司": company,
        "合同名称": name.replace('.docx', ''),
        "合同类型": ctype,
        "甲方": party["甲方"],
        "乙方": party["乙方"],
        "金额信息": money,
        "合同期限": period,
        "付款方式": payments,
        "成本类别": costs,
        "保证金/担保": securities,
        "律师审核日期": review_date,
        "文本长度": c['text_len'],
        "相对路径": rel,
        "一级目录": rel.split('\\')[0] if '\\' in rel else '根目录',
    })

# 按公司分组
beipai = [l for l in ledger if '北排' in l['所属公司']]
jingshui = [l for l in ledger if '京水' in l['所属公司']]

result = {
    "生成时间": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    "终版合同数": len(unique_finals),
    "草稿版本数": len(drafts),
    "转换成功_doc": 27,
    "北排公司合同": len(beipai),
    "京水公司合同": len(jingshui),
    "合同台账": ledger,
    "草稿文件": [{"名称": d['name'], "路径": d['relative']} for d in drafts],
}

with open(output, 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"\n台账已生成: {output}")
print(f"北排: {len(beipai)} 份, 京水: {len(jingshui)} 份")
