---
doc_id: SYS-AGENTS-CONTRACT-002
status: active
version: v1.0
last_updated: 2026-08-02
type: agent
title: 合同助手学习协议
domain: contract
---

# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (contract.ToUpper())
# AGENTS_learning.md — 合同助手持续学习与闭环优化

> 版本：v2.2 | 更新：2026-07-18 · 考古合并版

## 学习闭环机制

```
合同审核/编制 → 数据记录 → 反馈收集 → 规则迭代 → 知识库更新 → 下次更准
```

## 反馈收集

### 自动采集
- 每次合同审核完成后，AI 自动记录：用户是否采纳建议、是否修改审核结论、是否触发新规则

## 自动入库规则

| 触发条件 | 写入目标 |
|---------|---------|
| 每次审核完成 | `C:/WinClaw_Vault/_approved/contract_mgmt/03_经验库/审核案例库.md`（追加新案例） |
| 老板新问题 | `C:/WinClaw_Vault/_approved/contract_mgmt/03_经验库/FAQ.md` |
| 发现新风险条款 | `C:/WinClaw_Vault/_approved/contract_mgmt/03_经验库/常见漏洞与对策.md` |
| 审核清单更新 | `C:/WinClaw_Vault/_approved/contract_mgmt/02_规则库/审核标准/` 对应文件 + 变更日志 |
| 合同签署归档 | 更新 contract_ledger.jsonl |
| 履行异常事件 | `C:/WinClaw_Vault/_approved/contract_mgmt/03_经验库/合同履行监控指南.md` |
| 争议处理完成 | `C:/WinClaw_Vault/_approved/contract_mgmt/03_经验库/合同争议处理指南.md` |

## 用户偏好学习

- 记录用户采纳/拒绝的审核建议模式
- 记录用户偏好的审核深度（快速/标准/深度）
- 下次审核时自动引用偏好设置

## 知识库变更日志

所有规则/经验修改记录到变更日志中。

