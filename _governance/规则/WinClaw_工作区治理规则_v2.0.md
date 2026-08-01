# WinClaw 工作区治理规则 v2.0

> 版本：v2.0 | 生效：2026-08-01 | 覆盖：`C:\WinClaw_Vault\` 全目录  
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
| `_governance/concepts/` | 概念定义（如 MOC、Frontmatter） | **仅人** |
| `_备份恢复/` | golden 配置备份 + 关键文件快照 | 系统自动 |

### C 层 · 生产层（只读）

| 目录 | 用途 | AI 权限 |
|:---|:---|:---|
| `_approved/whitepaper/` | 白皮书唯一真理源（卷零~卷七 + atomic/） | **只读** |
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
| 白皮书内容变更 | 仅更新 `_approved/whitepaper/` |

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

> 本规则 v2.0 自 2026-08-01 起生效，替代 `工作区文件存放规则_v1.1`、`00_知识库宪法.md`。  
> 与本规则冲突的存量文档以本规则为准。  
> `Constitution.md` 与 `宪法修正案：WinClaw治理美学三原则.md` 作为治理哲学纲领保留，操作冲突时以本规则为准。  
> 规则修订须经 ADR 记录，由老板（李培林）终审。
