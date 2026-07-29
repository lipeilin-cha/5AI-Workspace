
### 3.1.x 文件状态机（Status Lifecycle）
为规范知识流转，所有文档必须在 Frontmatter 中定义 status 字段。合法取值如下：

1. **active（活跃）**：当前生效的正式文档。
2. **pending（占位/待转正）**：[NEW] 已创建但尚未填充内容的占位文件，或正在审批/编写中的草稿。
 - **约束**：允许存在于 _approved 目录中，但不得参与最终业务闭环（除非被显式引用）。
 - **豁免**：在链接有效性检查（3.1）中，指向 pending 文件的链接不计入断链。
 - **转正**：内容填充完毕后，必须手动修改为 active。
3. **deprecated（废弃）**：已过期或将迁移至 _archive 的文件。
4. **wip（施工中）**：仅存在于 _staging/dev_wip/ 的开发中文件（见 P0-7.2）。

**状态流转**：pending -> active -> deprecated -> archived。

### 3.1.y Placeholder 豁免规则（The Safe Harbor）
为保障知识库演进效率，对 status: pending 的文件实施有限豁免。豁免仅适用于自动化检查工具，不适用于人工审查。

1. **豁免项（Allowed Exceptions）**：
 - **内容为空**：允许文件 Body 为空，仅保留 Frontmatter 骨架。
 - **链接为空**：允许不存在有效的 relates 或 relates_core 链接。
 - **字段缺失**：允许缺失 tags、updated 等非核心字段。

2. **禁止豁免项（Hard Constraints）**：
 - **宪法字段**：必须包含 id, type, domain, status。
 - **安全扫描**：仍需通过 safety_check.py（如路径穿越、Prompt Injection 检测）。
 - **命名规范**：必须遵守 P0-1.2 文件名白名单。

3. **工具适配**：
 - **Pre-commit 钩子**：检测到 status: pending 时，跳过内容长度检查和链接有效性检查。
 - **验收脚本**：统计 pending 文件数量，若超过活跃文件的 20%，发出 [WARN]。
