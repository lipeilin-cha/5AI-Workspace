---
doc_id: GOV-WP-MGMT-001
type: governance
title: 白皮书管理区规则
domain: governance
status: active
created: 2026-08-04
trust_level: L2
---
# 白皮书管理区（v1.0）

> 建立：2026-08-04 | 依据：老板决策（保持 _approved/whitepaper 唯一真理源，归拢白皮书相关内容到本目录）

## 三区结构与边界

| 分区 | 路径 | 内容 | 权限 | 生命周期 |
|------|------|------|------|---------|
| 正本（唯一真理源） | `_approved/whitepaper/` | 卷零~卷七 + atomic/ + README + 验收指令 | **只读** | 已封版，变更走验收流程 |
| v1.5 已封版 | `_governance/白皮书管理/v1.5_已封版/` | v1.5 验证报告 + ADR归档 + 执行报告 + 原子化条款表 | 只读归档 | 已封版，仅追溯 |
| v1.6 修订中 | `_governance/白皮书管理/v1.6_修订中/` | drafts/ + tracking/ + 各卷修订 stub | AI 可写 | 在建，封版后迁移正本 |

## 规则约束（强制）

1. **唯一真理源**：白皮书内容变更仅更新 `_approved/whitepaper/`（治理规则 v2.15 §11.4 已定），禁止直接改归档区
2. **正本只读**：`_approved/whitepaper/` 只读，任何修改必须走验收流程（WinClaw_验收执行指令_v13）
3. **v1.5 冻结**：`v1.5_已封版/` 为历史归档，禁止修改；需要引用时只读
4. **v1.6 在建**：`v1.6_修订中/` 为 AI 可写工作区；新增白皮书内容先入此区，验收通过才转正到 _approved
5. **链接规则**：MOC/文档链接一律指向 _approved 正本 doc_id（如 [[WP-001]]）；归档区不强制入链（health_scorer 豁免 `/白皮书管理/`）
6. **新增内容流程**：drafts/ 起草 → tracking/ 追踪 → 评审 → 验收 → 转正 _approved → 本区对应版本归档
7. **版本演进**：新版本封版时，旧版从 _approved 迁入 v{旧版}_已封版/，新版正本进 _approved

## 迁移记录（2026-08-04）

- `_governance/正式资产/白皮书v1.5/` → `_governance/白皮书管理/v1.5_已封版/`（57 文件）
- `_governance/WinClawAI_白皮书-v1.6_修订中/` → `_governance/白皮书管理/v1.6_修订中/`（19 文件）
- 备份：`_备份恢复/whitepaper_consolidate_backup_20260804_2115/`
