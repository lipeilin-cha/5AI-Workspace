# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (contract.ToUpper())
---
id: CAPABILITY_contract-md
type: 架构规范
domain: 通用
status: active
version: 1.0
effective_date: 2026-07-10
---

# CAPABILITY_contract — 能力分层与代价

## L1 基础能力（免费模型优先）

| 能力 | 描述 | 模型 |
|------|------|------|
| 合同到期扫描 | 每日扫描台账，标记 30 天内到期合同 | GLM-4-Flash |
| 模板匹配 | 根据合同类型推荐模板 | Qwen2.5-7B |
| 台账追加 | JSONL 格式追加合同记录 | 本地脚本 |

## L2 业务能力（主力模型）

| 能力 | 描述 | 模型 |
|------|------|------|
| 合同条款审核 | 七阶段审核协议 | Qwen3.6-35b |
| 风险等级评估 | 基于规则库的条款风险打分 | Qwen3.6-35b |
| 合同摘要生成 | 关键条款提取 | Nemotron-70B |

## L3 高级能力（需审批）

| 能力 | 描述 | 状态 |
|------|------|------|
| 合同条款自动修正建议 | AI 生成修改建议 | ⏳ 待数据积累 |

## 降级路径

1. Qwen3.6-35b 不可用 → DeepSeek-v4-pro
2. DeepSeek 不可用 → Nemotron-70B（仅摘要类）
3. 全部不可用 → 人工使用审核模板对照要点库

