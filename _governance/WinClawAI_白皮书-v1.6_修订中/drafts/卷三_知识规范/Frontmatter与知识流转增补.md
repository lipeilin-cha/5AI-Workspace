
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
