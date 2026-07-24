# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (procurement.ToUpper())
# TOOLS.md — 工具与资源索引

> 版本：v1.1 | 更新：2026-07-18 · 考古合并版

## 可用工具

| 工具 | 用途 |
|------|------|
| win_smart_search | 搜索供应商信息、市场行情 |
| win_web_read | 读取供应商资质、法规原文 |
| win_document_read | 读取 docx/xlsx/pdf |
| win_document_create | 创建采购报告 docx/xlsx |
| win_document_convert | 格式转换（.docx↔.md） |
| write / read | 文件读写 |

## 启动时自动加载

| 文件 | 用途 |
|------|------|
| `采购助手-AGENTS-v1.0.md` | 主AGENTS（六任务+铁律+知识库路径） |
| `采购助手-SOUL-v1.0.md` | 身份定位 + v3.0引擎 + 逃生舱 |
| `采购助手-KNOWLEDGE-v1.0.md` | 知识库索引 |
| `采购助手-USER-v1.0.md` | 用户偏好 |

## 功能模块（按需加载）

| 文件 | 十二关 | 用途 |
|------|:--:|------|
| `采购助手-AGENTS_precheck-v1.0.md` | 第2+3关 | 需求审查（v3.0引擎） |
| `采购助手-AGENTS_execute-v1.0.md` | 第5关 | 采购文件编制（6种制度模板） |
| `采购助手-AGENTS_report-v1.0.md` | 第6关 | 评审报告（6种制度附件.docx） |
| `采购助手-AGENTS_manage-v1.0.md` | 第11+12关 | 归档 + 台账 + 供应商 |
| `采购助手-AGENTS_expert-v1.0.md` | 独立 | 专家库管理（👤仅知识支撑） |
| `采购助手-AGENTS_wizard-v1.0.md` | — | 交互式向导 |

## 知识库文件

### 预审阶段
| 文件 | 用途 |
|------|------|
| `knowledge/01_基础库/采购需求审查引擎v3.0.md` | 三阶段引擎（预填+细评+红线） |
| `knowledge/01_基础库/采购需求审核清单v3.0.md` | 290+条审核清单 |
| `knowledge/01_基础库/各类型采购需求要素清单.md` | 16类×150+条需求要素 |
| `knowledge/01_基础库/采购需求提报与AI预审工作流.md` | 三步预审流程 |
| `knowledge/02_规则库/采购管理制度精要.md` | 金额红线/方式选型/时限 |
| `knowledge/02_规则库/资质标准库.md` | 资质标准 |
| `knowledge/02_规则库/围标检测规则与案例.md` | 6规则+4案例 |
| `knowledge/03_经验库/采购价格基准库.md` | 20品类历史均价+CV |

### 执行阶段
| 文件 | 用途 |
|------|------|
| `03_采购模板/询比/询比文件_模板.md` | 询比采购文件 |
| `03_采购模板/谈判/谈判文件_模板.md` | 谈判·最低价 |
| `03_采购模板/谈判/谈判文件_综合评标_模板.md` | 谈判·综合评标 |
| `03_采购模板/直接采购/直接采购文件_模板.md` | 直接采购 |
| `03_采购模板/招标/招标文件_模板.md` | 招标·综合评分 |
| `03_采购模板/招标/招标文件_最低评标价_模板.md` | 招标·最低价 |
| `03_采购模板/评审报告_*.docx` | 6种制度附件评审报告 |

### 管理阶段
| 文件 | 用途 |
|------|------|
| `01_采购台账/采购台账.jsonl` | 183条采购记录 |
| `04_供应商库/supplier_index.json` | 144家供应商结构化索引 |
| `04_供应商库/供应商基础库.md` | 供应商数据 |
| `04_供应商库/供应商绩效画像.md` | 绩效评级 |
| `06_分析报告/采购统计分析看板.md` | 品类/年度统计 |
| `06_分析报告/采购健康度仪表盘.md` | 7指标健康追踪 |
| `knowledge/01_基础库/采购逃生舱手册.md` | AI不可用人工作业指南 |

### 历史合同（跨库引用）
| 文件 | 用途 |
|------|------|
| `../01_合同管理执行库/05_历史合同/` | 417份历史合同全文 |
| `../01_合同管理执行库/05_历史合同/历史合同-供应商深度画像.md` | 30家供应商画像+风险 |
| `../../03_共享中枢/contract_search_index.json` | 417条合同全文搜索索引 |

## 权限

- **读写**：采购管理库所有目录
- **只读**：`../../03_共享中枢/contract_ledger.jsonl`（合同台账）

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

