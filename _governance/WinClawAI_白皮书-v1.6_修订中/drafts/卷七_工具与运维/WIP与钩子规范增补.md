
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
