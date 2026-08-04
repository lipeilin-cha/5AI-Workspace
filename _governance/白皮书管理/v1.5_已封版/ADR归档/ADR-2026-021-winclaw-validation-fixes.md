---

doc_id: ASSET-013
id: adr-2026-021
type: adr
domain: governance
status: accepted
title: 验收驱动的白皮书 v1.6 修正清单
date: 2026-07-29
decision: "实施 ADR-2026-021：验收驱动的白皮书修正"
alternatives:
- "维持现状（否决：无法满足当前治理需求）"
consequences: "正面：治理标准化；负面：需要对齐现有工作流"
created: '2026-07-29'
tags:
- acceptance
- adr
- governance
---
trust_level: L2
# ADR-2026-021：验收驱动的白皮书修正

## 背景

2026-07-28 的 v1.3 全量验收发现 9 处白皮书规范与实际实践不符，导致验收 FAIL。

## 决策

发起白皮书 v1.6 修订，修正以下条款：

| # | 白皮书条款 | 问题 | 修正草案 |
|:---:|:---|:---|:---|
| 1 | 卷二 §2.2 | concepts/ 目录未定义 | 新增 concepts/ 目录规范 |
| 2 | 卷三 §3.1.2 | 占位文件 status: active 无定义 | 增补 pending 状态合法性 |
| 3 | 卷三 §3.1.3 | 占位文件转正无标准流程 | 增补转正 SOP |
| 4 | 卷一 §1.5 | 人工确认节点无量化标准 | 增补人类占比 ≥80% 指标 |
| 5 | 卷五 §5.4 | 五级自愈无端到端验证 | 增补 L1-L4 独立测试脚本 |
| 6 | 卷六 §6.x | CHANGELOG 与 Tag 对齐无强制 | 增补发版必须打 Tag 规则 |
| 7 | 卷六 §6.4 | 白皮书未记录设计原因 | 增补溯源文件规范 |
| 8 | 卷七 §7.7 | 术语一致性未检查 | 增补术语统一表 |
| 9 | 卷七 §7.10 | ADM 格式校验粒度不足 | 增补三字段强制要求 |

## 影响

- 验收脚本 v1.4 需同步更新
- 下次验收（2026-08-28）验证修正效果
- 占位文件按 3.1 特许条款保留在工作区

## Option A �޸���¼��2026-07-29 10:36��

ִ���޸���������֤���߲��� + Frontmatter ע�� + Git �ύ����
- Added: tools/link_validator.py �� ������֤����
- Added: _metrics/reports/link_validation_*.md �� ������֤����
- Fixed: 9 �� redirect.md �ļ�ע�� Frontmatter��domain=general��
- Skipped: 472 ������ Frontmatter �ļ�
- Skipped: 0 ��ռλ�ļ�����ռλ�ļ���������
- Committed: 90 files changed (+1233/-678)
