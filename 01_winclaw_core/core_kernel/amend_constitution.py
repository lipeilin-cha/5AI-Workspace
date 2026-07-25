#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
amend_constitution.py — WinClaw v1.4 宪法修订脚本
修改 _governance/00_知识库宪法.md，增补 v1.4 条款。
"""

import re

CONST_PATH = r"C:\WinClaw_Vault\_governance\00_知识库宪法.md"
BACKUP_PATH = r"C:\WinClaw_Vault\_governance\00_知识库宪法_v1.3_backup.md"

# === 新增条款内容 ===

DIKW_ANNOTATION = """
> **DIKW 金字塔模型**：本宪法管理的知识资产遵循 DIKW 金字塔模型：
> - **Data (Raw)**：`raw_inbox/` 中的原始素材，仅新增、不修改、不删除
> - **Information (Staged)**：`_staging/` 中经过初步清洗但未验证的数据
> - **Knowledge (Approved)**：`_approved/` 中经 ADR 确认、可复用的显性知识（当前核心层）
> - **Wisdom (Synthesized)**：`wiki/syntheses/` 中跨领域整合、具备预测能力的隐性知识（v1.4 重点）

"""

ZETTELKASTEN_ANNOTATION = """
> **Zettelkasten 卡片盒笔记法**：依据卢曼卡片盒笔记法（Zettelkasten），`relates` 字段的本质是"知识连接的自然生长"。Agent 在创建或修改文件时，必须探寻关联性——"这与已有的什么知识有关？"连接产生智慧，孤立即熵增。关联从第一天就要建立，而非等"准备好"。

"""

SECTION_2_1_7 = """

### 2.7 知识可信度治理（Epistemic Governance）

为防止错误沿链接扩散（Error Propagation），所有 `_approved/` 文件必须：

**1. 区分认知类型（epistemic_type）**：
| 类型 | 含义 | 适用场景 |
|:---|:---|:---|
| `fact` | 有来源支撑的硬事实 | 法规条文、统计数据 |
| `interpretation` | AI 或人类的解释性总结 | 最佳实践、经验判断 |
| `speculation` | 推测性判断 | 趋势预测，须 `confidence < 0.5` |
| `question` | 待解问题 | 进入 `wiki/questions/` |

**2. 携带置信度（confidence）**：
| 字段 | 说明 |
|:---|:---|
| `confidence` | 0-1 浮点数，动态计算 |
| `evidence_count` | 支持来源数量 |
| `last_verified` | 最后确认日期 |
| `confidence_decay` | 衰减速度（`slow`/`normal`/`fast`） |

**3. 版本取代机制**：旧知识标记 `status: outdated` 和 `superseded_by`，旧版本保留但降级，不删除。

**4. 保留分歧**：矛盾时不强行合并，两份都保留，标记 `has_conflict: true`。

**5. 推断标注**：AI 生成的内容若无可追溯来源，必须标记为 `epistemic_type: speculation`，且 `confidence < 0.5`，不得用于关键决策支撑。

"""

SECTION_2_1_8 = """

### 2.8 知识生命周期状态机（Lifecycle State Machine）

每个知识文件在 Frontmatter 中维护 `lifecycle_state` 字段，状态流转如下：

```
draft → review → published ⇄ maintained → expired → deprecated → archived
```

| 状态 | 含义 | 触发条件 |
|:---|:---|:---|
| `draft` | 草稿 | 文件在 `_staging/` 中 |
| `review` | 评审中 | 等待 ADR 评审 |
| `published` | 正式生效 | 通过 ADR，进入 `_approved/`，`trust_level: L1` |
| `maintained` | 活跃维护 | 定期复核通过（默认每 180 天） |
| `expired` | 已过期 | 超过 `expiry_date`，自动降级 `trust_level: L2` |
| `deprecated` | 已废弃 | 被取代，`superseded_by` 非空 |
| `archived` | 已归档 | 移至 `_archive/` 中 |

"""

SECTION_2_1_9 = """

### 2.9 时效性与替代链

**1. 有效期分级**：
| 类型 | 默认有效期 |
|:---|:---:|
| `reg`（法规）| 180 天 |
| `rule`（规则）| 365 天 |
| `case`（案例）| 730 天 |
| `template`（模板）| 365 天 |
| `entity`（实体）| 永久 |

**2. 过期预警**：距 `expiry_date` 前 30 天推送复审提醒，到期日自动降级 `trust_level: L2`。

**3. 替代链（Supersession Chain）**：新文件声明 `supersedes: <旧文件ID>`，旧文件自动标记 `superseded_by: <新文件ID>`。替代链跨域可追踪，最多保留 5 代。

"""

SECTION_2_1_10 = """

### 2.10 冲突检测与解决（Conflict Resolution）

**1. 冲突类型定义**：
| 类型 | 描述 | 示例 |
|:---|:---|:---|
| 语义冲突 | 两份知识对同一问题给出矛盾结论 | 新旧规则未及时同步 |
| 结构冲突 | 新旧知识尝试占用同一 ID | ID 命名不规范或重复分配 |
| 时序冲突 | 新知识生效日期早于旧知识 | 数据录入错误或版本管理混乱 |
| 事实冲突 | 两份知识引用同一来源但得出不同结论 | 对法规/数据的解释不同 |

**2. 检测机制**：`conflict_detector.py` 在每次文件入库后扫描，检测到冲突时标记 `has_conflict: true`。

**3. 解决原则**（v1.4）：仅检测与报告，人工仲裁。

**4. 未来规划**（v1.5）：积累案例后训练仲裁模型，实现部分自动解决。

"""

SECTION_2_5_4 = """

### 5.4 问答回流与 FAQ 孵化（QA Feedback Loop）

**1. 监测机制**：监听对话交互，当同一语义问题被问及 ≥ 3 次（由 `dreams_extractor.py` 统计），或人工标记为"高价值"时，生成 `faq_candidate` 提案至 `_staging/`。

**2. 快速通道（SWIFT）**：`type: faq` 文件经 `system-analyst` 确认后，可跳过冗长 ADR 流程，直接归档至 `_approved/`，`trust_level` 默认为 L1。

**3. 衰减机制**：`type: faq` 文件若连续 180 天未被引用（通过 `relates` 反向链接计数），自动降级 `trust_level: L2`，移入 `_archive/obsolete_faqs/`。

"""

SECTION_2_1_3_4 = """

#### 2.1.3.4 入库后触发（Post-Commit Hooks）

知识从 `_staging/` 转入 `_approved/` 后，系统自动执行：
1. **关联校验**：检查 `relates` 字段的有效性（指向的 ID 是否存在）与完整性（是否至少 2 条关联）
2. **冲突扫描**：若 `type: reg`（法规）更新，触发 `conflict_detector.py` 扫描受影响文件
3. **索引更新**：通知业务智能体更新相关索引
4. **FAQ 检查**：若被引用文件为 `type: faq`，刷新其最后引用时间

"""


def main():
    with open(CONST_PATH, "r", encoding="utf-8") as f:
        text = f.read()

    # Backup
    with open(BACKUP_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"已备份: {BACKUP_PATH}")

    # 1. DIKW: Insert after "## 一、顶层目录职责表" (after the table and trailing blank lines)
    # Find the end of section 一 (before ## 二、)
    sec1_end = text.find("## 二、")
    if sec1_end < 0:
        print("错误：找不到 ## 二、")
        return
    
    # Insert DIKW before ## 二、
    text = text[:sec1_end] + DIKW_ANNOTATION + text[sec1_end:]
    print("1. ✅ DIKW 注解已插入")

    # 2. Zettelkasten: Insert after "### 2.1 通用命名规则"
    sec_2_1_end = text.find("### 2.2 类型前缀速查")
    if sec_2_1_end < 0:
        print("错误：找不到 ### 2.2")
        return
    
    text = text[:sec_2_1_end] + ZETTELKASTEN_ANNOTATION + text[sec_2_1_end:]
    print("2. ✅ Zettelkasten 注解已插入")

    # 3. §2.1.7: Insert before "### 2.2 类型前缀速查" (Zettelkasten already shifted positions)
    sec_2_2_start = text.find("### 2.2 类型前缀速查")
    sec_2_1_7_end = sec_2_2_start
    
    text = text[:sec_2_1_7_end] + SECTION_2_1_7 + text[sec_2_1_7_end:]
    print("3. ✅ §2.1.7 知识可信度治理已插入")

    # 4. §2.1.8: Insert before "### 2.2 类型前缀速查"
    sec_2_2_start = text.find("### 2.2 类型前缀速查")
    
    text = text[:sec_2_2_start] + SECTION_2_1_8 + text[sec_2_2_start:]
    print("4. ✅ §2.1.8 生命周期状态机已插入")

    # 5. §2.1.9: Insert before "### 2.2 类型前缀速查"
    sec_2_2_start = text.find("### 2.2 类型前缀速查")
    
    text = text[:sec_2_2_start] + SECTION_2_1_9 + text[sec_2_2_start:]
    print("5. ✅ §2.1.9 时效性与替代链已插入")

    # 6. §2.1.10: Insert before "### 2.2 类型前缀速查"
    sec_2_2_start = text.find("### 2.2 类型前缀速查")
    
    text = text[:sec_2_2_start] + SECTION_2_1_10 + text[sec_2_2_start:]
    print("6. ✅ §2.1.10 冲突检测与解决已插入")

    # 7. §2.5.4: Insert before "## 四、知识流转规则" or after the relevant section
    # Actually, §2.5 is under "## 四、知识流转规则" which has "### 4.1" "### 4.2" "### 4.3"
    # §2.5.4 should be under 4.x since the numbering uses 4.x for 知识流转规则
    # So we need to rename it to §4.4 or §4.5 in the context of the existing doc
    # Actually let me look at this differently. The v1.4 plan says §2.5.4, but the existing
    # doc has section 四 (4.x). So §2.5 should map to the 问答回流 section.
    # In the existing constitution, there's no explicit "5" section. Let me just add
    # under 知识流转规则 as ### 4.4 问答回流与 FAQ 孵化
    
    # Find end of section 四 (before ## 五、门禁硬规则)
    sec4_end = text.find("## 五、门禁硬规则")
    if sec4_end < 0:
        print("错误：找不到 ## 五、门禁硬规则")
        return
    
    qa_section = """

### 4.4 问答回流与 FAQ 孵化（QA Feedback Loop）

**1. 监测机制**：监听对话交互，当同一语义问题被问及 ≥ 3 次（由 `dreams_extractor.py` 统计），或人工标记为"高价值"时，生成 `faq_candidate` 提案至 `_staging/`。

**2. 快速通道（SWIFT）**：`type: faq` 文件经 `system-analyst` 确认后，可跳过冗长 ADR 流程，直接归档至 `_approved/`，`trust_level` 默认为 L1。

**3. 衰减机制**：`type: faq` 文件若连续 180 天未被引用（通过 `relates` 反向链接计数），自动降级 `trust_level: L2`，移入 `_archive/obsolete_faqs/`。

"""
    
    text = text[:sec4_end] + qa_section + text[sec4_end:]
    print("7. ✅ §4.4 问答回流与 FAQ 孵化已插入")

    # 8. §2.1.3.4 Post-Commit Hooks: Insert under 4.2 审核规则
    sec_4_2_pos = text.find("### 4.2 审核规则")
    sec_4_2_end = text.find("### 4.3", sec_4_2_pos)
    if sec_4_2_pos < 0 or sec_4_2_end < 0:
        print("错误：找不到 4.2 审核规则边界")
        return
    
    # Find the end of the "审核通过" details, before "### 4.3"
    hooks_section = """

#### 4.2.4 入库后触发（Post-Commit Hooks）

知识从 `_staging/` 转入 `_approved/` 后，系统自动执行：
1. **关联校验**：检查 `relates` 字段的有效性（指向的 ID 是否存在）与完整性（是否至少 2 条关联）
2. **冲突扫描**：若 `type: reg`（法规）更新，触发 `conflict_detector.py` 扫描受影响文件
3. **索引更新**：通知业务智能体更新相关索引
4. **FAQ 检查**：若被引用文件为 `type: faq`，刷新其最后引用时间

"""
    
    text = text[:sec_4_2_end] + hooks_section + text[sec_4_2_end:]
    print("8. ✅ §4.2.4 入库后触发已插入")

    # 更新版本号
    text = text.replace("知识库宪法 v1.2", "知识库宪法 v1.4")
    text = text.replace("updated: 2026-07-24", "updated: 2026-07-25")
    print("9. ✅ 版本号已更新至 v1.4")

    with open(CONST_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"\n已写入: {CONST_PATH}")
    lines = len(text.split("\n"))
    print(f"总行数: {lines}")


if __name__ == "__main__":
    main()
