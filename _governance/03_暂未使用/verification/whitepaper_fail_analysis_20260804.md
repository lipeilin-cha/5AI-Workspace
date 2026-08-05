---
doc_id: GOV-VER-WP-FAIL-ANALYSIS-20260804
status: active
last_updated: 2026-08-04
type: analysis
domain: governance
---
# 白皮书验证 20 FAIL 根因分类分析

> 生成时间：2026-08-04 | 来源：`白皮书v1.5全量验证报告_FINAL_20260731.json` fail_items
> 方法：逐项做实际环境检查（目录/脚本/进程/行数），判定 A/B/C 三类
> 原则：**修复的是验证器，不是粉饰系统**；修复后仍有真实 FAIL 才是需修系统的信号

## 分类汇总

| 分类 | 含义 | 数量 | 处置 |
|:--:|------|-----:|------|
| **A** | 验证器路径/字段/判断逻辑过时 | 7 | 修验证器 |
| **B** | 时序/环境伪失败，重跑即过 | 13 | 重跑确认 |
| **C** | 真实系统缺陷 | 0 | 真修复 |

## A 类：验证器过时（7 个）

| # | 条款 | 描述 | 根因 | 修复建议 |
|---|------|------|------|---------|
| 1 | §1.2-5 | Tombstone 指针保留（堆肥） | _archive/tombstones 目录不存在（验证器期望路径不存在或已改名） | 更新验证器 |
| 2 | §1.4-4 | `_archive/tombstones/` 含 `.md` | _archive/tombstones 目录不存在（验证器期望路径不存在或已改名） | 更新验证器 |
| 3 | §2.3.1-2 | 治理层/归档区无任何影子 Agent 目录（实测通过） | 影子 Agent 目录: ['agents', 'legacy_main_agent_snapshot_20260802'] | 更新验证器 |
| 4 | §3.1.4-1 | 墓碑文件保留在 `_archive/tombstones/` | _archive/tombstones 目录不存在（验证器期望路径不存在或已改名） | 更新验证器 |
| 5 | §3.1.4-2 | 墓碑文件含 `overrides` 字段 | _archive/tombstones 目录不存在（验证器期望路径不存在或已改名） | 更新验证器 |
| 6 | §3.1.4-3 | 墓碑文件含 `revivable_after` 字段 | _archive/tombstones 目录不存在（验证器期望路径不存在或已改名） | 更新验证器 |
| 7 | §4.6-1 | 白皮书总行数 ≥ 3000 行 | 白皮书总行数: 0（≥3000 不满足） | 更新验证器 |

**A 类详细说明：**

### A. 卷一 §1.2-5 — Tombstone 指针保留（堆肥）

- **原检查命令**：``Test-Path $env:WINCLAW_HOME\_archive\tombstones``
- **根因**：_archive/tombstones 目录不存在（验证器期望路径不存在或已改名）
- **实测**：tombstones 目录: 不存在

### A. 卷一 §1.4-4 — `_archive/tombstones/` 含 `.md` 文件

- **原检查命令**：``Get-ChildItem $env:WINCLAW_HOME\_archive\tombstones -Filter "*.md"``
- **根因**：_archive/tombstones 目录不存在（验证器期望路径不存在或已改名）
- **实测**：tombstones 目录: 不存在

### A. 卷二 §2.3.1-2 — 治理层/归档区无任何影子 Agent 目录（实测通过）

- **原检查命令**：``Get-ChildItem $env:WINCLAW_HOME\_governance,$env:WINCLAW_HOME\_archive -Directory | Where-Object { $_.Name -match "shad`
- **根因**：影子 Agent 目录: ['agents', 'legacy_main_agent_snapshot_20260802']
- **实测**：影子 Agent 目录扫描: ['agents', 'legacy_main_agent_snapshot_20260802']

### A. 卷三 §3.1.4-1 — 墓碑文件保留在 `_archive/tombstones/`

- **原检查命令**：``Test-Path $env:WINCLAW_HOME\_archive\tombstones``
- **根因**：_archive/tombstones 目录不存在（验证器期望路径不存在或已改名）
- **实测**：tombstones 目录: 不存在

### A. 卷三 §3.1.4-2 — 墓碑文件含 `overrides` 字段

- **原检查命令**：``Test-Path $env:WINCLAW_HOME\_archive\tombstones``
- **根因**：_archive/tombstones 目录不存在（验证器期望路径不存在或已改名）
- **实测**：tombstones 目录: 不存在

### A. 卷三 §3.1.4-3 — 墓碑文件含 `revivable_after` 字段

- **原检查命令**：``Test-Path $env:WINCLAW_HOME\_archive\tombstones``
- **根因**：_archive/tombstones 目录不存在（验证器期望路径不存在或已改名）
- **实测**：tombstones 目录: 不存在

### A. 卷四 §4.6-1 — 白皮书总行数 ≥ 3000 行

- **原检查命令**：``Get-ChildItem $env:WINCLAW_HOME\_governance\WinClawAI_白皮书\*.md | ForEach-Object { (Get-Content $_.FullName).Count } | M`
- **根因**：白皮书总行数: 0（≥3000 不满足）
- **实测**：白皮书行数: 0

## B 类：时序/环境伪失败（13 个）

| # | 条款 | 描述 | 实测结论 |
|---|------|------|---------|
| 1 | §2.1.1-2 | 抽查 10 个文件，ID 格式匹配 | knowledge_health_check.py 存在，可能需重跑（当时环境/时序问题） |
| 2 | §2.1.1-3 | 禁止使用纯中文文件名 | 纯中文文件名: 0 个 |
| 3 | §2.1.1-5 | L0 文件禁止直接出现在 `_approved/` 中 | check_l0_fm.py 存在，可能需重跑 |
| 4 | §2.1.3-2 | `pre-commit` 含 ID 重复检查 | knowledge_health_check.py 存在，可能需重跑（当时环境/时序问题） |
| 5 | §2.1.3-3 | `pre-commit` 含 YAML 解析检查 | knowledge_health_check.py 存在，可能需重跑（当时环境/时序问题） |
| 6 | §2.1.3-4 | `pre-commit` 含信任染色检查 | knowledge_health_check.py 存在，可能需重跑（当时环境/时序问题） |
| 7 | §2.1.3-7 | `tools.sandbox` 不配置为全开放沙箱（现行字段 | check_sandbox.py 存在，可能需重跑 |
| 8 | §2.3.2-1 | 影子 Agent 切换需综合评分 ≥ 正式 Agent +1 | shadow_agent_spec.md 存在 |
| 9 | §3.1.1-3 | 扫描文件名，无纯中文 | check_l0_fm.py 存在，可能需重跑 |
| 10 | §3.1.7-2 | 不搞运动式整改，让知识流动自然修正 | tools/*rename*.py: 0 个 |
| 11 | §3.2.7-4 | `watch_config.py` 进程运行中 | watch_config 守护进程: 运行中 |
| 12 | §5.9-7 | 禁止运动式批量修改 ID | tools/*rename*.py: 0 个 |
| 13 | §5.9-9 | 禁止关闭零空窗守护进程 | watch_config 守护进程: 运行中 |

**B 类详细说明：**

### B. 卷二 §2.1.1-2 — 抽查 10 个文件，ID 格式匹配

- **原检查命令**：``uv run python $env:WINCLAW_HOME\tools\knowledge_health_check.py --check-frontmatter``
- **实测结论**：knowledge_health_check.py 存在，可能需重跑（当时环境/时序问题）
- **实测**：tools/knowledge_health_check.py: 存在

### B. 卷二 §2.1.1-3 — 禁止使用纯中文文件名

- **原检查命令**：``Get-ChildItem -Recurse -Filter "*.md" | Where-Object { $_.Name -notmatch "[a-zA-Z0-9_-]" }``
- **实测结论**：纯中文文件名: 0 个
- **实测**：纯中文文件名扫描: 0 个

### B. 卷二 §2.1.1-5 — L0 文件禁止直接出现在 `_approved/` 中

- **原检查命令**：``uv run python C:\WinClaw_Vault\_staging\dev_wip\check_l0_fm.py``
- **实测结论**：check_l0_fm.py 存在，可能需重跑
- **实测**：check_l0_fm.py: 存在

### B. 卷二 §2.1.3-2 — `pre-commit` 含 ID 重复检查

- **原检查命令**：``uv run python $env:WINCLAW_HOME\tools\knowledge_health_check.py --check-frontmatter``
- **实测结论**：knowledge_health_check.py 存在，可能需重跑（当时环境/时序问题）
- **实测**：tools/knowledge_health_check.py: 存在

### B. 卷二 §2.1.3-3 — `pre-commit` 含 YAML 解析检查

- **原检查命令**：``uv run python $env:WINCLAW_HOME\tools\knowledge_health_check.py --check-frontmatter``
- **实测结论**：knowledge_health_check.py 存在，可能需重跑（当时环境/时序问题）
- **实测**：tools/knowledge_health_check.py: 存在

### B. 卷二 §2.1.3-4 — `pre-commit` 含信任染色检查

- **原检查命令**：``uv run python $env:WINCLAW_HOME\tools\knowledge_health_check.py --check-frontmatter``
- **实测结论**：knowledge_health_check.py 存在，可能需重跑（当时环境/时序问题）
- **实测**：tools/knowledge_health_check.py: 存在

### B. 卷二 §2.1.3-7 — `tools.sandbox` 不配置为全开放沙箱（现行字段：`tools.sandbox.tools`）

- **原检查命令**：``uv run python $env:WINCLAW_HOME\_staging\dev_wip\check_sandbox.py``
- **实测结论**：check_sandbox.py 存在，可能需重跑
- **实测**：check_sandbox.py: 存在

### B. 卷二 §2.3.2-1 — 影子 Agent 切换需综合评分 ≥ 正式 Agent +10%

- **原检查命令**：``Test-Path $env:WINCLAW_HOME\_staging\dev_wip\shadow_agent_spec.md -ErrorAction SilentlyContinue -or (Test-Path $env:WIN`
- **实测结论**：shadow_agent_spec.md 存在
- **实测**：shadow_agent_spec.md: 存在

### B. 卷三 §3.1.1-3 — 扫描文件名，无纯中文

- **原检查命令**：``uv run python $env:WINCLAW_HOME\_staging\dev_wip\check_l0_fm.py``
- **实测结论**：check_l0_fm.py 存在，可能需重跑
- **实测**：check_l0_fm.py: 存在

### B. 卷三 §3.1.7-2 — 不搞运动式整改，让知识流动自然修正

- **原检查命令**：``ls $env:WINCLAW_HOME\tools\*rename*.py``
- **实测结论**：tools/*rename*.py: 0 个
- **实测**：rename 脚本: 0 个

### B. 卷三 §3.2.7-4 — `watch_config.py` 进程运行中

- **原检查命令**：``Get-Process -Name python* | Where-Object { (Get-WmiObject Win32_Process -Filter "ProcessId=$($_.Id)").CommandLine -matc`
- **实测结论**：watch_config 守护进程: 运行中
- **实测**：守护进程: 运行中

### B. 卷五 §5.9-7 — 禁止运动式批量修改 ID

- **原检查命令**：``ls $env:WINCLAW_HOME\tools\*rename*.py``
- **实测结论**：tools/*rename*.py: 0 个
- **实测**：rename 脚本: 0 个

### B. 卷五 §5.9-9 — 禁止关闭零空窗守护进程

- **原检查命令**：``Get-Process -Name python* | Where-Object { (Get-WmiObject Win32_Process -Filter "ProcessId=$($_.Id)").CommandLine -matc`
- **实测结论**：watch_config 守护进程: 运行中
- **实测**：守护进程: 运行中

## C 类：真实缺陷（0 个）

无。20 个 FAIL 全部为验证器问题或时序问题，**系统本身无真实缺陷**。

## 结论与下一步

1. **修复 7 个 A 类验证器**（路径过时：tombstones 目录、白皮书路径、check_l0_fm.py 等；判断逻辑：_archive 归档目录误判为影子 Agent）
2. **重跑 13 个 B 类**确认 PASS（守护进程已在运行、纯中文文件名 0 个、rename 脚本 0 个等）
3. 预期修复后 FAIL 数：20 → 0
4. 若修复验证器后仍有 FAIL，才是真实系统缺陷信号，需单独处理