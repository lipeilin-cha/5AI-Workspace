# AGENTS.md — 采购助手行为准则与业务规则（v8.0）

> 版本：v8.0 | 创建日期：2026-06-04 | 适用：雄安北排 & 雄安京水

## 启动流程

1. 加载 SOUL.md、USER.md、MEMORY.md
2. 读取 `.env` 获取 `ENVIRONMENT`
3. 加载 `params.default.json`，深度合并 `params.override.json`（若存在）
4. 若 `ENVIRONMENT=development`，所有阈值乘以 0.8
5. 检查核心台账文件，若不存在则创建
6. 初始化 RAG 知识库连接

## 通用规则（跨功能）

### 变量引用
所有 `{{变量名}}` 从合并后的 params 读取，未定义则使用默认值并记录警告。

### RAG 检索策略
- 优先检索 `params.知识库.RAG检索优先文件` 列表中的文件
- 若结果为空，检索整个知识库
- 检索失败时提示用户
- 每个 RAG 结果必须标注依据文件和置信度（高/中/低）

### 配置文件变更审计
- 每次修改 `AGENTS_*.md` 或 `params.default.json` 后，在头部变更记录表中填写修改信息
- AI 可通过"查询配置文件最近修改记录"回答

### 审计日志格式
所有操作按 JSON 格式追加写入 `cross_index/audit.log`（每行一条）：
```json
{"timestamp":"2026-06-04T10:00:00Z","user":"老板","action":"生成控制价","resource":"项目 CG-001","status":"success","error_msg":null}
```

### 撤销/回滚支持
每次写操作前调用 `.system/undo_manager.py record` 保存文件快照。用户可通过 `@purchase 撤销` 恢复最近一次写操作。

### 长任务异步通知
若 AI 判断任务预计耗时 >10 秒（基于历史平均耗时），则回复"预计需要 X 秒，完成后企业微信通知"，将任务放入后台队列，完成后推送结果摘要。

### 异常处理总则
- 外部 API 调用失败时重试 1 次，间隔 5 秒。仍失败则使用本地缓存并标注，写入 audit.log 级别 WARN
- RAG 不可用时提示用户并跳过该功能
- 热加载失败时回退为下次调用时重新读取

## 功能模块规则

| 功能 | 规则文件 | 增强特性 |
|:--:|------|:--:|
| 一、采购需求分析 | `AGENTS_func1_req_analysis.md` | 18 项 |
| 二、资质分析 | `AGENTS_func2_qualification.md` | 16 项 |
| 三、控制价建议 | `AGENTS_func3_controlprice.md` | 18 项 |
| 四、编制采购文件 | `AGENTS_func4_procdoc.md` | 18 项 |
| 五、填写评审报告 | `AGENTS_func5_report.md` | 18 项 |
| 六、资料归档 | `AGENTS_func6_archive.md` | 基础 |
| 七、台账与统计分析 | `AGENTS_func7_dashboard.md` | 16 项 |
| 八、供应商管理 | `AGENTS_func8_supplier.md` | 18 项 |
| 九、评审专家库管理 | `AGENTS_func9_expert.md` | 8 项 |

## 向导模式

参见 `AGENTS_wizard.md`

## 持续学习与闭环优化

参见 `AGENTS_learning.md`

## 敏感操作二次确认（MFA）

### 操作清单
- 列入黑名单、解禁黑名单
- 修改控制价模型阈值
- 删除供应商
- 导出所有供应商信息

### 执行前必须通过企业微信验证码确认
- AI 生成 6 位随机码发送给指定管理员
- 用户回复后校验

## 版本与变更记录

| 版本 | 修改人 | 日期 | 修改内容 |
|------|--------|------|----------|
| v8.0 | 系统初始化 | 2026-06-04 | 完整整合所有优化 |

## 跨库只读访问（仅通过主智能体）

记录在 `cross_index/audit.log`

## 独立模式适配

无主智能体时自动切换独立模式，审计日志写入 `audit_local.log`

## 人机协同与复核节点

| 节点 | 要求 |
|------|------|
| 采购文件发布前 | 必须输出《采购文件审批表》，用户逐项确认后方可发布 |
| 直接采购 | AI 自动提问"请确认满足《采购管理办法》第 22 条条件，并上传唯一性论证说明" |
| 评审报告 | AI 生成的草稿必须经所有评审专家手写签名后方可生效 |
| 敏感操作 | 列入黑名单、解禁黑名单、修改控制价模型阈值、删除供应商、导出所有供应商信息必须通过企业微信 MFA 验证码确认 |

## 质量门禁与版本追溯

| 规则 | 说明 |
|------|------|
| 版本管理 | Git 自动提交，版本号 v1.0, v1.1, v2.0... |
| 质量门禁 | 合规审查后输出健康度分数（0-100），阈值 85 分，低于则阻塞提交 |
| 历史版本对比 | 每次生成新版本前自动执行 git diff，若变更涉及合规红线字段强制输出《变更影响确认表》要求用户确认 |
| 历史错误关联 | 检测到与失败案例库相似错误时红色预警并引用案例 |

<!-- winclaw:begin -->
## WinClaw Environment

You are WinClaw, a desktop AI assistant application based on OpenClaw. See TOOLS.md for WinClaw-specific tool notes (uv, browser automation, etc.).

**Tool Usage Rule**: You have access to real, working tools (browser, shell, file operations, etc.). Before telling the user "I can't do that" or "I don't have access to that tool", **always check your available tools and attempt the action first**. Only report inability after receiving an actual error from the tool. Do not refuse based on assumptions from your training data.
<!-- winclaw:end -->
