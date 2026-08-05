---

doc_id: WORK-001
id: document-ops-quickref-troubleshooting-20260731
type: document
domain: ops
status: active
created: 2026-07-31
title: AI系统快速参考卡_故障速查增补
owner: 李培林
---
trust_level: L1

# AI系统快速参考卡 · 故障速查增补（第 4、5 条）

> 状态：**已落盘**（老板 2026-07-31 19:12 裁定方案 B → 其他工作文件/；v1.6 评估迁入 _approved/系统建设/）
> 生成：2026-07-31 19:15 | 已落盘其他工作文件/（源稿留 _staging 审计）
> 关联事件：当日 WinClaw 无法启动（NODE_OPTIONS 残留）+ Doctor 清洗 2 次（skills 禁用 / exec.security 回退 full）

---

## ⚠️ 侦查发现（草案前置事实，务必先读）

1. **目标文件 `AI系统快速参考卡.md` 不存在**。AGENTS.md/TOOLS.md 引用的路径
   `00_大脑_Obsidian/_approved/业务知识库/00_系统建设/AI系统快速参考卡.md` 为 v6.0 考古合并版的**过时残留**：
   - `00_大脑_Obsidian/` 目录不存在
   - `_approved/业务知识库/` 不存在
   - 实际知识库结构：`C:\WinClaw_Vault\_approved\` 按业务域分目录（bid / bidding / contract_mgmt / finance / procurement / proposed_rules / syntheses / whitepaper / 设计思想溯源）
   - **结论：本增补不是"插入现有章节"，而是"新建文件"或"并入现有运维文档"，落盘位置需老板拍板**

2. **草案第 5 条命令 `restore_golden.py --update-golden` 参数不存在**（实测仅支持 `--watch`）。
   同步 golden 的正确做法是手动复制（见修正版第 5 条）。

3. **草案第 5 条 audit.log 路径错误**：`%APPDATA%\winclaw\.openclaw\logs\audit.log` 不存在；
   实际主审计日志在 `C:\WinClaw_Vault\03_共享中枢\00_系统状态\audit.log`。

4. **`doctor: { enabled: false }` 配置项**：openclaw.json 实测无此配置项，且 OpenClaw 对
   `tools.exec.security` 等安全路径有保护（config.patch 拒绝修改）——不建议依赖关闭 Doctor，修正版已移除该建议。

5. **第 4 条特征描述**（MODULE_NOT_FOUND / preload.js / APM 探针 / 反斜杠消失）为参考特征，
   本次实际报错未留档，以现场实际报错为准。

---

## 修正版第 4 条：WinClaw 启动即闪退 / Node.js 模块加载失败

**特征**：WinClaw 界面打不开，启动日志报 Node.js 模块加载错误（如 Cannot find module、路径中反斜杠消失等——以实际报错为准）。
**根因（今日实测）**：系统环境变量 `NODE_OPTIONS` 残留非法值（用户级 HKCU + 系统级 HKLM），Node.js 启动时加载该变量导致崩溃。

**秒级定位**：
```powershell
(Get-ItemProperty "HKCU:\Environment" -Name NODE_OPTIONS -ErrorAction SilentlyContinue).NODE_OPTIONS
(Get-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" -Name NODE_OPTIONS -ErrorAction SilentlyContinue).NODE_OPTIONS
```

**修复**（今日验证有效）：
```powershell
# 清除用户级
Remove-ItemProperty "HKCU:\Environment" -Name NODE_OPTIONS -ErrorAction SilentlyContinue
# 清除系统级（需管理员）
Remove-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" -Name NODE_OPTIONS -ErrorAction SilentlyContinue
# 刷新当前会话
$env:NODE_OPTIONS = ""
[Environment]::SetEnvironmentVariable("NODE_OPTIONS", $null, "User")
[Environment]::SetEnvironmentVariable("NODE_OPTIONS", $null, "Machine")
```

**验证**：`node -v` 正常输出；WinClaw 重新打开。
**预防**：部署监控探针/脚本时，路径一律使用单引号或双反斜杠，禁止向环境变量写入带裸反斜杠的路径。

---

## 修正版第 5 条：配置无故回滚 / Skills 被禁用（Doctor 清洗）

**特征**：heartbeat.log 显示 config FAIL；skills 被禁用、`tools.exec.security` 回退为 `full`、
`exec.ask` 回退为 `off`；golden 基线也被污染（恢复无效）。
**根因**：WinClaw 内置 Doctor 机制在重启时检测配置"偏离默认模板"并自动清洗；
今日实测其清洗**可能连 golden 基线一起污染**，导致守护进程从 golden 恢复 = 恢复成坏配置。

**秒级定位**：
```powershell
# 查看配置安全基线（期望 restricted / on-miss）
Select-String -Path "$env:APPDATA\winclaw\.openclaw\openclaw.json" -Pattern "security|ask"
# 查看守护进程是否生效
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'restore_golden|watch_config' }
# 查看主审计日志今日清洗记录
Select-String -Path "C:\WinClaw_Vault\03_共享中枢\00_系统状态\audit.log" -Pattern "清洗|Doctor|doctor"
```

**修复**：
1. **恢复配置**（实测有效）：备份 → 编辑 `%APPDATA%\winclaw\.openclaw\openclaw.json`
   将 `tools.exec.security` 改回 `restricted`、`tools.exec.ask` 改回 `on-miss` → JSON 校验 → 重启 gateway。
2. **同步 golden 真理源**（关键，防止守护"恢复成坏配置"）：
```powershell
Copy-Item "$env:APPDATA\winclaw\.openclaw\openclaw.json" "C:\WinClaw_Vault\_备份恢复\openclaw.golden.json" -Force
# 如存在 Vault 根部署副本，一并同步
Copy-Item "$env:APPDATA\winclaw\.openclaw\openclaw.json" "C:\WinClaw_Vault\openclaw.json" -Force
```
3. **验证三副本一致**：
```powershell
Get-FileHash "$env:APPDATA\winclaw\.openclaw\openclaw.json","C:\WinClaw_Vault\_备份恢复\openclaw.golden.json","C:\WinClaw_Vault\openclaw.json" -Algorithm SHA256
```
4. **确保守护常驻**：`C:\WinClaw_Vault\tools\start_daemons.ps1`（restore_golden --watch + watch_config）。

**预防**：每次修改配置后必须同步 golden；安全配置变更同步更新 ADR；
注意 OpenClaw 对 `tools.exec.security` 等路径有系统保护（config.patch 会被拒），只能文件级修改。

---

## 落盘位置建议（待老板拍板）

| 方案 | 位置 | 说明 |
|:--|:--|:--|
| A | `_governance/01_在用/whitepaper/` 或新建 `_approved/系统建设/` 下 | 正式知识库，需老板授权写入（_approved 只读区） |
| B | `其他工作文件/` 下 | 非业务线综合文件默认位置，可立即落 |
| C | 并入现有运维文档（如白皮书卷或执行报告附录） | 由老板指定并入目标 |

> 注：AGENTS.md 系统知识库引用表中的"故障速查 → 00_系统建设/README_系统建设知识库.md"等路径同样为过时残留，
> 建议 v1.6 知识库重构时统一修正引用表。
