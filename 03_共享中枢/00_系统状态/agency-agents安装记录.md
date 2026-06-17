# Agency Agents 安装记录

> 安装日期：2026-06-09  
> 来源：https://github.com/msitarzewski/agency-agents  
> 安装方式：convert.sh + install.sh → OpenClaw workspaces

---

## 安装概览

| 项目 | 数值 |
|------|:--:|
| 原始 Agent 总数 | 232 |
| 已安装到 OpenClaw | 59 |
| 安装分类数 | 8 |
| 安装路径 | `C:\Users\Administrator\.openclaw\agency-agents\` |

---

## 已安装分类（8 个）

| 分类 | Agent 数 | 代表 Agent |
|------|:--:|------|
| **engineering** | 33 | backend-architect, frontend-developer, devops-automator, data-engineer, software-architect |
| **design** | 9 | ui-designer, ux-researcher, brand-guardian, visual-storyteller |
| **security** | 10 | (各类安全专家) |
| **product** | 5 | product-manager, solution-engineer |
| **project-management** | 7 | (各类项目管理专家) |
| **specialized** | 53 | behavioral-nudge-engine, experiment-tracker, feedback-synthesizer |
| **finance** | 5 | bookkeeper-controller, financial-analyst, fp-a-analyst, tax-strategist, investment-researcher |
| **support** | 6 | (各类支持专家) |

---

## 未安装分类（出于精简考虑）

| 分类 | 原因 |
|------|------|
| academic | 学术研究类，与当前业务关联度低 |
| game-development | 游戏开发，与当前业务关联度低 |
| marketing | 营销类（36 个），数量过多暂不安装 |
| paid-media | 付费媒体，暂不需要 |
| sales | 销售类，暂不安装 |
| spatial-computing | 空间计算，暂无需求 |
| testing | 测试类，暂不安装 |
| gis | GIS 地理信息，暂不安装 |
| integrations | 集成工具，暂不安装 |

---

## 安装后配置

- 所有 59 个 Agent 已注册到 `openclaw.json`
- 模型：`custom-winclawg/Qwen3.6-35b-a3b-nvfp4`（主）/ `deepseek/deepseek-v4-pro`（备用）
- 每个 Agent 拥有独立的 workspace 目录，包含 SOUL.md / AGENTS.md / IDENTITY.md

---

## 使用方式

### 在对话中调用

```
@frontend-developer 帮我优化这个 React 组件的性能
@backend-architect 设计一个微服务架构方案
@code-reviewer 检查这段代码的安全性
@data-engineer 设计一个数据管道方案
@ui-designer 为这个页面设计一个组件系统
```

### 通过 sessions_spawn 调用

```json
sessions_spawn(
    label="code-reviewer",
    task="检查这段代码的安全性：[代码内容]",
    mode="run",
    context="isolated"
)
```

---

## 后续计划

1. 测试部分 Agent 在实际业务中的表现
2. 根据需要安装更多分类（marketing / sales / testing）
3. 定制部分 Agent 的 SOUL.md 以适应公司业务场景
4. 为高频使用的 Agent 添加快捷指令
