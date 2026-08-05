---
doc_id: GOV-RULE-001
type: rule
title: 工作区治理规则 v2.15
domain: governance
status: approved
created: 2026-08-01
trust_level: L2
owner: 李培林
---
# WinClaw 工作区治理规则 v2.15

> 版本：v2.15 | 生效：2026-08-04 | 覆盖：`C:\WinClaw_Vault\` 全目录  
> 性质：工作区管理唯一真理源 — 本文件发布后，`工作区文件存放规则_v1.1`、`00_知识库宪法.md` 中与本文件冲突的条款以本文件为准  
> 关联：白皮书 v2.0 / 治理美学三原则 / Constitution.md  
> ADR：ADR-2026-033-workspace-rules-v2-unification

---

## 一、治理三原则（总纲）

| 原则 | 核心 | 一句话 |
|:---|:---|:---|
| **业务优先** | 每个文件必须有业务归属和调用场景 | 无法回答"谁在什么场景下需要查阅"的不入库 |
| **架构清晰** | 单一真理源、三层隔离、权限明确 | 不裸放、不重复、不混淆 |
| **拒绝冗余** | 断链零容忍、僵尸文件清除、用后即清 | 宁可少，不可乱 |

> 本规则是治理美学三原则在"文件存放+命名+权限+生命周期"维度的落地执行规范。

---

## 二、目录定义（7 层架构）

### A 层 · 系统自管（不参与治理）

| 目录/文件 | 用途 | 操作 |
|:---|:---|:---|
| `.openclaw/` `.obsidian/` `.git/` `.githooks/` `.learnings/` | 运行时元数据 | 🚫 勿动 |
| `winclaw-sys-fs/` | OpenClaw 系统文件系统 | 🚫 勿动 |
| `openclaw.json` `.env` `.gitignore` | 运行时配置 | 仅通过 `gateway config` |
| `logs/` | 运行时排错日志（Gateway 错误、启动日志） | 系统自动写，AI 只读 |

### B 层 · 治理层（仅人可改）

| 目录 | 用途 | 写入者 |
|:---|:---|:---|
| `_governance/` | ADR、规则、宪法、术语表、治理中枢 | **仅人** |
| `_governance/ADR/` | 架构决策记录（唯一） | **仅人** |
| `_governance/规则/` | 工作区存放规则、命名规范 | **仅人** |
| `_governance/技术债/` | 遗留问题清单（命名/路径/白皮书） | AI 可写 |
| `_governance/白皮书管理/` | 白皮书归档区（v1.5_已封版/ + v1.6_修订中/ + 管理规则 README） | v1.5 只读归档；v1.6 AI 可写 |
| `_governance/concepts/` | 概念定义（如 MOC、Frontmatter） | **仅人** |
| `_备份恢复/` | golden 配置备份 + 关键文件快照 | 系统自动 |

### C 层 · 生产层（只读）

| 目录 | 用途 | AI 权限 |
|:---|:---|:---|
| `_governance/01_在用/whitepaper/` | 白皮书唯一真理源（卷零~卷七 + atomic/） | **只读** |
| `_approved/contract_mgmt/` | 合同知识库 | **只读** |
| `_approved/procurement/` | 采购知识库 | **只读** |
| `_approved/bidding/` | 投标知识库（唯一，bid/ 空壳已删） | **只读** |
| `_approved/finance/` | 经营知识库 | **只读** |
| `_approved/设计思想溯源/` | 设计思想溯源 | **只读** |
| `wiki/` | 灵犀检索镜像层（从 _approved 同步） | 仅同步 |

### D 层 · 缓冲层（AI 可写，不持久化）

| 目录 | 用途 | 清理策略 |
|:---|:---|:---|
| `_staging/` | AI 草稿、临时方案 | **用后即清**：调试脚本归档，有效 draft 保留 |
| `_staging/dev_wip/` | WIP 沙箱（开发中唯一允许） | 任务完成后清理 |
| `raw_inbox/` | 待处理原始文件 | 处理后移走或删除 |
| `其他工作文件/` | 非四大业务线产出 | 长期保留 |
| `_temp/` | 一次性临时文件 | 每日清理 |

### E 层 · 状态与归档层

| 目录 | 用途 | AI 权限 |
|:---|:---|:---|
| `cross_index/` | 技术级状态（索引/hash/锁文件/配置快照） | 可写 |
| `03_共享中枢/00_系统状态/` | 业务级共享（active-tasks/key-decisions/audit） | 可写 |
| `_metrics/reports/` | 生成的报告/清单（30 天保留） | 可写 |
| `_metrics/daily/` `weekly/` `monthly/` | 巡检产出 | 可写 |
| `_metrics/logs/` | 度量审计日志（巡检/合规检查） | 可写 |
| `memory/` | 每日交互日志（30 天保留） | 可写 |
| `_archive/` | 历史归档（按 `动作_时间戳` 分桶） | **仅追加** |

### F 层 · 核心引擎层

| 目录 | 用途 | AI 权限 |
|:---|:---|:---|
| `01_winclaw_core/agents/` | 6 个核心 Agent（main/contract/procurement/bid/analysis/system-analyst） | **仅读**（配置文件除外） |
| `01_winclaw_core/config/` | Agent 配置清单 | **仅读** |
| `01_winclaw_core/core_kernel/` | 内核脚本（25 个：认知映射/冲突仲裁/健康检查等。历史遗留 27 个已归档至 `_archive/kernel_legacy_20260801/`） | **仅读** |

### G 层 · 工具与资源层

| 目录 | 用途 | AI 权限 |
|:---|:---|:---|
| `tools/` | 运维脚本（.py/.ps1）— 脚本唯一存放地 | 可写 |
| `extensions/` | 扩展配置 | 可写 |
| `_resources/` | 静态资源（图片/表格/模板/投标附件） | 只读 |
| `backup_auto_fix/` | 配置自动修复备份 | 只读 |

---

## 三、根目录豁免清单（21 项）

根目录除以下文件/目录外，不得存在任何其他裸放文件：

| 类别 | 项 | 数量 |
|:---|:---|:--:|
| **身份文件** | SOUL.md / AGENTS.md / IDENTITY.md / MEMORY.md / USER.md / TOOLS.md | 6 |
| **根说明** | README.md / CHANGELOG.md | 2 |
| **运行时配置** | openclaw.json / .env / .gitignore | 3 |
| **叙事文档** | HEARTBEAT.md / EVENTS.md / MOMENTS.md / PERSONAS.md / DREAMS.md | 5 |
| **系统自管** | .git/ .githooks/ .openclaw/ .obsidian/ .learnings/ winclaw-sys-fs/ | 6 |

> **验证**：`Get-ChildItem $env:WINCLAW_HOME -File | Where-Object { $_.Name -notin @(...) }` 应返回空。

---

## 四、四列权限矩阵（22 区）

| 目录 | AI 写入 | AI 删除 | AI 移动/重命名 | 人工操作 |
|:---|:---:|:---:|:---:|:---|
| `_approved/` | ❌ | ❌ | ❌ | ✅ 仅通过 PR |
| `_governance/`（技术债除外） | ❌ | ❌ | ❌ | ✅ 仅通过 ADR |
| `_governance/技术债/` | ✅ | ❌ | ❌ | ✅ |
| `_archive/` | ❌ | ❌ | ❌ | ✅ 仅追加 |
| `01_winclaw_core/agents/` | ❌ | ❌ | ❌ | ✅ 仅通过 ADR |
| `01_winclaw_core/config/` | ❌ | ❌ | ❌ | ✅ |
| `01_winclaw_core/core_kernel/` | ❌ | ❌ | ❌ | ✅ |
| `_resources/` | ❌ | ❌ | ❌ | ✅ |
| `backup_auto_fix/` | ❌ | ❌ | ❌ | ✅ |
| `tools/` | ✅ | ❌（需确认） | ❌ | ✅ |
| `wiki/` | ✅（仅同步） | ❌ | ❌ | ✅ |
| `logs/` | ✅（仅追加） | ❌ | ❌ | ❌ |
| `cross_index/` | ✅ | ✅ | ✅ | ✅ |
| `03_共享中枢/` | ✅ | ✅ | ✅ | ✅ |
| `_metrics/` | ✅（仅追加子目录） | ❌（保留 30 天） | ❌ | ✅ |
| `_备份恢复/` | ✅（自动备份） | ❌ | ❌ | ✅ |
| `_staging/` | ✅ | ✅（用后即清） | ✅ | ✅ |
| `raw_inbox/` | ✅ | ✅（处理后清除） | ❌ | ✅ |
| `_temp/` | ✅ | ✅ | ✅ | ✅ |
| `extensions/` | ✅ | ❌ | ❌ | ✅ |
| `其他工作文件/` | ✅ | ❌ | ❌ | ✅ |
| `memory/` | ✅ | ❌（30 天后归档） | ❌ | ❌ |

---

## 五、命名规范

### 5.1 目录命名

| 规则 | 示例 | 适用范围 |
|:---|:---|:---|
| 系统层目录英文/ASCII | `_approved/` `_staging/` `_governance/` `tools/` `wiki/` `cross_index/` | 全部系统目录 |
| 中文目录保留（存量） | `其他工作文件/` `设计思想溯源/` `_备份恢复/` `03_共享中枢/` | 存量保留，增量优先英文 |

### 5.2 文件命名

**文档类（.md）**：描述性命名，大小写依类型而定。

| 文件类型 | 命名格式 | 示例 |
|:---|:---|:---|
| 身份文件 | 全大写 + .md | `SOUL.md` `AGENTS.md` `IDENTITY.md` |
| Agent 配置 | agent.{domain}.yaml | `agent.identity.yaml` `agent.territory.yaml` |
| Agent 能力 | 全大写_{agent}.md | `CHARTER_main.md` `BUDGET_contract.md` |
| ADR | ADR-{序号}-{描述}.md | `ADR-2026-033-workspace-rules-v2.md` |
| 白皮书卷 | {序号}.{标题}.md | `3.WinClawAI_白皮书_v15_卷二_宪法_修正版.md` |
| 业务文件（四大域） | `{公司}_{主题}_{类型}.md` | `雄安北排_物资采购合同审核报告.md` |
| 报告/清单 | `{类型}_{版本}_{YYYYMMDD}.md` | `白皮书v1.5全量验证报告_FINAL_20260731.md` |
| 归档目录 | `{动作}_{时间戳}` | `staging_cleanup_20260801` |
| 技术债清单 | 中文描述 + `清单.md` | `命名规范遗留清单.md` |
| 临时文件 | 前缀 `tmp_` | `tmp_migration_20260801.md` |

**代码类（.py / .ps1）**：小写蛇形（snake_case）。

| 文件类型 | 命名格式 | 示例 |
|:---|:---|:---|
| 工具脚本 | 小写蛇形 + .py/.ps1 | `health_probe.py` `fix_correct.py` `final_verify.py` |
| 验收/验证脚本 | {前缀}_verify/check + 版本.ps1 | `WinClaw_知识库合规验收终验清单_v13.ps1` |

### 5.3 版本号规范

| 场景 | 格式 | 示例 |
|:---|:---|:---|
| 文件名中的版本 | `v{major}.{minor}` | `_v1.1` 不是 `_v11` |
| 语义化版本 | `v{major}.{minor}.{patch}` | `v2.0.1` |
| Git Tag | `v{major}.{minor}-{描述}` | `v2.0-workspace-restructured` |

---

## 六、文件归属判定（三步法）

**优先级从高到低**：

1. **按域分大类**（第一步）：
   - 四大业务（合同/采购/投标/经营）→ 对应 `_approved/{domain}/` 或 `wiki/{domain}/`
   - 系统配置/规范 → `_governance/`
   - 脚本/工具 → `tools/`
   - 报告/清单 → `_metrics/reports/`
   - Agent 配置 → `01_winclaw_core/agents/{name}/`

2. **按类型分子类**（第二步）：
   - 日志 → `logs/`（运行时）或 `_metrics/logs/`（审计）
   - 状态/索引/锁 → `cross_index/`（技术）或 `03_共享中枢/00_系统状态/`（业务）
   - 输入 → `raw_inbox/`
   - 已废弃 → `_archive/`（按 `动作_时间戳` 分桶）
   - 配置备份 → `_备份恢复/`
   - 非四大业务线产出 → `其他工作文件/`

3. **仍不明确 → 暂放 `_staging/` 询问用户，绝不裸放根目录**。

---

## 七、生命周期管理

### 7.1 文件流转

```
raw_inbox/ → _staging/（AI 处理）→ _approved/（审核通过）→ _archive/（被替代时）
                                   ↓
                              其他工作文件/（非四大业务线）
                                   ↓
                              _metrics/reports/（报告/清单）
```

### 7.2 清理策略

| 目录 | 策略 | 周期 |
|:---|:---|:---|
| `_staging/` | 用后即清（调试脚本归档，有效 draft 保留） | 每次任务结束 |
| `_temp/` | 每日清理 | 每日 |
| `logs/` | 30 天轮转 | 自动 |
| `_metrics/reports/` | 30 天保留 | 自动 |
| `memory/` | 30 天后归档 `memory/archive/` | 自动 |
| `raw_inbox/` | 处理后清除 | 每次处理完 |

### 7.3 归档规范

- 归档目录命名：`_archive/{动作}_{时间戳}/`（如 `staging_cleanup_20260801`）
- 归档 = 移动，**不是删除**
- 归档前备份关键文件到 `_备份恢复/`
- `_archive/` 为只追加模式，不修改、不删除已归档内容

---

## 八、禁止事项（六条红线）

| # | 禁止行为 | 后果 | 检测方式 |
|:--:|:---|:---|:---|
| 1 | **根目录裸放文件**（超出豁免清单 21 项） | 立即清理 | `full_selfcheck.py` Phase 0 |
| 2 | **AI 直写 `_approved/`** | 触发审计告警 | 权限矩阵验证 |
| 3 | **同一资产多份副本** | 合并 + 归档旧版 | 白皮书五合一 SOP |
| 4 | **删除代替归档** | 不可恢复 | 操作审计 |
| 5 | **运动式批量修改** | 破坏一致性 | Pre-commit 钩子 |
| 6 | **跳过 Pre-commit 检查直接提交** | 元数据污染 | `.githooks/pre-commit` |

---

## 九、验收与合规

### 9.1 自动化检查

| 脚本 | 覆盖 | 频率 |
|:---|:---|:---|
| `tools/full_selfcheck.py` | 182 项全量自检（8 Phase） | 每次重构后 |
| `tools/final_verify.py` | v1.5 白皮书 413 条验收 | 版本封版前 |
| `tools/full_audit.py` | 4 项核心审计 | 每次配置变更后 |
| `tools/knowledge_health_check.py` | 知识库健康度 | 每周 |
| `tools/link_validator_v2.py` | 全库链接有效性 | 每周 |

### 9.2 人工复核

| 触发条件 | 动作 |
|:---|:---|
| 新增工具脚本 | 确认放入 `tools/` 而非根目录 |
| 生成报告/清单 | 确认放入 `_metrics/reports/` 而非裸放 |
| 清理 _staging | 确认归档而非删除 |
| 修改 Agent 配置 | 确认经 ADR 记录 |
| 白皮书内容变更 | 仅更新 `_governance/01_在用/whitepaper/` |

---

## 十、快速参考卡

| 我想放... | 去哪里 |
|:---|:---|
| 新写的 Python 脚本 | `tools/` |
| 合同审核报告 | `其他工作文件/` 或 `_metrics/reports/` |
| 临时测试代码 | `_temp/`（每日清） |
| 未完成的方案 | `_staging/dev_wip/` |
| 待处理的 PDF/Word | `raw_inbox/` |
| 每日日志 | `memory/YYYY-MM-DD.md` |
| 配置备份 | `_备份恢复/` |
| 历史归档 | `_archive/{动作}_{时间戳}/` |
| 技术债记录 | `_governance/技术债/` |
| 不知道放哪 | `_staging/` → 问老板 |

---

> 本规则 v2.15 自 2026-08-04 起生效（v2.0 于 2026-08-01 生效，本次为实战修正升级），替代 `工作区文件存放规则_v1.1`、`00_知识库宪法.md`。  
> 与本规则冲突的存量文档以本规则为准。  
> `Constitution.md` 与 `宪法修正案：WinClaw治理美学三原则.md` 作为治理哲学纲领保留，操作冲突时以本规则为准。  
> 规则修订须经 ADR 记录，由老板（李培林）终审。


---

## 十一、v2.15 实战修正增补（2026-08-04）

> 依据：《WinClaw 知识库治理全流程 v2.1（最终完整版）》方法论 + 2026-08-04 实战修正
> 核心原则：**稳字当头** — 采纳 v2.1 方法论（健康度公式/五型分类/孤儿连接/豁免机制），
> 修正其与实战冲突的机械规定。本增补为最高优先，与前述条款冲突时以本增补为准。

### §11.1 终止物理归巢裁定（修正 v2.1 步骤 0）

**裁定**：维持现有 `_approved/contract_mgmt/` 和 `_approved/finance/` 命名。
**否决** v2.1 的强制重命名（contract_mgmt→contract、finance→operations）。

| 理由 | 说明 |
|:---|:---|
| 机器寻址已解决 | AGENTS.md 路由表已映射 contract_mgmt→合同助手、finance→经营分析助手 |
| 人类可读性 | contract_mgmt/finance 命名直观，符合业务直觉 |
| 风险规避 | 大规模物理移动 = 惊险一跃，收益（命名规范）远小于风险（断链/引用失效） |
| 存量自洽 | _approved/ 内部逻辑自洽，无功能缺陷 |

**执行**：consolidate_assets.py DOMAIN_MAPPING 中的 contract_mgmt→contract、finance→operations
映射**永久冻结**（不执行 --execute）。物理归巢仅保留：多副本去重、白皮书归拢（已完成）。

### §11.2 四级子目录规范确认（采纳 v2.1 §5.B.15）

`_approved/<domain>/` 下使用四级子目录：

| 目录名 | 用途 |
|:---|:---|
| `01_基础库/` | 领域知识、定义、术语 |
| `02_规则库/` | 制度、流程、审核标准 |
| `03_经验库/` | 案例、复盘、best practice |
| `04_模板/` | 可复用的模板文件 |

**确认**：现有 `_approved/contract_mgmt/01_基础库/`、`02_规则库/`、`03_经验库/`、`04_模板/`
已符合本规范，**无需改动**。禁止自行创建其他子目录名。

### §11.3 共享资产规则（采纳 v2.1 §7.2.5，注明现状）

- `_approved/shared/` 目录为**目标态**（v2.1 设想），当前**尚未建立**
- 现有跨域共享资产（术语统一表 GOV-TERM-001、工作区治理规则 GOV-RULE-001）暂存于 `_governance/`
- 任何域引用共享资产时使用 `[[doc_id]]`，禁止相对路径
- 未来建立 `_approved/shared/` 时，共享文件必须含 `scope: cross-domain` 标签
- **高频引用熔断**：单个共享文件入链 >50 条时触发拆分评估（采纳 §7.2.5.1）

### §11.4 白皮书双区管理修正案（特别裁定）

> ⚠️ **2026-08-05 已被 ADR-2026-041 取代**：老板批准白皮书治理层归位（系统建设知识三分法），正本已迁至 `_governance/01_在用/whitepaper/`。本节三区结构失效，以 ADR-2026-041 为准；规则修订版（v2.16）将按三分法重写本节。

**背景**：v2.1 要求"白皮书从业务层归入治理层"（`_approved/whitepaper/` → `_governance/whitepaper/`）。
2026-08-04 实战裁定**否决该机械迁移**。

**裁定**（三区结构）：

| 分区 | 路径 | 权限 | 生命周期 |
|:---|:---|:---|:---|
| 正本（唯一真理源） | `_approved/whitepaper/` | **只读** | 已封版，变更走验收流程 |
| v1.5 已封版 | `_governance/白皮书管理/v1.5_已封版/` | 只读归档 | 仅追溯 |
| v1.6 修订中 | `_governance/白皮书管理/v1.6_修订中/` | AI 可写 | 在建，封版后迁正本 |

**理由**：
1. `_approved/` 作为业务唯一真理源的根基不可动摇——白皮书是最高法理，移出业务层反而割裂
2. v2.1 未考虑：白皮书被治理中枢 MOC/验收指令/宪法大量引用，迁移成本（30+ 处引用）远超收益
3. 归档区已在 `_governance/白皮书管理/` 归拢（2026-08-04 完成），"内容分散"问题已解决

**引用规则**：MOC/文档链接一律指向 `_approved/whitepaper/` 正本 doc_id（如 [[WP-001]]）；
归档区不强制入链（health_scorer 豁免 `/白皮书管理/`）。

### §11.5 有意留白（#intentional-island）标记规范

- 治理过程产物/规范类文档（交付报告、概念定义、影子规范等）若长期无入链需求，
  在 frontmatter 标记 `tags: [intentional-island]`，视为**有意留白**，不计入孤儿
- 判定标准：非知识节点（过程记录/规范草案/系统配置），被引用方而非主动引用方
- 豁免区（agents/模板/根系统/归档/在建/verification）不强制标记，由扫描工具直接豁免

### §11.6 健康度口径确认（沿用 v2.1 步骤 2）

- 断链率 40% + 孤岛率 30% + 合规率 30% → 🟢≥85 / 🟡70-84 / 🔴<70
- 当前基线（2026-08-04）：断链 0/764、孤儿 0、健康分 89.23 🟢

---

> 本增补 v2.15 自 2026-08-04 起生效，与前述条款冲突时以本增补为准。
> 规则修订已记录 ADR 精神（实战修正，非推翻 v2.1 方法论）。
> 老板（李培林）2026-08-04 终审批准。
