
## Pre-commit 钩子增强：文件名静态检查
- 检查项：文件名是否符合 2.2.y 白名单规范。
- 拦截逻辑：匹配文件名是否仅含合法字符集。
- 报错信息：'ERROR: Invalid filename. Only lowercase a-z, 0-9, hyphen, underscore allowed.'
