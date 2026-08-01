---
id: reference-bidding-qualification-db-20260731
type: reference
title: 资质证书库
domain: bidding
version: v1.5.0
status: draft
created: 2026-07-30
trust_level: L2
---

adm.id: ADM-rule-bid-0013
adm.type: rule
adm.domain: governance
---
id: rule-md
type: rule
domain: 投标管理
status: active
version: 1.0
effective_date: 2026-07-10
trust_level: L1
relates: [procurement-dedup-master]
has_structural_conflict: false
created: '2026-07-29'
---
# 资质证书库

> 公司资质证书管理，自动计算到期预警。投标助手维护。

## 字段

| 证书名称 | 颁发机构 | 有效期至 | 证书文件路径 | 适用范围 | 剩余天数 | 预警状态 |
|---------|---------|---------|-------------|---------|---------|---------|

---

## 资质清单

| 证书名称 | 颁发机构 | 有效期至 | 适用范围 | 剩余天数 | 状态 |
|---------|---------|---------|---------|---------|------|
| 暂无 | - | - | - | - | - |

<!-- 投标助手定期扫描：剩余≤90天 [GREEN]预警 / 剩余≤0天 [RED]已过期 -->
