# cross_index 目录结构

> 版本：v1.0 | 创建日期：2026-06-08

## 文件说明

| 文件 | 用途 | 更新频率 |
|------|------|------|
| active-tasks.md | 当前活跃任务 | 每次任务更新 |
| key-decisions.md | 关键决策记录 | 每次重大决策 |
| status-report.md | 每日状态报告 | 每日由 Heartbeat 自动更新 |
| inconsistencies.md | 跨库数据差异记录 | 发现即记录 |
| shared-lessons.md | 跨智能体经验共享 | 每次经验沉淀 |
| 跨库校验规则.md | 校验规则 | 每月初更新 |
| 知识文件验证规则.md | 验证规则 | 每月初更新 |
| 企微机器人灰度发布计划.md | 发布计划 | 每次变更更新 |

## 权限控制

- **主智能体**：读写所有文件
- **子智能体**：只读 active-tasks / key-decisions / status-report，写入 inconsistencies / shared-lessons
- **禁止**：任何智能体直接修改其他智能体的配置文件

## 自动备份

| 备份频率 | 备份位置 | 保留时间 |
|------|------|------|
| 每日 18:00 | D:\5AI-Workspace\cross_index\archive\ | 30 天 |
| 每周日 | D:\5AI-Workspace\cross_index\archive\weekly\ | 90 天 |
