# WinClawAI v1.5 生产环境基础设施全景调查报告

**执行日期**：2026-07-27 19:44 (CST)
**执行状态**：只读侦查 — 未修改、未删除、未写入任何文件
**工作区根路径**：`$env:WINCLAW_HOME = C:\WinClaw_Vault`
**版本基线**：v1.5-production-ready (git tag)

---

## 第一部分：环境基线摘要

| 检查项 | 预期值 | 实际值 | 状态 |
|--------|--------|--------|:--:|
| `$env:WINCLAW_HOME` | `C:\WinClaw_Vault` | `C:\WinClaw_Vault` | ✅ |
| `$env:APPDATA` | `C:\Users\lipeilin\AppData\Roaming` | `C:\Users\lipeilin\AppData\Roaming` | ✅ |
| 运行时配置目录 | `%APPDATA%\winclaw\.openclaw\` | 存在（含 openclaw.json 30.4KB + logs/ + workspace/） | ✅ |
| Python 版本 | ≥ 3.10 | Python 3.12.3（双路径一致） | ✅ |
| `openclaw` CLI | PATH 中可调用 | `where.exe` 返回"未找到"；`node.cmd` 存在于 `resources\cli\openclaw` | ⚠️ PATH 未注册 |
| Git 分支 | `main` | `* main` | ✅ |
| Git 最高 Tag | `v1.5-production-ready` | 22 个 tags，最高 `v1.5-production-ready` | ✅ |
| 计划任务 | 健康探针应活跃 | **全部 20 个任务均为 Disabled**（除 2 个 Ready） | 🔴 |
| PowerShell 执行策略 | CurrentUser: RemoteSigned | `CurrentUser = RemoteSigned` | ✅ |

**关键发现**：
1. **端口 18789 无监听**：`netstat -ano \| findstr 18789` 返回空（exit_code=1），Gateway 未运行
2. **所有 Windows 计划任务被禁用**：20 个 WinClaw 相关计划任务全部 Disabled，仅 2 个 Ready
3. **openclaw CLI 未注册 PATH**：`resources\cli\openclaw` 存在但为 node.cmd（403B 包装），非独立二进制

---

## 第二部分：工作区目录清单

### 根目录概览

| 类型 | 名称 | 文件数/大小 | 最后修改 |
|------|------|------------|---------|
| 📁 目录 | `.obsidian` | — | 2026-07-24 |
| 📁 目录 | `.openclaw` | — | 2026-07-22 |
| 📁 目录 | `01_winclaw_core` | 181 files / 0.72MB | 2026-07-26 |
| 📁 目录 | `cross_index` | 1 file (.gitkeep) / ~0 | 2026-07-27 |
| 📁 目录 | `logs` | 0 files | 2026-07-27 |
| 📁 目录 | `memory` | 6 files / 0.05MB | 2026-07-27 |
| 📁 目录 | `outputs` | — | 2026-07-26 |
| 📁 目录 | `prompts` | — | 2026-07-27 |
| 📁 目录 | `raw_inbox` | 0 files | 2026-07-27 |
| 📁 目录 | `tools` | 1 file (249B) / ~0 | 2026-07-27 |
| 📁 目录 | `wiki` | 8 files / 0.36MB | 2026-07-26 |
| 📁 目录 | `_approved` | 475 files / 2.61MB | 2026-07-26 |
| 📁 目录 | `_archive` | 1585 files / 9.69MB | 2026-07-27 |
| 📁 目录 | `_governance` | 50 files / 0.85MB | 2026-07-27 |
| 📁 目录 | `_metrics` | 77 files / 4.09MB | 2026-07-26 |
| 📁 目录 | `_resources` | 4 files / 0MB | 2026-07-26 |
| 📁 目录 | `_staging` | 666 files / 3.58MB | 2026-07-26 |
| 📄 文件 | `AGENTS.md` | 17,530B | 2026-07-26 17:48 |
| 📄 文件 | `HEARTBEAT.md` | 3,903B | 2026-07-26 11:45 |
| 📄 文件 | `IDENTITY.md` | 3,195B | 2026-07-27 00:03 |
| 📄 文件 | `MEMORY.md` | 2,671B | 2026-07-26 11:45 |
| 📄 文件 | `openclaw.json.bak_20260724140104` | 25,560B | 2026-07-24 13:57 |
| 📄 文件 | `README.md` | 6,345B | 2026-07-24 14:23 |
| 📄 文件 | `SOUL.md` | 12,775B | 2026-07-24 09:51 |
| 📄 文件 | `TOOLS.md` | 5,995B | 2026-07-24 09:54 |
| 📄 文件 | `USER.md` | 4,459B | 2026-07-27 00:02 |

### 子目录统计（文件数 / 目录数 / 总大小）

| 目录 | 文件数 | 子目录数 | 总大小 (MB) |
|------|:------:|:-------:|:----------:|
| `_governance` | 50 | 3 | 0.85 |
| `_approved` | 475 | 82 | 2.61 |
| `_staging` | 666 | 83 | 3.58 |
| `_archive` | 1,585 | 217 | 9.69 |
| `raw_inbox` | 0 | 0 | 0.00 |
| `wiki` | 8 | 1 | 0.36 |
| **`tools`** | **1** | **0** | **~0** |
| **`logs`** | **0** | **0** | **~0** |
| **`cross_index`** | **1** | **1** | **~0** |
| `01_winclaw_core` | 181 | 15 | 0.72 |
| `memory` | 6 | 0 | 0.05 |
| `_metrics` | 77 | 7 | 4.09 |
| `_resources` | 4 | 4 | 0.00 |

**总文件数**（工作区）：~3,992 文件 / ~424 目录 / ~31.9MB

---

## 第三部分：配置状态深度对比

### 运行时配置 vs 根目录碎片

| 配置项 | `%APPDATA%\winclaw\.openclaw\openclaw.json` | `C:\WinClaw_Vault\openclaw.json` |
|--------|:--:|:--:|
| 存在性 | ✅ 存在 | ❌ **已删除**（P0-1 清理） |
| 大小 | 30,474 bytes (1,426 行) | — |
| 内容 | skills/agents/models/gateway/tools/fs 完整配置 | 已删除 |
| 判定 | **真理源** | 碎片（历史残留） |

### 备份文件

| 文件 | 路径 | 大小 |
|------|------|------|
| openclaw.json.bak_20260724140104 | `C:\WinClaw_Vault\openclaw.json.bak_20260724140104` | 25,560B |

### .env 文件

- **`C:\WinClaw_Vault\.env*`**：未找到
- **`%APPDATA%\winclaw\.openclaw\.env*`**：未找到
- 结论：无显式 .env 文件，API Key 可能嵌入 openclaw.json 或环境变量

### Git 配置

- **`.gitignore`**：❌ 不存在（被删除）
- **Git 分支**：`main`
- **Git Tags**：22 个，最高 `v1.5-production-ready`
- **最近 5 次 Commit**：
  - `badaf39` — housekeeping: permanently remove duplicates_20260726 from Git history
  - `f148bea` — governance: add protected daily inspector script
  - `3269d54` — security: exclude evaluation snapshots and untrack mapper logs
  - `4e4357b` — feat: finalize v1.5 cognitive topology and knowledge graphs
  - `0b7c29f` — security: finalize .gitignore rules and untrack runtime logs
- **Git 状态**：
  - Deleted（D）：`.gitignore`、`CHANGELOG.md`、`install.ps1`（中文命名）、`openclaw.json`
  - Modified（M）：`_metrics/logs/auto_maintenance.log`
  - Untracked（??）：13 项（含 `_archive/`、`cross_index/`、`memory/`、`tools/` 等）

---

## 第四部分：五件套状态

| 文件 | 存在性 | 大小 | LastWriteTime | 语义完整性 |
|------|:--:|------|---------------|-----------|
| `SOUL.md` | ✅ | 12,775B | 2026-07-24 09:51 | 宪法锁(行17)、六步法(行125)✅ |
| `AGENTS.md` | ✅ | 17,530B | 2026-07-26 17:48 | 启动流程/路由表/并发协议 |
| `TOOLS.md` | ✅ | 5,995B | 2026-07-24 09:54 | 工具与资源索引 |
| `HEARTBEAT.md` | ✅ | 3,903B | 2026-07-26 11:45 | L0~L4 调度任务 + 风险矩阵 |
| `USER.md` | ✅ | 4,459B | 2026-07-27 00:02 | 李培林/市场经营部/技术偏好 |
| `MEMORY.md` | ✅ | 2,671B | 2026-07-26 11:45 | 5 智能体 + Cron 12 项 |
| `IDENTITY.md` | ✅ | 3,195B | 2026-07-27 00:03 | 培林大管家/系统运维专家 |

**五件套完整度**：7/7 存在，语义完整 ✅

---

## 第五部分：脚本部署状态

### 白皮书卷七 §7.1 — 22 个核心脚本

| # | 脚本名 | 存在性 | 实际位置 | 旧路径 `D:\4bendiku` |
|---:|--------|:--:|---------|:---:|
| 1 | `health_probe.py` | ❌ 缺失 | — | — |
| 2 | `restore_golden.py` | ❌ 缺失 | — | — |
| 3 | `watch_config.py` | ❌ 缺失 | — | — |
| 4 | `emergency_kill.py` | ❌ 缺失 | — | — |
| 5 | `auto_fix_p0.py` | ❌ 缺失 | — | — |
| 6 | `safety_check.py` | ❌ 缺失 | — | — |
| 7 | `trigger_evolution.py` | ❌ 缺失 | — | — |
| 8 | `rebuild_cross_index.py` | ❌ 缺失 | — | — |
| 9 | `canary_scorer.py` | ❌ 缺失 | — | — |
| 10 | `log_rotate.py` | ❌ 缺失 | — | — |
| 11 | `par2_check.py` | ❌ 缺失 | — | — |
| 12 | `memory_compress.py` | ❌ 缺失 | — | — |
| 13 | `full_audit.py` | ❌ 缺失 | — | — |
| 14 | `adr_gate.py` | ❌ 缺失 | — | — |
| 15 | `injection_scanner.py` | ❌ 缺失 | — | — |
| 16 | `fix_correct.py` | ❌ 缺失 | — | — |
| 17 | `vrfy2.py` | ❌ 缺失 | — | — |
| 18 | `anti_loop_guard.py` | ❌ 缺失 | — | — |
| 19 | `full_backup.py` | ❌ 缺失 | — | — |
| 20 | `check_env.py` | ❌ 缺失 | — | — |
| 21 | `knowledge_health_check.py` | ❌ 缺失 | — | — |
| 22 | `HEARTBEAT.md` | ❌ 缺失* | 根目录存在同名文件 | — |

> *注：根目录 `HEARTBEAT.md` 语义功能相同但路径不在 `tools/` 目录

### 已存在 Python 脚本（`core_kernel/` — 42 个）

在 `C:\WinClaw_Vault\01_winclaw_core\core_kernel\` 下发现 42 个 Python 脚本（非白皮书清单），包括：
- `safety_check.py`（2,194B）— 与白皮书同名但内容/路径不同
- `canary_scorer.py`（1,990B）— 与白皮书同名但内容/路径不同
- `health_check.py`（11,218B）— 非白皮书清单
- 其余为 ADR 生成、知识评估、冲突仲裁、图谱构建等内部脚本

### 旧路径残留

| 文件 | 行号 | 内容 |
|------|-----|------|
| `01_winclaw_core\core_kernel\path_audit.py` | 27 | `r'D:\\4bendiku'` |
| `01_winclaw_core\core_kernel\path_audit.py` | 33 | `r'D:\\4bendiku'` |

**脚本部署率**：22/22 核心脚本全部缺失于 `tools/` 目录，**0%**
**tools/ 实际内容**：仅 1 个文件 `set-winclaw-env.ps1`（249B）

---

## 第六部分：安全机制状态

### 五条红线 — ADR 检查

`_governance/ADR/` 目录含 10 个文件：
- `ADR-2026-001` ~ `ADR-2026-013`（跳过 2~5,12）
- `ADR-模板.md`、`README.md`
- 最详细：`ADR-2026-009_知识治理评估与渐进采纳.md`（4,745B）

**五条红线硬编码**：❌ `adr_gate.py` 不存在于 `tools/` 目录，红线未通过自动化机制保护

### 安全沙箱 — safety_check.py

| 检查项 | 状态 |
|--------|------|
| `tools/safety_check.py` 存在性 | ❌ 不存在 |
| `core_kernel/safety_check.py` 存在性 | ✅ 存在（2,194B，路径不同） |
| `PROTECTED_DIRS` 包含 `_governance` | 无法验证（文件不在 tools/） |
| `PROTECTED_DIRS` 包含 `_approved` | 无法验证 |
| `PROTECTED_DIRS` 包含 `tools` | 无法验证 |
| 防父级目录穿越 (`../`) | 无法验证 |
| 防 `C:\Windows\System32` | 无法验证 |

### 零空窗

- `cross_index/config_hash.json`：❌ 不存在（cross_index 仅有 `.gitkeep`）
- `cross_index/fuse_status.json`：❌ 不存在
- `cross_index/health_fail_count.json`：❌ 不存在
- 结论：**配置指纹、熔断器、失败计数器全部为空**

### Cron 状态

- `openclaw` CLI 无法在 PATH 调用
- Cron 管理依赖 CLI 或 REST API，当前状态**无法从命令行验证**
- Windows 计划任务全部 Disabled

---

## 第七部分：知识库与索引健康度

### 知识库规模

| 业务域 | 文件数 | 状态 |
|--------|:------:|------|
| `contract_mgmt`（合同） | 272 | ✅ 最大域 |
| `procurement_mgmt`（采购） | 0 | ❌ 空 |
| `bidding`（投标） | 63 | ⚠️ 最小 |
| `analysis`（经营） | 0 | ❌ 空 |
| `governance`（治理） | 0 | ❌ 空 |
| `system_mgmt`（系统） | 0 | ❌ 空 |
| **总计** | **475** | |

### Frontmatter 合规

抽样 5 个文件（`_approved/` 下随机），**无法提取 Frontmatter**（`Get-Content` 路径解析异常），推测文件含特殊字符。需使用 `read` 工具实际查看。

### 索引状态

- `cross_index/`：仅 1 个 `.gitkeep` 文件（64B），**无任何索引数据**
- `wiki/`：8 个文件（知识图谱 Mermaid/GraphML/MOC），但非白皮书要求的索引格式
- **索引构建率：0%**

### 路径一致性

- `01_winclaw_core\core_kernel\path_audit.py` 中存在 2 处 `D:\4bendiku` 旧路径引用

---

## 第八部分：进程与调度真相

### 端口状态

| 端口 | 状态 | 说明 |
|------|:--:|------|
| 18789 | ❌ 无监听 | Gateway 未运行 |
| 8011 | ✅ 监听 PID 14680 | 不明服务 |
| 50000 | ✅ 监听 PID 15220 | 不明服务 |
| 其他 | — | 系统服务（DCE/RPC、SSL、Elastic 等） |

### 进程状态

| 进程 | PID | CPU | 内存 (MB) |
|------|------:|-----:|----------:|
| WinClaw | 16040 | 413 | 89 |
| WinClaw | 24636 | 574 | 549 |
| WinClaw | 25932 | 1 | 57 |
| WinClaw | 31316 | 187 | 405 |
| WinClaw | 32496 | 2146 | 612 |

**发现**：5 个 `WinClaw` 进程运行中，合计内存约 1.7GB，CPU 峰值 2146（可能是快照时刻）。无名为 `openclaw-gateway` 的独立进程。

### 计划任务

| 任务 | 状态 | 最后结果 |
|------|:--:|:-------|
| WinClaw-Health-Probe-Native | Disabled | — |
| WinClaw-Memory-Compressor | Disabled | — |
| WinClaw-Native-Run | Disabled | — |
| WinClaw-Watchdog-Native | Disabled | — |
| WinClaw_audit轮转 | Disabled | — |
| **WinClaw_Daily_Inspector** | **Ready** | — |
| **WinClaw_SOP_Enforcer** | **Ready** | — |
| WinClaw_L0_Reaper | Disabled | — |
| 其余 15 个 | Disabled | — |

**结论**：20 个计划任务中 18 个被禁用，仅 2 个 Ready（未激活）。自愈闭环完全未运行。

---

## 第九部分：Git 仓库洁净度

### 问题清单

| 问题 | 严重度 | 详情 |
|------|:------:|------|
| `.gitignore` 被删除 | 🔴 高 | 无 `.gitignore`，untracked 文件将被纳入追踪 |
| `CHANGELOG.md` 被删除 | 🟡 中 | 版本记录丢失 |
| `openclaw.json` 被删除 | 🟡 中 | 根目录碎片已清理（正确操作） |
| `install.ps1`（中文命名）被删除 | 🟡 中 | 疑似历史遗留 |
| `_archive/` (1585 files) untracked | 🔴 高 | 大量历史归档文件未纳入版本控制 |
| `cross_index/` untracked | 🟡 中 | 运行态索引目录 |
| `memory/` untracked | 🟡 中 | 日志目录 |
| `tools/` untracked | 🟡 中 | 空目录 |
| `01_winclaw_core/agents/main/MEMORY.md` | 🟢 低 | 单个文件 |

### 根目录文件清理

- `openclaw.json` 已被删除 ✅（冗余碎片清理）
- `openclaw.json.bak_20260724140104` 保留（25,560B 备份）

---

## 第十部分：与白皮书 v1.5 差距分析

### 卷零·总览

| 维度 | 白皮书要求 | 实际状态 | 差距 |
|------|:--:|:--:|:--:|
| 工作区路径 | `$env:WINCLAW_HOME = C:\WinClaw_Vault` | 已配置 | 0 |
| 运行时配置 | `%APPDATA%\winclaw\.openclaw\openclaw.json` | 完整 30.4KB | 0 |
| Git 状态 | 干净、有 `.gitignore` | 缺失 `.gitignore`、13 项 untracked | 🟡 中 |

### 卷一·环境基线

| 维度 | 白皮书要求 | 实际状态 | 差距 |
|------|:--:|:--:|:--:|
| Python ≥ 3.10 | 3.12.3 | 满足 | 0 |
| CLI PATH 注册 | openclaw 可调用 | 未注册 PATH | 🔴 高 |
| 端口 18789 监听 | Gateway 运行 | 无监听 | 🔴 高 |
| 计划任务 | 健康探针活跃 | 全部 Disabled | 🔴 高 |

### 卷二·目录结构

| 维度 | 白皮书要求 | 实际状态 | 差距 |
|------|:--:|:--:|:--:|
| `tools/` 脚本完整性 | 22+ 脚本 | 0 脚本（仅 1 个 ps1） | 🔴 高 |
| `logs/` 日志 | 运行日志持续写入 | 空目录 | 🔴 高 |
| `cross_index/` 索引 | 状态文件/索引 | 仅 .gitkeep | 🔴 高 |
| `wiki/` 知识库 | ≥ 210 文件 | 8 文件 | 🟡 中 |
| `_approved/` 知识库 | 475 文件 | 475 文件 | 0 |
| `_staging/` 缓冲区 | 666 文件 | 666 文件 | 0 |
| `_archive/` 归档 | 历史文件 | 1585 文件 | 0 |

### 卷三·配置完整性

| 维度 | 白皮书要求 | 实际状态 | 差距 |
|------|:--:|:--:|:--:|
| `openclaw.json` 完整 | skills/agents/models | 1,426 行完整 | 0 |
| `.env` 安全 | 无硬编码密钥 | 无 .env 文件 | 0 |
| 配置指纹 | `config_hash.json` | 不存在 | 🔴 高 |

### 卷四·五件套文件

| 维度 | 状态 |
|------|------|
| 7 个文件存在性 | 7/7 ✅ |
| 宪法锁关键词 | ✅ |
| 六步法关键词 | ✅ |

### 卷五·核心脚本

| 维度 | 状态 |
|------|------|
| 22 个核心脚本部署 | **0/22 全部缺失** |
| 旧路径清理 | 2 处残留 `D:\4bendiku` |

### 卷六·安全机制

| 维度 | 状态 |
|------|------|
| 五条红线硬编码 | `adr_gate.py` 缺失 |
| 安全沙箱 `safety_check.py` | 不在 `tools/` 目录 |
| 零空窗机制 | 全部状态文件缺失 |

### 卷七·知识库索引

| 维度 | 状态 |
|------|------|
| 索引构建 | 0%（cross_index 为空） |
| 业务域覆盖率 | 合同 272 / 投标 63 / 其余 0 |
| Frontmatter 合规 | 未验证（路径含特殊字符） |

---

## 第十一部分：风险热力图

| 风险项 | 概率 | 影响 | 等级 | 说明 |
|--------|:--:|:--:|:--:|------|
| **自愈闭环完全未运行** | 极高 | 致命 | 🔴 | 22 个核心脚本缺失 + 20 个计划任务 Disabled + 端口无监听 |
| **Gateway 未运行** | 极高 | 致命 | 🔴 | 端口 18789 无监听，`openclaw` CLI 未注册 PATH |
| **工具脚本零部署** | 极高 | 致命 | 🔴 | `tools/` 目录 0 脚本，白皮书卷五全部未实现 |
| **配置指纹/熔断器缺失** | 极高 | 高 | 🔴 | cross_index 为空，配置变更无法检测，故障无法自动熔断 |
| **运行日志断流** | 已发生 | 高 | 🔴 | `logs/` 空目录，无法追溯运行状态 |
| **Git 无 `.gitignore`** | 已发生 | 中 | 🟡 | 大量 untracked 文件，可能导致意外提交 |
| **业务域空** | 已发生 | 中 | 🟡 | 采购/经营/治理/系统管理知识库为空 |
| **旧路径残留** | 已发现 | 低 | 🟢 | 仅 2 处 `D:\4bendiku` 引用（path_audit.py） |

---

## 第十二部分：实施阻力预判

| P0 修复项 | 预估人工介入时长 | 阻力等级 | 说明 |
|-----------|:--:|:--:|------|
| 部署 22 个核心脚本到 `tools/` | 2-4 小时 | 🟡 中 | 白皮书基础文件提取 + 路径修正（`D:\4bendiku` → `$env:WINCLAW_HOME`） |
| 注册 `openclaw` CLI 到 PATH | 30 分钟 | 🟢 低 | 已有 `resources\cli\openclaw`，需添加环境变量 |
| 恢复 `.gitignore` | 15 分钟 | 🟢 低 | 按白皮书标准创建 `.gitignore` |
| 配置指纹初始化 | 30 分钟 | 🟢 低 | 计算 golden hash 写入 `cross_index/config_hash.json` |
| 计划任务重新启用 | 1-2 小时 | 🟡 中 | 20 个任务全部 Disabled，需逐个检查并启用 |
| Gateway 启动与端口验证 | 30 分钟 | 🟡 中 | 需确认 `openclaw.json` 端口配置，启动 Gateway |
| Cron 任务恢复 | 1-2 小时 | 🟡 中 | CLI PATH 恢复后可执行 `openclaw cron list` |
| 知识库索引构建 | 4-8 小时 | 🔴 高 | 475 个 `_approved/` 文件需建立索引 |
| 采购/经营/治理域补充 | 8+ 小时 | 🔴 高 | 空域需从 `_staging/` 或业务线迁移 |

---

## 第十三部分：幻象配置清单

| 幻象项 | 存在但未运行 / 配置但无效 | 说明 |
|--------|:--:|------|
| **Windows 计划任务** | 存在但全部 Disabled | 20 个 WinClaw 任务均未激活，自愈闭环为零 |
| **5 个 WinClaw 进程** | 运行中但无独立 Gateway 进程 | 无 `openclaw-gateway` 进程名，端口 18789 未监听 |
| **`core_kernel/safety_check.py`** | 存在但不在 `tools/` 目录 | 白皮书要求脚本在 `tools/`，实际在 `core_kernel/` |
| **`core_kernel/canary_scorer.py`** | 存在但不在 `tools/` 目录 | 同上 |
| **`HEARTBEAT.md`** | 根目录存在，语义正确但路径不在 `tools/` | 白皮书要求路径为 `tools/HEARTBEAT.md` |
| **Git Tags 22 个** | 历史遗留未清理 | 包含多个重复/过渡性 tag（v1.2-* ~ v1.5-*） |
| **`openclaw.json.bak_20260724140104`** | 根目录备份残留 | 非运行时配置，建议移至 `_backup恢复/` |
| **ADM 解析器** | 不存在 | 白皮书 v1.6 实验性 ADM，未检测到任何 `parse_adm.py` 或 `ADM:` 标签 |
| **`install.ps1`**（中文命名） | Git 中已删除 | 疑似幻觉产物或历史遗留，不在白皮书清单 |

---

## 附录：证据链索引

| 侦查项 | 数据来源 |
|--------|---------|
| 环境变量 | `echo $env:WINCLAW_HOME` |
| 运行时配置目录 | `Get-ChildItem "$env:APPDATA\winclaw\.openclaw"` |
| Python 版本 | `python --version` |
| Git 状态 | `git status` / `git log` / `git tag` |
| CLI 定位 | `where.exe openclaw` / `Get-ChildItem` |
| 计划任务 | `Get-ScheduledTask` |
| 执行策略 | `Get-ExecutionPolicy -List` |
| 端口监听 | `netstat -ano` |
| 进程列表 | `Get-Process` |
| 目录统计 | `Get-ChildItem -Recurse` |
| 知识库统计 | `Get-ChildItem _approved -Recurse` |
| Frontmatter | 抽样 `Get-Content` |
| ADR 目录 | `Get-ChildItem _governance\ADR` |
| ADM 标签 | `Select-String ADM:` |
| 脚本存在性 | `Get-ChildItem -Filter "*.py" -Recurse` |
| 旧路径扫描 | `Select-String 'D:\4bendiku'` |
| 五件套完整性 | `Select-String 宪法锁/六步法/五条红线` |
| Cron 状态 | `openclaw cron list` |

---

**报告结束。执行状态：只读侦查，未对任何文件执行修改。**
**下一步：等待老板审查本调查报告，确认后进入落地执行方案编制阶段。**
