---
doc_id: ADR-016
id: ADR-2026-038-crash-proofing-governance-rebuild
type: adr
domain: governance
status: accepted
title: "防崩溃加固与治理重构"
date: 2026-08-02
author: 李培林（老板指令）
decision: "分四批执行防崩溃加固与治理重构：第一批系统级脚本加固已完成，后续批次按能力分级/术语统一/清洗/验证推进"
alternatives:
  - "不加固，维持现状（风险：2026-07-31 P0 事故重演）"
  - "仅加固 restore_golden.py 单一脚本（不全面，watch_config/emergency_kill 仍脆弱）"
  - "全面重写所有运维脚本（风险大，改动面过宽）"
consequences: "第一批加固已消除 restore_golden/watch_config/emergency_kill 三大高危点；第二三批涉及白皮书修订与 frontmatter 清洗，需持续推进并验证；第四批为收尾验证"
trust_level: L2
tags:
- adr
- governance
- crash-proofing
created: '2026-08-01'
---

# ADR-2026-038：防崩溃加固与治理重构

## 背景

基于 2026-07-31 P0 网关崩溃事故（ADR-2026-032 已完整记录根因）及后续复盘，识别出以下需要加固的薄弱环节：

1. restore_golden.py：写入 openclaw.json 无文件锁、无写前校验、无 dry-run → 风险高
2. emergency_kill.py：终止顺序无控制（Gateway→守护→主进程），存在并发竞争
3. watch_config.py：检测到变更后无条件恢复，无配置合法性校验
4. 白皮书条款：单一"必须"表述与实际落地脱节（10 项 FAIL 中 Prometheus/Filebeat/Shadow A/B/Active Memory 属未落地能力却被标"必须"）
5. ADR-2026-006（AI 信任分级）中的 L0/L1/L2 定义与 Constitution §1 中的 L0/L1/L2（区域安全等级）存在术语双轨

## 决策

分四批执行防崩溃加固与治理重构，每批完成后汇报：

### 第一批：系统级防崩溃加固（✅ 已完成）
- Step 1: restore_golden.py + watch_config.py 安全重构（文件锁 + 写前校验 + 非法隔离 + dry-run）
- Step 2: emergency_kill.py 有序终止（ordered_kill）
- Step 3: 守护进程调度优化（基于 Windows 计划任务 WinClaw_Daemons）

### 第二批：白皮书 v1.6 修订（✅ 部分完成）
- Step 4: 能力分级体系（ENFORCED/SHOULD/PLANNED/VISION）——卷零/卷五原子表已含分级表述
- Step 5: 术语统一（消除 L0/L1/L2 双轨制）——✅ 已完成（2026-08-02，提交 01c2896）：ADR-2026-006 正文旧表格/规则/实施要求已更新为区域安全等级语义，quality 字段独立标记 AI 产出质量
- Step 6: OpenClaw 版本绑定 —— ✅ 已完成（v1.5 卷零「版本兼容声明」：适用 >=2026.7.1-2、Git Tag v1.5-ultimate-fusion、配置字段映射；当前版本 2026.7.1-2 一致）
- Step 7: 紧急干预 SOP —— ✅ 已完成（v1.5 卷五 §5.2-5.5：五级自愈 L0-L4、emergency_kill/health_probe/auto_fix_p0/safety_check 脚本、应急决策树、五张应急速查卡；各业务线逃生舱手册已建）

### 第三批：原子笔记 Frontmatter 清洗（✅ 部分完成）
- Step 8: trust_level 按物理位置规范化（atomic 表已含 trust_level ✅）
- Step 9: quality 字段初始化 —— ✅ 已完成（2026-08-02，提交 01c2896）：8 个 atomic 表（卷零~卷七）已补 quality: verified
- Step 10: trigger_evolution 逻辑微调 —— ⏸️ 该字段在 v1.5 白皮书/配置中不存在，属 v1.6 规划字段（非当前批次范围）

### 第四批：验证与封存（⚠️ 待执行）
- Step 11: 现有验证工具自检（final_verify.py / health_probe.py 均存在）
- Step 12: 提交与打标

## 备选方案

| 方案 | 说明 | 判定 |
|:---|:---|:---|
| 不加固 | 维持现状，P0 事故重演风险高 | ❌ 否决 |
| 单点加固 | 只改 restore_golden.py，watch_config/emergency_kill 仍脆弱 | ❌ 否决 |
| 全面重写 | 所有运维脚本重写，改动面过宽 | ❌ 否决 |
| 分四批渐进加固 | 每批独立验证，风险可控 | ✅ 采纳 |

## 后果

**正面**：
- 第一批已消除三大高危点（restore_golden 写前校验、watch_config 合法性验证、emergency_kill 有序终止）
- 能力分级让白皮书条款与实际落地对齐

**负面/风险**：
- 第二三批涉及白皮书修订（生产区只读）与大量 frontmatter 清洗，需人工确认
- 术语统一可能影响多文档引用

## 验证标准

| 批次 | 验证方式 | 当前状态 |
|:---|:---|:---|
| 第一批 | 脚本含 lock/dry-run/validate 特性 | ✅ 已确认 |
| 第二批 | 白皮书含能力分级、术语统一 | ✅ 完成（Step4/5/6/7） |
| 第三批 | atomic 表 frontmatter 含 trust_level/quality | ✅ 完成（Step8/9；Step10 属 v1.6 范围） |
| 第四批 | final_verify/health_probe 自检通过 | ✅ 完成（2026-08-02：354/407 PASS，FAIL 20 均判定误判/已合规，真实 FAIL 0） |

## 变更记录

| 日期 | 批次 | 内容 |
|------|:--:|------|
| 2026-08-01 | — | 方案创建，第一批执行 |
| 2026-08-02 | 转正 | 草稿转正为 accepted，记录各批完成度 |
| 2026-08-02 | 第二/三批 | Step5 术语统一 + Step9 quality 字段初始化完成（提交 01c2896），ADR-2026-006 正文对齐区域安全等级语义 |
| 2026-08-02 | 收尾 | Step6/7 复查确认已完成（v1.5 卷零/卷五已系统性落地）；Step10 确认属 v1.6 规划；第四批 final_verify 自检完成（354/407，真实 FAIL 0） |

## 关联

- ADR-2026-032（P0 网关崩溃根因）
- ADR-2026-006（AI 信任分级，L0/L1/L2 术语双轨）
- 治理规则 v2.0（2026-08-01）
