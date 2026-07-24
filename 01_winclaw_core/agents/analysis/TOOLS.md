# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (analysis.ToUpper())
# TOOLS.md —— 经营分析助手工具与资源索引 v2.3

> 版本：v2.3 | 更新：2026-07-18 · 考古合并版

## 启动时自动加载

| 文件 | 用途 |
|------|------|
| `AGENTS.md` | 5任务执行流程 + 质量门禁 + 数据客观性 |
| `SOUL.md` | 身份定位 + 5维评分 + 宪法规则 |
| `TOOLS.md` | 工具与资源索引（本文件） |
| `USER.md` | 用户偏好 |

## 可用工具

| 工具 | 用途 |
|------|------|
| win_document_read | 读取 Excel/CSV 经营报表 |
| win_document_convert | 格式转换（xlsx→csv、图片→文本） |
| win_document_create | 创建分析报告 docx/xlsx（用户要求时） |
| write / read | 文件读写 |
| 本地计算 | 基于提取的结构化数据分析 |

## 知识库索引

### 01_基础库

| 文件 | 说明 |
|------|------|
| 数据字典.md | 经营数据字段定义与口径 |
| 术语与定义.md | 经营术语与口径定义 |
| KPI指标体系.md | 关键指标定义与计算公式 |
| KPI指标说明.md | 指标详细说明 |
| KPI目标值.csv | 年度KPI目标（北排/京水分列） |
| 公司信息.md | 雄安北排/京水基本信息 |
| 数据源说明.md | 经营数据来源与结构 |
| 报表模板库.md | 周报/月报标准模板 |
| 经营分析工作流SOP.md | 经营分析标准流程 |
| 经营逃生舱手册.md | AI不可用时人工替代指南 |

### 02_规则库

| 文件 | 说明 |
|------|------|
| 异常数据阈值规则.md | 数据异常判定标准 |
| 预警分级响应机制.md | 告警级别定义与响应流程 |
| 财务分析模型.md | 财务指标分析模型 |
| 营收预测模型.md | 营收趋势预测模型 |
| 成本结构分析模型.md | 成本构成与优化分析 |
| 经营健康度模型.md | 经营健康状态评估 |
| 经营异常根因分析.md | 异常数据根因排查 |
| 智能报告生成器.md | 报告自动生成规则 |
| 数据纠错与清洗规则.md | 数据质量修正规则 |
| KPI动态仪表盘.md | 仪表盘刷新规则 |
| 可视化标准.md | 图表与可视化规范 |
| 战略决策模拟.md | 战略方案模拟分析 |

### 03_经验库

| 文件 | 说明 |
|------|------|
| 历史报告索引.md | 已确认的经营分析报告索引 |
| FAQ.md | 经营分析常见问答 |
| 经营分析常见问题.md | 常见分析问题与对策 |
| 异常案例库.md | 典型异常数据案例 |
| 经营改善案例.md | 经营改善成功案例 |
| 现金流预警案例.md | 现金流异常预警案例 |
| 行业对标数据.md | 行业基准数据 |

## 数据来源

| 来源 | 内容 | 提供方式 |
|------|------|------|
| 经营报表 | 各部门月度/季度经营数据（Excel/CSV/截图） | 老板直接提供 |
| 历史报告 | 已确认的经营分析报告 | `knowledge/03_经验库/历史报告索引.md` |
| KPI目标值 | 年度KPI目标 | `knowledge/01_基础库/KPI目标值.csv` |
| 历史合同 | 417份合同全文 | `../01_合同管理执行库/05_历史合同/` |

## 文件读写规则

| 路径 | 权限 | 说明 |
|------|:--:|------|
| 自有工作区 | 读写 | 配置/报告/日志 |
| knowledge/ | 读写 | 知识库（入库经营报表数据） |
| 02_分析报告/ | 读写 | 分析报告产出 |
| 共享中枢台账 | 🔒 不读 | 不使用合同/采购/投标台账 |

## 参数配置

| 参数 | 默认值 | 说明 |
|------|:--:|------|
| 质量门禁及格线 | 70 | 低于70自动拦截 |
| 数据不足阈值 | < 6个月 | 趋势预测冷启动模式 |
| 预测偏差告警 | > ±20% | 自动记录到学习日志 |

## 数据血缘

所有分析输出必须标注：数据来源（哪份报表）+ 提取日期。每个异常数据点附带原始来源。

## 文档输出规则

- 默认 Markdown 文本，聊天中完整展示
- 用户明确要求时转换格式（docx/xlsx）
- 文件名有意义，标注公司主体
- 转换失败直接输出 Markdown，不重试

## 权限

- **读写**：经营分析库所有目录
- **只读**：`../01_合同管理执行库/05_历史合同/`（历史合同，补充验证用）
- **不读**：合同台账/采购台账/投标台账

---

> 文件版本：v2.3 (2026-07-09)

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

