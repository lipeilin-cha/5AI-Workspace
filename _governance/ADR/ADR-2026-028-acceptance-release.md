---
id: ADR-2026-028
type: adr
domain: governance
status: draft
title: "验收与发布流程"
decision: "待补充"
alternatives:
 - 待补充
consequences:
 - 待补充
tags: [adr, governance, acceptance, release]
created: 2026-07-29
updated: 20260729_142616
---

# ADR-2026-028：验收与发布流程

## 背景
Phase 3 验收冲刺中，我们发现验收脚本的手动执行流程存在"遗忘提交"、"钩子阻塞"等问题。需要建立标准化的验收与发布流程，确保每次迭代的合规性可重复验证。

## 决策
1. **验收前置条件**: 每次验收前，必须 git status 为 clean，且 L1 dry-run 返回 0 fixes。
2. **验收脚本位置**: 验收脚本统一存放在 _governance 目录，命名格式 WinClaw_知识库合规验收终验清单_vX.X.ps1。
3. **报告归档**: 每次验收报告自动写入 _metrics/reports/acceptance_report_YYYYMMDD.md。
4. **发布门槛**: 总分 >= 62/75 (83%) 且前置门槛 6/6 全绿，方可发布正式版。

## 备选方案
1. **自动化 CI 验收**: 理想方案，但需要 GitHub Actions 或 Jenkins 环境，目前暂缓。
2. **放宽门槛至 50/75**: 否决，62/75 是白皮书 v1.6 的硬性目标。

## 后果
- **正面**: 验收流程标准化，每次迭代都有可追溯的报告，发布质量有保障。
- **负面**: 每次验收需要手动执行脚本，约 5-10 分钟。

## 关联
- ADR-2026-022 (L1-L4 自修复体系)
- Phase 3 Closure Summary
