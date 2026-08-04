---
id: ADR-2026-023-cross-domain-references
doc_id: ADR-021
type: adr
domain: governance
status: active
title: "ADR-2026-023: 跨域引用规范"
date: 2026-07-29
author: WinClaw System
decision: '强制执行 POSIX 跨域相对路径引用'
alternatives:
- 待补充
consequences:
- 待补充
tags:
- adr
- governance
- linking
- cross-domain
created: '2026-07-29'
updated: '20260729_142136'
---

# ADR-2026-023：跨域引用规范

## 背景

Phase 3 断链清理过程中，发现知识库存在多种跨域引用方式不统一的问题：
1. **混合路径风格**：正斜杠 `/` 与反斜杠 `\` 混用，导致链接在跨平台解析时断裂。
2. **冗余 `.md` 后缀**：WikiLink `[[file.md|display]]` 与 Obsidian 推荐的 `[[file|display]]` 标准不一致。
3. **文件夹链接**：`[[../../procurement/]]` 指向目录而非具体文件，增加链接校验难度。

## 决策

强制执行 POSIX 风格的跨域相对路径引用。
1. **路径格式**: 统一使用正斜杠 `/` 和双点号 `../` 进行目录回退。
2. **禁止文件后缀**: WikiLink 链接中严禁包含 `.md` 后缀。
3. **禁止文件夹链接**: 所有链接必须指向具体的 Markdown 文件，严禁链接到文件夹（如 `[[../../procurement/]]`）。
4. **跨域边界**: 从 `01_winclaw_core` 指向业务域（如 `_approved/procurement`）时，必须使用 `../../` 明确层级。

## 备选方案

- **绝对路径**: 使用 `/_approved/procurement/...`。否决原因：破坏知识库的可移植性，迁移时必须批量替换路径。
- **Obsidian 高级链接**: 使用 `[[采购流程|alias]]` 配合复杂的解析插件。否决原因：引入外部依赖，增加 L2 脚本的维护复杂度。
- **文件夹链接**: 允许链接到文件夹以便自动展开。否决原因：违反 P0-5 技术债务清理原则，导致索引困难。

## 后果

**正面**:
- 链接结构清晰，符合程序员直觉，降低认知负荷。
- 极大提升 L2 链接维护脚本的解析效率和准确性。
- 彻底消除因 Windows/Unix 路径差异导致的断链问题。
- 为未来知识库的自动化迁移和重构奠定基础。

**负面**:
- 编写链接时需要精确计算相对路径深度，对新手有一定门槛。
- 目录结构调整（如移动文件）可能导致大面积断链，需配合 L2 脚本及时修复。

