---
type: documentation
domain: governance
---
# .githooks/ — WinClaw Pre-commit Hook 发布目录

> 建立：2026-07-31（P1 补丁 1）| 维护：主智能体

## 目的

将 pre-commit 合规检查链（宪法红线 + ADR Gate）**随仓库版本化**，确保重装 WinClaw / 重新克隆仓库后 hook 自动生效，不再依赖本机 `.git/hooks/` 的手工部署。

## 目录内容

| 文件 | 作用 | 备注 |
|------|------|------|
| `pre-commit` | git hook 入口（bash） | 动态路径（`git rev-parse --show-toplevel`），Break-Glass / 祖父条款 / 正常模式三段 |
| `pre-commit-hook.ps1` | Phase 1 宪法红线检查 | 发布快照副本 |
| `pre-commit-checks.ps1` | P0 白皮书 v1.5 合规检查模块（被 hook.ps1 调用） | 发布快照副本 |

## 运行真理源

- **运行时**：`.githooks/pre-commit` 调用 `tools/pre-commit-hook.ps1`（Phase 1）→ `tools/adr_gate.py`（Phase 2）。`tools/` 下的脚本是**运行真理源**。
- **本目录**：`pre-commit-hook.ps1` / `pre-commit-checks.ps1` 为**发布快照副本**，用于重装/克隆后恢复，以及供 Git 模板（`git init --template`）分发。
- **同步规范**：修改 `tools/` 下任一 hook 脚本后，必须同步复制到本目录（`Copy-Item tools/pre-commit-hook.ps1 .githooks/` 等），否则发布快照过期。

## 启用方式

仓库级（当前仓库立即生效）：

```bash
git config core.hooksPath .githooks
```

全局模板（新仓库自动带 hook）：

```bash
git config --global init.templateDir "C:/WinClaw_Vault/.githooks"
```

## 豁免规则

`.gitignore` 末尾已加：

```
!.githooks/
!.githooks/*
!.githooks/*.ps1
```

（`*.ps1` 全局忽略规则对 `.githooks/` 豁免，确保 hook 脚本可入库。）

## 旁路（仅审计留痕场景，正常流程禁用）

- `--break-glass`：跳过全部检查，写入 `logs/honeypot.log`
- `grandfather: true`：ADR + 宪法同次提交，写入 `logs/grandfather.log`（跳过 ADR Gate）
