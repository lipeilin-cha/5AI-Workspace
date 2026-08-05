---
doc_id: GOV-WP-MGMT-001
type: governance
title: 白皮书管理区规则（三分法版）
domain: governance
status: active
owner: 李培林
created: 2026-08-04
updated: 2026-08-05
trust_level: L2
---
# 白皮书管理区（v2.0 · 三分法版）

> 建立：2026-08-04 | 更新：2026-08-05（批5 三分法归位，依据 ADR-2026-041）
> 本目录现为**逻辑导航区**（仅保留本 README），白皮书内容已按三分法归位，见下。

## 三分法归位（2026-08-05）

| 原路径 | 新路径 | 三分法区 | 内容 |
|------|------|------|---------|
| `_approved/whitepaper/`（正本） | `_governance/01_在用/whitepaper/` | 在用 | 卷零~卷七 + atomic/ + README + 验收指令 |
| `_governance/白皮书管理/v1.5_已封版/` | `_governance/02_过时/封版快照/` | 过时 | v1.5 验证报告 + ADR归档 + 执行报告 + 原子化条款表 |
| `_governance/白皮书管理/v1.6_修订中/` | `_governance/03_暂未使用/白皮书草案/` | 暂未使用 | drafts/ + tracking/ + 各卷修订 stub |
| `_governance/verification/` | `_governance/03_暂未使用/verification/` | 暂未使用 | 验收执行报告 + 宪章 + baselines + signoffs |

## 规则约束（强制）

1. **唯一真理源**：白皮书正本 = `_governance/01_在用/whitepaper/`（ADR-2026-041，取代 v2.15 §11.4；现行条款见 v2.16 §12.5）
2. **正本变更**：必须走验收流程（WinClaw_验收执行指令_v13），禁止直改
3. **封版快照冻结**：`02_过时/封版快照/` 为历史归档，禁止修改，仅追溯引用
4. **草案区**：`03_暂未使用/白皮书草案/` 为 AI 可写工作区；新增内容先入此区，验收通过才转正
5. **链接规则**：MOC/文档链接一律指向正本 doc_id（如 [[WP-001]]）；过时/暂未使用区不强制入链
6. **版本演进**：新版本封版时，旧版正本迁入 `02_过时/封版快照/`，新版进 `01_在用/whitepaper/`

## 迁移记录

- 2026-08-04：`_governance/正式资产/白皮书v1.5/` → `白皮书管理/v1.5_已封版/`（57 文件，后补至 62）
- 2026-08-04：`_governance/WinClawAI_白皮书-v1.6_修订中/` → `白皮书管理/v1.6_修订中/`（19 文件）
- 2026-08-05：批4 正本 `_approved/whitepaper/` → `01_在用/whitepaper/`（27 项，commit b0df545）
- 2026-08-05：批5a 封版快照 → `02_过时/封版快照/`、草案 → `03_暂未使用/白皮书草案/`、verification → `03_暂未使用/verification/`
- 备份：`_备份恢复/whitepaper_consolidate_backup_20260804_2115/`
