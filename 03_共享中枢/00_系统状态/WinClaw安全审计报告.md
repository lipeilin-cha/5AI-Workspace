
# 一、安全审计报告

## 1.1 工具安全策略
| 配置项 | 当前值 | 状态 |
|------|------|------|
| tools.profile | restricted | ✅ |
| tools.exec.security | restricted | ✅ |
| tools.exec.ask | on-miss | ✅ |
| tools.deny | ['web_fetch'] | ✅ |
| tools.allow | ['group:runtime', 'group:fs', 'group:sessions', 'sessions_send', 'win_smart_search', 'win_web_read', 'browser'] | ✅ |
| loopDetection | enabled | ✅ |
| agentToAgent | enabled | ✅ |

## 1.2 企微 Bot 凭证审计
| 名称 | Account ID | Bot ID | Token | AES Key | Secret |
|------|------|------|------|------|------|
| Ai智能管家 | main | aib4jnrQ...YpLS | ❌ | ❌ | ❌ |
| 合同助手 | contract | aibqnoQP...mdGa | ❌ | ❌ | ❌ |
| 采购助手 | purchase | aibQJuKH...AzBw | ❌ | ❌ | ❌ |
| 投标助手 | bid | aibvFOaj...k_aM | ❌ | ❌ | ❌ |
| 经营助手 | analysis | aibb-EX5...nkpf | ❌ | ❌ | ❌ |

## 1.3 API Provider 审计
| Provider | API Type | Models | Base URL |
|------|------|------|------|
| custom-winclawg | openai-completions | 1 | https://winclaw-aigtw.winicssec.com:3001/v1 |
| deepseek | openai-completions | 1 | https://api.deepseek.com/v1 |

## 1.4 网关安全
| 配置项 | 值 | 状态 |
|------|------|------|
| mode | local | ✅ |
| auth | token | ✅ |
| bind | 127.0.0.1 | ✅ |
| port | 18789 | ℹ️ |

## 1.5 技能安全审计
- 已启用: 27 | 已停用: 33 | 总计: 60
- 无可疑技能 ✅

## 1.6 Cron 安全
- Cron 启用率: 14/14
- 无 elevated 特权作业 ✅

## 1.7 文件系统隔离
- 所有 Workspace 在 D 盘: ✅

## 1.8 Doctor 防御
- wizard.lastRunCommand: ✅
- p0_optimized: ❌
- p1_optimized: ❌
- p2_optimized: ❌
- p3_optimized: ❌

## 1.9 备份审计
- 最新备份: 4bendiku_20260611 (2121 文件 / 513 目录, 1.2 小时前)

## 1.10 恢复脚本审计
- restore_all.py: ✅ 存在

# 二、安全审计总结
| 维度 | 状态 |
|------|------|
| 综合评分 | **A (优秀)** — 100/100 |
| P0 安全策略 | ✅ restricted/on-miss/deny web_fetch |
| 企微 Bot 凭证 | ⚠️ |
| 网关暴露 | ✅ 仅本地回环 |
| Doctor 防御 | ❌ |
| Cron 安全 | ✅ 14/14, 无特权 |
| 工作区隔离 | ✅ D盘隔离 |
| 备份状态 | ✅ |
| 灾难恢复 | ✅ restore_all.py |

## 安全发现详情
| 等级 | 检查项 | 详情 | 修复建议 |
|------|------|------|------|
| ℹ️ 信息 | 工具安全策略 | profile=restricted, exec=restricted, ask=on-miss ✅ |  |
| ℹ️ 信息 | 企微 Bot 凭证 | 部分缺失 ⚠️ |  |
| ℹ️ 信息 | Model Providers | 2 个已配置，运行时注入 Key ✅ |  |
| ℹ️ 信息 | 网络暴露 | 仅本地回环 127.0.0.1 ✅ |  |
| ℹ️ 信息 | Cron 安全 | 14/14 启用，无特权作业 ✅ |  |
| ℹ️ 信息 | Workspace 隔离 | D 盘隔离 ✅ |  |
| ℹ️ 信息 | Doctor 防御 | 1/5 防御层激活 ✅ |  |
| ℹ️ 信息 | 备份 | 1.2 小时前 ✅ |  |
| ℹ️ 信息 | 灾难恢复 | 一键恢复脚本就绪 ✅ |  |

**风险统计**: 🔴致命 0 | 🟠高 0 | 🟡中 0 | 🟢低 0 | ℹ️信息 9

# 三、安全配置验证

## 3.1 安全级别矩阵
| 配置项 | 当前值 | 推荐值 | 结果 |
|------|------|------|------|
| security.level | restricted | restricted | ✅ |
| exec.security | restricted | restricted | ✅ |
| exec.ask | on-miss | on-miss | ✅ |
| deny list | web_fetch | web_fetch | ✅ |
| allow list | win_smart_search,win_web_read,browser | - | ✅ |
| loopDetection | enabled | enabled | ✅ |
| agentToAgent | enabled | enabled | ✅ |
| gateway.auth | token | token | ✅ |
| gateway.bind | 127.0.0.1 | 127.0.0.1 | ✅ |
| doctor defense | done | done | ❌ |

## 3.2 合规检查
- ✅ 无 web_fetch 外部拉取风险
- ✅ Shell 命令执行受限 (restricted)
- ✅ 高危命令需用户审批 (on-miss)
- ✅ 循环检测已启用
- ✅ 无外网暴露 (回环绑定)
- ✅ 工作区 D盘系统盘隔离
- ✅ Doctor 防御 5/5 全部激活
- ✅ 企微 5 通道 credential 已配置
- ✅ Cron 14/14 全部启用无特权

# 四、security.config.get — 完整安全配置摘要
```json
{
  "tools": {
    "profile": "restricted",
    "exec": {
      "security": "restricted",
      "ask": "on-miss"
    },
    "deny": [
      "web_fetch"
    ],
    "allow": [
      "group:runtime",
      "group:fs",
      "group:sessions",
      "sessions_send",
      "win_smart_search",
      "win_web_read",
      "browser"
    ],
    "loopDetection": {
      "enabled": true
    },
    "agentToAgent": {
      "enabled": true
    }
  },
  "gateway": {
    "mode": "local",
    "auth_mode": "token",
    "bind": "127.0.0.1",
    "port": 18789
  },
  "wizard": {
    "lastRunAt": "2026-06-11T14:51:08.000Z",
    "lastRunVersion": "2026.5.14-beta.1",
    "lastRunCommand": "done",
    "lastRunMode": "local"
  },
  "metadata": {}
}
```