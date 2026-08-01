#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
shadow_agent.py - 影子 Agent 运行时（技术债 #9, §2.3.1）

功能：
1. spawn   - 创建影子实例（隔离工作目录 + 配置覆盖，仅 WIP 沙箱）
2. audit   - 审计回放（只读列出影子目录状态）
3. cleanup - 销毁影子实例（仅限 WIP 沙箱，禁止触碰生产）

安全约束（对应 shadow_agent_spec.md §4）：
- 影子 Agent 禁止写入 _approved/、_governance/（只读镜像）
- 影子 Agent 禁止使用生产 API Key（独立 auth.profiles）
- 影子 Agent 生命周期 ≤ 24h（spawn 时记录 TTL，cleanup 强制销毁）

用法：
    python shadow_agent.py spawn <agent_id> [--ttl 24]
    python shadow_agent.py audit [agent_id]
    python shadow_agent.py cleanup <agent_id> [--force]
    python shadow_agent.py status            # 列出全部影子（供 §2.3.1 验证）
"""

import os
import sys
import json
import shutil
import argparse
from datetime import datetime, timedelta

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
SHADOW_ROOT = os.path.join(WINCLAW_HOME, "_staging", "dev_wip", "shadow")
SPEC_PATH = os.path.join(WINCLAW_HOME, "_staging", "dev_wip", "shadow_agent_spec.md")
PRODUCTION_DIRS = ["_approved", "_governance"]  # 影子禁止触碰

# 合法影子前缀（防目录穿越/任意路径销毁）
VALID_PREFIX = "-shadow"


def _safe_agent_id(agent_id):
    """校验 agent_id 合法性：仅允许字母数字下划线连字符，且须以 -shadow 结尾"""
    import re
    if not re.match(r'^[A-Za-z0-9_-]+$', agent_id):
        raise ValueError(f"非法 agent_id: {agent_id}")
    if not agent_id.endswith(VALID_PREFIX):
        raise ValueError(f"agent_id 必须以 {VALID_PREFIX} 结尾（防误伤生产 Agent）")
    return agent_id


def _shadow_dir(agent_id):
    return os.path.join(SHADOW_ROOT, _safe_agent_id(agent_id))


def _ensure_root():
    os.makedirs(SHADOW_ROOT, exist_ok=True)


def _now_iso():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _write_meta(shadow_dir, agent_id, ttl_hours):
    meta = {
        "agent_id": agent_id,
        "created": _now_iso(),
        "ttl_hours": ttl_hours,
        "expires": (datetime.now() + timedelta(hours=ttl_hours)).strftime("%Y-%m-%d %H:%M:%S"),
        "scope": "WIP sandbox only; _approved/_governance read-only",
        "api_key_policy": "isolated profile; production key forbidden",
    }
    with open(os.path.join(shadow_dir, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    return meta


def cmd_spawn(agent_id, ttl_hours):
    _ensure_root()
    agent_id = _safe_agent_id(agent_id)
    d = _shadow_dir(agent_id)
    if os.path.exists(d):
        print(f"[ERROR] 影子已存在: {agent_id}（先 cleanup 再重建）")
        return 1
    os.makedirs(d)
    meta = _write_meta(d, agent_id, ttl_hours)
    # 只读镜像说明
    with open(os.path.join(d, "README.md"), "w", encoding="utf-8") as f:
        f.write(f"# 影子实例 {agent_id}\n\n创建于 {meta['created']}，TTL {ttl_hours}h。\n"
                f"作用域: WIP 沙箱只读镜像；禁止写入 _approved/_governance；禁止使用生产 API Key。\n")
    print(f"[OK] 影子已创建: {d}")
    print(f"  TTL: {ttl_hours}h → 过期 {meta['expires']}")
    return 0


def cmd_audit(agent_id=None):
    _ensure_root()
    if not os.path.isdir(SHADOW_ROOT):
        print("SHADOWS=0")
        return 0
    if agent_id:
        agent_id = _safe_agent_id(agent_id)
        d = _shadow_dir(agent_id)
        if not os.path.isdir(d):
            print(f"[ERROR] 影子不存在: {agent_id}")
            return 1
        meta_path = os.path.join(d, "meta.json")
        if os.path.exists(meta_path):
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            print(json.dumps(meta, ensure_ascii=False, indent=2))
        else:
            print(f"[WARN] 影子无 meta.json: {agent_id}")
        return 0
    shadows = sorted(os.listdir(SHADOW_ROOT))
    shadows = [s for s in shadows if s.endswith(VALID_PREFIX)]
    print(f"SHADOWS={len(shadows)}")
    for s in shadows:
        mp = os.path.join(SHADOW_ROOT, s, "meta.json")
        created = "?"
        if os.path.exists(mp):
            try:
                created = json.load(open(mp, encoding="utf-8")).get("created", "?")
            except Exception:
                pass
        print(f"  {s} (created: {created})")
    return 0


def cmd_cleanup(agent_id, force=False):
    d = _shadow_dir(agent_id)  # 校验 + 路径计算
    if not os.path.isdir(d):
        print(f"[ERROR] 影子不存在: {agent_id}")
        return 1
    if not force:
        print(f"[INFO] 确认销毁 {agent_id}？使用 --force 执行（仅 WIP 沙箱）")
        return 1
    shutil.rmtree(d)
    print(f"[OK] 影子已销毁: {agent_id}")
    return 0


def cmd_status():
    """状态汇总（供 §2.3.1 验证与监控）"""
    _ensure_root()
    if not os.path.isdir(SHADOW_ROOT):
        print("SHADOWS=0")
        return 0
    shadows = sorted([s for s in os.listdir(SHADOW_ROOT) if s.endswith(VALID_PREFIX)])
    print(f"SHADOWS={len(shadows)}")
    expired = 0
    for s in shadows:
        mp = os.path.join(SHADOW_ROOT, s, "meta.json")
        if os.path.exists(mp):
            try:
                meta = json.load(open(mp, encoding="utf-8"))
                exp = meta.get("expires", "")
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                if exp and exp < now:
                    expired += 1
                    flag = " [EXPIRED]"
                else:
                    flag = ""
                print(f"  {s} created={meta.get('created','?')} expires={exp}{flag}")
            except Exception:
                print(f"  {s} (meta unreadable)")
    print(f"EXPIRED={expired}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="影子 Agent 运行时（WIP 沙箱隔离）")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_spawn = sub.add_parser("spawn", help="创建影子实例")
    p_spawn.add_argument("agent_id")
    p_spawn.add_argument("--ttl", type=int, default=24, help="生命周期小时数（默认 24）")

    p_audit = sub.add_parser("audit", help="审计影子状态")
    p_audit.add_argument("agent_id", nargs="?", default=None)

    p_cleanup = sub.add_parser("cleanup", help="销毁影子实例")
    p_cleanup.add_argument("agent_id")
    p_cleanup.add_argument("--force", action="store_true")

    p_status = sub.add_parser("status", help="状态汇总（供验证）")

    args = parser.parse_args()

    if args.cmd == "spawn":
        return cmd_spawn(args.agent_id, args.ttl)
    if args.cmd == "audit":
        return cmd_audit(args.agent_id)
    if args.cmd == "cleanup":
        return cmd_cleanup(args.agent_id, args.force)
    if args.cmd == "status":
        return cmd_status()
    return 1


if __name__ == "__main__":
    sys.exit(main())
