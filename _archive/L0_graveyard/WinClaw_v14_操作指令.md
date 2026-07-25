# WinClaw v1.4 Phase 1 操作指令（直接复制发送）

**使用说明：** 以下内容为完整指令包，直接复制发给 WinClaw (`system-analyst`) 即可执行。**严格按顺序执行，前一步验证通过后方可进行下一步。**

---

## 完整指令（一次性发送版）

复制以下所有内容，粘贴到 WinClaw 对话框：

> **WinClaw，执行 v1.4 Phase 1 开发任务。必须严格按顺序执行，前一步验证通过后方可进行下一步。每完成一步立即汇报状态。**
>
> ---
>
> ## Step 1: 基础设施创建
>
> 1. 在 `C:\WinClaw_Vault\` 下创建以下目录结构：
>    ```
>    raw_inbox\
>    ├── articles\
>    ├── papers\
>    ├── meetings\
>    └── clips\
>    wiki\
>    ├── maps\
>    ├── sources\
>    └── questions\
>    outputs\
>    ├── qa\
>    └── health\
>    _staging\feedback\
>    _metrics\eval\
>    _metrics\reports\
>    _metrics\conflicts\
>    _metrics\audit\
>    _archive\expired\
>    _archive\obsolete_faqs\
>    _archive\raw_inbox_expired\
>    ```
> 2. 验证：确认所有目录创建成功，输出目录树。
>
> ---
>
> ## Step 2: 增强健康探针（脚本先行，仅警告模式）
>
> 1. 修改 `C:\WinClaw_Vault\01_winclaw_core\core_kernel\health_check.py`。
> 2. **新增检测逻辑**（在现有检查之后追加）：
>
>    **2a. 生命周期字段检测**：
>    - 扫描 `_approved\` 下所有 `.md` 文件的 Frontmatter
>    - 检查是否存在 `lifecycle_state` 字段
>    - 检查 `lifecycle_state` 值是否合法（draft/review/published/maintained/expired/deprecated/archived）
>    - 检查状态流转是否合法（如 archived 文件不应被引用）
>
>    **2b. 有效期检测**：
>    - 检查 `expiry_date` 字段是否存在
>    - 计算距离过期的天数
>    - 对 30 天内到期的文件发出预警
>
>    **2c. 休眠知识检测**：
>    - 检查 `relates` 字段是否为空
>    - 结合文件修改时间，识别 90 天未被引用的孤立文件
>
>    **2d. 置信度衰减检测**：
>    - 检查 `confidence` 字段（如果存在）
>    - `confidence < 0.3` 且 `last_verified` 超过 180 天的文件发出 WARNING
>
>    **2e. 认知类型校验**：
>    - 检查 `epistemic_type` 字段（如果存在）
>    - 验证值是否在合法范围内（fact/interpretation/speculation/question）
>
> 3. **关键约束**：
>    - **所有新增检查仅输出 `WARNING` 日志**
>    - **严禁抛出 Error 或阻断程序运行**
>    - 目的是让脚本"认识"新字段，而非强制要求文件立即拥有它们
>    - 日志写入 `_metrics\logs\health_probe.out.log`
>
> 4. 验证：手动运行 `python health_check.py`，确认：
>    - 脚本正常执行，无崩溃
>    - 日志中出现对新字段的扫描记录
>    - 所有新检查项均输出 WARNING（因为当前文件还没有这些字段）
>
> ---
>
> ## Step 3: 宪法修订（立法）
>
> 1. 修改 `C:\WinClaw_Vault\_governance\00_知识库宪法.md`。
> 2. **在 §1.2 四层治理末尾**增加 DIKW 注解：
>
>    > 本宪法管理的知识资产遵循 DIKW 金字塔模型：
>    > - **Data (Raw)**：`raw_inbox/` 中的原始素材，仅新增、不修改、不删除
>    > - **Information (Staged)**：`_staging/` 中经过初步清洗但未验证的数据
>    > - **Knowledge (Approved)**：`_approved/` 中经 ADR 确认、可复用的显性知识
>    > - **Wisdom (Synthesized)**：`wiki/syntheses/` 中跨领域整合、具备预测能力的隐性知识
>
> 3. **在 §2.1.1 原子化原则末尾**增加 Zettelkasten 注解：
>
>    > 依据卢曼卡片盒笔记法（Zettelkasten），`relates` 字段的本质是"知识连接的自然生长"。Agent 在创建或修改文件时，必须探寻关联性——"这与已有的什么知识有关？"连接产生智慧，孤立即熵增。
>
> 4. **新增 §2.1.7 知识可信度治理**：
>
>    > **§2.1.7 知识可信度治理（Epistemic Governance）**
>    >
>    > 为防止错误沿链接扩散，所有 `_approved/` 文件必须：
>    >
>    > **1. 区分认知类型（epistemic_type）**：
>    > - `fact`：有来源支撑的硬事实
>    > - `interpretation`：AI 或人类的解释性总结
>    > - `speculation`：推测性判断，需 `confidence < 0.5`
>    > - `question`：待解问题，进入 `wiki/questions/`
>    >
>    > **2. 携带置信度（confidence）**：
>    > - `confidence`（0-1）、`evidence_count`、`last_verified`、`confidence_decay`
>    >
>    > **3. 显式取代机制**：
>    > - 旧知识标记 `status: outdated` 和 `superseded_by`
>    > - 旧版本保留但降级，不删除
>    >
>    > **4. 保留分歧**：矛盾时不强行合并，两份都保留，标记 `has_conflict: true`
>    >
>    > **5. 推断标注**：无来源的 AI 生成内容必须标 `speculation` 且 `confidence < 0.5`
>
> 5. **新增 §2.1.8 知识生命周期状态机**：
>
>    > **§2.1.8 知识生命周期状态机**
>    >
>    > 每个知识文件维护 `lifecycle_state` 字段：
>    > ```
>    > draft → review → published ⇄ maintained → expired → deprecated → archived
>    > ```
>    > | 状态 | 含义 | 触发条件 |
>    > |:---|:---|:---|
>    > | `draft` | 草稿 | `_staging/` 中 |
>    > | `review` | 评审中 | 等待 ADR |
>    > | `published` | 正式生效 | `_approved/`，L1 |
>    > | `maintained` | 活跃维护 | 定期复核通过 |
>    > | `expired` | 已过期 | 超 `expiry_date`，降级 L2 |
>    > | `deprecated` | 已废弃 | 被取代，`superseded_by` |
>    > | `archived` | 已归档 | `_archive/` 中 |
>
> 6. **新增 §2.1.9 时效性与替代链**：
>
>    > **§2.1.9 时效性与替代链**
>    >
>    > **1. 有效期分级**：
>    > | 类型 | 默认有效期 |
>    > |:---|:---|
>    > | `reg`（法规） | 180 天 |
>    > | `rule`（规则） | 365 天 |
>    > | `case`（案例） | 730 天 |
>    > | `template`（模板） | 365 天 |
>    > | `entity`（实体） | 永久 |
>    >
>    > **2. 过期预警**：前 30 天推送复审提醒，`expiry_date` 当天降级 L2
>    > **3. 替代链**：新文件声明 `supersedes`，旧文件标记 `superseded_by`
>
> 7. **新增 §2.1.10 冲突检测与解决**：
>
>    > **§2.1.10 冲突检测与解决**
>    >
>    > **1. 冲突类型**：语义冲突、结构冲突、时序冲突、事实冲突
>    > **2. 检测机制**：`conflict_detector.py` 扫描，标记 `has_conflict: true`
>    > **3. 解决原则（v1.4）**：仅检测与报告，人工仲裁
>    > **4. 未来（v1.5）**：积累案例后训练仲裁模型
>
> 8. **新增 §2.5.4 问答回流与 FAQ 孵化**：
>
>    > **§2.5.4 问答回流与 FAQ 孵化**
>    >
>    > 同一语义问题被问 ≥ 3 次时生成 `faq_candidate`。
>    > `type: faq` 文件经 `system-analyst` 确认后可跳过 ADR，直接归档。
>    > FAQ 连续 180 天未被引用，降级 L2 并归档。
>
> 9. **新增 §2.1.3.4 入库后触发**：
>
>    > **§2.1.3.4 入库后触发（Post-Commit Hooks）**
>    >
>    > 知识入库后自动执行：关联校验、冲突扫描、索引更新、FAQ 引用刷新。
>
> 10. 验证：宪法文件保存成功，输出修改后的文件大小。
>
> ---
>
> ## Step 4: 验证闭环（核心确认）
>
> 1. 再次运行 `python health_check.py`。
> 2. 检查日志：
>    - 脚本应能识别宪法定义的新字段
>    - 对于"字段缺失"类的 WARNING，应描述清晰（如 "WARNING: file XXX missing lifecycle_state field"）
>    - 脚本不应崩溃
> 3. 汇报：验证结果（附日志摘要，列出所有 WARNING 类型）。
>
> ---
>
> ## Step 5: 创建冲突检测器占位文件
>
> 1. 在 `C:\WinClaw_Vault\01_winclaw_core\core_kernel\` 下创建 `conflict_detector.py`。
> 2. 内容：
>
>    ```python
>    # conflict_detector.py
>    # v1.4 Placeholder for v1.5 Feature
>    # Purpose: Detect semantic, structural, temporal, and factual conflicts.
>    # Current Mode: Observer only (logging detected conflicts).
>    # Future: Weighted scoring + human-in-the-loop arbitration.
>
>    def check_conflicts(file_path):
>        """
>        v1.4: Stub function. Logs intent but performs no detection.
>        v1.5: Will compare new/modified files against existing corpus,
>              classify conflict type, generate report, suggest resolution.
>        """
>        pass
>    ```
>
> 3. 验证：确认文件存在且大小 > 0。
>
> ---
>
> ## Step 6: 增强仪表盘
>
> 1. 修改 `C:\WinClaw_Vault\01_winclaw_core\core_kernel\dashboard_renderer.py`。
> 2. 在现有 `Knowledge Asset Overview` 板块中**新增以下指标**：
>
>    **6a. 生命周期分布**：
>    - 扫描 `_approved\` 下所有文件的 `lifecycle_state`
>    - 统计各状态文件数量及占比
>    - 以表格形式展示
>
>    **6b. 过期预警列表**：
>    - 扫描所有文件的 `expiry_date`
>    - 列出 30 天内即将到期的文件（文件名 + 到期日 + 剩余天数）
>
>    **6c. 知识孤岛数**：
>    - 扫描 `relates` 为空的文件数
>    - 标注为"一级孤岛"
>
>    **6d. 休眠知识数**：
>    - `relates` 为空且 90 天未被引用的文件数
>
>    **6e. 平均置信度**：
>    - 计算所有文件 `confidence` 字段的平均值（如存在）
>
> 3. 验证：运行 `python dashboard_renderer.py`，确认 `_metrics\health_dashboard.md` 中包含新增指标。
>
> ---
>
> ## Step 7: Git 提交
>
> 1. 执行：
>    ```powershell
>    git add -A
>    git commit -m "CONSTITUTION: v1.4 Phase 1 完成 - 生命周期/可信度/冲突检测机制就位 [no-ADR-required]"
>    ```
> 2. 验证：输出 Commit Hash。
>
> ---
>
> ## 全局约束
>
> - 所有修改必须写入日志到 `_metrics\logs\auto_maintenance.log`
> - 如遇错误，立即停止并报错，等待人工干预
> - 严禁修改 `_approved\` 下任何业务文件的正文内容
> - 汇报格式：`[STEP X] | [STATUS] 成功/失败 | [DETAILS] 核心信息`
>
> ## 最终汇报
>
> 完成所有步骤后，输出：
> - 目录树（确认所有新目录创建成功）
> - 宪法修订确认（确认新条款已写入）
> - health_check 验证日志摘要
> - Dashboard 新增指标预览
> - Git Commit Hash
> - 下一步建议（Phase 2 启动条件）

---

## 分阶段发送版（如果一次性发送太长）

如果上面的完整版太长，可以分 3 次发送：

### 第一批（发完等确认再发第二批）

> **WinClaw，执行 v1.4 Phase 1 的 Step 1-2（基础设施 + 脚本先行）：**
>
> **Step 1: 创建目录结构**
> 在 `C:\WinClaw_Vault\` 下创建：
> - `raw_inbox\articles\`, `raw_inbox\papers\`, `raw_inbox\meetings\`, `raw_inbox\clips\`
> - `wiki\maps\`, `wiki\sources\`, `wiki\questions\`
> - `outputs\qa\`, `outputs\health\`
> - `_staging\feedback\`
> - `_metrics\eval\`, `_metrics\reports\`, `_metrics\conflicts\`, `_metrics\audit\`
> - `_archive\expired\`, `_archive\obsolete_faqs\`, `_archive\raw_inbox_expired\`
>
> **Step 2: 增强 health_check.py（仅警告模式）**
> 修改 `01_winclaw_core\core_kernel\health_check.py`，增加以下检测逻辑（全部仅输出 WARNING，不阻断）：
> 1. 扫描 `lifecycle_state` 字段存在性及合法性
> 2. 计算 `expiry_date` 距离，30天内预警
> 3. 检测 `relates` 为空的休眠文件
> 4. 检测 `confidence < 0.3` 且 180 天未强化的文件
> 5. 校验 `epistemic_type` 字段合法性
>
> 完成后运行一次验证脚本正常执行，汇报结果。
> **严禁修改任何业务文件内容，严禁抛出 Error。**

### 第二批（Step 1-2 确认后发送）

> **WinClaw，执行 v1.4 Phase 1 的 Step 3-4（宪法修订 + 验证闭环）：**
>
> **Step 3: 修订宪法**
> 修改 `_governance\00_知识库宪法.md`，依次新增以下条款：
> 1. §1.2 末尾增加 DIKW 金字塔注解（Data→Information→Knowledge→Wisdom 映射）
> 2. §2.1.1 末尾增加 Zettelkasten 连接注解
> 3. 新增 §2.1.7 知识可信度治理（epistemic_type / confidence / superseded_by / 保留分歧 / 推断标注）
> 4. 新增 §2.1.8 生命周期状态机（7 种状态 + 流转规则）
> 5. 新增 §2.1.9 时效性与替代链（有效期分级 + 过期预警 + 替代关系）
> 6. 新增 §2.1.10 冲突检测与解决（4 种冲突类型 + 检测报告 + 人工仲裁）
> 7. 新增 §2.5.4 问答回流与 FAQ 孵化（≥3次命中 + 快速通道 + 180天衰减）
> 8. 新增 §2.1.3.4 入库后触发（关联校验 + 冲突扫描 + 索引更新）
>
> **Step 4: 验证闭环**
> 运行 `health_check.py`，确认脚本能识别新字段，日志输出正常，无崩溃。
> 汇报验证结果。

### 第三批（Step 3-4 确认后发送）

> **WinClaw，执行 v1.4 Phase 1 的 Step 5-7（占位 + 仪表盘 + 提交）：**
>
> **Step 5: 创建 conflict_detector.py 占位**
> 在 `01_winclaw_core\core_kernel\` 下创建 `conflict_detector.py`，内容为占位注释（声明 v1.5 功能预留）。
>
> **Step 6: 增强 dashboard_renderer.py**
> 在 Knowledge Asset Overview 板块新增：生命周期分布、30天过期预警列表、知识孤岛数、休眠知识数、平均置信度。
>
> **Step 7: Git 提交**
> `git add -A && git commit -m "CONSTITUTION: v1.4 Phase 1 完成 - 生命周期/可信度/冲突检测机制就位 [no-ADR-required]"`
>
> 最终汇报：目录树 + 宪法确认 + 日志摘要 + Dashboard 预览 + Commit Hash。

---

**文档版本：** v1.4-final
**生成日期：** 2026-07-25
**配套文档：** `WinClaw_v1.4_生长型知识库补强清单.md`
**使用方式：** 选择"完整指令"或"分批指令"任一版本，复制粘贴发给 WinClaw 即可。
