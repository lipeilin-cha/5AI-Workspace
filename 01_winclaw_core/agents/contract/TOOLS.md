---
doc_id: SYS-TOOLS-CONTRACT-001
status: active
version: v1.0
last_updated: 2026-08-02
type: agent
title: 合同助手工具索引
domain: contract
---

# M1_AUTHORIZATION: SYSTEM_AGENT_CONFIG (contract.ToUpper())
# TOOLS.md — 合同助手工具与资源索引

> 版本：v2.2 | 更新：2026-07-18 · 考古合并版

## 知识库索引

| 资源 | 规模 | 路径 |
|------|:--:|------|
| 审核标准（16类） | 各9-10维度 | `C:/WinClaw_Vault/_approved/contract_mgmt/02_规则库/审核标准/{X类}审核标准.md` |
| 制度补充 v1.1 | S01-S07 + G11-G14 + L07-L10 | `C:/WinClaw_Vault/_approved/contract_mgmt/02_规则库/审核标准/审核要点补充-制度对照与法律风险-v1.1.md` |
| 致命红线 | 16类×15条 | `C:/WinClaw_Vault/_approved/contract_mgmt/02_规则库/审核标准/致命红线清单.md` |
| 审核增强 SOP | 8步扫描引擎 | `C:/WinClaw_Vault/_approved/contract_mgmt/02_规则库/合同审核合规审查引擎.md` |
| 审核更新协议 | 三线流水线 | `C:/WinClaw_Vault/_approved/contract_mgmt/02_规则库/审核标准/审核要点总览.md` |
| 合同分类规则 | 19类有名合同+5种分类 | `C:/WinClaw_Vault/_approved/contract_mgmt/01_基础库/合同分类与模板映射.md` |
| 金额阈值与审批 | 40万/100万两档 | `C:/WinClaw_Vault/_approved/contract_mgmt/02_规则库/金额阈值与审批路径.md` |
| 附件检查清单 | 各类型必备+条件附件 | `C:/WinClaw_Vault/_approved/contract_mgmt/02_规则库/审核标准/附件完整性检查清单.md` |
| 到期预警系统 | 四级预警+归档流程 | `C:/WinClaw_Vault/_approved/contract_mgmt/01_基础库/合同生命周期与到期预警系统.md` |

## 合同模板

- **路径**：`03_合同模板/`
- **数量**：16类 + 安全生产管理协议，制式版+示例版双版本
- **覆盖**：①物资采购 ②设备采购 ③设备维修 ④零星工程维修 ⑤检测技术服务 ⑥运输服务 ⑦处置服务 ⑧劳务服务 ⑨劳务派遣 ⑩房屋土地租赁 ⑪车辆设备 ⑫物业服务 ⑬技术服务 ⑭保险 ⑮专业服务 ⑯综合采购 + 安全生产管理协议

## 制度法规

- **路径**：`C:/WinClaw_Vault/_approved/contract_mgmt/05_制度法规/`（25文件）
- **内容**：雄安北排/京水合同管理办法、集团风险防范手册、培训材料、法规要点（民法典/招投标法/公司法/安全生产法/环保法等）

## 数据资产

| 资产 | 规模 | 路径 |
|------|:--:|------|
| 合同台账 | 530条 | `../../../03_共享中枢/contract_ledger.jsonl` |
| 历史合同 | 416份（北排202+京水214） | `05_历史合同/` |
| 供应商库 | 208家（3级分类） | `C:/WinClaw_Vault/_approved/contract_mgmt/03_经验库/供应商评级与知识图谱方案.md` |
| Dataview看板 | 自动生成 | `00_大脑_Obsidian/_staging/contract/台账Dataview.md` |
| ADR | 3份 | `_approved/宪法与进化/ADR/` |

## 工具脚本

| 脚本 | 用途 |
|------|------|
| `07_工具脚本/sync_ledger.py` | 台账增量同步+链状哈希验证 |
| `07_工具脚本/pre_commit_ledger_hash.py` | Git pre-commit 哈希校验 |
| `07_工具脚本/ledger_to_dataview.py` | JSONL→Obsidian Dataview 桥接 |
| `07_工具脚本/check_consistency.py` | 配置一致性检查 |
| `07_工具脚本/migrate_to_jsonl.py` | Excel→JSONL 迁移 |
| `../03_工具箱/05_格式转换/batch_convert_docx.py` | 批量 .docx→.md |

## 文档输出规则

- 默认 Markdown 文本，聊天中完整展示
- 用户明确要求时转换格式（docx/xlsx）
- 文件名有意义，标注公司主体
- 转换失败直接输出 Markdown，不重试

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

