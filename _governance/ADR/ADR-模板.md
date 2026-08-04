---
doc_id: ADR-018
# === 身份层 ===
id: adr-template
type: template
domain: 系统治理
status: active
version: 1.0
effective_date: 2026-06-22
review_cycle: 半年度

# === 关系层 ===
relates:
- type: "relates_to"
  target: "`[[tpl_adr]]`"
- type: "relates_to"
  target: "`[[tpl_rule]]`"
- type: "relates_to"
  target: "`[[tpl_entity]]`"
- type: "relates_to"
  target: "`[[tpl_case]]`"

# === 元数据 ===
owner: 系统管理员
tags:
- ADR
- adr
- governance
- template
- 参考
- 架构决策
- 模板

# === AI信任与自动化标记 ===
trust_level: L2
automation_ready: false
decision: "实施 ADR-YYYY-NNN：{标题}"
alternatives:
- "维持现状（否决：无法满足当前治理需求）"
consequences: "正面：治理标准化；负面：需要对齐现有工作流"
created: '2026-07-29'
---
# ADR-YYYY-NNN：{标题}

## 背景

{为什么需要做这个决策？触发条件是什么？业务痛点是什么？}

## 考虑的方案

| 方案 | 优点 | 缺点 | 风险 |
|------|------|------|------|
| 方案A | | | |
| 方案B | | | |
| 方案C | | | |

## 决策

{最终选择了哪个方案，为什么}

## 后果

### 正面影响
- 

### 负面影响
- 

### 需要跟进的事项
- [ ] 

## 相关规则

- `[[rule-xxx]]`
- `[[entity-xxx]]`
- `[[case-xxx]]`

## 批准

- 提案人：{姓名}
- 批准人：{姓名}
- 日期：{YYYY-MM-DD}

---

**提审说明：**
- [ ] 背景描述清晰
- [ ] 方案对比完整
- [ ] 决策理由充分
- [ ] 后果评估全面
- [ ] 确认移入 _staging 待审核
