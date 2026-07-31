#!/usr/bin/env python3
"""WinClaw v1.5 - Post-Commit Hook
功能：自动分类 + 索引更新 + TTL扫描 + 贡献度更新
"""

import os, sys, subprocess
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")

def update_contribution():
    """检测提交中新增的 .md 文件，更新贡献度"""
    try:
        result = subprocess.run(
            ["git", "diff", "--name-only", "HEAD~1", "HEAD", "--", "*.md"],
            capture_output=True, text=True, cwd=WINCLAW_HOME, timeout=10
        )
        files = [f for f in result.stdout.strip().split("\n") if f]
        if files:
            cs = os.path.join(WINCLAW_HOME, "tools", "contribution_score.py")
            subprocess.run([sys.executable, cs, "stats"], cwd=WINCLAW_HOME, timeout=10)
            print(f"[post-commit] Detected {len(files)} .md files in commit")
    except Exception as e:
        print(f"[post-commit] Warning (contribution): {e}")

def update_index():
    """触发知识图谱索引更新"""
    try:
        rebuild = os.path.join(WINCLAW_HOME, "tools", "rebuild_cross_index.py")
        if os.path.exists(rebuild):
            subprocess.Popen([sys.executable, rebuild, "--fast"], cwd=WINCLAW_HOME)
            print("[post-commit] Triggered index rebuild")
    except Exception as e:
        print(f"[post-commit] Warning (index): {e}")

if __name__ == "__main__":
    print(f"[WinClaw Post-Commit Hook] {datetime.now().isoformat()}")
    update_contribution()
    update_index()
    print("[post-commit] Done")
