---
doc_id: ADR-2026-034
status: accepted
date: 2026-08-02
title: 合同知识库双份镜像去重方案裁定
type: architecture
domain: governance
---

# ADR-2026-034: 合同知识库双份镜像去重方案裁定

## 背景

工作区大扫除 S2 发现：`01_winclaw_core/agents/contract/knowledge/`（278 文件）与 `_approved/contract_mgmt/`（278 文件）**内容完全相同**（MD5 全一致，1.8MB 重复），目录结构完全镜像。违反治理规则"单一真理源"原则。

## 调查结论（2026-08-02）

| 检查项 | 结果 |
|:---|:---|
| 目录结构对比 | 完全一致（5 顶层 + 58 子目录） |
| 文件数量 | 两侧均 278 文件，无单侧新增（当前静态镜像） |
| Agent 加载方式 | `AGENTS.md` 用相对路径 `knowledge/` 引用 |
| territory 声明 | **过时路径**（`01_手脚_WinClaw/01_业务执行库/...`，当前工作区已不存在），deny 明确"禁止写入 _approved" |
| symlink 可行性 | ❌ 无管理员权限 + `git core.symlinks=false`，Windows symlink 无法实施 |
| Agent 写入需求 | knowledge/ 当前纯只读；写入区在旧路径（未验证映射） |

## 方案选项

### 方案 B：保留双份 + 防漂移同步（推荐）
- 保持 `knowledge/`（Agent 工作副本）与 `_approved/contract_mgmt/`（唯一真理源）双份
- 新增 `tools/sync_contract_knowledge.py`：单向同步 `_approved → knowledge`，检测差异并告警
- 优点：改动最小、风险最低、Agent 加载不变
- 缺点：仍存双份（但已消除"漂移"风险）

### 方案 C：只删 agent 侧副本，Agent 直接读 _approved
- 删除 `knowledge/`，将 AGENTS.md 中所有 `knowledge/` 相对路径改为 `_approved/contract_mgmt/` 绝对路径
- 优点：彻底消除双份，真正单一真理源
- 缺点：改动大（AGENTS.md 数十处路径）、需验证 Agent 加载、territory 需同步更新（add read 权限到 _approved/contract_mgmt）

### 方案 A：symlink（已否决）
- 无管理员权限 + git 不支持，**不可行**

## 决策

**采用方案 C**（老板 2026-08-02 06:55 裁定）：删除 agent 侧 knowledge/ 副本，Agent 直接读 `_approved/contract_mgmt/`。

执行内容：
- 6 个 contract 文件（AGENTS.md/AGENTS_learning.md/HEARTBEAT.md/README.md/SOUL.md/TOOLS.md）52 处 `knowledge/` 相对引用 → `C:/WinClaw_Vault/_approved/contract_mgmt/` 绝对路径
- `knowledge/` 目录（278 文件）归档至 `_archive/contract_knowledge_legacy_20260802/`
- `agent.territory.yaml` 更新为 v2.0：read 增加 `_approved/contract_mgmt/**`，路径对齐当前工作区
- 全系统一致（其他 agent 均直读 _approved）

本 ADR 状态：accepted。

## 影响

- 方案 B：新增同步脚本 + cron 或手动执行
- 方案 C：AGENTS.md 路径重构 + territory 更新 + 加载验证

## 关联

- 治理规则 v2.0（2026-08-01）"单一真理源"红线
- ADR-2026-033（工作区规则 v2.0 统一）
