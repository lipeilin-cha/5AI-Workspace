# cross_index 索引重建报告

**执行时间**：2026-07-28 16:00
**扫描范围**：_approved/（463 个 .md 文件）

## 统计结果

| 指标 | 数值 |
|:---|:---:|
| 扫描文件数 | 463 |
| 索引条目数 | 463（100%） |
| 索引文件大小 | 86.3 KB |
| 清理旧索引 | 4 个文件 + 1 个目录已删除 |

## 索引文件清单

| 文件名 | 大小 |
|:---|:---:|
| index.json | 86.3 KB |
| config_hash.json | 0.1 KB |
| fuse_status.json | ~0 KB |
| health_fail_count.json | ~0 KB |

## _approved 子目录结构（463 个 .md 文件）

| 目录 | 业务域 | 文件数（含子目录） |
|:---|:---|:---:|
| bidding/ | 投标管理 | 54 |
| contract_mgmt/ | 合同管理 | ~300+ |
| finance/ | 经营分析 | 30 |
| procurement/ | 采购管理 | 45+ |
| temp/ | 临时目录 | 少量 |

## 变更记录

| 步骤 | 操作 | 状态 |
|:---|:---|:---:|
| Step 1 - 检查旧索引 | 识别旧数据（index.json 89KB、auto_fix_state.json、INFRASTRUCTURE_SURVEY_REPORT.md、selfcheck_evidence/） | [PASS] |
| Step 2 - 清理旧数据 | 保留 3 个核心状态文件，删除其余 4 项 | [PASS] |
| Step 3 - 重建索引 | tools/rebuild_cross_index.py --full-rebuild --source _approved | [PASS] |
| Step 4 - 验证完整性 | _approved.md 文件数 463 = 索引条目数 463 ✓ | [PASS] |

## 状态

- [x] 索引重建完成
- [x] 无报错
- [ ] 待进入任务2（MOC 双重设置检查）
