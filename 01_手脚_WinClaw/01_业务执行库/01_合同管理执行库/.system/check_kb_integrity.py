# -*- coding: utf-8 -*-
"""Check knowledge base file integrity."""
import os, sys, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB_DIR = ROOT / "knowledge"

# Priority files that must exist
PRIORITY_FILES = [
    "01_base/company_info.md",
    "01_base/procurement_category_params.json",
    "01_base/historical_price_index.md",
    "02_rules/compliance_redline.md",
    "02_rules/procurement_method_tree.md",
]

def check_integrity():
    """Check all knowledge base files and report missing files."""
    missing = []
    total_files = 0
    total_size = 0
    
    for f in KB_DIR.rglob("*"):
        if f.is_file() and "snapshots" not in str(f) and "cache" not in str(f):
            total_files += 1
            total_size += f.stat().st_size
    
    print(f"[check_kb] total: {total_files} files, {total_size/1024:.1f}KB")
    
    # Check priority files
    for pf in PRIORITY_FILES:
        fp = KB_DIR / pf
        if not fp.exists():
            missing.append(pf)
    
    if missing:
        print(f"[check_kb] WARNING: {len(missing)} priority files missing:")
        for m in missing:
            print(f"  - {m}")
    else:
        print("[check_kb] all priority files present")
    
    # Generate report
    report = {
        "timestamp": __import__("datetime").datetime.now().isoformat(),
        "total_files": total_files,
        "total_size_kb": round(total_size/1024, 1),
        "missing_priority": missing,
        "status": "ok" if not missing else "warning"
    }
    report_path = ROOT / ".system" / "kb_integrity_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"[check_kb] report saved: {report_path}")

if __name__ == "__main__":
    check_integrity()
