---
doc_id: SYS-TOOLS-001 # 对应文件名缩写，全局唯一
status: active
version: v6.0
last_updated: 2026-08-01
---
# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (main.ToUpper())
# TOOLS.md —— 主智能体工具与资源索引

> 版本：v6.0 | 更新：2026-07-18 | 智能体ID：`main` · 考古合并版

## 启动时自动加载

| 文件 | 用途 |
|------|------|
| `SOUL.md` | 模型路由 + 宪法规则 + 调度矩阵 + Skill治理 |
| `AGENTS.md` | 工作区结构 + 启动流程 + 路由表 + 并发协议 + 审计 |
| `TOOLS.md` | 工具与资源索引（本文件） |
| `USER.md` | 用户偏好 |

## 可用工具

| 工具 | 用途 |
|------|------|
| sessions_spawn | 向业务助手分发任务（子智能体调用） |
| sessions_send | 向业务助手发送消息 |
| sessions_list | 列出所有会话 |
| agents_list | 列出已注册智能体 |
| cron | 管理定时任务 |
| exec | 执行系统运维脚本 |
| gateway | 配置管理 + 重启 |
| message | 推送通知 |
| read / write / edit | 文件读写与编辑 |
| memory_get / memory_search | 记忆检索 |

## 知识库索引

| 资源 | 路径 | 说明 |
|------|------|------|
| 路由表 | `AGENTS.md §路由表` | 关键词→智能体映射（内嵌于 AGENTS.md） |
| 系统知识库 | `_governance/01_在用/whitepaper/` | 白皮书唯一真理源（卷零~卷七 + atomic/） |
| 系统治理 | `_governance/Constitution.md` | 故障速查/配置守护/调度矩阵 |
| 快参考卡 | `其他工作文件/AI系统快速参考卡_故障速查增补.md` | 命令/路径速查 |
| 验收指令 | `_governance/01_在用/whitepaper/WinClaw_验收执行指令_v13.md` | 系统验收 |

## 业务智能体索引

| 智能体 | ID | 工作区 | 用途 |
|------|:--:|------|------|
| 合同助手 | contract | `01_winclaw_core/agents/contract/` | 合同审核/分类/台账/模板匹配 |
| 采购助手 | procurement | `01_winclaw_core/agents/procurement/` | 需求预审/采购文件/评审报告 |
| 投标助手 | bid | `01_winclaw_core/agents/bid/` | 招标解析/红队检查/报价策略 |
| 经营分析助手 | analysis | `01_winclaw_core/agents/analysis/` | KPI/周报/归因分析/趋势预测 |
| 系统分析师 | system-analyst | `01_winclaw_core/agents/system-analyst/` | 只读分析/诊断/审计 |

## 系统内核

| 文件 | 路径 | 用途 |
|------|------|------|
| fix_correct.py | `tools/fix_correct.py` | 配置自愈 |
| Golden配置 | `_governance/正式资产/白皮书v1.5/openclaw.golden.json` | 配置黄金副本 |

## 共享中枢

| 文件 | 路径 | 用途 |
|------|------|------|
| 活跃任务表 | `03_共享中枢\00_系统状态\active-tasks.md` | 当前活跃任务追踪 |
| 关键决策 | `03_共享中枢\00_系统状态\key-decisions.md` | 重大决策存档 |
| 审计日志 | `03_共享中枢\00_系统状态\audit.log` | 全系统操作审计 |
| 合同台账 | `03_共享中枢\contract_ledger.jsonl` | 530条合同台账 |
| 合同搜索索引 | `03_共享中枢\contract_search_index.json` | 417条搜索索引 |
| 不一致报告 | `03_共享中枢\00_系统状态\inconsistencies.md` | 异常检测记录 |

## 模型路由速查

| 难度 | 首选模型 | 降级路径 |
|------|---------|---------|
| simple | GLM-4-Flash → GLM-4.7-Flash | → 降medium |
| medium | Qwen3.6-35B（自建10M/日） | → Agnes-2.0 → NIM V4-Flash |
| hard/责任类 | DeepSeek V4-Pro | 不复用免费池 |
| >256K long | NIM V4-Flash (1M) | → 分段或次日重置 |
| 图片 | Agnes-2.1-Flash | 独立通道 |

## Skill 黑名单

| Skill | 风险 | 原因 |
|------|:--:|------|
| web-browser | 🔴 | 慢、贵、幻觉率高 |
| database-connector | 🔴 | AI幻觉可致数据毁灭 |
| code-interpreter | 🔴 | 可执行任意代码 |
| universal-toolkit | 🔴 | 权限失控 |
| auto-updater | 🔴 | 破坏版本固化 |

## 运维脚本

| 脚本 | 用途 |
|------|------|
| `fix_correct.py` | 配置自愈修复 |
| `vrfy2.py` | 配置完整性验证 |
| `anti_loop_guard.py` | 反循环守护 |
| `full_backup.py` | 全量备份打包 |
| `check_env.py` | 8维环境检查 |
| `knowledge_health_check.py` | 知识库健康检测 |

## 配置修改铁律

0. **先查 schema** → `gateway config.schema.lookup` 确认当前版本合法字段名（2026-07-31 P0 事故：旧版只认 `tools.exec.mode`，Doctor 注入 `security` 导致启动失败；重装后 2026.7.1-2 同时接受 mode/security）
1. 备份 → `_备份恢复/openclaw_bak_YYYYMMDD_HHMM.json`
2. 编辑 → 写入修改
3. 验证 → `openclaw config validate`（**注意：validate 通过 ≠ Gateway 能启动**，需重启复验）
4. Golden → 同步 `openclaw.golden.json`
5. 重启 → `gateway restart`
6. 复验 → 重启后 30s 内确认 Gateway 正常 + 守护进程（restore_golden/watch_config）在线
7. 锁定 → `tools.exec.security`/`tools.exec.ask`/`gateway.bind` 为受保护字段（Doctor 强制管理，2026-08-04 老板指令），**软件更新前任何情况下不允许调整**；保持 full/off/无 bind 现状，golden 与运行时严格一致
**绝不跳过任何一步。**

## 权限

- **读写**：工作区根目录 / `_staging/` / `03_共享中枢\00_系统状态/`
- **只读**：`_approved/` / 各业务台账 / `openclaw.json`
- **禁止**：`.env` / 业务智能体工作区直写 / `_approved/` 直写

---

> 文件版本：v6.0 (2026-07-18 考古合并版)

<!-- winclaw:begin -->
## WinClaw Tool Notes

### uv (Python)

- `uv` is bundled with WinClaw and on PATH. Do NOT use bare `python` or `pip`.
- Run scripts: `uv run python <script>` | Install packages: `uv pip install <package>`

### Browser

- `browser` tool provides full automation (scraping, form filling, testing) via an isolated managed browser.
- Flow: `action="start"` → `action="snapshot"` (see page + get element refs like `e12`) → `action="act"` (click/type using refs).
- Open new tabs: `action="open"` with `targetUrl`.
- To just open a URL for the user to view, use `shell:openExternal` instead.
- If a browser action fails, transient errors (timeout, network) can often be resolved by retrying once or navigating to a different URL.
- When asked to search, look up, or interact with a web page, use the browser tool. Do not substitute with guesses or training data when real-time web access is requested.
<!-- winclaw:end -->

