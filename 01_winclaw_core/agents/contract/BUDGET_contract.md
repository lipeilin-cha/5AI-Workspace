# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (contract.ToUpper())
---
id: BUDGET_contract-md
type: 架构规范
domain: 通用
status: active
version: 1.0
effective_date: 2026-07-10
---

# BUDGET_contract — 合同助手渐进预算降级 v1.1

> 升级自 v1.0：从一刀切熔断 → L3→L2→L1 渐进降级

## 预算基线

| 项目 | 值 |
|------|------|
| 月度 Token 预算 | ≤ 5 元（Qwen 免费额度内） |
| 主模型 | Qwen3.6-35b（10M/天免费） |
| 预估月消耗 | ~1.5M Token（日均 5 份合同 × 10K/份） |

## 渐进降级策略

| 使用率 | 状态 | 行为 |
|:--:|:--:|------|
| < 80% | 🟢 正常 | L1+L2+L3 全部开启 |
| 80%-100% | 🟡 预警 | **关闭 L3 深度推理**，仅 L1/L2 规则映射；企微通知 |
| ≥ 100% | 🔴 熔断 | **仅 L1 确定性检查**（Regex/Keyword）；审核报告标注"预算耗尽，仅基础检查"；台账不受影响 |

## 为什么台账不熔断

台账追加/查询不消耗 LLM Token（纯脚本操作），不应被预算熔断影响。

## 恢复条件

下月 1 日预算重置后自动恢复全部功能。

