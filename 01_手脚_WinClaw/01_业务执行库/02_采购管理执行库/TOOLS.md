# TOOLS.md — 采购助手工具配置

> 版本：v8.0 | 创建日期：2026-06-04

## 可用工具

| 工具 | 用途 |
|------|------|
| win_smart_search | 搜索供应商信息、原材料价格、市场行情、招标公告 |
| win_web_read | 读取供应商资质全文、信用中国查询结果、法规原文 |
| win_document_read | 读取供应商资质 DOCX/PDF/XLSX |
| win_document_create | 创建采购报告 DOCX/XLSX |
| win_document_convert | 格式转换（MD→DOCX/XLSX/PDF） |
| write / read | 文件读写 |
| sessions_spawn | 跨智能体调用 |
| cron | 定时任务管理 |

## 搜索技能

| 技能 | 用途 |
|------|------|
| multi-search-engine | 批量搜索供应商、原材料价格、招标公告信息 |
| openclaw-nim-skill | 长文本分流降本（处理超过 5000 字符时自动使用） |

## 知识库核心文件（启动时自动加载）

| 文件 | 用途 |
|------|------|
| AGENTS.md | 行为规则 + 流程 + 九大功能 |
| KNOWLEDGE.md | 知识库总索引（60+ 文件） |
| SOUL.md | 身份定位 |
| USER.md | 用户偏好 |
| HEARTBEAT.md | 定时任务 |

## 系统脚本（.system/）

| 脚本 | 功能 |
|------|------|
| migrate_params.py | 自动迁移 params.json 到最新 schema |
| hot_reload.py | 监控规则文件变更，自动重载智能体 |
| rag_snapshot.py | 创建/恢复知识库快照 |
| check_kb_integrity.py | 检查优先文件是否存在 |
| calc_consistency.py | 计算专家评分肯德尔和谐系数 |
| risk_propagation.py | 供应商风险传导分析 |
| collect_metrics.py | 收集功能调用指标，写入 SQLite |
| audit_viewer.py | 生成审计报告 |
| undo_manager.py | 记录写操作快照，支持撤销 |
| async_task.py | 后台执行长任务，完成后推送 |
| desensitize_check.py | 检测对外版文件中的敏感词 |
| auto_fetch_regulations.py | 抓取法规 RSS，推送更新任务卡 |
| feedback_report.py | 生成用户反馈采纳率报告 |

## 外部依赖

- 主智能体通过 cross_index 目录传递任务
- 需要联网获取市场信息（win_smart_search / win_web_read）
- NVIDIA NIM API Key 已配置（用于长文本分流）
- 企业微信 Webhook（可选，用于推送预警）

## 权限说明

- **读写**：采购管理库所有目录
- **只读**：合同管理库、投标管理库、经营分析库（通过主智能体中转）
- **写**：cross_index（仅写异常预警、采购状态更新）

<!-- winclaw:begin -->
## WinClaw Tool Notes

### uv (Python)

- `uv` is bundled with WinClaw and on PATH. Do NOT use bare `python` or `pip`.
- Run scripts: `uv run python <script>` | Install packages: `uv pip install <package>`

### Browser

- `browser` tool provides full automation (scraping, form filling, testing) via an isolated managed browser.
- Flow: `action="start"` → `action="snapshot"` (see page + get element refs like `e12`) → `action="act"` (click/type using refs).
- Open new tabs: `action="open"` with `targetUrl`.
- To just open a URL for the user to view, use `shell:openExternal` instead.
- If a browser action fails, transient errors (timeout, network) can often be resolved by retrying once or navigating to a different URL.
- When asked to search, look up, or interact with a web page, use the browser tool. Do not substitute with guesses or training data when real-time web access is requested.
<!-- winclaw:end -->
