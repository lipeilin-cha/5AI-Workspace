---
doc_id: FIN-009
id: document-finance-01-jichuku-jingyingfenxigongzuoliu-20260730
type: document
title: 经营分析工作流SOP
domain: finance
version: v1.5.0
status: approved
created: 2026-07-30
trust_level: L2
---

adm.id: ADM-rule-fin-0010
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
id: sop-finance-jingying-fenxi-sop-20260723
type: sop
domain: finance
effective_date: 2026-07-23
trust_level: L1
---
# 经营分析工作流SOP
> v1.0 | 雄安北排 & 雄安京水

## 标准流程
数据采集 -> 数据清洗 -> 指标计算 -> 异常检测 -> 原因分析 -> 报告生成 -> 推送

## 各阶段操作

### 数据采集
| 数据项 | 来源 | 频率 | 负责人 |
|--------|------|:--:|--------|
| 合同签约 | 合同管理库 | 实时 | 合同助手 |
| 回款数据 | 财务系统 | 每周 | 财务部 |
| 采购数据 | 采购管理库 | 实时 | 采购助手 |
| 运营成本 | 财务系统 | 每月 | 财务部 |

### 输出清单
| 输出物 | 频率 | 格式 | 推送 |
|--------|:--:|------|------|
| 每日快照 | 每日 | 文字 | 老板 |
| 周报 | 每周一 | docx | 老板+分管 |
| 月报 | 每月1日 | docx+xlsx | 老板+总经理 |
