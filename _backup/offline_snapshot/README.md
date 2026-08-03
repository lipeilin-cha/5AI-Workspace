---
doc_id: DR-SNAPSHOT-2026-001
title: 离线恢复快照（Offline Snapshot）
status: active
version: v1.0
type: docs
domain: dr
created: 2026-08-04
owner: 李培林
---

# 离线恢复快照（Offline Snapshot）

> 裸机恢复独立恢复包（宪章 11.A.7 / 11.C.6）。与在线备份物理隔离，建议异地存放。

## 内容

- `openclaw.golden.json` — 脱敏配置（等效 latest）
- `golden_baseline_*.pkg` — 黄金基线包
- `.env.sample` — 密钥占位模板（真实值在密码管理器）
- `requirements.txt` — pip 依赖锁定
- `git_bundle.bundle` — git bundle 全量（可离线 clone）

## 恢复

详见 `docs/BARE_METAL_RECOVERY.md` 第 3 节分步流程。
