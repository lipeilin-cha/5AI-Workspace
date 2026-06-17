#!/usr/bin/env python3
# document_parser.py — 多格式文档解析器
# 支持: PDF (表格+文本), DOCX, XLSX, PPTX
# 用法: uv run python document_parser.py <file_path> [--tables] [--json]

import sys, os, json

def parse_pdf(path, extract_tables=True):
    """解析 PDF，提取文本和表格"""
    import pdfplumber
    result = {'file': path, 'type': 'pdf', 'pages': [], 'tables': []}
    
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            result['pages'].append({'page': i+1, 'text': text or ''})
            
            if extract_tables:
                tables = page.extract_tables()
                for t in tables:
                    if t:
                        result['tables'].append({
                            'page': i+1,
                            'rows': [[cell or '' for cell in row] for row in t]
                        })
    
    return result

def parse_docx(path):
    """解析 DOCX，提取段落和表格"""
    from docx import Document
    result = {'file': path, 'type': 'docx', 'paragraphs': [], 'tables': []}
    
    doc = Document(path)
    for p in doc.paragraphs:
        if p.text.strip():
            result['paragraphs'].append(p.text)
    
    for t in doc.tables:
        rows = [[cell.text for cell in row.cells] for row in t.rows]
        result['tables'].append({'rows': rows})
    
    return result

def parse_xlsx(path):
    """解析 XLSX，读取所有 sheet"""
    import openpyxl
    result = {'file': path, 'type': 'xlsx', 'sheets': []}
    
    wb = openpyxl.load_workbook(path, data_only=True)
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        rows = []
        for row in ws.iter_rows(values_only=True):
            rows.append([str(c) if c is not None else '' for c in row])
        result['sheets'].append({'name': sheet_name, 'rows': rows})
    
    return result

def parse_pptx(path):
    """解析 PPTX，提取每页文本"""
    from pptx import Presentation
    result = {'file': path, 'type': 'pptx', 'slides': []}
    
    prs = Presentation(path)
    for i, slide in enumerate(prs.slides):
        texts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                texts.append(shape.text_frame.text)
        result['slides'].append({'slide': i+1, 'text': '\n'.join(texts)})
    
    return result

def to_markdown(result):
    """将解析结果转为 Markdown"""
    lines = []
    t = result['type']
    
    if t == 'pdf':
        lines.append(f"# PDF: {os.path.basename(result['file'])}\n")
        for page in result['pages']:
            lines.append(f"## 第 {page['page']} 页\n")
            lines.append(page['text'])
            lines.append('')
        if result['tables']:
            lines.append('## 提取的表格\n')
            for i, t in enumerate(result['tables']):
                lines.append(f"### 表格 {i+1}（第 {t['page']} 页）\n")
                for row in t['rows']:
                    lines.append('| ' + ' | '.join(row) + ' |')
                lines.append('')
    
    elif t == 'docx':
        lines.append(f"# DOCX: {os.path.basename(result['file'])}\n")
        for p in result['paragraphs']:
            lines.append(p)
            lines.append('')
    
    elif t == 'xlsx':
        lines.append(f"# Excel: {os.path.basename(result['file'])}\n")
        for sheet in result['sheets']:
            lines.append(f"## Sheet: {sheet['name']}\n")
            for row in sheet['rows']:
                lines.append('| ' + ' | '.join(row) + ' |')
            lines.append('')
    
    elif t == 'pptx':
        lines.append(f"# PPT: {os.path.basename(result['file'])}\n")
        for slide in result['slides']:
            lines.append(f"## 幻灯片 {slide['slide']}\n")
            lines.append(slide['text'])
            lines.append('')
    
    return '\n'.join(lines)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: uv run python document_parser.py <file.pdf|docx|xlsx|pptx> [--json]')
        print('  --json  输出 JSON 格式')
        sys.exit(1)
    
    path = sys.argv[1]
    ext = os.path.splitext(path)[1].lower()
    output_json = '--json' in sys.argv
    
    parsers = {
        '.pdf': parse_pdf,
        '.docx': parse_docx,
        '.xlsx': parse_xlsx,
        '.pptx': parse_pptx
    }
    
    if ext not in parsers:
        print(f'Unsupported format: {ext}')
        print(f'Supported: {list(parsers.keys())}')
        sys.exit(1)
    
    result = parsers[ext](path)
    
    if output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(to_markdown(result))
