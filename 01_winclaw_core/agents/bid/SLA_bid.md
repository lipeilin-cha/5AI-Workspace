# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (bid.ToUpper())
---
id: SLA_bid-md
type: 架构规范
domain: 通用
status: active
version: 1.0
effective_date: 2026-07-10
---

# SLA_bid — 验收契约

正向: 废标条款检出率 ≥ 95% / 5 维评分完整 / 响应 ≤ 60s
负向: 不泄露投标底价 / 不编造竞争对手数据 / 不写入 _approved/
熔断: 连续 3 次金丝雀失败 → 标记 UNHEALTHY

