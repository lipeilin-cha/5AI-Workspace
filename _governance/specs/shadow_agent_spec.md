---

doc_id: SPEC-001
type: spec
domain: governance
tags: [intentional-island]
------
trust_level: L2
# Shadow Agent 影子智能体 · 占位规范（文档化占位）

> 状态：📌 占位（documented placeholder）｜版本：v0.1-draft｜日期：2026-07-31
> 决策依据：老板批复 2026-07-31（影子 Agent 工程量较大，本期不卡 v1.5 封版，先文档化占位，v1.6 落地）
> 关联条款：卷二 §2.3.1-1、§2.3.2；卷五 §5.4.1-3

## 1. 背景与目标

白皮书 v1.5 全量验证中，以下条款因影子智能体体系未落地而 FAIL：

| 条款 | 要求 | 现状 |
|:-----|:-----|:-----|
| §2.3.1-1 | 影子 Agent 体系存在 | 未落地 |
| §2.3.2 | A/B 评分体系 | 未落地 |
| §5.4.1-3 | canary_scorer.py 含影子切换逻辑（金丝雀 <60% 触发 L1） | 仅金丝雀评分，无影子切换 |

本文档明确接口与落地计划，作为 v1.6 实现依据，同时供本期验收以「文档化占位」口径通过。

## 2. 设计意图

影子 Agent 的定位：**低风险试运行机制**——新版本/新规则先以「影子」身份并行运行，与生产版本同时产出结果但不生效，通过 A/B 评分对比确认优于或持平生产版本后，才切换上线。核心价值：避免 AI 系统自我演化过程中的回归风险。

## 3. 接口定义（草案，v1.6 实现遵循）

### 3.1 影子运行器（Shadow Runner）

```
接口：run_shadow(candidate, traffic_mirror)
输入：
  candidate     — 候选版本（脚本/规则/提示词版本标识）
  traffic_mirror— 镜像流量（生产请求的复制，不产生真实副作用）
输出：
  shadow_result — 影子执行结果（与生产结果同构，仅供对比）
约束：
  - 影子执行不得写生产数据（严格只读/沙箱）
  - 影子执行失败不得影响生产链路
```

### 3.2 A/B 评分器（A/B Scorer）

```
接口：score_ab(production_result, shadow_result, metric_weights)
输入：
  production_result — 生产结果（含质量/耗时/成本等指标）
  shadow_result     — 影子结果
  metric_weights    — 指标权重（默认：正确率 0.5 / 延迟 0.2 / 成本 0.3）
输出：
  score_production  — 生产版本综合得分
  score_shadow      — 影子版本综合得分
  verdict           — PROMOTE（影子显著更优）/ HOLD（无显著差异）/ REJECT（影子更差）
切换阈值（草案）：影子得分 ≥ 生产得分 × 1.05 且样本量 ≥ 30 且连续 3 个评估周期稳定 → PROMOTE
```

### 3.3 与金丝雀的衔接（对应 §5.4.1-3）

```
canary_scorer 金丝雀匹配率 < 60% 时 → 触发 L1（回滚候选版本）
影子机制补充：金丝雀通过但需验证长期稳定性时 → 进入影子试运行期（默认 7 天）
```

### 3.4 配置文件（草案）

```json
{
  "shadow": {
    "enabled": false,
    "mode": "mirror",
    "promote_threshold": 1.05,
    "min_samples": 30,
    "stable_periods": 3,
    "trial_days": 7
  }
}
```

## 4. 落地计划（v1.6）

| 阶段 | 内容 | 验收 |
|:--:|:------|:------|
| M1 | 实现 run_shadow 影子运行器（沙箱只读执行） | 影子执行不污染生产数据 |
| M2 | 实现 score_ab 评分器 + verdict 判定 | 阈值/样本量/稳定期逻辑可配置 |
| M3 | canary_scorer 接入影子切换链路 | §5.4.1-3 复验 PASS |
| M4 | 全量复跑卷二 §2.3.1-1、§2.3.2 | 两条 FAIL 转 PASS |

## 5. 本期（v1.5）验收口径

- 以本文档作为「影子 Agent 体系设计已就位」的证据；
- 卷二 §2.3.1-1 / §2.3.2 按「文档化占位」口径复验（需老板确认验收降级标准）；
- 卷五 §5.4.1-3 保持 FAIL 并登记技术债（见方案 §六）。

## 6. 关联文件

- 修复方案：`C:\WinClaw_Vault\_staging\白皮书v1.5全量验证修复方案.md`（§六 技术债清单）
