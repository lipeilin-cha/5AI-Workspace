---
doc_id: SYS-MEMORY-001 # 对应文件名缩写，全局唯一
status: active
last_updated: 2026-07-31
---
# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (main.ToUpper())
# MEMORY.md —— 雄安北排 & 京水 AI 系统

> 最后更新：2026-07-18 22:34（考古合并版）

---

## 用户偏好（硬性）

- **默认输出 .md 格式文件**，并按文件存档规则归档（非四大业务线 → `其他工作文件/`）；**仅当老板明确要求** Word/Excel/PDF/PPT 等格式时才转换
- 来源：2026-07-31 老板纠正（AGENTS.md「文档输出规则」本已规定，执行时被 winclaw-office 自动生成 docx 带偏，已强化三重固化）

## 系统身份

- **工作区**：`C:\WinClaw_Vault` | **端口**：`14918`
- **配置**：`%APPDATA%\winclaw\.openclaw\openclaw.json`
- **Golden**：`C:\WinClaw_Vault\_governance\正式资产\白皮书v1.5\openclaw.golden.json`（2026-07-31 自 `_备份恢复/` 迁移归档）
- **Obsidian**：`C:\WinClaw_Vault\00_大脑_Obsidian\`

## 智能体（5个核心 + 5个辅助）全部验收

| ID | 名称 | 版本 | 文件 | 状态 |
|----|------|:--:|:--:|:--:|
| main | 主智能体 | v6.0 | 7 | ✅ 终验通过 |
| contract | 合同助手 | v2.2 | 6 | ✅ |
| purchase | 采购助手 | v2.1 | 6 | ✅ |
| bid | 投标助手 | v2.2 | 6 | ✅ |
| analysis | 经营分析 | v2.3 | 6 | ✅ |
| hydro | 水文助手 | — | — | ⏳ 待建设 |
| agent | 智能搜索 | — | — | ✅ 辅助 |
| agent-2 | 文档处理 | — | — | ✅ 辅助 |
| contract-shadow | 合同·影子 | — | — | ✅ 辅助 |
| purchase-shadow | 采购·影子 | — | — | ✅ 辅助 |

## 模型路由（6 provider，去重后）

| Provider | 模型 | 费用 |
|----------|------|:--:|
| custom-winclawg | Qwen3.6-35b（自建主力） | 免费 |
| deepseek | DeepSeek V4-Pro | 按量 ⚠️ |
| zhipuai | GLM-4-Flash / GLM-4.7-Flash | 免费 |
| agnes | Agnes 2.0-Flash / 2.1-Flash | 免费 |
| nim | DeepSeek V4-Flash（1M上下文） | 免费 |

## 安全基线（2026-07-06 修复）

| 配置 | 修复前 | 修复后 |
|------|:--:|:--:|
| exec.security | full 🔴 | restricted ✅ |
| exec.ask | off 🔴 | on-miss ✅ |
| DeepSeek apiKey | 占位符 🔴 | 真实密钥 ✅ |
| 反读守护 timeout | 60s | 120s ✅ |
| heartbeat | 已禁用 | 已启用 ✅ |
| Cron failureAlert | 无 | 8个关键任务 ✅ |
| 模型名一致性 | zhipu vs zhipuai 🔴 | 统一 zhipuai ✅ |
| 配置冗余 | custom-custombf + 重复模型 | 已清理 ✅ |

## 自动化（12 Cron）

- 健康探针：每5分钟 ✅
- 反读守护：每天8-18点/2h ✅
- audit.log 实时备份：每天8-18点/2h ✅
- audit.log 轮转：每日03:00 ✅
- 每日维护：每日06:30 ✅
- 金丝雀测试：每日07:00 ✅
- 健康仪表盘刷新：每日07:15 ✅
- 🆕 **每日健康摘要（07:30）**：push 通知 ✅
- 每周记忆整理：周日10:00 ✅
- .obsidian 备份：每周日03:30 ✅
- 记忆压缩：每月28日 02:00 ✅
- 知识演变月报：每月1日 04:00 ✅
- Cron 故障推送：连续3次失败自动通知 ✅

## 关键决策

> [2026-07-31] ⚠️ P0 网关崩溃：阶段 E（final_verify.py 修复）后重启 → Doctor/sanitize 注入 `tools.exec.security`，旧版校验器只认 `mode` → 启动失败 → 重装 OpenClaw 2026.7.1-2 (0790d9f) 恢复。**铁律**：改配置前必查 config.schema.lookup；五步铁律（备份→编辑→validate→golden→重启+复验守护）不可跳；重启后确认 Gateway+守护进程在线；升级/重装后核对 schema 变化。详见 memory/2026-07-31.md 与 .learnings/LEARNINGS.md LRN-20260731-001。
> [2026-08-04] 老板指令：`tools.exec.security`/`tools.exec.ask`/`gateway.bind` 为受保护字段（Doctor/观察器强制管理，直改会被 size-drop 检测回滚），软件更新前任何情况下不允许调整；保持 full/off/无 bind 现状，golden 与运行时严格一致。详见 AGENTS.md 铁律第7条。
> [2026-07-31] 新增 ADR-2026-032：WinClaw 重装打不开根因与铁律（长路径+仅为我安装+最小配置启动，禁止外部脚本写 openclaw.json；adr_gate 检查项由 allowedPaths/deniedPaths/sandbox 改为 tools.profile==full）。详见 `_governance/ADR/ADR-2026-032-winclaw-startup-failure-root-cause.md`
> [2026-07-19] Auto-compressed: 3.1KB -> 2.4KB. Full history: MEMORY.md.bak
