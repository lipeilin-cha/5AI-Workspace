---
schema_version: "1.0"
schema_type: "knowledge"
created: "2026-06-26"
updated: "2026-06-26"
version: "v1.0"
business_line: "采购管理"
status: "approved"
tags: ["purchase/02_规则库"]
---
trust_level: L1
# 邀请招标供应商核查清单

| 核查项 | 规则 | 风险 |
|------|------|:--:|
| 供应商数量 | 大于等于3家 | RED |
| 供应商资质 | 全部满足招标要求 | RED |
| 供应商关联性 | 无关联关系 | RED |
| 供应商信用 | 信用中国无不良记录 | YELLOW |
| 供应商历史履约 | 无不诚信记录 | YELLOW |
| 供应商地域 | 优先雄安/河北本地 | GREEN |
| 供应商报价行为 | 历史偏差在正常范围 | YELLOW |
