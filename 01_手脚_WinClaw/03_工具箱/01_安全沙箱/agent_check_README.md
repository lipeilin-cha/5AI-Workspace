# agent_check.py — 智能体配置完整性检查方案 v1.0

## 功能
一键检查 OpenClaw 智能体的 7 大维度配置完整性，输出结构化报告

## 用法
```
uv run python agent_check.py [agent_id]
```

| agent_id | 智能体 |
|----------|--------|
| main | 主智能体（大管家） |
| contract | 合同助手 |
| purchase | 采购助手 |
| bid | 投标助手 |
| analysis | 经营分析助手 |

不传参数默认检查 contract。

## 7 大检查维度

| 维度 | 检查项 | 权重 |
|------|--------|:--:|
| 1. SOUL.md | 身份/职责/红线/输出/文档规则/业务映射 | [红色] |
| 2. USER.md | 用户画像/偏好/每日关注 | [黄色] |
| 3. 记忆体系 | MEMORY.md + memory/ 日志完整性 | [绿色] |
| 4. AGENTS.md | agent 注入版 + 工作区版双重检查 | [红色] |
| 5. 工具/附件 | TOOLS.md + Attachments 挂载 + Skills | [红色] |
| 6. 安全 | exec.ask / 模型 / fallback | [绿色] |
| 7. 工作区 | 核心文件 / 目录结构 / knowledge/ 完整性 | [绿色] |

## 报告格式

```
[OK]   通过
[WARN] 缺失但非致命（低优改进）
[FAIL] 致命缺失（必须修复）

SUMMARY: X OK | Y WARN | Z FAIL
```

## 输出示例
```
=========================================================================
  OpenClaw Agent Configuration Audit
  Agent: contract | Time: 2026-05-30 00:05
=========================================================================
  [OK] SOUL.md - 核心身份定义: OK
  [OK] Attachments 挂载数: 7
  [WARN] exec.ask 模式: off
  ...
  SUMMARY: 38 OK | 3 WARN | 0 FAIL
  [REVIEW] 3 items could be improved
```

## 注意事项

1. **主智能体 (main) 特殊处理**：主智能体无 agentDir AGENTS.md、无独立 KNOWLEDGE.md、无单独 attachments，部分 FAIL 是预期行为
2. **子智能体 (contract/purchase/bid/analysis)**：所有 7 维度均应 0 FAIL
3. **memory/ 今日日志 MISSING**：新一天首次启动时正常，Heartbeat 触发后自动生成
4. **修改验证**：每次修改 openclaw.json 或智能体配置文件后运行此脚本验证

## 修复后验证
```powershell
uv run python D:\5AI-Workspace\tools\agent_check.py contract
uv run python D:\5AI-Workspace\tools\agent_check.py purchase
uv run python D:\5AI-Workspace\tools\agent_check.py bid
uv run python D:\5AI-Workspace\tools\agent_check.py analysis
uv run python D:\5AI-Workspace\tools\agent_check.py main
```
