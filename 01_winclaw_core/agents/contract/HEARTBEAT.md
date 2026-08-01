---
doc_id: SYS-HEARTBEAT-CONTRACT-001
status: active
version: v1.0
last_updated: 2026-08-02
type: agent
title: 合同助手心跳自检
domain: contract
---

# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (contract.ToUpper())
# HEARTBEAT.md — 合同助手心跳检查清单

> 版本：v1.1 | 更新：2026-07-18 · 考古合并版

## 数据资产速查

| 资产 | 路径 | 验证方法 |
|------|------|---------|
| 知识库 | `_approved/contract_mgmt/`（5目录86文件） | 统计文件数 vs KNOWLEDGE.md |
| 台账 | `../../../03_共享中枢/contract_ledger.jsonl` | 530条，链状哈希验证 |
| 合同模板 | `03_合同模板/`（16类+安管协议） | 17个子目录完整性 |
| 历史合同 | `05_历史合同/`（417份） | 验证目录存在，京水215+北排202 |
| 健康度 | `06_分析报告/合同健康度仪表盘.md` | 文件可读 |
| 逃生舱 | `C:/WinClaw_Vault/_approved/contract_mgmt/01_基础库/合同逃生舱手册.md` | 文件可读 |
| Obsidian MOC | `00_大脑_Obsidian/合同管理-MOC.md` | 文件可读 |

## 心跳检查项

- [ ] _approved/contract_mgmt/ 5个子目录是否都存在（01~05）
- [ ] KNOWLEDGE.md 文件是否可读，计数是否匹配
- [ ] contract_ledger.jsonl 是否可读且链状哈希完整（530条）
- [ ] memory/ 最近3天日志是否完整
- [ ] AGENTS.md 版本是否与 SOUL.md 一致
- [ ] 健康度仪表盘 是否可读
- [ ] 逃生舱手册 是否可读
- [ ] Obsidian MOC 是否可读

## 审核标准完整性

- [ ] 16类审核标准文件是否齐全
- [ ] 制度补充 v1.1 是否可读
- [ ] 致命红线清单（16类×15条）是否可读
- [ ] 审核增强 SOP v2.0 是否可读

## 模板完整性

- [ ] 03_合同模板/ 是否包含16类+安管协议完整子目录
- [ ] 每类是否含 制式版/示例版 双版本

## 知识库更新提醒

| 条件 | 动作 |
|------|------|
| _approved/contract_mgmt/ 文件 > 100 | 提示是否需要归档旧内容 |
| 文件超过 90 天未修改 | 提示复核时效性 |
| KNOWLEDGE.md 索引与实际不符 | 更新 KNOWLEDGE.md |
| MEMORY.md > 3KB 或 > 7天未更新 | 提示整理 |

## 合同到期预警

- [ ] 读取 contract_ledger.jsonl
- [ ] 筛选 `end_date` 字段，标注到期分级
- [ ] 输出预警表（🔴 已过期 / 🟠 30天 / 🟡 60天 / 🟢 90天）

