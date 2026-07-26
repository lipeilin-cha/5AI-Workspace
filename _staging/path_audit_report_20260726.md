# Phase 4.0 路径迁移审计报告（修正版）
**生成时间**: 2026-07-26 10:18
**扫描范围**: 462 _approved/ 文件 + 9 核心 Agent 配置目录 + wiki/

---

## 1. 扫描到的旧路径实例

### 类型 A: `D:\5AI-Workspace` 路径（9 个活跃文件）

| # | 文件 | 行数 | 性质 |
|:-:|:---|:---:|:---|
| 1 | `AGENTS.md`（根目录） | 11 | 🟡 工作区配置引用 |
| 2 | `01_winclaw_core/agents/main/AGENTS.md` | 11 | 🟡 主智能体配置文件 |
| 3 | `01_winclaw_core/agents/main/HEARTBEAT.md` | 2 | 🟡 心跳恢复指令 |
| 4 | `01_winclaw_core/agents/main/MEMORY.md` | 3 | 🟡 记忆配置 |
| 5 | `01_winclaw_core/agents/main/AGENTS_common.md` | 1 | 🟡 审计日志路径 |
| 6 | `01_winclaw_core/agents/analysis/KNOWLEDGE.md` | 3 | 🟡 台账路径（分析助手） |
| 7 | `01_winclaw_core/agents/analysis/README.md` | 3 | 🟡 台账路径（分析助手） |
| 8 | `01_winclaw_core/agents/procurement/AGENTS_common.md` | 1 | 🟡 审计日志路径 |
| 9 | `01_winclaw_core/agents/main/README.md` | 1 | 🟡 工作区引用 |
| 10 | `01_winclaw_core/agents/main/USER.md` | 1 | 🟢 `D:\4bendiku → D:\5AI` 迁移记录（历史引用，可保留） |
| — | **3 个迁移脚本** | 多个 | 🔴 `01_winclaw_core/scripts/migrate_*.ps1`（存量脚本，可保留） |

### 类型 B: `D:\4bendiku` 路径（1 个活动文件）

| # | 文件 | 行 | 旧路径 | 严重程度 |
|:-:|:---|:---:|:---|:---:|
| 1 | `_approved/procurement/02_规则库/市场行情数据源.md` | 3 | `D:\4bendiku\采购管理库\采购项目\采购台账.xlsx` 等 | 🔴 _approved 生产文件，需修复 |

### 类型 C: `_approved/` 内 Wikilinks 断链

- **586 个 wikilinks** 扫描
- **89 个断链**（11 个唯一目标）
- **典型断链目标**: `投标管理知识图谱MOC-v1.0`, `合同管理知识图谱MOC-v1.0`, `Historical_零星工程维修_CrossLink_v1.0` 等
- 所有断链均指向不存在的 MOC/CrossLink 文件

---

## 2. Broken Links 数量

**89 个断链**，分布在 10+ 个 _approved/ 文件中。典型来源：

| 源文件 | 断链数 | 典型目标 |
|:---|---:|:---|
| `合同审核-制度法规桥接表-v1.0.md` | 10+ | `Historical_*.md`, `合同管理知识图谱MOC` |
| `投标流程-制度法规桥接表-v1.0.md` | 5+ | `投标管理知识图谱MOC` |
| `KNOWLEDGE.md`（合同域） | 2+ | `合同助手对标采购v8.0差距分析` |
| 其他 _approved/ 文件 | 散落 | MOC / CrossLink / 历史文件 |

---

## 3. 与 377 孤岛的重叠度

**重叠度: 0%**

| 指标 | 数值 |
|:---|---:|
| Phase 3 孤岛 | 377 |
| 断链覆盖的孤岛 | 0 |
| 重叠比例 | **0%** |
| `#1 采购需求表` 是否由断链引起 | ❌ 否 |
| `#2 采购价格基准库` 是否由断链引起 | ❌ 否 |

### 根因分析

377 孤岛的真正原因不是断链，而是**知识图谱结构性稀疏**：
- 462 节点，仅 63 条边（平均度 0.27）
- `cognitive_mapper` 的 F1≥0.7 阈值很严格，多数文件对达不到相似度要求
- 采购需求表 Cos=1.0 是**同名不同源的文件被 GraphML 索引为两个节点**（不是链接问题）

### 断链的独立影响

89 断链是另一类问题——它们影响的是**智能体间导航**（MOC→文件），不是**语义关联**（Cosine 相似度）。这两个维度是正交的。

---

## 4. 修复后孤岛预期降幅

| 修复内容 | 孤岛降幅 | 说明 |
|:---|---:|:---|
| 替换 D:\5AI 路径 | **0%** | 路径引用不生成图拓扑边 |
| 替换 D:\4bendiku 路径 | **0%** | 路径引用不生成图拓扑边 |
| 修复 89 wikilinks | **0%** | 断链是导航层问题，非语义层 |
| | | |
| 降低 F1 阈值至 0.4 | **可能降 80%** | 这才是真正连接孤岛的方法 |
| 补充 MOC 文件 | **中等** | 提供导航骨架 |

---

## 5. 建议优先级（待人工确认）

### 🔴 立即处理（低风险，高可见收益）
- [ ] `_approved/procurement/02_规则库/市场行情数据源.md` — 替换 `D:\4bendiku` → `C:\WinClaw_Vault`
- [ ] `01_winclaw_core/agents/main/` 下 5 个文件的 `D:\5AI-Workspace` → `C:\WinClaw_Vault`
- [ ] `AGENTS.md`（根目录）+ `MEMORY.md` — 同上

### 🟡 中期（需决策）
- [ ] 创建缺失的 MOC 文件（投标/合同/经营 MOC）
- [ ] 补充 Historical_CrossLink 文件

### 🟢 远期（架构决策）
- [ ] 降低 `cognitive_mapper` 的 F1 阈值重建拓扑
- [ ] 决定 66 个 ADR 草案的终审方案

---

*Phase 4.0 path_audit · 仅扫描报告，未执行修改 · 等待人工确认 Step 4*
