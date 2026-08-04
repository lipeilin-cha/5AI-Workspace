---
doc_id: FIN-001
id: document-finance-01-jichuku-zhibiaotixi-20260730
type: document
title: KPI指标体系
domain: finance
version: v1.5.0
status: approved
created: 2026-07-30
trust_level: L2
---

adm.id: ADM-rule-fin-0002
adm.type: rule
adm.domain: governance
---
schema_version: "1.0"
schema_type: "knowledge"
created: "2026-07-08"
updated: "2026-07-08"
version: "v1.0"
business_line: "经营分析"
status: "approved"
tags: []
id: rule-finance-kpi-zhibiao-tx-20260723
type: rule
domain: finance
effective_date: 2026-07-23
trust_level: L1
---
# KPI 指标体系

> 版本：v1.0 | 2026-05-29

---

## 核心经营指标

| 指标 | 定义 | 计算方式 | 警戒线 |
|------|------|---------|:--:|
| 营收达成率 | 实际营收 / 预算营收 | 月度同比+环比 | < 80% [RED] |
| 毛利率 | (收入-成本) / 收入 | 按月/季/年 | < 15% [RED] |
| 净利润率 | 净利润 / 营收 | 按季/年 | < 5% [RED] |
| EBITDA 率 | EBITDA / 营收 | 按季/年 | — |
| 应收账款周转天数 | 360 / 应收周转率 | 按月 | > 180 天 [RED] |
| 人均产值 | 营收 / 员工数 | 按年 | < 30 万/人 [GREEN] |
| 合同履约率 | 按期履约合同数 / 总合同数 | 按季 | < 85% [GREEN] |

---

## 辅助分析指标

| 指标 | 计算方式 | 用途 |
|------|---------|------|
| 成本费用率 | (营业成本+三费) / 营收 | 费用控制 |
| 回款率 | 本期回款 / 应收账款期初余额 | 现金流健康 |
| 单一客户占比 | 最大客户收入 / 总收入 | 集中度风险 > 50% [RED] |
| 项目利润率 | 项目利润 / 项目收入 | 项目盈利排行 |
| 管理费用率 | 管理费用 / 营收 | 管理效率 |

---

## 分析维度

| 维度 | 说明 | 频率 |
|------|------|:--:|
| 同比 | 与去年同期比 | 月度 |
| 环比 | 与上月比 | 月度 |
| 预算比 | 与年度预算比 | 月度 |
| 趋势线 | 过去 12 个月趋势 | 月度 |
| 公司对比 | 雄安北排 vs 雄安京水 | 季度 |

---

## 预警触发条件

| 预警 | 条件 | 响应 |
|------|------|------|
| [RED] 红色 | 任一核心指标触发警戒线 | 立即通知老板+生成专项分析 |
| [GREEN] 黄色 | 环比波动 > 20% 或同比 > 30% | 标注原因分析 |
| [YELLOW] 绿色 | 正常范围 | — |
