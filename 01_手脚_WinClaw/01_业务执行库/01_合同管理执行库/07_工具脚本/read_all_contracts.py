import os
import zipfile
import xml.etree.ElementTree as ET
import json
import re
from pathlib import Path

base_dir = Path(r"D:\5AI-Workspace\合同管理库\03_合同模板\5.律师审核合同")
output_file = Path(r"D:\5AI-Workspace\合同管理库\all_contracts_analysis.json")

results = []
word_namespace = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def extract_text_from_docx(filepath):
    """从 docx 文件中提取纯文本"""
    try:
        with zipfile.ZipFile(filepath, 'r') as z:
            if 'word/document.xml' not in z.namelist():
                return None
            xml_content = z.read('word/document.xml')
        root = ET.fromstring(xml_content)
        texts = []
        for elem in root.iter():
            if elem.tag == word_namespace + 't':
                if elem.text:
                    texts.append(elem.text)
        return ' '.join(texts)
    except Exception as e:
        return f"[读取失败: {e}]"

def extract_text_from_doc(filepath):
    """旧 .doc 格式无法直接解析，标记需转换"""
    return "[旧版 .doc 格式，需 LibreOffice 转换后读取]"

def extract_key_info(text, filename):
    """从文本中提取关键合同信息"""
    info = {
        "文件名": filename,
        "合同名称": "",
        "合同类型": "",
        "甲/乙方": "",
        "合同金额": "",
        "合同期限": "",
        "签订日期": "",
        "关键条款": [],
        "律师审核意见": "",
        "页数": 0
    }
    
    if text.startswith("[旧版"):
        info["合同名称"] = filename.replace(".doc", "").replace(".docx", "").split("（")[0].strip()
        return info
    
    # 提取金额
    money_patterns = [
        r'(?:合同总价|合同金额|总金额|合同价款|采购总价|服务费|租赁费)[：:是为]?\s*[人民币]?\s*(?:大写)?[：:]*\s*[\d,]+\.?\d*\s*(?:元|万元)',
        r'金额[：:]\s*[\d,]+\.?\d*\s*(?:元|万元)',
        r'[\d,]+\s*(?:万元|元)\s*(?:整)?(?:\s*人民币)?'
    ]
    for p in money_patterns:
        m = re.findall(p, text[:3000])
        if m:
            info["合同金额"] = m[0].strip()
            break
    
    # 提取合同期限
    period_patterns = [
        r'(?:合同期限|服务期限|租赁期限|合作期限|协议期限)[：:是为]?\s*(.{0,30}?(?:年|月|日|至))',
        r'(?:自.{0,20}至.{0,20}(?:日|止))',
    ]
    for p in period_patterns:
        m = re.search(p, text[:3000])
        if m:
            info["合同期限"] = m.group(0).strip()[:80]
            break
    
    # 提取日期
    date_patterns = [
        r'20\d{2}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日',
        r'20\d{2}[-/]\d{1,2}[-/]\d{1,2}',
    ]
    for p in date_patterns:
        dates = re.findall(p, text[:2000])
        if dates:
            info["签订日期"] = dates[0]
            break
    
    # 合同类型识别
    type_keywords = {
        "采购合同": ["采购", "购销", "购买", "供货"],
        "服务合同": ["服务", "运维", "维保", "检测", "监测", "监理"],
        "工程合同": ["工程", "施工", "安装", "建设"],
        "租赁合同": ["租赁", "房屋租赁", "车辆租赁", "机械设备租赁"],
        "保险合同": ["保险", "投保", "保单"],
        "劳务合同": ["劳务", "人力资源", "派遣"],
        "代理合同": ["代理", "委托代理", "诉讼代理"],
        "框架协议": ["框架", "战略合作"],
        "补充协议": ["补充协议", "补充合同"],
        "规章制度": ["管理办法", "制度", "规定"],
        "法律文书": ["备忘录", "请示", "通知", "移交"],
        "技术合同": ["技术", "专利", "软件", "平台"],
    }
    for ctype, keywords in type_keywords.items():
        for kw in keywords:
            if kw in filename or kw in text[:500]:
                info["合同类型"] = ctype
                break
        if info["合同类型"]:
            break
    
    # 估算页数（每页约 500 字）
    info["页数"] = max(1, len(text) // 500)
    
    # 查找审核意见
    opinion_markers = ["审核意见", "律师意见", "法律意见", "修改意见", "审核结论", "审查意见"]
    for marker in opinion_markers:
        idx = text.find(marker)
        if idx > 0:
            info["律师审核意见"] = text[idx:idx+200].strip()[:200]
            break
    
    return info

all_files = list(base_dir.rglob("*"))
doc_files = [f for f in all_files if f.suffix.lower() in ['.docx', '.doc']]

print(f"找到 {len(doc_files)} 个合同文件")

for i, f in enumerate(doc_files):
    rel_path = str(f.relative_to(base_dir))
    print(f"[{i+1}/{len(doc_files)}] 读取: {f.name}")
    
    if f.suffix.lower() == '.docx':
        text = extract_text_from_docx(str(f))
    else:
        text = extract_text_from_doc(str(f))
    
    if text:
        info = extract_key_info(text, f.name)
        info["子目录"] = str(f.parent.relative_to(base_dir)) if f.parent != base_dir else ""
        info["相对路径"] = str(f.relative_to(base_dir))
        info["文本长度"] = len(text) if not text.startswith("[旧版") else 0
        info["文本预览"] = text[:500] if text and not text.startswith("[旧版") else ""
        results.append(info)

# 按子目录分组
grouped = {}
for r in results:
    subdir = r.get("子目录", "") or "根目录"
    if subdir not in grouped:
        grouped[subdir] = []
    grouped[subdir].append(r)

with open(output_file, 'w', encoding='utf-8') as f:
    json.dump({"总计": len(results), "分组": grouped, "详细": results}, f, ensure_ascii=False, indent=2)

print(f"\n完成! 共分析 {len(results)} 份合同，结果保存到 {output_file}")
