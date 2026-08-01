#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v2.0 - Six-Step Gate (六步法准入闸门)
================================================
功能：将 SOUL.md 中的「任务准入六步法」从文本约束升级为机制约束。
     在 pre-commit 阶段拦截"未经六步法准入证据"的代码提交。

背景（v1.6 路线图 Headline Feature）：
  六步法 = 理解任务 → 拆解需求 → 提出需求 → 制定方案 → 定验收标准 → 最终确认
  目前六步法仅写在 SOUL.md，靠 AI 自觉遵守；本闸门将其工程化为 pre-commit 钩子。

检查逻辑：
  1. 若提交涉及 agents/ 或 tools/ 下的 .py 文件（代码级变更），
     则 Git Commit Message 必须包含六步法关键词（默认至少 3 个），
     或包含准入声明 `six-step: <steps>`（显式列出通过的步骤）。
  2. 纯文档更新（*.md）或豁免标记（SKIP_SIX_STEP=1）→ 放行。
  3. 违反 → exit 1 阻断提交，并记录到 logs/six_step_violations.log。

用法：
  python tools/six_step_gate.py --pre-commit            # 由 pre-commit 钩子调用
  python tools/six_step_gate.py --check --msg "..."     # 手动检查某条消息
  SKIP_SIX_STEP=1 python tools/six_step_gate.py --pre-commit   # 豁免（文档类）

退出码：
  0 = 通过 | 1 = 阻断
"""

import argparse
import os
import re
import subprocess
import sys
from datetime import datetime

# Windows 控制台 GBK 兼容：stdout 重配置为 UTF-8（若失败则忽略）
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# ============ 六步法关键词（对齐 SOUL.md 任务准入协议） ============
SIX_STEP_KEYWORDS = [
    "理解", "拆解", "提出需求", "制定方案", "验收", "最终确认",
    "理解任务", "拆解需求", "定验收", "定标", "确认",
]

# 准入声明正则：commit message 中显式声明 "six-step: 1,2,3,4,5,6" 或 "six-step: all"
SIX_STEP_DECL_RE = re.compile(
    r"six-step\s*[:：]\s*(all|\d+(?:[,\s，、]+\d+)*)",
    re.IGNORECASE,
)

# 需要检查的路径（代码级变更）
CODE_PATTERNS = [
    r"agents/.*\.py$",
    r"tools/.*\.py$",
    r"01_winclaw_core/.*\.py$",
    r"scripts?/.*\.py$",
    r"\.githooks/",
]

MIN_KEYWORD_HIT = 3  # commit message 至少命中 3 个六步法关键词


class SixStepGate:
    def __init__(self):
        self.home = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
        self.violation_log = os.path.join(self.home, "logs", "six_step_violations.log")

    # ---------- 日志 ----------
    def log(self, kind, context):
        os.makedirs(os.path.dirname(self.violation_log), exist_ok=True)
        ts = datetime.now().isoformat()
        with open(self.violation_log, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {kind} context=\"{context}\"\n")

    # ---------- 获取暂存区文件 ----------
    def staged_files(self):
        """返回本次提交暂存区的文件列表"""
        try:
            out = subprocess.run(
                ["git", "diff", "--cached", "--name-only"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            return [l.strip() for l in out.stdout.splitlines() if l.strip()]
        except Exception:
            return []

    # ---------- 获取 commit message ----------
    def commit_message(self):
        """pre-commit 阶段：读取 .git/COMMIT_EDITMSG（本次提交消息）；
        手动模式：取最近一次提交消息。"""
        try:
            # pre-commit 钩子运行时，本次提交消息已写入 COMMIT_EDITMSG
            git_dir = subprocess.run(
                ["git", "rev-parse", "--git-dir"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            ).stdout.strip()
            if not git_dir:
                git_dir = ".git"
            edit_msg = os.path.join(git_dir, "COMMIT_EDITMSG")
            if os.path.exists(edit_msg):
                with open(edit_msg, encoding="utf-8", errors="replace") as f:
                    msg = f.read().strip()
                if msg:
                    return msg
        except Exception:
            pass
        # 回退：最近一次提交（手动模式）
        try:
            out = subprocess.run(
                ["git", "log", "-1", "--format=%s%n%b"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            return out.stdout.strip()
        except Exception:
            return ""

    # ---------- 判定：是否有代码级变更 ----------
    def has_code_changes(self, files):
        for f in files:
            for pat in CODE_PATTERNS:
                if re.search(pat, f):
                    return True
        return False

    # ---------- 判定：commit message 是否含六步法证据 ----------
    def six_step_evidence(self, msg):
        """返回 (是否通过, 命中数/声明内容)"""
        # 1. 显式声明 six-step: all / six-step: 1,2,3...
        m = SIX_STEP_DECL_RE.search(msg)
        if m:
            decl = m.group(1)
            if decl.lower() == "all":
                return True, "six-step: all（全部六步已准入）"
            steps = re.split(r"[,\s，、]+", decl)
            if len(steps) >= 3:
                return True, f"six-step: {','.join(steps)}（{len(steps)} 步已准入）"
            return False, f"six-step 声明步骤数不足（{len(steps)} < 3）"

        # 2. 关键词命中计数
        hits = [k for k in SIX_STEP_KEYWORDS if k in msg]
        if len(hits) >= MIN_KEYWORD_HIT:
            return True, f"关键词命中 {len(hits)} 个: {'/'.join(hits)}"
        return False, f"关键词命中 {len(hits)} 个（需 ≥{MIN_KEYWORD_HIT}）: {'/'.join(hits) if hits else '无'}"

    # ---------- 主检查 ----------
    def check(self, msg=None):
        files = self.staged_files()
        if not files:
            print("[SIX_STEP] 无暂存文件，跳过")
            return 0

        # 豁免机制：文档类提交（无代码变更）或 SKIP_SIX_STEP=1
        if not self.has_code_changes(files):
            print(f"[SIX_STEP] 纯文档变更（{len(files)} 个 .md 等），豁免检查")
            return 0

        if os.environ.get("SKIP_SIX_STEP") == "1":
            self.log("SKIP", "SKIP_SIX_STEP=1 豁免")
            print("[SIX_STEP] SKIP_SIX_STEP=1 豁免（审计已记录）")
            return 0

        # 代码级变更 → 必须验证六步法
        msg = msg or self.commit_message()
        if not msg:
            msg = ""

        ok, detail = self.six_step_evidence(msg)
        code_files = [f for f in files if re.search(r"\.py$|\.githooks", f)]
        if ok:
            print(f"[SIX_STEP] PASS {detail}")
            print(f"[SIX_STEP] 代码文件 {len(code_files)} 个，六步法准入证据齐全")
            return 0
        else:
            print(f"[SIX_STEP] FAIL {detail}")
            print(f"[SIX_STEP] 检测到代码级变更（{len(code_files)} 个 .py），但提交信息缺少六步法准入证据")
            print(f"[SIX_STEP] 修复：在 commit message 中加入准入声明，例如：")
            print(f"[SIX_STEP]   six-step: 1,2,3,4,5,6   （或 six-step: all）")
            print(f"[SIX_STEP]   或包含至少 {MIN_KEYWORD_HIT} 个六步法关键词（理解/拆解/方案/验收/确认…）")
            print(f"[SIX_STEP] 纯文档提交可设 SKIP_SIX_STEP=1 豁免（会留下审计记录）")
            self.log("BLOCK", f"files=[{' '.join(code_files[:10])}] msg={msg[:120]}")
            return 1


def main():
    ap = argparse.ArgumentParser(description="WinClaw Six-Step Gate")
    ap.add_argument("--pre-commit", action="store_true", help="由 pre-commit 钩子调用")
    ap.add_argument("--check", action="store_true", help="手动检查模式")
    ap.add_argument("--msg", default=None, help="手动检查时指定 commit message")
    args = ap.parse_args()

    gate = SixStepGate()
    rc = gate.check(msg=args.msg)
    sys.exit(rc)


if __name__ == "__main__":
    main()
