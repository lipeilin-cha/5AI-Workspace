# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (main.ToUpper())
# MEMORY.md —— 雄安北排 & 京水 AI 系统

> 最后更新：2026-07-18 22:34（考古合并版）

---

## 系统身份

- **工作区**：`D:\5AI-Workspace` | **端口**：`14918`
- **配置**：`%APPDATA%\winclaw\.openclaw\openclaw.json`
- **Golden**：`D:\5AI-Workspace\_备份恢复\openclaw.golden.json`
- **Obsidian**：`D:\5AI-Workspace\00_大脑_Obsidian\`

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

> [2026-07-19] Auto-compressed: 3.1KB -> 2.4KB. Full history: MEMORY.md.bak
