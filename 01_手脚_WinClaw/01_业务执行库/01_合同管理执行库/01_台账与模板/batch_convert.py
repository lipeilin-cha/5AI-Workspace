# -*- coding: utf-8 -*-
"""
合同模板批量转换脚本
将 03_合同模板 下 16 类合同的制式版和示例版 .md 文件转换为排版精良的 .docx
含表格的 .md 同时生成 .xlsx
"""

import os
import re
import sys

# 设置 stdout 为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = r"D:\5AI-Workspace\合同管理库\03_合同模板"

# ============ 排版参数 ============
PAGE_MARGINS = (2.54, 2.54, 3.18, 3.18)  # top, bottom, left, right (cm)
FONT_MAIN = '宋体'
FONT_TITLE = '黑体'
FONT_SIZE_BODY = 12  # pt
FONT_SIZE_T1 = 18  # 一级标题
FONT_SIZE_T2 = 15  # 二级标题
FONT_SIZE_T3 = 13  # 三级标题
FONT_SIZE_TABLE = 9  # 表格字号
FONT_SIZE_FILL = 10  # 填空位字号
LINE_SPACING = 1.5
FILL_COLOR = 'FF0000'  # 填空位红色
TABLE_HEADER_BG = 'D6E4F0'  # 浅蓝表头
TABLE_HEADER_FONT_SIZE = 9
TABLE_HEADER_ALIGN = 'center'

# ============ 生成 docx 文件名映射 ============
SKIP_PATTERNS = ['阶段四修改']  # 跳过中间版本


def setup_page(doc):
    """设置页面边距"""
    section = doc.sections[0]
    section.top_margin = Cm(PAGE_MARGINS[0])
    section.bottom_margin = Cm(PAGE_MARGINS[1])
    section.left_margin = Cm(PAGE_MARGINS[2])
    section.right_margin = Cm(PAGE_MARGINS[3])


def add_footer_page_number(doc):
    """添加页脚页码"""
    section = doc.sections[0]
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fldChar1 = parse_xml(r'<w:fldChar {} w:fldCharType="begin"/>'.format(nsdecls('w')))
    run._r.append(fldChar1)
    run2 = p.add_run()
    instrText = parse_xml(r'<w:instrText {} xml:space="preserve"> PAGE </w:instrText>'.format(nsdecls('w')))
    run2._r.append(instrText)
    run3 = p.add_run()
    fldChar2 = parse_xml(r'<w:fldChar {} w:fldCharType="end"/>'.format(nsdecls('w')))
    run3._r.append(fldChar2)
    for r in [run, run2, run3]:
        r.font.size = Pt(9)
        r.font.name = FONT_MAIN
        r._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_MAIN)


def apply_paragraph_style(paragraph, font_name=FONT_MAIN, font_size=Pt(FONT_SIZE_BODY), 
                           bold=False, alignment=None, color=None, first_line_indent=None,
                           space_before=None, space_after=None):
    """统一应用段落样式"""
    pf = paragraph.paragraph_format
    pf.line_spacing = LINE_SPACING
    if first_line_indent:
        pf.first_line_indent = first_line_indent
    if space_before is not None:
        pf.space_before = space_before
    if space_after is not None:
        pf.space_after = space_after
    if alignment is not None:
        paragraph.alignment = alignment
    
    for run in paragraph.runs:
        run.font.name = font_name
        run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
        run.font.size = font_size
        run.font.bold = bold
        if color:
            run.font.color.rgb = RGBColor.from_string(color)


def process_inline_formatting(para, text):
    """
    处理行内格式：
    - **粗体**
    - ___ 填空位（红色下划线）
    - --- 分割线
    返回是否添加了内容
    """
    # 分割线
    if re.match(r'^---+$', text.strip()):
        return False
    
    # 解析混合格式
    parts = re.split(r'(\*\*[^*]+\*\*|______|___)', text)
    has_content = any(p.strip() for p in parts if not re.match(r'^\*+$', p.strip()) and p.strip() != '___')
    
    for part in parts:
        if not part:
            continue
        if part == '______' or part == '___':
            # 填空位：红色下划线
            run = para.add_run('______')
            run.font.name = FONT_MAIN
            run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_MAIN)
            run.font.size = Pt(FONT_SIZE_FILL)
            run.font.color.rgb = RGBColor.from_string(FILL_COLOR)
            run.font.underline = True
            continue
        if part.startswith('**') and part.endswith('**'):
            # 粗体
            inner = part[2:-2]
            run = para.add_run(inner)
            run.font.name = FONT_MAIN
            run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_MAIN)
            run.font.size = Pt(FONT_SIZE_BODY)
            run.font.bold = True
            continue
        # 普通文本
        run = para.add_run(part)
        run.font.name = FONT_MAIN
        run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_MAIN)
        run.font.size = Pt(FONT_SIZE_BODY)
    
    return has_content


def parse_markdown_table(lines, start_idx):
    """解析 Markdown 表格，返回 (rows_list, end_idx)"""
    rows = []
    i = start_idx
    header_line = lines[i].strip()
    sep_line = lines[i+1].strip() if i+1 < len(lines) else ''
    
    # 验证是否是表格
    if not header_line.startswith('|') or '|' not in header_line:
        return None, start_idx
    if not re.match(r'^[\|\s: -]+$', sep_line):
        return None, start_idx
    
    # 解析表头
    header_cells = [c.strip() for c in header_line.split('|')[1:-1]]
    rows.append(header_cells)
    
    # 解析对齐
    sep_cells = sep_line.split('|')[1:-1]
    alignments = []
    for sc in sep_cells:
        sc = sc.strip()
        if sc.startswith(':') and sc.endswith(':'):
            alignments.append('center')
        elif sc.endswith(':'):
            alignments.append('right')
        else:
            alignments.append('left')
    
    # 跳过第一行空行（如果有的话）
    j = i + 2
    if j < len(lines) and lines[j].strip() == '| | |':
        j += 1
    
    # 解析数据行
    while j < len(lines):
        line = lines[j].strip()
        if not line.startswith('|') or '|' not in line:
            break
        cells = [c.strip() for c in line.split('|')[1:-1]]
        # 过滤掉纯空行（所有单元格都是 --- 或空的）
        if all(c in ('', '---', '——') for c in cells):
            j += 1
            continue
        rows.append(cells)
        j += 1
    
    return (rows, alignments), j


def add_table_to_docx(doc, rows, alignments, is_first_in_doc=False):
    """向 docx 添加表格，返回最后一个段落"""
    # 表格前空行
    if not is_first_in_doc:
        p = doc.add_paragraph()
        apply_paragraph_style(p, font_size=Pt(6), space_before=Pt(0), space_after=Pt(0))
    
    num_cols = max(len(row) for row in rows)
    table = doc.add_table(rows=len(rows), cols=num_cols)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    for row_idx, row_data in enumerate(rows):
        for col_idx, cell_text in enumerate(row_data):
            if col_idx >= num_cols:
                break
            cell = table.cell(row_idx, col_idx)
            cell.text = ''
            p = cell.paragraphs[0]
            
            # 表头行样式
            if row_idx == 0:
                shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{TABLE_HEADER_BG}"/>')
                cell._tc.get_or_add_tcPr().append(shading)
                run = p.add_run(cell_text)
                run.font.name = FONT_TITLE
                run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_TITLE)
                run.font.size = Pt(TABLE_HEADER_FONT_SIZE)
                run.font.bold = True
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                # 单元格内容可能含行内格式
                # 简化处理：直接加文本，填空位红色
                parts = re.split(r'(\*\*[^*]+\*\*|______|___)', cell_text)
                for part in parts:
                    if not part:
                        continue
                    if part == '______' or part == '___':
                        run = p.add_run('______')
                        run.font.size = Pt(FONT_SIZE_TABLE)
                        run.font.color.rgb = RGBColor.from_string(FILL_COLOR)
                        run.font.underline = True
                    elif part.startswith('**') and part.endswith('**'):
                        run = p.add_run(part[2:-2])
                        run.font.size = Pt(FONT_SIZE_TABLE)
                        run.font.bold = True
                    else:
                        run = p.add_run(part)
                        run.font.size = Pt(FONT_SIZE_TABLE)
                    run.font.name = FONT_MAIN
                    run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_MAIN)
                
                # 对齐
                if col_idx < len(alignments):
                    if alignments[col_idx] == 'center':
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    elif alignments[col_idx] == 'right':
                        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    
    # 表格后空行
    p = doc.add_paragraph()
    apply_paragraph_style(p, font_size=Pt(6), space_before=Pt(0), space_after=Pt(0))
    
    return p


def md_to_docx(md_path, docx_path):
    """将 Markdown 文件转换为排版精良的 docx"""
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    
    doc = Document()
    setup_page(doc)
    add_footer_page_number(doc)
    
    # 默认字体设置
    style = doc.styles['Normal']
    font = style.font
    font.name = FONT_MAIN
    font.size = Pt(FONT_SIZE_BODY)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), FONT_MAIN)
    pf = style.paragraph_format
    pf.line_spacing = LINE_SPACING
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)
    
    i = 0
    first_element = True
    in_blockquote = False
    
    while i < len(lines):
        line = lines[i]
        
        # 跳过 HTML 注释
        if line.strip().startswith('<!--') and '-->' in line:
            i += 1
            continue
        
        # 空行
        if not line.strip():
            if first_element:
                i += 1
                continue
            i += 1
            continue
        
        # 引用块
        if line.strip().startswith('> '):
            quote_text = line.strip()[2:]
            p = doc.add_paragraph()
            # 处理行内格式
            has_fill = process_inline_formatting(p, quote_text)
            # 引用块缩进
            p.paragraph_format.left_indent = Cm(1)
            # 引用块灰色字体
            for run in p.runs:
                if run.font.color.rgb is None or str(run.font.color.rgb) == '000000':
                    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
            first_element = False
            i += 1
            continue
        
        stripped = line.strip()
        
        # 分割线
        if re.match(r'^---+$', stripped):
            # 添加分割线
            p = doc.add_paragraph()
            pPr = p._p.get_or_add_pPr()
            pBdr = parse_xml(
                f'<w:pBdr {nsdecls("w")}>'
                f'<w:bottom w:val="single" w:sz="6" w:space="1" w:color="auto"/>'
                f'</w:pBdr>'
            )
            pPr.append(pBdr)
            first_element = False
            i += 1
            continue
        
        # 一级标题 # ...
        if stripped.startswith('# ') and not stripped.startswith('## '):
            title_text = stripped[2:]
            p = doc.add_paragraph()
            run = p.add_run(title_text)
            run.font.name = FONT_TITLE
            run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_TITLE)
            run.font.size = Pt(FONT_SIZE_T1)
            run.font.bold = True
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(12)
            p.paragraph_format.line_spacing = 1.2
            first_element = False
            i += 1
            continue
        
        # 二级标题 ## ...
        if stripped.startswith('## ') and not stripped.startswith('### '):
            title_text = stripped[3:]
            p = doc.add_paragraph()
            run = p.add_run(title_text)
            run.font.name = FONT_TITLE
            run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_TITLE)
            run.font.size = Pt(FONT_SIZE_T2)
            run.font.bold = True
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.3
            first_element = False
            i += 1
            continue
        
        # 三级标题 ### ...
        if stripped.startswith('### ') and not stripped.startswith('#### '):
            title_text = stripped[4:]
            p = doc.add_paragraph()
            run = p.add_run(title_text)
            run.font.name = FONT_TITLE
            run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_TITLE)
            run.font.size = Pt(FONT_SIZE_T3)
            run.font.bold = True
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(4)
            first_element = False
            i += 1
            continue
        
        # 四级标题 #### ...
        if stripped.startswith('#### '):
            title_text = stripped[5:]
            p = doc.add_paragraph()
            run = p.add_run(title_text)
            run.font.name = FONT_TITLE
            run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_TITLE)
            run.font.size = Pt(12)
            run.font.bold = True
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(3)
            first_element = False
            i += 1
            continue
        
        # Markdown 表格
        result = parse_markdown_table(lines, i)
        if result[0] is not None:
            (rows, alignments), next_i = result
            add_table_to_docx(doc, rows, alignments, is_first_in_doc=first_element)
            first_element = False
            i = next_i
            continue
        
        # 普通段落
        p = doc.add_paragraph()
        has_content = process_inline_formatting(p, stripped)
        
        if has_content or not first_element:
            first_element = False
        
        i += 1
    
    doc.save(docx_path)
    return True


def md_to_xlsx(md_path, xlsx_path):
    """将 Markdown 表格文件转换为 xlsx"""
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    
    # 收集所有表格
    tables = []
    i = 0
    while i < len(lines):
        result = parse_markdown_table(lines, i)
        if result[0] is not None:
            (rows, alignments), next_i = result
            tables.append((rows, alignments))
            i = next_i
        else:
            i += 1
    
    if not tables:
        return False
    
    wb = Workbook()
    
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    header_fill = PatternFill(start_color=TABLE_HEADER_BG, end_color=TABLE_HEADER_BG, fill_type='solid')
    header_font = Font(name=FONT_TITLE, size=TABLE_HEADER_FONT_SIZE, bold=True)
    body_font = Font(name=FONT_MAIN, size=TABLE_HEADER_FONT_SIZE)
    fill_font = Font(name=FONT_MAIN, size=TABLE_HEADER_FONT_SIZE, color=FILL_COLOR, underline='single')
    
    center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
    right_align = Alignment(horizontal='right', vertical='center', wrap_text=True)
    left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)
    
    align_map = {'center': center_align, 'right': right_align, 'left': left_align}
    
    sheet_count = 0
    for rows, alignments in tables:
        sheet_count += 1
        sheet_name = f'表格{sheet_count}' if len(tables) > 1 else 'Sheet1'
        if sheet_count == 1:
            ws = wb.active
            ws.title = sheet_name
        else:
            ws = wb.create_sheet(title=sheet_name)
        
        for row_idx, row_data in enumerate(rows):
            for col_idx, cell_text in enumerate(row_data):
                cell = ws.cell(row=row_idx + 1, column=col_idx + 1)
                cell.value = cell_text.replace('**', '')  # 去掉 Markdown 标记
                
                # 边框
                cell.border = thin_border
                
                if row_idx == 0:
                    # 表头
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = center_align
                else:
                    cell.font = body_font
                    # 填空位红色
                    if '______' in cell_text:
                        cell.font = fill_font
                    # 对齐
                    if col_idx < len(alignments):
                        cell.alignment = align_map.get(alignments[col_idx], left_align)
                    else:
                        cell.alignment = left_align
        
        # 调整列宽
        for col_idx in range(len(rows[0])):
            max_len = 0
            for row_data in rows:
                if col_idx < len(row_data):
                    clean = row_data[col_idx].replace('**', '')
                    # 粗略估算中文字符宽度
                    char_len = 0
                    for ch in clean:
                        if ord(ch) > 127:
                            char_len += 2
                        else:
                            char_len += 1
                    max_len = max(max_len, char_len)
            ws.column_dimensions[get_column_letter(col_idx + 1)].width = min(max_len + 4, 50)
    
    wb.save(xlsx_path)
    return True


def has_tables(md_path):
    """判断 md 文件是否包含表格"""
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    # 检查是否有 | 分隔的表格行
    lines = content.split('\n')
    for i in range(len(lines) - 1):
        if re.match(r'^\|.+\|$', lines[i].strip()) and re.match(r'^[\|\s: -]+$', lines[i+1].strip()):
            return True
    return False


def clean_filename(name):
    """清理文件名，移除可能导致问题的字符"""
    # 移除 .md 扩展名
    if name.endswith('.md'):
        name = name[:-3]
    # 确保不包含 path 不可用字符
    return name


def process_contract_dir(contract_dir, contract_path):
    """处理单个合同目录"""
    results = []
    
    for version in ['制式版', '示例版']:
        version_path = os.path.join(contract_path, version)
        if not os.path.isdir(version_path):
            continue
        
        # 创建输出目录
        output_dir = os.path.join(version_path, 'Word版')
        os.makedirs(output_dir, exist_ok=True)
        
        md_files = [f for f in os.listdir(version_path) 
                    if f.endswith('.md') and not any(skip in f for skip in SKIP_PATTERNS)]
        
        for md_file in md_files:
            md_path = os.path.join(version_path, md_file)
            base_name = clean_filename(md_file)
            docx_path = os.path.join(output_dir, f'{base_name}.docx')
            
            try:
                # docx
                md_to_docx(md_path, docx_path)
                
                # xlsx (仅当含表格时)
                xlsx_path = None
                if has_tables(md_path):
                    xlsx_path = os.path.join(output_dir, f'{base_name}.xlsx')
                    md_to_xlsx(md_path, xlsx_path)
                
                status = 'OK'
                detail = f'docx: {os.path.getsize(docx_path)} bytes'
                if xlsx_path:
                    detail += f' | xlsx: {os.path.getsize(xlsx_path)} bytes'
                
                results.append((f'{contract_dir}/{version}/{base_name}', status, detail))
                
            except Exception as e:
                results.append((f'{contract_dir}/{version}/{base_name}', 'FAIL', str(e)[:100]))
    
    return results


def main():
    print("=" * 70)
    print("合同模板批量转换：MD -> Word (docx) + Excel (xlsx)")
    print("=" * 70)
    
    all_results = []
    total_success = 0
    total_fail = 0
    
    # 获取所有合同目录
    contract_dirs = sorted([
        d for d in os.listdir(BASE_DIR) 
        if os.path.isdir(os.path.join(BASE_DIR, d)) and d != '安全生产管理协议'
    ])
    
    for cd in contract_dirs:
        cp = os.path.join(BASE_DIR, cd)
        
        # 检查是否有 制式版/示例版 子目录
        if not os.path.isdir(os.path.join(cp, '制式版')):
            continue
        
        results = process_contract_dir(cd, cp)
        all_results.extend(results)
        
        ok_count = sum(1 for r in results if r[1] == 'OK')
        fail_count = sum(1 for r in results if r[1] == 'FAIL')
        total_success += ok_count
        total_fail += fail_count
        print(f"\n  [{cd}] {ok_count} OK, {fail_count} FAIL")
        
        for name, status, detail in results:
            mark = '  [OK]' if status == 'OK' else '  [FAIL]'
            print(f"    {mark} {name}: {detail}")
    
    # 汇总
    print("\n" + "=" * 70)
    print(f"总计: {total_success} 成功, {total_fail} 失败")
    print(f"输出位置: 各类合同 \\制式版\\Word版\\ 和 \\示例版\\Word版\\")
    print("=" * 70)


if __name__ == '__main__':
    main()
