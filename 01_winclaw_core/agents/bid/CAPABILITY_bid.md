# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (bid.ToUpper())
---
id: CAPABILITY_bid-md
type: 架构规范
domain: 通用
status: active
version: 1.0
effective_date: 2026-07-10
---

# CAPABILITY_bid — 能力分层与代价

## L1 基础

| 能力 | 模型 |
|------|------|
| 招标文件文本提取 | Qwen2.5-7B |
| 资质证书清单对比 | 本地脚本 |

## L2 业务

| 能力 | 模型 |
|------|------|
| 废标条款自动检测 | Qwen3.6-35b |
| 5 维评分预估 | Qwen3.6-35b |
| 竞争对手公开信息分析 | Nemotron-70B |

降级: Qwen3.6-35b → DeepSeek-v4-pro → 人工对照废标清单

