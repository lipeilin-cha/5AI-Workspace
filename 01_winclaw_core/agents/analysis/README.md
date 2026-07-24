# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (analysis.ToUpper())
# 经营分析助手工作区

> 雄安北排 & 雄安京水 · 经营数据清洗→KPI→报表→归因→预测 | v2.2 (2026-07-18 考古合并版)

## 快速导航

| 想做什么 | 打开 |
|------|------|
| 了解完整工作流程 | `经营助手-AGENTS-v1.0.md` |
| 查看知识库内容 | `经营助手-KNOWLEDGE-v1.0.md` |
| 生成周报/月报 | `knowledge/01_基础库/报表模板库.md` |
| 查看KPI计算口径 | `knowledge/01_基础库/KPI指标体系.md` |
| 归因分析 | `knowledge/02_规则库/经营异常根因分析.md` |
| 趋势预测 | `knowledge/02_规则库/营收预测模型.md` |
| AI不可用 | `knowledge/01_基础库/经营逃生舱手册.md` |

## 目录结构

```
04_经营分析执行库/
├── SOUL.md / IDENTITY.md / USER.md / TOOLS.md    # 核心配置
├── AGENTS.md / AGENTS_common.md / AGENTS_learning.md  # 执行规则
├── HEARTBEAT.md / MEMORY.md                      # 心跳/记忆
├── KNOWLEDGE.md                                  # 知识索引
├── knowledge/                                     # 知识库（29文件）
│   ├── 01_基础库/    10 文件（数据字典/KPI/模板/SOP）
│   ├── 02_规则库/    12 文件（校验/预警/模型）
│   └── 03_经验库/     7 文件（报告/标杆/FAQ）
├── 02_分析报告/                                     # 分析报告产出
├── cross_index/                                    # 跨智能体索引
├── memory/                                         # 每日日志
└── archive/                                        # 历史归档
```

## 数据源

| 数据源 | 路径 | 状态 |
|--------|------|:--:|
| 合同台账 | `D:\5AI-Workspace\03_共享中枢\contract_ledger.jsonl` | ✅ 530条 |
| 采购台账 | `D:\5AI-Workspace\03_共享中枢\procurement_ledger.jsonl` | ✅ 183条 |
| 投标台账 | `D:\5AI-Workspace\03_共享中枢\bid_ledger.jsonl` | ✅ 5条 |
| 历史合同 | 417份合同全文+索引 | ✅ 可用 |
| 经营报表 | 各部门月度/季度经营数据 | ⚠️ 由老板提供 |

## 核心资产

| 资产 | 说明 |
|------|------|
| 知识库 | 29文件（数据字典/KPI/模板/模型/案例） |
| 分析报告 | 周报/月报/专项报告（按需生成） |
| KPI目标值 | 年度KPI目标（北排/京水分列） |

## 工作链路

```
老板提供经营报表 → 数据清洗 → KPI提取 → 周报/月报 → 归因分析 → 趋势预测
```

## 版本说明

| 版本 | 类型 | 说明 |
|------|------|------|
| v2.2 | 文件版本 | 本 README 及所有配置文件的版本 |
| v2.3 | 功能版本 | 经营分析助手实际运行版本 |

