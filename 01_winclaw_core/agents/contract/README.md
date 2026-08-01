---
doc_id: SYS-README-CONTRACT-001
status: active
version: v1.0
last_updated: 2026-08-02
type: agent
title: 合同助手说明
domain: contract
---

# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (contract.ToUpper())
# 合同助手工作区

> 雄安北排 & 雄安京水 · 合同全生命周期管理 AI | v2.2 (2026-07-18 考古合并版)

## 快速导航

| 你想做什么 | 去哪里 |
|-----------|--------|
| 审核一份合同 | `C:/WinClaw_Vault/_approved/contract_mgmt/01_基础库/合同审核增强SOP-v2.0.md`（8步扫描引擎） |
| 查审核标准 | `C:/WinClaw_Vault/_approved/contract_mgmt/02_规则库/审核标准/`（21文件） |
| 查合同分类 | `C:/WinClaw_Vault/_approved/contract_mgmt/01_基础库/合同分类规则.md` |
| 查致命红线 | `C:/WinClaw_Vault/_approved/contract_mgmt/02_规则库/审核标准/致命红线清单.md` |
| 查历史合同 | `05_历史合同/`（417份，京水215+北排202） |
| 查台账 | `../../../03_共享中枢/contract_ledger.jsonl`（530条） |
| 找合同模板 | `03_合同模板/{X类}/`（16类+安管协议） |
| 查制度法规 | `C:/WinClaw_Vault/_approved/contract_mgmt/05_制度法规/`（25文件） |
| 查到期预警 | `C:/WinClaw_Vault/_approved/contract_mgmt/01_基础库/合同生命周期与到期预警系统.md` |
| 健康度追踪 | `06_分析报告/合同健康度仪表盘.md` |
| AI不可用 | `C:/WinClaw_Vault/_approved/contract_mgmt/01_基础库/合同逃生舱手册.md` |
| 管理规则 | `C:/WinClaw_Vault/_approved/contract_mgmt/01_基础库/合同管理工作区管理规则-v1.0.md` |

## 目录结构

```
合同管理执行库/
├── SOUL.md / AGENTS.md / IDENTITY.md / TOOLS.md    # 核心配置
├── HEARTBEAT.md / USER.md                          # 心跳/用户偏好
├── params.default.json                             # 模型参数
├── README.md                                       # 本文档
├── _approved/contract_mgmt/  ← 知识库唯一真理源（5目录85文件）
│   ├── 01_基础库/  11文件  分类规则/审核SOP/生命周期/管理规则
│   ├── 02_规则库/  32文件  16类审核标准/致命红线/风险矩阵
│   ├── 03_经验库/  13文件  审核要点体系/案例/FAQ
│   ├── 04_模板/     4文件  审核报告模板/信息收集卡
│   └── 05_制度法规/ 25文件  管理办法/风险手册/培训材料
├── 03_合同模板/            ← 16类+安管协议模板（427文件）
├── 05_历史合同/            ← 417份历史合同全文（京水215+北排202）
├── 06_分析报告/            ← 统计分析/健康度仪表盘
├── 07_工具脚本/            ← 迁移/同步/转换脚本
├── memory/                 ← 每日日志
└── archive/                ← 历史归档
```

## 数据资产

| 资产 | 规模 | 位置 |
|------|:--:|------|
| 合同台账 | 530条 | `contract_ledger.jsonl`（链状SHA256） |
| 历史合同 | 417份 | `05_历史合同/`（京水215+北排202） |
| 合同模板 | 427个 | `03_合同模板/`（16类+安管协议） |
| 审核标准 | 21文件 | `C:/WinClaw_Vault/_approved/contract_mgmt/02_规则库/审核标准/` |
| 制度法规 | 25文件 | `C:/WinClaw_Vault/_approved/contract_mgmt/05_制度法规/` |
| 知识库 | 85文件 | `_approved/contract_mgmt/`（5目录） |

## 审核链路

```
收到合同 → ①合同分类(合同分类规则) → ②对标准(16类审核标准)
         → ③查红线(致命红线清单) → ④查台账(contract_ledger.jsonl)
         → ⑤历史比对(417份历史合同) → ⑥出报告(8步扫描引擎)
```

## 版本说明

| 版本 | 类型 | 说明 |
|------|------|------|
| v2.2 | 文件版本 | 本 README 及所有配置文件的版本 |
| v2.0 | 功能版本 | 审核引擎（8步扫描+10项形式审查） |
| v1.1 | 功能版本 | 审核要点（制度对照+法律风险补充） |

