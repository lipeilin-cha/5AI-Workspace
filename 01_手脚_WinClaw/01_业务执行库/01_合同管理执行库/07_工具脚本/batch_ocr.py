"""
合同 PDF 批量 OCR 处理脚本
- 电子版(有文字层): PyMuPDF 直接提取
- 扫描件: PyMuPDF 渲染 → PaddleOCR PP-OCRv4
- 输出: 按公司/年度分目录，每份合同一个 .txt
"""
import fitz
import os
import sys
import json
import time
import hashlib
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')

from paddleocr import PaddleOCR

# ========== 配置 ==========
BASE_DIR = r"D:\5AI-Workspace\合同管理库"
OUTPUT_DIR = r"D:\5AI-Workspace\合同管理库\00_OCR提取文本"
DPI = 200  # 渲染分辨率
MIN_TEXT_CHARS = 50  # < 此数视为扫描件
# ==========================

class Stats:
    def __init__(self):
        self.total = 0
        self.done = 0
        self.electronic = 0
        self.scanned = 0
        self.failed = []
        self.skipped = 0
        self.total_pages = 0
        self.start_time = time.time()
    
    def report(self):
        elapsed = time.time() - self.start_time
        rate = self.done / elapsed if elapsed > 0 else 0
        print(f"\n{'='*70}")
        print(f"处理完成 | 总耗时: {elapsed/60:.1f} 分钟")
        print(f"  总 PDF: {self.total}")
        print(f"  已处理: {self.done} | 跳过: {self.skipped}")
        print(f"  电子版: {self.electronic} | 扫描件 OCR: {self.scanned}")
        print(f"  总页数: {self.total_pages}")
        print(f"  平均速度: {rate:.1f} 份/秒")
        if self.failed:
            print(f"  失败: {len(self.failed)} 个")
            for f in self.failed[:10]:
                print(f"    - {f}")
        print(f"{'='*70}")

stats = Stats()

def find_company_year(filepath):
    """从路径中提取公司和年度：02_历史合同/雄安京水公司/2022年/..."""
    parts = Path(filepath).parts
    company = "未知公司"
    year = "未知年份"
    for i, p in enumerate(parts):
        if p.endswith("公司") and "合同" not in p:
            company = p
        if p.endswith("年") and any(c.isdigit() for c in p):
            year = p
    return company, year

def get_text_from_electronic(pdf_path, doc):
    """电子版PDF：直接从文字层提取"""
    all_text = []
    for page_num, page in enumerate(doc):
        text = page.get_text()
        if text.strip():
            all_text.append(f"\n--- 第 {page_num+1} 页 ---\n{text}")
    return '\n'.join(all_text), len(doc)

def ocr_scanned_pdf(pdf_path, doc, ocr):
    """扫描件PDF：渲染每页 → OCR"""
    all_text = []
    for page_num, page in enumerate(doc):
        mat = fitz.Matrix(DPI/72, DPI/72)
        pix = page.get_pixmap(matrix=mat)
        
        # 保存临时图片
        tmp_img = os.path.join(os.path.dirname(pdf_path), f"_ocr_tmp_{page_num}.png")
        pix.save(tmp_img)
        
        try:
            result = ocr.ocr(tmp_img, cls=False)
        except Exception as e:
            all_text.append(f"\n--- 第 {page_num+1} 页 [OCR失败: {e}] ---\n")
            continue
        
        page_lines = []
        if result and result[0]:
            for line in result[0]:
                _, (text, confidence) = line
                if confidence >= 0.5:
                    page_lines.append(text)
        
        if page_lines:
            all_text.append(f"\n--- 第 {page_num+1} 页 ---\n" + '\n'.join(page_lines))
        
        # 清理临时图片
        try:
            os.remove(tmp_img)
        except:
            pass
    
    return '\n'.join(all_text), len(doc)

def process_pdf(pdf_path, ocr):
    """处理单个PDF"""
    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        stats.failed.append(f"{os.path.basename(pdf_path)}: 打开失败 {e}")
        return None
    
    # 检测第一页的文字量
    first_page_text = doc[0].get_text().strip() if len(doc) > 0 else ""
    
    if len(first_page_text) >= MIN_TEXT_CHARS:
        text, pages = get_text_from_electronic(pdf_path, doc)
        stats.electronic += 1
        ptype = "电子版"
    else:
        text, pages = ocr_scanned_pdf(pdf_path, doc, ocr)
        stats.scanned += 1
        ptype = "扫描件OCR"
    
    doc.close()
    stats.total_pages += pages
    return text, ptype, pages

def main():
    print("=" * 70)
    print("合同 PDF 批量 OCR 处理")
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    # 收集所有 PDF
    all_pdfs = []
    for root, dirs, files in os.walk(BASE_DIR):
        # 跳过输出目录和临时目录
        if "00_OCR提取文本" in root or "__pycache__" in root:
            continue
        for f in files:
            if f.lower().endswith('.pdf'):
                all_pdfs.append(os.path.join(root, f))
    
    stats.total = len(all_pdfs)
    print(f"发现 {stats.total} 个 PDF 文件\n")
    
    # 判断是否需要处理：检查是否已存在
    to_process = []
    for fp in all_pdfs:
        company, year = find_company_year(fp)
        pdf_name = Path(fp).stem
        # 文件名 hash 避免过长
        safe_name = hashlib.md5(pdf_name.encode()).hexdigest()[:12]
        out_path = os.path.join(OUTPUT_DIR, company, year, f"{safe_name}_{pdf_name[:40]}.txt")
        if os.path.exists(out_path):
            stats.skipped += 1
            stats.done += 1
        else:
            to_process.append(fp)
    
    if stats.skipped > 0:
        print(f"跳过已处理的: {stats.skipped} 个")
    
    need_process = len(to_process)
    if need_process == 0:
        print("所有 PDF 已处理完毕！")
        stats.report()
        return
    
    print(f"待处理: {need_process} 个\n")
    
    # 初始化 OCR
    print("初始化 PaddleOCR ...")
    ocr = PaddleOCR(lang='ch', use_angle_cls=False, show_log=False)
    print("OCR 就绪\n")
    
    # 逐份处理
    index = {}  # 索引: { 公司: { 年度: [文件列表] } }
    
    for i, fp in enumerate(to_process):
        fname = os.path.basename(fp)
        company, year = find_company_year(fp)
        
        print(f"[{i+1}/{need_process}] {company}/{year} - {fname[:60]}...", end=" ", flush=True)
        
        result = process_pdf(fp, ocr)
        if result is None:
            print("❌ 失败")
            continue
        
        text, ptype, pages = result
        stats.done += 1
        
        # 生成输出文件
        pdf_name = Path(fp).stem
        safe_name = hashlib.md5(pdf_name.encode()).hexdigest()[:12]
        out_dir = os.path.join(OUTPUT_DIR, company, year)
        os.makedirs(out_dir, exist_ok=True)
        
        out_file = os.path.join(out_dir, f"{safe_name}_{pdf_name[:40]}.txt")
        
        with open(out_file, 'w', encoding='utf-8') as f:
            f.write(f"原始文件: {fname}\n")
            f.write(f"处理方式: {ptype}\n")
            f.write(f"页数: {pages}\n")
            f.write(f"处理时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            f.write(text if text else "[未提取到文字内容]")
        
        # 更新索引
        index.setdefault(company, {}).setdefault(year, []).append({
            "name": pdf_name,
            "file": fname,
            "type": ptype,
            "pages": pages,
            "output": out_file
        })
        
        print(f"✅ ({ptype}, {pages}页)")
    
    # 保存索引文件
    index_path = os.path.join(OUTPUT_DIR, "_索引.json")
    os.makedirs(os.path.dirname(index_path) if os.path.dirname(index_path) else OUTPUT_DIR, exist_ok=True)
    with open(index_path, 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    
    # 生成可读索引
    readable_index = []
    readable_index.append("# 合同 OCR 索引\n")
    readable_index.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    readable_index.append(f"总文件数: {stats.done}\n\n")
    
    for company in sorted(index.keys()):
        readable_index.append(f"## {company}\n")
        for year in sorted(index[company].keys()):
            readable_index.append(f"### {year} ({len(index[company][year])} 份)\n")
            for item in index[company][year]:
                readable_index.append(f"- [{item['type']}] {item['name']}")
                readable_index.append(f"  → {item['output']}\n")
        readable_index.append("")
    
    index_md = os.path.join(OUTPUT_DIR, "_索引.md")
    with open(index_md, 'w', encoding='utf-8') as f:
        f.write('\n'.join(readable_index))
    
    stats.report()
    print(f"\n输出目录: {OUTPUT_DIR}")
    print(f"索引文件: {index_path}")
    print(f"可读索引: {index_md}")

if __name__ == "__main__":
    main()
