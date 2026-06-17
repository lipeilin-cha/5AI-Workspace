# WinClaw 抗 Doctor 清洗 · 运维手册

> 适用环境：Windows + WinClaw 桌面版 + Guardian 守护方案  
> 最后更新：2026-06-16  
> 目标：**无论 Doctor 怎么洗，配置始终在线、可用、可回溯。**

---

## 一、架构概述

WinClaw 内置 Doctor 校验流程，每次重启会把 `openclaw.json` 改写成"符合 schema 但丢失自定义字段"的版本，导致：

- `exec.security` → `full`（应为 `restricted`）
- `exec.ask` → `off`（应为 `on-miss`）
- Mac 专属技能（apple-notes/reminders/things/tmux）被启用
- 业务智能体（contract/purchase/bid/analysis）从 agents.list 中删除
- 自定义 provider 丢失

**Guardian 解决思路**：不可信写作者（Doctor）下的可信基准（Golden Image）

```
WinClaw 运行时
  → Doctor 可能改写 openclaw.json
  → Guardian 检测到内容变更（SHA-256 哈希漂移）
  → 用 Golden 做原子还原（MoveFileExW + 退避重试）
  → cooldown 防自触发
  → 写审计日志 + 备份被覆盖前的版本
```

---

## 二、关键文件路径速查

| 文件 | 路径 |
|------|------|
| 主配置 | `%APPDATA%\winclaw\.openclaw\openclaw.json` |
| **Golden 镜像**（真理） | `%APPDATA%\winclaw\.openclaw\openclaw.golden.json` |
| Guardian 日志 | `%APPDATA%\winclaw\.openclaw\guardian.log` |
| 配置备份目录 | `%APPDATA%\winclaw\.openclaw\backups\` |
| **Guardian 脚本** | `D:\5AI-Workspace\01_手脚_WinClaw\03_工具箱\01_安全沙箱\openclaw_guardian.py` |
| 计划任务脚本 | `D:\5AI-Workspace\01_手脚_WinClaw\03_工具箱\01_安全沙箱\setup_tasks.ps1` |
| Python 解释器 | `C:\Users\lipeilin\AppData\Local\Programs\Python\Python312\python.exe` |

---

## 三、日常状态检查（1 分钟巡检）

### 1. 看 WinClaw 界面

- ✅ 右下角：**在线 / Connected**
- ❌ 离线 / 网关启动失败 → 跳到"紧急恢复流程"

### 2. 看 Guardian 是否活着

```powershell
# 看进程
Get-Process -Name "python" -ErrorAction 0 | Where-Object {$_.CommandLine -like "*guardian*"} | Select Id, StartTime

# 看日志最后 5 行
Get-Content "$env:APPDATA\winclaw\.openclaw\guardian.log" -Tail 5
```

**健康日志示例：**

```
[2026-06-16 17:11:23] [heartbeat] alive golden=2026-06-16T17:11:23Z pid=12345
```

### 3. 确认智能体数量

```powershell
$j = Get-Content "$env:APPDATA\winclaw\.openclaw\openclaw.json" -Raw -Encoding UTF8 | ConvertFrom-Json
Write-Host "agents: $($j.agents.list.id -join ', ')"
```

**期望输出**：`main, contract, purchase, bid, analysis`（恰好 5 个）

---

## 四、紧急恢复流程（出事时照做）

### 场景 A：WinClaw 打不开 / 网关启动失败

**不要重装，按顺序执行：**

```powershell
# 1. 清锁 + 杀残留
taskkill /f /im WinClaw.exe 2>$null
Remove-Item "$env:APPDATA\winclaw\winclaw.instance.lock" -Force -ErrorAction 0
Start-Sleep 2

# 2. 从 golden 强制还原
copy "$env:APPDATA\winclaw\.openclaw\openclaw.golden.json" `
     "$env:APPDATA\winclaw\.openclaw\openclaw.json" /Y

# 3. 从【开始菜单】启动 WinClaw
```

### 场景 B：Guardian 没在跑

```powershell
# 手动拉起（前台验证）
C:\Users\lipeilin\AppData\Local\Programs\Python\Python312\python.exe `
    "D:\5AI-Workspace\01_手脚_WinClaw\03_工具箱\01_安全沙箱\openclaw_guardian.py" --watch

# 或用计划任务（后台）
Start-ScheduledTask -TaskName "OpenClaw-Guardian"
```

### 场景 C：Guardian 日志狂刷还原

→ 说明 golden 本身被污染了。

```powershell
# 从 backups 目录找一个干净版本
Get-ChildItem "$env:APPDATA\winclaw\.openclaw\backups" | Sort-Object LastWriteTime -Descending | Select-Object -First 10

# 挑一个干净的替换 golden
copy "$env:APPDATA\winclaw\.openclaw\backups\openclaw.20260616_xxxxxx.json" `
     "$env:APPDATA\winclaw\.openclaw\openclaw.golden.json" /Y
```

### 场景 D：智能体丢失（agents.list 不足 5 个）

```powershell
$j = Get-Content "$env:APPDATA\winclaw\.openclaw\openclaw.json" -Raw -Encoding UTF8 | ConvertFrom-Json

# 如果缺少，从 golden 还原或手动重建
$j.agents.list = @($j.agents.list | Where-Object { $_.id -notmatch '^agent-[5-9]|^agent-1' })
# 确保 main + contract + purchase + bid + analysis 都在

$json = $j | ConvertTo-Json -Depth 50
[System.IO.File]::WriteAllText("$env:APPDATA\winclaw\.openclaw\openclaw.json", $json, [System.Text.UTF8Encoding]::new($false))
```

---

## 五、配置升级流程（唯一正确姿势）

> ⚠️ **严禁手工编辑 `openclaw.golden.json`**

### 正确流程（改配置 → 签字画押）

1. **在 WinClaw 里把配置调到满意状态**
   - 新增 Provider
   - 调整 Agent
   - 改 Exec 策略

2. **执行 bump（让 Guardian 认可新真理）**

```powershell
C:\Users\lipeilin\AppData\Local\Programs\Python\Python312\python.exe `
    "D:\5AI-Workspace\01_手脚_WinClaw\03_工具箱\01_安全沙箱\openclaw_guardian.py" --bump-golden
```

3. **验证**

```powershell
Get-Content "$env:APPDATA\winclaw\.openclaw\openclaw.golden.json" -Encoding UTF8 | ConvertFrom-Json | Select-Object -ExpandProperty agents | Select-Object -ExpandProperty list | Select-Object id, name
```

---

## 六、Guardian 管理（启停 / 更新）

### 启动方式对比

| 方式 | 适用场景 | 命令 |
|------|----------|------|
| **计划任务（推荐）** | 开机自启、后台运行 | `Start-ScheduledTask -TaskName "OpenClaw-Guardian"` |
| PowerShell 前台 | 调试 / 验证 | `python ... --watch` |
| 手动单次修复 | 临时救急 | `python ...`（不带参数） |

### 停止 Guardian（维护时）

```powershell
Get-Process -Name "python" -ErrorAction 0 |
  Where-Object {$_.CommandLine -like "*guardian*"} |
  ForEach-Object { taskkill /f /pid $_.Id }
```

### 更新 Guardian 脚本

1. 停 Guardian
2. 替换 `openclaw_guardian.py`
3. 重新 `--bump-golden`（确保新脚本兼容旧 golden）
4. 启动 Guardian

---

## 七、WinClaw 大版本升级流程

如果以后 WinClaw 大版本升级导致 schema 变动：

```
1. 停 Guardian
   → 杀 python guardian 进程

2. 让新版 WinClaw 生成新配置
   → 正常启动 WinClaw，让 Doctor 跑完

3. bump 为新 golden
   → python openclaw_guardian.py --bump-golden

4. 重启 Guardian
   → Start-ScheduledTask -TaskName "OpenClaw-Guardian"
```

---

## 八、常见问题速查表

| 现象 | 优先怀疑 | 30 秒止血 |
|------|----------|-----------|
| 网关启动失败 | `instance.lock` 残留 | 清锁 → 还原 golden → 重启 |
| 配置总被改 | Doctor 清洗 | 确认 Guardian 在跑 |
| 窗口突然消失 | RDP 断开 / GPU 炸 | 加 `--disable-gpu` 参数 |
| 端口 18789 被占 | 僵尸进程 | `netstat -ano \| findstr 18789` → kill |
| 日志狂刷还原 | golden 本身被污染 | 从 backups 里挑干净的重新 bump |
| 智能体消失 | Doctor 清除了 agent 注册 | 还原 golden → 确认 agents.list |

---

## 九、当前环境配置清单

### 智能体列表

| ID | 名称 | Workspace |
|----|------|-----------|
| main | 主智能体 | `%APPDATA%\winclaw\.openclaw\workspace` |
| contract | 合同助手 | `D:\5AI-Workspace\01_业务执行库\01_合同管理执行库` |
| purchase | 采购助手 | `D:\5AI-Workspace\01_业务执行库\02_采购管理执行库` |
| bid | 投标助手 | `D:\5AI-Workspace\01_业务执行库\03_投标管理执行库` |
| analysis | 经营分析助手 | `D:\5AI-Workspace\01_业务执行库\04_经营分析执行库` |

### Golden 镜像内容依赖确认

| 检查项 | 期望值 |
|--------|--------|
| 智能体数量 | **恰好 5 个**（main + 4 业务） |
| `tools.exec.security` | `restricted` |
| `tools.exec.ask` | `on-miss` |
| `gateway.port` | `18789` |
| Mac 技能（apple-notes/reminders/things/tmux） | **全部禁用** |
| 文件编码 | UTF-8 无 BOM |

---

## 十、部署 Guardian 计划任务（一次性操作）

以**管理员身份**运行 PowerShell：

```powershell
pwsh -File "D:\5AI-Workspace\01_手脚_WinClaw\03_工具箱\01_安全沙箱\setup_tasks.ps1"
```

这会创建 `OpenClaw-Guardian` 计划任务，系统启动时自动拉起 Guardian 守护进程。

---

## 十一、目录结构速查（当前环境）

```
D:\5AI-Workspace\
├── 00_大脑_Obsidian\           ← 身份与知识（"是什么"）
│   ├── 00_宪法与进化\           ← 主智能体 SOUL/IDENTITY/MEMORY/USER
│   ├── 01_业务知识库\           ← 各业务线 SOUL/KNOWLEDGE
│   ├── 02_案例库\
│   └── 03_临时项目区\
├── 01_手脚_WinClaw\             ← 行为与工具（"怎么做"）
│   ├── 01_业务执行库\           ← 各业务线 workspace
│   │   ├── 01_合同管理执行库\    → contract
│   │   ├── 02_采购管理执行库\    → purchase
│   │   ├── 03_投标管理执行库\    → bid
│   │   └── 04_经营分析执行库\    → analysis
│   ├── 02_系统内核\             ← 自愈/健康探针/配置回滚
│   └── 03_工具箱\               ← 脚本/安全沙箱（Guardian 在此）
│       └── 01_安全沙箱\
│           └── openclaw_guardian.py
├── 03_共享中枢\                 ← 跨智能体共享状态
├── AGENTS.md / HEARTBEAT.md / IDENTITY.md / config.yaml
└── memory\                      ← 每日日志
```

---

## 十二、一句话运维心法

> **Golden 是真理，Doctor 是噪音，Guardian 是守门员。**
>
> 改配置 → bump golden；
>
> 出故障 → 还原 golden；
>
> 不手工修 json，不赌 Doctor 心情。
