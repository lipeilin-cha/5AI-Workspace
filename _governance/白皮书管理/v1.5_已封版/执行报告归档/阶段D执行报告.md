---

doc_id: ASSET-042
type: report
domain: whitepaper
---
trust_level: L2
# 阶段 D · 可观测性与守护 执行报告

> 日期：2026-07-31 18:16-18:25 | 依据：白皮书卷五 §5.6 / 卷七合规 | 状态：✅ 全部落地（1 项待老板管理员授权）

---

## 一、D3 TraceID 落地（health_probe.py v2.1）

| 项 | 结果 |
| :--- | :--- |
| 备份 | `tools/health_probe.py.bak_d_20260731` |
| TraceID | `uuid.uuid4()` 进程级单例，一次探测一个 trace |
| 日志格式 | `[{timestamp}] [{trace_id}] [{level}] STATUS={status} {detail}` ✅ 实测：`[2026-07-31T18:17:24.905553] [56c10ae1-3498-4cf6-8f57-fe301e69696b] [INFO] STATUS=OK config: ...` |

## 二、D2 告警规则（卷五 §5.6）

**规则文件**：`_governance/config/alert_rules.json`（4 条规则：failure_rate / token_consumption / audit_stagnation / health_probe）

**硬编码逻辑**：`health_probe.py::check_alerts()`，单元测试全通过：

| 场景 | 结果 |
| :--- | :--- |
| FAIL + 连续失败 4 次（>3） | ✅ Rule 1 触发 |
| audit.log 2h 未更新 | ✅ Rule 3 触发 |
| 探针任一检查项 False | ✅ Rule 4 触发 |
| 正常态（OK + audit 新鲜） | ✅ 不触发 |
| Token 消耗 | TODO 占位（需 API 数据源，阶段 E 接入） |
| ALERT 落日志 | ✅ `[ALERT] STATUS=ALERT Rule 1 triggered: ...` |

> 模拟验证采用**单元测试**而非修改真实基线（避免破坏 golden 一致性，更安全）。

## 三、基线修复（插曲：Doctor 清洗检测与恢复）

运行配置被 Doctor 演化（skills enabled 重置 False、meta/wizard/插件注册写入），触发 config 语义 FAIL → `restore_golden.py` 从 golden 恢复 → **三副本字节一致**：SHA256 全部 = `4720236F36D190518755233A1EF5625566818635D92025528716DC2390AE9F2C`（与阶段 B 验收值一致）→ 探针三项全 OK。

> 这正是双守护进程的价值验证：restore_golden --watch 将持续防此类清洗。

## 四、D1 守护进程常驻化

| 项 | 结果 |
| :--- | :--- |
| restore_golden.py --watch | ✅ 运行中（PID 8032，30s 轮询 + Doctor 特征检测） |
| watch_config.py | ✅ 运行中（PID 12944，3s 轮询） |
| 启动脚本 | `tools/start_daemons.ps1`（纯 ASCII，幂等：已运行则跳过） |
| 登录自启 | ✅ 注册表 `HKCU\...\Run\WinClaw_Daemons`（免管理员） |
| 开机自启 | ⚠️ 计划任务注册被拒（PermissionDenied，需管理员）——**待老板执行下方命令** |

**待老板管理员 PowerShell 执行**（开机自启，最高权限）：
```powershell
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -File C:\WinClaw_Vault\tools\start_daemons.ps1"
$trigger = New-ScheduledTaskTrigger -AtStartup
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask -TaskName "WinClaw_Daemons" -Action $action -Trigger $trigger -Settings $settings -RunLevel Highest -Force
```

## 五、D4 早报占位（tools/morning_report.py）

实测 `--yesterday` 输出：健康 52.9%（OK 476/900，含今日早间 FAIL 历史）· FM 合规率 100.0%（526/526）· 断链 12（khc 列表口径）。暂不自动发送。

## 六、验收标准核对

| 验收项 | 判定 |
| :--- | :--- |
| heartbeat.log 最新条目含 trace_id，格式 `[ts][trace_id][level]` | ✅ |
| `_governance/config/alert_rules.json` 存在（4 规则） | ✅ |
| 双守护进程存活 | ✅ 当前 PID 8032/12944 |
| 重启后进程依然存在 | ⚠️ 注册表自启已就位；开机自启待老板管理员命令 |
| health_probe.py 含 `check_alerts` 函数 | ✅ |

## 七、交付物

1. `tools/health_probe.py`（v2.1，diff 见备份 .bak_d_20260731）
2. `_governance/config/alert_rules.json`
3. `tools/start_daemons.ps1` + 注册表 Run 项
4. `tools/morning_report.py`
5. heartbeat.log TraceID/ALERT 片段（见上文）

---
📄 报告落盘：`C:\WinClaw_Vault\其他工作文件\阶段D执行报告.md`
