# MEMORY.md - 主智能体长期记忆

> 最后整理：2026-06-16（工作区迁移 + 智能体恢复 + 零空窗期部署）

## ⚠️ 工作区根目录（最高优先级，永久记住）

**当前工作区：`D:\5AI-Workspace`**（已从 D:\4bendiku 迁移）

### 核心理念：大脑-手脚分离

| 理念 | 目录 | 存放内容 | 原则 |
|------|------|----------|------|
| 🧠 **大脑** | `00_大脑_Obsidian\` | 身份/知识/宪法（"是什么"） | SOUL、KNOWLEDGE、IDENTITY、USER |
| 🦾 **手脚** | `01_手脚_WinClaw\` | 行为/工具/记忆（"怎么做"） | AGENTS、TOOLS、MEMORY、HEARTBEAT、脚本 |
| 🔗 **共享中枢** | `03_共享中枢\` | 跨智能体共享状态 | 任务、审计、健康看板、一致性检查 |

### 目录定位原则

```
D:\5AI-Workspace\
├── 00_大脑_Obsidian\          ← 身份与知识
│   ├── 00_宪法与进化\          ← 主智能体 SOUL/IDENTITY/MEMORY/USER
│   ├── 01_业务知识库\          ← 各业务线 SOUL/KNOWLEDGE
│   │   ├── 01_合同管理\20_审核规则\  → contract SOUL
│   │   ├── 02_采购管理\20_审核规则\  → purchase SOUL
│   │   ├── 03_投标管理\20_审核规则\  → bid SOUL
│   │   └── 04_经营分析\20_审核规则\  → analysis SOUL
│   ├── 02_案例库\
│   └── 03_临时项目区\
├── 01_手脚_WinClaw\            ← 行为与工具
│   ├── 01_业务执行库\          ← 各业务线 AGENTS/TOOLS/MEMORY/HEARTBEAT
│   │   ├── 01_合同管理执行库\   → contract workspace
│   │   ├── 02_采购管理执行库\   → purchase workspace
│   │   ├── 03_投标管理执行库\   → bid workspace
│   │   └── 04_经营分析执行库\   → analysis workspace
│   ├── 02_系统内核\            ← 自愈/健康探针/配置回滚
│   └── 03_工具箱\              ← 脚本/安全沙箱/知识同步
├── 03_共享中枢\00_系统状态\    ← 跨智能体共享
├── AGENTS.md / HEARTBEAT.md / IDENTITY.md / config.yaml
└── memory\                     ← 每日日志
```

### 文件存放铁律

1. **SOUL/KNOWLEDGE → 大脑**，绝不放手脚
2. **AGENTS/TOOLS/MEMORY/HEARTBEAT → 手脚**，绝不放大脑
3. **所有路径引用必须用 `D:\5AI-Workspace`**，禁止出现 `D:\4bendiku`
4. **业务智能体 workspace = 对应执行库目录**（如 contract workspace = `01_业务执行库\01_合同管理执行库`）
5. **根目录不裸放业务文件**，必须归入子目录
   - 配置类（AGENTS/HEARTBEAT/IDENTITY/config.yaml）→ 根目录
   - 知识类（运维手册/宪法/身份）→ `00_大脑_Obsidian\00_宪法与进化\`
   - 行为类（脚本/工具/记忆）→ `01_手脚_WinClaw\`
   - 参考：`WinClaw-运维手册.md` 在 `00_大脑_Obsidian\00_宪法与进化\`

## 智能体架构

| 智能体 | 模型 | 工作区 | 知识库规模 | 状态 | 版本 |
|--------|------|--------|-----------|:--:|:--:|
| main | deepseek-v4-pro | D:\5AI-Workspace | - | OK | v8.1 |
| contract | deepseek-v4-pro | 01_合同管理执行库 | ~49 .md + 制度法规 | OK | v8.1 |
| purchase | deepseek-v4-pro | 02_采购管理执行库 | ~37 .md + 制度法规 | OK | v8.0 |
| bid | deepseek-v4-pro | 03_投标管理执行库 | ~24 .md + 素材库 | OK | v4.1 |
| analysis | deepseek-v4-pro | 04_经营分析执行库 | ~20 .md + KPI数据 | OK | v3.0 |

## 关键决策

1. **记忆基础设施**（5/29）：各智能体 memory/ + cross_index + 统一日志模板 + 写入保障机制
2. **四库知识体系**（5/29-30）：合同/采购/投标/经营四大业务库搭建完成
3. **文档输出统一**（6/2）：所有 5 智能体统一"默认 Markdown，用户明确要求时再生成 docx/xlsx"
4. **采购助手 v8.0**（6/4）：按手册完整重构，22 配置文件+79 知识库+13 脚本+制度法规 100% 提取
5. **合同助手 v8.1**（6/4）：对标采购 v8.0，新增快捷指令/params/A_common/A_learning/健康度
6. **投标助手 v4.1**（6/4）：对标采购 v8.0，新增 params/A_common/A_learning/.system
7. **制度法规深度提取**（6/4）：05_制度法规 53 份文件 100% 读取，提炼 8 份知识文件
8. **知识库一致性检查**（6/4）：6 问题修正，23 项关键数据验证通过

## 待办

| 事项 | 优先级 | 说明 |
|------|:--:|------|
| 经营分析助手 v3.0→v8.0 升级 | 🟡 | 老板说稍后配置 |
| audit.log 补齐 5/30-6/11 记录 | 🟢 | 非紧急，历史记录可补充 |
| subagent allowlist 配置补充 | 🟢 | 当前非必须 |
| NIM 分流实际使用监控 | 🟢 | 暂无大量使用场景 |

## 经验教训

- **权限隔离铁律**：主智能体涉及子智能体业务 → 必须 `sessions_spawn` 转发，不得直接操作
- 知识库建完 ≠ AI 会用 → AGENTS.md 必须显式引用
- 根目录禁止裸放文件 → 必须子目录归类
- 子代理 API 限流常态化 → 复杂任务优先主进程执行
- 跨智能体路径用绝对路径
- 制度法规的"事实"优先级高于知识库"记忆"
- 对标标准化能让各智能体保持一致性和可运维性，但不能盲目照搬（合同不需要采购的 9 个 func）
- AGENTS.md 引用文件路径必须与实际一致

## 已知异常（6/12 更新）

- **WinClaw Doctor 清洗**：每次重启 Zod strict() 清除非标字段 → ConfigHealthCheck cron（每5分钟）自动恢复 ✅
- **Ghost agents 自动创建**：Doctor 扫描 agency-agents 注册 agent-N → agents.list 已锁定仅 5 核心
- **WeCom 频道不可用**：3 种方案均失败 → IM 调用原生连接替代，等待老板配置
- **子系统日志停滞**：合同/采购/投标/经营 memory 从 5/29-5/30 断更 → 今日补框架，后续实际任务恢复写入
- **经营分析 v3.0 未升级**：等待老板决策

## 关键环境

- Python venv: D:\5AI-Workspace\.venv | PaddleOCR v3.5.0
- NVIDIA API Key OK | TAVILY API Key OK
- Git 2.54.0 | node v24.16.0
