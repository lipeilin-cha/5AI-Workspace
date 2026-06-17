# TOOLS.md —— 合同助手工具配置

## 知识库（自动挂载为 Attachments）

| 文件 | 用途 | 路径 |
|------|------|------|
| KNOWLEDGE.md | 总索引（始终可用） | 自动注入 |
| 16 类审核标准 | 485 项审核点 | `knowledge/02_规则库/审核标准/*.md` |
| 风险矩阵 | 225高/93中/2低 | `knowledge/02_规则库/风险矩阵.md` |
| 合同分类与模板映射 | 16类→模板/审核标准 | `knowledge/01_基础库/合同分类与模板映射.md` |
| 金额阈值与审批路径 | 重大A/B/一般分级 | `knowledge/02_规则库/金额阈值与审批路径.md` |
| 七阶段流程SOP | 审核推进流程 | `knowledge/01_基础库/七阶段流程SOP.md` |
| 合同台账索引 | 378 份合同索引 | `02_历史合同/合同台账索引.md`（28.9KB） |

## 制式合同模板
- **路径**：`03_合同模板/`
- **数量**：16 类，421 个文件（制式版 + 示例版 + 使用说明 + 附件）
- **覆盖**：①物资采购 ②设备采购 ③设备维修 ④零星工程维修 ⑤检测技术服务 ⑥运输服务 ⑦处置服务 ⑧劳务服务 ⑨劳务派遣 ⑩房屋土地租赁 ⑪车辆设备 ⑫物业服务 ⑬技术服务 ⑭保险 ⑮专业服务 ⑯综合采购

## 法规库
- **路径**：`knowledge/02_规则库/法规库/`
- **内容**：法规索引、核心法规要点、合同法律风险防范手册、公司内部管理办法

## OCR 工具
- **PaddleOCR**：v3.5.0，通过 `uv run` 调用
- **适用场景**：合同扫描件文字提取
- **命令格式**：`uv run python <脚本路径>`

## NIM 分流规则
- 超过 3000 字符的合同文本分析 → 用 `/nim` 分流到免费模型（kimi/glm-5）

## 文档输出规则
- 默认输出 Markdown 文本
- 用户明确要求时生成 docx/xlsx
- 文件名有意义，标注公司主体
- 转换失败直接输出 Markdown 文本，不重试

## 外部依赖
- 主智能体通过 cross_index 目录传递任务
- TAVILY 已配置搜索增强
- 不连接 Notion API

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
