---

doc_id: ADR-005
id: ADR-2026-007
type: adr
domain: governance
status: accepted
title: Pre-commit Hook 机制
date: 2026-05
decision: "实施 Pre-commit Hook 机制以强制编码规范"
alternatives:
- "手动检查（否决：人工效率低、易遗漏）"
consequences: "正面：自动化拦截不合规提交；负面：增加了开发流程的摩擦"
created: '2026-07-29'
tags:
- adr
- governance
---
trust_level: L2
﻿---
# === 身份层 ===
id: adr-2026-007
type: adr
domain: 系统治理
status: accepted

# === 版本层 ===
version: 1.0
effective_date: 2026-07-07
review_cycle: 半年度
change_log:
  - date: 2026-07-07
    author: 主智能体
    reason: "创建 Pre-commit Hook 机制"

# === 关系层 ===
relates:
  - type: "relates_to"
    target: "`[[tpl_adr]]`"
  - type: "relates_to"
    target: "`[[tpl_rule]]`"
  - type: "relates_to"
    target: "`[[tpl_entity]]`"
  - type: "relates_to"
    target: "`[[tpl_case]]`"

# === 元数据 ===
owner: 主智能体
tags: [ADR, Pre-commit, Hook, 知识治理, 质量控制]

# === AI信任与自动化标记 ===
trust_level: L2
automation_ready: false
---

# ADR-2026-007：Pre-commit Hook 机制

> 状态：✅ 已采纳 | 日期: 2026-07-07 | 作者: 主智能体

## 背景

需要防止不符合规范的文档提交到 Git 仓库。手动检查效率低且容易遗漏，需要自动化校验机制。

## 决策

**选方案 B**。理由：

1. 自动化校验比人工检查更可靠
2. Python 跨平台支持
3. 可扩展性强，可添加更多校验规则

## 校验规则

1. Frontmatter 必须存在
2. 必填字段：id, type, status, version
3. id 格式合法
4. status 值为标准值
5. 不包含敏感信息（API Key 等）

## 后果

### 正面影响
- 所有提交自动校验
- 防止坏格式进入仓库
- 提高代码质量

### 负面影响
- 初期需要学习 Hook 机制
- 需要维护 Hook 脚本

### 需要跟进的事项
- [ ] 添加更多校验规则
- [ ] 优化错误提示信息
- [ ] 添加 Hook 禁用选项

## 相关规则

- [[ADR-2026-001-三层目录隔离架构升级]]
- [[ADR-2026-006_AI信任分级机制]]

## 批准

- 提案人：主智能体
- 批准人：李培林
- 日期：2026-07-07

