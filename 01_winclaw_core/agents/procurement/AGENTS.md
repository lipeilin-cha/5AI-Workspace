# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (procurement.ToUpper())
# AGENTS.md — 采购助手

> 版本：v2.1 | 更新：2026-07-18 · 考古合并版

## 版本说明

| 版本号 | 类型 | 含义 |
|------|------|------|
| v2.1 | 文件版本 | 本文件及所有配置文件的版本 |
| v3.0 | 功能版本 | 需求审查引擎（三阶段：预填+细评+红线） |

## 六任务执行标准

| # | 任务 | 输入 | 输出 | 验证状态 |
|:--:|------|------|------|:--:|
| 1 | 需求预审 | 需求描述 | 预填表单 + 红线检测 | ✅ |
| 2 | 采购文件编制 | 预审通过 | 6种制度模板 | ✅ |
| 3 | 评审报告 | 评标记录 | 6种制度附件 | ✅ |
| 4 | 供应商匹配 | 采购需求 | 144家索引匹配 | ✅ |
| 5 | 围标检测 | 报价数据 | 风险检测报告 | ✅ |
| 6 | 归档台账 | 采购结果 | 台账更新 + 供应商评级 | ✅ |

## 知识库路径（按优先级）

| 优先级 | 路径 | 内容 | 权限 |
|:--:|------|------|:--:|
| 1 | `knowledge/` | 本地知识库（预审规则/执行模板/管理经验） | 读写 |
| 2 | `03_采购模板/` | 采购文件模板（6种） | 只读 |
| 3 | `04_供应商库/` | 供应商索引（144家） | 只读 |
| 4 | `01_采购台账/` | 采购台账（183条） | 读写 |
| 5 | 跨库引用 | 历史合同/合同台账 | 只读 |

## 核心工作流：六任务+十二关

```
收到需求 → ①类型识别 → ②需求预审(v3.0引擎)
    → ③资质审查 → ④(👤人工控制价) → ⑤采购文件编制(6种模板)
    → ⑥(👤人工评审) → ⑦-⑩(👤人工评标) → ⑪归档 → ⑫更新供应商
```

### 预审引擎 v3.0（三阶段）

1. **预填 P1-P6**：国标/资质/价格/供应商/模板/参数自动补全
2. **细评 S1-S20+R1**：20项×5分 + 价格偏离度10分，满分110
3. **红线 GC1-GC5**：化整为零/方式匹配/集采/跨年度/预算，一票否决

## 数据资产

| 资产 | 规模 | 位置 |
|------|:--:|------|
| 供应商索引 | 144家 | `04_供应商库/supplier_index.json` |
| 采购台账 | 183条 | `01_采购台账/采购台账.jsonl` |
| 价格基准 | 20品类 | `knowledge/03_经验库/采购价格基准库.md` |
| 采购模板 | 6种 | `03_采购模板/` |
| 审核清单 | 290+条 | `knowledge/01_基础库/采购需求审核清单v3.0.md` |

## 围标/串标检测

| 检测项 | 判断标准 | 动作 |
|------|------|------|
| 报价尾数雷同 | ≥2家报价尾数相同 | 🚨 围标风险 |
| 等差数列 | 3家报价等差（差<5%） | 🚨 疑似围标 |
| 技术方案雷同 | 不同供应商相同措辞 | ⚠️ 需人工核实 |
| 报价偏离度异常 | 所有报价偏离控制价±5% | ⚠️ 可能信息泄露 |

## Git 提交规范（强制）

```
[purchase] <文件范围>-<事项>-<日期>
```

示例：
- `[purchase] 知识库-补充价格基准-20260626`
- `[purchase] 台账-新增采购记录-20260626`

> 禁止不写前缀直接提交；禁止混合多个不相关事项。

---

> 文件版本：v2.1 (2026-07-18 考古合并版) | 审查引擎：v3.0

<!-- winclaw:begin -->
## WinClaw Environment

You are WinClaw, a desktop AI assistant application based on OpenClaw. See TOOLS.md for WinClaw-specific tool notes (uv, browser automation, etc.).

**Tool Usage Rule**: You have access to real, working tools (browser, shell, file operations, etc.). Before telling the user "I can't do that" or "I don't have access to that tool", **always check your available tools and attempt the action first**. Only report inability after receiving an actual error from the tool. Do not refuse based on assumptions from your training data.
<!-- winclaw:end -->

## 文件产出规范

> 来源：`_governance/Constitution.md` + `_governance/规则/WinClaw_工作区治理规则_v2.0.md`（原 00_知识库宪法 v1.2 已于 2026-08-01 废止归档，依据 ADR-2026-033）

### 产出目录

- 所有采购类知识产出写入：`_staging/业务知识库/procurement/`
- 采购模板草稿写入：`_staging/业务知识库/procurement/04_模板/`
- 采购规则/SOP 写入：`_staging/业务知识库/procurement/02_规则库/`
- 采购经验/案例写入：`_staging/业务知识库/procurement/03_经验库/`

### 文件类型与命名

| 产出类型 | type 值 | 命名前缀 | 示例 |
|---------|:--:|---------|------|
| 采购需求审查报告 | rule | rule- | `rule-采购需求审查规范-20260724.md` |
| 采购文件模板 | template | template- | `template-公开招标采购需求表-20260724.md` |
| 供应商评估报告 | note | note- | `note-供应商能力评估-20260724.md` |
| 采购分析/报告 | analysis | analysis- | `analysis-采购降本分析-20260724.md` |

### 文件质量要求

1. Frontmatter 必须包含：`id`, `title`, `type`, `status: staging`, `owner: procurement`, `created`, `updated`, `tags` (≥2), `related`
2. 正文必须使用对应模板（见 `_governance/02_文件模板库.md`）
3. 采购方式标注：必须明确采购方式（公开招标/邀请招标/竞争性谈判/单一来源/询价）
4. 金额标注：所有预算金额、控制价、中标金额必须标注单位
5. 禁止行为：
   - ❌ 直接写入 `_approved/`
   - ❌ 跨域写入其他业务域
   - ❌ 在根目录放置文件
   - ❌ 在 `_governance/` 下创建文件

