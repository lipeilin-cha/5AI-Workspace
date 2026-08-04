---

doc_id: ADR-015
id: ADR-2026-032-winclaw-startup-failure-root-cause
type: adr
domain: governance
status: accepted
title: "ADR-2026-032：WinClaw 重装打不开的根因与铁律"
date: 2026-07-31
author: 李培林
decision: "WinClaw 启动故障根因 = 长路径截断 + Schema 版本不兼容 + 非法字段恢复 + 只读锁定四因叠加。固化铁律：重装前开长路径（需重启生效）、仅为我安装、临时关 Defender、最小配置启动、禁止外部脚本写 openclaw.json；adr_gate 合规检查项由 allowedPaths/deniedPaths/sandbox 改为 tools.profile == full。"
alternatives:
- "补回 allowedPaths/deniedPaths/sandbox 顶层字段以通过 adr_gate（否决：当前引擎 schema 实测无此键，补回即 Gateway 启动失败，重蹈当日 P0 覆辙）"
- "外部脚本强制覆盖 sanitize 写入结果（否决：触发 EPERM/校验死循环）"
- "attrib +R 锁定配置防改写（否决：sanitize/Doctor 无法写入，陷入 EPERM 死循环）"
consequences: "正面：最小配置稳定启动、避免 6 小时 debug 复发、解开 P0 commit 阻塞。负面：tools.exec.security=full/ask=off 与安全基线 restricted/on-miss 不一致（老板 2026-07-31 21:37 已决策保持 full，留痕）；adr_gate.py 需同步修改检查项，否则 P0 commit 持续阻塞。"
tags:
- adr
- governance
- winclaw
- p0
created: '2026-07-31'
---
trust_level: L2
# ADR-2026-032：WinClaw 重装打不开的根因与铁律

## 背景

2026-07-31 全天反复验证，WinClaw 2.5.3 重装后多次打不开，累计约 6 小时 debug。本文档固化根因分析与防复发铁律，供今后所有会话读取，避免重复踩坑。

## 一、根本原因（Root Cause）

2026-07-31 一整天的反复验证表明，WinClaw 2.5.3 重装后打不开是**四个独立故障叠加**的结果，缺一不可：

🔴 **故障 1：Windows 260 字符路径长度限制导致安装不完整**

WinClaw 打包的 OpenClaw 引擎内部有大量长路径文件，Windows 10 默认 260 字符限制会让安装器静默截断或跳过文件，表现就是：
- 服务启动失败
- 日志里出现 `EPERM: operation not permitted, rename ...`
- 表面看是"配置问题"，实质是"安装根本没完整"

这是第一次重装后打不开的元凶。

🔴 **故障 2：配置 Schema 版本不兼容（最核心）**

WinClaw 2.5.3 桌面端的 sanitize 逻辑与打包的 OpenClaw 引擎校验器之间存在版本兼容性断裂：

| 组件 | 行为 |
|---|---|
| WinClaw sanitize | 启动时会主动写入 `tools.exec.security="full"`、`tools.exec.ask="off"` |
| 旧引擎校验器（2026.6.5） | 只认 `tools.exec.mode`，不认 `security` → 报 `tools.exec.security: Invalid input` |
| 新引擎校验器（2026.7.1-2，重装后） | 同时接受 `mode` 与 `security` → 配置合法，正常启动 |

关键事实（OpenClaw 官方文档，2026.3.2+ 版本后）：正确的配置结构是 `exec` 必须作为 `tools` 的子节点，不能是顶层键：

```json
{
  "tools": {
    "profile": "full",
    "exec": {
      "security": "full",
      "ask": "off"
    }
  }
}
```

根因本质：**旧引擎校验器不认识新字段**（只认 mode），而非"sanitize 写入方式不一致"。与 LRN-20260731-001 完全一致。

🔴 **故障 3：旧 golden 配置包含引擎拒绝的字段**

尝试恢复的 openclaw.golden.json 包含顶层键：

```json
{
  "allowedPaths": [...],
  "deniedPaths": [...],
  "sandbox": { "mode": "all" }
}
```

这些顶层键在当前 OpenClaw 引擎中不是合法字段（实测：`config.schema.lookup` 对 `allowedPaths`、`sandbox` 返回 `schema_path_not_found`；`tools` 顶层 `additionalProperties:false` 且无这些子键；仅 `tools.sandbox` 为合法子节点）。"Unrecognized keys" 错误直接导致 Invalid config，Gateway 拒绝启动。

🔴 **故障 4：文件只读锁定导致 EPERM 死循环**

当 openclaw.json 被 `attrib +R` 锁定后：
- WinClaw sanitize 想改配置 → `EPERM: operation not permitted, rename`
- Doctor 想修复配置 → 同样 EPERM
- Gateway 引擎校验失败 → 启动失败
- WinClaw 界面卡死

## 二、必须永远记住的 10 条铁律

⛔ **铁律 1：重装前必开长路径**

```powershell
# 管理员 CMD 执行（注意：必须带 /v 键名与 /t 类型）
reg add "HKLM\SYSTEM\CurrentControlSet\Control\FileSystem" /v LongPathsEnabled /t REG_DWORD /d 1 /f
```

**需重启系统生效**，且只对支持长路径 API 的安装器有效。不开长路径 = 安装必然不完整 = 必然打不开。

⛔ **铁律 2：重装时必须选"仅为我安装"**

选"为所有用户安装" → 写入 Program Files → 权限不足 → `PermissionError: [WinError 5]`。

⛔ **铁律 3：重装前临时关闭 Windows Defender 实时保护**

杀软会拦截安装包解压，导致文件缺失。装完立即恢复。

⛔ **铁律 4：绝对不要手动恢复包含以下字段的旧配置**

```json
"allowedPaths": [...]      // ❌ 非法顶层键（schema 实测不存在）
"deniedPaths": [...]       // ❌ 非法顶层键
"sandbox": { "mode": "all" }  // ❌ 非法顶层键（仅 tools.sandbox 合法）
```

任何包含这些顶层字段的 openclaw.json 都会导致 Gateway 启动失败。

⛔ **铁律 5：禁止用 PowerShell 序列化/脚本改写 openclaw.json 的复杂结构**

WinClaw 官方明确警告这会导致配置损坏。分两层：
- **绝对禁止**：`ConvertTo-Json` 序列化复杂配置（默认深度 2、Unicode 转义、BOM 注入都会损坏配置）；用脚本程序化改写/合并配置。
- **应急例外**：手写**最小纯文本 JSON**（如急救流程中的最小配置）可用 Set-Content，但必须：① UTF-8 **无 BOM**（PowerShell 5.1 的 `-Encoding UTF8` 会写 BOM，建议 `[System.IO.File]::WriteAllText` 或 PS7 的 `-Encoding utf8NoBOM`）；② 写完必须 `openclaw config validate` 验证。
- **优先方式**：`openclaw config set`（CLI 命令）、`openclaw doctor --fix`（自动修复）、或手工编辑后 validate。

⛔ **铁律 6：绝对不要对 openclaw.json 使用 attrib +R 只读锁定**

只读锁定会导致 WinClaw sanitize 和 Doctor 都无法写入，陷入 EPERM 死循环。

⛔ **铁律 7：遇到 Invalid config 时的正确最小配置**

```json
{
  "tools": {
    "profile": "full",
    "exec": {
      "security": "full",
      "ask": "off"
    }
  },
  "gateway": {
    "mode": "local",
    "port": 14918,
    "bind": "loopback"
  }
}
```

经过当天实测能够启动 Gateway 的最小合法配置；且与重装后当前稳定运行的配置结构一致（已实证）。

⛔ **铁律 8：服务打不开时，第一时间看日志**

真实日志目录（实测存在）：

```
%APPDATA%\winclaw\logs
```

（注意：`.auto-coder-rag\logs\app.log` 路径不存在，勿用。）最后 50 行决定是什么错：
- `EPERM: rename` → 路径长度问题或文件被锁/进程占用
- `Invalid config` → 配置字段不兼容
- `Address already in use / 9199` → 端口占用
- `PermissionError: [WinError 5]` → 安装时权限不足

⛔ **铁律 9：修复流程的标准顺序**

1. 完全退出 WinClaw（托盘图标 → 退出）
2. 全杀进程：`Get-Process -Name "*WinClaw*" | Stop-Process -Force`
3. 解锁配置目录：`attrib -R "$env:APPDATA\winclaw\.openclaw\*"`（注意加 `-Recurse` 递归解锁子目录）
4. 清理 clobbered 文件：`Remove-Item "$env:APPDATA\winclaw\.openclaw\*.clobbered.*"`
5. 写入最小合法配置（铁律 7，注意铁律 5 的编码要求）
6. `openclaw config validate` 验证
7. 手动启动 Gateway：`node openclaw.mjs gateway --port 14918 --allow-unconfigured`
8. 确认端口 14918 监听后，再启动 WinClaw UI

⛔ **铁律 10：配置版本不匹配时的诊断命令**

```powershell
node "$env:LOCALAPPDATA\Programs\WinClaw\resources\openclaw\openclaw.mjs" config validate
```

如果输出 `written by version 2026.7.1-2, but this command is running 2026.6.5`，说明配置 schema 版本 > 引擎版本，必然出现兼容性问题。

## 三、当天验证通过的"急救启动流程"

当 WinClaw 重装后打不开时，按此流程操作：

```powershell
# 1. 清理战场
Get-Process -Name "*WinClaw*" -ErrorAction SilentlyContinue | Stop-Process -Force
Get-Process -Name "node" -ErrorAction SilentlyContinue | Where-Object {
    $_.CommandLine -like "*openclaw*"
} | Stop-Process -Force
Start-Sleep 3

# 2. 解锁并清理（递归解锁子目录）
$targetDir = "$env:APPDATA\winclaw\.openclaw"
Get-ChildItem $targetDir -Force -Recurse -ErrorAction SilentlyContinue | ForEach-Object { attrib -R $_.FullName 2>$null }
Remove-Item "$targetDir\*.clobbered.*" -Force -ErrorAction SilentlyContinue

# 3. 写入最小配置（注意：UTF-8 无 BOM；写完必须 validate）
$minimal = @'
{
  "tools": { "profile": "full", "exec": { "security": "full", "ask": "off" } },
  "gateway": { "mode": "local", "port": 14918, "bind": "loopback" }
}
'@
[System.IO.File]::WriteAllText("$targetDir\openclaw.json", $minimal, (New-Object System.Text.UTF8Encoding($false)))

# 4. 验证
$openclawBin = "$env:LOCALAPPDATA\Programs\WinClaw\resources\openclaw\openclaw.mjs"
$gatewayDir = "$env:LOCALAPPDATA\Programs\WinClaw\resources\openclaw"
Push-Location $gatewayDir
node "$openclawBin" config validate
Pop-Location

# 5. 手动启动 Gateway
Start-Process -FilePath "node" -ArgumentList "`"$openclawBin`" gateway --port 14918 --allow-unconfigured" `
    -WorkingDirectory $gatewayDir -NoNewWindow
Start-Sleep 6

# 6. 确认端口后启动 UI
$conn = Get-NetTCPConnection -LocalPort 14918 -ErrorAction SilentlyContinue
if ($conn -and $conn.State -eq 'Listen') {
    Start-Process "$env:LOCALAPPDATA\Programs\WinClaw\WinClaw.exe"
    Write-Host "🎉 WinClaw 已启动" -ForegroundColor Green
}
```

## 四、长期架构决策（已与用户确认）

| 决策点 | 结论 |
|---|---|
| 配置 truth source | `tools.profile: "full"` 是合法且足够的权限声明，不需要 allowedPaths/deniedPaths/sandbox |
| tools.exec.security 值 | `"full"` 是 WinClaw 2.5.3 sanitize 自行写入的，新引擎接受 → 接受 sanitize 的结果，不要试图用外部脚本覆盖 |
| 文件锁定策略 | 永不对 openclaw.json 使用 attrib +R |
| 配置修改方式 | 只用 openclaw config set 命令或 openclaw doctor --fix，禁用 PowerShell 序列化/脚本改写 JSON（最小配置应急写入除外，须无 BOM + validate） |
| adr_gate 合规检查 | P1 阶段必须修改：把"检查 allowedPaths/deniedPaths/sandbox"改为"检查 tools.profile == full" |
| 重装流程标准化 | 开长路径 → 仅为我安装 → 关 Defender → 最小配置启动 → GUI 逐步恢复 |

## 五、一句话总结

WinClaw 2.5.3 的 sanitize 逻辑与打包的 OpenClaw 引擎存在 Schema 兼容性问题。任何试图用外部脚本"修复"配置的行为都会触发死循环。唯一稳定的用法是：让 WinClaw 用最小配置自己启动，所有个性化配置通过 GUI 或 openclaw config set 命令设置。

## 六、落盘审核修正说明（2026-07-31）

本文档由老板提供的复盘原文经实机验证后修正以下 6 处后固化：

1. **故障数量**：原文"三个独立故障"与所列 4 项不符 → 改为"四个独立故障"。
2. **故障 2 根因表述**：精确化为"旧引擎（2026.6.5）校验器只认 `exec.mode`、不认 `security`；新引擎（2026.7.1-2）两者都接受"，与 LRN-20260731-001 对齐。
3. **铁律 1 命令**：原文 reg 命令缺 `/v LongPathsEnabled` 与 `/t REG_DWORD`（照抄执行无效）→ 已补全，并注明需重启系统生效。
4. **铁律 5 自相矛盾消歧**：原文"禁止 Set-Content"与急救流程第 3 步冲突 → 明确禁止的是 ConvertTo-Json 序列化/脚本改写；最小纯文本应急写入可行但须 UTF-8 无 BOM + validate。
5. **铁律 8 日志路径**：原文 `.auto-coder-rag\logs\app.log` 实测不存在 → 更正为 `%APPDATA%\winclaw\logs`（实测存在）。
6. **急救流程第 2 步**：解锁命令补 `-Recurse`（原仅解锁顶层文件）。

**联动结论（重要）**：本 ADR 的 adr_gate 修改建议可解开当日 22:28 记录的 P0 commit 阻塞——原待办"补回 allowedPaths/deniedPaths/sandbox 以通过 adr_gate"经 schema 实测为**错误路径**（补回即启动失败）；正确解是修改 adr_gate.py 检查项为 `tools.profile == full`。此变更须走配置五步铁律并同步 golden。

## 七、验证标准

- [ ] 重装/启动按铁律执行，不再出现 EPERM / Invalid config / WinError 5
- [ ] `adr_gate --pre-commit` 通过，P0 commit 恢复
- [ ] 最小配置（铁律 7）可启动 Gateway（已实证：当前运行配置即此结构）
- [ ] `config.schema.lookup` 确认新版本合法字段后再改任何配置
