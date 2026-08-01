---
id: concept-general-workspace-rules-20260731
type: concept
title: 工作区文件存放规则
domain: general
version: v1.5.0
status: draft
created: 2026-07-30
trust_level: L2
---

# WinClaw 工作区文件存放规则

> 版本：v1.0 | 生效：2026-07-30 | 来源：白皮书 v1.5 四批次修复实践

---

## 一、根目录零文件原则

根目录（`C:\WinClaw_Vault\`）除以下 **6 个系统身份文件**外，不得存在其他裸放文件：

| 文件 | 用途 |
|:---|:---|
| `SOUL.md` | 角色与沟通风格 |
| `AGENTS.md` | 调度矩阵与路由 |
| `IDENTITY.md` | 我是谁 |
| `MEMORY.md` | 用户偏好与关键决策 |
| `USER.md` | 用户画像 |
| `TOOLS.md` | 工具索引 |

违规案例：`白皮书v1.5_落地检查报告.docx` 根目录裸放 → 应归 `_metrics/reports/`。

---

## 二、目录结构总表

```
C:\WinClaw_Vault/
├── SOUL.md / AGENTS.md / IDENTITY.md / MEMORY.md / USER.md / TOOLS.md   ← 仅此6个
│
├── _approved/          🔒 只读 · 已审核知识生产区
├── _staging/           ✏️ 可写 · AI 编辑缓冲区（不持久化）
├── _governance/        🔒 只读 · ADR/Constitution/规范
├── _archive/           🧊 只读 · 历史归档（不写入新文件）
│
├── tools/              ⚙️ 脚本工具（.py / .ps1）
├── wiki/               📖 业务库镜像（从 _approved 同步）
├── logs/               📝 运行时日志（仅追加写入）
├── cross_index/        🔗 共享状态 / 索引 / 运行锁
├── _metrics/reports/   📊 生成的报告 / 清单
├── _备份恢复/          💾 配置黄金副本与备份
├── raw_inbox/          📥 待处理的原始文件
├── extensions/         🔌 扩展配置
└── .git/               🔧 Git 元数据
```

---

## 三、写入权限矩阵

| 目录 | AI 写入 | 用途 |
|:---|:---:|:---|
| `_approved/` | ❌ | 仅人工提交 |
| `_staging/` | ✅ | AI 唯一写入缓冲区 |
| `_governance/` | ❌ | 宪法/ADR/规范 |
| `_archive/` | ❌ | 历史归档 |
| `tools/` | ✅ | 脚本 |
| `wiki/` | ✅ | 业务库同步 |
| `logs/` | ✅ 仅追加 | 运行时日志 |
| `cross_index/` | ✅ | 运行时状态 |
| `_metrics/reports/` | ✅ | **报告生成默认落盘位置** |
| `_备份恢复/` | ✅ | 自动备份 |
| `raw_inbox/` | ✅ | 输入文件 |

---

## 四、文件归属判定优先级

1️⃣ 按**域**分大类：业务（合同/采购/投标/经营）→ wiki/；系统配置/规范 → `_governance/`；脚本 → `tools/`；报告 → `_metrics/reports/`

2️⃣ 按**类型**分子类：日志 → `logs/`；状态 → `cross_index/`；输入 → `raw_inbox/`；已废弃 → `_archive/`

3️⃣ 仍不明确 → 暂放 `_staging/` 询问用户，绝不裸放根目录

---

## 五、命名规范

| 规则 | 示例 |
|:---|:---|
| 文件夹名中文，体现分类含义 | `01_合同模板`、`05_制度法规` |
| 文件名有意义名称，不含时间戳 | `雄安北排_物资采购合同审核报告.md` |
| 涉及外部主体时标注公司 | `雄安北排_xxx` / `雄安京水_xxx` |
| 工具脚本 = 英文小写蛇形 | `health_probe.py`、`auto_fix_p0.py` |
| 配置 = 遵循上游命名 | `filebeat.yml`、`alert_rules.json` |
| **不再生成 docx 除非你明确要求** | 默认只输出 .md |

---

## 六、已融入记忆的关键规则

- **根目录裸放** → 立即移至 `_metrics/reports/` 或对应子目录
- **默认输出 Markdown** → 除非你要求 docx/xlsx
- **`_staging/` 用后即清** → 不持久化
- **`_governance/` safety_check 保护中** → AI 写不进去，需经 `_staging/` 中转
- **报告去 `_metrics/reports/`** → 这是默认落盘路径
- **配置去 `_备份恢复/`** → 同时同步 golden
