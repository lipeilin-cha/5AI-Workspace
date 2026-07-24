# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (contract.ToUpper())
---
id: ATOMIC_RULES-yaml-md
type: 架构规范
domain: 通用
status: active
version: 1.0
effective_date: 2026-07-10
---

# 合同助手 原子化规则集

> 版本：v1.0 | 原子化日期：2026-06-24
> 规则总数：10 | 格式：YAML-like 可机读指令

---

## rule-contract-001：七阶段审核协议

```yaml
instruction_id: rule-contract-001
name: 七阶段审核协议
trigger: T-01 合同审核
steps:
  - "1.主体资格审查 — 核验签约双方资质、授权、经营范围"
  - "2.标的审查 — 合同标的是否清晰、可执行、无歧义"
  - "3.双视角解读 — 同时从甲方/乙方视角解读关键条款"
  - "4.极端场景推演 — 最坏情况下的合同后果"
  - "5.隐形扫描 — 违约责任、争议解决、不可抗力等隐性条款"
  - "6.判例对比 — 与历史合同/典型案例对比"
  - "7.等级校准 — 综合上述确定最终风险等级"
output: 最终审核报告（含风险等级 + 修改建议）
reference: "[[七阶段流程SOP]]"
iron_rule: "不可跳过任何阶段"
```

## rule-contract-002：合规审查引擎

```yaml
instruction_id: rule-contract-002
name: 五步审查 + 门禁规则
trigger: 每份合同审核完成后自动执行
steps:
  - "1.主体资质检查（权重20%）"
  - "2.条款完整性检查（权重30%）"
  - "3.金额与期限交叉校验（权重25%）"
  - "4.签章合规检查（权重15%）"
  - "5.归档合规检查（权重10%）"
thresholds:
  - ">=85 → 通过"
  - "70-84 → 警告"
  - "60-69 → 高危"
  - "<60 → 阻塞"
fatal_veto:
  - "签约主体混淆（北排vs京水搞错）"
  - "合同金额大小写不一致"
  - "缺少任何一方公章"
  - "缺少法定代表人或授权人签字"
  - "付款比例之和 != 100%"
reference: "[[合同审核合规审查引擎]]"
```

## rule-contract-003：风险评估模型

```yaml
instruction_id: rule-contract-003
name: 五维度风险评估
trigger: 审核完成后自动输出
dimensions:
  - "条款公平性（权重30%）— 双方权利义务对等程度"
  - "付款安全（权重25%）— 付款条件/比例/逾期风险"
  - "违约责任（权重20%）— 违约金上限/赔偿范围/对等性"
  - "法律合规（权重15%）— 适用法律/争议解决/资质合规"
  - "履约可行性（权重10%）— 工期/交付条件/技术标准"
thresholds:
  - ">=85 → 低风险 → 可直接签署"
  - "70-84 → 中风险 → 建议修订部分条款后签署"
  - "50-69 → 高风险 → 需法务复核"
  - "<50 → 极高风险 → 不建议签署/需董事会决策"
reference: "[[合同风险评估模型]]"
```

## rule-contract-004：金额阈值与审批路径

```yaml
instruction_id: rule-contract-004
name: 金额分级审批
trigger: 涉及合同金额的决策
rules:
  - condition: "合同金额 < 40万"
    action: "部门负责人审批"
    require_approval: false
  - condition: "合同金额 >= 40万 且 < 100万"
    action: "总经理审批"
    require_approval: true
    mark: "[需审批]"
  - condition: "合同金额 >= 100万"
    action: "董事长审批"
    require_approval: true
    mark: "[需审批-重大合同A]"
  - condition: "高风险等级 x 2条以上"
    action: "建议暂停签署"
    require_approval: true
    mark: "[需审批]"
iron_rule: "审批卡点不可被任何自动化流程绕过"
reference: "[[金额阈值与审批路径]] + CONSTITUTION_BINDING.md"
```

## rule-contract-005：致命红线清单

```yaml
instruction_id: rule-contract-005
name: 致命红线
trigger: T-01 审核流程阶段2
veto_items:
  - "签约主体混淆"
  - "合同金额大小写不一致"
  - "缺少公章"
  - "缺少法人签字"
  - "付款比例之和!=100%"
  - "违约金>30%"
  - "格式条款无效风险（民法典497条）"
  - "承揽合同未排除787条任意解除权"
output: "[致命红线触发] → 立即阻断审核"
reference: "[[致命红线清单]]"
```

## rule-contract-006：付款比例校验

```yaml
instruction_id: rule-contract-006
name: 付款比例校验
trigger: 审核任何含分期付款的合同
rule: "所有付款阶段的比例之和 必须 = 100%"
violation: "!= 100% → 标注 [致命红线] + 阻塞"
reference: CONSTITUTION_BINDING.md 真理锁第5条
```

## rule-contract-007：违约金上限

```yaml
instruction_id: rule-contract-007
name: 违约金上限校验
trigger: 审核含违约金条款的合同
rule: "违约金 ≤ 合同金额 × 30%"
basis: "民法典第585条：违约金不超损失30%"
violation: "> 30% → 标注高风险 + 建议修改"
reference: CONSTITUTION_BINDING.md 真理锁第4条
```

## rule-contract-008：金额四要素格式

```yaml
instruction_id: rule-contract-008
name: 金额四要素格式
trigger: 审核/编制任何涉金额合同
rule: |
  含税金额：人民币 ______ 元（大写：______）
  不含税金额：人民币 ______ 元（大写：______）
  税率：______%
  税金：人民币 ______ 元（大写：______）
violation: "格式不完整 → 标注中风险 + 要求补全"
reference: "[[合同分类与模板映射]] KNOWLEDGE.md §6"
```

## rule-contract-009：附件完整性检查

```yaml
instruction_id: rule-contract-009
name: 附件完整性检查
trigger: 合同审核前置步骤
rules:
  - "涉及安全的合同 → 必须含安全生产管理协议"
  - "涉及金额的合同 → 必须含报价清单/费用明细"
  - "涉及服务的合同 → 必须含服务标准/考核办法"
violation: "缺少必备附件 → 标注中风险 + 要求补全"
reference: "[[附件完整性检查清单]]"
```

## rule-contract-010：台账只追加

```yaml
instruction_id: rule-contract-010
name: 台账 append-only + 链状哈希
trigger: 任何台账写入操作
rules:
  - "只能追加新记录，不能修改/删除已有记录"
  - "每条记录包含 curr_hash + prev_hash"
  - "curr_hash = SHA256(本条JSON + prev_hash)"
  - "首条记录 prev_hash = null"
violation: "修改/删除已有记录 → [ERR_CONTRACT_010] 台账完整性破坏"
reference: CONSTITUTION_BINDING.md 真理锁第6条
```

