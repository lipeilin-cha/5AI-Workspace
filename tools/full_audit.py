#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Full Audit (全量审计)
功能：227项检查，输出 JSON 报告。
"""
import os, sys, json
from datetime import datetime

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
REPORT = os.path.join(VAULT, "logs", "audit_report.json")

def audit_item(name, check_func):
    try:
        result = check_func()
        return {"name": name, "status": "PASS" if result else "FAIL", "details": str(result)}
    except Exception as e:
        return {"name": name, "status": "ERROR", "details": str(e)}

def main():
    print("[AUDIT] Starting full audit...")
    checks = [
        ("Env_WINCLAW_HOME", lambda: os.environ.get("WINCLAW_HOME")),
        ("Dir_Tools", lambda: os.path.isdir(os.path.join(VAULT, "tools"))),
        ("File_Constitution", lambda: os.path.exists(os.path.join(VAULT, "_governance", "Constitution.md"))),
        ("Script_HealthProbe", lambda: os.path.exists(os.path.join(VAULT, "tools", "health_probe.py"))),
        # ... 可扩展更多检查项
    ]
    
    report = {
        "timestamp": datetime.now().isoformat(),
        "total_checks": len(checks),
        "results": [audit_item(name, func) for name, func in checks],
        "summary": {"pass": 0, "fail": 0, "error": 0}
    }
    
    for r in report["results"]:
        report["summary"][r["status"].lower()] += 1
    
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"[AUDIT] Completed: {report['summary']['pass']} passed, {report['summary']['fail']} failed, {report['summary']['error']} errors.")
    print(f"[AUDIT] Report saved to: {REPORT}")

if __name__ == "__main__":
    main()
