
## Pre-commit 钩子增强：文件名静态检查
- 检查项：文件名是否符合 2.2.y 白名单规范。
- 拦截逻辑：匹配文件名是否仅含合法字符集。
- 报错信息：'ERROR: Invalid filename. Only lowercase a-z, 0-9, hyphen, underscore allowed.'

## Pre-commit 钩子逻辑：Placeholder 识别
- **逻辑**：读取文件 Frontmatter。
- **条件**：若 status == 'pending'。
- **动作**：
 - Bypass: UTF-8 BOM 检查（允许）、内容非空检查（允许）。
 - Enforce: 宪法字段存在性检查（必须）、安全扫描（必须）。
- **日志**：输出 [INFO] Placeholder detected, partial bypass enabled.

### 7.x.y WIP（施工中）管理规范
为防止半成品污染正式知识库，建立严格的开发沙箱隔离机制。

1. **唯一路径**：所有正在编写、修改或重构但尚未达到发布标准的文件，**必须**存放于 _staging/dev_wip/ 目录下。
2. **命名规范**：
 - 格式：{feature_name}-WIP-v{domain}.md。
 - 示例：contract_audit_logic-WIP-v1.0.md。
 - 禁止使用 Emoji（继承 P0-1.2）。
3. **生命周期**：
 - **开发**：在 dev_wip 中编辑，状态标记为 status: wip。
 - **转正**：开发完毕 -> 移至 _approved/{domain}/ -> 状态改为 active -> 提交 PR。
 - **废弃**：不再需要的 WIP 文件 -> 移至 _archive/historical/ 或直接删除。
4. **工具约束**：
 - Pre-commit 钩子在 dev_wip 中仅执行安全扫描，**不执行**链接有效性检查和 Frontmatter 完整性检查（因为 WIP 允许残缺）。
 - 验收脚本（v1.4+）**不扫描** _staging/ 目录内容。
