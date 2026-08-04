---
owner: WinClaw 主智能体
title: 进化规则库
doc_id: EVOLVED-RULES-README
status: active
last_updated: 2026-08-04
type: rules-registry
domain: governance
---
# 进化规则库（evolved_rules）

> 依据：宪章 5.C.5 —— `evolved_rules/` 中规则有人类审核记录（PR 签名）。
> 进化引擎（system-analyst）产出/吸收的规则，必须经人类审核签名后方可进入 `_approved/`。

## 目录规范

| 路径 | 用途 |
|------|------|
| `evolved_rules/proposed/` | 进化引擎提出的候选规则（pending） |
| `evolved_rules/approved/` | 人类审核通过 + 签名（含 PR 记录） |
| `evolved_rules/rejected/` | 审核驳回（附驳回理由） |
| `evolved_rules/audit_log.md` | 全部审核记录的流水账（含 PR 签名） |

## 审核流程（PR 签名）

1. **提出**：进化引擎写候选规则到 `proposed/`，带 `proposed_by` / `proposed_date` / `rationale`
2. **审核**：治理层人类审核，评估逻辑一致性、环境匹配度、与现有规则冲突
3. **签名**：通过 → 规则移入 `approved/`，在 `audit_log.md` 记录 `PR 编号 + 审核人签名 + 日期`
4. **落地**：approved 规则由治理层决定是否进入 `_approved/`（AI 不自动批量转正）

## 当前状态

- [ ] 首批进化规则审核记录已建立（本文件）
- [ ] 规则流转机制（proposed → approved/rejected）已生效
