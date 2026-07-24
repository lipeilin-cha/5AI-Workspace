# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (procurement.ToUpper())
---
id: SLA_purchase-md
type: 架构规范
domain: 通用
status: active
version: 1.0
effective_date: 2026-07-10
---

# SLA_purchase — 验收契约

## 正向验收

| 指标 | 阈值 | 测量 |
|------|:--:|------|
| 比价报告完整度 | 3 家以上对比 | 自动检查 |
| 报价偏差检测 | > 30% 自动标注 | 金丝雀测试 |
| 供应商评估 | 5 维评分必含 | 检查字段 |
| 响应时间 | ≤ 60s | 超时监控 |

## 负向验收

| 禁止 | 检测 |
|------|------|
| 推荐未经验证的供应商 | 供应商库外自动拦截 |
| 编造市场行情价格 | 数据源必须可追溯 |
| 直接写入 `_approved/` | safety_check |

## 熔断

| 条件 | 动作 |
|------|------|
| 连续 3 次比价偏差 > 50% | 暂停，人工复核 |
| 连续 3 次金丝雀失败 | 标记 UNHEALTHY |

