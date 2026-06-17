# TOOLS.md —— 经营分析助手工具配置

## 经营分析工具

### 数据分析
- **技能**：csv-data-analysis
- **适用场景**：经营数据 CSV/Excel 分析、统计汇总、趋势分析
- **命令格式**：通过主智能体调用

### 搜索引擎
- **技能**：multi-search-engine
- **适用场景**：行业数据、市场信息、政策法规收集
- **支持**：17 个搜索引擎

### 网页阅读
- **工具**：win_web_read
- **适用场景**：读取行业报告、经济指标、政策法规原文

### docx-formatter
- **工具定义**：`D:\5AI-Workspace\01_手脚_WinClaw\03_工具箱\02_知识同步\docx-formatter\SKILL.md`
- **使用场景**：经营分析报告自动转换为 Word

## 外部依赖

- 主智能体通过 cross_index 目录传递任务
- 需要读取合同助手、采购助手、投标助手的数据
- Notion 技能 disabled

## 数据文件

| 文件 | 内容 |
|------|------|
| 营收台账.xlsx | 各业务线营收数据 |
| 成本台账.xlsx | 成本分类统计 |
| 预算执行表.xlsx | 预算 vs 实际执行 |
| 经营分析报告.docx | 标准化经营报告模板 |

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
