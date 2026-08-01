---
id: reference-bidding-tender-sources-20260731
type: reference
title: 招标信息源清单
domain: bidding
version: v1.5.0
status: draft
created: 2026-07-30
trust_level: L2
---

adm.id: ADM-checklist-bid-0010
adm.type: checklist
adm.domain: governance
---
schema_version: "1.0"
schema_type: "knowledge"
created: "2026-06-26"
updated: "2026-06-26"
version: "v1.0"
business_line: "投标管理"
status: "approved"
tags: ["投标"]
id: rule-bid-zhaobiao-xinxiyuan-20260723
type: rule
domain: bidding
effective_date: 2026-07-23
trust_level: L1
---
# 招标信息源清单

> 招标信息抓取源，按优先级排序

## 国家级平台

| 平台 | URL | 更新频率 | 关键词 |
|------|------|---------|--------|
| 中国政府采购网 | https://www.ccgp.gov.cn/ | 每日 | 政府采购、招标 |
| 中国招标投标公共服务平台 | http://www.cebpubservice.com/ | 每日 | 招标投标 |
| 全国公共资源交易平台 | http://www.ggzy.gov.cn/ | 每日 | 公共资源 |
| 中国招标投标网 | http://www.chinabidding.com/ | 每周 | 招标、投标 |

## 河北省/雄安新区平台

| 平台 | URL | 更新频率 | 关键词 |
|------|------|---------|--------|
| 河北省招标投标公共服务平台 | http://hebei.biddingcourt.cn/ | 每日 | 河北、雄安 |
| 河北省政府采购网 | http://www.ccgp-hebei.gov.cn/ | 每日 | 政府采购、雄安 |
| 雄安新区公共资源交易中心 | http://ggzy.xa.gov.cn/ | 每日 | 雄安、招标 |
| 雄安集团电子招标采购平台 | https://www.xabidding.cn/ | 每日 | 雄安集团、管网、运维（容东/容西项目来源） |
| 保定市公共资源交易网 | http://www.bdggzy.com/ | 每周 | 保定、招标 |

## 污水环保行业专项

| 平台 | URL | 更新频率 | 关键词 |
|------|------|---------|--------|
| 北极星环保网 | https://huanbao.bjx.com.cn/ | 每日 | 污水、环保、运维、招标（北极星环保板块） |
| 中国水网 | http://www.in-en.com/ | 每周 | 水处理、污水运维 |
| 水务杂谈 | http://www.waternews.com.cn/ | 每周 | 水务、运维 |

## 商业招标平台（会员）

| 平台 | URL | 更新频率 | 关键词 | 说明 |
|------|------|---------|--------|------|
| 标标达 | https://bbda.com/ | 每日 | 雄安、管网、污水、运维 | 商业招标聚合平台（首页可看到拟建/招标信息，搜索需登录） |

> ⚠️ 标标达真实域名为 bbda.com，旧域名 biaobiaoda.com 超时不可用

## RSS 订阅源（推荐）

| 平台 | RSS URL | 配置方式 |
|------|---------|---------|
| 中国政府采购网 | https://www.ccgp.gov.cn/rss/notice.xml | Blogwatcher 订阅 |
| 中国招标投标公共服务平台 | http://www.cebpubservice.com/rss.xml | Blogwatcher 订阅 |
| 雄安新区公共资源交易 | http://ggzy.xa.gov.cn/rss/notice.xml | 手动订阅 |

## 更新规则

- 新平台上线时追加到清单
- 失效 URL 及时标记或删除
- 每季度检查一次所有链接有效性
