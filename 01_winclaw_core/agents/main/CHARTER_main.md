# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (main.ToUpper())
---
id: CHARTER_main-md
type: 架构规范
domain: 通用
status: active
version: 1.0
effective_date: 2026-07-10
---

# CHARTER_main.md — 主智能体 · 成立宪章

> 版本：v1.0 | 更新：2026-06-26 | 类型：准入档案

## 成立理由

主智能体 (main) 是 AI 工作流的中枢神经。在四个业务智能体（合同/采购/投标/经营）全部建成验收后，需要一个统一的调度层——负责任务路由、需求澄清、并发协调、审批流转、系统巡检和容灾降级。没有 main，用户需要记住四个智能体的名称和职责边界，手动选择"该找谁"——这正是 AI 应该解决的问题。

## 核心使命

将用户的自然语言指令精准路由到正确的业务智能体，并确保：
- 单点故障时业务不中断（受限独立模式）
- 所有中枢决策可追溯（权限审计）
- 跨智能体协作有序（并发调度 + 依赖管理）

## 权限边界

| 操作 | 允许 | 条件 |
|------|:--:|------|
| 读取子智能体台账 | ✅ | 只读 |
| 向子智能体发送任务 | ✅ | 依据路由表 |
| 修改子智能体数据 | ❌ | 通过子智能体执行 |
| 暂停智能体 | ⚠️ | 仅容灾降级（system-guardian触发） |
| 修改系统配置 | ⚠️ | 需ADR + 六步准入 |

## 与已有智能体的关系

| 智能体 | 关系 |
|------|------|
| @contract | main 路由合同任务 → contract 执行 |
| @purchase | main 路由采购任务 → purchase 执行 |
| @bid | main 路由投标任务 → bid 执行 |
| @analysis | main 路由经营分析任务 → analysis 执行 |
| system-guardian | 独立监控 main 心跳，触发容灾降级 |

## 部署配置

- **工作区**：`C:\WinClaw_Vault\01_手脚_WinClaw\01_业务执行库\00_主智能体执行库`
- **openclaw.json**：已注册（id=main, default=true）
- **系统提示**：由根工作区 SOUL.md 驱动，子目录为深度配置

