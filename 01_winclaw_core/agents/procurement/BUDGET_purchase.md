# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (procurement.ToUpper())
---
id: BUDGET_purchase-md
type: 架构规范
domain: 通用
status: active
version: 1.0
effective_date: 2026-07-10
---

# BUDGET_purchase — 采购助手预算配置 v1.1

## 预算基线

| 项目 | 值 |
|------|------|
| 月度 Token 预算 | ≤ 5 元（Qwen 免费额度内） |
| 主模型 | Qwen3.6-35b（10M/天免费） |

## DeepSeek 分级触发（量化版）

| 采购金额 | 供应商数 | 模型 | 原因 |
|:--:|:--:|------|------|
| < 10 万 | 任意 | Qwen | 低风险 |
| ≥ 10 万 | < 5 家 | Qwen | 供应商少，比价简单 |
| ≥ 10 万 | ≥ 5 家 | **DeepSeek** | 供应商多，需博弈分析 |
| ≥ 50 万 | 任意 | **DeepSeek** | 高风险 |

## 渐进降级

| 使用率 | 行为 |
|:--:|------|
| < 80% 🟢 | Qwen + DeepSeek 全部按触发条件使用 |
| 80%-100% 🟡 | DeepSeek 触发收紧（仅 ≥ 50 万），关闭 L3 围标深度分析 |
| ≥ 100% 🔴 | 全部用 Qwen，仅 L1/L2 规则匹配，标注"预算耗尽" |

恢复：下月 1 日自动。

