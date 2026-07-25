# WinClaw v1.4 生长型知识库补强清单（最终版）

**代号：智慧生态（The Intelligent Ecosystem）**
**基准版本：** v1.3 Eternal（Commit `b766fa6`）
**核心隐喻：** 播种（Raw）→ 生长（Wiki）→ 开花（Synthesis）→ 修剪（Prune）→ 度量（Measure）→ 遗忘（Forget）
**存量处理原则：** 增量合规，存量渐进（ID-Type 不一致问题不主动修补，仅在文件被引用或修改时顺势修正）
**执行原则：** 脚本先行验证 → 宪法修订确认 → 系统正式启用（零空窗期）

---

## 理论底座

### DIKW 金字塔（知识分级的理论依据）

| 层级 | 对应目录 | 说明 |
|:---|:---|:---|
| Data（原始数据） | `raw_inbox/` | 未经加工的原始素材 |
| Information（结构化信息） | `_staging/` | 初步清洗、待审核 |
| Knowledge（显性知识） | `_approved/` | 经 ADR 确认、可复用 |
| Wisdom（隐性智慧） | `wiki/syntheses/` | 跨域整合、具备预测能力 |

### Zettelkasten 卡片盒笔记法（连接即生长）

> 每次有新想法，写一张卡片。这张卡片必须和已有的卡片建立连接。连接本身，就是生长的开始。

- `relates` 字段的本质是"知识连接的自然生长"，而非单纯的合规要求
- 每新增一个文件，必须建立至少 2 条双向链接
- 孤立文件（无任何链接）超过 30 天，自动降级 `trust_level` 至 L0

### CODE 四步法（知识流转的操作框架）

| 步骤 | 含义 | WinClaw 对应 |
|:---|:---|:---|
| Capture（捕捉） | 收集原始素材 | `raw_inbox/` |
| Organize（组织） | 结构化归类 | `_staging/` → `_approved/` |
| Distill（提炼） | 压缩为可执行知识 | `wiki/syntheses/` |
| Express（表达） | 输出为答案/决策 | `outputs/qa/` |

---

## 第一部分：宪法修订（Constitutional Amendments）

*修改文件：`_governance/00_知识库宪法.md`*

### 1.1 §1.2 四层治理（增补 DIKW 注解）

在原 §1.2 末尾增加：

> 本宪法管理的知识资产遵循 DIKW 金字塔模型：
> - **Data (Raw)**：`raw_inbox/` 中的原始素材，仅新增、不修改、不删除
> - **Information (Staged)**：`_staging/` 中经过初步清洗但未验证的数据
> - **Knowledge (Approved)**：`_approved/` 中经 ADR 确认、可复用的显性知识（当前核心层）
> - **Wisdom (Synthesized)**：`wiki/syntheses/` 中跨领域整合、具备预测能力的隐性知识（v1.4 重点）

### 1.2 §2.1.1 原子化原则（增补 Zettelkasten 注解）

在原条款末尾增加：

> 依据卢曼卡片盒笔记法（Zettelkasten），`relates` 字段的本质是"知识连接的自然生长"。Agent 在创建或修改文件时，必须探寻关联性——"这与已有的什么知识有关？"连接产生智慧，孤立即熵增。关联从第一天就要建立，而非等"准备好"。

### 1.3 §2.1.7 知识可信度治理（新增条款）

> **§2.1.7 知识可信度治理（Epistemic Governance）**
>
> 为防止错误沿链接扩散（Error Propagation），所有 `_approved/` 文件必须：
>
> **1. 区分认知类型（epistemic_type）**：
> - `fact`：有来源支撑的硬事实（法规条文、统计数据）
> - `interpretation`：AI 或人类的解释性总结（最佳实践、经验判断）
> - `speculation`：推测性判断，需带 `confidence < 0.5`
> - `question`：待解问题，进入 `wiki/questions/`
>
> **2. 携带置信度（confidence）**：
> - `confidence`（0-1 浮点数）：动态计算，非静态标签
> - `evidence_count`：支持来源数量
> - `last_verified`：最后确认日期
> - `confidence_decay`：衰减速度（`slow`/`normal`/`fast`）
>
> **3. 显式取代机制**：
> - 当新知识取代旧知识时，旧文件标记 `status: outdated` 和 `superseded_by: <新文件ID>`
> - 旧版本保留但降级，不删除（审计可追溯）
>
> **4. 保留分歧**：
> - 当多源信息矛盾时，不强行合并
> - 两份文件都保留，均标记 `has_conflict: true`
> - 由冲突解决 SOP 处理（见 §2.1.10）
>
> **5. 推断标注**：
> - AI 生成的内容若无可追溯来源，必须标记为 `epistemic_type: speculation`
> - 且 `confidence < 0.5`，不得用于关键决策支撑

### 1.4 §2.1.8 知识生命周期状态机（新增条款）

> **§2.1.8 知识生命周期状态机（Lifecycle State Machine）**
>
> 每个知识文件在 Frontmatter 中维护 `lifecycle_state` 字段，状态流转如下：
>
> ```
> draft → review → published ⇄ maintained → expired → deprecated → archived
> ```
>
> | 状态 | 含义 | 触发条件 |
> |:---|:---|:---|
> | `draft` | 草稿 | 文件在 `_staging/` 中 |
> | `review` | 评审中 | 等待 ADR 评审 |
> | `published` | 正式生效 | 通过 ADR，进入 `_approved/`，`trust_level: L1` |
> | `maintained` | 活跃维护 | 定期复核通过（默认每 180 天） |
> | `expired` | 已过期 | 超过 `expiry_date`，自动降级 `trust_level: L2` |
> | `deprecated` | 已废弃 | 被新知识取代，标记 `superseded_by` |
> | `archived` | 已归档 | 确认无用，移入 `_archive/` |
>
> **状态流转必须记录时间戳**，形成审计轨迹。

### 1.5 §2.1.9 时效性与替代链（新增条款）

> **§2.1.9 时效性与替代链（Expiry & Supersession）**
>
> **1. 有效期分级**：
> | 知识类型 | 默认有效期 | 依据 |
> |:---|:---|:---|
> | `type: reg`（法规/制度） | 180 天 | 法律法规更新频繁 |
> | `type: rule`（规则/标准） | 365 天 | 业务规则相对稳定 |
> | `type: case`（案例/经验） | 730 天 | 历史经验长期有效 |
> | `type: template`（模板） | 365 天 | 格式可能随流程变化 |
> | `type: entity`（实体档案） | 永久 | 除非主体注销 |
>
> **2. 过期预警**：
> - `expiry_date` 前 30 天：推送复审提醒至对应业务域 Owner
> - `expiry_date` 当天：自动降级 `trust_level: L2`
> - 超过 `expiry_date` 90 天未复审：自动移入 `_archive/expired/`
>
> **3. 替代关系链**：
> - 新知识发布时，必须在 Frontmatter 中声明 `supersedes: <旧文件ID>`
> - 旧文件自动标记 `superseded_by: <新文件ID>` 并流转至 `deprecated`
> - 替代链可多层嵌套（v1 → v2 → v3），形成版本演进轨迹

### 1.6 §2.1.10 冲突检测与解决（新增条款）

> **§2.1.10 冲突检测与解决（Conflict Resolution）**
>
> **1. 冲突类型定义**：
> | 类型 | 描述 | 示例 |
> |:---|:---|:---|
> | 语义冲突 | 两份知识对同一问题给出矛盾结论 | 新旧规则未及时同步 |
> | 结构冲突 | 新旧知识尝试占用同一 ID | ID 命名不规范或重复分配 |
> | 时序冲突 | 新知识生效日期早于旧知识 | 数据录入错误或版本管理混乱 |
> | 事实冲突 | 两份知识引用同一来源但得出不同结论 | 对法规/数据的解释不同 |
>
> **2. 检测机制**：
> - `conflict_detector.py` 在每次文件入库后扫描
> - 检测到冲突时，标记两份文件 `has_conflict: true`
> - 生成 `_staging/conflict_report_<date>.md`
>
> **3. 解决原则（v1.4）**：
> - **仅检测与报告**，不进行自动仲裁
> - 按"来源权威性 × 时效性 × 置信度"加权评分
> - 高分者标记 `status: active`，低分者标记 `status: outdated`
> - 人工介入最终裁决，裁决结果记录为 ADR
>
> **4. 未来演进（v1.5）**：
> - 积累冲突案例数据后，训练冲突仲裁模型
> - 实现半自动化仲裁建议（AI 提议 + 人类确认）

### 1.7 §2.5.4 问答回流与 FAQ 孵化（新增条款）

> **§2.5.4 问答回流与 FAQ 孵化（QA Feedback Loop）**
>
> **1. 监测机制**：
> - `dreams_extractor.py` 监听对话交互
> - 当同一语义问题被问及 ≥ 3 次，或人工标记为"高价值"时，生成 `faq_candidate`
>
> **2. 快速通道**：
> - `type: faq` 文件经 `system-analyst` 确认后，可跳过冗长 ADR 流程
> - 直接归档至 `_approved/`，`trust_level` 默认为 L1
>
> **3. 衰减机制**：
> - `type: faq` 文件若连续 180 天未被引用，自动降级 `trust_level: L2`
> - 移入 `_archive/obsolete_faqs/`

### 1.8 §2.1.3.4 入库后触发（新增条款）

> **§2.1.3.4 入库后触发（Post-Commit Hooks）**
>
> 知识从 `_staging` 转入 `_approved/` 后，系统自动执行：
> 1. **关联校验**：检查 `relates` 字段有效性与完整性
> 2. **冲突扫描**：若 `type: reg`（法规）更新，触发 `conflict_detector.py`
> 3. **索引更新**：通知 `handbook-assistant` 更新相关索引
> 4. **FAQ 检查**：若被引用文件为 `type: faq`，刷新其最后引用时间

---

## 第二部分：脚本开发（Script Development）

*目录：`01_winclaw_core/core_kernel/`*

### 2.1 `health_check.py`（增强）

**优先级：** P1
**当前状态：** 已有基础版本（检查 Frontmatter 存在性）

**新增功能：**

| 功能 | 逻辑 | 输出 |
|:---|:---|:---|
| 生命周期检测 | 扫描 `lifecycle_state` 字段，检查状态流转合法性 | WARNING / ERROR |
| 过期预警 | 计算 `expiry_date`，预警 30 天内到期文件 | WARNING（仅警告，不阻断） |
| 休眠知识检测 | `relates` 为空且 90 天未被引用 | WARNING |
| 孤岛检测 | 一级孤岛（无关联）、二级孤岛（弱关联） | WARNING |
| 僵尸链接检测 | `relates` 指向的文件不存在 | ERROR |
| 置信度衰减检测 | `confidence < 0.3` 且 180 天未强化 | WARNING |
| 冲突标记检测 | `has_conflict: true` 的文件 | WARNING |
| 认知类型校验 | 检查 `epistemic_type` 字段合规性 | WARNING |

**关键约束：** v1.4 阶段所有新增检查**仅输出 WARNING**，不阻断流程，给存量文件留出过渡期。

### 2.2 `dashboard_renderer.py`（增强）

**优先级：** P1
**当前状态：** 已有基础版本（金丝雀匹配率、预算使用率、磁盘空间）

**新增板块：Knowledge Asset Overview**

```markdown
## 📚 知识资产概览

| 指标 | 数值 | 趋势 |
|:---|:---:|:---:|
| 总知识文件数 | 462 | ↗️ |
| 本月新增 | 12 | ➡️ |
| 本月被引用次数 | 87 | ↗️ |
| 知识孤岛数 | 3 | ↘️ |
| 待审核文件 (_staging) | 5 | ➡️ |
| 休眠知识数 | 2 | ➡️ |
| 30天过期预警 | 4 | ⚠️ |
| 冲突文件数 | 0 | ✅ |
| 平均置信度 | 0.82 | ↗️ |
| FAQ 候选数 | 3 | ↗️ |

### 生命周期分布
- published: 380 (82.3%)
- maintained: 45 (9.7%)
- expired: 12 (2.6%)
- deprecated: 8 (1.7%)
- archived: 17 (3.7%)
```

### 2.3 `relation_miner.py`（新增）

**优先级：** P1
**触发方式：**
- 每周日凌晨自动运行（通过 Windows 任务计划）
- 或人工触发 `@system-analyst 挖掘 [主题] 的隐藏关联`

**工作原理：**
1. 扫描近期新增或更新的知识文件
2. 对每个文件的内容进行语义分析，提取核心实体和概念
3. 与现有知识库进行向量相似度匹配，发现潜在关联
4. 生成关联建议报告

**输出格式：** `_staging/relation_suggestions_<date>.md`

```markdown
## 关联建议报告 - 2026-07-25

| 源文件 | 建议关联目标 | 相似度 | 关联理由 |
|:---|:---|:---:|:---|
| rule-finance-cost-model | entity-procurement-vendor-a | 87% | 两者均涉及"成本结构"概念 |
| case-bid-failure-2025-03 | rule-bid-eval-criteria | 76% | 失败案例与评估标准直接相关 |
| reg-contract-law-2024 | rule-contract-review-engine | 92% | 法律条文与审查规则强关联 |
```

**确认机制：** 报告生成后，由人类 Owner 审核确认，确认后的关联写入目标文件的 `relates` 字段。

### 2.4 `knowledge_map.py`（新增）

**优先级：** P1
**触发方式：** 用户输入 `@system-analyst 生成 [主题] 的知识地图`

**工作原理：**
1. 以指定知识文件为中心
2. 抓取 3 层关联：
   - 第一层：该文件的直接 `relates`
   - 第二层：第一层文件的 `relates`
   - 第三层：跨域关联（如合同 → 采购 → 财务）
3. 生成 Mermaid 流程图

**输出：** `wiki/maps/[主题]_map_YYYYMMDD.md`

**示例输出：**
```mermaid
graph TD
    A[rule-contract-review-engine] --> B[reg-contract-law-2024]
    A --> C[case-contract-dispute-2025]
    B --> D[entity-legal-dept]
    C --> E[rule-dispute-resolution]
    D --> F[wiki/syntheses/contract-risk-overview]
```

### 2.5 `faq_incubator.py`（新增）

**优先级：** P1
**工作原理：**
1. 监听 `dreams_extractor.py` 输出的高价值 QA 对
2. 当命中次数 >= 3，自动生成 `faq-<topic>-<date>.md` 提案至 `_staging/`
3. 自动填充 Frontmatter：`type: faq`, `trust_level: L1`, `source_qa: <log_id>`, `hit_count: 3`
4. `system-analyst` 确认后，直接归档至 `_approved/`

### 2.6 `conflict_detector.py`（新增）

**优先级：** P2（v1.4 仅做检测与报告，仲裁留 v1.5）
**工作原理：**
1. 在每次文件入库后调用
2. 扫描新增/修改文件与现有文件的潜在冲突
3. 按"来源权威性 × 时效性 × 置信度"加权评分
4. 生成冲突报告至 `_staging/conflict_report_<date>.md`
5. **不进行自动仲裁**，等待人工介入

**冲突解决权重：**
```
score = authority_weight × 0.4 + recency_weight × 0.3 + confidence_weight × 0.3
```
- `authority_weight`：来源权威性（法规 > 内部规则 > 个人经验）
- `recency_weight`：时效性（越新越高）
- `confidence_weight`：置信度评分

### 2.7 `knowledge_contribution_score.py`（新增）

**优先级：** P2
**工作原理：** 按月计算每个知识文件的贡献度得分

| 维度 | 权重 | 定义 |
|:---|:---:|:---|
| 引用贡献 | 30% | 被 `relates` 指向的次数 |
| 检索贡献 | 25% | 在 RAG/搜索中被命中的次数 |
| 跨域贡献 | 20% | 被不同业务域（Domain）引用的广度 |
| 时效贡献 | 15% | 近 90 天内的被引用频次 |
| 人工评分 | 10% | 季度抽检打分（0-100） |

**输出：** `_metrics/reports/contribution_ranking_YYYYMM.md`

**用途：**
- 识别高价值知识资产（Top 10）
- 识别低价值沉睡资产（Bottom 10），触发修剪建议

### 2.8 `knowledge_eval.py`（新增）

**优先级：** P2
**工作原理：**
1. 维护 `_metrics/eval/questions.yaml` 评测集（50 个标准问题 + 标准答案要点）
2. 每月运行一次，计算：
   - **Faithfulness**（≥0.75）：答案每条主张是否有知识库依据
   - **Context Recall**（≥0.8）：该用的信息是否都被检索到
   - **Answer Relevancy**（≥0.8）：答案是否回答了问题
3. 若 Faithfulness < 0.75，触发警报，要求人工介入

**输出：** `_metrics/eval/report_YYYYMM.md`

### 2.9 `post_commit_hook.py`（新增）

**优先级：** P2
**工作原理：** 在 `agent_output_stager.py` 成功提交后调用
- **钩子 1**：检测到 `type: reg` 更新 → 调用 `conflict_detector.py`
- **钩子 2**：检测到 `type: template` 更新 → 更新 `handbook-assistant` 索引缓存
- **钩子 3**：检测到 `type: faq` 命中 → 刷新其最后引用时间

### 2.10 `compile_daemon.py`（新增）

**优先级：** P2
**工作原理：**
1. 扫描 `raw_inbox/` 下的新增文件
2. 自动提取关键概念、生成来源摘要页
3. 更新 `wiki/index.md` 和 `wiki/log.md`
4. 为每个编译产物生成 `source_url` 字段

### 2.11 `conflict_detector.py`（占位 - v1.4 仅预留接口）

**优先级：** P3（v1.5 正式实现）
**当前内容：** 仅创建空文件或添加注释占位符

```python
# conflict_detector.py
# v1.4 Placeholder for v1.5 Feature
# Purpose: Detect semantic, structural, factual, and temporal conflicts.
# Current Mode: Observer only (logging detected conflicts).
# Future: Weighted scoring + human-in-the-loop arbitration.

def check_conflicts(file_path):
    """
    v1.4: Stub function. Logs intent but performs no detection.
    v1.5: Will compare new/modified files against existing corpus,
          classify conflict type, generate report, and suggest resolution.
    """
    pass
```

---

## 第三部分：目录结构

### 3.1 完整目录树

```
C:\WinClaw_Vault\
├── 01_winclaw_core\
│   └── core_kernel\
│       ├── health_check.py          # 增强：生命周期+孤岛+置信度
│       ├── dashboard_renderer.py    # 增强：资产仪表盘
│       ├── relation_miner.py       # 新增：关联挖掘
│       ├── knowledge_map.py        # 新增：知识地图
│       ├── faq_incubator.py       # 新增：FAQ孵化
│       ├── conflict_detector.py    # 新增：冲突检测
│       ├── knowledge_contribution_score.py  # 新增：贡献度评分
│       ├── knowledge_eval.py      # 新增：知识评测
│       ├── post_commit_hook.py    # 新增：入库钩子
│       └── compile_daemon.py     # 新增：持续编译
│
├── _approved\                     # 原子知识层（Knowledge）
│   ├── contract_mgmt\
│   ├── procurement\
│   ├── bidding\
│   └── finance\
│
├── _staging\                      # 信息层（Information）
│   └── ...
│
├── _archive\                      # 归档层
│   ├── expired\                   # 过期知识
│   ├── obsolete_faqs\            # 废弃FAQ
│   └── ...
│
├── _governance\                   # 宪法与ADR
│   └── 00_知识库宪法.md           # 修订：新增§2.1.7-§2.1.10
│
├── _metrics\
│   ├── health_dashboard.md        # 增强：资产仪表盘
│   ├── logs\
│   ├── eval\                      # 新增：评测集与报告
│   ├── reports\                   # 新增：贡献度排行
│   ├── conflicts\                 # 新增：冲突报告
│   ├── audit\                     # 新增：审计日志
│   └── weekly_knowledge_digest.md # 新增：周报
│
├── _staging\                      # 临时区
│   └── feedback\                  # 新增：一线反馈入口
│
├── raw_inbox\                     # 新增：原始资料区（Data）
│   ├── articles\                  # 公众号、网页剪藏
│   ├── papers\                    # 论文、研究报告
│   ├── meetings\                  # 会议纪要
│   └── clips\                     # 碎片化摘录
│
├── wiki\                          # 新增：编译产物区（Wisdom）
│   ├── index.md                   # 总目录
│   ├── log.md                     # 编译日志
│   ├── syntheses\                 # 综合页（跨域整合）
│   ├── sources\                   # 来源摘要
│   ├── questions\                 # 待解问题池
│   └── maps\                      # 知识地图（Mermaid）
│
├── outputs\                       # 新增：问答沉淀区
│   ├── qa\                        # 高频问答存档
│   └── health\                    # 健康检查报告
│
└── openclaw.json                  # 配置文件
```

---

## 第四部分：运营 SOP

### 4.1 每日运营（自动化）

| 任务 | 执行者 | 频率 | 说明 |
|:---|:---|:---:|:---|
| 健康探针 | `health_check.py` | 每5分钟 | 生命周期+孤岛+置信度检测 |
| 金丝雀测试 | `canary_scorer.py` | 每日9:00 | 系统能力评估 |
| 持续编译 | `compile_daemon.py` | 每日 | 扫描 `raw_inbox/` 新文件 |
| 安全检查 | `safety_check.py` | 每5分钟 | 异常写入检测 |

### 4.2 每周运营（半自动化）

| 任务 | 执行者 | 频率 | 说明 |
|:---|:---|:---:|:---|
| 关联挖掘 | `relation_miner.py` | 每周日 | 发现潜在关联，生成建议报告 |
| 知识简报 | `dashboard_renderer.py` | 每周一 | 资产概览+过期预警+贡献排行 |
| raw_inbox 审查 | 人类 Owner | 每周 | 决定 7 天以上文件命运 |

### 4.3 每月运营（人工主导）

| 任务 | 执行者 | 频率 | 说明 |
|:---|:---|:---:|:---|
| 生命周期复审 | 人类 Owner | 每月1日 | 复核 expired/deprecated 文件 |
| 知识评测 | `knowledge_eval.py` | 每月1日 | Faithfulness/Recall/Relevancy |
| 贡献度排行 | `knowledge_contribution_score.py` | 每月1日 | 识别高/低价值资产 |
| 修剪日 | 人类 Owner + AI | 每季度末 | 归档低价值休眠资产 |

### 4.4 反馈闭环 SOP（新增）

**一线反馈入口：** `_staging/feedback/`

**操作流程：**
1. 人类用户发现知识缺陷（错/漏/旧/难找）
2. 在 `_staging/feedback/` 下创建 `feedback-<域名>-<日期>-<序号>.md`
3. 格式包含：问题类型、涉及文件、建议修正
4. `system-analyst` 每日扫描该目录
5. 生成进化提案，走 ADR 流程

---

## 第五部分：存量技术债处理策略

### 5.1 ID-Type 不一致（258 个文件）

**决策：渐进式修正（Flow-based Refactoring）**

| 策略 | 说明 |
|:---|:---|
| 准入冻结 | v1.4 起，所有新入库文件必须严格遵守 ID-Type 映射 |
| 流量冲刷 | 文件被 `relates` 引用 / 被 FAQ 孵化 / 被编辑时，顺便修正 |
| 静默修正 | `system-analyst` 修改时同步修正 `id` 前缀与 `type` 一致性 |
| 长期目标 | 6-12 个月内自然消除大部分不一致 |

### 5.2 M2 字段回溯补全（462 个文件）

**决策：分批回溯，90 天内完成**

| 文件类型 | epistemic_type | 默认 confidence | 回溯优先级 |
|:---|:---|:---:|:---:|
| `type: reg`（法规） | `fact` | 0.9 | P1 |
| `type: rule`（规则） | `interpretation` | 0.7 | P1 |
| `type: case`（案例） | `fact` | 0.6 | P2 |
| `type: template`（模板） | `interpretation` | 0.7 | P2 |
| `type: entity`（实体） | `fact` | 0.8 | P2 |
| `type: sop`（流程） | `interpretation` | 0.8 | P1 |
| `type: doc`（文档） | `interpretation` | 0.6 | P3 |

**执行方式：** 由 `compile_daemon.py` 在编译 `raw_inbox/` 文件时，顺便补全已存在文件的 M2 字段。

---

## 第六部分：执行路线图

### Phase 1：生态基石（本周）

| 序号 | 任务 | 优先级 | 依赖 | 状态 |
|:---|:---|:---:|:---|:---:|
| 1.1 | 创建 `raw_inbox/`, `wiki/`, `outputs/` 目录结构 | P0 | 无 | ⏳ |
| 1.2 | **增强 `health_check.py`（仅警告模式）** | P1 | 先于宪法 | ⏳ |
| 1.3 | **修订宪法 §2.1.7-§2.1.10** | P1 | 后于脚本 | ⏳ |
| 1.4 | **验证闭环（运行 health_check 确认）** | P1 | 1.3 完成后 | ⏳ |
| 1.5 | 增强 `dashboard_renderer.py` | P1 | 1.4 验证后 | ⏳ |
| 1.6 | 创建 `conflict_detector.py` 占位 | P3 | 无 | ⏳ |

### Phase 2：连接与生长（下周）

| 序号 | 任务 | 优先级 | 状态 |
|:---|:---|:---:|:---:|
| 2.1 | 开发 `relation_miner.py`（关联挖掘） | P1 | ⏳ |
| 2.2 | 开发 `faq_incubator.py`（问答沉淀） | P1 | ⏳ |
| 2.3 | 开发 `knowledge_map.py`（实时地图） | P1 | ⏳ |
| 2.4 | 建立问答回流 SOP | P2 | ⏳ |
| 2.5 | 建立每周知识简报 SOP | P2 | ⏳ |

### Phase 3：度量与自治（本月）

| 序号 | 任务 | 优先级 | 状态 |
|:---|:---|:---:|:---:|
| 3.1 | 开发 `knowledge_contribution_score.py` | P2 | ⏳ |
| 3.2 | 开发 `knowledge_eval.py`（Faithfulness 评测） | P2 | ⏳ |
| 3.3 | 开发 `post_commit_hook.py` | P2 | ⏳ |
| 3.4 | 开发 `compile_daemon.py` | P2 | ⏳ |
| 3.5 | 审计日志 SOP | P2 | ⏳ |
| 3.6 | 存量文件 M2 字段回溯补全 | P1（长期）| ⏳ |

### Phase 4：增强（v1.5 预留）

| 序号 | 任务 | 优先级 | 状态 |
|:---|:---|:---:|:---:|
| 4.1 | 实现 `conflict_detector.py` 完整版（检测+分类+报告） | P3 | ⏳ |
| 4.2 | AI 自主维护模式（Observer → Semi-Auto） | P3 | ⏳ |
| 4.3 | 知识 ROI 计算模块 | P3 | ⏳ |
| 4.4 | 实体关系提取 + 轻量级图谱增强检索 | P3 | ⏳ |

---

## 附录：Frontmatter 完整模板（v1.4）

```yaml
---
# === M1 标识字段（v1.3 已有）===
id: "rule-contract-htps-20260101"
type: "rule"
version: "1.0"
effective_date: "2026-01-01"
trust_level: "L1"

# === M2 可信度字段（v1.4 新增）===
epistemic_type: "interpretation"   # fact | interpretation | speculation | question
confidence: 0.75                  # 0-1 动态置信度
evidence_count: 3                 # 支持来源数
last_verified: "2026-07-25"      # 最后确认日期
confidence_decay: "normal"         # slow | normal | fast

# === M3 生命周期字段（v1.4 新增）===
lifecycle_state: "published"       # draft | review | published | maintained | expired | deprecated | archived
expiry_date: "2027-01-01"        # 有效期截止日
supersedes: ""                    # 替代了哪个旧文件ID
superseded_by: ""                 # 被哪个新文件替代
has_conflict: false               # 是否存在冲突

# === M4 关联字段（v1.3 已有，v1.4 增强）===
relates:
  - "reg-contract-law-2024"
  - "case-contract-dispute-2025"
  - "entity-legal-dept"

# === M5 来源字段（v1.4 新增）===
source_url: ""                    # 原始来源URL或路径
source_type: "internal"           # internal | external | derived
created_by: "system-analyst"      # 创建者
reviewed_by: ""                   # 审核者
---
```

---

**文档版本：** v1.4-final
**生成日期：** 2026-07-25
**状态：** 待执行
**下一步：** 见同目录下的 `WinClaw_v1.4_操作指令.md`
