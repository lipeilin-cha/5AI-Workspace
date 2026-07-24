# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (bid.ToUpper())
---
id: BUDGET_bid-md
type: 架构规范
domain: 通用
status: active
version: 1.0
effective_date: 2026-07-10
---

# BUDGET_bid — 投标助手预算配置 v1.1

## 预算基线

| 项目 | 值 |
|------|------|
| 月度 Token 预算 | ≤ 5 元（Qwen 免费额度内） |
| 主模型 | Qwen3.6-35b（10M/天免费） |

## DeepSeek 分级触发（量化版）

| 投标金额 | 对手数量 | 模型 | 原因 |
|:--:|:--:|------|------|
| < 100 万 | 任意 | Qwen | 低风险 |
| ≥ 100 万 | < 5 家 | Qwen | 对手少，策略简单 |
| ≥ 100 万 | ≥ 5 家 | **DeepSeek** | 多方博弈 |
| ≥ 500 万 | 任意 | **DeepSeek** | 高风险 |

## 渐进降级

| 使用率 | 行为 |
|:--:|------|
| < 80% 🟢 | Qwen + DeepSeek 按触发条件使用 |
| 80%-100% 🟡 | DeepSeek 触发收紧（仅 ≥ 500 万），关闭 L3 博弈分析 |
| ≥ 100% 🔴 | 全部 Qwen，仅 L1/L2，标注"预算耗尽" |

恢复：下月 1 日自动。

