import json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

with open(r'D:\5AI-Workspace\合同管理库\合同台账_完整版.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

wb = openpyxl.Workbook()

# === Sheet 1: 合同台账 ===
ws = wb.active
ws.title = "合同台账"

# 样式
header_font = Font(name='微软雅黑', bold=True, size=11, color='FFFFFF')
header_fill = PatternFill(start_color='2F5496', end_color='2F5496', fill_type='solid')
data_font = Font(name='微软雅黑', size=10)
thin_border = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)
beipai_fill = PatternFill(start_color='D6E4F0', end_color='D6E4F0', fill_type='solid')
jingshui_fill = PatternFill(start_color='E2EFDA', end_color='E2EFDA', fill_type='solid')

# 表头
headers = ['序号', '所属公司', '合同名称', '合同类型', '甲方', '乙方', 
           '金额/价格', '合同期限', '付款方式', '成本类别', '律师审核日期', '路径']

for col, h in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col, value=h)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = thin_border

# 数据
for i, item in enumerate(data['合同台账']):
    row = i + 2
    is_beipai = '北排' in item.get('所属公司', '')
    fill = beipai_fill if is_beipai else jingshui_fill
    
    values = [
        item['序号'],
        item.get('所属公司', ''),
        item.get('合同名称', '')[:80],
        item.get('合同类型', ''),
        item.get('甲方', '')[:40],
        item.get('乙方', '')[:40],
        '; '.join([m.get('内容', '')[:40] for m in item.get('金额信息', [])])[:100],
        '; '.join(item.get('合同期限', []))[:80],
        '; '.join(item.get('付款方式', []))[:120],
        ', '.join(item.get('成本类别', [])),
        item.get('律师审核日期', ''),
        item.get('相对路径', '')[:80],
    ]
    
    for col, val in enumerate(values, 1):
        cell = ws.cell(row=row, column=col, value=val)
        cell.font = data_font
        cell.fill = fill
        cell.border = thin_border
        cell.alignment = Alignment(vertical='center', wrap_text=True)

# 列宽
col_widths = [6, 20, 45, 10, 22, 22, 30, 20, 30, 20, 12, 40]
for col, w in enumerate(col_widths, 1):
    ws.column_dimensions[get_column_letter(col)].width = w

# 冻结首行
ws.freeze_panes = 'A2'

# === Sheet 2: 成本分析 ===
ws2 = wb.create_sheet("成本构成分析")

cost_headers = ['成本类别', '合同数量', '占比', '涉及公司', '典型合同']
for col, h in enumerate(cost_headers, 1):
    cell = ws2.cell(row=1, column=col, value=h)
    cell.font = header_font
    cell.fill = PatternFill(start_color='548235', end_color='548235', fill_type='solid')
    cell.alignment = Alignment(horizontal='center', vertical='center')
    cell.border = thin_border

from collections import Counter, defaultdict
cost_counter = Counter()
cost_examples = defaultdict(list)
cost_companies = defaultdict(set)

for item in data['合同台账']:
    for c in item.get('成本类别', []):
        cost_counter[c] += 1
        cost_examples[c].append(item['合同名称'][:40])
        cost_companies[c].add(item.get('所属公司', '')[:15])

total = len(data['合同台账'])
for i, (cat, count) in enumerate(cost_counter.most_common()):
    row = i + 2
    values = [
        cat,
        count,
        f'{count/total*100:.1f}%',
        ', '.join(cost_companies[cat]),
        cost_examples[cat][0] if cost_examples[cat] else ''
    ]
    for col, val in enumerate(values, 1):
        cell = ws2.cell(row=row, column=col, value=val)
        cell.font = data_font
        cell.border = thin_border

ws2.column_dimensions['A'].width = 16
ws2.column_dimensions['B'].width = 10
ws2.column_dimensions['C'].width = 8
ws2.column_dimensions['D'].width = 30
ws2.column_dimensions['E'].width = 50

# === Sheet 3: 合同类型分布 ===
ws3 = wb.create_sheet("合同类型分布")

type_headers = ['合同类型', '数量', '占比']
for col, h in enumerate(type_headers, 1):
    cell = ws3.cell(row=1, column=col, value=h)
    cell.font = header_font
    cell.fill = PatternFill(start_color='BF8F00', end_color='BF8F00', fill_type='solid')
    cell.alignment = Alignment(horizontal='center')
    cell.border = thin_border

type_counter = Counter()
for item in data['合同台账']:
    type_counter[item.get('合同类型', '未分类')] += 1

for i, (t, c) in enumerate(type_counter.most_common()):
    row = i + 2
    ws3.cell(row=row, column=1, value=t).font = data_font
    ws3.cell(row=row, column=2, value=c).font = data_font
    ws3.cell(row=row, column=3, value=f'{c/total*100:.1f}%').font = data_font
    for col in range(1,4):
        ws3.cell(row=row, column=col).border = thin_border

ws3.column_dimensions['A'].width = 16
ws3.column_dimensions['B'].width = 10
ws3.column_dimensions['C'].width = 8

# === Sheet 4: 金额汇总 ===
ws4 = wb.create_sheet("金额信息汇总")

money_headers = ['合同名称', '公司', '金额信息', '合同期限']
for col, h in enumerate(money_headers, 1):
    cell = ws4.cell(row=1, column=col, value=h)
    cell.font = header_font
    cell.fill = PatternFill(start_color='843C0C', end_color='843C0C', fill_type='solid')
    cell.alignment = Alignment(horizontal='center')
    cell.border = thin_border

row = 2
for item in data['合同台账']:
    if item.get('金额信息'):
        ws4.cell(row=row, column=1, value=item['合同名称'][:60]).font = data_font
        ws4.cell(row=row, column=2, value=item.get('所属公司', '')[:20]).font = data_font
        ws4.cell(row=row, column=3, value='; '.join([m.get('内容','')[:60] for m in item['金额信息']])).font = data_font
        ws4.cell(row=row, column=4, value='; '.join(item.get('合同期限', [])[:3])).font = data_font
        for col in range(1,5):
            ws4.cell(row=row, column=col).border = thin_border
            ws4.cell(row=row, column=col).alignment = Alignment(wrap_text=True)
        row += 1

ws4.column_dimensions['A'].width = 50
ws4.column_dimensions['B'].width = 20
ws4.column_dimensions['C'].width = 50
ws4.column_dimensions['D'].width = 30

# === Sheet 5: 草稿版本 ===
ws5 = wb.create_sheet("草稿版本待归档")

draft_headers = ['文件名称', '路径']
for col, h in enumerate(draft_headers, 1):
    cell = ws5.cell(row=1, column=col, value=h)
    cell.font = header_font
    cell.fill = PatternFill(start_color='C00000', end_color='C00000', fill_type='solid')
    cell.alignment = Alignment(horizontal='center')
    cell.border = thin_border

for i, d in enumerate(data.get('草稿文件', [])):
    row = i + 2
    ws5.cell(row=row, column=1, value=d['名称'][:80]).font = data_font
    ws5.cell(row=row, column=2, value=d['路径']).font = data_font
    for col in range(1,3):
        ws5.cell(row=row, column=col).border = thin_border

ws5.column_dimensions['A'].width = 60
ws5.column_dimensions['B'].width = 50

# 保存
output_path = r'D:\5AI-Workspace\合同管理库\合同台账_完整版.xlsx'
wb.save(output_path)
print(f'Excel 台账已保存: {output_path}')
