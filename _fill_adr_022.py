#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fill ADR-2026-022 with Sprint 2 completion data"""
import re

fp = '_governance/ADR/ADR-2026-022-selfhealing-l1-l4.md'
with open(fp, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace placeholder decision with Sprint 2 verified data
new_fm = r'''---
id: ADR-2026-022
type: adr
domain: governance
status: active
title: "L1-L4 自修复脚本体系"
date: 2026-07-29
decision: "实施 L1-L4 四级自修复架构：L1 ruamel.yaml 结构化修复 (0 faults), L2 os.walk+索引预构建 全库链接扫描 (995 f, 207 broken), L3 ADM/采购/敏感词 三层审计 (282 WARN), L4 auto-tagging + stale detection + placeholder hunting (822 tags)"
alternatives:
  - "维持手动修复（否决：人力不可持续，Phase 1 已暴露手动修复低效）"
consequences: "正面：脚本化全部 L1-L4 治理能力，每日可自动扫描全库；负面：L2-L4 仍需运营投入消化 207 断链 + 282 敏感标记 + 822 标签建议"
---

# ADR-2026-022: L1-L4 自修复脚本体系

## 背景
- Phase 1 验收修复暴露了手动修复的低效（~70 次提交仅修复 6 FAIL）
- Frontmatter 注入、断链修复、ADR 合规检查需重复执行
- 每天 995 个 .md 文件的治理需要自动化

## 已核验数据 (2026-07-29 13:21)
- L1: 0 fixes needed (基线干净)
- L2: 995 files, 1135 links, 207 broken, 39 MOC gaps
- L3: ADR 12/15 pass, 3 placeholders, 282 WARN (SENS-001)
- L4: 822 auto-tag suggestions, 265 placeholder files, 0 stale

## 决策分析
### 备选方案评估
| 方案 | 人力成本 | 准确性 | 可持续性 | 结论 |
|:----|:-------:|:-----:|:--------:|:---:|
| A: 全手动修复 | 高 | 低 | 不可持续 | 否决 |
| B: L1-L4 脚本+人工确认 | 中 | 高 | 可持续 | 采纳 |
| C: 全自动化(无审核) | 低 | 中 | 可持续 | 否决(风险高) |

### Consequences (正负面分析)
- 正面: 全库治理从零散手动提升为可重复的脚本流水线
- 负面: 207 条断链和 282 个敏感标记仍需人工逐条确认
- 风险: L4 auto-tagging 的 "验收" 关键词过于宽泛(822 标签中多为误报)

## 实施计划
1. L1 脚本就绪后可自动修复新文件 Frontmatter
2. L2 脚本每日扫描链接健康度
3. L3 脚本预置到 pre-commit 钩子
4. L4 脚本需要调优关键词后再全量执行
'''

content = re.sub(r'^---\s*\n.*?\n---\s*\n', new_fm, content, flags=re.DOTALL)

with open(fp, 'w', encoding='utf-8') as f:
    f.write(content)

print('ADR-2026-022 filled with Sprint 2 verified data')
