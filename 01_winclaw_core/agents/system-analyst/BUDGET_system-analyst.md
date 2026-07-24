# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (system-analyst.ToUpper())
---
schema_version: "1.0"
schema_type: "knowledge"
created: "2026-07-08"
updated: "2026-07-08"
version: "v1.0"
business_line: "宪法与进化"
status: "approved"
tags: []
---

# BUDGET_system-analyst — 进化引擎资源预算

| 指标 | 预算 | 说明 |
|------|:--:|------|
| 月 Token | ≤ 10,000 | 分析型任务，非对话密集 |
| 主力模型 | GLM-4-Flash (免费) | 信号筛选 + 报告生成 |
| 降级模型 | Qwen3.6-35B (SVIP) | 复杂提案分析时使用 |
| Cron 执行频率 | 3 次/天 | 07:05 日常 + 周日 + 月 1 日 |
| 单次最大 Token | ≤ 4,000 | 超出则分批 |
| 文件读写限制 | ≤ 20 个/次 | 防止全量遍历 |

