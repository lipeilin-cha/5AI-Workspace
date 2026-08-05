# 关键决策记录（key-decisions）

> 跨智能体共享。重大决策按时间倒序追加，留痕可回溯。

| 日期 | 决策 | 原因 | 状态 |
|------|------|------|:--:|
| 2026-07-31 | 网关崩溃后**卸载重装 WinClaw（OpenClaw 2026.7.1-2 / 0790d9f）**，迁移 agents/plugins 恢复 | 旧版 sanitize 注入 `tools.exec.security` 与校验器（只认 `mode`）不兼容，恢复任何备份均触发同一注入，属版本兼容性问题 | ✅ 已执行 |
| 2026-07-31 | 立「**配置修改防崩溃铁律**」：schema 先行 + 五步铁律 + 重启复验守护进程（详见 AGENTS.md / .learnings/LEARNINGS.md LRN-20260731-001） | 2026-07-31 P0 事故防复发 | ✅ 已生效 |
| 2026-07-31 | **老板拍板：保持 full（不收敛）**。重装后 `tools.exec={security:full, ask:off}` 维持现状，不做配置改动 | 老板明确指令“保持 full”；已提示该状态与安全基线（restricted/on-miss）不一致，风险老板知悉并接受 | ✅ 已决策（偏离基线，留痕） |

## [2026-08-05 10:50:44] 批 5b 暂缓（老板批准）
- **决策**：治理知识归位批 5a 完成（提交 dcd2ad7）后，Constitution/规则/ADR/PIR/specs → `01_在用/` 的批 5b **暂缓执行**。
- **原因**：ADR 315 处、规则 33 处、Constitution 32 处引用主要压在 rule_hash_registry（62 处 ADR，125/125 匹配为验收基线）与 knowledge_registry 上；移动需改机器注册表 hash，失配风险 > 目录美观收益。
- **替代形态**：`01_在用/` 已收白皮书正本 + 骨架子目录；一级 ADR/规则/Constitution 原位保留作为在用形态，批 6 规则固化时在 v2.15 写明。
