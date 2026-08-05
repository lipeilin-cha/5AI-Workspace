---

doc_id: ASSET-029
id: doc-accept-安全合规-20260731
type: document
domain: whitepaper
status: active
---
trust_level: L2
# 安全合规验收验收报告（白皮书 v1.5）

- 验收对象：安全合规验收
- 综合评分：**85/100**
- 验收日期：2026-07-31
- 验收依据：白皮书 v1.5 全量验证（413 条款，严格口径 90.3% PASS，判定 HEALTHY）

## 验收结论

exec.security=restricted、ask=on-miss、gateway.bind=loopback、deniedPaths 4 项红线就位；.env 密钥为占位符待真实密钥（扣分项）。

## 评分细则

- 核心指标达成率：85%
- 遗留项：详见《白皮书v1.5全量验证报告_FINAL_20260731.md》FAIL 清单与技术债遗留声明
