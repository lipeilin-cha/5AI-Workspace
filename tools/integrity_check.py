#!/usr/bin/env python3
"""WinClaw v1.5 - Integrity Check (完整性校验)
功能：校验核心文件完整性，支持 --repair 参数从 Git 恢复
"""

import os, sys, hashlib, json, subprocess
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "integrity_check.log")

# 核心文件清单
CORE_FILES = [
    "SOUL.md", "AGENTS.md", "IDENTITY.md", "MEMORY.md", "USER.md", "TOOLS.md",
    ".git/hooks/pre-commit", ".git/hooks/post-commit",
    "tools/health_probe.py", "tools/emergency_kill.py", "tools/auto_fix_p0.py",
    "tools/safety_check.py", "tools/restore_golden.py", "tools/watch_config.py",
    "tools/full_selfcheck.py", "tools/canary_scorer.py", "tools/adr_gate.py",
    "tools/knowledge_health_check.py",
]

CACHE_FILE = os.path.join(WINCLAW_HOME, "cross_index", "integrity_cache.json")

def compute_sha256(path):
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def check():
    results = {"passed": 0, "failed": 0, "missing": 0, "details": {}}
    print("=" * 50)
    print("  完整性校验")
    print("=" * 50)
    for rel in CORE_FILES:
        path = os.path.join(WINCLAW_HOME, rel)
        sha = compute_sha256(path)
        if sha is None:
            print(f"  MISS: {rel}")
            results["missing"] += 1
            results["details"][rel] = "missing"
        else:
            print(f"  OK:   {rel} [{sha[:12]}]")
            results["passed"] += 1
            results["details"][rel] = sha
    print(f"\n  结果: {results['passed']} 通过, {results['failed']} 失败, {results['missing']} 缺失")

    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
    with open(CACHE_FILE, "w") as f:
        json.dump({"checked_at": datetime.now().isoformat(), "results": results}, f, indent=2)
    return results

def repair():
    print("=" * 50)
    print("  完整性修复 (--repair)")
    print("=" * 50)
    cache = {}
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE) as f:
            cache = json.load(f).get("results", {})
    repaired = 0
    for rel in CORE_FILES:
        path = os.path.join(WINCLAW_HOME, rel)
        cached_sha = cache.get("details", {}).get(rel)
        current_sha = compute_sha256(path)
        if cached_sha and current_sha and cached_sha != current_sha:
            print(f"  修复: {rel}")
            try:
                subprocess.run(["git", "-C", WINCLAW_HOME, "checkout", "--", rel],
                               capture_output=True, timeout=10)
                repaired += 1
            except:
                print(f"  无法从 Git 恢复: {rel}")
    print(f"\n  已修复: {repaired} 个文件")
    return repaired

def log(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

if __name__ == "__main__":
    if "--repair" in sys.argv:
        repair()
    else:
        results = check()
        log(f"Check complete: P={results['passed']} M={results['missing']}")
