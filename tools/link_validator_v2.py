#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v2.2 - link_validator_v2.py
===================================
全量断链扫描 + 五型分类（A/B/C/D/E）

分类说明：
  A: 真断链 - 目标 doc_id 在注册表和文件系统中均不存在
  B: 伪断链 - doc_id 存在但路径写法不对（注册表命中即判B）
  C: 孤儿文档 - 文档存在但无任何入链（本脚本仅标记，详细孤儿分析由 orphan_connector.py 负责）
  D: 软链接 - 外部链接（http/https/mailto）
  E: 有意留白 - 标记为 #intentional-island 或 #island

升级内容：
  1. 支持五型分类（A/B/C/D/E）
  2. D 类（软链接）识别
  3. 输出结构化 JSON 报告
  4. 支持 --domain 过滤（contract/procurement/bidding/operations/governance/shared）
  5. 支持 --count-only 快速统计
  6. 支持 --type 按类型过滤输出

用法：
  python tools/link_validator_v2.py --full-scan
  python tools/link_validator_v2.py --domain contract
  python tools/link_validator_v2.py --count-only
  python tools/link_validator_v2.py --type A --json
"""

import os
import sys
import re
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple

WORKSPACE = Path(os.environ.get("WINCLAW_HOME", "C:/WinClaw_Vault"))
REPORTS_DIR = WORKSPACE / "_reports" / "governance"
REGISTRY_FILE = WORKSPACE / "cross_index" / "knowledge_registry.yaml"

# 知识注册表缓存
registry_doc_ids = set()
registry_aliases = {}  # alias -> canonical doc_id
registry_doc_paths = {}  # doc_id -> 文件路径（用于入链统计）

# 已发现的所有文档 stem -> 路径映射（用于 C 类孤儿检测）
all_doc_stems = {}


def load_registry():
    """加载知识注册表"""
    global registry_doc_ids, registry_aliases, registry_doc_paths
    if not REGISTRY_FILE.exists():
        return
    try:
        import yaml
        with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
            if data and "entries" in data:
                for entry in data["entries"]:
                    if entry.get("doc_id"):
                        registry_doc_ids.add(entry["doc_id"])
                        # 保存 doc_id -> 路径映射（用于入链统计按 stem 匹配）
                        if entry.get("path"):
                            registry_doc_paths[entry["doc_id"]] = entry["path"]
                    # 也加载 aliases 映射
                    if entry.get("aliases"):
                        for alias in entry["aliases"]:
                            registry_aliases[alias] = entry["doc_id"]
    except ImportError:
        print("⚠️ PyYAML 未安装，注册表验证降级为文件系统扫描", file=sys.stderr)
    except Exception as e:
        print(f"⚠️ 加载注册表失败: {e}", file=sys.stderr)


def extract_wikilinks(content: str) -> List[str]:
    """提取所有 [[wikilink]]，支持 [[target|display]] 语法；跳过代码块与行内代码中的链接"""
    # 1) 去掉 fenced code blocks（``` ... ``` 或 ~~~ ... ~~~）
    content = re.sub(r'```.*?```', '', content, flags=re.S)
    content = re.sub(r'~~~.*?~~~', '', content, flags=re.S)
    # 2) 去掉行内代码 `...`（避免 `[[` 表格内容等误报）
    content = re.sub(r'`[^`]*`', '', content)
    return re.findall(r'\[\[([^\]]+)\]\]', content)


def resolve_target(link: str) -> str:
    """解析链接为目标 doc_id 或文件名"""
    link = link.strip()
    # 去掉显示名
    if "|" in link:
        link = link.split("|")[0].strip()
    # 去掉锚点
    if "#" in link:
        link = link.split("#")[0].strip()
    # 去掉路径前缀，取最后一段
    if "/" in link:
        link = link.split("/")[-1].strip()
    # 去掉 .md 后缀
    if link.endswith(".md"):
        link = link[:-3]
    return link


def classify_link(link_raw: str) -> Tuple[str, Optional[str]]:
    """
    分类单个链接
    返回：(类型, 解析后的目标标识)
    """
    link = link_raw.strip()

    # E 类：有意留白
    if "#intentional-island" in link or "#island" in link:
        return "E", None

    # E 类：模板占位符（Obsidian 模板变量/示例占位，非真实链接）
    if link.strip().startswith(("{{", "%", "<")):
        return "E", None
    placeholder_patterns = ["rule-xxx", "entity-xxx", "case-xxx", "原文件", "新版本文件",
                           "知识治理规范", "知识验收标准", "知识目录地图",
                           "Obsidian+Git+WinClaw深度落地指南", "信任等级指南",
                           "治理规范_进化提案模板", "file.md", "file", "旧中文名", "新名",
                           "目标文件", "采购流程", "制式版", "示例版", "术语表"]
    tgt_clean = link.strip().strip("[]").strip()
    for ph in placeholder_patterns:
        if tgt_clean == ph or tgt_clean == ph + ".md":
            return "E", None

    # D 类：外部链接
    if link.startswith(("http://", "https://", "mailto:", "file://")):
        return "D", link

    target = resolve_target(link)

    if not target:
        return "E", None

    # 检查注册表（含 alias 解析）——命中 doc_id 时返回真实路径（用于入链按 stem 匹配）
    if target in registry_doc_ids:
        doc_path = registry_doc_paths.get(target)
        if doc_path:
            return "B", doc_path
        return "B", target
    if target in registry_aliases:
        canonical = registry_aliases[target]
        doc_path = registry_doc_paths.get(canonical)
        if doc_path:
            return "B", doc_path
        return "B", canonical

    # 文件系统查找（含大小写不敏感匹配）
    search_bases = [
        WORKSPACE / "_approved",
        WORKSPACE / "_governance",
        WORKSPACE / "_approved" / "shared",
        WORKSPACE,               # 根目录系统文件（SOUL/AGENTS/PERSONAS 等）
        WORKSPACE / "01_winclaw_core" / "agents",
        WORKSPACE / ".obsidian" / "Templates",
    ]

    target_lower = target.lower()
    for base in search_bases:
        if not base.exists():
            continue
        # 精确匹配（区分大小写优先）
        if (base / f"{target}.md").exists():
            return "B", str((base / f"{target}.md").relative_to(WORKSPACE))
        if (base / target).exists() and (base / target).is_file():
            return "B", str((base / target).relative_to(WORKSPACE))
        # 大小写不敏感匹配（Windows 文件系统本身不区分，但 glob 通配需手动）
        try:
            for p in base.rglob("*.md"):
                if p.stem.lower() == target_lower:
                    return "B", str(p.relative_to(WORKSPACE))
        except Exception:
            pass

    # 真断链
    return "A", target


def scan_file(file_path: Path) -> Dict:
    """扫描单个文件的链接"""
    try:
        content = file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        return {
            "path": str(file_path.relative_to(WORKSPACE)),
            "links": [],
            "total_links": 0,
            "broken_links": 0,
            "errors": [{"type": "read_error", "detail": str(e)}]
        }

    links_raw = extract_wikilinks(content)
    results = []
    broken_count = 0

    for link in links_raw:
        link_type, target = classify_link(link)
        entry = {
            "raw": link,
            "type": link_type,
            "target": target,
        }
        if link_type == "A":
            broken_count += 1
        results.append(entry)

    return {
        "path": str(file_path.relative_to(WORKSPACE)),
        "links": results,
        "total_links": len(results),
        "broken_links": broken_count,
    }


def should_scan(file_path: Path, domain_filter: Optional[str]) -> bool:
    """判断是否应该扫描该文件"""
    rel = str(file_path.relative_to(WORKSPACE))

    # 排除非业务目录（不再整体排除 agents，改为排除备份/依赖/临时目录）
    exclude_patterns = ["tools/", "_备份恢复/", "_reports/", "cross_index/",
                        ".git/", "__pycache__/", "node_modules/", ".venv/",
                        "_staging/", "_archive/", "_temp/", "_metrics/",
                        "_logs/", "logs/", "_reports/", "memory/",
                        "winclaw-sys-fs/", "_backup/", "_resources/",
                        "01_raw_inbox/", "extensions/", "docs/", "evolved_rules/",
                        "wiki/", "_tests/"]
    for pat in exclude_patterns:
        if pat.replace("/", "") in rel.replace("/", ""):
            return False

    # 域名过滤
    if domain_filter:
        domain_map = {
            "contract": "contract",
            "procurement": "procurement",
            "bidding": "bidding",
            "operations": "operations",
            "governance": "_governance",
            "shared": "shared",
        }
        target = domain_map.get(domain_filter, domain_filter)
        if target not in rel:
            return False

    return True


def build_orphan_index(all_results: List[Dict]) -> Dict[str, int]:
    """构建入链索引（用于 C 类孤儿检测）
    正确语义：incoming[stem] = 其他文件指向该文件的链接数（不含自身出链）
    """
    incoming = {}
    for result in all_results:
        for link in result["links"]:
            if link["type"] == "B" and link["target"]:
                tgt_stem = Path(link["target"]).stem
                incoming[tgt_stem] = incoming.get(tgt_stem, 0) + 1
    return incoming


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.2 断链扫描器")
    parser.add_argument("--full-scan", action="store_true", help="全量扫描所有目录")
    parser.add_argument("--domain", type=str,
                        help="按域过滤 (contract/procurement/bidding/operations/governance/shared)")
    parser.add_argument("--count-only", action="store_true", help="仅输出断链数量")
    parser.add_argument("--type", type=str, help="仅输出指定类型 (A/B/C/D/E)")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    parser.add_argument("--report", action="store_true", help="生成 Markdown 报告")
    args = parser.parse_args()

    load_registry()

    # 扫描根目录（业务库 + 治理库 + 子智能体 + Obsidian 模板）
    scan_roots = [
        WORKSPACE / "_approved",
        WORKSPACE / "_governance",
        WORKSPACE / "01_winclaw_core" / "agents",
        WORKSPACE / ".obsidian" / "Templates",
    ]

    all_results = []
    total_links = 0
    broken_total = 0

    # 根目录系统文件单独处理（不 rglob 整根目录，避免扫入 memory/ 等）
    root_system_files = ["SOUL.md", "AGENTS.md", "TOOLS.md", "USER.md", "IDENTITY.md",
                         "MEMORY.md", "PERSONAS.md", "README.md", "CHANGELOG.md",
                         "EVENTS.md", "MOMENTS.md", "HEARTBEAT.md", "DREAMS.md"]
    for name in root_system_files:
        p = WORKSPACE / name
        if p.exists():
            all_results.append(scan_file(p))

    for root in scan_roots:
        if not root.exists():
            continue
        for file_path in root.rglob("*.md"):
            if not should_scan(file_path, args.domain):
                continue
            result = scan_file(file_path)
            all_results.append(result)
            total_links += result["total_links"]
            broken_total += result["broken_links"]

    # --count-only 快速输出
    if args.count_only:
        print(f"broken={broken_total}")
        sys.exit(0)

    # 构建孤儿索引
    incoming_index = build_orphan_index(all_results)

    # 统计各类型
    type_stats = {"A": 0, "B": 0, "C": 0, "D": 0, "E": 0}
    for r in all_results:
        for link in r["links"]:
            t = link["type"]
            type_stats[t] = type_stats.get(t, 0) + 1

    # --type 过滤输出
    if args.type:
        filtered = [r for r in all_results
                    for l in r["links"] if l["type"] == args.type.upper()]
        output = {
            "filter_type": args.type.upper(),
            "count": len(filtered),
            "files": all_results
        }
        if args.json:
            print(json.dumps(output, indent=2, ensure_ascii=False))
        else:
            for r in all_results:
                matched = [l for l in r["links"] if l["type"] == args.type.upper()]
                if matched:
                    print(f"\n📄 {r['path']}")
                    for m in matched:
                        print(f"  → {m['raw']}  [target: {m['target']}]")
        sys.exit(0)

    # --json 输出
    if args.json:
        incoming_index = build_orphan_index(all_results)
        # 豁免类别：运行负载/模板/根系统文件，天然无入链需求
        def is_runtime_exempt(path: str) -> bool:
            p = path.replace(chr(92), "/")
            if p.startswith("01_winclaw_core/agents/"):
                return True
            if p.startswith(".obsidian/Templates"):
                return True
            root_system = {"SOUL.md", "AGENTS.md", "TOOLS.md", "USER.md", "IDENTITY.md",
                           "MEMORY.md", "PERSONAS.md", "README.md", "CHANGELOG.md",
                           "EVENTS.md", "MOMENTS.md", "HEARTBEAT.md", "DREAMS.md"}
            if p.split("/")[-1] in root_system and p.count("/") == 0:
                return True
            return False
        # 归档/在建类豁免：非活跃知识，不要求入链
        def is_archive_exempt(path: str) -> bool:
            p = path.replace(chr(92), "/")
            if "/白皮书管理/" in p or "/02_过时/" in p or "/03_暂未使用/" in p:
                return True
            if p.startswith("_approved/设计思想溯源/"):
                return True
            # ADR 模板与草稿
            if p.endswith("_ADR_TEMPLATE.md"):
                return True
            if "/ADR/draft/" in p:
                return True
            # verification/ 验证过程产物区
            if "/verification/" in p:
                return True
            return False
        # intentional-island 标签识别：frontmatter tags 含 intentional-island
        def has_island_tag(path: str) -> bool:
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    head = f.read(2000)
            except Exception:
                return False
            if not head.lstrip().startswith("---"):
                return False
            end = head.find("---", 3)
            if end < 0:
                return False
            fm = head[3:end]
            return "intentional-island" in fm
        # C 类孤儿：扫描到的文件无任何入链（豁免除外）
        orphans = []
        for r in all_results:
            stem = Path(r["path"]).stem
            if is_runtime_exempt(r["path"]) or is_archive_exempt(r["path"]):
                continue
            # intentional-island：frontmatter tags 含 intentional-island → 有意留白不计孤儿
            if has_island_tag(r["path"]):
                continue
            if incoming_index.get(stem, 0) == 0:
                orphans.append(r["path"])
        output = {
            "total_files": len(all_results),
            "total_links": total_links,
            "broken_links": broken_total,
            "orphan_files": orphans,
            "orphan_count": len(orphans),
            "type_stats": type_stats,
            "files": all_results
        }
        print(json.dumps(output, indent=2, ensure_ascii=False))
        sys.exit(0)

    # 控制台摘要
    print("\n" + "=" * 50)
    print("🔗 WinClaw 断链扫描报告")
    print("=" * 50)
    print(f"扫描文件: {len(all_results)} 个")
    print(f"总链接数: {total_links}")
    print(f"断链总数: {broken_total}")
    print()
    print("📊 按类型统计:")
    print(f"  A (真断链):     {type_stats.get('A', 0)}")
    print(f"  B (伪断链):     {type_stats.get('B', 0)}")
    print(f"  C (孤儿-待分析): {type_stats.get('C', 0)}")
    print(f"  D (软链接):     {type_stats.get('D', 0)}")
    print(f"  E (有意留白):   {type_stats.get('E', 0)}")
    print("=" * 50)

    # --report 生成 Markdown
    if args.report:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        report_file = REPORTS_DIR / f"link_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

        lines = []
        lines.append("# 🔗 断链扫描报告")
        lines.append("")
        lines.append(f"> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"> 扫描文件：{len(all_results)} 个")
        lines.append(f"> 总链接数：{total_links}")
        lines.append(f"> 断链数：{broken_total}")
        lines.append("")
        lines.append("## 📊 按类型统计")
        lines.append("")
        lines.append("| 类型 | 说明 | 数量 |")
        lines.append("|------|------|------|")
        lines.append(f"| A | 真断链（目标不存在） | {type_stats.get('A', 0)} |")
        lines.append(f"| B | 伪断链（doc_id 存在但路径不对） | {type_stats.get('B', 0)} |")
        lines.append(f"| C | 孤儿文档（无入链） | {type_stats.get('C', 0)} |")
        lines.append(f"| D | 软链接（外部链接） | {type_stats.get('D', 0)} |")
        lines.append(f"| E | 有意留白 | {type_stats.get('E', 0)} |")
        lines.append("")

        # A 类断链详情
        if type_stats.get("A", 0) > 0:
            lines.append("## ❌ A 类断链清单（需修复）")
            lines.append("")
            for r in all_results:
                broken = [l for l in r["links"] if l["type"] == "A"]
                if broken:
                    lines.append(f"### {r['path']}")
                    for b in broken:
                        lines.append(f"- `{b['raw']}` → 目标不存在 (解析为: `{b['target']}`)")
                    lines.append("")

        # B 类断链详情
        if type_stats.get("B", 0) > 0:
            lines.append("## ⚠️ B 类伪断链清单（可批量修复）")
            lines.append("")
            for r in all_results:
                broken = [l for l in r["links"] if l["type"] == "B"]
                if broken:
                    lines.append(f"### {r['path']}")
                    for b in broken:
                        lines.append(f"- `{b['raw']}` → 应更新为 `[[{b['target']}]]`")
                    lines.append("")

        report_file.write_text("\n".join(lines), encoding="utf-8")
        print(f"\n📄 报告已生成: {report_file}")


if __name__ == "__main__":
    main()
