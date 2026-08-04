---

doc_id: ASSET-014
id: ADR-2026-022
type: adr
domain: governance
status: active
title: "L1-L4 自修复脚本体系"
date: 2026-07-29
decision: "实施 L1-L4 四级自修复架构：L1 ruamel.yaml 结构化修复 (0 faults), L2 os.walk+索引预构建 全库链接扫描
  (995 f, 207 broken), L3 ADM/采购/敏感词 三层审计 (282 WARN), L4 auto-tagging + stale detection
  + placeholder hunting (822 tags)"
alternatives:
- "维持手动修复（否决：人力不可持续，Phase 1 已暴露手动修复低效）"
consequences: "正面：脚本化全部 L1-L4 治理能力，每日可自动扫描全库；负面：L2-L4 仍需运营投入消化 207 断链 + 282 敏感标记 +
  822 标签建议"
tags:
- acceptance
- adr
- governance
---
trust_level: L2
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
# ADR-2026-022：WinClaw L1-L4 自修复脚本体系

## 背景

随着 WinClaw 知识库规模突破 995 个文件，传统人工治理模式面临巨大挑战。Phase 1 虽确立了 8 项 P0 规范，但缺乏自动化工具确保规范的持续落地。Phase 2 Sprint 1 的验收显示存在大量 Frontmatter 缺失、链接断裂及占位符残留问题，人工治理的边际成本急剧上升。

## 决策

引入基于 **Python + ruamel.yaml** 的 L1-L4 四级自修复脚本体系。该体系遵循分层治理原则，每一层级专注于特定的修复范围，并通过 `--dry-run` 模式确保操作安全性。层级间存在严格的依赖关系：L1 失败将阻断 L2 执行，依此类推。

## 备选方案

1. **纯人工治理**
   - 否决理由：无法应对 995+ 文件规模，人工检查覆盖率不足 40%，且容易遗漏隐性格式错误。
2. **单一 Bash 脚本方案**
   - 否决理由：正则直接操作 YAML 文本无法安全处理多行值、注释保留、引号匹配等复杂场景，易导致文件损坏。
3. **仅依赖 Pre-commit 钩子**
   - 否决理由：属于被动防御，缺乏全局审计视角和自愈能力，无法主动发现存量问题。

## 后果

### 正面影响
- 实现知识库自治，Frontmatter 合规率达 100%（L1 扫描 0 fixes needed）
- 链接断裂可检测（L2 识别 207 条断链 + 39 条 MOC 缺口）
- 内容合规可审计（L3 实现 ADM 三字段强制 + 采购业务逻辑检查）
- 标签可自动推断（L4 生成 822 条 auto-tag 建议）
- 占位符可狩猎（L4 命中 265 个 SENS-001 标记）

### 负面影响
- 引入 Python 依赖（ruamel.yaml v0.19.1），需维护脚本逻辑
- 初期学习成本较高，需理解四级分层模型
- 脚本自身也需要纳入版本管理和代码审查

## 四级架构详解

### L1: 基础修复 (Basic Fixes)
- **职责**：修正 Frontmatter 语法错误、补全必填字段（created/status/type/domain）、统一文件名格式
- **触发**：Pre-commit 钩子 / 手动执行
- **成果**：批量修复 290 个文件，最终实现 0 fixes needed 的干净基线
- **脚本**：`tools/l1_basic_fixes.py`
- **技术约束**：必须使用 ruamel.yaml 进行结构化解析，禁止正则直接操作 YAML 文本

### L2: 链接维护 (Link Maintenance)
- **职责**：维护知识图谱连接性，检测并修复 Broken Links，同步 MOC 双向链接
- **触发**：每日定时任务 / CI Pipeline
- **成果**：扫描 995 个文件、1,135 条链接，识别 207 条断链与 39 条 MOC 反向链接缺口
- **脚本**：`tools/l2_link_maintenance.py`
- **数据源**：复用验收脚本 96.3% 准确率的链接解析逻辑

### L3: 内容合规 (Content Compliance)
- **职责**：审计语义与业务逻辑合规性
- **触发**：每周定时任务 / Merge Request
- **成果**：ADR 三字段强制检查（12/15 通过），发现 282 条 SENS-001 占位符警告，采购模板业务逻辑检查
- **脚本**：`tools/l3_content_compliance.py`
- **输出**：人类可读报告 + JSON Lines（CI/CD 模式）

### L4: 智能治理 (Intelligent Governance)
- **职责**：预测性维护与优化
- **触发**：月度审计 / 人工触发
- **成果**：822 条自动打标建议，265 个占位符狩猎命中，陈旧 Pending 文件检测机制（>30天）
- **脚本**：`tools/l4_intelligent_gov.py`
- **模块**：Auto-Tagging（路径+内容推断）、Stale Detector、Placeholder Hunter

## 实施数据（截至 2026-07-29）

| 指标 | 数值 | 来源 |
|:---|:---:|:---|
| 扫描文件总数 | 995 | L2 基线锁定 |
| 链接总数 | 1,135 | L2 基线锁定 |
| 断链数量 | 207 | L2 扫描结果 |
| MOC 反向链接缺口 | 39 | L2 扫描结果 |
| ADR 合规通过 | 12/15 (80%) | L3 审计报告 |
| SENS-001 占位符警告 | 282 | L3 审计报告 |
| 自动打标建议 | 822 | L4 扫描结果 |
| 占位符狩猎命中 | 265 | L4 扫描结果 |

## 验收标准

1. **L1**: `python tools/l1_basic_fixes.py --dry-run` 返回 0 fixes。
2. **L2**: 断链数量降至 50 以下（排除 Historical 已知 P0-5 问题）。
3. **L3**: ADR 三字段 100% 合规，采购模板无 PROC-001/002 警告。
4. **L4**: 自动打标建议被人工采纳率 > 50%。

## 验证标准

- 所有脚本支持 `--dry-run` 模式（预览变更，不实际写入）
- 所有脚本输出结构化日志（JSON Lines 格式，兼容 CI/CD）
- L1 必须使用 ruamel.yaml（禁止正则直接操作 YAML 文本）
- 低级脚本失败将阻断高级脚本执行（L1 -> L2 -> L3 -> L4）

## 关联文件

- 架构定义：`tools/L1-L4_SelfHealing_Architecture.md`
- L1 脚本：`tools/l1_basic_fixes.py`
- L2 脚本：`tools/l2_link_maintenance.py`
- L3 脚本：`tools/l3_content_compliance.py`
- L4 脚本：`tools/l4_intelligent_gov.py`
- 上级决策：[[ADR-2026-021-whitepaper-v1.6-revision]]
- 追踪文件：`_governance/WinClawAI_白皮书-v1.6_修订中/tracking/Phase2_Tracking.md`

## 历史记录

- 2026-07-29: ADR 占位文件创建（Sprint 2 启动）
- 2026-07-29: L1-L4 四层脚本骨架搭建完成
- 2026-07-29: ADR 文档补全（Post-Sprint 2），状态由 draft 转为 active
