import os
import sys
import glob
from pathlib import Path

base = Path(r"D:\5AI-Workspace\合同管理库\03_合同模板\5.律师审核合同")

# 收集所有 .doc 和 .pdf 文件
to_convert = []
for f in base.rglob("*.doc"):
    if f.suffix == '.doc' and not f.name.endswith('.docx'):
        to_convert.append(f)
for f in base.rglob("*.pdf"):
    to_convert.append(f)

print(f"找到 {len(to_convert)} 个文件需要转换")
for f in to_convert:
    print(f"  {f.relative_to(base)}")

# 使用 win32com 调用 Word 进行转换
import pythoncom
import win32com.client

pythoncom.CoInitialize()
word = win32com.client.Dispatch("Word.Application")
word.Visible = False
word.DisplayAlerts = 0  # wdAlertsNone

success = 0
failed = []

for f in to_convert:
    src = str(f.resolve())
    dst = str(f.resolve()).replace('.doc', '.docx').replace('.pdf', '.docx')
    
    # 跳过已存在的转换结果
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        print(f"跳过已存在: {f.name}")
        continue
    
    try:
        print(f"转换: {f.name} ...", end=" ")
        if f.suffix == '.pdf':
            # PDF 无法通过 Word 转换，跳过
            print("PDF 跳过 (需其他工具)")
            failed.append((f.name, "PDF格式"))
            continue
        
        doc = word.Documents.Open(src, ReadOnly=True)
        doc.SaveAs2(dst, FileFormat=16)  # 16 = wdFormatDocumentDefault (docx)
        doc.Close()
        success += 1
        print("OK")
    except Exception as e:
        failed.append((f.name, str(e)[:80]))
        print(f"失败: {e}")

word.Quit()
pythoncom.CoUninitialize()

print(f"\n转换完成: 成功 {success}, 失败 {len(failed)}")
for name, err in failed:
    print(f"  失败: {name} - {err}")
