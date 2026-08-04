---
doc_id: OPS-TASKS-S4U-20260804
title: 计划任务 S4U+Restart 改造记录（2026-08-04）
status: active
owner: WinClaw 主智能体
last_updated: 2026-08-04
type: ops-record
domain: governance
---

# 计划任务改造记录 · 2026-08-04

## 依据

宪章 9.B.2（任务配置为"无论用户是否登录都运行"）/ 9.B.3（任务有失败重试策略）/ 9.B.4（执行账户为当前用户，非 SYSTEM）。

## 改造前状态（实测）

- 24 个 WinClaw 计划任务全部 `LogonType=InteractiveToken`（仅用户登录会话时运行）+ 无 RestartOnFailure
- 执行账户：SID `S-1-5-21-758707524-786437707-1896295065-1001`（李培林\lipeilin，本地账户）

## 方案选型（已实测排除）

| 方案 | 结果 |
|------|------|
| S4U LogonType（schtasks /create /xml） | ❌ 拒绝访问（需管理员，webchat 未配提权） |
| S4U + 用户名（非 SID） | ❌ 本地账户不支持 S4U（"账户名与安全标识间无映射"） |
| Password LogonType（schtasks /create /ru /rp） | ✅ 可行，免管理员 |
| Register-ScheduledTask -Xml + -User/-Password | ✅ 可同时注入 RestartOnFailure |

**选定**：Password LogonType（Windows 本地账户下"无论是否登录都运行"的标准实现）+ RestartOnFailure（Count=3 / PT1M）。

## 执行步骤

1. 备份全部 24 个任务 XML → `_backup/tasks_xml_20260804/*.xml`（原始 InteractiveToken 版，可回滚）
2. Python 生成改造版 XML：`LogonType` → `Password`；`<Settings>` 注入 `<RestartOnFailure><Count>3</Count><Interval>PT1M</Interval></RestartOnFailure>`
   - ⚠️ 子元素顺序必须 `<Count>` 在 `<Interval>` 前（Task Scheduler XSD 要求，反了会被静默丢弃）
   - ⚠️ 源 XML 为 UTF-16 BOM，需按编码解码后处理，输出 UTF-8
3. `Register-ScheduledTask -TaskName <t> -Xml <xml> -User lipeilin -Password *** -Force` 批量注册 24 个任务

## 改造后状态（独立复核 24/24）

| 指标 | 值 |
|------|-----|
| LogonType | `Password`（无论是否登录都运行）✅ 9.B.2 |
| RestartCount | `3` ✅ 9.B.3 |
| RestartInterval | `PT1M`（2 个任务保留原 PT5M：KnowledgeMap、Par2Check） |
| 执行账户 | 当前用户 SID（非 SYSTEM）✅ 9.B.4 |

## 功能验证

`schtasks /run /tn WinClaw-Heartbeat` → 上次结果 `0`（成功），Password 模式无登录会话可正常执行。

## 安全说明

- 密码以加密形式存储于 Windows 凭据库（任务计划系统加密），非明文落盘
- 用户提供密码仅用于本次注册，不写入任何配置/文档/日志
- 原始 XML 备份保留于 `_backup/tasks_xml_20260804/`，回滚命令：
  ```powershell
  schtasks /create /tn <task> /xml <原xml路径> /f
  ```

## 后续建议

- WatchConfig 守护进程现为 Password 模式，即使无登录会话也会每 5 分钟拉起 → 配合 PIR 预防措施 B（守护进程恢复策略改指数退避重试），可显著提升配置自愈可靠性
- 建议治理层在 PIR-20260804-01 审批中确认本次改造为预防措施 C（操作纪律）的落地补充
