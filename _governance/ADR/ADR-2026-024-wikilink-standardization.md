---
id: ADR-2026-024
doc_id: ADR-022
type: adr
domain: architecture
status: active
title: "WikiLink 标准化规范"
decision: '统一 WikiLink 书写规范：1. 禁止 .md 后缀；2. 优先使用中文文件名作为链接文本；3. 别名仅在文件名含特殊字符时使用 [目标|显示文本] 格式；4. 中文文件名合法，但必须设置 Frontmatter 的 title 字段作为 fallback。'
alternatives:
 - 强制英文文件名 + 别名: 否决，增加书写负担，降低可读性。
 - 允许 .md 后缀兼容模式: 否决，新旧格式混用增加 L2 维护成本。
consequences:
 - 正面: 链接格式统一，L2 脚本解析零歧义，人工书写有章可循。
 - 负面: 初期可能有漏网之鱼，由 L2 脚本兜底检测。
tags: [adr, architecture, wiki-links, obsidian]
created: 2026-07-29
updated: 20260729_142712
---

# ADR-2026-024：WikiLink 标准化规范

## 背景
Phase 3 修复了 21 条包含 .md 后缀的 WikiLink 断链，并发现大量链接格式不一致的问题（有的用别名、有的用全路径、有的用中文文件名）。为杜绝此类问题再生，需要确立统一的 WikiLink 书写规范。

## 决策
1. **禁止 .md 后缀**: WikiLink 中永远不写 .md，Obsidian 会自动解析。
2. **优先使用文件名**: `[[采购流程概述]]` 优于 `[[procurement_flow_v2]]`。
3. **别名仅在必要时使用**: 当文件名过长或含特殊字符时，使用 `[[目标文件|显示文本]]` 格式。
4. **中文文件名允许**: WinClaw 运行在 Windows + UTF-8 环境，中文文件名是合法的，但必须在 Frontmatter 中设置 title 字段作为 fallback。

## 备选方案
1. **强制英文文件名 + 别名**: 否决，增加书写负担，降低可读性。
2. **允许 .md 后缀兼容模式**: 否决，会导致新旧格式混用，增加 L2 维护成本。

## 后果
- **正面**: 链接格式统一，L2 脚本解析零歧义，人工书写有章可循。
- **负面**: 需要团队成员养成新习惯，初期可能有漏网之鱼（由 L2 脚本兜底）。

## 关联
- ADR-2026-023 (跨域引用规范)
- L1-L4 Self-Healing Architecture

