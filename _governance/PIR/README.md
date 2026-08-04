---
owner: WinClaw 主智能体
title: PIR 事后复盘库
doc_id: PIR-README
status: active
last_updated: 2026-08-04
type: post-incident-review
domain: governance
---
# PIR 事后复盘库（Post-Incident Review）

> 依据：宪章 3.B.9 —— `_governance/PIR/` 存在，有历史记录含 **5-Why 根因分析**。
> 12.B.6 —— L2 事件后 24h 内自动生成报告。

## 规范

- 每次 L2 及以上事件，24h 内生成 PIR 报告
- 报告必须含 **5-Why 根因分析**（逐层追问到系统级根因）
- 报告必须含：事件时间线 / 根因 / 影响 / 修复动作 / 预防措施 / 责任人

## 文件命名

`PIR-YYYYMMDD-<事件编号>-<简述>.md`

## 历史记录

| 编号 | 日期 | 事件 | 状态 |
|------|------|------|------|
| PIR_001 | 2026-08-04 | 配置被裁剪 12-agent→5-agent（4234B） | 进行中（见 PIR_001） |
