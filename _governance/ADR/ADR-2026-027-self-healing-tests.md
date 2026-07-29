---
id: ADR-2026-027
type: adr
domain: governance
status: draft
title: "自修复脚本测试体系"
decision: "待补充"
alternatives:
 - 待补充
consequences:
 - 待补充
tags: [adr, governance, testing, self-healing]
created: 2026-07-29
updated: 20260729_142616
---

# ADR-2026-027：自修复脚本测试体系

## 背景
验收脚本 8.x 项显示，L1-L4 的端到端测试脚本全部缺失（0/4）。这意味着我们的自修复体系虽然脚本存在，但没有经过"演练验证"，无法证明其在真实故障场景下能正常工作。

## 决策
为每条 L1-L4 脚本建立对应的测试脚本：
1. **L1 测试** (test_l1_basic.py): 故意制造一个缺 Frontmatter 的文件，运行 L1 修复，验证修复结果。
2. **L2 测试** (test_l2_links.py): 创建一个临时断链，运行 L2 修复，验证链接恢复。
3. **L3 测试** (test_l3_compliance.py): 创建一个不合规的 ADR，运行 L3 检查，验证告警触发。
4. **L4 测试** (test_l4_intelligent.py): 创建一个无标签文件，运行 L4 注入，验证标签写入。

## 备选方案
1. **依赖人工验证**: 否决，不可重复、不可自动化、容易遗漏。
2. **集成到 Pre-commit 钩子**: 否决，钩子应该轻量快速，完整测试应在 CI 中运行。

## 后果
- **正面**: 每次修改脚本后都能自动验证，防止"修复引入新 bug"。验收 8.x 项全部可达标。
- **负面**: 测试脚本本身需要维护，初期编写工作量约 2-4 小时。

## 关联
- ADR-2026-022 (L1-L4 体系总纲)
- L1-L4 Self-Healing Architecture
