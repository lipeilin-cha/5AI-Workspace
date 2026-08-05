---
type: changelog
title: WinClaw 变更日志
domain: governance
status: active
---
# WinClaw Changelog

## v2.0-workspace-restructured (2026-08-01)

### 🏗️ 工作区重构（P0~P4 全阶段）

- **白皮书五合一**：`_governance/01_在用/whitepaper/` 定为唯一真理源；3 份副本归档至 `_archive/whitepaper_legacy_20260801/`；`正式资产/` 目录 5 个占位符卷文件删除
- **Agent 身份统一**：purchase stub → procurement（唯一）；核心名单 5→6（含 system-analyst）；main 目录 stub 补齐七件套
- **根目录净化**：65 项 → 41 项（-37%）；vault_* 3 个空壳删除；17 个脚本已先前迁入 tools/
- **_staging 清洗**：52 个调试文件 → `_archive/staging_cleanup_20260801/`；现仅 8 项（含 3 份 ADR draft + 重构方案）

### 🔗 路径引用全面修复

- **AGENTS.md**：16 条 `00_大脑_Obsidian` / `01_手脚_WinClaw` 旧路径 → 真实路径（`_governance/01_在用/whitepaper/` / `_governance/` / `tools/`）
- **TOOLS.md**：5 条知识库索引 + 4 条 Agent 工作区 + 2 条系统内核路径全部更新
- **README.md**：`00_core_brain/` → 实际目录；Agent 数 5→6
- **最终验证**：`findstr` 全库 `00_大脑_Obsidian` / `01_手脚_WinClaw` / `purchase` 残留 = 0

### 📋 技术债登记

- `_governance/技术债/命名规范遗留清单.md`：4 项（中文目录、版本号等）
- `_governance/技术债/路径引用遗留清单.md`：16 条已修复审计记录 + 3 条待确认
- `_governance/技术债/白皮书遗留清单.md`：五合一操作审计 + 2 条遗留

### 📊 验证

- **full_selfcheck**：182 项，PASS=145 (79.7%)，FAIL=0，WARN=28，MISS=9
- **final_verify v1.5**：413 项，PASS=356 (86.2%)，FAIL=27，PARTIAL=30（FAIL 27 项中绝大多数为能力未落地/条款过时，非功能缺陷）
- **full_audit**：4/4 passed，0 errors

---

## v1.5-production-ready (2026-07-27)

### 🛡️ Security & Governance

- **Critical**: Deployed `.gitignore` to block `.env`, secrets, and runtime logs.
- **Cleanup**: Purged 300+ legacy Chinese-named files from `_archive/L0_graveyard`.
- **Compliance**: Removed deprecated staging data predating v1.5 foundation.

### 📊 Foundation Baseline

- **Audit**: Accepted v1.5 Foundation Baseline Report.
- **Integrity**: Validated Junction I/O (`contract/knowledge`).
- **Structure**: Confirmed 7-agent autonomy and 18-core-kernel stability.

---

## v1.5-agent-audited-final (2026-07-26)

### 🏗️ Structural Hardening

- **P0 Fix**: Resolved `contract/knowledge` Junction mounting failure.
- **Sanitization**: Eliminated 15 dead links across core agents.
- **Normalization**: Removed legacy `01_手脚_WinClaw` paths; unified to `C:\WinClaw_Vault`.

### 🤖 Agent Integrity

- **Main Agent**: Purged duplicate config files in `01_winclaw_core/agents/main/`.
- **System-Analyst**: Identified missing `SOUL.md` (Scheduled for v1.6).
- **Global**: Standardized Frontmatter headers.

---

## v1.4-autonomous-base (2026-07-20)

### 🤖 Autonomy Framework

- **Agents**: Established 7-agent architecture (main, contract, procurement, etc.).
- **Kernel**: Deployed core scripts (health_check, SOP_Enforcer, cognitive_mapper).
- **Observability**: Implemented Canary Scoring and Health Dashboard.

---

## v1.3-cognitive-core (2026-07-15)

### 🧠 Cognitive Mapping

- **Mapping**: Introduced `cognitive_mapper.py` for knowledge topology.
- **Graph**: Initial generation of knowledge landscape.
- **Zombie Detection**: Implemented scripts to identify orphaned nodes.

---

## v1.2-initial-structure (2026-07-10)

### 🌱 Initialization

- **Repository**: Initialized WinClaw Vault.
- **Directories**: Established `_approved`, `_staging`, `_archive` partitioning.
- **Core**: Basic agent scaffolding.
