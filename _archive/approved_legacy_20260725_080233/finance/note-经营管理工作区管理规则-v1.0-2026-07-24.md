---
id: finance-经营管理工作区管理规则-v1.0
title: 经营管理工作区管理规则-v1.0
type: note
status: approved
owner: analysis
created: 2026-07-24
updated: 2026-07-24
tags: ["finance", "基础库"]
related: []
reviewed_by: system-analyst
reviewed_date: 2026-07-24
---


# 经营分析工作区管理规则-v1.0

> 版本：v1.0 | 编制：2026-06-26 | 适用范围：经营分析助手工作区

---

## 一、总则

本文档是经营分析助手工作区的**最高管理规则**，适用于所有文件的接收、存储、整理和归档。经营分析助手、主智能体、其他协作智能体均须遵守本规则。

**铁律**：文件必须放到最合适的目录。根目录不裸放业务文件。不创建不必要的子目录。

---

## 二、Obsidian + Git + WinClaw 三层架构

经营分析助手的知识管理遵循三层架构：

| 层 | 路径 | 角色 | 规则 |
|:--:|------|------|------|
| ✅ 生产区 | `00_大脑_Obsidian/_approved/业务知识库/经营分析/` | WinClaw **只读引用** | AI 禁止直接写入 |
| ✏️ 缓冲区 | `00_大脑_Obsidian/_staging/analysis/` | AI 产出草稿 | AI 只能写这里，人工确认后移入 _approved |
| 🧊 归档区 | `经营分析执行库/archive/` | 历史冻结 | 过期/退役数据自动移入 |

```
数据流向：
AI 产出 → _staging/analysis/ → 👤人工确认 → _approved/ 或 archive/
                                    ↓
                              WinClaw 只读引用
```

---

## 三、工作区目录结构

```
04_经营分析执行库/
├── 经营助手-SOUL-v1.0.md              # 宪法（只读给 AI）
├── 经营助手-IDENTITY-v1.0.md          # 身份
├── 经营助手-USER-v1.0.md              # 用户画像
├── 经营助手-TOOLS-v1.0.md             # 工具配置
├── 经营助手-HEARTBEAT-v1.0.md         # 心跳任务
├── 经营助手-MEMORY-v1.0.md            # 长期记忆
├── 经营助手-KNOWLEDGE-v1.0.md         # 知识索引
├── 经营助手-AGENTS-v1.0.md            # 五阶段流程
├── 经营助手-AGENTS_common-v1.0.md     # 共享规则
├── 经营助手-AGENTS_learning-v1.0.md   # 学习记录
├── 经营助手-README-v1.0.md            # 入口文档
├── 经营助手-params.default-v1.0.json  # 模型参数
├── knowledge/                         # 知识库（28文件）
│   ├── 01_基础库/     9 文件
│   ├── 02_规则库/    12 文件
│   └── 03_经验库/     7 文件
├── cross_index/                       # 跨智能体索引
│   ├── heartbeat-log.md               # 心跳日志
│   └── inconsistencies.md             # 数据差异记录
├── memory/                            # 每日日志
└── archive/                           # 历史归档
```

---

## 四、7问决策树——文件放哪里

收到或产出任何文件，按顺序问自己 7 个问题：

| # | 问题 | 是 → | 否 → |
|:--:|------|------|------|
| Q1 | 这是经营分析助手的核心配置吗？（SOUL/IDENTITY/AGENTS等） | 放根目录，命名 `经营助手-{功能}-v1.0.*` | → Q2 |
| Q2 | 这是知识库文件吗？（规则/模板/案例/数据字典等） | 按类别放入 `knowledge/` 对应子目录 | → Q3 |
| Q3 | 这是跨智能体共享的索引/日志吗？ | 放入 `cross_index/` | → Q4 |
| Q4 | 这是AI刚产出的分析报告/仪表盘，尚待确认吗？ | 放入 `_staging/analysis/`（Obsidian缓冲区） | → Q5 |
| Q5 | 这是经营分析助手的每日日志吗？ | 放入 `memory/YYYY-MM-DD.md` | → Q6 |
| Q6 | 这是已过期/已确认无用的历史数据吗？ | 放入 `archive/` | → Q7 |
| Q7 | 这是外部传入的原始数据文件吗？（Excel/CSV等） | 先转 Markdown，再按 Q2 判断 | 请示老板 |

---

## 五、文件命名规范

### 配置文件

```
格式：经营助手-{功能}-v{版本号}.{扩展名}
示例：经营助手-SOUL-v1.0.md
     经营助手-AGENTS-v1.0.md
     经营助手-params.default-v1.0.json
```

### 知识库文件

```
格式：{主题}.md（无版本号）
示例：KPI指标体系.md
     数据纠错与清洗规则.md
     经营改善案例.md
```

### 分析报告

```
格式：{报告类型}_[{日期}].md
示例：weekly_report_2026-06-26.md
     monthly_report_2026-06.md
     KPI仪表盘_2026-06-26.md
     跨库校验_2026-06-26.md
```

### 共享数据

```
格式：{数据域}_ledger.jsonl
示例：contract_ledger.jsonl
     procurement_ledger.jsonl
     bid_ledger.jsonl
```

---

## 六、格式规范

| 规则 | 要求 |
|------|------|
| 默认格式 | Markdown (.md) |
| 结构化数据 | JSONL (.jsonl) |
| 表格数据 | CSV (.csv) 或 Markdown 表格 |
| 禁止格式 | .doc/.docx/.xlsx/.pdf（知识库不接受二进制） |
| 转换规则 | 外部传入的二进制文件 → 先转 Markdown 再入库 |
| 编码 | UTF-8 without BOM |
| 行尾 | LF（Unix 风格） |

---

## 七、流程规则

### 7.1 AI 产出流程

```
AI 产出文件
    ↓
判断类型（按 Q1-Q7 决策树）
    ↓
写入对应目录
    ↓
记录到 memory/YYYY-MM-DD.md
    ↓
更新 KNOWLEDGE.md（如是知识库文件）
```

### 7.2 知识库新增流程

```
新知识 → knowledge/ 对应子目录
    ↓
更新 KNOWLEDGE.md 文件清单
    ↓
如有跨智能体影响 → 更新 cross_index/
```

### 7.3 清理流程

```
每月 1 日检查：
├── 是否有超过 30 天未更新的知识库文件？
├── memory/ 是否有超过 30 天的日志？
├── 是否有重复/冗余文件？
└── cross_index/ 索引是否与实际一致？
```

---

## 八、整理规则

### 8.1 必清项

| 问题 | 动作 |
|------|------|
| 空目录 | 直接删除 |
| 空文件（0 字节） | 直接删除 |
| 非标准格式 | 转换或删除 |
| 重复文件 | 保留最新，删除旧版 |
| 旧版本配置文件 | 移入 archive/ |

### 8.2 不清理项

| 文件 | 原因 |
|------|------|
| KNOWLEDGE.md | 知识索引，必须保持更新 |
| MEMORY.md | 长期记忆 |
| 每日日志 | 保留 30 天后归档 |
| cross_index/ | 跨智能体状态 |

### 8.3 整理频率

| 频率 | 动作 |
|------|------|
| 每次产出后 | 记录日志 + 更新索引 |
| 每日 | Heartbeat 自动检查 |
| 每周日 | 整理 memory/，更新 MEMORY.md |
| 每月 1 日 | 全面清理 + 归档 |

---

## 九、版本追溯

引用任何规则/模板/标准时，必须附加版本号，格式：规则名 vX.Y (YYYY-MM-DD)。
