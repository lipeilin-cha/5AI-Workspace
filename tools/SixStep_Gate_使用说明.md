---
doc_id: SYS-TOOLS-SIXSTEP-001 # Six-Step Gate 使用说明
status: active
last_updated: 2026-08-01
---
# Six-Step Gate 六步法准入闸门 — 使用说明

> v1.6 Headline Feature | 2026-08-01 落地

## 背景

SOUL.md 中的「任务准入六步法」原为文本约束（靠 AI 自觉），本闸门将其工程化为
**机制约束**：pre-commit 钩子在提交代码时强制校验六步法准入证据。

## 六步法定义

理解任务 → 拆解需求 → 提出需求 → 制定方案 → 定验收标准 → 最终确认

## 触发规则

| 场景 | 行为 |
|------|------|
| 提交含 `agents/` 或 `tools/` 下 `.py` 代码 | **必须**有六步法证据，否则 BLOCK |
| 纯文档更新（`.md` 等） | 自动豁免 |
| `SKIP_SIX_STEP=1` 环境变量 | 豁免（留下审计记录到 `logs/six_step_violations.log`） |

## 准入证据写法（commit message 二选一）

1. **显式声明**：`six-step: all` 或 `six-step: 1,2,3,4,5,6`
2. **关键词命中**：至少 3 个六步法关键词（理解/拆解/方案/验收/确认…）

## 集成位置

- 脚本：`tools/six_step_gate.py`
- 钩子：`.git/hooks/pre-commit` Phase 3（adr_gate.py 之后）
- 违规日志：`logs/six_step_violations.log`

## 示例

```bash
# 通过
git commit -m "feat: xxx - 理解需求、拆解模块、制定方案、验收通过 six-step: all"

# 阻断（无证据）
git commit -m "quick fix"   # → [SIX_STEP] FAIL, exit 1

# 文档豁免
SKIP_SIX_STEP=1 git commit -m "docs: 修错别字"
```
