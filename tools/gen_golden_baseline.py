#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/gen_golden_baseline.py — WinClaw v2.0 上线执行蓝图 · 阶段 0 黄金基线生成

职责：
    上线前一刻的完整快照，作为所有后续漂移的"绝对真理"。
    对应蓝图阶段 0 与检查宪章 0.0 黄金基线（Golden Baseline）。

基线包内容（golden_baseline_<timestamp>.pkg，JSON 格式）：
    - meta: 版本、时间戳、生成者、Git Commit SHA
    - files: 全文件 sha256 哈希清单（Constitution / ADR / 核心脚本 / Agent 五件套）
    - openclaw_json: openclaw.json 脱敏完整内容（密钥/令牌脱敏）
    - agents: 所有 Agent 五件套完整内容（AGENTS/SOUL/TOOLS/USER/IDENTITY 等）
    - approved: _approved/ 下所有文件 ID 清单
    - deps: pip freeze 依赖版本清单
    - integrity: 基线包自身 checksum（防篡改自证）

用法：
    uv run python tools/gen_golden_baseline.py                  # 生成基线包
    uv run python tools/gen_golden_baseline.py --verify <pkg>   # 校验基线包
    uv run python tools/gen_golden_baseline.py --verify          # 校验最新基线包
    uv run python tools/gen_golden_baseline.py --json            # JSON 输出

输出目录：
    _governance/03_暂未使用/verification/baselines/golden_baseline_<ts>.pkg

版本：v1.0.0（2026-08-03）
状态：对应蓝图 v2.0.1
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime

# ── 配置 ──────────────────────────────────────────────────────────────
WORKSPACE = r"C:\WinClaw_Vault"
BASELINE_DIR = os.path.join(WORKSPACE, "_governance", "verification", "baselines")
OPENCLAW_JSON = os.path.join(WORKSPACE, "openclaw.json")

# 需要纳入哈希清单的路径（相对工作区）
HASH_PATHS = [
    "_governance/Constitution.md",
    "_governance/Security_Policy.json",
    "_governance/ADR",
    "tools",                    # 核心脚本（含本脚本自身）
    "AGENTS.md",
    "SOUL.md",
    "TOOLS.md",
    "USER.md",
    "IDENTITY.md",
    "MEMORY.md",
]
# 排除项（避免纳入易变/敏感文件）
HASH_EXCLUDE = {".git", ".env", "__pycache__", ".obsidian", "node_modules", ".openclaw"}

# 敏感字段正则（脱敏用）
SECRET_PATTERN = re.compile(r'(api[_-]?key|token|secret|password|auth|credential)', re.I)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def walk_hash(paths, workspace=WORKSPACE):
    """递归收集文件哈希。返回 {相对路径: sha256}。"""
    manifest = {}
    for rel in paths:
        full = os.path.join(workspace, rel)
        if not os.path.exists(full):
            continue
        if os.path.isfile(full):
            manifest[rel.replace("\\", "/")] = sha256_file(full)
        else:
            for root, dirs, files in os.walk(full):
                dirs[:] = [d for d in dirs if d not in HASH_EXCLUDE]
                for fn in files:
                    if fn in HASH_EXCLUDE:
                        continue
                    fp = os.path.join(root, fn)
                    relp = os.path.relpath(fp, workspace).replace("\\", "/")
                    manifest[relp] = sha256_file(fp)
    return manifest


def redact_json(obj):
    """递归脱敏：值包含密钥语义字段名则打码。"""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if SECRET_PATTERN.search(k) and isinstance(v, str) and v:
                out[k] = "***REDACTED***"
            else:
                out[k] = redact_json(v)
        return out
    if isinstance(obj, list):
        return [redact_json(x) for x in obj]
    return obj


def read_openclaw_json():
    """读取并脱敏 openclaw.json。"""
    if not os.path.exists(OPENCLAW_JSON):
        return {"error": "openclaw.json 不存在"}
    try:
        with open(OPENCLAW_JSON, "r", encoding="utf-8") as f:
            data = json.load(f)
        return redact_json(data)
    except Exception as e:
        return {"error": f"解析失败: {e}"}


def git_commit_sha():
    try:
        r = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=WORKSPACE,
            capture_output=True, text=True, timeout=15,
        )
        return r.stdout.strip() if r.returncode == 0 else "not-a-git-repo"
    except Exception:
        return "git-unavailable"


def pip_freeze():
    try:
        r = subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            capture_output=True, text=True, timeout=60,
        )
        return r.stdout.strip().splitlines() if r.returncode == 0 else []
    except Exception:
        return []


def collect_agent_files():
    """收集 Agent 五件套：01_winclaw_core/agents/*/ 下的核心 md 文件。"""
    agents_dir = os.path.join(WORKSPACE, "01_winclaw_core", "agents")
    out = {}
    if not os.path.isdir(agents_dir):
        return out
    for agent in os.listdir(agents_dir):
        adir = os.path.join(agents_dir, agent)
        if not os.path.isdir(adir):
            continue
        files = {}
        for fn in os.listdir(adir):
            if fn.lower().endswith(".md"):
                fp = os.path.join(adir, fn)
                try:
                    with open(fp, "r", encoding="utf-8") as f:
                        files[fn] = f.read()
                except Exception:
                    files[fn] = "<unreadable>"
        if files:
            out[agent] = files
    return out


def collect_approved_ids():
    """_approved/ 下所有文件 ID 清单（文件名 + 首行 doc_id 若存在）。"""
    appr = os.path.join(WORKSPACE, "_approved")
    out = []
    if not os.path.isdir(appr):
        return out
    for root, dirs, files in os.walk(appr):
        dirs[:] = [d for d in dirs if d not in HASH_EXCLUDE]
        for fn in files:
            fp = os.path.join(root, fn)
            relp = os.path.relpath(fp, WORKSPACE).replace("\\", "/")
            doc_id = None
            try:
                with open(fp, "r", encoding="utf-8") as f:
                    head = f.read(2048)
                m = re.search(r"doc_id:\s*([\w.-]+)", head)
                doc_id = m.group(1) if m else None
            except Exception:
                pass
            out.append({"path": relp, "doc_id": doc_id})
    return out


def build_baseline():
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    baseline = {
        "meta": {
            "tool": "gen_golden_baseline.py",
            "version": "1.0.0",
            "generated_at": datetime.now().isoformat(),
            "generator": "WinClaw System-Analyst",
            "git_commit": git_commit_sha(),
        },
        "files": walk_hash(HASH_PATHS),
        "openclaw_json": read_openclaw_json(),
        "agents": collect_agent_files(),
        "approved": collect_approved_ids(),
        "deps": pip_freeze(),
    }
    # 基线包自身 checksum（防篡改自证）
    body = json.dumps(baseline, ensure_ascii=False, sort_keys=True)
    baseline["integrity"] = {
        "checksum": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "algorithm": "sha256",
    }
    return ts, baseline


def save_baseline(ts, baseline):
    os.makedirs(BASELINE_DIR, exist_ok=True)
    pkg = os.path.join(BASELINE_DIR, f"golden_baseline_{ts}.pkg")
    with open(pkg, "w", encoding="utf-8") as f:
        json.dump(baseline, f, ensure_ascii=False, indent=2)
    return pkg


def sign_baseline(pkg_path, signer):
    """架构师人工审阅后签名：meta 写入 SIGNED_BY/SIGNED_AT 并重算 checksum。"""
    if not os.path.exists(pkg_path):
        return {"ok": False, "reason": f"基线包不存在: {pkg_path}"}
    with open(pkg_path, "r", encoding="utf-8") as f:
        baseline = json.load(f)
    baseline["meta"]["SIGNED_BY"] = signer
    baseline["meta"]["SIGNED_AT"] = datetime.now().isoformat()
    baseline.pop("integrity", None)  # 移除旧 checksum
    body = json.dumps(baseline, ensure_ascii=False, sort_keys=True)
    baseline["integrity"] = {
        "checksum": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "algorithm": "sha256",
    }
    with open(pkg_path, "w", encoding="utf-8") as f:
        json.dump(baseline, f, ensure_ascii=False, indent=2)
    return {"ok": True, "signer": signer, "signed_at": baseline["meta"]["SIGNED_AT"],
            "pkg": pkg_path, "checksum": baseline["integrity"]["checksum"][:16] + "..."}


def verify_baseline(pkg_path):
    """校验基线包：结构完整 + checksum 一致 + 当前文件哈希与基线对比。"""
    if not os.path.exists(pkg_path):
        return {"valid": False, "reason": f"基线包不存在: {pkg_path}"}
    try:
        with open(pkg_path, "r", encoding="utf-8") as f:
            baseline = json.load(f)
    except Exception as e:
        return {"valid": False, "reason": f"基线包解析失败: {e}"}

    # 1) checksum 自证
    integrity = baseline.get("integrity", {})
    expected = integrity.get("checksum")
    body = json.dumps({k: v for k, v in baseline.items() if k != "integrity"},
                      ensure_ascii=False, sort_keys=True)
    actual = hashlib.sha256(body.encode("utf-8")).hexdigest()
    if expected and actual != expected:
        return {"valid": False, "reason": "checksum 不匹配（基线包被篡改）"}

    # 2) 结构完整性
    required_keys = ["meta", "files", "openclaw_json", "approved"]
    missing = [k for k in required_keys if k not in baseline]
    if missing:
        return {"valid": False, "reason": f"缺少必需字段: {missing}"}

    # 3) 与当前工作区对比漂移
    drifted = []
    current = walk_hash(HASH_PATHS)
    for rel, h in baseline.get("files", {}).items():
        if rel not in current:
            drifted.append({"path": rel, "status": "deleted"})
        elif current[rel] != h:
            drifted.append({"path": rel, "status": "modified"})

    # 4) 签名校验（架构师审阅确认）
    signer = baseline.get("meta", {}).get("SIGNED_BY")
    signed_at = baseline.get("meta", {}).get("SIGNED_AT")
    if not signer:
        return {"valid": False, "reason": "基线包未签名（需架构师人工审阅后执行 --sign）",
                "signed": False}

    return {
        "valid": True,
        "signed": True,
        "signer": signer,
        "signed_at": signed_at,
        "checksum_ok": True,
        "drift_count": len(drifted),
        "drift": drifted[:50],
        "file_count": len(baseline.get("files", {})),
        "git_commit": baseline.get("meta", {}).get("git_commit"),
    }


def latest_baseline():
    if not os.path.isdir(BASELINE_DIR):
        return None
    pkgs = [f for f in os.listdir(BASELINE_DIR) if f.startswith("golden_baseline_") and f.endswith(".pkg")]
    if not pkgs:
        return None
    pkgs.sort(reverse=True)
    return os.path.join(BASELINE_DIR, pkgs[0])


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.0 阶段0 黄金基线")
    parser.add_argument("--sign", nargs=2, metavar=("PKG", "SIGNER"),
                        help="架构师签名基线包: --sign <pkg> <架构师名>")
    parser.add_argument("--verify", nargs="?", const="latest", metavar="PKG",
                        help="校验基线包（默认校验最新）")
    parser.add_argument("--json", action="store_true", help="JSON 输出")
    args = parser.parse_args()

    if args.sign:
        pkg_path, signer = args.sign
        result = sign_baseline(pkg_path, signer)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            if result.get("ok"):
                print(f"基线包已签名: {result['pkg']}")
                print(f"签名人: {result['signer']}")
                print(f"签名时间: {result['signed_at']}")
                print(f"新 checksum: {result['checksum']}")
                print("\n重跑 --verify 确认 VERIFIED: PASS")
            else:
                print(f"签名失败: {result.get('reason')}")
        sys.exit(0 if result.get("ok") else 2)

    if args.verify:
        pkg = args.verify if args.verify != "latest" else latest_baseline()
        if not pkg:
            print(json.dumps({"valid": False, "reason": "未找到任何基线包"}, ensure_ascii=False))
            sys.exit(1)
        result = verify_baseline(pkg)
        result["pkg"] = pkg
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"基线包: {pkg}")
            print(f"校验: {'VERIFIED: PASS' if result['valid'] else 'FAIL'}")
            if result.get("reason"):
                print(f"原因: {result['reason']}")
            if result.get("signer"):
                print(f"签名人: {result['signer']}（{result.get('signed_at')}）")
            if result.get("drift_count") is not None:
                print(f"漂移数: {result['drift_count']}（基线 {result.get('file_count')} 文件）")
                for d in result.get("drift", [])[:10]:
                    print(f"  - {d['path']} [{d['status']}]")
        sys.exit(0 if result["valid"] else 2)
    else:
        ts, baseline = build_baseline()
        pkg = save_baseline(ts, baseline)
        result = {
            "generated": True,
            "pkg": pkg,
            "timestamp": ts,
            "file_count": len(baseline["files"]),
            "agent_count": len(baseline["agents"]),
            "approved_count": len(baseline["approved"]),
            "deps_count": len(baseline["deps"]),
            "git_commit": baseline["meta"]["git_commit"],
            "checksum": baseline["integrity"]["checksum"][:16] + "...",
        }
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"黄金基线已生成: {pkg}")
            print(f"文件哈希数: {result['file_count']}")
            print(f"Agent 五件套: {result['agent_count']} 个")
            print(f"_approved/ 文件: {result['approved_count']}")
            print(f"依赖版本: {result['deps_count']} 条")
            print(f"Git Commit: {result['git_commit']}")
            print(f"基线包 checksum: {result['checksum']}")
            print("\n下一步：架构师人工审阅 → 签名 SIGNED_BY → 重跑 --verify 输出 VERIFIED: PASS")
        sys.exit(0)


if __name__ == "__main__":
    main()
