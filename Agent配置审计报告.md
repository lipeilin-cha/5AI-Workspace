# Agent 配置审计报告

> 扫描时间：2026-07-23 00:20 CST  
> 扫描范围：`D:\5AI-Workspace\00_大脑_Obsidian\_approved\宪法与进化\agents\`  
> 模式：只读审计

---

## 1. 审计总览

| 属性 | 值 |
|------|-----|
| **Agent 目录数** | 7 |
| **文件总数** | 76 |
| **YAML 文件数** | 49 |
| **MD 文件数** | 27 |
| **创建时间** | 全部 2026-07-20 11:13 |
| **命名一致性** | ⚠️ **不统一**（采购域用 `purchase`，计划书中要求改为 `procurement`）|

---

## 2. 各 Agent 目录结构

### 2.1 main（主智能体）— 12 个文件

| 文件 | 大小 | 类型 |
|------|------|------|
| `agent.territory.yaml` | 1,570 B | 领土声明（全局只读 + _staging 写入）|
| `agent.diplomacy.yaml` | 997 B | 外交声明 |
| `agent.identity.yaml` | 635 B | 身份声明 |
| `agent.lifecycle.yaml` | 1,157 B | 生命周期管理 |
| `agent.observability.yaml` | 1,277 B | 可观测性配置 |
| `CONSTITUTION_BINDING.md` | 2,703 B | 宪法绑定 |
| `CHARTER_main.md` | 1,966 B | 使命章程 |
| `CAPABILITY_main.md` | 1,943 B | 能力矩阵 |
| `BUDGET_main.md` | 1,350 B | 预算规则 |
| `SLA_main.md` | 1,347 B | SLA 定义 |
| `safety.yaml` | 1,527 B | 安全策略 |
| `ADR_main.md` | 4,240 B | 架构决策记录 |

### 2.2 contract（合同）— 12 个文件

| 文件 | 大小 | 类型 |
|------|------|------|
| `agent.territory.yaml` | 1,449 B | 领土声明 |
| `agent.diplomacy.yaml` | 819 B | 外交声明 |
| `agent.identity.yaml` | 519 B | 身份声明 |
| `agent.lifecycle.yaml` | 832 B | 生命周期管理 |
| `agent.observability.yaml` | 898 B | 可观测性 |
| `ATOMIC_RULES.yaml.md` | 6,270 B | ⭐ 原子规则（YAML 嵌入 Markdown）|
| `CONSTITUTION_BINDING.md` | 3,046 B | 宪法绑定 |
| `CHARTER_contract.md` | 1,296 B | 使命章程 |
| `CAPABILITY_contract.md` | 1,164 B | 能力矩阵 |
| `BUDGET_contract.md` | 1,077 B | 预算规则 |
| `SLA_contract.md` | 1,124 B | SLA 定义 |
| `safety.yaml` | 1,905 B | 安全策略 |

> **注意**：`ATOMIC_RULES.yaml.md` 是唯一嵌入了规则内容的 Agent 文件，迁移时需特别处理。

### 2.3 purchase（采购）— 11 个文件

| 文件 | 大小 | 类型 |
|------|------|------|
| `agent.territory.yaml` | 1,639 B | 领土声明 |
| `agent.diplomacy.yaml` | 878 B | 外交声明 |
| `agent.identity.yaml` | 519 B | 身份声明 |
| `agent.lifecycle.yaml` | 1,074 B | 生命周期管理 |
| `agent.observability.yaml` | 1,090 B | 可观测性 |
| `market_data_sources.yaml` | 1,496 B | ⭐ 市场数据源配置 |
| `safety.yaml` | 2,087 B | 安全策略 |
| `CHARTER_purchase.md` | 1,036 B | 使命章程 |
| `CAPABILITY_purchase.md` | 911 B | 能力矩阵 |
| `BUDGET_purchase.md` | 1,040 B | 预算规则 |
| `SLA_purchase.md` | 850 B | SLA 定义 |

> **注意**：`market_data_sources.yaml` 是采购域特有文件，存储数据源 URL/认证。

### 2.4 bid（投标）— 10 个文件

| 文件 | 大小 | 类型 |
|------|------|------|
| `agent.territory.yaml` | 1,551 B | 领土声明（含爬虫架构）|
| `agent.diplomacy.yaml` | 1,292 B | 外交声明 |
| `agent.identity.yaml` | 502 B | 身份声明 |
| `agent.lifecycle.yaml` | 217 B | 生命周期（极小，可能不完整）|
| `agent.observability.yaml` | 856 B | 可观测性 |
| `safety.yaml` | 1,700 B | 安全策略 |
| `CHARTER_bid.md` | 1,037 B | 使命章程 |
| `CAPABILITY_bid.md` | 577 B | 能力矩阵 |
| `BUDGET_bid.md` | 986 B | 预算规则 |
| `SLA_bid.md` | 370 B | SLA 定义（极小）|

> **注意**：`agent.lifecycle.yaml` 仅 217 字节，`SLA_bid.md` 仅 370 字节，可能是草稿或未完善。

### 2.5 system-analyst（系统分析）— 10 个文件

| 文件 | 大小 | 类型 |
|------|------|------|
| `agent.territory.yaml` | 1,332 B | 领土声明（含进化提案流程）|
| `agent.diplomacy.yaml` | 1,355 B | 外交声明 |
| `agent.identity.yaml` | 954 B | 身份声明 |
| `agent.lifecycle.yaml` | 965 B | 生命周期管理 |
| `agent.observability.yaml` | 1,072 B | 可观测性 |
| `safety.yaml` | 926 B | 安全策略 |
| `CHARTER_system-analyst.md` | 2,516 B | 使命章程 |
| `CAPABILITY_system-analyst.md` | 1,621 B | 能力矩阵 |
| `BUDGET_system-analyst.md` | 687 B | 预算规则 |
| `SLA_system-analyst.md` | 1,165 B | SLA 定义 |

### 2.6 analysis（经营分析）— 11 个文件

| 文件 | 大小 | 类型 |
|------|------|------|
| `agent.territory.yaml` | 1,259 B | 领土声明（含跨库校验铁律）|
| `agent.diplomacy.yaml` | 1,435 B | 外交声明 |
| `agent.identity.yaml` | 876 B | 身份声明 |
| `agent.lifecycle.yaml` | 1,177 B | 生命周期管理 |
| `agent.observability.yaml` | 957 B | 可观测性 |
| `cross_validation_thresholds.yaml` | 989 B | ⭐ 跨库校验阈值 |
| `safety.yaml` | 1,730 B | 安全策略 |
| `CHARTER_analysis.md` | 1,062 B | 使命章程 |
| `CAPABILITY_analysis.md` | 512 B | 能力矩阵 |
| `BUDGET_analysis.md` | 1,006 B | 预算规则 |
| `SLA_analysis.md` | 416 B | SLA 定义 |

> **注意**：`cross_validation_thresholds.yaml` 是经营分析域特有文件，存储跨库数据校验阈值。

### 2.7 hydro（水文）— 10 个文件

| 文件 | 大小 | 类型 |
|------|------|------|
| `agent.territory.yaml` | 1,148 B | 领土声明 |
| `agent.diplomacy.yaml` | 681 B | 外交声明 |
| `agent.identity.yaml` | 427 B | 身份声明（极小）|
| `agent.lifecycle.yaml` | 187 B | 生命周期（极小，可能不完整）|
| `agent.observability.yaml` | 955 B | 可观测性 |
| `safety.yaml` | 1,114 B | 安全策略 |
| `CHARTER_hydro.md` | 1,023 B | 使命章程 |
| `CAPABILITY_hydro.md` | 368 B | 能力矩阵（极小）|
| `BUDGET_hydro.md` | 274 B | 预算规则（极小）|
| `SLA_hydro.md` | 400 B | SLA 定义（极小）|

> **注意**：hydro 的 `agent.identity.yaml`（427 B）、`agent.lifecycle.yaml`（187 B）、`CAPABILITY_hydro.md`（368 B）等均为极小文件，说明该 Agent 处于草稿阶段。

---

## 3. 文件结构一致性分析

### 3.1 统一文件（7 个 Agent 均有）

| 文件 | 说明 |
|------|------|
| `agent.territory.yaml` | ✅ 所有 7 个 Agent 都有，结构统一 |
| `agent.diplomacy.yaml` | ✅ 所有 7 个 Agent 都有 |
| `agent.identity.yaml` | ✅ 所有 7 个 Agent 都有 |
| `agent.lifecycle.yaml` | ✅ 所有 7 个 Agent 都有 |
| `agent.observability.yaml` | ✅ 所有 7 个 Agent 都有 |
| `safety.yaml` | ✅ 所有 7 个 Agent 都有 |
| `CHARTER_*.md` | ✅ 所有 7 个 Agent 都有 |
| `CONSTITUTION_BINDING.md` | ⚠️ main + contract 有（4 个），其他 5 个无 |

### 3.2 非统一文件（缺少）

| 文件 | 拥有者 | 缺少者 |
|------|--------|--------|
| `BUDGET_*.md` | 全部 7 个 | — |
| `SLA_*.md` | 全部 7 个 | — |
| `CAPABILITY_*.md` | 全部 7 个 | — |
| `ADR_*.md` | **仅 main** | contract/purchase/bid/system-analyst/analysis/hydro |

### 3.3 Agent 特有文件

| 文件 | Agent | 说明 |
|------|------|------|
| `ATOMIC_RULES.yaml.md` | contract | 原子规则（YAML 嵌入 Markdown）|
| `market_data_sources.yaml` | purchase | 市场数据源配置 |
| `cross_validation_thresholds.yaml` | analysis | 跨库校验阈值 |
| （无） | bid | 无特有文件 |
| （无） | hydro | 无特有文件 |

---

## 4. 迁移关键发现

### 4.1 路径硬编码（必须替换 D:\ → C:\）

所有 7 个 `agent.territory.yaml` 均硬编码了 `D:/5AI-Workspace/` 路径，迁移时必须批量替换：

| Agent | 路径出现次数 | 写入路径数 |
|-------|------------|-----------|
| main | 9 处 D: 路径 | 5 处写入 + 3 处只读 + 1 处 deny |
| contract | 7 处 D: 路径 | 4 处写入 + 2 处只读 + 1 处 deny |
| purchase | 7 处 D: 路径 | 4 处写入 + 2 处只读 + 1 处 deny |
| bid | 9 处相对路径 | 无 D: 前缀（已用相对路径）|
| system-analyst | 10 处相对路径 | 无 D: 前缀（已用相对路径）|
| analysis | 9 处相对路径 | 无 D: 前缀（已用相对路径）|
| hydro | 7 处 D: 路径 | 4 处写入 + 2 处只读 + 1 处 deny |

> **关键**：main/contract/purchase/hydro 使用绝对路径（D:），而 bid/system-analyst/analysis 使用相对路径（已适配新盘）。

### 4.2 采购域命名不一致

| 旧盘路径 | 计划书中目标路径 | 冲突 |
|---------|----------------|------|
| `agents/purchase/` | `agents/procurement/` | ✅ 需重命名目录 |
| `_approved/业务知识库/02_采购管理/` | `_staging/业务知识库/procurement/` | ✅ 需重命名目录 |
| `rule_hash_registry.yaml` 中 `purchase` 键 | `procurement` | ✅ 需重命名键 |

### 4.3 规则哈希注册表状态

`rule_hash_registry.yaml` 中 **所有域均为 `pending_first_scan`**，说明：

| 字段 | 值 |
|------|-----|
| `contract.hash` | `"pending_first_scan"` |
| `purchase.hash` | `"pending_first_scan"` |
| `bid.hash` | `"pending_first_scan"` |
| `analysis.hash` | `"pending_first_scan"` |

迁移后需**首次运行哈希计算**，更新为实际哈希值。

### 4.4 共享中枢路径

旧盘共享中枢路径：`D:/5AI-Workspace/03_共享中枢/`

映射到新盘：`C:/WinClaw_Vault/03_共享中枢/`

| 文件 | 大小 | 说明 |
|------|------|------|
| `00_系统状态/audit.log` | — | 审计日志（核心）|
| `00_系统状态/active-tasks.md` | — | 活跃任务 |
| `00_系统状态/heal_log.json` | — | 自愈日志 |
| `00_系统状态/knowledge_heatmap.json` | — | 知识热力图 |
| `00_系统状态/value_metrics.jsonl` | — | 价值指标 |
| `00_系统状态/heritability_score.md` | — | 可继承性评分 |
| `03_运行日志/knowledge_health.log` | — | 知识健康日志 |
| `03_运行日志/analyst_weekly.log` | — | 分析周日志 |
| `审计备份/` (6 个日志) | — | 审计日志备份 |

> **注意**：`.gitignore` 中 `03_共享中枢/heal_log.json` 和 `03_共享中枢/knowledge_heatmap_history.json` 被忽略，但 `knowledge_heatmap.json` 未被忽略。

---

## 5. 治理层模板清单

| 文件 | 大小 | 说明 |
|------|------|------|
| `00_大脑_Obsidian/_governance/Templates/Tpl_ADR.md` | 1,002 B | ADR 模板 |
| `00_大脑_Obsidian/_governance/Templates/Tpl_Case.md` | 550 B | 案例模板 |
| `00_大脑_Obsidian/_governance/Templates/Tpl_Conflict_Report.md` | 1,153 B | 冲突报告模板 |
| `00_大脑_Obsidian/_governance/Templates/Tpl_Entity.md` | 665 B | 实体模板 |
| `00_大脑_Obsidian/_governance/Templates/Tpl_Redirect.md` | 817 B | 重定向模板 |
| `00_大脑_Obsidian/_governance/Templates/Tpl_Rule.md` | 570 B | 规则模板 |
| `00_大脑_Obsidian/_governance/Templates/Tpl_Tombstone.md` | 1,073 B | 墓碑模板 |

> 7 个模板与 Git HEAD 的 `f7d3324` 提交一致。

---

## 6. 迁移操作清单

| 序号 | 操作 | 优先级 | 说明 |
|------|------|--------|------|
| T1 | 重命名目录 `purchase` → `procurement` | 🔴 P0 | 76 个文件全部需处理 |
| T2 | 批量替换 `D:/5AI-Workspace/` → `C:/WinClaw_Vault/` | 🔴 P0 | 仅 main/contract/purchase/hydro 的 4 个 territory.yaml |
| T3 | 重命名 `purchase` → `procurement` 在 rule_hash_registry.yaml 中 | 🔴 P0 | 1 个键 |
| T4 | 确认 `agent.lifecycle.yaml` 和 `CAPABILITY_*.md` 等极小文件是否为草稿 | 🟡 P1 | bid/system-analyst/analysis/hydro 中多个文件 < 500B |
| T5 | 确认 `CONSTITUTION_BINDING.md` 仅 2 个 Agent 拥有是否为有意设计 | 🟡 P1 | main + contract 独有 |
| T6 | 确认 `ADR_main.md` 仅 main 拥有是否合理 | 🟢 P2 | system-analyst 通常负责 ADR |
| T7 | 迁移 `rule_hash_registry.yaml` 并在上线后执行首次扫描 | 🟡 P1 | 4 个域需更新为实际哈希 |
| T8 | 迁移 `market_data_sources.yaml` 并确认数据源 URL 是否仍有效 | 🟡 P1 | 采购域特有 |
| T9 | 迁移 `cross_validation_thresholds.yaml` | 🟢 P2 | 经营分析域特有 |
| T10 | 迁移 `ATOMIC_RULES.yaml.md`（YAML 嵌入 Markdown 的混合格式）| 🟡 P1 | 合同域特有 |

---

> 本报告由只读扫描生成，所有数据均为事实陈述。
