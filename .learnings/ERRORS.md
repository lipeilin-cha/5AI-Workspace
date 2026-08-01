# ERRORS.md — 错误与故障日志

> 由 self-improvement 技能维护。每次命令/操作/服务失败即追加。
> 格式：`## [ERR-YYYYMMDD-XXX] 名称`，含 Error / Context / Suggested Fix / Metadata。

---

## [ERR-20260731-001] gateway_startup_failure（tools.exec.security Invalid input）

**Logged**: 2026-07-31T21:35:00+08:00
**Priority**: critical
**Status**: resolved
**Area**: config

### Summary
阶段 E（final_verify.py 3 Bug 修复）完成后重启 WinClaw，Gateway 无法启动：`tools.exec.security: Invalid input`。最终卸载重装（OpenClaw 2026.7.1-2 / 0790d9f）恢复。

### Error
```
tools.exec.security: Invalid input
openclaw config validate ✅ 通过（忽略旧字段）
Gateway 启动 ❌ 失败（sanitize 注入 security 字段后 strict 校验拒绝）
恢复任何备份 → 同样触发 sanitize 注入 → 同样失败
```

### Context
- 操作链：阶段 C/D 顺利收官（WinClaw 正常）→ 阶段 E 执行 final_verify.py 3 个 Bug 修复（Test-Path 正则、`^id:` MULTILINE、`ls _staging` 宽松）→ 修复后重启 WinClaw → Gateway 崩溃
- 前置事件（当日 19:17）：第一次 Doctor 清洗（exec.security→full、sandbox→null、bind→null、deniedPaths=0），当时用 golden 覆盖 + 拉起守护进程恢复（GATEWAY_RECOVERED_20260731_195242.txt）
- 本质：不是 final_verify.py 破坏配置，也不是备份好坏问题，而是**旧版 WinClaw 校验器只认 `tools.exec.mode`，而 Doctor/sanitize 在重启时强制注入 `tools.exec.security` 字段** → 版本兼容性缺陷在本次重启暴露
- 环境：Windows 10.0.26200 (x64)；重装前旧版 → 重装后 OpenClaw 2026.7.1-2 (0790d9f)
- 恢复方式：控制面板无卸载入口 → npm/手动清理 → 重装 → 迁移 agents/plugins → 恢复

### Suggested Fix（已执行）
卸载重装 WinClaw；重装后 schema 同时接受 `mode` 与 `security`（均可选字段），配置可正常加载。
后续预防见 LRN-20260731-001（已提升至 AGENTS.md / TOOLS.md / MEMORY.md）。

### Metadata
- Reproducible: yes（旧版配置含 security 字段 + 任意重启即复现）
- Related Files: `C:\Users\lipeilin\AppData\Roaming\winclaw\.openclaw\openclaw.json`、`C:\WinClaw_Vault\_备份恢复\openclaw.golden.json.11`、`final_verify.py`
- See Also: LRN-20260731-001

---
