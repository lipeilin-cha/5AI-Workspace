---
# === 身份层 ===
id: adr-2026-001-2
type: adr
domain: 合同管理
status: accepted

# === 版本层 ===
version: 1.0
effective_date: 2026-06-24
review_cycle: 季度
change_log:
  - date: 2026-06-24
    author: main
    reason: "创建合同助手台账 Schema 宣誓"

# === 关系层 ===
relates:
  - type: "relates_to"
    target: "[[tpl_adr]]"
  - type: "relates_to"
    target: "[[tpl_rule]]"
  - type: "relates_to"
    target: "[[rule-contract-ledger]]"

# === 元数据 ===
owner: 合同助手
tags: [ADR, 合同管理, Schema, 防篡改, 数据治理]

# === AI信任与自动化标记 ===
trust_level: L2
automation_ready: false
---

# ADR-2026-001：合同助手台账 Schema 宣誓

> 状态：✅ 已采纳 | 日期：2026-06-24 | 作者：main

## 背景

合同助手是 purchase/bid/analysis 三个执行层智能体的数据基座。台账 Schema 的任何变更会连锁影响下游。当前台账使用 Excel 格式，缺少字段 Schema 声明和防篡改机制。

## 决策

1. **台账格式标准化**：Excel → JSONL（`contract_ledger.jsonl`）
2. **链状哈希**：每条记录含 `prev_hash` → `curr_hash`（SHA256 链）
3. **Schema 字段锁定**：14 个字段 → 变更需 ADR + 下游通知
4. **只追加不修改**：append-only，不允许修改/删除已有记录

## Schema（14 字段）

| 字段 | 类型 | 必填 |
|------|------|:--:|
| id | string | ✅ |
| contract_no | string | ✅ |
| name | string | ✅ |
| company | enum(雄安北排/雄安京水) | ✅ |
| party_a | string | ✅ |
| party_b | string | ✅ |
| amount | number | ✅ |
| type | string | ✅ |
| sign_date | date | ✅ |
| start_date | date | ✅ |
| end_date | date | ✅ |
| status | enum(履行中/已完成/已终止/已到期) | ✅ |
| curr_hash | string(SHA256) | ✅ |
| prev_hash | string/null | ✅ |

## 下游影响

| 消费者 | 影响 | 通知 |
|------|------|:--:|
| purchase | 历史成交价依赖 amount/type/sign_date | ✅ 通知 |
| bid | 历史合同价依赖 amount/type/party_b | ✅ 通知 |
| analysis | KPI 计算依赖 amount/company/sign_date/status | ✅ 通知 |

## 后果

### 正面影响
- 台账防篡改：链状哈希断链→自动告警
- 下游兼容：Schema 冻结，变更需 ADR

### 负面影响
- Excel → JSONL 迁移需人工核对示例数据

### 需要跟进的事项
- [ ] 人工核对迁移数据
- [ ] 验证链状哈希实现
