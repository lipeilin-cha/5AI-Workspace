#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
经营分析助手 attachments 自动挂载脚本
检查文件存在性后，将有效的文件追加到 openclaw.json 的 analysis agent attachments
"""

import json
import os
import sys

OPENCLAW_JSON = r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json"

ATTACHMENTS = {
    "KNOWLEDGE.md": r"D:\5AI-Workspace\经营分析库\KNOWLEDGE.md",
    "KPI指标体系": r"D:\5AI-Workspace\经营分析库\knowledge\01_基础库\KPI指标体系.md",
    "异常数据阈值": r"D:\5AI-Workspace\经营分析库\knowledge\02_规则库\异常数据阈值规则.md",
    "财务分析模型": r"D:\5AI-Workspace\经营分析库\knowledge\02_规则库\财务分析模型.md",
    "经营分析SOP": r"D:\5AI-Workspace\经营分析库\knowledge\01_基础库\经营分析工作流SOP.md",
    "可视化标准": r"D:\5AI-Workspace\经营分析库\knowledge\02_规则库\可视化标准.md",
    "数据字典": r"D:\5AI-Workspace\经营分析库\knowledge\01_基础库\数据字典.md",
    "经营健康度模型": r"D:\5AI-Workspace\经营分析库\knowledge\02_规则库\经营健康度模型.md",
}


def main():
    with open(OPENCLAW_JSON, "r", encoding="utf-8") as f:
        config = json.load(f)

    agent_list = config.get("agents", {}).get("list", [])
    analysis_agent = None
    for agent in agent_list:
        if agent.get("id") == "analysis":
            analysis_agent = agent
            break

    if analysis_agent is None:
        print("ERROR: 未找到 id=analysis 的 agent")
        sys.exit(1)

    print("Found agent: %s (%s)" % (analysis_agent.get("id"), analysis_agent.get("name", "N/A")))

    if "attachments" not in analysis_agent:
        analysis_agent["attachments"] = {}

    current_attachments = analysis_agent["attachments"]
    current_names = set(current_attachments.keys())
    print("Current attachments: %d" % len(current_attachments))

    added = 0
    skipped = 0
    errors = 0

    for name, path in ATTACHMENTS.items():
        if not os.path.exists(path):
            print("  [SKIP] Does not exist: %s -> %s" % (name, path))
            skipped += 1
            continue

        if name in current_names:
            print("  [OK] Already exists (skip): %s" % name)
            skipped += 1
            continue

        analysis_agent["attachments"][name] = {"path": path}
        current_names.add(name)
        added += 1
        print("  [ADD] New: %s -> %s" % (name, path))

    with open(OPENCLAW_JSON, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

    print("")
    print("=" * 50)
    print("Done!")
    print("  Added: %d" % added)
    print("  Skipped: %d" % skipped)
    print("  Errors: %d" % errors)
    print("  Total: %d attachments" % len(analysis_agent["attachments"]))


if __name__ == "__main__":
    main()
