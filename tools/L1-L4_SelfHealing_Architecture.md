# WinClaw L1-L4 自修复体系 (ADR-2026-022)

## 1. 架构概述
为实现知识库的长期自治，建立四级自修复脚本体系，从基础修复到智能治理。

## 2. 级别定义

### L1: 基础修复 (Basic Fixes)
- **职责**：修正 Frontmatter 语法错误、补全必填字段、统一文件名格式
- **触发**：Pre-commit 钩子 / 手动执行
- **示例**：补全 Frontmatter 缺失字段(created, status, type, domain)、修正 YAML 语法错误、统一文件名转小写
- **方案**：Python + ruamel.yaml（结构化解析，非正则）
- **脚本**：	ools/l1_basic_fixes.py

### L2: 链接维护 (Link Maintenance)
- **职责**：维护知识图谱连接性
- **触发**：每日定时任务 / CI Pipeline
- **示例**：检测并修复 Broken Links、更新 MOC 反向链接、标记孤立节点
- **脚本**：	ools/l2_link_maintenance.py

### L3: 内容合规 (Content Compliance)
- **职责**：确保内容符合业务规范和宪法
- **触发**：每周定时任务 / Merge Request
- **示例**：检查 ADR 三字段完整性、验证采购模板业务逻辑、检测敏感词或合规风险
- **脚本**：	ools/l3_content_compliance.py

### L4: 智能治理 (Intelligent Governance)
- **职责**：基于规则的深度优化
- **触发**：月度审计 / 人工触发
- **示例**：自动生成标签(Auto-tagging)、识别重复内容(Deduplication)、知识图谱拓扑优化
- **脚本**：	ools/l4_intelligent_gov.py

## 3. 执行顺序
L1 -> L2 -> L3 -> L4（低级脚本失败阻断高级脚本执行）

## 4. 技术约束
- L1 必须使用 ruamel.yaml 进行 YAML 解析（禁止正则直接操作 YAML 文本）
- 所有脚本必须支持 --dry-run 模式（预览变更，不实际写入）
- 所有脚本必须输出结构化日志（JSON Lines 格式）

## 5. 状态
- L1: [READY] 架构定义完成，骨架建立中
- L2: [TODO]
- L3: [TODO]
- L4: [IN PROGRESS] skeleton built
