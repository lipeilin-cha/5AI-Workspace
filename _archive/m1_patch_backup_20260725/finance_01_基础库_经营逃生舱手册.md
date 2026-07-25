---
schema_version: "1.0"
schema_type: "knowledge"
created: "2026-07-08"
updated: "2026-07-08"
version: "v1.0"
business_line: "经营分析"
status: "approved"
tags: []
---

trust_level: L1
﻿---
tags: [逃生舱, 经营分析, 应急预案]
version: v1.0
updated: 2026-06-26
---

# 🛟 经营分析逃生舱手册

> AI 不可用时的完整人工替代方案 | 总耗时 < 30 分钟

## 场景 1：经营报表生成（< 30min）
1. 打开 `D:\5AI-Workspace\03_共享中枢\contract_ledger.jsonl`
2. 用 Excel 打开，使用数据透视表按 公司/月份/合同类型 汇总金额
3. 手动计算 KPI：营收增长率、回款率、合同签订数
4. 对照 `knowledge/02_规则库/` 中的计算公式

## 场景 2：数据异常检测（< 15min）
1. 运行表单核对：台账总额 vs 各分类子表之和
2. 检查数据一致性：合同台账 vs 发票台账 vs 银行流水
3. 对照 `经营管理工作区管理规则-v1.0.md` 逐项验证

## 场景 3：KPI 仪表盘（< 10min）
1. 从 contract_ledger.jsonl 导出当月数据
2. 对照预设 KPI 公式计算
3. 手动填入 Excel 模板