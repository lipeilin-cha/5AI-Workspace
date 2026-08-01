# LEARNINGS.md — 经验教训

> 由 self-improvement 技能维护。用户纠正、知识缺口、最佳实践均在此记录。
> 广泛适用的教训会提升（promote）到 AGENTS.md / TOOLS.md / SOUL.md / MEMORY.md。

---

## [LRN-20260731-001] config_change_schema_check（配置修改防崩溃铁律）

**Logged**: 2026-07-31T21:35:00+08:00
**Priority**: critical
**Status**: promoted
**Area**: config

### Summary
2026-07-31 阶段 E 后重启 WinClaw，Gateway 无法启动（`tools.exec.security: Invalid input`）。根因：旧版校验器只认 `tools.exec.mode`，Doctor/sanitize 在重启时注入 `security` 字段导致 strict 校验失败；恢复任何备份都触发同一注入。最终卸载重装（OpenClaw 2026.7.1-2）解决，新版 schema 同时接受 mode/security。

### Details
- 触发点：final_verify.py 3 Bug 修复 → 重启 WinClaw → sanitize 注入 `tools.exec.security:"full"` → 旧版 Gateway 校验器（只认 mode）拒绝 → 启动失败
- 关键认知：`openclaw config validate` 通过 ≠ Gateway 能启动（validate 忽略旧字段，启动时 sanitize 注入后做 strict 校验）
- 当日 19:17 已发生第一次 Doctor 清洗（exec.security→full、sandbox→null、bind→null），当时 golden 覆盖 + 守护进程拉起恢复；阶段 E 后第二次触发不可恢复
- 重装后版本：OpenClaw 2026.7.1-2 (0790d9f)；schema 中 tools.exec 同时含 mode 与 security（均可选、additionalProperties:false）
- 现状核查（重装后）：`tools.exec = {"security":"full","ask":"off"}`，与 AGENTS.md 安全基线（restricted + on-miss）不一致，待老板决策是否收敛（勿擅动，改配置本身有风险）

### 防复发铁律（已 promote）
1. **改 openclaw.json 前必查 schema**：`gateway config.schema.lookup`（path=目标字段），确认当前版本合法字段名，绝不写入 schema 之外的字段
2. **配置五步铁律不可跳**：备份 → 编辑 → `openclaw config validate` → 同步 golden → `gateway restart`；重启后 30s 内复验 Gateway 正常 + 守护进程（restore_golden/watch_config）在线
3. **脚本修复配置类文件后**：重启前先 validate，并预判 Doctor/sanitize 是否会在启动时改写配置；重启后立即确认 Gateway 存活
4. **Gateway 启动失败时**：先读错误信息判断是否指向 tools.exec 等字段（版本兼容性问题），不要盲目反复恢复备份（恢复备份同样触发 sanitize 注入）
5. **WinClaw 升级/重装后**：用 config.schema.lookup 核对 schema 变化（如 mode vs security），并同步更新 AGENTS.md 中的基线字段名
6. **守护进程必须在重启后确认在线**：`Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where CommandLine -match 'restore_golden|watch_config'`，否则 Doctor 清洗无人恢复

### Metadata
- Source: conversation | error
- Related Files: openclaw.json、openclaw.golden.json.11、final_verify.py、AGENTS.md、TOOLS.md
- Tags: gateway, config, sanitize, doctor, exec-security, reinstall, schema
- Pattern-Key: harden.config_schema_check
- Recurrence-Count: 2（19:17 第一次 Doctor 清洗 + 21:0x 第二次崩溃）
- First-Seen: 2026-07-31T19:17:00+08:00
- Last-Seen: 2026-07-31T21:0x:00+08:00
- Promoted: AGENTS.md, TOOLS.md, MEMORY.md

---
