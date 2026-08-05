---
doc_id: GOV-ACTIVE-README
type: index
title: 系统建设知识·在用区
domain: governance
owner: 李培林
status: active
created: 2026-08-05
---
# 01_在用/ —— 系统建设知识·在用区

> 依据：ADR-2026-041（2026-08-05 批准）+ 老板三分法决策

## 判断标准（入区条件）

当前**正在使用、引用、执行**的系统建设知识：

1. 被现行流程/文档引用（MOC、AGENTS、脚本、巡检）
2. 正在执行中的规则（如 v2.16 治理规则、Constitution）
3. 当前有效版本（如白皮书 v1.5 正本、现行 ADR）

## 子目录

| 子目录 | 内容 |
|---|---|
| `规则/` | 现行治理规则（v2.15 等）|
| `ADR/` | 当前有效 ADR（ADR-2026-001~041）|
| `PIR/` | 事后复盘报告 |
| `whitepaper/` | 白皮书正本（v1.5 + atomic，批 4 迁入）|
| `specs/` | 治理规范 |
| （根级） | Constitution.md、Security_Policy.json、治理中枢 MOC.md |

## 规则

- 新版本发布 → 旧版本移 `02_过时/`，此处只留现行版
- 被取代且无引用 → 移 `02_过时/`；暂不用但未来有价值 → `03_暂未使用/`
