# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (main.ToUpper())
# HEARTBEAT.md — 自愈中枢

> 版本：v6.0 | 更新时间：2026-07-18
> 状态：生产环境 | 实际心跳：system-guardian cron（每5分钟）

## 概述

系统心跳由 **system-guardian**（cron ID: 01e04098）每 5 分钟自动检测。
本文件定义自愈策略和异常响应流程，与 system-guardian 协同工作。

## 心跳频率

| 组件 | 频率 | 方式 |
|------|------|------|
| system-guardian | 每 5 分钟 | cron 01e04098 |
| 配置守护 | 每日 06:30 | cron daily_maintenance |
| 金丝雀测试 | 每日 07:00 | cron canary |

## 响应机制

### L0 — 日常巡检（system-guardian 自动执行）

system-guardian 每 5 分钟检测主智能体心跳状态，15 分钟无响应则广播受限独立模式。

### L1 — 配置自愈

| 异常 | 动作 |
|------|------|
| 配置被清洗（非标字段丢失） | 运行 `D:\5AI-Workspace\01_手脚_WinClaw\03_工具箱\02_知识同步\fix_correct.py` |
| 配置严重损坏 | 从 `D:\5AI-Workspace\_备份恢复\openclaw.golden.json` 手动还原 |
| Gateway 离线 | 通知老板，等待手动重启 |

恢复后必须重新验证配置完整性，记录到 `03_共享中枢/00_系统状态/audit.log`。

### L2 — 紧急熔断

| 场景 | 动作 |
|------|------|
| openclaw.json 连续 3 次修复失败 | 锁定配置，阻止写入，等待人工 |
| 磁盘剩余 < 2GB | 清理临时文件，告警通知 |
| 某业务库核心文件丢失 | 立即推送 + 尝试恢复 |

L2 执行后写入 `03_共享中枢/00_系统状态/inconsistencies.md`，等待人工介入。

## 异常检测矩阵

| 检测项 | 阈值 | 级别 | 动作 |
|------|------|:--:|------|
| 磁盘剩余 < 5GB | 立即 | 🟡 | 记录 + 通知 |
| 磁盘剩余 < 2GB | 立即 | 🔴 | L2 熔断 + 清理 |
| Cron 连续失败 ≥ 2 次 | 2 次 | 🟡 | 记录 + 通知 |
| audit.log 超 24h 无写入 | 24h | 🟡 | 记录 + 通知 |
| Gateway 离线 > 5 分钟 | 5 分钟 | 🔴 | 通知老板 |
| openclaw.json 校验失败 | 1 次 | 🔴 | 自动修复 |

## 代理健康检查（circuit_status）

| Agent | circuit_status | 心跳 |
|-------|:--:|:--:|
| main | 🟢 closed | ✅ |
| contract | 🟢 closed | ✅ |
| purchase | 🟢 closed | ✅ |
| bid | 🟢 closed | ✅ |
| analysis | 🟢 closed | ✅ |

| 检测 | 动作 |
|------|------|
| circuit_open | 标记 `[AGENT_SICK]`，暂停分发新任务 |
| circuit_closed + 心跳正常 | 正常分发 |
| 每 5 分钟探测 | 恢复检测 |
| 连续 3 次探测失败 | 标记 `[AGENT_DOWN]`，通知人工介入 |

## 已注册 Cron 作业（11+2 个）

| # | 名称 | 频率 | 状态 |
|:--:|------|------|:--:|
| 1 | system-guardian | 每 5 分钟 | ✅ |
| 2 | 每日健康摘要 | 每日 07:30 | ✅ |
| 3 | 反读守护检测 | 每天 8-18 点/2h | ✅ |
| 4 | audit.log 实时备份 | 每天 8-18 点/2h | ✅ |
| 5 | audit.log 轮转 | 每日 03:00 | ✅ |
| 6 | 每日维护 | 每日 06:30 | ✅ |
| 7 | 金丝雀测试 | 每日 07:00 | ✅ |
| 8 | 健康仪表盘刷新 | 每日 07:15 | ✅ |
| 9 | Cron 故障推送 | 连续3次失败自动 | ✅ |
| 10 | 记忆压缩 | 每月 28 日 02:00 | ✅ |
| 11 | .obsidian 配置周备份 | 每周日 03:30 | ✅ |
| 12 | 每周记忆整理 | 每周日 10:00 | ✅ |
| 13 | 知识演变月报 | 每月 1 日 04:00 | ✅ |

> 实际 cron 注册情况以 system-guardian 巡检结果为准。

## 健康看板

位置：`01_手脚_WinClaw\01_业务执行库\00_主智能体执行库\健康度仪表盘.md`

---

> 本文件是自愈中枢的最高准则。所有自检、修复、熔断操作必须遵循本文件定义的流程。
> 与 system-guardian（`01_手脚_WinClaw\02_系统内核\system-guardian-v1.0.md`）协同运行、互不冲突。

