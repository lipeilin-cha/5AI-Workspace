# WinClaw 系统备案

> 备案时间: 2026-06-11 14:44
> 备案版本: 2026.5.14-beta.1

## 一、Agent 清单

| ID | 名称 | Workspace | 状态 |
|------|------|------|:--:|
| main | 主智能体 | D:/4bendiku | active |
| agent-3 | 智能搜索 | C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\workspace-agent-3 | missing |
| agent-4 | 文档处理 | C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\workspace-agent-4 | missing |
| contract | 合同助手 | 合同管理库 | active |
| purchase | 采购助手 | 采购管理库 | active |
| bid | 投标助手 | 投标管理库 | active |
| analysis | 经营分析助手 | 经营分析库 | active |
| contract-shadow | Contract Shadow | contract-shadow | active |
| purchase-shadow | Purchase Shadow | purchase-shadow | active |
| reality-checker | Reality Checker | reality-checker | active |

> 总数: 10

## 二、技能清单

> 总数: 60 个已注册 (skills.entries)


## 三、安全策略

| 配置项 | 值 |
|------|------|
| tools.profile | restricted |
| tools.exec.security | restricted |
| tools.exec.ask | on-miss |
| tools.deny | ['web_fetch'] |
| tools.loopDetection | {'enabled': True} |
| tools.agentToAgent | {'enabled': True} |

## 四、企微通道

| ID | 名称 | Bot ID |
|------|------|------|
| main | Ai智能管家 | aib4jnrQTfmr... |
| contract | 合同助手 | aibqnoQPSzr7... |
| purchase | 采购助手 | aibQJuKHkrCk... |
| bid | 投标助手 | aibvFOajAR7i... |
| analysis | 经营助手 | aibb-EX5DQkr... |

### 绑定关系

| Agent | 通道 |
|------|------|
| main | wecom/main |
| contract | wecom/contract |
| purchase | wecom/purchase |
| bid | wecom/bid |
| analysis | wecom/analysis |

## 五、定时任务

| 状态 | 名称 | 调度 | 超时 |
|:--:|------|------|:--:|
| 启用 | 每周记忆整理 | {'kind': 'cron', 'expr': '0 10 * * 0', 'tz': 'Asia/Shanghai'} | 300s |
| 启用 | 合同到期预警 | {'kind': 'cron', 'expr': '30 8 * * *', 'tz': 'Asia/Shanghai'} | 600s |
| 启用 | 资质证书预警 | {'kind': 'cron', 'expr': '0 9 * * *', 'tz': 'Asia/Shanghai'} | 600s |
| 启用 | 经营周报生成 | {'kind': 'cron', 'expr': '0 9 * * 1', 'tz': 'Asia/Shanghai'} | 600s |
| 启用 | 采购开标提醒 | {'kind': 'cron', 'expr': '0 8 * * *', 'tz': 'Asia/Shanghai'} | 600s |
| 启用 | 投标助手-每日商机扫描 | {'kind': 'cron', 'expr': '0 8 * * 1-6', 'tz': 'Asia/Shanghai'} | 900s |
| 启用 | 投标助手-周一商机周报 | {'kind': 'cron', 'expr': '0 9 * * 1', 'tz': 'Asia/Shanghai'} | 600s |
| 启用 | 采购助手-每日商机与价格监控 | {'kind': 'cron', 'expr': '0 9 * * 1-6', 'tz': 'Asia/Shanghai'} | 600s |
| 启用 | 跨库数据一致性校验 | {'kind': 'cron', 'expr': '0 9 * * *', 'tz': 'Asia/Shanghai'} | 1200s |
| 启用 | 知识文件验证扫描 | {'kind': 'cron', 'expr': '0 10 * * *', 'tz': 'Asia/Shanghai'} | 600s |
| 启用 | 每日系统巡检 | {'kind': 'cron', 'expr': '55 7 * * *', 'tz': 'Asia/Shanghai'} | 300s |
| 启用 | 审计日志活跃度检查 | {'kind': 'cron', 'expr': '0 23 * * *', 'tz': 'Asia/Shanghai'} | 300s |
| 启用 | 每日自动备份 | {'kind': 'cron', 'expr': '0 2 * * *', 'tz': 'Asia/Shanghai'} | 600s |
| 启用 | 季度系统深度审计 | {'kind': 'cron', 'expr': '0 10 1 1,4,7,10 *', 'tz': 'Asia/Shanghai'} | 1200s |

> 启用: 14/14

## 六、模型配置

| 项 | 值 |
|------|------|
| deepseek | deepseek-v4-pro (128K context) |
| custom-winclawg | Qwen3.6-35b-a3b-nvfp4 (200K context, 多模态) |
| /nim enabled | False |

## 七、网关

| 项 | 值 |
|------|------|
| host | default |
| port | default |

## 八、会话配置

| 项 | 值 |
|------|------|
| idleMinutes | 10080 |
| dmScope | per-channel-peer |

## 九、Doctor 防御

| 项 | 值 |
|------|------|
| lastRunCommand | done |
| lastRunVersion | 2026.5.14-beta.1 |

## 十、D 盘工作区概况

| 目录 | 文件数 | 说明 |
|------|:--:|------|
| 主工作区 | 287 | D:/4bendiku |
| 合同管理库 | 92 | D:/4bendiku/合同管理库 |
| 采购管理库 | 49 | D:/4bendiku/采购管理库 |
| 投标管理库 | 43 | D:/4bendiku/投标管理库 |
| 经营分析库 | 36 | D:/4bendiku/经营分析库 |
| 合同影子 | 2 | D:/4bendiku/contract-shadow |
| 采购影子 | 2 | D:/4bendiku/purchase-shadow |
| 质量审计 | 2 | D:/4bendiku/reality-checker |
| cross_index | 22 | D:/4bendiku/cross_index |

### 主智能体近 5 天日志
- 2026-06-07.md
- 2026-06-08.md
- 2026-06-09.md
- 2026-06-10.md
- 2026-06-11.md

---

**Doctor 防御状态**: lastRunCommand=done ✅ | P0-P3 全部标记 ✅ | 本次重启后配置完好 ✅

> 此文件由 WinClaw 主智能体自动生成，记录系统完整配置快照。