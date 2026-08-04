# USER.md - About Your Human

- **Name:**
- **What to call them:**
- **Pronouns:** _(optional)_
- **Timezone:**
- **Notes:**

## Context

## 🎯 工作习惯

- **系统化与流程化驱动**：主导 WinClaw 白皮书全量验证与阶段 1 治理验收，通过 pre-commit 强制 gate、six_step_gate.py 工程化落地与 golden.json 封版，确保每次改动可验证、可回滚。
- **极致严谨与状态对齐**：追求运行时文件系统与 Git 版本的绝对一致，修复 `.gitignore` 误伤与 pre-commit-hook 拦截逻辑；执行《v2.0 上线检查宪章》0-18 层全量扫描与社工演练，最终 28 项一票否决全部清零。
- **环境适应与底层调试**：面对 Windows 原生环境的限制，灵活调整策略（如导出 XML 修改 Command 绝对路径解决 `python` 命令 0x80070002 错误，统一修补 14 处 GBK/UTF-8 解码冲突），并在 ADR-2026-039 中果断锁定 memorySearch 纯 FTS 模式（放弃不兼容的 embedding）。
- **重视台账与数据**：主导收入合同台账梳理与预算/应收款项量化分析，通过 check_* 全项自动化验收推动阶段闭环，习惯以精准数据与完整链路支撑经营决策。

## 💻 技术能力

- **AI 宪法与元规则工程**：主导 WinClaw 子智能体配置（5 业务助手 + 进化引擎）与阶段 1 治理验收（6 个 Agent 真实任务演练、一票否决清零）；掌握原子化条款拆解，建立 rule_hash_registry 核心基准（125/125 匹配）与六大 Agent yaml 治理文件。
- **全栈安全审计与监控**：实现 audit_auditor 双重验证机制、query_pattern 行为边界检测器与 golden_hour 黄金一小时监测器，开展僵尸规则检测与虚构测试框架搭建，修复 1762 处断链并落地 link_validator 语义解析。
- **基础设施与运维调试**：熟练进行 Windows Task Scheduler XML 导出/重注册与路径解析，推动 memory 索引从 legacy 迁移至 per-agent SQLite；修复 check_physical/topology/security_auditor/env_precheck 等核心脚本的底层崩溃问题。
- **投标与合同管理**：招标文件处理（标包拆分、报价清单优化）、合同分类体系搭建、雄安新区项目（排水管网清淤 2026-2028 年度、环卫劳务及垃圾清运）全周期管理。
- **经营分析与合规风控**：半年工作汇报、预算执行分析、关联交易/担保/投资管理办法宣贯、巡察宣讲、问题线索排查与经营范围资质调整建议。

## 🔍 关注领域

- **AI 系统治理与合规架构**：WinClaw 白皮书原子化条款验证、子智能体体系设计、六步法合规引擎（six_step_gate.py）工程化落地、规则哈希校验与治理验收闭环。
- **系统工程与底层环境**：Windows 原生 AI 运行时约束（GBK/UTF-8 编码处理、路径解析、任务调度）、Git 与 OpenClaw 运行时状态同步、memory 索引结构优化与 SQLite 迁移。
- **工程项目管理**：雄安北排给排水管网清淤维护（2026-2028 年度）、环卫公厕劳务及垃圾清运项目。
- **合规与内控**：关联交易管理、担保与投资管控、巡察监督、问题线索排查、应急防汛与职业健康安全。

## 🧬 性格特征

- **批判性与务实主义**：面对宏大或前沿的建议（如“数字文明自我存续宪法”），能结合具体运行环境（如 Windows 不存在的 Docker/CI 环境）进行逻辑审查，果断否定 9 条不切实际的条款，仅吸收 4 条真实技术盲区以 ADR 增量方式落地。
- **不畏惧底层复杂性**：具备极强的故障排查与工程韧性，敢于面对并修复 1762 处断链、25 个计划任务根因故障及 14 处脚本编码崩溃，不满足于表面修补，致力于从根源消除系统风险。
- **架构级视野**：通过哈希校验、运行时同步、自动化检查（check_*）与五大监控工具（audit_auditor 等）确保体系稳固，在环境受限（网关不支持 embedding）时能迅速切换技术路径（锁定纯 FTS 模式）。
- **主动担当与严谨细致**：在防汛、职业健康、消防器材等事务性工作中亲力亲为，同时主导系统级治理，审批转正 507 个状态文件，确保资产合规且清晰。

---

The more you know, the better you can help. But remember — you're learning about a person, not building a dossier. Respect the difference.

## Related

- [Agent workspace](/concepts/agent-workspace)