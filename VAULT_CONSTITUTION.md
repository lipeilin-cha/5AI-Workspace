# 📜 VAULT_CONSTITUTION — Obsidian × WinClaw 双轨制宪法

> **性质**：本宪法是 AI 工作区最高准则，Obsidian 和 WinClaw 所有操作必须遵守。
> **覆盖范围**：`D:\5AI-Workspace\` 下所有目录和文件。
> **最后修订**：2026-06-17

---

## 第一条：双轨制原则

### 1.1 定义
- **Obsidian = 大脑**：人类编辑知识的唯一入口。所有知识的创建、修改、归档必须通过 Obsidian 完成。
- **WinClaw = 手脚**：AI 读取知识后执行任务的唯一出口。AI 可读取 Obsidian 笔记，但不得直接修改。

### 1.2 Git 单向流转
```
人类 → Obsidian 编辑 → Git 提交 → WinClaw 拉取 → AI 执行
```
方向不可逆。WinClaw 生成的内容写入自己的执行库，不污染知识库。

### 1.3 违规处理
- AI 未经人类确认修改 Obsidian 笔记 → 触发 `restore_golden.py` 回滚
- 人类绕过 Obsidian 直接改文件 → 系统检测到后提醒走 Obsidian

---

## 第二条：数据主权分级

| 级别 | 标签 | 内容示例 | 存储位置 | AI 处理规则 |
|:--:|------|---------|---------|-----------|
| 🟢 公开 | `[公开]` | 制度、办事指南、法规 | 知识库 | 任意模型可处理 |
| 🟡 内部 | `[内部]` | 合同模板（脱敏）、供应商评级 | 执行库 | 仅内部模型处理 |
| 🔴 绝密 | `[绝密]` | 投标底价、财务数据、薪资 | 本地加密 | 仅本地模型，不外传 |

### 2.1 Frontmatter 标记
每个 Obsidian 笔记的 Frontmatter 必须包含 `classification` 字段：
```yaml
classification: public | internal | confidential
```

---

## 第三条：知识原子化

### 3.1 原子笔记原则
每条知识 = 一个独立 .md 文件，遵循：
- **单一主题**：一个文件只讲一件事
- **自包含**：不依赖上下文即可理解
- **可链接**：通过 `[[双链]]` 建立知识网络

### 3.2 命名规范
```
[领域]-[对象]-[主题].md
```
示例：`合同-审核-七阶段流程.md`、`采购-比价-三假设模型.md`

### 3.3 Frontmatter 六字段（必填）
```yaml
type: knowledge
domain: 合同管理 | 采购管理 | 投标管理 | 经营分析
owner: 市场经营部
status: draft | active | archived
effective_date: YYYY-MM-DD
expiry_date: YYYY-MM-DD（空 = 永久有效）
```

---

## 第四条：记忆三层架构

### 4.1 永久记忆 (`MEMORY.md`)
- 手动维护 | 人类和 AI 协商后共同编辑
- 内容：个人偏好、长期目标、关键决策

### 4.2 短期记忆 (`memory/YYYY-MM-DD.md`)
- 每日自动生成 | AI 维护，人类只读
- 内容：当日交互记录、完成事项、待办

### 4.3 梦境提炼 (`DREAMS.md`)
- 每周自动执行 | 从短期记忆中提炼高价值信息
- 提炼结果写入 `MEMORY.md`

---

## 第五条：审批熔断机制

### 5.1 触发条件
以下操作必须等待人类明确确认（输入 ✔）才能执行：
- 删除/修改核心配置文件（`openclaw.json`、`VAULT_CONSTITUTION.md`、`SOUL.md`）
- 涉及重大金额决策
- 修改 Git 历史（`git push --force`、`git reset --hard`）

### 5.2 熔断信号
AI 输出 `[需审批]` 标记时，操作自动挂起，不得自动推进。

---

## 第六条：进化不可逆

### 6.1 提案制
任何对系统的修改必须：
1. 以进化提案形式提交到 `03_进化/proposals/`
2. 提案包含：动机、变更内容、回滚方案、影响评估
3. 人类审批后方可执行

### 6.2 Git 里程碑
每次重大变更后，在 Git 上打 Tag：
```
v1.0-phase1-complete
v1.1-step5-git-init
v2.0-production-ready
```

### 6.3 Golden 镜像
- `openclaw.json` 的稳定版本保存为 `openclaw.golden.json`
- 系统异常时 `restore_golden.py` 自动恢复到 Golden 版本

---

## 附录：违规处理流程

```
检测到违规
  ├─ 自动记录到 cross_index/audit.log
  ├─ 若为 AI 违规 → 通知人类，暂停当前操作
  ├─ 若为人类误操作 → 提醒正确流程
  └─ 严重违规 → 触发 restore_golden.py 回滚
```

---

> **本宪法由人类和 AI 共同维护。任何修订必须经过人类审批、Git 记录、双方确认后生效。**
