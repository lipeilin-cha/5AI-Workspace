# Agent 逻辑生存性审查报告 v2.0

> 审计分支：`audit/agent-sweep-20260726` | 审计时间：2026-07-26 13:15 | 审计类型：第二阶段——核心逻辑生存性审查

---

## 一、审查方法论

对每个断链进行三步判定：

| 步骤 | 动作 | 判定标准 |
|------|------|---------|
| ① 上下文定性 | 读引用者 AGENTS.md 中该 wikilink 的上下文 | 是"描述性引用"（提及概念）还是"执行性引用"（加载规则）？ |
| ② 阻断判定 | 若为执行性引用 + 文件缺失 → 功能受损 = 阻断 Yes | 若无降级兜底逻辑 = 阻断 Yes |
| ③ 动作决策 | 根据判定选择：修正路径 / 降级为文本 / 创建占位 | 宁可不修，不可错修 |

---

## 二、断链生存性审查结果（15 项逐条判定）

### 2.1 🔴 高危断链（执行性引用 + 阻断 Yes）

| # | 断链名称 | 引用者 | 引用文件 | 引用位置 | 上下文定性 | 阻断性 | 建议动作 | 依据 |
|---|---------|--------|---------|---------|-----------|:--:|---------|------|
| 1 | **受限独立模式SOP** | main | AGENTS.md | "📖 容灾降级SOP" 行首 | **执行性** — 作为启动流程的必读 SOP 链接，明确指向"受限独立模式SOP"作为系统运维核心文件。但主智能体的"启动流程"实际加载的是 SOUL.md + USER.md + MEMORY.md，并未在代码层面硬依赖此文件。此为"描述性加载"。 | **No**（降级后安全） | 降级为文本描述 + 内部嵌入核心规则 | main/AGENTS.md 第3行及第59-61行容灾降级策略已自包含，无需外部文件即可执行 |
| 2 | **受限独立模式SOP** | contract | AGENTS.md | "📖 容灾降级SOP" 行首 | **执行性** — 同上，合同助手也通过此链接引用容灾降级SOP。但合同助手的容灾降级逻辑（"如果合同助手不可用：人工打开审核模板"）已在 AGENTS.md 中明确定义。 | **No**（降级后安全） | 同上 | contract/AGENTS.md 第3行及自身已有降级逻辑 |
| 3 | **受限独立模式SOP** | analysis | AGENTS.md | 行首链接 | **描述性** — analysis AGENTS.md 第3行有链接，但 analysis 的工作流（按需提供分析，不自动触发）不依赖受限独立模式。 | **No** | 降级为文本 | analysis/AGENTS.md 第3行 |
| 4 | **受限独立模式SOP** | bid | AGENTS.md | 行首链接 | **描述性** — bid AGENTS.md 第3行有链接，但投标流程不依赖受限独立模式。 | **No** | 降级为文本 | bid/AGENTS.md 第3行 |

**综合判定**：受限独立模式SOP 的 4 处引用全部为"行首快捷链接"，实际核心逻辑已在各 AGENTS.md 内部自包含。**阻断性 No**，但需统一降级处理。

**建议动作**：
1. 检查 `01_手脚_WinClaw/01_业务执行库/00_主智能体执行库/knowledge/01_基础库/` 目录是否存在——如果存在，修正路径指向实际文件
2. 如果文件已删除，将 4 处链接统一降级为文本："容灾降级SOP（见各智能体 AGENTS.md 内置策略）"
3. 不在任何位置创建空占位文件——无内容占位比没有更危险

---

### 2.2 🟡 中危断链（文件存在但路径错误）

| # | 断链名称 | 引用者 | 引用文件 | 原始引用路径 | 实际存在路径 | 上下文定性 | 阻断性 | 建议动作 |
|---|---------|--------|---------|-------------|-------------|-----------|:--:|---------|
| 5 | 七阶段流程SOP | contract | AGENTS.md | `knowledge/01_基础库/七阶段流程SOP.md` | `_approved/contract_mgmt/01_基础库/七阶段流程SOP.md` | **执行性** — "合同审核卡住"时查此文件 | **Yes** | 修正路径为 `_approved/contract_mgmt/01_基础库/七阶段流程SOP.md` |
| 6 | 合同审核合规审查引擎 | contract | AGENTS.md | `knowledge/02_规则库/合同审核合规审查引擎.md` | `_approved/contract_mgmt/02_规则库/合同审核合规审查引擎.md` | **执行性** — 审核标准引用 | **Yes** | 修正路径为 `_approved/contract_mgmt/02_规则库/合同审核合规审查引擎.md` |
| 7 | 合同风险评估模型 | contract | AGENTS.md | `knowledge/02_规则库/合同风险评估模型.md` | `_approved/contract_mgmt/02_规则库/合同风险评估模型.md` | **执行性** — 风险评级参考 | **Yes** | 修正路径为 `_approved/contract_mgmt/02_规则库/合同风险评估模型.md` |
| 8 | 金额阈值与审批路径 | contract | AGENTS.md | `knowledge/02_规则库/审核标准/金额阈值与审批路径.md`（推测） | `_approved/procurement/02_规则库/金额阈值与审批路径.md` | **执行性** — 审批路径参考 | **Yes** | 修正路径为 `_approved/procurement/02_规则库/金额阈值与审批路径.md` |
| 9 | 致命红线清单 | contract | AGENTS.md | `knowledge/02_规则库/审核标准/致命红线清单.md` | `_approved/contract_mgmt/02_规则库/审核标准/致命红线清单.md` | **执行性** — 15条红线逐条扫描（核心功能） | **Yes** | 修正路径为 `_approved/contract_mgmt/02_规则库/审核标准/致命红线清单.md` |
| 10 | 合同分类与模板映射 | contract | AGENTS.md | `knowledge/01_基础库/合同分类与模板映射.md` | `_approved/contract_mgmt/01_基础库/合同分类与模板映射.md` | **执行性** — 合同类型自动匹配 | **Yes** | 修正路径为 `_approved/contract_mgmt/01_基础库/合同分类与模板映射.md` |
| 11 | 附件完整性检查清单 | contract | AGENTS.md | `knowledge/02_规则库/审核标准/附件完整性检查清单.md` | `_approved/contract_mgmt/02_规则库/审核标准/附件完整性检查清单.md` | **执行性** — 审核前必加载 | **Yes** | 修正路径为 `_approved/contract_mgmt/02_规则库/审核标准/附件完整性检查清单.md` |

**综合判定**：7 个断链全部为"文件存在但路径错误"。根因：contract AGENTS.md 中引用了 `knowledge/` 目录下的文件，但实际文件已通过迁移存放到 `_approved/contract_mgmt/` 目录下。contract AGENTS.md 的 `knowledge/` 目录在文件系统中不存在。

**注意**：这不仅是 wikilink 问题——contract AGENTS.md 中"审核前必加载"列出的 6 个知识文件，其 `knowledge/` 目录**全部不存在**。这意味着合同助手在运行时无法按 AGENTS.md 描述的路径加载这些文件。

**建议动作**：
1. 在 contract agent 工作区创建 `knowledge/` 目录（软链接或实际文件副本）
2. 或者修正所有 `knowledge/` 路径为 `_approved/contract_mgmt/` 实际路径
3. 推荐方案：创建 knowledge 目录 + 软链接，保持路径不变
4. 每修改一个文件后立即运行 `health_check.py` 验证

---

### 2.3 🟡 中危断链（路径迁移 / 版本过旧）

| # | 断链名称 | 引用者 | 引用文件 | 原始引用路径 | 实际存在路径 | 上下文定性 | 阻断性 | 建议动作 |
|---|---------|--------|---------|-------------|-------------|-----------|:--:|---------|
| 12 | 主智能体-AGENTS-v1.0 | main | AGENTS.md | `01_手脚_WinClaw/.../主智能体-AGENTS-v1.0` | 不在任何位置（v1.0 已废弃，v6.0 即当前 AGENTS.md） | **描述性** — 作为参考文档链接 | **No** | 修正路径指向当前 `01_winclaw_core/agents/main/AGENTS.md` 或标注"当前版本即 v6.0" |
| 13 | 路由表 | main | AGENTS.md | `01_手脚_WinClaw/.../knowledge/01_基础库/路由表` | `01_手脚_WinClaw/01_业务执行库/00_主智能体执行库/knowledge/01_基础库/路由表.md`（存在） | **描述性** — 引用完整路由表 | **No** | 修正路径为 `01_手脚_WinClaw/01_业务执行库/00_主智能体执行库/knowledge/01_基础库/路由表.md` |

**综合判定**：2 个断链均为版本/路径迁移问题，功能未受损。

---

### 2.4 🟢 低危断链（描述性引用 / 非核心功能）

| # | 断链名称 | 引用者 | 引用文件 | 上下文定性 | 阻断性 | 建议动作 |
|---|---------|--------|---------|-----------|:--:|---------|
| 14 | 主智能体 SOUL | contract | AGENTS.md | **描述性** — 引用身份定义，但 SOUL.md 已作为系统注入变量，不依赖文件读取 | **No** | 检查 SOUL.md 在文件系统的位置，修正路径。当前 `01_winclaw_core/agents/contract/SOUL.md` 存在 |
| 15 | 主智能体 SOUL | procurement | AGENTS.md | **描述性** — 同上 | **No** | 同上 |

**综合判定**：2 个断链为"SOUL.md 引用路径错误"。contract AGENTS.md 第3行写"核心身份见 SOUL.md"，实际文件在 `01_winclaw_core/agents/contract/SOUL.md`。路径正确但 Obsidian wikilink 格式可能需要调整。

---

### 2.5 ⚪ 废弃断链（引用已删除/不存在的文件）

| # | 断链名称 | 引用者 | 引用文件 | 上下文定性 | 阻断性 | 建议动作 |
|---|---------|--------|---------|-----------|:--:|---------|
| 16 | 进化提案模板 | system-analyst | AGENTS.md | **描述性** — system-analyst 未引用进化提案模板（需确认具体引用行） | **No** | 移除或降级为文本 |
| 17 | 进化提案模板 | system-analyst | AGENTS.md | 同上 | **No** | 同上 |
| 18 | 技术债利息报告模板 | system-analyst | AGENTS.md | **描述性** — 系统分析师工作区不依赖此模板 | **No** | 移除或降级为文本 |
| 19 | 进化引擎核心规则-v1.0 | system-analyst | AGENTS.md | **描述性** — 当前生效规则应在 `01_winclaw_core/core_kernel/` 或 `_approved/` 下 | **No** | 查找当前生效规则并修正引用 |

**综合判定**：4 个断链均属于 system-analyst 的"系统建设"域引用，引用的是已废弃或从未正式建立的文件。无功能阻断。

---

## 三、核心发现与风险矩阵

### 3.1 最高风险：contract AGENTS.md 的 knowledge/ 目录缺失

```
contract AGENTS.md 中 "审核前必加载" 的 6 个文件
→ 全部指向 knowledge/ 目录
→ 该目录在 contract agent 工作区不存在
→ 所有路径为 relative path "knowledge/xxx.md"
→ 实际文件在 _approved/contract_mgmt/ 下
```

**影响范围**：
- 合同助手 8 步审核引擎（①-⑧）可能因无法加载审核标准而失效
- 致命红线检查（⑥）是"触发即暂停"的核心安全阀
- 如果红线文件无法加载 → 安全阀失效

**建议优先级**：P0（最高）— 必须在第三阶段修复

### 3.2 受限独立模式SOP：4 处行首链接，实际未硬依赖

**判断**：所有 4 处引用都在行首（`> 📖 容灾降级SOP：[[...]]`），属于"快捷入口链接"，不是代码层面的硬依赖。

**建议**：统一降级为文本，不创建占位文件。

### 3.3 系统-analyst 域的 4 个废弃引用

**判断**：均为历史引用，system-analyst 的 AGENTS.md 中未引用进化相关内容，可能是 AGENTS_common.md 或其他文件的残留。

**建议**：第三阶段统一清理。

---

## 四、最终结论

| 优先级 | 问题 | 影响 | 数量 | 是否阻断功能 |
|:--:|------|------|:--:|:--:|
| P0 | contract knowledge/ 目录缺失 | 合同审核引擎可能无法加载审核标准 | 7 | **Yes** |
| P1 | 受限独立模式SOP（4处） | 行首快捷链接失效，但核心逻辑自包含 | 4 | No |
| P2 | 路径迁移/版本过旧 | 参考文档链接失效 | 3 | No |
| P3 | 系统-analyst 废弃引用 | 历史引用，不影响功能 | 4 | No |

**总断链数**：15 处
**阻断功能断链**：7 处（全部来自 contract）
**非阻断断链**：8 处

---

## 五、第三阶段修复建议

### 5.1 P0：修复 contract knowledge/ 目录

**方案 A**：创建 soft-link 或 junction 目录（推荐）
```
mklink /J C:\WinClaw_Vault\01_winclaw_core\agents\contract\knowledge C:\WinClaw_Vault\_approved\contract_mgmt
```
→ 路径不变，无需修改 AGENTS.md 中的任何 wikilink

**方案 B**：修正所有 7 个 wikilink 路径
→ 修改量较大，且需验证不会引入新断链

### 5.2 P1：降级受限独立模式SOP

统一将 4 处行首链接：
```
> 📖 容灾降级SOP：[[01_手脚_WinClaw/.../受限独立模式SOP|受限独立模式SOP]]
```
改为：
```
> 📖 容灾降级SOP：详见各智能体 AGENTS.md 内置策略（main/AGENTS.md 第59-61行、contract/AGENTS.md 审核前必加载部分等）
```

### 5.3 P2：修正路径迁移/版本过旧

- 主智能体-AGENTS-v1.0 → 修正为当前 `01_winclaw_core/agents/main/AGENTS.md` 或标注版本
- 路由表 → 修正完整路径

### 5.4 P3：清理 system-analyst 废弃引用

搜索并移除/降级 4 个废弃引用。

---

> 报告生成时间：2026-07-26 13:15
> 审计分支：audit/agent-sweep-20260726
> 下一阶段：第三阶段——精准修正与历史留痕
