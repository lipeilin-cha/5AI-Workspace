# WinClaw 知识库 Vault

> 版本：v2.0 | 创建：2026-07-24 | 治理规则：`_governance/规则/WinClaw_工作区治理规则_v2.15.md`（2026-08-01）

## 🎯 Vault 用途

C:\WinClaw_Vault 是雄安北排 & 雄安京水 AI 系统的**知识库根目录**（Vault），承载：

- **生产知识**：经审核的规则、SOP、模板、分析报告
- **草稿知识**：AI 生成的待审核知识文件
- **系统治理**：宪法、ADR、治理规则、审计日志
- **智能体运行时**：5 个核心智能体的定义、配置、脚本
- **业务数据**：合同台账、采购数据、投标记录、经营报表

## 📂 目录树全景

```
C:\WinClaw_Vault/
├── _approved/                    ✅ 生产知识 — 审核通过，全部只读
│   ├── 业务知识库/
│   │   ├── contract_mgmt/        ← 合同管理知识（模板/规则/案例）
│   │   ├── procurement/          ← 采购管理知识
│   │   ├── bidding/              ← 投标管理知识
│   │   └── finance/              ← 经营分析知识
│   ├── agents/                   ← 智能体配置文件
│   └── shared/                   ← 跨智能体共享知识
│
├── _staging/                     ✏️ 知识草稿 — AI 可写，待审核
│   ├── 业务知识库/
│   │   ├── contract_mgmt/        ← 合同类草稿
│   │   ├── procurement/          ← 采购类草稿
│   │   ├── bidding/              ← 投标类草稿
│   │   └── finance/              ← 经营类草稿
│   ├── temp/                     ← 临时文件（24h 清理）
│   └── quarantine/               ← 审核不通过隔离区
│
├── _archive/                     🧊 归档区 — 永久保留
│   └── L0_graveyard/             ← 根目录违规文件回收站
│
├── _resources/                   📎 静态资源
│   ├── images/                   ← 图片资源
│   ├── tables/                   ← 表格数据
│   └── templates/                ← 模板文件（docx/pptx）
│
├── _governance/                  🏛️ 治理区 — 仅人可修改
│   ├── ADR/                      ← 架构决策记录
│   ├── 00_知识库宪法.md          ← 知识库治理宪法
│   ├── 01_目录规范详解.md        ← 目录详细规范
│   ├── 02_文件模板库.md          ← 文件标准模板
│   └── 03_知识流转SOP.md         ← 流转操作手册
│
├── _metrics/                     📊 度量区
│   ├── daily/                    ← 每日健康指标
│   ├── weekly/                   ← 每周汇总
│   ├── monthly/                  ← 每月汇总
│   └── logs/                     ← 运行日志
│
├── _inbox/                       📥 收件箱 — 未分类输入（注：实际目录 raw_inbox/）
├── _projects/                    📁 项目区 — 跨领域协作（注：实际不存在，用 其他工作文件/）
├── memory/                       📝 记忆区 — 每日交互日志
├── _approved/                    📦 生产区 — 只读
│   ├── whitepaper/                白皮书唯一真理源
│   ├── contract_mgmt/             合同知识库
│   ├── procurement/               采购知识库
│   ├── bidding/                   投标知识库
│   ├── finance/                   经营知识库
│   └── 设计思想溯源/
│
├── 01_winclaw_core/              ⚙️ 核心运行时
│   ├── agents/                   ← 6 个核心智能体
│   │   ├── main/                 ← 主智能体
│   │   ├── contract/             ← 合同助手
│   │   ├── procurement/          ← 采购助手
│   │   ├── bid/                  ← 投标助手
│   │   ├── analysis/             ← 经营分析助手
│   │   └── system-analyst/       ← 进化引擎（审核者）
│   ├── config/
│   ├── core_kernel/
│   ├── kernel/
│   ├── scripts/                  ← 运维脚本
│   ├── skills/
│   └── templates/
│
├── winclaw-sys-fs/               🔧 系统文件系统
├── AGENTS.md                     ← 主智能体行为准则
├── SOUL.md                       ← 主智能体宪法
├── IDENTITY.md                   ← 身份定义
├── USER.md                       ← 用户画像
├── TOOLS.md                      ← 工具索引
├── MEMORY.md                     ← 长期记忆
├── HEARTBEAT.md                  ← 心跳配置
├── openclaw.json                 ← 运行时配置
└── README.md                     ← 本文件
```

## 🚀 快速导航

| 你要找... | 去这里 |
|-----------|--------|
| 知识库治理规则 | `_governance/00_知识库宪法.md` |
| 目录结构说明 | `_governance/01_目录规范详解.md` |
| 文件模板 | `_governance/02_文件模板库.md` |
| 知识流转流程 | `_governance/03_知识流转SOP.md` |
| 架构决策 | `_governance/ADR/` |
| 审核通过的知识 | `_approved/` |
| 待审核的草稿 | `_staging/` |
| 已归档的历史 | `_archive/` |
| 合同助手 | `01_winclaw_core/agents/contract/` |
| 采购助手 | `01_winclaw_core/agents/procurement/` |
| 投标助手 | `01_winclaw_core/agents/bid/` |
| 经营分析 | `01_winclaw_core/agents/analysis/` |
| 系统审核者 | `01_winclaw_core/agents/system-analyst/` |
| 运维脚本 | `01_winclaw_core/scripts/` |

## 👤 维护者

- **系统所有者**：李培林（市场经营部）
- **知识审核者**：system-analyst 智能体
- **变更审批**：仅限人（李培林）修改 `_governance/` 下文件

## 📌 核心规则速查

1. **根目录不裸放业务文件** — 自动检测并归档
2. **_approved/ 只读** — AI 不能直接写入生产区
3. **_governance/ 仅人可改** — 任何智能体写入均拒绝
4. **禁止跨域写入** — 各智能体只在自己的业务域写文件
5. **Frontmatter 强制** — 所有知识文件必须包含完整元数据
6. **命名规范** — `<类型>-<主题>-<YYYYMMDD>.md`

## 🔒 Git 版本控制

本 Vault 受 Git 版本控制，关键里程碑有对应标签。
每次重大结构变更需 `git add -A` → `git commit` → `git tag`。
