import zipfile
import xml.etree.ElementTree as ET
import os
import re
import glob

def extract_text_from_docx(path):
    """从docx提取纯文本（前2000字符用于摘要）"""
    try:
        with zipfile.ZipFile(path) as z:
            with z.open('word/document.xml') as f:
                tree = ET.parse(f)
        ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        texts = []
        for elem in tree.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'):
            if elem.text:
                texts.append(elem.text)
        return ' '.join(texts)[:2000]
    except Exception as e:
        return f"[读取错误: {e}]"

def extract_key_info(text):
    """从文本中提取核心关键词"""
    keywords = []
    text_lower = text.lower()
    
    # 常见合同内容关键词
    if '保险' in text: keywords.append('保险服务')
    if '租赁' in text or '出租' in text: keywords.append('租赁')
    if '采购' in text or '购买' in text or '供货' in text: keywords.append('采购')
    if '律师' in text or '法律' in text: keywords.append('法律服务')
    if '劳务' in text or '派遣' in text: keywords.append('劳务派遣')
    if '体检' in text or '健康' in text: keywords.append('健康体检')
    if '办公' in text: keywords.append('办公用品/设备')
    if '广告' in text or '宣传' in text: keywords.append('广告宣传')
    if '软件' in text or '广联达' in text: keywords.append('软件服务')
    if '污泥' in text and '脱水' in text: keywords.append('污泥脱水服务')
    if '污泥' in text and '处置' in text: keywords.append('污泥处置')
    if '污泥' in text and '运输' in text: keywords.append('污泥运输')
    if '垃圾' in text: keywords.append('垃圾处置/环卫')
    if '公厕' in text or '化粪池' in text: keywords.append('化粪池清掏/公厕')
    if '污水' in text and '药剂' in text: keywords.append('污水处理药剂')
    if '污水' in text and '处理' in text: keywords.append('污水处理运营')
    if '聚丙烯酰胺' in text or 'PAM' in text.upper(): keywords.append('聚丙烯酰胺采购')
    if '潜污泵' in text: keywords.append('潜污泵采购/维修')
    if '车辆' in text and '保险' in text: keywords.append('车辆保险')
    if '车辆' in text and '维修' in text: keywords.append('车辆维修保养')
    if '船舶' in text or '船' in text: keywords.append('船舶服务')
    if '工装' in text or '劳保' in text: keywords.append('劳保工装')
    if '检测' in text or '检验' in text: keywords.append('检测服务')
    if '管材' in text or '管件' in text: keywords.append('管材管件采购')
    if '互联网' in text or '宽带' in text or '专线' in text: keywords.append('互联网/专线')
    if '监控' in text or '视频' in text: keywords.append('视频监控')
    if '联通' in text: keywords.append('联通通信服务')
    if '食堂' in text or '超市' in text or '食品' in text: keywords.append('超市/食品供应')
    if '消防' in text or '灭火器' in text: keywords.append('消防器材')
    if '危废' in text or '危险废物' in text: keywords.append('危废处置')
    if '防腐' in text: keywords.append('防腐施工')
    if '桶装水' in text or '饮用水' in text: keywords.append('桶装水供应')
    if '药品' in text or '防暑' in text: keywords.append('药品采购')
    if '招标' in text and '代理' in text: keywords.append('招标代理')
    if '财税' in text or '税务' in text or '涉税' in text: keywords.append('财税服务')
    if '审计' in text: keywords.append('审计服务')
    if '资产评估' in text: keywords.append('资产评估')
    if '排污口' in text or '论证' in text: keywords.append('环保技术服务')
    if '职业病' in text: keywords.append('职业卫生技术服务')
    if '消毒' in text: keywords.append('消毒系统改造')
    if 'MBR' in text or '膜' in text: keywords.append('MBR膜采购')
    if '电瓶' in text: keywords.append('电瓶采购')
    if '三轮车' in text: keywords.append('三轮车采购')
    if '垃圾桶' in text: keywords.append('垃圾桶采购')
    if '工器具' in text: keywords.append('工器具采购')
    if '井圈' in text or '井盖' in text: keywords.append('井圈井盖采购')
    if '化验' in text: keywords.append('化验室采购')
    if '污泥浓度' in text: keywords.append('仪表采购')
    if '翻新' in text: keywords.append('船舶翻新')
    if '看护' in text or '停靠' in text: keywords.append('船舶停靠看护')
    if '气泵' in text or '隔膜泵' in text: keywords.append('气泵/隔膜泵')
    if '智能' in text and '管控' in text: keywords.append('智能管控平台')
    if '电子工牌' in text: keywords.append('电子工牌')
    if '应急' in text and '预案' in text: keywords.append('应急预案')
    if '零星工程' in text or '维修工程' in text: keywords.append('零星工程/维修')
    if '污水倒运' in text or '倒运' in text: keywords.append('污水倒运')
    if '流量计' in text: keywords.append('计量检测')
    if '船只' in text: keywords.append('船只采购')
    if '库房' in text: keywords.append('库房改造')
    if '水环境' in text and '案例' in text: keywords.append('活动推广')
    if '农民工' in text: keywords.append('农民工工资保障')
    if '土地' in text and '租赁' in text: keywords.append('土地租赁')
    if '污水站' in text and '管护' in text: keywords.append('管护平台建设')
    if '管护' in text and '平台' in text: keywords.append('管护平台维保')
    if '烟感' in text: keywords.append('烟感系统')
    if '管道' in text and ('检测' in text or '清淤' in text): keywords.append('管道检修')
    if '沉淀' in text or '沉降' in text: keywords.append('沉淀池改造')
    
    # 尝试提取金额
    amount_patterns = [
        r'合同(?:总价|金额)[：:]\s*(\d[\d,.]*)',
        r'(?:中标|成交)金[额][：:]\s*(\d[\d,.]*)',
        r'年[租]金[：:]\s*(\d[\d,.]*)',
        r'(?:元|万元)[，,\s]',
    ]
    
    return ', '.join(keywords) if keywords else '（详见原文）'

def main():
    base = r"D:\5AI-Workspace\合同管理库\02_历史合同-docx版\雄安北排"
    
    for year in ['2022', '2023', '2024', '2025']:
        year_dir = os.path.join(base, year)
        files = sorted(glob.glob(os.path.join(year_dir, '*.docx')))
        
        print(f"\n## {year}年（共{len(files)}份）\n")
        
        for i, fpath in enumerate(files, 1):
            fname = os.path.basename(fpath)
            # 从文件名提取合同编号和名称
            fname_clean = fname.replace('.docx', '')
            
            # 读取内容
            text = extract_text_from_docx(fpath)
            summary = extract_key_info(text)
            
            # 提取供应商
            supplier = "（待确认）"
            # 供应商常见模式
            supplier_patterns = [
                r'乙方[：:]\s*([^\n\r]{2,30})',
                r'受托方[：:]\s*([^\n\r]{2,30})',
                r'出租方[：:]\s*([^\n\r]{2,30})',
            ]
            for pat in supplier_patterns:
                m = re.search(pat, text)
                if m:
                    supplier = m.group(1).strip()
                    break
            
            print(f"| {i} | {fname_clean[:40]} | {summary[:60]} |")
        
        print()

if __name__ == '__main__':
    main()
