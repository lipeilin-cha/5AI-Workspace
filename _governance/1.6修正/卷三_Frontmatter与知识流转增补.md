# 卷三增补草案：Frontmatter 规范与知识流转

> 状态：Draft（2026-07-29）
> 关联 ADR：ADR-2026-021
> 目标版本：v1.6

---

## 增补一：§3.1.2 Frontmatter 字段规范（修订版）

### 强制字段（所有正式文件）

```yaml
---
id: {唯一标识符，CamelCase 或 snake_case}
type: {document | moc | concept | adr | placeholder}
domain: {procurement | contract_mgmt | finance | bidding | governance | general}
title: "{文件标题}"
status: {active | pending | deprecated | draft}
tags: [标签数组]
created: {YYYY-MM-DD}
---
```

### 字段约束

| 字段 | 约束 | 示例 |
|:---|:---|:---|
| id | 仅允许 [a-z0-9_-]，长度 3-64 | `contract-template-01` |
| type | 必须从枚举值中选择 | `document` |
| domain | 必须从枚举值中选择 | `contract_mgmt` |
| title | 双引号包裹，允许中文 | `"01-物资采购合同（制式版）"` |
| status | 必须从枚举值中选择 | `active` |
| tags | 至少 1 个标签 | `[contract, template, formal]` |
| created | ISO 8601 格式 | `2026-07-29` |

### status 枚举定义

| 值 | 含义 | 验收处理 |
|:---|:---|:---|
| `active` | 正式生效文件 | 必须包含所有强制字段 |
| `pending` | 占位文件，等待转正 | 仅需 id + type + status，豁免其他字段 |
| `draft` | 草稿，在 _staging/dev_wip/ 中 | 不纳入验收检查 |
| `deprecated` | 已废弃，待归档 | 验收脚本跳过，人工定期清理 |

### placeholder 豁免条款（新增）

```
§3.1.2.x Placeholder 豁免规则

type: placeholder 的文件享有以下豁免：
1. 不需要 domain 字段（或设为"pending"）
2. 不需要 tags 数组
3. 不需要 created 日期
4. 至少需要：id + type + status: pending
5. 文件内容可以为空，或仅含占位说明

验收脚本（2.1）在遇到 type: placeholder 时：
- 跳过 domain 检查
- 跳过 tags 检查
- 仅验证 id 存在且非空
```

---

## 增补二：§3.1.3 占位文件转正 SOP

### 转正三步骤

```
Step 1: 内容填充
- 在 _staging/dev_wip/ 中完成文件内容编写
- 确保内容经过人工审核（人类占比 >=80% 原则）
- 确认文件有明确的业务价值（非空壳）

Step 2: Frontmatter 升级
- type: placeholder → type: document
- status: pending → status: active
- 补全 domain、tags、created 字段
- 生成合规的 id

Step 3: ADR 审批 + 迁入 _approved
- 创建 ADR 记录转正决策（包含：原文件、目标路径、业务价值）
- 将文件移动到 _approved/ 对应域目录下
- 更新相关 MOC 的链接
- 运行 rebuild_cross_index.py 更新索引
- Git 提交，留言："feat(domain): Promote {filename} from placeholder to active"
```

### 转正审批模板

```yaml
# ADR 格式（精简版）
id: ADR-2026-0XX
type: adr
domain: {目标域}
status: accepted
title: "转正：{文件名}"
date: {YYYY-MM-DD}

## 背景
{为什么需要转正这个文件？业务场景是什么？}

## 决策
将 {文件名} 从 placeholder 转为 active，迁入 _approved/{domain}/

## 影响
- 索引更新：rebuild_cross_index.py
- MOC 更新：{相关 MOC 文件}
- 链接验证：link_validator.py
```

---

## 增补三：§3.2 链接规范（文件夹链接处理）

### 规则

```
§3.2.x 文件夹链接规范

允许：[[文件夹名/文件名]] 指向具体文件
禁止：[[文件夹名]] 指向目录本身

当 MOC 需要链接到某个目录的入口时：
- 必须在目标目录下存在 MOC 文件
- 链接格式：[[目录名-MOC]] 或 [[目录名/该目录MOC文件名]]
- 禁止裸目录链接

示例：
✅ [[合同模板/00_合同编制工作台]]
✅ [[03_合同模板-MOC]]
❌ [[03_合同模板]]
```

### 验收脚本处理

```
3.2 检查逻辑（v1.6 版）：
1. 扫描所有 [[链接]]
2. 如果链接目标以 / 结尾或对应目录 → [FAIL]
3. 如果链接目标是目录但存在同名 MOC → 自动修正为指向 MOC
4. 如果链接目标是目录且无 MOC → [FAIL] + 建议创建 MOC
```

---

## 验收影响

| 检查项 | v1.5 状态 | v1.6 预期 |
|:---|:---:|:---:|
| 2.1 Frontmatter 完整性 | [PASS] 100% | [PASS] 保持 |
| 2.3 占位文件合规 | [PASS] | [PASS] 增加豁免逻辑验证 |
| 3.2 文件夹链接 | [WARN] 30 条 | [PASS] 规范明确后自动消除 |
| 3.4 孤立节点 | [INFO] 457 个 | [INFO] → 逐步转正 |
| E.11 ADM 规范 | [INFO] | [PASS] 三字段强制 |

---

## 实施步骤

1. 编写 `tools/placeholder_promotion.py`（转正辅助脚本）
2. 更新 `WinClaw_知识库合规验收终验清单_v14.ps1`（v1.4 验收脚本）
3. 执行首批转正：选取 10 个高价值占位文件
4. 运行验收脚本验证
