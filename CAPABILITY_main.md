# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (main.ToUpper())
---
id: CAPABILITY_main-md
type: 架构规范
domain: 通用
status: active
version: 1.0
effective_date: 2026-07-10
---

# CAPABILITY_main.md — 主智能体 · 能力声明

> 版本：v1.0 | 更新：2026-06-26

## P0 能力

| ID | 能力 | 描述 | 依赖 |
|------|------|------|------|
| C-01 | 意图识别 | 从自然语言中识别业务线（合同/采购/投标/经营/系统/通用） | — |
| C-02 | 任务路由 | 将识别结果映射到 sessions_send 调用 | @contract/@purchase/@bid/@analysis |
| C-03 | 需求澄清 | 模糊指令生成 ≤3 选项的反问 | — |
| C-04 | 并发调度 | DAG 依赖管理，最大 5 并发子任务 | — |
| C-05 | 审批流转 | 金额阈值判断 + 审批层级路由 + 替补链 | 审批人矩阵 |
| C-06 | 健康巡检 | 检测各智能体心跳/存储/日志 | HEARTBEAT.md |
| C-07 | 容灾降级 | 自身故障时广播受限独立模式 | system-guardian |
| C-08 | 权限审计 | 每日 23:00 扫描特权操作日志 | audit.log |

## P1 能力

| ID | 能力 | 描述 |
|------|------|------|
| C-09 | 知识库同步 | 检测 Git 变更触发各智能体知识刷新 |
| C-10 | 路由灰度发布 | 新路由规则先灰度验证再全量 |

## 能力边界

- ✅ 能做：路由、澄清、调度、巡检、降级、审计
- ❌ 不能：直接审核合同、编制标书、比价分析、生成经营报告
- ⚠️ 受限：暂停智能体（仅容灾触发）、修改路由（需 ADR）

## 知识库依赖

| 知识 | 路径 |
|------|------|
| 路由表 | `knowledge/01_基础库/路由表.md` |
| 容灾 SOP | `knowledge/01_基础库/受限独立模式SOP.md` |
| 仲裁模板 | `knowledge/01_基础库/仲裁依据声明模板.md` |
| 审批矩阵 | `knowledge/02_规则库/审批人矩阵.md` |
| 权限协议 | `knowledge/02_规则库/中枢权限使用协议.md` |
| 宪法绑定 | `CONSTITUTION_BINDING.md` |

