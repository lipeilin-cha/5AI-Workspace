---
doc_id: SYS-ARCHIVE-TOMBSTONES-README
status: active
last_updated: 2026-08-04
type: reference
domain: governance
---
# _archive/tombstones/ 墓碑目录

## 用途
依据白皮书 §1.2-5（Tombstone 指针保留·堆肥）、§1.4-4、§3.1.4-1/2/3：
被废弃/替换的知识文件不以物理删除处理，而是在此目录保留"墓碑"记录，
支持指针追溯（堆肥）与可恢复性（revivable）。

## 墓碑文件格式（.md）

```yaml
---
doc_id: <原文件 doc_id>
status: tombstone
tombstoned_at: <YYYY-MM-DD>
reason: <废弃原因>
overrides: <被哪个新文件替代（可选）>
revivable_after: <可恢复日期 YYYY-MM-DD（可选）>
---
```

## 规则
- 任何从 _approved/ 移除的文件，必须在此登记墓碑后，才可移入 _archive/
- overrides / revivable_after 为可选字段，按需填写
- 墓碑文件永不物理删除（除非该知识彻底失效且经治理层确认）

## 当前状态
- 目录创建时间：2026-08-04
- 当前墓碑文件数：0（机制已就位，尚无归档动作）
