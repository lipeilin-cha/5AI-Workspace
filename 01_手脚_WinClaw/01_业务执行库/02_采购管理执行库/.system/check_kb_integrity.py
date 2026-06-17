# check_kb_integrity.py — 知识库完整性检查

import os
from datetime import datetime

KB_ROOTS = [
    r"D:\5AI-Workspace\合同管理库\knowledge",
    r"D:\5AI-Workspace\采购管理库\knowledge",
    r"D:\5AI-Workspace\投标管理库\knowledge",
    r"D:\5AI-Workspace\经营分析库\knowledge",
]

def check_file(filepath):
    """Check if file has validation header"""
    try:
        with open(filepath, encoding='utf-8') as f:
            first_lines = f.read(200)
        has_date = '最后验证日期' in first_lines or 'last_validated' in first_lines.lower()
        return has_date
    except:
        return False

def main():
    today = datetime.now().strftime("%Y-%m-%d")
    results = []
    
    for kb in KB_ROOTS:
        if not os.path.exists(kb):
            results.append((kb, 'MISSING', '🔴'))
            continue
        
        for root, dirs, files in os.walk(kb):
            for f in files:
                if f.endswith('.md'):
                    fp = os.path.join(root, f)
                    ok = check_file(fp)
                    mtime = datetime.fromtimestamp(os.path.getmtime(fp))
                    days_ago = (datetime.now() - mtime).days
                    
                    if days_ago > 90:
                        status = 'EXPIRED'
                        icon = '🔴'
                    elif days_ago > 30:
                        status = 'DUE'
                        icon = '🟡'
                    else:
                        status = 'OK'
                        icon = '✅'
                    
                    results.append((fp, status, icon, days_ago))
    
    # Summary
    total = len(results)
    ok = sum(1 for r in results if r[1] == 'OK')
    due = sum(1 for r in results if r[1] == 'DUE')
    expired = sum(1 for r in results if r[1] == 'EXPIRED')
    
    print(f"知识库完整性: {total} 文件")
    print(f"  ✅ OK: {ok}")
    print(f"  🟡 待验证: {due}")
    print(f"  🔴 已过期: {expired}")
    
    # Write report
    report_path = r"D:\5AI-Workspace\cross_index\知识文件验证报告.md"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"# 知识文件验证报告 — {today}\n\n")
        f.write(f"| 状态 | 数量 |\n|------|:--:|\n")
        f.write(f"| ✅ 正常 | {ok} |\n")
        f.write(f"| 🟡 待验证 | {due} |\n")
        f.write(f"| 🔴 已过期 | {expired} |\n\n")
        f.write(f"## 详情\n\n")
        for fp, status, icon, days in results:
            if status != 'OK':
                f.write(f"- {icon} {fp} ({days}天前)\n")
    
    print(f"\n报告: {report_path}")

if __name__ == '__main__':
    main()
