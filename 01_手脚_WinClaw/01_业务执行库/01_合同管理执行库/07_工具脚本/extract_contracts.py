import os
import glob
from docx import Document

base_dir = r"D:\5AI-Workspace\合同管理库\02_历史合同-docx版\雄安北排\2023"

files = sorted(glob.glob(os.path.join(base_dir, "*.docx")))

for i, filepath in enumerate(files, 1):
    filename = os.path.basename(filepath)
    print(f"\n{'='*80}")
    print(f"[{i}] FILE: {filename}")
    print(f"{'='*80}")
    try:
        doc = Document(filepath)
        # Extract first 15 paragraphs (where core info usually is)
        lines_written = 0
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                print(text)
                lines_written += 1
            if lines_written >= 30:
                break
    except Exception as e:
        print(f"ERROR: {e}")
