---
schema_version: "1.0"
schema_type: "knowledge"
created: "2026-06-26"
updated: "2026-06-26"
version: "v1.0"
business_line: "采购管理"
status: "approved"
tags: ["purchase/01_基础库"]
---
trust_level: L1
# 招标信息源清单

> 用途：采购助手招标信息自动采集的数据源配置

## 主要招标平台

| 平台名称 | URL | 类型 | 可靠性 | 备注 |
|------|------|:--:|:--:|------|
| 中国政府采购网 | https://www.ccgp.gov.cn | 公告 | 高 | 全国范围 |
| 河北省政府采购网 | http://www.ccgp-hebei.gov.cn | 公告 | 高 | 省级 |
| 河北省招标投标公共服务平台 | http://www.hebeieb.com | 公告 | 高 | 省级 |
| 雄安新区公共资源交易中心 | http://www.xaprtc.com | 公告 | 高 | 新区专用 |
| 北极星环保网 | https://huanbao.bjx.com.cn | 资讯 | 中 | 环保行业 |
| 必联网 | https://www.ebnew.com | 公告 | 中 | 招标信息 |
| 中国采购与招标网 | https://www.chinabidding.cn | 公告 | 中 | 全国范围 |

## 价格监测 API

| 名称 | API 地址 | 用途 |
|------|------|------|
| 我的钢铁网 | https://api.mysteel.com | 钢材、管材价格 |
| 卓创资讯 | https://www.sci99.com | 化工原料、药剂价格 |
| 国家统计局 | http://data.stats.gov.cn | 工业品价格指数 |

## 法规跟踪 RSS

| 名称 | URL | 用途 |
|------|------|------|
| 财政部政府采购 | http://www.mof.gov.cn | 采购法规 |
| 国家发改委 | https://www.ndrc.gov.cn | 招标投标法规 |
| 河北省住建厅 | http://zfcxjst.hebei.gov.cn | 地方建设法规 |
