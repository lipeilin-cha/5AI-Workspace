# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (procurement.ToUpper())
---
id: CAPABILITY_purchase-md
type: 架构规范
domain: 通用
status: active
version: 1.0
effective_date: 2026-07-10
---

# CAPABILITY_purchase — 能力分层与代价

## L1 基础能力

| 能力 | 描述 | 模型 |
|------|------|------|
| 供应商资质核验 | 对照资质清单逐项检查 | Qwen2.5-7B |
| 历史价格查询 | 从台账提取同类采购价格 | 本地脚本 |
| 采购需求完整性检查 | 对照检查清单 | GLM-4-Flash |

## L2 业务能力

| 能力 | 描述 | 模型 |
|------|------|------|
| 三家比价分析 | 价格偏离度/加权均价/异常检测 | Qwen3.6-35b |
| 供应商综合评估 | 5维评分（价格/质量/交付/资质/服务） | Qwen3.6-35b |
| 采购风险分析 | 供应风险/价格风险/合规风险 | Qwen3.6-35b |

## 降级路径

1. Qwen3.6-35b → DeepSeek-v4-pro
2. 全部不可用 → 手动 Excel 比价

