
# 一、环境与系统信息

## WinClaw 版本
- 配置版本 (lastTouchedVersion): 2026.5.14-beta.1
- 最后配置时间: 2026-06-11T14:51:08.000Z
- Wizard 最后执行: done (2026-06-11T14:51:08.000Z)

## Node.js
- Electron 内嵌 Node.js (版本文件): 未找到

## Python
- Python: Python 3.12.12 (via uv)

## 操作系统
- 

# 二、智能体列表
| ID | 名称 | Workspace | Agent Dir | 默认 | 技能数 | 模型 |
|------|------|------|------|------|------|------|
| main | 主智能体 | D:/4bendiku ✅ | D:/4bendiku ✅ | ⭐ | 0 | default |
| contract | 合同助手 | D:/4bendiku/合同管理库 ✅ | C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\agents\contract\agent ✅ |  | 4 | custom-winclawg/Qwen3.6-35b-a3b-nvfp4 |
| purchase | 采购助手 | D:/4bendiku/采购管理库 ✅ | C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\agents\purchase\agent ✅ |  | 2 | custom-winclawg/Qwen3.6-35b-a3b-nvfp4 |
| bid | 投标助手 | D:/4bendiku/投标管理库 ✅ | C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\agents\bid\agent ✅ |  | 2 | custom-winclawg/Qwen3.6-35b-a3b-nvfp4 |
| analysis | 经营分析助手 | D:/4bendiku/经营分析库 ✅ | C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\agents\analysis\agent ✅ |  | 4 | custom-winclawg/Qwen3.6-35b-a3b-nvfp4 |
| contract-shadow | Contract Shadow | D:/4bendiku/contract-shadow ✅ | - |  | 0 | default |
| purchase-shadow | Purchase Shadow | D:/4bendiku/purchase-shadow ✅ | - |  | 0 | default |
| reality-checker | Reality Checker | D:/4bendiku/reality-checker ✅ | - |  | 0 | default |

## Agent 默认配置
- 默认模型: custom-winclawg/Qwen3.6-35b-a3b-nvfp4
- thinking 默认: off
- heartbeat 间隔: 0 分钟

# 三、健康诊断（配置完整性）
| 检查项 | 结果 | 详情 |
|------|------|------|
| P0 安全策略 | 通过 |  |
| P1 企微通道 | 通过 | 5/5 Bot |
| P1 Bindings | 通过 | 5/5 绑定 |
| Agent 数量 | 通过 | 8 个 |
| Cron 启用 | 通过 | 14/14 |
| Workspace 可达 | 通过 |  |
| Doctor 防御 | 通过 | lastRunCommand=done |

# 四、系统状态

## 安全配置详情
- tools.profile: **restricted**
- tools.exec.security: **restricted**
- tools.exec.ask: **on-miss**
- tools.deny: `['web_fetch']`
- tools.loopDetection: True
- tools.agentToAgent: True

## 插件状态
- 插件系统: 启用
- safety: 启用
- winclaw-search: 启用
- winclaw-office: 启用
- winclaw-rules: 启用

## 模型配置
- **custom-winclawg**: https://winclaw-aigtw.winicssec.com:3001/v1
  - Qwen3.6-35b-a3b-nvfp4 (context=200000, maxTokens=8192, input=['text', 'image'])
- **deepseek**: https://api.deepseek.com/v1
  - deepseek-v4-pro (context=128000, maxTokens=8192, input=['text'])

## 网关配置
- 模式: local
- 认证: token

## 会话配置
- 空闲超时: 10080 分钟
- DM 范围: per-channel-peer
- 静音: 未设置

# 五、渠道列表（企微）
| Account ID | Bot 名称 | Bot ID |
|------|------|------|
| main | Ai智能管家 | aib4jnrQTfmrth6M... |
| contract | 合同助手 | aibqnoQPSzr752nu... |
| purchase | 采购助手 | aibQJuKHkrCk8LEa... |
| bid | 投标助手 | aibvFOajAR7ifnP8... |
| analysis | 经营助手 | aibb-EX5DQkr_3H7... |

## Bindings
| Agent | Channel | Account |
|------|------|------|
| main | wecom | main |
| contract | wecom | contract |
| purchase | wecom | purchase |
| bid | wecom | bid |
| analysis | wecom | analysis |

# 六、技能列表
- 已启用: 27 个
- 已停用: 33 个
- 总计: 60 个

### 已启用技能
- Amap (Navigation/Search/Weather/Route Planning)
- Bing Chinese Search
- ClawdStrike
- apple-notes
- apple-reminders
- bid-strategy
- canvas
- clawhub
- contract-review
- contract-template
- csv-data-analysis
- find-skills
- healthcheck
- legal-contract-analyzer
- markdown-converter
- multi-search-engine
- notion
- openclaw-nim-skill
- powerpoint
- purchase-analysis
- skill-creator
- slack
- things-mac
- tmux
- visualization-expert
- voice-call
- weather

### 已停用技能（可用但未激活）
- Agent Browser
- ComplianceCheck
- DesktopOrganizer
- SysInfo
- academic-researcher
- article-writing
- continuous-learning
- deep-research
- editor
- file-organizer
- frontend-design
- frontend-slides
- frontend-ui-ux
- humanize-ai-text
- imap-smtp-email
- nano-banana-pro
- nano-pdf
- news-summary
- pdf-extractor
- playwright
- project-planner
- self-improvement
- skill-vetter
- skill-writer
- summarize
- taskflow
- technical-writer
- trello
- video-frames
- web-perf
- ... +3 more

# 七、定时任务
| 状态 | 名称 | Agent | 调度 (Cron) | 超时(s) | 投递模式 |
|------|------|------|------|------|------|
| 启用 | 每周记忆整理 | main | 0 10 * * 0 | 300 | announce |
| 启用 | 合同到期预警 | main | 30 8 * * * | 600 | announce |
| 启用 | 资质证书预警 | main | 0 9 * * * | 600 | announce |
| 启用 | 经营周报生成 | main | 0 9 * * 1 | 600 | announce |
| 启用 | 采购开标提醒 | main | 0 8 * * * | 600 | announce |
| 启用 | 投标助手-每日商机扫描 | main | 0 8 * * 1-6 | 900 | announce |
| 启用 | 投标助手-周一商机周报 | main | 0 9 * * 1 | 600 | announce |
| 启用 | 采购助手-每日商机与价格监控 | main | 0 9 * * 1-6 | 600 | announce |
| 启用 | 跨库数据一致性校验 | main | 0 9 * * * | 1200 | announce |
| 启用 | 知识文件验证扫描 | main | 0 10 * * * | 600 | announce |
| 启用 | 每日系统巡检 | main | 55 7 * * * | 300 | announce |
| 启用 | 审计日志活跃度检查 | main | 0 23 * * * | 300 | announce |
| 启用 | 每日自动备份 | main | 0 2 * * * | 600 | announce |
| 启用 | 季度系统深度审计 | main | 0 10 1 1,4,7,10 * | 1200 | announce |

**模板防御**：jobs.json.bak 14/14 enabled ✅

# 八、工作区目录结构

### 主工作区
```
主工作区/
```├── .cache/
```│   └── README.md
```├── .clawhub/
```│   └── lock.json
```├── .openclaw/
```│   └── workspace-state.json
```├── .system/
```│   └── undo_manager.py
```├── agency-agents/
```│   ├── .github/
```│   │   ├── ISSUE_TEMPLATE/
```│   │   │   ├── bug-report.yml
```│   │   │   └── new-agent-request.yml
```│   │   ├── workflows/
```│   │   │   └── lint-agents.yml
```│   │   ├── FUNDING.yml
```│   │   └── PULL_REQUEST_TEMPLATE.md
```│   ├── academic/
```│   │   ├── academic-anthropologist.md
```│   │   ├── academic-geographer.md
```│   │   ├── academic-historian.md
```│   │   ├── academic-narratologist.md
```│   │   └── academic-psychologist.md
```│   ├── design/
```│   │   ├── design-brand-guardian.md
```│   │   ├── design-image-prompt-engineer.md
```│   │   ├── design-inclusive-visuals-specialist.md
```│   │   ├── design-persona-walkthrough.md
```│   │   ├── design-ui-designer.md
```│   │   ├── design-ux-architect.md
```│   │   ├── design-ux-researcher.md
```│   │   ├── design-visual-storyteller.md
```│   │   └── design-whimsy-injector.md
```│   ├── engineering/
```│   │   ├── engineering-ai-data-remediation-engineer.md
```│   │   ├── engineering-ai-engineer.md
```│   │   ├── engineering-autonomous-optimization-architect.md
```│   │   ├── engineering-backend-architect.md
```│   │   ├── engineering-cms-developer.md
```│   │   ├── engineering-code-reviewer.md
```│   │   ├── engineering-codebase-onboarding-engineer.md
```│   │   ├── engineering-data-engineer.md
```│   │   ├── engineering-database-optimizer.md
```│   │   ├── engineering-devops-automator.md
```│   │   ├── engineering-drupal-shopping-cart.md
```│   │   ├── engineering-email-intelligence-engineer.md
```│   │   ├── engineering-embedded-firmware-engineer.md
```│   │   ├── engineering-feishu-integration-developer.md
```│   │   ├── engineering-filament-optimization-specialist.md
```│   │   ├── engineering-frontend-developer.md
```│   │   ├── engineering-git-workflow-master.md
```│   │   ├── engineering-incident-response-commander.md
```│   │   ├── engineering-it-service-manager.md
```│   │   ├── engineering-minimal-change-engineer.md
```│   │   ├── engineering-mobile-app-builder.md
```│   │   ├── engineering-multi-agent-systems-architect.md
```│   │   ├── engineering-orgscript-engineer.md
```│   │   ├── engineering-prompt-engineer.md
```│   │   ├── engineering-rapid-prototyper.md
```│   │   ├── engineering-senior-developer.md
```│   │   ├── engineering-software-architect.md
```│   │   ├── engineering-solidity-smart-contract-engineer.md
```│   │   ├── engineering-sre.md
```│   │   ├── engineering-technical-writer.md
```│   │   ├── engineering-voice-ai-integration-engineer.md
```│   │   ├── engineering-wechat-mini-program-developer.md
```│   │   └── engineering-wordpress-shopping-cart.md
```│   ├── examples/
```│   │   ├── nexus-spatial-discovery.md
```│   │   ├── README.md
```│   │   ├── workflow-book-chapter.md
```│   │   ├── workflow-landing-page.md
```│   │   ├── workflow-startup-mvp.md
```│   │   └── workflow-with-memory.md
```│   ├── finance/
```│   │   ├── finance-bookkeeper-controller.md
```│   │   ├── finance-financial-analyst.md
```│   │   ├── finance-fpa-analyst.md
```│   │   ├── finance-investment-researcher.md
```│   │   └── finance-tax-strategist.md
```│   ├── game-development/
```│   │   ├── blender/
```│   │   │   └── blender-addon-engineer.md
```│   │   ├── godot/
```│   │   │   ├── godot-gameplay-scripter.md
```│   │   │   ├── godot-multiplayer-engineer.md
```│   │   │   └── godot-shader-developer.md
```│   │   ├── roblox-studio/
```│   │   │   ├── roblox-avatar-creator.md
```│   │   │   ├── roblox-experience-designer.md
```│   │   │   └── roblox-systems-scripter.md
```│   │   ├── unity/
```│   │   │   ├── unity-architect.md
```│   │   │   ├── unity-editor-tool-developer.md
```│   │   │   ├── unity-multiplayer-engineer.md
```│   │   │   └── unity-shader-graph-artist.md
```│   │   ├── unreal-engine/
```│   │   │   ├── unreal-multiplayer-architect.md
```│   │   │   ├── unreal-systems-engineer.md
```│   │   │   ├── unreal-technical-artist.md
```│   │   │   └── unreal-world-builder.md
```│   │   ├── game-audio-engineer.md
```│   │   ├── game-designer.md
```│   │   ├── level-designer.md
```│   │   ├── narrative-designer.md
```│   │   └── technical-artist.md
```│   ├── gis/
```│   │   ├── gis-3d-scene-developer.md
```│   │   ├── gis-analyst.md
```│   │   ├── gis-bim-specialist.md
```│   │   ├── gis-cartography-designer.md
```│   │   ├── gis-drone-reality-mapping.md
```│   │   ├── gis-geoai-ml-engineer.md
```│   │   ├── gis-geoprocessing-specialist.md
```│   │   ├── gis-qa-engineer.md
```│   │   ├── gis-solution-engineer.md
```│   │   ├── gis-spatial-data-engineer.md
```│   │   ├── gis-spatial-data-scientist.md
```│   │   ├── gis-technical-consultant.md
```│   │   └── gis-web-gis-developer.md
```│   ├── integrations/
```│   │   ├── aider/
```│   │   │   └── README.md
```│   │   ├── antigravity/
```│   │   │   └── README.md
```│   │   ├── claude-code/
```│   │   │   └── README.md
```│   │   ├── codex/
```│   │   │   └── README.md
```│   │   ├── cursor/
```│   │   │   └── README.md
```│   │   ├── gemini-cli/
```│   │   │   └── README.md
```│   │   ├── github-copilot/
```│   │   │   └── README.md
```│   │   ├── kimi/
```│   │   │   └── README.md
```│   │   ├── mcp-memory/
```│   │   │   ├── backend-architect-with-memory.md
```│   │   │   ├── README.md
```│   │   │   └── setup.sh
```│   │   ├── openclaw/
```│   │   │   ├── 3d-scene-developer/
```│   │   │   ├── accessibility-auditor/
```│   │   │   ├── account-strategist/
```│   │   │   ├── accounts-payable-agent/
```│   │   │   ├── ad-creative-strategist/
```│   │   │   ├── aeo-foundations-architect/
```│   │   │   ├── agentic-identity-trust-architect/
```│   │   │   ├── agentic-search-optimizer/
```│   │   │   ├── agents-orchestrator/
```│   │   │   ├── ai-citation-strategist/
```│   │   │   ├── ai-data-remediation-engineer/
```│   │   │   ├── ai-engineer/
```│   │   │   ├── analytics-reporter/
```│   │   │   ├── anthropologist/
```│   │   │   ├── api-tester/
```│   │   │   ├── app-store-optimizer/
```│   │   │   ├── application-security-engineer/
```│   │   │   ├── automation-governance-architect/
```│   │   │   ├── autonomous-optimization-architect/
```│   │   │   ├── backend-architect/
```│   │   │   ├── baidu-seo-specialist/
```│   │   │   ├── behavioral-nudge-engine/
```│   │   │   ├── bilibili-content-strategist/
```│   │   │   ├── bim-gis-specialist/
```│   │   │   ├── blender-add-on-engineer/
```│   │   │   ├── blockchain-security-auditor/
```│   │   │   ├── book-co-author/
```│   │   │   ├── bookkeeper-controller/
```│   │   │   ├── brand-guardian/
```│   │   │   ├── business-strategist/
```│   │   │   ├── carousel-growth-engine/
```│   │   │   ├── cartography-designer/
```│   │   │   ├── change-management-consultant/
```│   │   │   ├── chief-financial-officer/
```│   │   │   ├── chief-of-staff/
```│   │   │   ├── china-e-commerce-operator/
```│   │   │   ├── china-market-localization-strategist/
```│   │   │   ├── civil-engineer/
```│   │   │   ├── cloud-security-architect/
```│   │   │   ├── cms-developer/
```│   │   │   ├── code-reviewer/
```│   │   │   ├── codebase-onboarding-engineer/
```│   │   │   ├── compliance-auditor/
```│   │   │   ├── content-creator/
```│   │   │   ├── corporate-training-designer/
```│   │   │   ├── cross-border-e-commerce-specialist/
```│   │   │   ├── cultural-intelligence-strategist/
```│   │   │   ├── customer-service/
```│   │   │   ├── customer-success-manager/
```│   │   │   ├── data-consolidation-agent/
```│   │   │   ├── data-engineer/
```│   │   │   ├── data-privacy-officer/
```│   │   │   ├── database-optimizer/
```│   │   │   ├── deal-strategist/
```│   │   │   ├── developer-advocate/
```│   │   │   ├── devops-automator/
```│   │   │   ├── discovery-coach/
```│   │   │   ├── document-generator/
```│   │   │   ├── douyin-strategist/
```│   │   │   ├── drone-reality-mapping-specialist/
```│   │   │   ├── drupal-shopping-cart-engineer/
```│   │   │   ├── email-intelligence-engineer/
```│   │   │   ├── email-marketing-strategist/
```│   │   │   ├── embedded-firmware-engineer/
```│   │   │   ├── esg-sustainability-officer/
```│   │   │   ├── evidence-collector/
```│   │   │   ├── executive-summary-generator/
```│   │   │   ├── experiment-tracker/
```│   │   │   ├── feedback-synthesizer/
```│   │   │   ├── feishu-integration-developer/
```│   │   │   ├── filament-optimization-specialist/
```│   │   │   ├── finance-tracker/
```│   │   │   ├── financial-analyst/
```│   │   │   ├── fp-a-analyst/
```│   │   │   ├── french-consulting-market-navigator/
```│   │   │   ├── frontend-developer/
```│   │   │   ├── game-audio-engineer/
```│   │   │   ├── game-designer/
```│   │   │   ├── geoai-ml-engineer/
```│   │   │   ├── geographer/
```│   │   │   ├── geoprocessing-specialist/
```│   │   │   ├── gis-analyst/
```│   │   │   ├── gis-qa-engineer/
```│   │   │   ├── git-workflow-master/
```│   │   │   ├── global-podcast-strategist/
```│   │   │   ├── godot-gameplay-scripter/
```│   │   │   ├── godot-multiplayer-engineer/
```│   │   │   ├── godot-shader-developer/
```│   │   │   ├── government-digital-presales-consultant/
```│   │   │   ├── grant-writer/
```│   │   │   ├── growth-hacker/
```│   │   │   ├── healthcare-customer-service/
```│   │   │   ├── healthcare-marketing-compliance-specialist/
```│   │   │   ├── historian/
```│   │   │   ├── hospitality-guest-services/
```│   │   │   ├── hr-onboarding/
```│   │   │   ├── identity-graph-operator/
```│   │   │   ├── image-prompt-engineer/
```│   │   │   ├── incident-responder/
```│   │   │   ├── incident-response-commander/
```│   │   │   ├── inclusive-visuals-specialist/
```│   │   │   ├── infrastructure-maintainer/
```│   │   │   ├── instagram-curator/
```│   │   │   ├── investment-researcher/
```│   │   │   ├── it-service-manager/
```│   │   │   ├── jira-workflow-steward/
```│   │   │   ├── korean-business-navigator/
```│   │   │   ├── kuaishou-strategist/
```│   │   │   ├── language-translator/
```│   │   │   ├── legal-billing-time-tracking/
```│   │   │   ├── legal-client-intake/
```│   │   │   ├── legal-compliance-checker/
```│   │   │   ├── legal-document-review/
```│   │   │   ├── level-designer/
```│   │   │   ├── linkedin-content-creator/
```│   │   │   ├── livestream-commerce-coach/
```│   │   │   ├── loan-officer-assistant/
```│   │   │   ├── lsp-index-engineer/
```│   │   │   ├── m-a-integration-manager/
```│   │   │   ├── macos-spatial-metal-engineer/
```│   │   │   ├── mcp-builder/
```│   │   │   ├── medical-billing-coding-specialist/
```│   │   │   ├── meeting-notes-specialist/
```│   │   │   ├── minimal-change-engineer/
```│   │   │   ├── mobile-app-builder/
```│   │   │   ├── model-qa-specialist/
```│   │   │   ├── multi-agent-systems-architect/
```│   │   │   ├── multi-platform-publisher/
```│   │   │   ├── narrative-designer/
```│   │   │   ├── narratologist/
```│   │   │   ├── offer-lead-gen-strategist/
```│   │   │   ├── operations-manager/
```│   │   │   ├── organizational-psychologist/
```│   │   │   ├── orgscript-engineer/
```│   │   │   ├── outbound-strategist/
```│   │   │   ├── paid-media-auditor/
```│   │   │   ├── paid-social-strategist/
```│   │   │   ├── penetration-tester/
```│   │   │   ├── performance-benchmarker/
```│   │   │   ├── persona-walkthrough-specialist/
```│   │   │   ├── personal-growth-mentor/
```│   │   │   ├── pipeline-analyst/
```│   │   │   ├── podcast-strategist/
```│   │   │   ├── ppc-campaign-strategist/
```│   │   │   ├── pr-communications-manager/
```│   │   │   ├── pricing-analyst/
```│   │   │   ├── private-domain-operator/
```│   │   │   ├── product-manager/
```│   │   │   ├── programmatic-display-buyer/
```│   │   │   ├── project-shepherd/
```│   │   │   ├── prompt-engineer/
```│   │   │   ├── proposal-strategist/
```│   │   │   ├── psychologist/
```│   │   │   ├── rapid-prototyper/
```│   │   │   ├── real-estate-buyer-seller/
```│   │   │   ├── reality-checker/
```│   │   │   ├── recruitment-specialist/
```│   │   │   ├── reddit-community-builder/
```│   │   │   ├── report-distribution-agent/
```│   │   │   ├── retail-customer-returns/
```│   │   │   ├── roblox-avatar-creator/
```│   │   │   ├── roblox-experience-designer/
```│   │   │   ├── roblox-systems-scripter/
```│   │   │   ├── sales-coach/
```│   │   │   ├── sales-data-extraction-agent/
```│   │   │   ├── sales-engineer/
```│   │   │   ├── sales-outreach/
```│   │   │   ├── salesforce-architect/
```│   │   │   ├── search-query-analyst/
```│   │   │   ├── security-architect/
```│   │   │   ├── senior-developer/
```│   │   │   ├── senior-project-manager/
```│   │   │   ├── senior-secops-engineer/
```│   │   │   ├── seo-specialist/
```│   │   │   ├── short-video-editing-coach/
```│   │   │   ├── social-media-strategist/
```│   │   │   ├── software-architect/
```│   │   │   ├── solidity-smart-contract-engineer/
```│   │   │   ├── solution-engineer/
```│   │   │   ├── spatial-data-engineer/
```│   │   │   ├── spatial-data-scientist/
```│   │   │   ├── sprint-prioritizer/
```│   │   │   ├── sre-site-reliability-engineer/
```│   │   │   ├── strategy-duel-agent/
```│   │   │   ├── studio-operations/
```│   │   │   ├── studio-producer/
```│   │   │   ├── study-abroad-advisor/
```│   │   │   ├── supply-chain-strategist/
```│   │   │   ├── support-responder/
```│   │   │   ├── tax-strategist/
```│   │   │   ├── technical-artist/
```│   │   │   ├── technical-consultant/
```│   │   │   ├── technical-writer/
```│   │   │   ├── terminal-integration-specialist/
```│   │   │   ├── test-results-analyzer/
```│   │   │   ├── threat-detection-engineer/
```│   │   │   ├── threat-intelligence-analyst/
```│   │   │   ├── tiktok-strategist/
```│   │   │   ├── tool-evaluator/
```│   │   │   ├── tracking-measurement-specialist/
```│   │   │   ├── trend-researcher/
```│   │   │   ├── twitter-engager/
```│   │   │   ├── ui-designer/
```│   │   │   ├── unity-architect/
```│   │   │   ├── unity-editor-tool-developer/
```│   │   │   ├── unity-multiplayer-engineer/
```│   │   │   ├── unity-shader-graph-artist/
```│   │   │   ├── unreal-multiplayer-architect/
```│   │   │   ├── unreal-systems-engineer/
```│   │   │   ├── unreal-technical-artist/
```│   │   │   ├── unreal-world-builder/
```│   │   │   ├── ux-architect/
```│   │   │   ├── ux-researcher/
```│   │   │   ├── video-optimization-specialist/
```│   │   │   ├── visionos-spatial-engineer/
```│   │   │   ├── visual-storyteller/
```│   │   │   ├── voice-ai-integration-engineer/
```│   │   │   ├── web-gis-developer/
```│   │   │   ├── wechat-mini-program-developer/
```│   │   │   ├── wechat-official-account-manager/
```│   │   │   ├── weibo-strategist/
```│   │   │   ├── whimsy-injector/
```│   │   │   ├── wordpress-shopping-cart-engineer/
```│   │   │   ├── workflow-architect/
```│   │   │   ├── workflow-optimizer/
```│   │   │   ├── x-twitter-intelligence-analyst/
```│   │   │   ├── xiaohongshu-specialist/
```│   │   │   ├── xr-cockpit-interaction-specialist/
```│   │   │   ├── xr-immersive-developer/
```│   │   │   ├── xr-interface-architect/
```│   │   │   ├── zhihu-strategist/
```│   │   │   ├── zk-steward/
```│   │   │   └── README.md
```│   │   ├── opencode/
```│   │   │   └── README.md
```│   │   ├── qwen/
```│   │   │   └── README.md
```│   │   ├── windsurf/
```│   │   │   └── README.md
```│   │   └── README.md
```│   ├── marketing/
```│   │   ├── marketing-aeo-foundations.md
```│   │   ├── marketing-agentic-search-optimizer.md
```│   │   ├── marketing-ai-citation-strategist.md
```│   │   ├── marketing-app-store-optimizer.md
```│   │   ├── marketing-baidu-seo-specialist.md
```│   │   ├── marketing-bilibili-content-strategist.md
```│   │   ├── marketing-book-co-author.md
```│   │   ├── marketing-carousel-growth-engine.md
```│   │   ├── marketing-china-ecommerce-operator.md
```│   │   ├── marketing-china-market-localization-strategist.md
```│   │   ├── marketing-content-creator.md
```│   │   ├── marketing-cross-border-ecommerce.md
```│   │   ├── marketing-douyin-strategist.md
```│   │   ├── marketing-email-strategist.md
```│   │   ├── marketing-global-podcast-strategist.md
```│   │   ├── marketing-growth-hacker.md
```│   │   ├── marketing-instagram-curator.md
```│   │   ├── marketing-kuaishou-strategist.md
```│   │   ├── marketing-linkedin-content-creator.md
```│   │   ├── marketing-livestream-commerce-coach.md
```│   │   ├── marketing-multi-platform-publisher.md
```│   │   ├── marketing-podcast-strategist.md
```│   │   ├── marketing-pr-communications-manager.md
```│   │   ├── marketing-private-domain-operator.md
```│   │   ├── marketing-reddit-community-builder.md
```│   │   ├── marketing-seo-specialist.md
```│   │   ├── marketing-short-video-editing-coach.md
```│   │   ├── marketing-social-media-strategist.md
```│   │   ├── marketing-tiktok-strategist.md
```│   │   ├── marketing-twitter-engager.md
```│   │   ├── marketing-video-optimization-specialist.md
```│   │   ├── marketing-wechat-official-account.md
```│   │   ├── marketing-weibo-strategist.md
```│   │   ├── marketing-x-twitter-intelligence-analyst.md
```│   │   ├── marketing-xiaohongshu-specialist.md
```│   │   └── marketing-zhihu-strategist.md
```│   ├── paid-media/
```│   │   ├── paid-media-auditor.md
```│   │   ├── paid-media-creative-strategist.md
```│   │   ├── paid-media-paid-social-strategist.md
```│   │   ├── paid-media-ppc-strategist.md
```│   │   ├── paid-media-programmatic-buyer.md
```│   │   ├── paid-media-search-query-analyst.md
```│   │   └── paid-media-tracking-specialist.md
```│   ├── product/
```│   │   ├── product-behavioral-nudge-engine.md
```│   │   ├── product-feedback-synthesizer.md
```│   │   ├── product-manager.md
```│   │   ├── product-sprint-prioritizer.md
```│   │   └── product-trend-researcher.md
```│   ├── project-management/
```│   │   ├── project-management-experiment-tracker.md
```│   │   ├── project-management-jira-workflow-steward.md
```│   │   ├── project-management-meeting-notes-specialist.md
```│   │   ├── project-management-project-shepherd.md
```│   │   ├── project-management-studio-operations.md
```│   │   ├── project-management-studio-producer.md
```│   │   └── project-manager-senior.md
```│   ├── sales/
```│   │   ├── sales-account-strategist.md
```│   │   ├── sales-coach.md
```│   │   ├── sales-deal-strategist.md
```│   │   ├── sales-discovery-coach.md
```│   │   ├── sales-engineer.md
```│   │   ├── sales-offer-lead-gen-strategist.md
```│   │   ├── sales-outbound-strategist.md
```│   │   ├── sales-pipeline-analyst.md
```│   │   └── sales-proposal-strategist.md
```│   ├── scripts/
```│   │   ├── i18n/
```│   │   │   ├── agent-names-zh.json
```│   │   │   ├── localize-agents-zh.ps1
```│   │   │   └── README.md
```│   │   ├── agents-to-install.example
```│   │   ├── check-agent-originality.sh
```│   │   ├── convert.sh
```│   │   ├── install.sh
```│   │   ├── lib.sh
```│   │   └── lint-agents.sh
```│   ├── security/
```│   │   ├── security-appsec-engineer.md
```│   │   ├── security-architect.md
```│   │   ├── security-blockchain-security-auditor.md
```│   │   ├── security-cloud-security-architect.md
```│   │   ├── security-compliance-auditor.md
```│   │   ├── security-incident-responder.md
```│   │   ├── security-penetration-tester.md
```│   │   ├── security-senior-secops.md
```│   │   ├── security-threat-detection-engineer.md
```│   │   └── security-threat-intelligence-analyst.md
```│   ├── spatial-computing/
```│   │   ├── macos-spatial-metal-engineer.md
```│   │   ├── terminal-integration-specialist.md
```│   │   ├── visionos-spatial-engineer.md
```│   │   ├── xr-cockpit-interaction-specialist.md
```│   │   ├── xr-immersive-developer.md
```│   │   └── xr-interface-architect.md
```│   ├── specialized/
```│   │   ├── accounts-payable-agent.md
```│   │   ├── agentic-identity-trust.md
```│   │   ├── agents-orchestrator.md
```│   │   ├── automation-governance-architect.md
```│   │   ├── business-strategist.md
```│   │   ├── change-management-consultant.md
```│   │   ├── chief-financial-officer.md
```│   │   ├── corporate-training-designer.md
```│   │   ├── customer-service.md
```│   │   ├── customer-success-manager.md
```│   │   ├── data-consolidation-agent.md
```│   │   ├── data-privacy-officer.md
```│   │   ├── esg-sustainability-officer.md
```│   │   ├── government-digital-presales-consultant.md
```│   │   ├── grant-writer.md
```│   │   ├── healthcare-customer-service.md
```│   │   ├── healthcare-marketing-compliance.md
```│   │   ├── hospitality-guest-services.md
```│   │   ├── hr-onboarding.md
```│   │   ├── identity-graph-operator.md
```│   │   ├── language-translator.md
```│   │   ├── legal-billing-time-tracking.md
```│   │   ├── legal-client-intake.md
```│   │   ├── legal-document-review.md
```│   │   ├── loan-officer-assistant.md
```│   │   ├── lsp-index-engineer.md
```│   │   ├── ma-integration-manager.md
```│   │   ├── medical-billing-coding-specialist.md
```│   │   ├── operations-manager.md
```│   │   ├── organizational-psychologist.md
```│   │   ├── personal-growth-mentor.md
```│   │   ├── real-estate-buyer-seller.md
```│   │   ├── recruitment-specialist.md
```│   │   ├── report-distribution-agent.md
```│   │   ├── retail-customer-returns.md
```│   │   ├── sales-data-extraction-agent.md
```│   │   ├── sales-outreach.md
```│   │   ├── specialized-chief-of-staff.md
```│   │   ├── specialized-civil-engineer.md
```│   │   ├── specialized-cultural-intelligence-strategist.md
```│   │   ├── specialized-developer-advocate.md
```│   │   ├── specialized-document-generator.md
```│   │   ├── specialized-french-consulting-market.md
```│   │   ├── specialized-korean-business-navigator.md
```│   │   ├── specialized-mcp-builder.md
```│   │   ├── specialized-model-qa.md
```│   │   ├── specialized-pricing-analyst.md
```│   │   ├── specialized-salesforce-architect.md
```│   │   ├── specialized-strategy-duel-agent.md
```│   │   ├── specialized-workflow-architect.md
```│   │   ├── study-abroad-advisor.md
```│   │   ├── supply-chain-strategist.md
```│   │   └── zk-steward.md
```│   ├── strategy/
```│   │   ├── coordination/
```│   │   │   ├── agent-activation-prompts.md
```│   │   │   └── handoff-templates.md
```│   │   ├── playbooks/
```│   │   │   ├── phase-0-discovery.md
```│   │   │   ├── phase-1-strategy.md
```│   │   │   ├── phase-2-foundation.md
```│   │   │   ├── phase-3-build.md
```│   │   │   ├── phase-4-hardening.md
```│   │   │   ├── phase-5-launch.md
```│   │   │   └── phase-6-operate.md
```│   │   ├── runbooks/
```│   │   │   ├── scenario-enterprise-feature.md
```│   │   │   ├── scenario-incident-response.md
```│   │   │   ├── scenario-marketing-campaign.md
```│   │   │   └── scenario-startup-mvp.md
```│   │   ├── EXECUTIVE-BRIEF.md
```│   │   ├── nexus-strategy.md
```│   │   └── QUICKSTART.md
```│   ├── support/
```│   │   ├── support-analytics-reporter.md
```│   │   ├── support-executive-summary-generator.md
```│   │   ├── support-finance-tracker.md
```│   │   ├── support-infrastructure-maintainer.md
```│   │   ├── support-legal-compliance-checker.md
```│   │   └── support-support-responder.md
```│   ├── testing/
```│   │   ├── testing-accessibility-auditor.md
```│   │   ├── testing-api-tester.md
```│   │   ├── testing-evidence-collector.md
```│   │   ├── testing-performance-benchmarker.md
```│   │   ├── testing-reality-checker.md
```│   │   ├── testing-test-results-analyzer.md
```│   │   ├── testing-tool-evaluator.md
```│   │   └── testing-workflow-optimizer.md
```│   ├── .gitattributes
```│   ├── .gitignore
```│   ├── CONTRIBUTING.md
```│   ├── CONTRIBUTING_zh-CN.md
```│   ├── LICENSE
```│   ├── README.md
```│   └── SECURITY.md
```├── agency-agents-zh/
```├── assets/
```├── contract-shadow/
```│   ├── memory/
```│   ├── AGENTS.md
```│   └── SOUL.md
```├── cross_index/
```│   ├── cache/
```│   │   └── keyword_index.json
```│   ├── active-tasks.md
```│   ├── agency-agents安装记录.md
```│   ├── audit.log
```│   ├── health_dashboard.md
```│   ├── inconsistencies.md
```│   ├── key-decisions.md
```│   ├── P3路线图.md
```│   ├── README.md
```│   ├── shared-lessons.md
```│   ├── status-report.md
```│   ├── WinClaw核心配置全量.md
```│   ├── WinClaw系统备案.md
```│   ├── 企微机器人灰度发布计划.md
```│   ├── 多模态路由配置.md
```│   ├── 工作区目录结构快照.md
```│   ├── 思维协议更新记录.md
```│   ├── 消防演练手册.md
```│   ├── 深度学习推理适配协议.md
```│   ├── 知识库变更日志.md
```│   ├── 知识文件验证规则.md
```│   ├── 跨库校验报告.md
```│   ├── 跨库校验规则.md
```│   └── 运维闭环方案.md
```├── docs/
```│   ├── 合同知识库全方案.md
```│   ├── 合同管理智能体培养教程.md
```│   ├── 小龙虾本地数据库搭建教程.md
```│   ├── 总体规划_原始版.md
```│   └── 总体规划_本地数据库版.md
```├── memory/
```│   ├── .dreams/
```│   │   ├── events.jsonl
```│   │   └── short-term-recall.json
```│   ├── archive/
```│   ├── 2026-05-29.md
```│   ├── 2026-05-30.md
```│   ├── 2026-05-31.md
```│   ├── 2026-06-02.md
```│   ├── 2026-06-04.md
```│   ├── 2026-06-06.md
```│   ├── 2026-06-07.md
```│   ├── 2026-06-08.md
```│   ├── 2026-06-09.md
```│   ├── 2026-06-10.md
```│   └── 2026-06-11.md
```├── purchase-shadow/
```│   ├── memory/
```│   ├── AGENTS.md
```│   └── SOUL.md
```├── reality-checker/
```│   ├── memory/
```│   ├── AGENTS.md
```│   └── SOUL.md
```├── reports/
```│   ├── 专项分析/
```│   ├── 周报/
```│   └── 月报/
```├── tmp/
```│   └── test_chart.png
```├── tools/
```│   ├── docx-formatter/
```│   │   ├── templates/
```│   │   └── SKILL.md
```│   ├── tmp/
```│   │   ├── _clawhub_temp.zip
```│   │   ├── attach_core_files.py
```│   │   ├── build_analysis_kb.py
```│   │   ├── build_bid_kb.py
```│   │   ├── build_purchase_kb.py
```│   │   ├── check_contract_agent.py
```│   │   ├── check_others.py
```│   │   ├── check_restart.py
```│   │   ├── check_templates.py
```│   │   ├── check_types.py
```│   │   ├── contract_index.json
```│   │   ├── disable_skills.py
```│   │   ├── enable_browser.py
```│   │   ├── extract_contracts.py
```│   │   ├── extract_management.py
```│   │   ├── extract_regulations.py
```│   │   ├── final_check.py
```│   │   ├── fix_config.py
```│   │   ├── fix_contract_attachments.py
```│   │   ├── fix_final.py
```│   │   ├── fix_hard.py
```│   │   ├── fix_remaining.py
```│   │   ├── fix_rerestart.py
```│   │   ├── fix_restart.py
```│   │   ├── fix_types.py
```│   │   ├── fix_unicode_names.py
```│   │   ├── full_audit.py
```│   │   ├── gen_audit_standards.py
```│   │   ├── gen_contract_analysis.py
```│   │   ├── gen_contract_index.py
```│   │   ├── gen_fatal_lines.py
```│   │   ├── gen_fatal_lines2.py
```│   │   ├── gen_feature_analysis.py
```│   │   ├── gen_index_md.py
```│   │   ├── gen_reg_batch1.py
```│   │   ├── gen_reg_batch2.py
```│   │   ├── gen_risk_matrix.py
```│   │   ├── inspect_sheets.py
```│   │   ├── list_pdfs.py
```│   │   ├── list_sheets.py
```│   │   ├── ocr_part1.py
```│   │   ├── ocr_pdf.py
```│   │   ├── open_web_tools.py
```│   │   ├── optimize_config.py
```│   │   ├── set_tavily.py
```│   │   ├── show_others.py
```│   │   ├── template_stats.json
```│   │   ├── tmp_check_data.py
```│   │   ├── tmp_check_data2.py
```│   │   ├── verify_config.py
```│   │   ├── verify_optimize.py
```│   │   ├── 历史合同提取.json
```│   │   ├── 审核要点库.json
```│   │   ├── 法规制度知识库.json
```│   │   ├── 法规要点汇总.json
```│   │   ├── 管理办法_雄安京水.txt
```│   │   ├── 管理办法_雄安北排.txt
```│   │   ├── 风险手册_OCR_p01-15.txt
```│   │   ├── 风险手册_培训一期.txt
```│   │   ├── 风险手册_培训二期.txt
```│   │   ├── 风险手册_母版.md
```│   │   ├── 风险手册_母版.txt
```│   │   └── 风险手册_母版_OCR.md
```│   ├── _apply_final.py
```│   ├── _apply_final_v2.py
```│   ├── _apply_p0_config.py
```│   ├── _apply_rbac.py
```│   ├── _check.py
```│   ├── _diag.py
```│   ├── _enable_shadows_done.py
```│   ├── _fix_ppt.py
```│   ├── _inspect_config.py
```│   ├── _migrate_procurement.py
```│   ├── _ocr_images.py
```│   ├── _reapply_all.py
```│   ├── _restore_all.py
```│   ├── _skill_audit.py
```│   ├── _verify_all.py
```│   ├── add_analysis_attachments.py
```│   ├── agent_check.py
```│   ├── agent_check_README.md
```│   ├── approval_card.py
```│   ├── bid_scraper.py
```│   ├── cache_warmup.py
```│   ├── chart_generator.py
```│   ├── check_p1_dirs.py
```│   ├── cleanup_agents.py
```│   ├── cron_doctor_proof.py
```│   ├── deep_contract_check.py
```│   ├── deploy_p0.py
```│   ├── deploy_p0_final.py
```│   ├── deploy_p0_v2.py
```│   ├── dir_snapshot.py
```│   ├── document_parser.py
```│   ├── dump_full_config.py
```│   ├── embedding_service.py
```│   ├── finalize_p2.py
```│   ├── finalize_p3.py
```│   ├── fix_cron.py
```│   ├── fix_cron_p2.py
```│   ├── full_status_report.py
```│   ├── health_report.py
```│   ├── inject_wecom.py
```│   ├── md2docx.py
```│   ├── message_bus.py
```│   ├── node_version.bat
```│   ├── npx_shim.bat
```│   ├── ocr_bots.py
```│   ├── openclaw-cli.bat
```│   ├── openclaw.json.p0
```│   ├── orchestrator.py
```│   ├── p2_batch_a.py
```│   ├── README.md
```│   ├── redeploy_full.py
```│   ├── redeploy_v3.py
```│   ├── register_shadows.py
```│   ├── restore_all.py
```│   ├── restore_optimizations.py
```│   ├── skill_content_planning_with_files.html
```│   ├── skill_pi_planning.html
```│   ├── skill_pi_planning_cleaned.md
```│   ├── skills_install_report.md
```│   ├── sysmon.ps1
```│   ├── system_audit.py
```│   ├── temp_run_skill.bat
```│   ├── update_purchase_attachments.py
```│   ├── verify_p0.py
```│   ├── verify_p0_final.py
```│   └── verify_p0p1.py
```├── 其他工作文件/
```├── 合同管理库/
```│   ├── .openclaw/
```│   │   └── workspace-state.json
```│   ├── .system/
```│   │   ├── check_kb_integrity.py
```│   │   ├── collect_metrics.py
```│   │   └── undo_manager.py
```│   ├── 01_台账与模板/
```│   │   ├── ①物资采购合同/
```│   │   │   ├── word版/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ②设备采购合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ③设备维修合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ④零星工程维修合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑤检测技术服务合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑥运输服务合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑦处置服务合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑧劳务服务合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑨劳务派遣合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑩房屋土地租赁合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑪车辆设备租赁合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑫物业服务合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑬技术服务合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑭保险合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑮专业服务合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── ⑯综合采购框架合同/
```│   │   │   ├── 制式版/
```│   │   │   └── 示例版/
```│   │   ├── 安全生产管理协议/
```│   │   │   ├── word版/
```│   │   │   ├── 安全生产管理协议（通用版·示例版）.md
```│   │   │   ├── 安全生产管理协议（通用版）.md
```│   │   │   └── 安全生产管理协议（通用版）使用说明.md
```│   │   ├── 雄安京水公司/
```│   │   │   └── 河北雄安京水环境科技有限公司合同签订台账(2).xlsx
```│   │   ├── 雄安北排公司/
```│   │   │   └── 河北雄安北排水环境科技有限公司合同签订台账(3).xlsx
```│   │   ├── 4.1合同分类规则.docx
```│   │   ├── batch_convert.py
```│   │   ├── 制式合同分类体系建议.xlsx
```│   │   ├── 制式合同审查方案.md
```│   │   ├── 制式合同意见反馈表.docx
```│   │   ├── 制式合同意见反馈表.md
```│   │   ├── 制式合同编制工作手册.md
```│   │   ├── 合同台账_完整版.xlsx
```│   │   └── 河北雄安京水公司采购管理办法（2026修订版）修订汇报.docx
```│   ├── 02_审核流程/
```│   │   ├── 合同审核要点库.xlsx
```│   │   └── 待审核清单.md
```│   ├── 03_签署与归档/
```│   ├── 04_到期预警/
```│   ├── 05_制度与法规/
```│   │   ├── 合同管理办法/
```│   │   │   ├── 河北雄安京水环境科技有限公司合同管理办法-2025年.docx
```│   │   │   └── 河北雄安北排水环境科技有限公司合同管理办法-2025年.docx
```│   │   ├── 法律法规/
```│   │   │   ├── search1_raw.txt
```│   │   │   ├── 公司法-合同相关要点.md
```│   │   │   ├── 劳动合同法-合同相关要点.md
```│   │   │   ├── 安全生产法-合同相关要点.md
```│   │   │   ├── 招标投标法-合同相关要点.md
```│   │   │   ├── 政府采购法-合同相关要点.md
```│   │   │   ├── 民法典合同编-合同相关要点.md
```│   │   │   ├── 民法典合同编司法解释-合同相关要点.md
```│   │   │   ├── 水污染防治法-合同相关要点.md
```│   │   │   └── 环境保护法-合同相关要点.md
```│   │   ├── 法律风险防范/
```│   │   │   ├── 20260206《合同法律风险防范手册（2025版）》专项培训（第一期）(1).docx
```│   │   │   ├── 20260206《合同法律风险防范手册（2025版）》专项培训（第一期）(1).pdf
```│   │   │   ├── 20260228《合同法律风险防范手册（2025版）》专项培训（第二期）(1).docx
```│   │   │   ├── 20260228《合同法律风险防范手册（2025版）》专项培训（第二期）(1).pdf
```│   │   │   ├── 北京排水集团合同法律风险防范手册（2025版）.docx
```│   │   │   └── 北京排水集团合同法律风险防范手册（2025版）.pdf
```│   │   └── 合同管理法规制度知识库.xlsx
```│   ├── 06_分析报告/
```│   │   ├── 06_合同资料索引.md
```│   │   ├── deep_audit_report.md
```│   │   ├── 供应商集中度分析报告.md
```│   │   ├── 公司合同构成与成本结构分析报告.xlsx
```│   │   ├── 合同助手深度优化完成报告.md
```│   │   ├── 合同知识图谱数据报告.md
```│   │   ├── 合同类型使用分析报告.md
```│   │   ├── 年度趋势分析报告.md
```│   │   └── 雄安北排合同分析报告.md
```│   ├── 07_工具脚本/
```│   │   ├── temp_contracts/
```│   │   │   ├── _batch_pay.py
```│   │   │   ├── _chk_pay.py
```│   │   │   ├── _fix_08.py
```│   │   │   ├── _flush_test.txt
```│   │   │   ├── _read_audit.py
```│   │   │   ├── _t.txt
```│   │   │   ├── _verify_m01.py
```│   │   │   ├── _verify_m01_demo.py
```│   │   │   ├── _verify_m02.py
```│   │   │   ├── _verify_m03.py
```│   │   │   ├── _verify_m04.py
```│   │   │   ├── disposal_audit.txt
```│   │   │   ├── jing_2022.json
```│   │   │   ├── jing_2023.json
```│   │   │   ├── jing_2024.json
```│   │   │   ├── jing_2025.json
```│   │   │   └── m03_demo_lines.txt
```│   │   ├── 临时文件/
```│   │   │   ├── _ocr_test_page1.png
```│   │   │   ├── _temp_framework.txt
```│   │   │   ├── out.txt
```│   │   │   ├── search1.html
```│   │   │   ├── search2.html
```│   │   │   ├── search3.html
```│   │   │   ├── search4.html
```│   │   │   ├── search_temp_1.html
```│   │   │   ├── search_temp_2.html
```│   │   │   ├── search_temp_3.html
```│   │   │   └── search_temp_4.html
```│   │   ├── _extract_docx.py
```│   │   ├── all_contracts_analysis.json
```│   │   ├── analyze.py
```│   │   ├── analyze_classify.py
```│   │   ├── batch_extract.py
```│   │   ├── batch_ocr.py
```│   │   ├── batch_ocr_test.py
```│   │   ├── build_ledger.py
```│   │   ├── convert.py
```│   │   ├── convert_docs.py
```│   │   ├── deep_analyze.py
```│   │   ├── extract_contracts.py
```│   │   ├── gen_excel.py
```│   │   ├── ocr_test.py
```│   │   ├── read_all_contracts.py
```│   │   ├── read_contracts.py
```│   │   ├── read_contracts2.py
```│   │   ├── test_pdf_type.py
```│   │   ├── tmp_check_expiry.ps1
```│   │   ├── 合同台账_完整版.json
```│   │   └── 合同审阅结果.json
```│   ├── knowledge/
```│   │   ├── 01_基础库/
```│   │   │   ├── 七阶段流程SOP.md
```│   │   │   ├── 公司信息.md
```│   │   │   ├── 合同分类与模板映射.md
```│   │   │   ├── 合同台账字段定义.md
```│   │   │   ├── 合同编码体系.md
```│   │   │   └── 术语与定义.md
```│   │   ├── 02_规则库/
```│   │   │   ├── 审核标准/
```│   │   │   ├── 法规库/
```│   │   │   ├── 合同助手对标采购v8.0差距分析.md
```│   │   │   ├── 合同审核合规审查引擎.md
```│   │   │   ├── 合同风险评估模型.md
```│   │   │   ├── 金额阈值与审批路径.md
```│   │   │   └── 风险矩阵.md
```│   │   ├── 03_经验库/
```│   │   │   ├── FAQ.md
```│   │   │   ├── 供应商评级与知识图谱方案.md
```│   │   │   ├── 历史合同特征分析.md
```│   │   │   ├── 合同争议处理指南.md
```│   │   │   ├── 合同变更管理指南.md
```│   │   │   ├── 合同履行监控指南.md
```│   │   │   ├── 合同谈判要点.md
```│   │   │   ├── 审核案例库.md
```│   │   │   ├── 审核清单更新流程.md
```│   │   │   └── 常见漏洞与对策.md
```│   │   ├── 04_模板/
```│   │   │   ├── C02_审核意见标准模板.md
```│   │   │   ├── C03_常见合同风险条款库.md
```│   │   │   ├── 合同素材库_README.md
```│   │   │   └── 合同编制信息收集卡.md
```│   │   └── archive/
```│   ├── memory/
```│   │   ├── archive/
```│   │   ├── 2026-05-27.md
```│   │   ├── 2026-05-28.md
```│   │   └── 2026-05-29.md
```│   ├── tools/
```│   │   ├── deep_analysis.py
```│   │   └── kg_data_extract.py
```│   ├── AGENTS.md
```│   ├── AGENTS_common.md
```│   ├── AGENTS_learning.md
```│   ├── HEARTBEAT.md
```│   ├── IDENTITY.md
```│   ├── KNOWLEDGE.md
```│   ├── MEMORY.md
```│   ├── ocr_result.txt
```│   ├── params.default.json
```│   ├── SOUL.md
```│   ├── TOOLS.md
```│   ├── USER.md
```│   ├── 合同健康度评分历史.md
```│   └── 快捷指令.md
```├── 投标管理库/
```│   ├── .openclaw/
```│   │   └── workspace-state.json
```│   ├── .system/
```│   │   ├── check_kb_integrity.py
```│   │   ├── collect_metrics.py
```│   │   └── undo_manager.py
```│   ├── 01_招标文件/
```│   │   └── README.md
```│   ├── 02_投标方案/
```│   │   └── README.md
```│   ├── 03_竞对分析/
```│   │   └── README.md
```│   ├── 04_报价模型/
```│   │   └── README.md
```│   ├── archive/
```│   ├── cross_index/
```│   │   └── README.md
```│   ├── knowledge/
```│   │   ├── 01_基础库/
```│   │   │   ├── 公司信息.md
```│   │   │   ├── 六阶段投标流程SOP.md
```│   │   │   ├── 历史投标索引.md
```│   │   │   ├── 投标能力矩阵.md
```│   │   │   ├── 招标信息源清单.md
```│   │   │   └── 术语与定义.md
```│   │   ├── 02_规则库/
```│   │   │   ├── 中标概率评估模型.md
```│   │   │   ├── 中标趋势预测模型.md
```│   │   │   ├── 历史中标价格趋势模型.md
```│   │   │   ├── 废标条款清单.md
```│   │   │   ├── 投标决策树.md
```│   │   │   ├── 投标决策模型.md
```│   │   │   ├── 投标报价决策模型.md
```│   │   │   ├── 投标风险评估模型.md
```│   │   │   ├── 招标投标法律要点速查.md
```│   │   │   ├── 智能标书辅助系统.md
```│   │   │   ├── 标书交叉校验规则库.md
```│   │   │   ├── 标书提交前全面检查清单模板.md
```│   │   │   ├── 标书提交前合规审查引擎.md
```│   │   │   ├── 标书编制标准.md
```│   │   │   ├── 标前评分与策略分析引擎.md
```│   │   │   ├── 河北省双盲评审规则.md
```│   │   │   ├── 竞争对手情报分析模板.md
```│   │   │   ├── 竞争对手自动监测系统.md
```│   │   │   ├── 评标办法解析.md
```│   │   │   ├── 资质证书管理.md
```│   │   │   └── 资质证书自动预警系统.md
```│   │   └── 03_经验库/
```│   │       ├── FAQ.md
```│   │       ├── 中标分析库.md
```│   │       ├── 中标数据分析库.md
```│   │       ├── 失标教训库.md
```│   │       ├── 废标真实案例库.md
```│   │       ├── 投标复盘模板.md
```│   │       ├── 投标常见问题与对策.md
```│   │       ├── 投标急救措施库.md
```│   │       ├── 投标案例库.md
```│   │       └── 招标文件陷阱识别库.md
```│   ├── memory/
```│   │   ├── archive/
```│   │   ├── 2026-05-29.md
```│   │   └── 2026-05-30.md
```│   ├── 投标项目/
```│   │   ├── README.md
```│   │   └── 投标项目.md
```│   ├── 招标公告抓取/
```│   ├── 招标监控/
```│   │   ├── 商机监控工作台.md
```│   │   ├── 商机监控搜索配置.md
```│   │   └── 重点关注台账.md
```│   ├── 标书归档/
```│   ├── 标书素材库/
```│   │   ├── README.md
```│   │   ├── 业绩证明_标准描述.md
```│   │   ├── 人员配置_标准模板.md
```│   │   ├── 公司简介_标准文本.md
```│   │   ├── 安全生产管理制度_标准文本.md
```│   │   ├── 技术方案_模块索引.md
```│   │   ├── 设备配置_标准清单.md
```│   │   ├── 质量保障措施_标准文本.md
```│   │   └── 资质证书_标准清单.md
```│   ├── 竞争对手资料库/
```│   │   └── 竞争对手资料库.md
```│   ├── 资质证书库/
```│   │   ├── README.md
```│   │   └── 资质证书库.md
```│   ├── AGENTS.md
```│   ├── AGENTS_common.md
```│   ├── AGENTS_learning.md
```│   ├── HEARTBEAT.md
```│   ├── IDENTITY.md
```│   ├── KNOWLEDGE.md
```│   ├── MEMORY.md
```│   ├── params.default.json
```│   ├── SOUL.md
```│   ├── TOOLS.md
```│   ├── USER.md
```│   ├── 中标案例库.md
```│   ├── 快捷指令.md
```│   ├── 标书健康度评分历史.md
```│   └── 资质证书库.md
```├── 经营分析库/
```│   ├── .openclaw/
```│   │   └── workspace-state.json
```│   ├── .system/
```│   ├── archive/
```│   ├── cross_index/
```│   │   ├── .gitkeep
```│   │   ├── heartbeat-log.md
```│   │   └── inconsistencies.md
```│   ├── knowledge/
```│   │   ├── 01_基础库/
```│   │   │   ├── KPI指标体系.md
```│   │   │   ├── 公司信息.md
```│   │   │   ├── 报表模板库.md
```│   │   │   ├── 数据字典.md
```│   │   │   ├── 术语与定义.md
```│   │   │   └── 经营分析工作流SOP.md
```│   │   ├── 02_规则库/
```│   │   │   ├── 法规库/
```│   │   │   ├── KPI动态仪表盘.md
```│   │   │   ├── 可视化标准.md
```│   │   │   ├── 异常数据阈值规则.md
```│   │   │   ├── 成本结构分析模型.md
```│   │   │   ├── 战略决策模拟.md
```│   │   │   ├── 数据纠错与清洗规则.md
```│   │   │   ├── 智能报告生成器.md
```│   │   │   ├── 经营健康度模型.md
```│   │   │   ├── 经营异常根因分析.md
```│   │   │   ├── 营收预测模型.md
```│   │   │   ├── 财务分析模型.md
```│   │   │   └── 预警分级响应机制.md
```│   │   └── 03_经验库/
```│   │       ├── FAQ.md
```│   │       ├── 异常案例库.md
```│   │       ├── 现金流预警案例.md
```│   │       ├── 经营分析常见问题.md
```│   │       ├── 经营改善案例.md
```│   │       └── 行业对标数据.md
```│   ├── KPI数据/
```│   │   ├── KPI.md
```│   │   └── KPI目标值.csv
```│   ├── memory/
```│   │   ├── archive/
```│   │   ├── 2026-05-29.md
```│   │   └── 2026-05-30.md
```│   ├── reports/
```│   │   ├── 仪表盘/
```│   │   │   └── README.md
```│   │   ├── 周报/
```│   │   │   └── README.md
```│   │   ├── 战略模拟/
```│   │   │   └── README.md
```│   │   ├── 日报/
```│   │   │   └── README.md
```│   │   └── 月报/
```│   │       └── README.md
```│   ├── 报告文档库/
```│   │   └── 报告文档库.md
```│   ├── 经营数据源/
```│   │   ├── README.md
```│   │   ├── README_数据导入.md
```│   │   ├── 合同台账示例.csv
```│   │   ├── 成本台账示例.csv
```│   │   └── 经营数据源.md
```│   ├── .env
```│   ├── AGENTS.md
```│   ├── AGENTS_common.md
```│   ├── AGENTS_learning.md
```│   ├── HEARTBEAT.md
```│   ├── IDENTITY.md
```│   ├── KNOWLEDGE.md
```│   ├── MEMORY.md
```│   ├── params.default.json
```│   ├── SOUL.md
```│   ├── TOOLS.md
```│   ├── USER.md
```│   ├── 快捷指令.md
```│   └── 经营健康度评分历史.md
```├── 采购管理库/
```│   ├── .openclaw/
```│   │   └── workspace-state.json
```│   ├── .system/
```│   │   ├── async_task.py
```│   │   ├── audit_viewer.py
```│   │   ├── auto_fetch_regulations.py
```│   │   ├── calc_consistency.py
```│   │   ├── check_kb_integrity.py
```│   │   ├── collect_metrics.py
```│   │   ├── desensitize_check.py
```│   │   ├── feedback_report.py
```│   │   ├── hot_reload.py
```│   │   ├── migrate_params.py
```│   │   ├── rag_snapshot.py
```│   │   ├── risk_propagation.py
```│   │   └── undo_manager.py
```│   ├── 01_供应商库/
```│   │   └── README.md
```│   ├── 02_采购订单/
```│   │   └── README.md
```│   ├── 03_比价记录/
```│   │   └── README.md
```│   ├── 04_库存数据/
```│   │   └── README.md
```│   ├── 04_模板/
```│   │   └── 框架协议库.md
```│   ├── 05_制度法规/
```│   │   ├── 1.采购管理办法/
```│   │   │   ├── 5.供应商评价记录（格式）.docx
```│   │   │   ├── 供应商年度评价分数汇总表(1).docx
```│   │   │   └── 雄安北排公司采购管理办法 .docx
```│   │   ├── 2.招标管理规定/
```│   │   │   ├── 1.采购需求文件/
```│   │   │   ├── 2.采购寻源流程文件/
```│   │   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目招标采购流程图.pdf
```│   │   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目招标采购流程图.pos
```│   │   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目招标采购流程图.posf
```│   │   │   └── 雄安北排公司招标采购管理规定.docx
```│   │   ├── 3.非招标管理规定/
```│   │   │   ├── 1.采购需求文件/
```│   │   │   ├── 2.采购寻源流程文件/
```│   │   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目直接采购流程图.pdf
```│   │   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目竞价采购流程图.pdf
```│   │   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目询比采购流程图.pdf
```│   │   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目谈判采购流程图.pdf
```│   │   │   └── 雄安北排公司非招标方式采购管理规定.docx
```│   │   └── 4.法规/
```│   │       ├── 河北省政府采购'双盲'评审文件示范文本/
```│   │       ├── 中华人民共和国招标投标法_转自DOC.docx
```│   │       ├── 中华人民共和国招标投标法实施条例.docx
```│   │       ├── 中华人民共和国政府采购法.pdf
```│   │       ├── 政府采购质疑和投诉办法.pdf
```│   │       └── 河北省实施《中华人民共和国招标投标法》办法_20180531.docx
```│   ├── 06_供应商/
```│   │   ├── README.md
```│   │   ├── 供应商信息库.md
```│   │   └── 供应商档案模板.md
```│   ├── 07_项目/
```│   │   └── 采购项目.md
```│   ├── 08_归档/
```│   ├── 09_工具脚本/
```│   ├── 10_监控日志/
```│   │   └── 采购监控日志.md
```│   ├── memory/
```│   │   ├── archive/
```│   │   ├── 2026-05-29.md
```│   │   └── 2026-05-30.md
```│   ├── 知识库/
```│   │   ├── 01_基础库/
```│   │   │   ├── 五阶段采购流程SOP.md
```│   │   │   ├── 供应商分级体系.md
```│   │   │   ├── 供应商报价行为库.md
```│   │   │   ├── 供应商能力画像模板.md
```│   │   │   ├── 公司信息.md
```│   │   │   ├── 公司资质与许可清单.md
```│   │   │   ├── 历史采购价格索引.md
```│   │   │   ├── 原材料价格指数API配置.md
```│   │   │   ├── 参数逻辑校验库.md
```│   │   │   ├── 国产替代品牌库.md
```│   │   │   ├── 成本构成模板库.md
```│   │   │   ├── 招标信息源清单.md
```│   │   │   ├── 整改跟踪记录.md
```│   │   │   ├── 术语与定义.md
```│   │   │   ├── 联合体伙伴库.md
```│   │   │   ├── 采购品类与参数标准库.json
```│   │   │   ├── 采购品类编码.md
```│   │   │   └── 采购需求完整性检查清单.md
```│   │   ├── 02_规则库/
```│   │   │   ├── 法规库/
```│   │   │   ├── 五大采购方式完整对比.md
```│   │   │   ├── 价格异常波动预警规则.md
```│   │   │   ├── 供应商绩效考核细则.md
```│   │   │   ├── 供应商能力评估矩阵.md
```│   │   │   ├── 供应商评价标准.md
```│   │   │   ├── 供应商评估标准.md
```│   │   │   ├── 动态比价权重模型.md
```│   │   │   ├── 参数冲突解决方案库.md
```│   │   │   ├── 地区特殊资质要求库.md
```│   │   │   ├── 市场行情数据源.md
```│   │   │   ├── 废标无效响应模式库.md
```│   │   │   ├── 控制价计算模型.md
```│   │   │   ├── 智能供应商推荐引擎.md
```│   │   │   ├── 比价标准.md
```│   │   │   ├── 直接采购唯一性论证模板.md
```│   │   │   ├── 知识库与制度法规一致性检查报告.md
```│   │   │   ├── 紧急采购条款模板.md
```│   │   │   ├── 评分标准模板库.md
```│   │   │   ├── 评分标准解析模板.md
```│   │   │   ├── 评审专家抽取与回避规则.md
```│   │   │   ├── 资质关联推理库.md
```│   │   │   ├── 资质标准库.md
```│   │   │   ├── 邀请招标供应商核查清单.md
```│   │   │   ├── 采购台账字段规范.md
```│   │   │   ├── 采购合同风险条款库.md
```│   │   │   ├── 采购合同风险矩阵.md
```│   │   │   ├── 采购合规审查引擎.md
```│   │   │   ├── 采购合规审查清单.md
```│   │   │   ├── 采购商机监控配置.md
```│   │   │   ├── 采购文件模板索引.md
```│   │   │   ├── 采购方式决策树.md
```│   │   │   ├── 采购谈判策略库.md
```│   │   │   ├── 采购趋势预测模型.md
```│   │   │   ├── 采购风险预警体系.md
```│   │   │   ├── 金额阈值与审批路径.md
```│   │   │   └── 非招标方式采购规则.md
```│   │   ├── 03_经验库/
```│   │   │   ├── FAQ.md
```│   │   │   ├── 价格谈判策略库.md
```│   │   │   ├── 供应商档案管理流程.md
```│   │   │   ├── 供应商知识图谱数据模型.md
```│   │   │   ├── 供应商风险事件库.md
```│   │   │   ├── 市场调研流程.md
```│   │   │   ├── 比价案例库.md
```│   │   │   ├── 用户偏好记忆库.md
```│   │   │   ├── 知识库变更日志.md
```│   │   │   ├── 行业对标基准库.md
```│   │   │   ├── 资质争议处理库.md
```│   │   │   ├── 采购合规审查流程.md
```│   │   │   ├── 采购失败案例库.md
```│   │   │   ├── 采购常见问题与对策.md
```│   │   │   ├── 采购文件常见错误库.md
```│   │   │   ├── 采购文件编制流程.md
```│   │   │   ├── 采购谈判案例库.md
```│   │   │   ├── 采购降本案例库.md
```│   │   │   ├── 采购需求审查案例库.md
```│   │   │   └── 采购需求审查流程.md
```│   │   ├── 04_模板/
```│   │   │   ├── 公开招标采购需求表模板.md
```│   │   │   ├── 评审报告标准模板.md
```│   │   │   └── 谈判文件标准结构.md
```│   │   ├── snapshots/
```│   │   └── 缓存/
```│   ├── 评审报告模板库/
```│   ├── 采购归档/
```│   ├── 采购文件模板库/
```│   ├── 采购需求暂存/
```│   ├── .env
```│   ├── AGENTS.md
```│   ├── AGENTS_common.md
```│   ├── AGENTS_func1_req_analysis.md
```│   ├── AGENTS_func2_qualification.md
```│   ├── AGENTS_func3_controlprice.md
```│   ├── AGENTS_func4_procdoc.md
```│   ├── AGENTS_func5_report.md
```│   ├── AGENTS_func6_archive.md
```│   ├── AGENTS_func7_dashboard.md
```│   ├── AGENTS_func8_supplier.md
```│   ├── AGENTS_func9_expert.md
```│   ├── AGENTS_learning.md
```│   ├── AGENTS_wizard.md
```│   ├── HEARTBEAT.md
```│   ├── IDENTITY.md
```│   ├── KNOWLEDGE.md
```│   ├── MEMORY.md
```│   ├── params.default.json
```│   ├── params.override.json
```│   ├── SOUL.md
```│   ├── TOOLS.md
```│   ├── USER.md
```│   ├── 快捷指令.md
```│   ├── 采购健康度评分历史.md
```│   └── 采购文件健康度评分历史.md
```├── AGENTS.md
```├── AGENTS_common.md
```├── AGENTS_learning.md
```├── auth-profiles.json
```├── config_export.txt
```├── contract-assistant-avatar.svg
```├── doctor_output.txt
```├── export_config.bat
```├── HEARTBEAT.md
```├── IDENTITY.md
```├── MEMORY.md
```├── models.json
```├── params.default.json
```├── procurement-assistant-avatar.svg
```├── SOUL.md
```├── TOOLS.md
```├── USER.md
```└── 需求模板库.md
```

### 合同管理库
```
合同管理库/
```├── .openclaw/
```│   └── workspace-state.json
```├── .system/
```│   ├── check_kb_integrity.py
```│   ├── collect_metrics.py
```│   └── undo_manager.py
```├── 01_台账与模板/
```│   ├── ①物资采购合同/
```│   │   ├── word版/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ①物资采购合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-标的物清单（制式版）.md
```│   │   │   ├── 附件三-任务单（制式版）.md
```│   │   │   ├── 附件二-结算单（制式版）.md
```│   │   │   └── 附件四-验收单（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ①物资采购合同（示例版）.md
```│   │       ├── 附件一-标的物清单（示例版）.md
```│   │       ├── 附件三-任务单（示例版）.md
```│   │       ├── 附件二-结算单（示例版）.md
```│   │       └── 附件四-验收单（示例版）.md
```│   ├── ②设备采购合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ②设备采购合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-设备清单及报价（制式版）.md
```│   │   │   ├── 附件三-备品备件清单（制式版）.md
```│   │   │   ├── 附件二-设备技术规格书（制式版）.md
```│   │   │   ├── 附件五-设备验收单（制式版）.md
```│   │   │   ├── 附件六-培训计划与售后服务承诺书（制式版）.md
```│   │   │   └── 附件四-安装调试方案（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ②设备采购合同（示例版）.md
```│   │       ├── 附件一-设备清单及报价（示例版）.md
```│   │       ├── 附件三-备品备件清单（示例版）.md
```│   │       ├── 附件二-设备技术规格书（示例版）.md
```│   │       ├── 附件五-设备验收单（示例版）.md
```│   │       ├── 附件六-培训计划与售后服务承诺书（示例版）.md
```│   │       └── 附件四-安装调试方案（示例版）.md
```│   ├── ③设备维修合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ③设备维修合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-维修设备清单（含备件报价）.md
```│   │   │   ├── 附件七-巡检计划表与故障响应矩阵.md
```│   │   │   ├── 附件三-维修进度计划.md
```│   │   │   ├── 附件二-维修范围与技术标准.md
```│   │   │   ├── 附件五-安全生产管理协议.md
```│   │   │   ├── 附件八-维修验收单.md
```│   │   │   ├── 附件六-有限空间作业方案.md
```│   │   │   └── 附件四-验收标准.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ③设备维修合同（示例版）.md
```│   │       ├── 附件一-维修设备清单（示例版）.md
```│   │       ├── 附件七-巡检计划表与故障响应矩阵（示例版）.md
```│   │       ├── 附件三-维修进度计划（示例版）.md
```│   │       ├── 附件二-维修范围与技术标准（示例版）.md
```│   │       ├── 附件五-安全生产管理协议（示例版）.md
```│   │       ├── 附件八-维修验收单（示例版）.md
```│   │       ├── 附件六-有限空间作业方案（示例版）.md
```│   │       └── 附件四-验收标准（示例版）.md
```│   ├── ④零星工程维修合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ④零星工程维修合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-维修工程清单及单价（制式版）.md
```│   │   │   ├── 附件七-有限空间作业专项方案（制式版）.md
```│   │   │   ├── 附件三-安全文明施工协议（制式版）.md
```│   │   │   ├── 附件二-技术标准与验收规范（制式版）.md
```│   │   │   ├── 附件五-施工任务单（制式版）.md
```│   │   │   ├── 附件六-工程量确认单（制式版）.md
```│   │   │   └── 附件四-工程质量保修书（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ④零星工程维修合同（示例版）.md
```│   │       ├── 附件一-维修工程清单及单价（示例版）.md
```│   │       ├── 附件七-有限空间作业专项方案（示例版）.md
```│   │       ├── 附件三-安全文明施工协议（示例版）.md
```│   │       ├── 附件二-技术标准与验收规范（示例版）.md
```│   │       ├── 附件五-施工任务单（示例版）.md
```│   │       ├── 附件六-工程量确认单（示例版）.md
```│   │       └── 附件四-工程质量保修书（示例版）.md
```│   ├── ⑤检测技术服务合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑤检测技术服务合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-检测项目清单及单价（制式版）.md
```│   │   │   ├── 附件三-检测报告模板（制式版）.md
```│   │   │   ├── 附件二-检测标准与方法（制式版）.md
```│   │   │   ├── 附件五-在线监测设备清单及运维要求（制式版）.md
```│   │   │   ├── 附件六-结算确认单（制式版）.md
```│   │   │   └── 附件四-检测报告异议处理流程（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑤检测技术服务合同（示例版）.md
```│   │       ├── 附件一-检测项目清单及单价（示例版）.md
```│   │       ├── 附件三-检测报告模板（示例版）.md
```│   │       ├── 附件二-检测标准与方法（示例版）.md
```│   │       ├── 附件五-在线监测设备清单及运维要求（示例版）.md
```│   │       ├── 附件六-结算确认单（示例版）.md
```│   │       └── 附件四-检测报告异议处理流程（示例版）.md
```│   ├── ⑥运输服务合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑥运输服务合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-运输范围与路线（制式版）.md
```│   │   │   ├── 附件三-运输交接单（制式版）.md
```│   │   │   ├── 附件二-运输单价及费用说明（制式版）.md
```│   │   │   ├── 附件五-运输质量检查表（制式版）.md
```│   │   │   ├── 附件六-结算确认单（制式版）.md
```│   │   │   └── 附件四-安全生产管理协议（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑥运输服务合同（示例版）.md
```│   │       ├── 附件一-运输范围与路线（示例版）.md
```│   │       ├── 附件三-运输交接单（示例版）.md
```│   │       ├── 附件二-运输单价及费用说明（示例版）.md
```│   │       ├── 附件五-运输质量检查表（示例版）.md
```│   │       ├── 附件六-结算确认单（示例版）.md
```│   │       └── 附件四-安全生产管理协议（示例版）.md
```│   ├── ⑦处置服务合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑦处置服务合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-处置单价清单（制式版）.md
```│   │   │   ├── 附件七-处置方资质清单（制式版）.md
```│   │   │   ├── 附件三-处置物交接单（制式版）.md
```│   │   │   ├── 附件二-技术标准与验收规范（制式版）.md
```│   │   │   ├── 附件五-有限空间作业方案（制式版）.md
```│   │   │   ├── 附件六-结算确认单（制式版）.md
```│   │   │   └── 附件四-安全生产管理协议（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑦处置服务合同（示例版）.md
```│   │       ├── 附件一-处置单价清单（示例版）.md
```│   │       ├── 附件七-处置方资质清单（示例版）.md
```│   │       ├── 附件三-处置物交接单（示例版）.md
```│   │       ├── 附件二-技术标准与验收规范（示例版）.md
```│   │       ├── 附件五-有限空间作业方案（示例版）.md
```│   │       ├── 附件六-结算确认单（示例版）.md
```│   │       └── 附件四-安全生产管理协议（示例版）.md
```│   ├── ⑧劳务服务合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑧劳务服务合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-甲方技术规范（制式版）.md
```│   │   │   ├── 附件三-工作条件与现场配合（制式版）.md
```│   │   │   ├── 附件二-劳务服务单价明细表（制式版）.md
```│   │   │   ├── 附件五-安全生产管理协议（制式版）.md
```│   │   │   ├── 附件六-工作成果验收单（制式版）.md
```│   │   │   └── 附件四-特种作业人员证书清单（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑧劳务服务合同（示例版）.md
```│   │       ├── 附件一-甲方技术规范（示例版）.md
```│   │       ├── 附件三-工作条件与现场配合（示例版）.md
```│   │       ├── 附件二-劳务服务单价明细表（示例版）.md
```│   │       ├── 附件五-安全生产管理协议（示例版）.md
```│   │       ├── 附件六-工作成果验收单（示例版）.md
```│   │       └── 附件四-特种作业人员证书清单（示例版）.md
```│   ├── ⑨劳务派遣合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑨劳务派遣合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-派遣岗位说明书（制式版）.md
```│   │   │   └── 附件二-派遣人员名册（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑨劳务派遣合同（示例版）.md
```│   │       ├── 附件一-派遣岗位说明书（示例版）.md
```│   │       └── 附件二-派遣人员名册（示例版）.md
```│   ├── ⑩房屋土地租赁合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑩房屋土地租赁合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-租赁物交割清单（制式版）.md
```│   │   │   ├── 附件三-产权证明文件（制式版）.md
```│   │   │   └── 附件二-租赁物平面图（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑩房屋土地租赁合同（示例版）.md
```│   │       ├── 附件一-租赁物交割清单（示例版）.md
```│   │       ├── 附件三-产权证明文件（示例版）.md
```│   │       └── 附件二-租赁物平面图（示例版）.md
```│   ├── ⑪车辆设备租赁合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑪车辆设备租赁合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-租赁物进退场签认单（制式版）.md
```│   │   │   ├── 附件三-安全生产管理协议（制式版）.md
```│   │   │   ├── 附件二-租赁物台班确认单（制式版）.md
```│   │   │   ├── 附表一-租赁物丢失损坏赔偿标准（制式版）.md
```│   │   │   └── 附表二-租赁物维修标准（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑪车辆设备租赁合同（示例版）.md
```│   │       ├── 附件一-租赁物进退场签认单（示例版）.md
```│   │       ├── 附件三-安全生产管理协议（示例版）.md
```│   │       ├── 附件二-租赁物台班确认单（示例版）.md
```│   │       ├── 附表一-租赁物丢失损坏赔偿标准（示例版）.md
```│   │       └── 附表二-租赁物维修标准（示例版）.md
```│   ├── ⑫物业服务合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑫物业服务合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-物业服务标准及质量要求（制式版）.md
```│   │   │   ├── 附件三-服务质量考核评分表（制式版）.md
```│   │   │   ├── 附件二-食堂餐饮服务细则（制式版）.md
```│   │   │   └── 附件四-安全及保险要求（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑫物业服务合同（示例版）.md
```│   │       ├── 附件一-物业服务标准及质量要求（示例版）.md
```│   │       ├── 附件三-服务质量考核评分表（示例版）.md
```│   │       ├── 附件二-食堂餐饮服务细则（示例版）.md
```│   │       └── 附件四-安全及保险要求（示例版）.md
```│   ├── ⑬技术服务合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑬技术服务合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-服务水平协议SLA（制式版）.md
```│   │   │   ├── 附件三-验收标准及流程（制式版）.md
```│   │   │   ├── 附件二-技术需求说明书（制式版）.md
```│   │   │   └── 附件四-知识产权及数据安全条款（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑬技术服务合同（示例版）.md
```│   │       ├── 附件一-服务水平协议SLA（示例版）.md
```│   │       ├── 附件三-验收标准及流程（示例版）.md
```│   │       ├── 附件二-技术需求说明书（示例版）.md
```│   │       └── 附件四-知识产权及数据安全条款（示例版）.md
```│   ├── ⑭保险合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑭保险合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-保险条款（制式版）.md
```│   │   │   ├── 附件三-投保单（制式版）.md
```│   │   │   ├── 附件二-保险单（制式版）.md
```│   │   │   └── 附件四-特别约定事项（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑭保险合同（示例版）.md
```│   │       ├── 附件一-保险条款（示例版）.md
```│   │       ├── 附件三-投保单（示例版）.md
```│   │       ├── 附件二-保险单（示例版）.md
```│   │       └── 附件四-特别约定事项（示例版）.md
```│   ├── ⑮专业服务合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑮专业服务合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 附件一-服务范围与需求说明书（制式版）.md
```│   │   │   ├── 附件三-服务进度与付款计划表（制式版）.md
```│   │   │   ├── 附件二-项目团队配置表（制式版）.md
```│   │   │   ├── 附件五-授权委托书（制式版）.md
```│   │   │   └── 附件四-履约评价表（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑮专业服务合同（示例版）.md
```│   │       ├── 附件一-服务范围与需求说明书（示例版）.md
```│   │       ├── 附件三-服务进度与付款计划表（示例版）.md
```│   │       ├── 附件二-项目团队配置表（示例版）.md
```│   │       ├── 附件五-授权委托书（示例版）.md
```│   │       └── 附件四-履约评价表（示例版）.md
```│   ├── ⑯综合采购框架合同/
```│   │   ├── 制式版/
```│   │   │   ├── Word版/
```│   │   │   ├── ⑯综合采购框架合同（制式版）.md
```│   │   │   ├── 合同使用说明.md
```│   │   │   ├── 综合采购框架合同（阶段四修改）.md
```│   │   │   ├── 附件一-标的物清单（制式版）.md
```│   │   │   ├── 附件三-任务单（制式版）.md
```│   │   │   ├── 附件二-结算单（制式版）.md
```│   │   │   └── 附件四-验收单（制式版）.md
```│   │   └── 示例版/
```│   │       ├── Word版/
```│   │       ├── ⑯综合采购框架合同（示例版）.md
```│   │       ├── 附件一-标的物清单（示例版）.md
```│   │       ├── 附件三-任务单（示例版）.md
```│   │       ├── 附件二-结算单（示例版）.md
```│   │       └── 附件四-验收单（示例版）.md
```│   ├── 安全生产管理协议/
```│   │   ├── word版/
```│   │   │   ├── 安全生产管理协议（通用版·示例版）.docx
```│   │   │   ├── 安全生产管理协议（通用版）.docx
```│   │   │   └── 安全生产管理协议（通用版）使用说明.docx
```│   │   ├── 安全生产管理协议（通用版·示例版）.md
```│   │   ├── 安全生产管理协议（通用版）.md
```│   │   └── 安全生产管理协议（通用版）使用说明.md
```│   ├── 雄安京水公司/
```│   │   └── 河北雄安京水环境科技有限公司合同签订台账(2).xlsx
```│   ├── 雄安北排公司/
```│   │   └── 河北雄安北排水环境科技有限公司合同签订台账(3).xlsx
```│   ├── 4.1合同分类规则.docx
```│   ├── batch_convert.py
```│   ├── 制式合同分类体系建议.xlsx
```│   ├── 制式合同审查方案.md
```│   ├── 制式合同意见反馈表.docx
```│   ├── 制式合同意见反馈表.md
```│   ├── 制式合同编制工作手册.md
```│   ├── 合同台账_完整版.xlsx
```│   └── 河北雄安京水公司采购管理办法（2026修订版）修订汇报.docx
```├── 02_审核流程/
```│   ├── 合同审核要点库.xlsx
```│   └── 待审核清单.md
```├── 03_签署与归档/
```├── 04_到期预警/
```├── 05_制度与法规/
```│   ├── 合同管理办法/
```│   │   ├── 河北雄安京水环境科技有限公司合同管理办法-2025年.docx
```│   │   └── 河北雄安北排水环境科技有限公司合同管理办法-2025年.docx
```│   ├── 法律法规/
```│   │   ├── search1_raw.txt
```│   │   ├── 公司法-合同相关要点.md
```│   │   ├── 劳动合同法-合同相关要点.md
```│   │   ├── 安全生产法-合同相关要点.md
```│   │   ├── 招标投标法-合同相关要点.md
```│   │   ├── 政府采购法-合同相关要点.md
```│   │   ├── 民法典合同编-合同相关要点.md
```│   │   ├── 民法典合同编司法解释-合同相关要点.md
```│   │   ├── 水污染防治法-合同相关要点.md
```│   │   └── 环境保护法-合同相关要点.md
```│   ├── 法律风险防范/
```│   │   ├── 20260206《合同法律风险防范手册（2025版）》专项培训（第一期）(1).docx
```│   │   ├── 20260206《合同法律风险防范手册（2025版）》专项培训（第一期）(1).pdf
```│   │   ├── 20260228《合同法律风险防范手册（2025版）》专项培训（第二期）(1).docx
```│   │   ├── 20260228《合同法律风险防范手册（2025版）》专项培训（第二期）(1).pdf
```│   │   ├── 北京排水集团合同法律风险防范手册（2025版）.docx
```│   │   └── 北京排水集团合同法律风险防范手册（2025版）.pdf
```│   └── 合同管理法规制度知识库.xlsx
```├── 06_分析报告/
```│   ├── 06_合同资料索引.md
```│   ├── deep_audit_report.md
```│   ├── 供应商集中度分析报告.md
```│   ├── 公司合同构成与成本结构分析报告.xlsx
```│   ├── 合同助手深度优化完成报告.md
```│   ├── 合同知识图谱数据报告.md
```│   ├── 合同类型使用分析报告.md
```│   ├── 年度趋势分析报告.md
```│   └── 雄安北排合同分析报告.md
```├── 07_工具脚本/
```│   ├── temp_contracts/
```│   │   ├── _batch_pay.py
```│   │   ├── _chk_pay.py
```│   │   ├── _fix_08.py
```│   │   ├── _flush_test.txt
```│   │   ├── _read_audit.py
```│   │   ├── _t.txt
```│   │   ├── _verify_m01.py
```│   │   ├── _verify_m01_demo.py
```│   │   ├── _verify_m02.py
```│   │   ├── _verify_m03.py
```│   │   ├── _verify_m04.py
```│   │   ├── disposal_audit.txt
```│   │   ├── jing_2022.json
```│   │   ├── jing_2023.json
```│   │   ├── jing_2024.json
```│   │   ├── jing_2025.json
```│   │   └── m03_demo_lines.txt
```│   ├── 临时文件/
```│   │   ├── _ocr_test_page1.png
```│   │   ├── _temp_framework.txt
```│   │   ├── out.txt
```│   │   ├── search1.html
```│   │   ├── search2.html
```│   │   ├── search3.html
```│   │   ├── search4.html
```│   │   ├── search_temp_1.html
```│   │   ├── search_temp_2.html
```│   │   ├── search_temp_3.html
```│   │   └── search_temp_4.html
```│   ├── _extract_docx.py
```│   ├── all_contracts_analysis.json
```│   ├── analyze.py
```│   ├── analyze_classify.py
```│   ├── batch_extract.py
```│   ├── batch_ocr.py
```│   ├── batch_ocr_test.py
```│   ├── build_ledger.py
```│   ├── convert.py
```│   ├── convert_docs.py
```│   ├── deep_analyze.py
```│   ├── extract_contracts.py
```│   ├── gen_excel.py
```│   ├── ocr_test.py
```│   ├── read_all_contracts.py
```│   ├── read_contracts.py
```│   ├── read_contracts2.py
```│   ├── test_pdf_type.py
```│   ├── tmp_check_expiry.ps1
```│   ├── 合同台账_完整版.json
```│   └── 合同审阅结果.json
```├── knowledge/
```│   ├── 01_基础库/
```│   │   ├── 七阶段流程SOP.md
```│   │   ├── 公司信息.md
```│   │   ├── 合同分类与模板映射.md
```│   │   ├── 合同台账字段定义.md
```│   │   ├── 合同编码体系.md
```│   │   └── 术语与定义.md
```│   ├── 02_规则库/
```│   │   ├── 审核标准/
```│   │   │   ├── ①类-物资采购审核标准.md
```│   │   │   ├── ②类-设备采购审核标准.md
```│   │   │   ├── ③类-设备维修审核标准.md
```│   │   │   ├── ④类-零星工程维修审核标准.md
```│   │   │   ├── ⑤类-检测技术服务审核标准.md
```│   │   │   ├── ⑥类-运输服务审核标准.md
```│   │   │   ├── ⑦类-处置服务审核标准.md
```│   │   │   ├── ⑧类-劳务服务审核标准.md
```│   │   │   ├── ⑨类-劳务派遣审核标准.md
```│   │   │   ├── ⑩类-房屋土地租赁审核标准.md
```│   │   │   ├── ⑪类-车辆设备审核标准.md
```│   │   │   ├── ⑫类-物业服务审核标准.md
```│   │   │   ├── ⑬类-技术服务审核标准.md
```│   │   │   ├── ⑭类-保险合同审核标准.md
```│   │   │   ├── ⑮类-专业服务审核标准.md
```│   │   │   ├── ⑯类-综合采购审核标准.md
```│   │   │   ├── 合同法律定性对照表.md
```│   │   │   ├── 审核要点总览.md
```│   │   │   ├── 致命红线清单.md
```│   │   │   └── 附件完整性检查清单.md
```│   │   ├── 法规库/
```│   │   │   ├── 公司内部管理办法.md
```│   │   │   ├── 合同法律风险防范手册.md
```│   │   │   ├── 核心法规要点.md
```│   │   │   └── 法规索引.md
```│   │   ├── 合同助手对标采购v8.0差距分析.md
```│   │   ├── 合同审核合规审查引擎.md
```│   │   ├── 合同风险评估模型.md
```│   │   ├── 金额阈值与审批路径.md
```│   │   └── 风险矩阵.md
```│   ├── 03_经验库/
```│   │   ├── FAQ.md
```│   │   ├── 供应商评级与知识图谱方案.md
```│   │   ├── 历史合同特征分析.md
```│   │   ├── 合同争议处理指南.md
```│   │   ├── 合同变更管理指南.md
```│   │   ├── 合同履行监控指南.md
```│   │   ├── 合同谈判要点.md
```│   │   ├── 审核案例库.md
```│   │   ├── 审核清单更新流程.md
```│   │   └── 常见漏洞与对策.md
```│   ├── 04_模板/
```│   │   ├── C02_审核意见标准模板.md
```│   │   ├── C03_常见合同风险条款库.md
```│   │   ├── 合同素材库_README.md
```│   │   └── 合同编制信息收集卡.md
```│   └── archive/
```├── memory/
```│   ├── archive/
```│   ├── 2026-05-27.md
```│   ├── 2026-05-28.md
```│   └── 2026-05-29.md
```├── tools/
```│   ├── deep_analysis.py
```│   └── kg_data_extract.py
```├── AGENTS.md
```├── AGENTS_common.md
```├── AGENTS_learning.md
```├── HEARTBEAT.md
```├── IDENTITY.md
```├── KNOWLEDGE.md
```├── MEMORY.md
```├── ocr_result.txt
```├── params.default.json
```├── SOUL.md
```├── TOOLS.md
```├── USER.md
```├── 合同健康度评分历史.md
```└── 快捷指令.md
```

### 采购管理库
```
采购管理库/
```├── .openclaw/
```│   └── workspace-state.json
```├── .system/
```│   ├── async_task.py
```│   ├── audit_viewer.py
```│   ├── auto_fetch_regulations.py
```│   ├── calc_consistency.py
```│   ├── check_kb_integrity.py
```│   ├── collect_metrics.py
```│   ├── desensitize_check.py
```│   ├── feedback_report.py
```│   ├── hot_reload.py
```│   ├── migrate_params.py
```│   ├── rag_snapshot.py
```│   ├── risk_propagation.py
```│   └── undo_manager.py
```├── 01_供应商库/
```│   └── README.md
```├── 02_采购订单/
```│   └── README.md
```├── 03_比价记录/
```│   └── README.md
```├── 04_库存数据/
```│   └── README.md
```├── 04_模板/
```│   └── 框架协议库.md
```├── 05_制度法规/
```│   ├── 1.采购管理办法/
```│   │   ├── 5.供应商评价记录（格式）.docx
```│   │   ├── 供应商年度评价分数汇总表(1).docx
```│   │   └── 雄安北排公司采购管理办法 .docx
```│   ├── 2.招标管理规定/
```│   │   ├── 1.采购需求文件/
```│   │   │   └── 1.招标/
```│   │   ├── 2.采购寻源流程文件/
```│   │   │   └── 1.邀请招标/
```│   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目招标采购流程图.pdf
```│   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目招标采购流程图.pos
```│   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目招标采购流程图.posf
```│   │   └── 雄安北排公司招标采购管理规定.docx
```│   ├── 3.非招标管理规定/
```│   │   ├── 1.采购需求文件/
```│   │   │   ├── 1.询比/
```│   │   │   ├── 2.竞价/
```│   │   │   ├── 3.谈判/
```│   │   │   └── 4.直接采购/
```│   │   ├── 2.采购寻源流程文件/
```│   │   │   ├── 1.询比/
```│   │   │   ├── 2.谈判/
```│   │   │   └── 3.直接采购、无需履行采购程序目录/
```│   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目直接采购流程图.pdf
```│   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目竞价采购流程图.pdf
```│   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目询比采购流程图.pdf
```│   │   ├── 河北雄安北排水环境科技有限公司自采（自管）项目谈判采购流程图.pdf
```│   │   └── 雄安北排公司非招标方式采购管理规定.docx
```│   └── 4.法规/
```│       ├── 河北省政府采购'双盲'评审文件示范文本/
```│       │   ├── 附件/
```│       │   ├── 河北省政府采购'双盲'评审文件示范文本修订说明.pdf
```│       │   └── 河北省政府采购'双盲'评审文件示范文本通知.pdf
```│       ├── 中华人民共和国招标投标法_转自DOC.docx
```│       ├── 中华人民共和国招标投标法实施条例.docx
```│       ├── 中华人民共和国政府采购法.pdf
```│       ├── 政府采购质疑和投诉办法.pdf
```│       └── 河北省实施《中华人民共和国招标投标法》办法_20180531.docx
```├── 06_供应商/
```│   ├── README.md
```│   ├── 供应商信息库.md
```│   └── 供应商档案模板.md
```├── 07_项目/
```│   └── 采购项目.md
```├── 08_归档/
```├── 09_工具脚本/
```├── 10_监控日志/
```│   └── 采购监控日志.md
```├── memory/
```│   ├── archive/
```│   ├── 2026-05-29.md
```│   └── 2026-05-30.md
```├── 知识库/
```│   ├── 01_基础库/
```│   │   ├── 五阶段采购流程SOP.md
```│   │   ├── 供应商分级体系.md
```│   │   ├── 供应商报价行为库.md
```│   │   ├── 供应商能力画像模板.md
```│   │   ├── 公司信息.md
```│   │   ├── 公司资质与许可清单.md
```│   │   ├── 历史采购价格索引.md
```│   │   ├── 原材料价格指数API配置.md
```│   │   ├── 参数逻辑校验库.md
```│   │   ├── 国产替代品牌库.md
```│   │   ├── 成本构成模板库.md
```│   │   ├── 招标信息源清单.md
```│   │   ├── 整改跟踪记录.md
```│   │   ├── 术语与定义.md
```│   │   ├── 联合体伙伴库.md
```│   │   ├── 采购品类与参数标准库.json
```│   │   ├── 采购品类编码.md
```│   │   └── 采购需求完整性检查清单.md
```│   ├── 02_规则库/
```│   │   ├── 法规库/
```│   │   │   ├── 法规索引.md
```│   │   │   └── 采购合规红线手册.md
```│   │   ├── 五大采购方式完整对比.md
```│   │   ├── 价格异常波动预警规则.md
```│   │   ├── 供应商绩效考核细则.md
```│   │   ├── 供应商能力评估矩阵.md
```│   │   ├── 供应商评价标准.md
```│   │   ├── 供应商评估标准.md
```│   │   ├── 动态比价权重模型.md
```│   │   ├── 参数冲突解决方案库.md
```│   │   ├── 地区特殊资质要求库.md
```│   │   ├── 市场行情数据源.md
```│   │   ├── 废标无效响应模式库.md
```│   │   ├── 控制价计算模型.md
```│   │   ├── 智能供应商推荐引擎.md
```│   │   ├── 比价标准.md
```│   │   ├── 直接采购唯一性论证模板.md
```│   │   ├── 知识库与制度法规一致性检查报告.md
```│   │   ├── 紧急采购条款模板.md
```│   │   ├── 评分标准模板库.md
```│   │   ├── 评分标准解析模板.md
```│   │   ├── 评审专家抽取与回避规则.md
```│   │   ├── 资质关联推理库.md
```│   │   ├── 资质标准库.md
```│   │   ├── 邀请招标供应商核查清单.md
```│   │   ├── 采购台账字段规范.md
```│   │   ├── 采购合同风险条款库.md
```│   │   ├── 采购合同风险矩阵.md
```│   │   ├── 采购合规审查引擎.md
```│   │   ├── 采购合规审查清单.md
```│   │   ├── 采购商机监控配置.md
```│   │   ├── 采购文件模板索引.md
```│   │   ├── 采购方式决策树.md
```│   │   ├── 采购谈判策略库.md
```│   │   ├── 采购趋势预测模型.md
```│   │   ├── 采购风险预警体系.md
```│   │   ├── 金额阈值与审批路径.md
```│   │   └── 非招标方式采购规则.md
```│   ├── 03_经验库/
```│   │   ├── FAQ.md
```│   │   ├── 价格谈判策略库.md
```│   │   ├── 供应商档案管理流程.md
```│   │   ├── 供应商知识图谱数据模型.md
```│   │   ├── 供应商风险事件库.md
```│   │   ├── 市场调研流程.md
```│   │   ├── 比价案例库.md
```│   │   ├── 用户偏好记忆库.md
```│   │   ├── 知识库变更日志.md
```│   │   ├── 行业对标基准库.md
```│   │   ├── 资质争议处理库.md
```│   │   ├── 采购合规审查流程.md
```│   │   ├── 采购失败案例库.md
```│   │   ├── 采购常见问题与对策.md
```│   │   ├── 采购文件常见错误库.md
```│   │   ├── 采购文件编制流程.md
```│   │   ├── 采购谈判案例库.md
```│   │   ├── 采购降本案例库.md
```│   │   ├── 采购需求审查案例库.md
```│   │   └── 采购需求审查流程.md
```│   ├── 04_模板/
```│   │   ├── 公开招标采购需求表模板.md
```│   │   ├── 评审报告标准模板.md
```│   │   └── 谈判文件标准结构.md
```│   ├── snapshots/
```│   └── 缓存/
```├── 评审报告模板库/
```├── 采购归档/
```├── 采购文件模板库/
```├── 采购需求暂存/
```├── .env
```├── AGENTS.md
```├── AGENTS_common.md
```├── AGENTS_func1_req_analysis.md
```├── AGENTS_func2_qualification.md
```├── AGENTS_func3_controlprice.md
```├── AGENTS_func4_procdoc.md
```├── AGENTS_func5_report.md
```├── AGENTS_func6_archive.md
```├── AGENTS_func7_dashboard.md
```├── AGENTS_func8_supplier.md
```├── AGENTS_func9_expert.md
```├── AGENTS_learning.md
```├── AGENTS_wizard.md
```├── HEARTBEAT.md
```├── IDENTITY.md
```├── KNOWLEDGE.md
```├── MEMORY.md
```├── params.default.json
```├── params.override.json
```├── SOUL.md
```├── TOOLS.md
```├── USER.md
```├── 快捷指令.md
```├── 采购健康度评分历史.md
```└── 采购文件健康度评分历史.md
```

### 投标管理库
```
投标管理库/
```├── .openclaw/
```│   └── workspace-state.json
```├── .system/
```│   ├── check_kb_integrity.py
```│   ├── collect_metrics.py
```│   └── undo_manager.py
```├── 01_招标文件/
```│   └── README.md
```├── 02_投标方案/
```│   └── README.md
```├── 03_竞对分析/
```│   └── README.md
```├── 04_报价模型/
```│   └── README.md
```├── archive/
```├── cross_index/
```│   └── README.md
```├── knowledge/
```│   ├── 01_基础库/
```│   │   ├── 公司信息.md
```│   │   ├── 六阶段投标流程SOP.md
```│   │   ├── 历史投标索引.md
```│   │   ├── 投标能力矩阵.md
```│   │   ├── 招标信息源清单.md
```│   │   └── 术语与定义.md
```│   ├── 02_规则库/
```│   │   ├── 中标概率评估模型.md
```│   │   ├── 中标趋势预测模型.md
```│   │   ├── 历史中标价格趋势模型.md
```│   │   ├── 废标条款清单.md
```│   │   ├── 投标决策树.md
```│   │   ├── 投标决策模型.md
```│   │   ├── 投标报价决策模型.md
```│   │   ├── 投标风险评估模型.md
```│   │   ├── 招标投标法律要点速查.md
```│   │   ├── 智能标书辅助系统.md
```│   │   ├── 标书交叉校验规则库.md
```│   │   ├── 标书提交前全面检查清单模板.md
```│   │   ├── 标书提交前合规审查引擎.md
```│   │   ├── 标书编制标准.md
```│   │   ├── 标前评分与策略分析引擎.md
```│   │   ├── 河北省双盲评审规则.md
```│   │   ├── 竞争对手情报分析模板.md
```│   │   ├── 竞争对手自动监测系统.md
```│   │   ├── 评标办法解析.md
```│   │   ├── 资质证书管理.md
```│   │   └── 资质证书自动预警系统.md
```│   └── 03_经验库/
```│       ├── FAQ.md
```│       ├── 中标分析库.md
```│       ├── 中标数据分析库.md
```│       ├── 失标教训库.md
```│       ├── 废标真实案例库.md
```│       ├── 投标复盘模板.md
```│       ├── 投标常见问题与对策.md
```│       ├── 投标急救措施库.md
```│       ├── 投标案例库.md
```│       └── 招标文件陷阱识别库.md
```├── memory/
```│   ├── archive/
```│   ├── 2026-05-29.md
```│   └── 2026-05-30.md
```├── 投标项目/
```│   ├── README.md
```│   └── 投标项目.md
```├── 招标公告抓取/
```├── 招标监控/
```│   ├── 商机监控工作台.md
```│   ├── 商机监控搜索配置.md
```│   └── 重点关注台账.md
```├── 标书归档/
```├── 标书素材库/
```│   ├── README.md
```│   ├── 业绩证明_标准描述.md
```│   ├── 人员配置_标准模板.md
```│   ├── 公司简介_标准文本.md
```│   ├── 安全生产管理制度_标准文本.md
```│   ├── 技术方案_模块索引.md
```│   ├── 设备配置_标准清单.md
```│   ├── 质量保障措施_标准文本.md
```│   └── 资质证书_标准清单.md
```├── 竞争对手资料库/
```│   └── 竞争对手资料库.md
```├── 资质证书库/
```│   ├── README.md
```│   └── 资质证书库.md
```├── AGENTS.md
```├── AGENTS_common.md
```├── AGENTS_learning.md
```├── HEARTBEAT.md
```├── IDENTITY.md
```├── KNOWLEDGE.md
```├── MEMORY.md
```├── params.default.json
```├── SOUL.md
```├── TOOLS.md
```├── USER.md
```├── 中标案例库.md
```├── 快捷指令.md
```├── 标书健康度评分历史.md
```└── 资质证书库.md
```

### 经营分析库
```
经营分析库/
```├── .openclaw/
```│   └── workspace-state.json
```├── .system/
```├── archive/
```├── cross_index/
```│   ├── .gitkeep
```│   ├── heartbeat-log.md
```│   └── inconsistencies.md
```├── knowledge/
```│   ├── 01_基础库/
```│   │   ├── KPI指标体系.md
```│   │   ├── 公司信息.md
```│   │   ├── 报表模板库.md
```│   │   ├── 数据字典.md
```│   │   ├── 术语与定义.md
```│   │   └── 经营分析工作流SOP.md
```│   ├── 02_规则库/
```│   │   ├── 法规库/
```│   │   ├── KPI动态仪表盘.md
```│   │   ├── 可视化标准.md
```│   │   ├── 异常数据阈值规则.md
```│   │   ├── 成本结构分析模型.md
```│   │   ├── 战略决策模拟.md
```│   │   ├── 数据纠错与清洗规则.md
```│   │   ├── 智能报告生成器.md
```│   │   ├── 经营健康度模型.md
```│   │   ├── 经营异常根因分析.md
```│   │   ├── 营收预测模型.md
```│   │   ├── 财务分析模型.md
```│   │   └── 预警分级响应机制.md
```│   └── 03_经验库/
```│       ├── FAQ.md
```│       ├── 异常案例库.md
```│       ├── 现金流预警案例.md
```│       ├── 经营分析常见问题.md
```│       ├── 经营改善案例.md
```│       └── 行业对标数据.md
```├── KPI数据/
```│   ├── KPI.md
```│   └── KPI目标值.csv
```├── memory/
```│   ├── archive/
```│   ├── 2026-05-29.md
```│   └── 2026-05-30.md
```├── reports/
```│   ├── 仪表盘/
```│   │   └── README.md
```│   ├── 周报/
```│   │   └── README.md
```│   ├── 战略模拟/
```│   │   └── README.md
```│   ├── 日报/
```│   │   └── README.md
```│   └── 月报/
```│       └── README.md
```├── 报告文档库/
```│   └── 报告文档库.md
```├── 经营数据源/
```│   ├── README.md
```│   ├── README_数据导入.md
```│   ├── 合同台账示例.csv
```│   ├── 成本台账示例.csv
```│   └── 经营数据源.md
```├── .env
```├── AGENTS.md
```├── AGENTS_common.md
```├── AGENTS_learning.md
```├── HEARTBEAT.md
```├── IDENTITY.md
```├── KNOWLEDGE.md
```├── MEMORY.md
```├── params.default.json
```├── SOUL.md
```├── TOOLS.md
```├── USER.md
```├── 快捷指令.md
```└── 经营健康度评分历史.md
```

### contract-shadow
```
contract-shadow/
```├── memory/
```├── AGENTS.md
```└── SOUL.md
```

### purchase-shadow
```
purchase-shadow/
```├── memory/
```├── AGENTS.md
```└── SOUL.md
```

### reality-checker
```
reality-checker/
```├── memory/
```├── AGENTS.md
```└── SOUL.md
```

### cross_index
```
cross_index/
```├── cache/
```│   └── keyword_index.json
```├── active-tasks.md
```├── agency-agents安装记录.md
```├── audit.log
```├── health_dashboard.md
```├── inconsistencies.md
```├── key-decisions.md
```├── P3路线图.md
```├── README.md
```├── shared-lessons.md
```├── status-report.md
```├── WinClaw核心配置全量.md
```├── WinClaw系统备案.md
```├── 企微机器人灰度发布计划.md
```├── 多模态路由配置.md
```├── 工作区目录结构快照.md
```├── 思维协议更新记录.md
```├── 消防演练手册.md
```├── 深度学习推理适配协议.md
```├── 知识库变更日志.md
```├── 知识文件验证规则.md
```├── 跨库校验报告.md
```├── 跨库校验规则.md
```└── 运维闭环方案.md
```