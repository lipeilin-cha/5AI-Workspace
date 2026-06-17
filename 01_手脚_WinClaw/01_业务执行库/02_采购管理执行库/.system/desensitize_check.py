# -*- coding: utf-8 -*-
"""Check documents for sensitive information before external release."""
import re, sys
from pathlib import Path

# Sensitive patterns (Chinese context)
SENSITIVE_PATTERNS = {
    "身份证号": r"\d{17}[\dXx]",
    "手机号": r"1[3-9]\d{9}",
    "银行卡号": r"\d{16,19}",
    "邮箱地址": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    "家庭地址": r"(?:省|市|区|县|镇|村|路|街|巷|号|栋|单元|室)\S{3,}",
}

def check_file(file_path):
    """Scan a file for sensitive information."""
    fp = Path(file_path)
    if not fp.exists():
        print(f"[desensitize] file not found: {file_path}")
        return []
    
    content = fp.read_text(encoding="utf-8", errors="ignore")
    findings = []
    
    for label, pattern in SENSITIVE_PATTERNS.items():
        matches = re.findall(pattern, content)
        if matches:
            findings.append({
                "type": label,
                "count": len(matches),
                "samples": matches[:3]  # Show first 3
            })
    
    if findings:
        print(f"[desensitize] {fp.name}: {len(findings)} types of sensitive data found:")
        for f in findings:
            print(f"  {f['type']}: {f['count']} occurrences (samples: {f['samples']})")
    else:
        print(f"[desensitize] {fp.name}: clean")
    
    return findings

def check_directory(dir_path):
    """Check all files in a directory."""
    dp = Path(dir_path)
    if not dp.exists():
        print(f"[desensitize] directory not found: {dir_path}")
        return {}
    
    results = {}
    for f in dp.rglob("*"):
        if f.is_file() and f.suffix in [".md", ".txt", ".docx", ".xlsx", ".pdf"]:
            findings = check_file(f)
            if findings:
                results[str(f)] = findings
    
    return results

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    path = Path(target)
    if path.is_dir():
        check_directory(target)
    else:
        check_file(target)
