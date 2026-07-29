---
id: conflict-[YYYYMMDD]-[简述]
type: conflict_report
status: pending_review
version: 1.0
effective_date: {{date: null}: null}
review_cycle: 季度
trust_level: L0
owner: system-archivist
tags: [冲突报告]
relates: []
contributors: []
last_referenced_at:
false_alarm: false
created: '2026-07-29'
domain: general
---
# 冲突报告：{{title}}

> 本文档由 system-archivist 自动生成（Tpl_Conflict_Report）
> 人类审阅后，若判定为误报，请将 `false_alarm` 改为 `true`

## 冲突文件 A

- **路径**：
- **内容摘要**：
- **关键结论**：

## 冲突文件 B

- **路径**：
- **内容摘要**：
- **关键结论**：

## 冲突类型

| 类型 | 说明 |
| :--- | :--- |
| 结论相反 | 两条规则对同一问题给出不同答案 |
| 数据矛盾 | 两个实体属性值不一致 |
| 引用断裂 | A 引用 B，但 B 已被删除或移动 |

## AI 判断理由

> system-archivist 的判定逻辑和依据

## 误报标记

```yaml
false_alarm: false  # 人类审阅后改为 true 表示误报
reviewed_by: 
reviewed_date: 
```

> ⚠️ 若 `false_alarm: true`，system-archivist 将记录冲突特征到 `learned_patterns/`，下次不再重复告警。
