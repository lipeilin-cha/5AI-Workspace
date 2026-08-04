
### 7.y.z ADM 三字段强制规范（The Decision Contract）
所有架构决策记录（ADR）必须以 YAML Frontmatter 形式包含以下三个强制字段。缺失任一字段的 ADR 视为无效，不得合入主分支。

1. **decision（决策内容）**：[强制] 一句话明确我们选择了什么。
 - 示例：decision: 采用 UTF-8 without BOM 作为所有 .ps1 脚本的编码标准
 - 约束：必须为陈述句，禁止模糊措辞（如可能、或许）。

2. **alternatives（备选方案）**：[强制] 列出至少 1 个被否决的替代方案及否决理由。
 - 示例：alternatives: [UTF-8 with BOM（否决：PowerShell 5.1 解析不稳定）, GBK（否决：跨平台不兼容）]
 - 约束：禁止只写无其他方案。若确实唯一，须注明唯一可行方案并解释。

3. **consequences（后果与影响）**：[强制] 描述该决策带来的正面和负面后果。
 - 示例：consequences: 正面：跨平台兼容；负面：旧脚本需批量转码
 - 约束：必须同时列出正负面，禁止只报喜不报忧。

4. **校验机制**：
 - Pre-commit 钩子：检测 _governance/ADR/*.md 的 Frontmatter，缺失三字段则拦截。
 - 验收脚本（v1.4+）：扫描 ADR 目录，统计合规率，低于 100% 则 [FAIL]。
