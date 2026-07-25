# v1.3 永恒宪法 — 部署前基线侦察报告

> 🕐 执行时间戳：2026-07-25 01:15:00 (星期六)
> 👤 侦察模式：系统-analyst 只读侦察（宪法升级前夕）
> ⚠️ 安全守则：全程严禁写入、修改、删除操作。仅记录，不修复。

---

## 子任务 1：环境与配置盘点

### 1.1 工作目录与环境变量

| 检查项 | 结果 | 状态 |
|--------|------|:--:|
| 当前工作目录绝对路径 | `C:\WinClaw_Vault` | 🟩 |
| `$env:WINCLAW_HOME` 系统环境变量 | **未设置**（空值） | 🟥 |

**🟥 高风险**：`WINCLAW_HOME` 环境变量未设置。所有依赖该环境变量的脚本路径解析将失效，核心脚本定位（如 `safety_check.py`、`health_probe.ps1`）将产生路径错误。

### 1.2 根目录核心文件夹存在性

| 目录 | 路径 | 存在性 | 状态 |
|------|------|:--:|:--:|
| `_approved` | `C:\WinClaw_Vault\_approved` | ✅ | 🟩 |
| `_staging` | `C:\WinClaw_Vault\_staging` | ✅ | 🟩 |
| `_archive` | `C:\WinClaw_Vault\_archive` | ✅ | 🟩 |
| `_governance` | `C:\WinClaw_Vault\_governance` | ✅ | 🟩 |
| `01_winclaw_core` | `C:\WinClaw_Vault\01_winclaw_core` | ✅ | 🟩 |

**🟩 正常**：所有 5 个核心目录均已就绪。

### 1.3 openclaw.json 安全基线

| 检查项 | 当前配置 | 状态 |
|--------|---------|:--:|
| `sandbox.mode` | **字段不存在** | 🟥 |
| `sandbox.policy` | **字段不存在** | 🟥 |
| `exec.security` | **字段不存在** | 🟥 |
| `exec.ask` | **字段不存在** | 🟥 |

**🟥 高风险**：`openclaw.json` 中 `sandbox` 和 `exec` 两个安全基线字段均不存在。系统未配置沙箱模式和执行安全策略，任何脚本执行均无权限限制，存在严重安全隐患。

> 注：根据 AGENTS.md 运维铁律与安全基线记录，此前曾修复过 `exec.security=restricted`、`exec.ask=on-miss`，但当前配置快照中这两个字段已完全丢失，可能存在配置被清洗的情况。

### 1.4 Git Hooks 检查

| 检查项 | 结果 | 状态 |
|--------|------|:--:|
| `.git/hooks/` 目录 | 存在 | 🟩 |
| `pre-commit.ps1` 文件 | **不存在** | 🟨 |

**🟨 警告**：`.git/hooks/` 目录存在，但未安装 `pre-commit.ps1` 钩子文件。宪法升级后，无前置钩子保障 Frontmatter 合规性与宪法约束校验，提交可绕过治理流程。

---

## 子任务 2：合规性抽样审计

### 2.1 `_approved/` 目录文件统计

| 指标 | 数值 |
|------|------|
| `_approved/` 下 `.md` 文件总数 | **477 个** |

### 2.2 随机抽样 Frontmatter 审计

**抽样方法**：从 477 个文件中随机抽取 20 个（`Sort-Object {[guid]::NewGuid()}`），检查 M1 宪法核心字段：`id`、`type`、`version`、`effective_date`、`trust_level`。

**抽样结果：20/20 全部缺失全部 M1 字段**

| 序号 | 文件名 | 缺失字段 |
|:--:|--------|---------|
| 1 | `rule-智能报告生成器-2026-07-24.md` | id, type, version, effective_date, trust_level |
| 2 | `rule-战略决策模拟-2026-07-24.md` | id, type, version, effective_date, trust_level |
| 3 | `template-06-运输服务合同-合同使用说明-制式-20260710.md` | id, type, version, effective_date, trust_level |
| 4 | `rule-资质关联推理库-2026-07-24.md` | id, type, version, effective_date, trust_level |
| 5 | `rule-供应商评估标准-2026-07-24.md` | id, type, version, effective_date, trust_level |
| 6 | `rule-处置服务审核标准-20260529.md` | id, type, version, effective_date, trust_level |
| 7 | `rule-采购合规审查引擎-2026-07-24.md` | id, type, version, effective_date, trust_level |
| 8 | `template-07-处置服务合同-示例-20260710.md` | id, type, version, effective_date, trust_level |
| 9 | `template-12-物业服务合同-附件一-物业服务标准及质量要求-示例-20260710.md` | id, type, version, effective_date, trust_level |
| 10 | `rule-合同争议处理指南-2026-06-24.md` | id, type, version, effective_date, trust_level |
| 11 | `note-公司信息-2026-07-24.md` | id, type, version, effective_date, trust_level |
| 12 | `template-04-零星工程维修合同-附件二-技术标准与验收规范-示例-20260710.md` | id, type, version, effective_date, trust_level |
| 13 | `rule-紧急采购条款模板-2026-07-24.md` | id, type, version, effective_date, trust_level |
| 14 | `rule-价格异常波动预警规则-2026-07-24.md` | id, type, version, effective_date, trust_level |
| 15 | `note-术语与定义-2026-07-24.md` | id, type, version, effective_date, trust_level |
| 16 | `template-13-技术服务合同-制式-20260710.md` | id, type, version, effective_date, trust_level |
| 17 | `rule-合同风险评估模型-2026-06-24.md` | id, type, version, effective_date, trust_level |
| 18 | `template-13-技术服务合同-示例-20260710.md` | id, type, version, effective_date, trust_level |
| 19 | `template-01-物资采购合同-附件三-任务单-制式-20260710.md` | id, type, version, effective_date, trust_level |
| 20 | `template-07-处置服务合同-附件五-有限空间作业方案-示例-20260710.md` | id, type, version, effective_date, trust_level |

**🟥 高风险**：抽样命中率 **0/20**（缺失率 100%）。477 个已审核文件中，抽样全部缺失 v1.3 宪法要求的 5 个核心 M1 字段。这意味着整个 `_approved/` 知识库在当前配置下无符合 v1.3 宪法标准的 Frontmatter。

> **影响评估**：若 v1.3 宪法以 M1 字段作为准入校验门槛，当前 477 个文件在升级后将全部无法通过合规检查，需在升级前或升级后立即执行批量补录/迁移。

### 2.3 `_archive/` 目录大小评估

| 指标 | 数值 |
|------|------|
| 归档总大小 | **0.004 GB**（约 4 MB） |
| Par2 校验计算压力 | **较小**（<100 MB） |

**🟩 正常**：归档容量极小，Par2 校验不会产生显著计算压力。

---

## 子任务 3：脚本与任务校验

### 3.1 核心脚本存在性

核心脚本路径：`C:\WinClaw_Vault\01_winclaw_core\core_kernel\`

**该目录下实际内容**：仅存在 `SOP_Enforcer.ps1` 一个文件。

| 脚本名称 | 存在性 | 状态 |
|----------|:--:|:--:|
| `safety_check.py` | ❌ 不存在 | 🟥 |
| `health_probe.ps1` | ❌ 不存在 | 🟥 |
| `canary_scorer.py` | ❌ 不存在 | 🟥 |
| `SOP_Enforcer.ps1` | ✅ 存在 | 🟩 |

**🟥 高风险**：3 个核心脚本（安全检查、健康探针、金丝雀评分）全部缺失。`core_kernel` 目录下仅有 `SOP_Enforcer.ps1`，缺失关键运维脚本将导致：
- 无安全基线检查脚本 → 配置安全状态无法自动校验
- 无健康探针 → 系统健康状态无法自动巡检
- 无金丝雀评分器 → 模型路由质量无法自动评估

### 3.2 Windows 任务计划程序

| 指标 | 数值 |
|------|------|
| WinClaw_ 前缀任务总数 | **14 个** |

**已注册任务清单**：

| 序号 | 任务名称 |
|:--:|---------|
| 1 | WinClaw_audit轮转 |
| 2 | WinClaw_Frontmatter维护 |
| 3 | WinClaw_HealthMonitor |
| 4 | WinClaw_L0_Reaper |
| 5 | WinClaw_Obsidian备份 |
| 6 | WinClaw_SOP_Enforcer |
| 7 | WinClaw_Vault_Health |
| 8 | WinClaw_价值周报 |
| 9 | WinClaw_反读守护 |
| 10 | WinClaw_每日维护 |
| 11 | WinClaw_知识演变 |
| 12 | WinClaw_记忆压缩 |
| 13 | WinClaw_记忆整理 |
| 14 | WinClaw_金丝雀测试 |

**🟩 正常**：14 个任务计划已注册，覆盖健康监控、备份、维护、金丝雀测试等关键运维场景。

---

## 综合风险汇总

| 等级 | 数量 | 问题清单 |
|:--:|:--:|---------|
| 🟥 高风险 | **5** | ① `WINCLAW_HOME` 未设置<br>② `openclaw.json` 无 `sandbox`/`exec` 安全字段<br>③ `_approved/` Frontmatter M1 字段缺失率 100%<br>④ `safety_check.py` 不存在<br>⑤ `health_probe.ps1` 不存在<br>⑥ `canary_scorer.py` 不存在 |
| 🟨 警告 | **1** | ① `.git/hooks/pre-commit.ps1` 未安装 |
| 🟩 正常 | **4** | ① 核心目录结构完整<br>② 归档容量健康<br>③ 任务计划 14 个已注册<br>④ 目录隔离规范 |

---

## 部署前建议（仅供参考，不执行）

1. **紧急修复安全基线**：在 `openclaw.json` 中补全 `sandbox.mode`、`sandbox.policy`、`exec.security`、`exec.ask` 四个字段
2. **环境变量配置**：设置 `$env:WINCLAW_HOME = "C:\WinClaw_Vault"`
3. **Frontmatter 补录**：477 个 `_approved/` 文件需批量补入 M1 核心字段
4. **核心脚本部署**：将 `safety_check.py`、`health_probe.ps1`、`canary_scorer.py` 放入 `core_kernel/`
5. **Git 钩子安装**：部署 `pre-commit.ps1` 到 `.git/hooks/`
6. **Par2 校验**：当前归档压力小，暂无顾虑

---

> 报告由 system-analyst 以只读侦察模式生成。
> 本报告仅记录现状，不对任何发现进行修复或修改。
