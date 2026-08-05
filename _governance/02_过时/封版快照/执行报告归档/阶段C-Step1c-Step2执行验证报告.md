---

doc_id: ASSET-040
type: report
domain: whitepaper
---
trust_level: L2
# 阶段 C · Step 1c + Step 2 执行验证报告

> 日期：2026-07-31 | 范围：白皮书 v1.5 全量验证修复 · 阶段 C（知识资产治理）
> 状态：✅ 全部验收目标达成

---

## 一、Part A · Step 1c 存量 FM 修正

**执行**：11 个"原有 FM"文件修正（4 个 checklist→reference、3 个 doc→document、id 全部 4 段化、FAQ domain knowledge→finance），0 失败（`_staging\step1c_fix_log_20260731.json`）。

> 说明：指令中"标书提交前全面检查清单模板"等 7 个文件经侦查确认 **Step1b 已写入合规 FM**（type=reference/contract、4 段 id），无需再改；实际待修为 khc 报告的 11 个存量文件。

## 二、Part B · Step 2 链接治理

| 操作 | 数量 | 说明 |
| :--- | :--: | :--- |
| 附录 A 文件改名 | 8 | 精确路径匹配，0 副本误伤 |
| rename 链接替换 | 21 | `[[旧中文名]]` → `[[新名]]`（保留显示文本） |
| 跨区引用降级 | 6 | `[[治理中枢 MOC]]` 等指向 _governance/wiki → 纯文本保留语义 |
| GBK 乱码链接修复 | 3 | 00_合同编制工作台.md 内固化的乱码链接 → 正确目标 |
| MOC 残留清理 | 2 | 降级残留 `]]`/未闭合 `[[` 修复 |
| 白皮书参考资料补 FM | 1 | `_approved\白皮书v1.5全量验证修复方案.md` 合规化 |

**根因修复**：khc `check_links` 不支持 `[[目标|显示]]` 管道格式 → 193 条有效链接被误报为断链；增强解析后断链 233 → 真实 40。

## 三、khc 验证对比

| 指标 | Step1b 后 | Step1c+2 后 | 目标 | 判定 |
| :--- | :--: | :--: | :--: | :--: |
| 有效 Frontmatter | 519 | **520/520** | — | ✅ |
| no_frontmatter | 0 | **0** | ≤50 | ✅ |
| invalid_type | 7 | **0** | 0 | ✅ |
| invalid_id | 11 | **0** | 0 | ✅ |
| domain_mismatch | 1 | **0** | 0 | ✅ |
| 断链 | 233 | **16** | ≤30 | ✅ |
| 链接有效率 | 70.8% | **98.0%** | — | ✅ |

## 四、剩余 16 条断链（内容缺失类，非命名类）

| 类型 | 数量 | 处置 |
| :--- | :--: | :--- |
| `Historical_*_CrossLink_v1.0` | 12 | 历史台账交叉链接，目标不在 _approved，需人工确认归档位置 |
| `04_模板/`、`templates/` | 2 | 目录链接（目录存在，khc 目录口径），建议改 MOC 图谱引用方式 |
| `经营管理/采购管理知识图谱运维MOC` | 2 | 运维 MOC 文件缺失，待后续创建 |

## 五、审计产物（_staging 三件套）

- `frontmatter_apply_log_20260731.json`（Step1b 写入审计）
- `broken_links_prediction_20260731.json`（Step2 全量链接分类）
- `link_replacement_log_20260731.json`（Step2 替换审计：文件/行号/旧/新）
- 附：`step1c_fix_log_20260731.json`、备份 `frontmatter_backup_20260731.zip`

## 六、技术债（待后续）

1. cross_index 索引需同步 8 个改名文件
2. 00_合同编制工作台.md 正文仍含其他 GBK 乱码（本次仅修链接）
3. Historical CrossLink 目标文件归档位置待确认
4. 两个"运维 MOC"文件待创建
