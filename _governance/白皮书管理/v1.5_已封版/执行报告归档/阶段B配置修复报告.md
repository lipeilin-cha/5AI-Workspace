---

doc_id: ASSET-039
type: report
domain: whitepaper
---
trust_level: L2
# 阶段 B 配置修复报告（2026-07-31）

## 一、执行摘要

将 P0 报告技术债第 3 条提及的「业务黑白名单逻辑」正式固化到运行配置与 Golden 基线，并完成安全兜底。三副本（运行配置 / Golden 基线 / Vault 根部署副本）已字节级一致，health_probe 验证 PASS，Gateway 已重启热加载。

## 二、修改前后对比

### allowedPaths（无需修改，已合规）

| 项 | 修改前 | 修改后 |
| :--- | :--- | :--- |
| 1 | `C:\WinClaw_Vault` | `C:\WinClaw_Vault`（保留） |
| 2 | `C:\Users\lipeilin\AppData\Roaming\winclaw` | 同左 |
| 3 | `C:\Users\lipeilin\AppData\Local\Programs\WinClaw` | 同左 |

### deniedPaths（追加 3 项业务黑名单）

| 项 | 修改前 | 修改后 |
| :--- | :--- | :--- |
| 1 | `C:\Windows` | 保留 |
| 2 | `C:\Program Files` | 保留 |
| 3 | `C:\Program Files (x86)` | 保留 |
| 4 | `C:\Users\lipeilin\Documents` | 保留 |
| 5 | `C:\Users\lipeilin\Desktop` | 保留 |
| 6 | `C:\Users\lipeilin\Downloads` | 保留 |
| 7 | — | **新增** `C:\WinClaw_Vault\_governance` |
| 8 | — | **新增** `C:\WinClaw_Vault\_archive` |
| 9 | — | **新增** `C:\WinClaw_Vault\.git` |

### 安全兜底

| 配置项 | 修改前 | 修改后 | 说明 |
| :--- | :--- | :--- | :--- |
| `sandbox.mode` | `all` | `all` | 已合规，未改动 |
| `gateway.bind` | `null` | `loopback` | 防止对外暴露（schema 合法值，reloadKind=restart） |

## 三、API 密钥核查

| 位置 | 状态 | 结论 |
| :--- | :--- | :--- |
| 运行配置 `models.providers.deepseek.apiKey` | `DEEPSEEK_API_KEY`（环境变量名引用，16 字符） | 非明文假值，运行时 SecretRef 注入真实密钥；**未做破坏性修改**（当前模型运行于 deepseek） |
| 运行配置 `gateway.auth.token` | 40 字符运行时凭证 | 系统安全凭证，不动 |
| `C:\WinClaw_Vault\.env` | 4 个键（ZHIPU/SILICONFLOW/DEEPSEEK/NVIDIA）值均为 `your-xxx-api-key` 占位符 | **真实密钥缺失，需老板提供**并填入 .env 后重启生效 |

## 四、验证输出

```
health_probe.check_config() → (True, '配置与黄金基线一致')   # SHA256 快速路径直接命中
三副本哈希: run=4720236f36d1  golden=4720236f36d1  vaultroot=4720236f36d1  ALL_EQUAL=True
heartbeat.log 16:53:58（重启后）:
  STATUS=OK gateway: Gateway 健康
  STATUS=OK disk: 磁盘正常: 可用 79.5%
  STATUS=OK config: 配置与黄金基线一致
```

重启后 Doctor 未清洗新配置（三副本哈希仍一致，追加项与 bind 均保留）。

## 五、Golden 基线同步确认

- `_备份恢复\openclaw.golden.json` 已更新为修改后配置（哈希 4720236f36d1，与运行配置一致）✅
- `restore_golden.py` / `restore_golden.js` 后续拉取将得到这份正确配置 ✅
- Vault 根部署副本 `C:\WinClaw_Vault\openclaw.json` 同步一致（health_probe cron 候选路径不再分叉）✅
- 备份：`%APPDATA%\winclaw\.openclaw\openclaw.json.bak_b_20260731.json`（修改前原样）

## 六、遗留事项

1. **真实 API 密钥**：.env 中 4 个密钥均为占位符。请老板填入真实值（如 `DEEPSEEK_API_KEY=sk-xxx`）后重启，配置侧已是 `${ENV}` 兼容的引用形态。
2. 阶段 C（数据层治理）不受影响，可继续推进。
