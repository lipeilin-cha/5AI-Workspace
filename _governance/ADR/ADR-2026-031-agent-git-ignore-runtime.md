---
id: ADR-2026-031
doc_id: ADR-029
type: adr
domain: governance
status: active
title: "Agent 目录 Git 忽略与运行时隔离规范"
decision: >
  强制实施 Agent 目录的 Git 隔离策略：
  1. 物理存在性优先：01_winclaw_core/agents/ 下五件套文件必须物理存在（以满足验收4.7），但 Git 永不跟踪。
  2. 运行时独占：01_winclaw_core/agents/ 由 WinClaw 引擎独占管理，禁止人工编辑或 git add -f 强制入库。
  3. CI/CD 例外：若需验证 Agent 配置，使用独立沙箱环境，不修改主仓库 .gitignore。
  4. 知识源唯一：业务 Agent 的 KNOWLEDGE.md 仅作为指向 _approved/ 的 WikiLink 占位符，内容维护权归属业务域。
alternatives:
  - 将 Agent 配置纳入 Git 版本控制：否决，会导致运行时状态与版本历史冲突。
  - 移除 Agent 目录下占位文件：否决，验收 4.7 依赖物理存在性检测。
consequences:
  - 正面：仓库纯净（无运行时噪音），架构稳定（防误操作），验收兼容（文件存在性满足检测）。
  - 负面：Agent 配置版本追溯依赖 WinClaw 自身备份，新人需阅读此 ADR。
tags: [adr, governance, git, agents, runtime, isolation]
created: 20260730_090722
updated: 20260730_090722
---

# ADR-2026-031：Agent 目录 Git 忽略与运行时隔离规范

## 背景
2026-07-30 验收确认发现：01_winclaw_core/agents/ 目录受 .gitignore 保护，
35 个五件套文件物理存在（满足验收 4.7），但 Git 不跟踪。
这是 WinClaw 引擎管理运行时配置的设计特性，需宪法级固化。

## 决策详情
基于 ADR-2026-030 三层架构，明确 Git 边界：
1. 检测与跟踪分离：验收关注物理存在性，Git 关注版本跟踪性。
2. 引擎主权：WinClaw 引擎对 agents/ 拥有最高写入权限。
3. 禁止逃逸：严禁 git add -f 01_winclaw_core/agents/。

## 验收标准
1. .gitignore 持续包含 01_winclaw_core/agents/**。
2. git status 中 agents/ 永不显示为 untracked。
3. 验收 4.7 返回 PASS。

## 关联
- [[ADR-2026-030-agent-three-tier-architecture]] (智能体配置三层规范)
- [[ADR-2026-022-selfhealing-l1-l4]] (L1-L4 自修复体系)
- `_metrics/reports/Phase3_Closure_Summary_20260729_141607`
