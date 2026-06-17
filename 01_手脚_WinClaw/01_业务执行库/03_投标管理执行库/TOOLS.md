# TOOLS.md —— 投标助手工具配置

## 可用工具

| 工具 | 用途 |
|------|------|
| win_smart_search | 搜索招标公告、采购公告、中标公示 |
| win_web_read | 读取招标全文、中标结果公示 |
| win_document_read | 读取招标文件 DOCX/PDF/XLSX |
| win_document_create | 创建投标文件 DOCX/XLSX |
| win_document_convert | 格式转换（MD→DOCX/XLSX） |
| write / read | 文件读写 |
| sessions_spawn | 跨智能体调用 |

## 搜索技能

| 技能 | 用途 |
|------|------|
| multi-search-engine | 17 搜索引擎批量搜索招标信息 |
| Bing Chinese Search | 中文搜索优化 |
| openclaw-nim-skill | 长文本分流降本 |

## 知识库核心文件（启动时自动加载）

| 文件 | 用途 |
|------|------|
| AGENTS.md | 行为规则+流程 |
| KNOWLEDGE.md | 知识库总索引 |
| SOUL.md | 身份定位 |
| HEARTBEAT.md | 定时任务 |

## 标书素材库（9 个标准模块）

| 文件 | 用途 |
|------|------|
| 公司简介_标准文本.md | 300字+1000字公司介绍 |
| 资质证书_标准清单.md | 3项ISO+环境服务+地方标准 |
| 人员配置_标准模板.md | 5人管理+6班组+培训方案 |
| 设备配置_标准清单.md | 9辆作业车+检测/有限空间设备 |
| 业绩证明_标准描述.md | 5个中标项目标准化描述 |
| 技术方案_模块索引.md | 6大模块35+子章节索引 |
| 安全生产管理制度_标准文本.md | 21项制度+5本操作规程 |
| 质量保障措施_标准文本.md | QHSE体系+质量目标 |
| README.md | 模块索引+使用说明 |

## 外部依赖

- 主智能体通过 cross_index 目录传递任务
- 需要联网获取招标信息（win_smart_search / win_web_read）
- NVIDIA NIM API Key 已配置（用于长文本分流）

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
