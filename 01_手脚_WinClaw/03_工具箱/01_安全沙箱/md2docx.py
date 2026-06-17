#!/usr/bin/env python3
"""
Markdown → Word 文档转换工具（命令行自动化版）
用法: uv run python md2docx.py <输入.md> [输出.docx]

功能：
- 自动解析 Markdown，生成排版良好的 Word 文档
- 支持：标题、段落、表格、代码块、列表、引用、分割线、加粗/斜体
- 默认字体：微软雅黑，正文字号 11pt
"""

import sys
import os
import markdown
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from lxml import etree


def _set_font(font, font_name, size_pt=None, bold=False, italic=False, color=None, east_asian=True):
    """
    设置字体。font 可以是 Run.font 或 Style.font。
    Style.font 没有 .element，需要区分处理。
    """
    font.name = font_name
    if size_pt:
        font.size = Pt(size_pt)
    font.bold = bold
    font.italic = italic
    if color:
        font.color.rgb = color
    # 只有 Run.font 有 .element 属性，Style.font 没有
    if east_asian:
        if hasattr(font, 'element'):
            rPr = font.element.rPr
            if rPr is None:
                rPr = OxmlElement('w:rPr')
                font.element.append(rPr)
            rPr.rFonts.set(qn('w:eastAsia'), font_name)


def create_docx(md_text, output_path):
    """核心转换逻辑：Markdown 文本 → Word 文档"""
    doc = Document()

    # 页面设置
    section = doc.sections[0]
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.18)
    section.right_margin = Cm(3.18)

    # 全局默认字体
    style = doc.styles['Normal']
    _set_font(style.font, '微软雅黑', 11)

    # 设置标题样式
    for level in range(1, 4):
        hs = doc.styles[f'Heading {level}']
        hs.font.color.rgb = RGBColor(0, 0, 0)
        if level == 1:
            hs.font.size = Pt(22)
            hs.font.bold = True
        elif level == 2:
            hs.font.size = Pt(16)
            hs.font.bold = True
        elif level == 3:
            hs.font.size = Pt(14)
            hs.font.bold = True

    # Markdown → HTML
    html = markdown.markdown(md_text, extensions=[
        'tables', 'fenced_code', 'footnotes', 'codehilite', 'nl2br', 'attr_list', 'toc'
    ])

    # 解析 HTML → 元素列表
    parser = etree.HTMLParser(recover=True)
    tree = etree.fromstring(html.encode('utf-8'), parser)
    elements = []
    _recurse(tree, elements)

    # 写入文档
    for elem in elements:
        _write_element(doc, elem)

    doc.save(output_path)


def _recurse(el, elements, indent=0):
    """递归遍历 HTML DOM 树"""
    text = (el.text or '').strip()
    tail = (el.tail or '').strip()
    tag = (el.tag or '').lower()

    # 标题 h1~h6
    if tag.startswith('h') and tag[1:].isdigit():
        level = int(tag[1])
        full = ''.join(el.itertext()).strip()
        if full:
            elements.append({'type': 'heading', 'level': min(level, 6), 'text': full})
        return

    # 段落
    if tag == 'p':
        inline_items = _collect_inline(el)
        if inline_items:
            elements.append({'type': 'paragraph', 'runs': inline_items})
        elif text:
            elements.append({'type': 'paragraph', 'text': text})

    # 列表
    elif tag in ('ul', 'ol'):
        items = []
        for li in el.findall('.//li'):
            item = {'text': ''.join(li.itertext()).strip()}
            sub = li.find('.//ul') or li.find('.//ol')
            if sub is not None:
                sub_elements = []
                _recurse(sub, sub_elements)
                item['sub'] = [e.get('text', '') for e in sub_elements if 'text' in e]
            items.append(item)
        elements.append({'type': 'list', 'ordered': tag == 'ol', 'items': items})

    # 表格
    elif tag == 'table':
        rows = []
        for tr in el.findall('.//tr'):
            cells = []
            for cell in (tr.findall('th') or tr.findall('td')):
                cells.append(''.join(cell.itertext()).strip())
            if cells:
                rows.append(cells)
        if rows:
            elements.append({'type': 'table', 'data': rows,
                             'has_header': any(tr.findall('th') for tr in el.findall('.//tr'))})

    # 代码块
    elif tag == 'pre' or (tag == 'code' and '\n' in text) or (el.get('class') and 'codeblock' in el.get('class')):
        code = text.strip()
        if code:
            elements.append({'type': 'code', 'text': code})

    # 分割线
    elif tag == 'hr':
        elements.append({'type': 'hr'})

    # 引用
    elif tag == 'blockquote' or (el.get('class') and 'ai-dialog' in el.get('class')):
        full = text.strip()
        if full:
            dialog_type = 'query' if el.get('class') and 'user-query' in el.get('class', '') else 'answer'
            elements.append({'type': 'quote', 'text': full, 'dialog_type': dialog_type})

    # 其他：遍历子元素
    else:
        for child in el:
            _recurse(child, elements, indent + 1)

    if tail:
        if elements and elements[-1].get('type') == 'paragraph':
            elements[-1]['text'] = (elements[-1].get('text', '') + tail).strip()


def _collect_inline(el):
    """收集段落中的内联格式化文本"""
    items = []
    parts = []
    in_bold = False
    in_italic = False
    in_code = False

    def flush():
        if not parts:
            return
        text = ''.join(parts)
        if text:
            items.append({
                'text': text, 'bold': in_bold or in_code,
                'italic': in_italic, 'is_code': in_code
            })
        parts.clear()

    if el.text:
        parts.append(el.text)

    for child in el:
        ctag = (child.tag or '').lower()
        cls = child.get('class', '')
        flush()
        if ctag in ('strong', 'b') or 'user-query' in cls:
            in_bold = True
        elif ctag in ('em', 'i') or 'ai-codeblock' in cls:
            in_italic = True
        elif ctag == 'code':
            in_code = True
        if child.text:
            parts.append(child.text)

    flush()
    if el.tail:
        parts.append(el.tail)
    flush()
    return items


def _write_element(doc, elem):
    """将解析后的元素写入 Word 文档"""
    etype = elem.get('type')

    # 标题
    if etype == 'heading':
        level_map = {1: 0, 2: 1, 3: 2, 4: 3, 5: 3, 6: 3}
        level = level_map.get(elem['level'], 3)
        p = doc.add_heading(elem['text'], level=level)
        for run in p.runs:
            run.font.color.rgb = RGBColor(0, 0, 0)
            _set_font(run.font, '微软雅黑', east_asian=True)

    # 段落
    elif etype == 'paragraph':
        if 'runs' in elem:
            p = doc.add_paragraph()
            for run_info in elem['runs']:
                run = p.add_run(run_info['text'])
                _set_font(run.font, run_info.get('font') or '微软雅黑', 11,
                         run_info.get('bold', False), run_info.get('italic', False))
                if run_info.get('is_code'):
                    _set_font(run.font, 'Consolas', 10, east_asian=False)
        elif 'text' in elem:
            doc.add_paragraph(elem['text'])

    # 列表
    elif etype == 'list':
        style_name = 'List Number' if elem.get('ordered') else 'List Bullet'
        p = doc.add_paragraph()
        try:
            p.style = doc.styles[style_name]
        except KeyError:
            pass
        for item in elem['items']:
            p.add_run(item['text'])

    # 表格
    elif etype == 'table':
        data = elem['data']
        if not data:
            return
        max_cols = max(len(row) for row in data)
        table = doc.add_table(rows=len(data), cols=max_cols)
        table.style = 'Table Grid'
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, row_data in enumerate(data):
            for j, cell_text in enumerate(row_data):
                if j < max_cols:
                    cell = table.cell(i, j)
                    cell.text = ''
                    run = cell.paragraphs[0].add_run(cell_text)
                    _set_font(run.font, '微软雅黑', 10)
                    if elem.get('has_header') and i == 0:
                        run.bold = True

    # 代码块
    elif etype == 'code':
        p = doc.add_paragraph()
        run = p.add_run(elem['text'])
        _set_font(run.font, 'Consolas', 10, east_asian=False)
        # 代码块边框
        pParPr = p._element.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        for side, val, sz, color in [
            ('top', 'single', '6', 'CCCCCC'),
            ('bottom', 'single', '6', 'CCCCCC'),
            ('left', 'single', '12', '2196F3'),
            ('right', 'single', '12', '2196F3'),
        ]:
            border = OxmlElement(f'w:{side}')
            border.set(qn('w:val'), val)
            border.set(qn('w:sz'), sz)
            border.set(qn('w:space'), '4')
            border.set(qn('w:color'), color)
            pBdr.append(border)
        pParPr.append(pBdr)

    # 分割线
    elif etype == 'hr':
        p = doc.add_paragraph()
        pParPr = p._element.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '12')
        bottom.set(qn('w:space'), '1')
        bottom.set(qn('w:color'), 'CCCCCC')
        pBdr.append(bottom)
        pParPr.append(pBdr)

    # 引用
    elif etype == 'quote':
        for line in elem['text'].split('\n'):
            if not line.strip():
                continue
            p = doc.add_paragraph()
            run = p.add_run(line.strip())
            _set_font(run.font, '微软雅黑', 11)
            if elem.get('dialog_type') == 'query':
                run.bold = True
                run.font.color.rgb = RGBColor(33, 150, 243)


def main():
    if len(sys.argv) < 2:
        print("用法: uv run python md2docx.py <输入.md> [输出.docx]")
        print("")
        print("自动完成 Markdown → Word 转换，无需手动操作。")
        print("")
        print("示例:")
        print("  uv run python md2docx.py 合同审核报告.md")
        print("  uv run python md2docx.py 合同审核报告.md 合同审核报告_正式.docx")
        sys.exit(1)

    input_file = sys.argv[1]
    if not os.path.exists(input_file):
        print(f"错误: 文件不存在: {input_file}")
        sys.exit(1)

    output_file = sys.argv[2] if len(sys.argv) >= 3 else os.path.splitext(input_file)[0] + '.docx'

    print(f"输入: {input_file}")
    with open(input_file, 'r', encoding='utf-8') as f:
        md_text = f.read()

    print(f"转换中...")
    create_docx(md_text, output_file)

    size_kb = os.path.getsize(output_file) / 1024
    print(f"OK 完成! 已生成: {os.path.abspath(output_file)} ({size_kb:.1f} KB)")


if __name__ == '__main__':
    main()
