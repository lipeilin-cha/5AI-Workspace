---
doc_id: PROC-011
id: rule-procurement-01-jichuku-yuancailiaojiagezhishu-peizhi-20260730
type: rule
title: 原材料价格指数API配置
domain: procurement
version: v1.5.0
status: approved
created: 2026-07-30
trust_level: L2
---

adm.id: ADM-schema-pro-0057
adm.type: schema
adm.domain: governance
---
schema_version: "1.0"
schema_type: "knowledge"
created: "2026-06-26"
updated: "2026-06-26"
version: "v1.0"
business_line: "采购管理"
status: "approved"
tags:
- procurement
- "purchase/01_基础库"
id: rule-purchase-yuancailiao-jiage-ypi-20260723
type: rule
domain: procurement
effective_date: 2026-07-23
trust_level: L1
---
# 原材料价格指数API配置

> 用途：控制价计算时获取实时原材料价格

## API 配置

| 序号 | 数据源 | 调用方法 | 调用频率 | 用途 |
|:--:|------|------|:--:|------|
| 1 | 我的钢铁网 | win_web_read | 每周 | 钢材、管材价格 |
| 2 | Wind 金融终端 | 手动查询 | 每月 | 大宗商品指数 |
| 3 | 国家统计局 | win_web_read | 每月 | PPI 工业品价格 |

## 价格映射

| 原材料品类 | 对应采购品类 | 价格传导系数 |
|------|------|:--:|
| 钢材（HRB400） | 管材、水泵、阀门 | 0.35 |
| 不锈钢板 | 不锈钢阀门、管道 | 0.42 |
| 铜 | 电气设备 | 0.28 |
| 聚丙烯 | 塑料管材 | 0.25 |
| 液氯 | 水处理药剂 | 0.15 |

## 数据获取流程

1. 呼叫控制价分析功能时，自动抓取最新价格
2. 若 API 不可用，使用最近一次缓存数据
3. 若缓存 > 30 天，标注"数据时效性不足"
