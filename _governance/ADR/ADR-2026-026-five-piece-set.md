---
id: ADR-2026-026
type: adr
domain: governance
status: draft
title: "五件套文件规范"
decision: "待补充"
alternatives:
 - 待补充
consequences:
 - 待补充
tags: [adr, governance, five-piece, template]
created: 2026-07-29
updated: 20260729_142616
---

# ADR-2026-026：五件套文件规范

## 背景
验收脚本 4.7 项检查显示，WinClaw 知识库缺失 13 个"五件套"文件。五件套是每个业务域必备的标准知识资产，确保知识覆盖的完整性。

## 决策
每个业务域（contract_mgmt、procurement、bidding、finance）必须包含以下五类文件：
1. **概述/入口文件** (README.md 或 index.md): 该域的知识地图和入口。
2. **核心流程文档** (*_flow.md): 描述该域的核心业务流程。
3. **模板库** (templates/ 目录): 标准化文档模板。
4. **检查清单** (*_checklist.md): 操作前的合规检查项。
5. **术语表** (*_glossary.md): 该域专有名词解释。

## 备选方案
1. **三件套（精简版）**: 否决，验收标准要求五件套，且精简版不足以覆盖复杂业务场景。
2. **七件套（扩展版）**: 否决，过度设计，增加维护负担。

## 后果
- **正面**: 知识资产结构标准化，新人上手快，验收脚本 4.7 项可直接通过。
- **负面**: 初始创建成本较高（4域 x 5件 = 20个文件），部分文件初期内容可能较薄。

## 关联
- ADR-2026-022 (L1-L4 自修复体系)
- Phase 3 Closure Summary
