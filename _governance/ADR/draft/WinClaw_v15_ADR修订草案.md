---
doc_id: ADR-DRAFT-001
type: adr-draft
title: 白皮书v1.7修订候选清单（ADR草案）
domain: governance
status: draft
created: 2026-08-04
trust_level: L2
---
# WinClaw 白皮书 v1.7 修订候选清单（ADR 草案）

> 本文档由 `WinClaw_v15_Final.ps1` 自动生成的「白皮书修订候选清单」整理而成，
> 供 ADR 评审会议讨论，通过后纳入白皮书 v1.7 正式版。

---

## ADR-032：链接编号连续性校验机制

- **状态**：Draft
- **背景**：v1.6 验收发现 ADR 编号存在 11 个缺失号（非连续），
  当前仅以 WARN 处理，未形成强制约束。
- **决策**：将「ADR 编号连续性」从 Z.6 WARN 升级为 Z.6 FAIL（一票否决项），
  并新增 `tools/adr_continuity_check.py` 自动检测脚本。
- **后果**：
  - 所有新增 ADR 必须通过编号连续性校验方可合并；
  - 缺失编号须显式标记为「废弃」并写入 `adr_tombstone.json`，
    禁止静默跳过。
- **关联检查项**：Z.6 / VIII.3
- **优先级**：P0

---

## ADR-033：权限最小化策略标准化

- **状态**：Draft
- **背景**：v1.6 验收中「权限最小化」检查项（V 支柱）因缺乏统一策略文档，
  全部落入 WARN，无法判定实际风险。
- **决策**：创建 `_governance/standards/PRINCIPLE_OF_LEAST_PRIVILEGE.md`，
  定义：
  1. Agent 进程以最小权限账户运行；
  2. `openclaw.json` 中 `allowedPaths` 为每个 Agent 独立配置；
  3. 每季度执行一次权限审计并生成报告。
- **后果**：权限策略从「隐式约定」升级为「显式可审计资产」。
- **关联检查项**：V.1 / V.8 / V.9
- **优先级**：P0

---

## ADR-034：备份与灾难恢复演练频率

- **状态**：Draft
- **背景**：v1.6 验收中「备份恢复测试」与「灾备切换演练」均为 INFO/WARN，
  实际演练频率不明，存在「脚本存在但从未运行」的风险。
- **决策**：
  1. 将 `tools/par2_check.py` 的运行纳入每日 HEARTBEAT 调度；
  2. 每季度首周一 03:00 自动执行 `disaster_recovery_test.py`；
  3. 演练结果写入 `_metrics/reports/dr_test_YYYYMMDD.md`，
    作为 IX 支柱的验收证据。
- **后果**：灾难恢复从「存在脚本」升级为「可证明已演练」。
- **关联检查项**：VII.6 / IV.2
- **优先级**：P1

---

## ADR-035：变更审批流程标准化

- **状态**：Draft
- **背景**：v1.6 验收中 IV.5（占位文件豁免）和 IV.4（Git 提交规范）
  暴露出「变更可追溯但审批节点缺失」的问题。
- **决策**：引入两段式审批：
  1. **业务变更**（_approved/ 下文件）：须经人类 Reviewer 在 PR 中 Approve；
  2. **治理变更**（_governance/ 下文件）：须经 ADR 评审会议记录
    （`ADR-###-meeting_notes.md`）。
- **后果**：所有变更具备「谁批准的、为什么批准」的可追溯链。
- **关联检查项**：IV.4 / IV.5 / VI.2
- **优先级**：P1

---

## ADR-036：五条红线硬编码规范

- **状态**：Draft
- **背景**：v1.6 验收 V.1 检查发现「五条红线」仅以注释形式散落在脚本中，
  未以不可变常量集中管理。
- **决策**：
  1. 在 `tools/safety_check.py` 中定义 `IMMUTABLE_RED_LINES` 常量元组；
  2. 常量内容同步写入 `_governance/RED_LINES.md` 作为人类可读版本；
  3. 任何对常量的修改须走 ADR 流程（即修改红线本身需要红线审批）。
- **后果**：红线从「可随意改代码」升级为「宪法级不可变常量」。
- **关联检查项**：V.1 / V.2
- **优先级**：P0

---

## ADR-037：验收脚本自身治理

- **状态**：Draft
- **背景**：v1.5 脚本经历了 v1.4.1（臆造工具）、v1.5（逻辑错误）、
  v1.5-Final（最终修复）三次迭代，暴露出「验收脚本本身缺乏验收」的悖论。
- **决策**：
  1. `WinClaw_v15_Final.ps1` 纳入 `_governance/` 版本管理；
  2. 每次修改须伴随 `tests/acceptance_test.ps1` 的回归测试；
  3. 脚本版本号与白皮书版本号绑定（白皮书 v1.7 须对应脚本 v1.6+）。
- **后果**：验收脚本从「工具」升级为「受治理资产」。
- **关联检查项**：IX.1 / IX.2
- **优先级**：P2

---

## 附录：与 v1.6 验收 FAIL/WARN 项的映射

| 验收项 | 状态 | 对应 ADR | 修复方向 |
|---------|:----:|---------|---------|
| Z.1 .gitignore | FAIL | — | 删除 `_approved/` 排除规则 |
| Z.2 agents/ 忽略 | FAIL | ADR-031 | 补 `.gitignore` 规则 |
| Z.3 六步法置顶 | FAIL | ADR-021 | 更新 SOUL.md 前 500 字符 |
| Z.4 文件夹链接 | FAIL | ADR-024 | 迁移 2 个文件夹链接 |
| Z.5 Historical | WARN | ADR-032 | 确认归档目录可访问 |
| Z.6 ADR 连续性 | WARN | **ADR-032** | 标记废弃或补文档 |
| III.4 文件夹链接清零 | FAIL | ADR-024 | 同 Z.4 |
| V.1 五条红线 | FAIL | **ADR-036** | 硬编码常量 |
| V.8 围栏双锁 | FAIL | ADR-033 | 配置 allowed/denied |
| IV.3 pre-commit | FAIL | ADR-035 | 部署钩子 |
| IV.7 五件套 | FAIL | — | 补全缺失文件 |
| VII.1 自愈脚本 | WARN | ADR-022 | 补全 5 个脚本 |
| 29 个 WARN 项 | WARN | 多项 | 按优先级分批处理 |

> **总计**：5 条新 ADR（P0×3 + P1×2），覆盖所有 FAIL 项的根因。
> 通过后白皮书版本号升级为 **v1.7**，验收脚本同步升级为 **v1.6**。
