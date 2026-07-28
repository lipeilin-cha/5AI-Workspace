# v1.5 核心硬状态（不可篡改）

## 基础信息

当前版本：v1.5-production-ready（已打Git Tag，基准Commit：badaf39、f148bea）

仓库根目录：C:\WinClaw_Vault（严禁在C:\Windows\System32执行Git操作）

## 智能体

7/7在线（main/contract/procurement/analysis/bid/purchase/system-analyst），仅system-analyst缺失SOUL.md

## 内核脚本

18/18核心脚本路径硬化完成，含health_check.py、cognitive_mapper.py、SOP_Enforcer.py

## Junction

contract/knowledge → _approved/contract_mgmt，联通性正常

## 知识图谱

wiki/maps/knowledge_topology.graphml，462节点/296边，每日08:30自动刷新

## 自动化任务

WinClaw_Daily_Inspector，每日08:30以SYSTEM权限静默运行

---

# 安全铁律（违反即事故）

密钥隔离：.env/*.key/*.pem永不入Git，已写入.gitignore屏蔽

脚本保护：自动化脚本必须存放在仓库根目录，且执行git add+git commit纳入追踪，否则会被清理机制删除

操作授权：涉及文件删除、Git重置、系统配置修改，必须先展示计划等待用户明确指令

---

# 运维SOP（必须严格执行）

## Git清理双步法

查：git ls-files | Select-String "关键字" 确认完整路径

删：git rm --cached "完整路径"（例：_archive/duplicates_20260726/，不得省略前缀）

提：git commit -m "housekeeping: xxx"

## Windows任务注册

仅用PowerShell Register-ScheduledTask，禁止使用.bat文件（中文UTF-8编码会导致cmd.exe解析乱码）

## 日志处理

已追踪的日志文件执行git update-index --assume-unchanged <file>解除追踪

## SYSTEM账户跑Git

脚本内必须用2>$null吞掉错误，避免任务返回非零值（已知非致命错误码：4294770688）

---

# 踩坑禁忌（绝对不能再犯）

不得在C:\Windows\System32目录下执行Git命令，会报fatal: not a git repository

不得用git rm --cached duplicates_20260726/这类短路径，必须用完整路径_archive/duplicates_20260726/

不得依赖聊天指令作为长期记忆，会话压缩后指令会丢失，所有规则必须写入文件

不得在未确认路径的情况下执行git rm，会误删文件

---

# 当前Backlog

P2：补全system-analyst/SOUL.md

P2：统一_approved/下文件的trust_level Frontmatter

P3：配置Git远程仓库

