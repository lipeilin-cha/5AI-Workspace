---
id: governance-sop-v1
type: governance
domain: system
status: active
version: 1.0
effective_date: 2026-07-22
review_cycle: 季度
trust_level: L3
owner: lipeilin
tags: [宪法, SOP, 自动化门禁]
---

# WinClaw 工作区操作条例 (Operational SOP)

**版本**: 1.0
**生效日期**: 2026-07-22
**适用范围**: `C:\WinClaw_Vault` 全目录
**最高准则**: 违反本条例如触发 `L0_death_penalty`，立即归档至 `_archive/L0_graveyard`。

## 1. 文件生命周期流（唯一真理）

严禁跳步。所有文件必须遵循此流动路径：

> `外部/临时` → `_staging`（草稿/待审）→ `_approved`（正式/可用）→ `_archive`（废弃/历史）

- **_staging**：默认丢弃区。AI 生成的初稿、临时想法、未经验证的碎片。
  - *清理策略*：每日自动清理 7 天前未移动的 Markdown 文件。
- **_approved**：核心资产区。仅存放经人工确认的业务知识、SOP、宪法、案例。
  - *准入条件*：文件名必须符合命名规范，且内容不含 "TODO"、"临时"、"草稿"。
- **_archive**：不可修改区。仅存放已失效的合同、过期的政策、L0 死刑文件。
  - *操作*：仅允许 Append（追加），严禁 Delete（删除）。

## 2. 命名与结构规范（物理防线）

### 2.1 目录深度限制
- **最大深度**：4 级（含根目录）。
- **禁止**：嵌套超过 4 层的目录结构（如 `a/b/c/d/e`）。
- **理由**：超过 4 级的知识难以被检索和维护。

### 2.2 文件名规范 (Strict)
- **通用格式**：`[YYYYMMDD]_[Domain]_[Description]_[Version].[ext]`
  - *例*：`20240722_contract_NDA_Template_v1.2.md`
- **禁止**：
  - 空格（必须用下划线 `_`）。
  - 中文全角字符（防止编码地狱）。
  - 模糊词汇（`new`、`final`、`copy`、`123`）。
  - 超过 80 个字符的文件名。

### 2.3 四大业务域边界 (Hard Wall)
AI 和人都不得混淆以下目录的用途：
- `bidding_mgmt`：仅限投标流程、标书、报价。
- `business_analysis`：仅限经营数据、财报分析、市场洞察。
- `contract_mgmt`：仅限合同范本、风险条款、签署记录。
- `procurement_mgmt`：仅限供应商库、采购流程、订单记录。
- **违规后果**：跨域存放文件，触发 `L0_death_penalty`。

## 3. 内容准入规范（逻辑防线）

### 3.1 M1 元数据头（强制）
所有进入 `_approved` 的 `.md` 文件，头部必须包含以下 YAML Front Matter：
```yaml
---
trust_level: L1  # L1: 已审核, L2: 核心资产, L3: 宪法
source: 人工录入  # 或 AI生成-需复核, 外部导入
owner: lipeilin
tags: [合同, 风险]
review_date: 2026-12-31  # 定期复审日期
---
```
- **无头文件**：视为 L0 垃圾，自动拒收。

### 3.2 禁止内容
- **代码片段**：严禁在 `.md` 中粘贴超过 20 行的代码（应存入 `01_winclaw_core/skills` 或代码库）。
- **二进制依赖**：严禁在 `_approved` 内存放 `.exe`、`.dll`、`.zip`（PDF 扫描件除外）。
- **密码/密钥**：严禁明文存储。必须使用 `security_policy.json` 引用或环境变量。

## 4. AI 行为约束（Agent Protocol）

1. **写入限制**：AI 默认只能写入 `_staging`。除非收到明确的 `@approve` 指令，否则无权写入 `_approved`。
2. **检索范围**：AI 检索知识时，优先检索 `_approved`，其次 `_staging`。检索 `_archive` 需特殊授权。
3. **自我修正**：AI 发现自身生成的内容违反本条例（如文件名不规范），必须在同一会话内自行修正，否则触发自杀式清理。

## 5. 维护与清理（House Keeping）

1. **每日**：自动运行 `L0_death_penalty` 扫描，清理 `_staging` 垃圾。
2. **每周**：人工复核 `_staging` 内容，决定迁移或删除。
3. **每月**：检查 `_approved` 中 `review_date` 到期的文件，进行更新或归档。
4. **L0_graveyard 清理**：文件移入墓地后保留 **30 天**，期满后由门禁脚本物理删除，不可恢复。

## 6. 违规处理（Enforcement）

| 等级 | 触发条件 | 处置 |
|:---:|---------|------|
| Level 1 | 文件名不规范 | AI 自动重命名 |
| Level 2 | 内容过期 / 无 M1 头 | 移入 `_staging/quarantine` |
| Level 3 | 恶意破坏 / 重复造垃圾 | 移入 `_archive/L0_graveyard`，记录 SHA256 指纹，禁止再次导入 |

## 7. 宪法引用链

本条例依据 `shared_CONSTITUTION.md` §1（命名规范）、§2（修改权限）及 §3（违规惩罚）制定，为其下层执行细则。
任何对 SOP 的修改，须同步更新 `shared_CONSTITUTION.md` 的引用版本号。
