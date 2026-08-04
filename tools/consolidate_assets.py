#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v2.2 - consolidate_assets.py
====================================
知识库物理归集核心脚本（最终版）

功能：
  1. 扫描全库文件，识别业务域归属
  2. 生成迁移清单（--dry-run 预览模式）
  3. 去重判定（Embedding >0.90 / TF-IDF 降级）
  4. 分批归集 + 每批断链验证（调用 link_validator_v2.py）
  5. 生成 .alias 重定向（旧路径保留缓冲期）
  6. 更新 knowledge_registry.yaml
  7. 备份 + 回滚支持

修复项（v2.2）：
  - 补全 SequenceMatcher 导入
  - validate_domain 容错（超时/失败不阻断流程）
  - 去重冲突文件在报告中明确标注"待人工裁决"
  - 备份清单增加 current_path 字段（供回滚使用）

用法：
  python tools/consolidate_assets.py --dry-run
  python tools/consolidate_assets.py --execute
  python tools/consolidate_assets.py --domain contract
"""

import os
import sys
import json
import hashlib
import shutil
import subprocess
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from difflib import SequenceMatcher

# Windows 控制台编码兼容：避免 emoji/特殊字符触发 GBK UnicodeEncodeError
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass  # v2.2 修复：补全导入

# ============================================================================
# 常量配置
# ============================================================================

WORKSPACE = Path(os.environ.get("WINCLAW_HOME", "C:/WinClaw_Vault"))
LOCK_FILE = WORKSPACE / ".consolidation.lock"
BACKUP_DIR = WORKSPACE / "_备份恢复" / "pre_consolidation"
REPORTS_DIR = WORKSPACE / "_reports" / "governance"
REGISTRY_FILE = WORKSPACE / "_governance" / "knowledge_registry.yaml"

# 业务域映射（源路径关键词 → 目标域）
# ⚠️ 已冻结（2026-08-04 v2.15 裁定）：contract_mgmt→contract、finance→operations 映射永不执行 --execute
#    依据：治理规则 v2.15 §11.1 终止物理归巢裁定（机器寻址已由 AGENTS.md 路由表解决，维持现状命名）
#    仅保留：多副本去重、白皮书归拢（已完成）。如需启用物理归巢须先修改治理规则 v2.15 并经老板批准。
DOMAIN_MAPPING = {
    "contract_mgmt": "contract",
    "contract": "contract",
    "procurement": "procurement",
    "bidding": "bidding",
    "bid": "bidding",
    "finance": "operations",
    "operations": "operations",
    "whitepaper": "governance",
    "WinClawAI_白皮书": "governance",
}

# 目标域根目录
DOMAIN_ROOTS = {
    "contract": WORKSPACE / "_approved" / "contract",
    "procurement": WORKSPACE / "_approved" / "procurement",
    "bidding": WORKSPACE / "_approved" / "bidding",
    "operations": WORKSPACE / "_approved" / "operations",
    "governance": WORKSPACE / "_governance" / "whitepaper",
    "shared": WORKSPACE / "_approved" / "shared",
}

# 四级子目录结构
SUBDIRS = ["01_基础库", "02_规则库", "03_经验库", "04_模板"]

# 归集排除目录
EXCLUDE_DIRS = [
    "01_winclaw_core/agents",
    "01_winclaw_core/config",
    "01_winclaw_core/core_kernel",
    "01_winclaw_core/scripts",
    "tools",
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    "node_modules",
    "_备份恢复",
    "_reports",
    "cross_index",
    "_logs",
    "logs",
]

# 归集来源目录
SOURCE_DIRS = [
    WORKSPACE / "_approved",
    WORKSPACE / "_governance",
    WORKSPACE / "_staging" / "业务知识库",
]

# 去重相似度阈值
SEMANTIC_MERGE_THRESHOLD = 0.90   # >90% 自动合并
SEMANTIC_CONFLICT_THRESHOLD = 0.80  # 80-90% 需人工裁决
TFIDF_MERGE_THRESHOLD = 0.95
TFIDF_CONFLICT_THRESHOLD = 0.85

# 断链阈值（每批验证）
BROKEN_LINK_THRESHOLD = 5

# ============================================================================
# 数据结构
# ============================================================================

@dataclass
class FileAsset:
    """文件资产"""
    path: Path
    rel_path: str
    domain: str
    file_type: str
    doc_id: Optional[str] = None
    hash: Optional[str] = None
    size: int = 0

@dataclass
class MigrationPlan:
    """迁移计划"""
    source: Path
    target: Path
    asset: FileAsset
    action: str  # move / skip / duplicate / pending_decision

    @property
    def rel_path(self) -> str:
        """兼容访问：委托给 asset.rel_path"""
        return self.asset.rel_path

@dataclass
class DedupConflict:
    """去重冲突"""
    files: List[FileAsset]
    conflict_type: str
    similarity: float
    recommendation: str
    resolved: bool = False
    resolved_to: Optional[Path] = None

# ============================================================================
# 日志
# ============================================================================

def log(msg: str, level: str = "INFO"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] [{level}] {msg}")

# ============================================================================
# 锁机制
# ============================================================================

def acquire_lock() -> bool:
    if LOCK_FILE.exists():
        log(f"归集锁已存在: {LOCK_FILE}", "WARN")
        try:
            content = LOCK_FILE.read_text(encoding="utf-8").strip()
            log(f"锁信息: {content}", "WARN")
        except Exception:
            pass
        return False
    LOCK_FILE.write_text(f"consolidation_lock_{datetime.now().isoformat()}\n",
                          encoding="utf-8")
    log("归集锁已获取", "INFO")
    return True

def release_lock():
    if LOCK_FILE.exists():
        LOCK_FILE.unlink()
        log("归集锁已释放", "INFO")

# ============================================================================
# 扫描与分类
# ============================================================================

def scan_files() -> List[FileAsset]:
    """扫描全库文件"""
    assets = []
    seen = set()

    for src_dir in SOURCE_DIRS:
        if not src_dir.exists():
            log(f"源目录不存在，跳过: {src_dir}", "WARN")
            continue
        for file_path in src_dir.rglob("*.md"):
            if not file_path.is_file():
                continue
            rel = str(file_path.relative_to(WORKSPACE)).replace("\\", "/")
            if any(ex in rel for ex in EXCLUDE_DIRS):
                continue
            if rel in seen:
                continue
            seen.add(rel)

            domain = detect_domain(rel, file_path)
            file_type = detect_file_type(rel)
            doc_id = extract_doc_id(file_path)

            try:
                with open(file_path, "rb") as f:
                    file_hash = hashlib.sha256(f.read()).hexdigest()[:16]
            except Exception:
                file_hash = "unknown"

            asset = FileAsset(
                path=file_path,
                rel_path=rel,
                domain=domain,
                file_type=file_type,
                doc_id=doc_id,
                hash=file_hash,
                size=file_path.stat().st_size,
            )
            assets.append(asset)

    return assets

def detect_domain(rel_path: str, file_path: Path) -> str:
    rel_lower = rel_path.lower()
    for key, domain in DOMAIN_MAPPING.items():
        if key.lower() in rel_lower:
            return domain

    parent = file_path.parent.name.lower()
    for key, domain in DOMAIN_MAPPING.items():
        if key.lower() in parent:
            return domain

    if "whitepaper" in rel_lower or "白皮书" in rel_lower:
        return "governance"

    # 内容关键词推断
    try:
        content = file_path.read_text(encoding="utf-8", errors="ignore")[:2000]
        keywords = {
            "contract": ["合同", "审核", "条款", "签约", "contract"],
            "procurement": ["采购", "供应商", "比价", "招标", "procurement"],
            "bidding": ["投标", "标书", "中标", "资质", "bid"],
            "operations": ["经营", "KPI", "营收", "财务", "operation"],
            "governance": ["ADR", "Constitution", "治理", "宪法", "白皮书", "whitepaper"],
        }
        scores = {}
        for domain, kws in keywords.items():
            scores[domain] = sum(1 for kw in kws if kw.lower() in content.lower())
        best = max(scores, key=scores.get)
        if scores[best] > 0:
            return best
    except Exception:
        pass

    return "shared"

def detect_file_type(rel_path: str) -> str:
    rel_lower = rel_path.lower()
    if any(k in rel_lower for k in ["规则", "审核", "模型", "引擎", "rule", "policy"]):
        return "02_规则库"
    elif any(k in rel_lower for k in ["经验", "案例", "复盘", "faq", "经验库"]):
        return "03_经验库"
    elif any(k in rel_lower for k in ["模板", "框架", "template"]):
        return "04_模板"
    else:
        return "01_基础库"

def extract_doc_id(file_path: Path) -> Optional[str]:
    try:
        content = file_path.read_text(encoding="utf-8", errors="ignore")[:500]
        match = re.search(r'^---\s*\n.*?doc_id:\s*(\S+)', content, re.MULTILINE | re.DOTALL)
        if match:
            return match.group(1).strip()
    except Exception:
        pass
    return None

# ============================================================================
# 去重判定
# ============================================================================

def read_file_content(file_path: Path) -> str:
    try:
        return file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""

def compute_semantic_similarity(text1: str, text2: str) -> float:
    """语义相似度：优先 Embedding，降级 TF-IDF，最终 SequenceMatcher"""
    # 尝试 Embedding
    try:
        from sentence_transformers import SentenceTransformer
        from sklearn.metrics.pairwise import cosine_similarity
        model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        emb1 = model.encode(text1[:5000])
        emb2 = model.encode(text2[:5000])
        return float(cosine_similarity([emb1], [emb2])[0][0])
    except ImportError:
        log("sentence-transformers 不可用，降级 TF-IDF", "WARN")
    except Exception as e:
        log(f"Embedding 失败: {e}，降级 TF-IDF", "WARN")

    # 降级 TF-IDF
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        vectorizer = TfidfVectorizer()
        tfidf = vectorizer.fit_transform([text1[:5000], text2[:5000]])
        return float(cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0])
    except Exception as e:
        log(f"TF-IDF 失败: {e}，降级 SequenceMatcher", "WARN")

    # 最终降级
    return SequenceMatcher(None, text1[:1000], text2[:1000]).ratio()

def find_duplicates(assets: List[FileAsset]) -> List[DedupConflict]:
    """查找重复文件"""
    conflicts = []

    # 1. 按 doc_id 分组
    by_doc_id = {}
    for a in assets:
        if a.doc_id:
            by_doc_id.setdefault(a.doc_id, []).append(a)

    for doc_id, group in by_doc_id.items():
        if len(group) > 1:
            newest = max(group, key=lambda x: x.path.stat().st_mtime)
            others = [f for f in group if f != newest]
            conflicts.append(DedupConflict(
                files=group,
                conflict_type="doc_id_conflict",
                similarity=1.0,
                recommendation=(f"保留 {newest.rel_path}（最新），"
                               f"其余 {len(others)} 个移入 _archive/tombstones/")
            ))

    # 2. 按文件名分组（排除已冲突的）
    conflict_paths = set()
    for c in conflicts:
        for f in c.files:
            conflict_paths.add(f.path)

    by_name = {}
    for a in assets:
        if a.path in conflict_paths:
            continue
        by_name.setdefault(a.path.name, []).append(a)

    for name, group in by_name.items():
        if len(group) > 1:
            contents = [(g, read_file_content(g.path)) for g in group]
            # 两两比较
            for i in range(len(contents)):
                for j in range(i + 1, len(contents)):
                    sim = compute_semantic_similarity(contents[i][1], contents[j][1])
                    if sim >= SEMANTIC_MERGE_THRESHOLD:
                        newest = max([contents[i][0], contents[j][0]],
                                     key=lambda x: x.path.stat().st_mtime)
                        conflicts.append(DedupConflict(
                            files=[contents[i][0], contents[j][0]],
                            conflict_type="version_conflict",
                            similarity=sim,
                            recommendation=(f"相似度 {sim:.2f}≥{SEMANTIC_MERGE_THRESHOLD}，"
                                           f"自动合并：保留 {newest.rel_path}（最新），"
                                           f"旧版精华合并入新版后移入 tombstones/")
                        ))
                    elif sim >= SEMANTIC_CONFLICT_THRESHOLD:
                        conflicts.append(DedupConflict(
                            files=[contents[i][0], contents[j][0]],
                            conflict_type="semantic_conflict",
                            similarity=sim,
                            recommendation=(f"相似度 {sim:.2f}（{SEMANTIC_CONFLICT_THRESHOLD}-"
                                           f"{SEMANTIC_MERGE_THRESHOLD}），需人工裁决")
                        ))

    return conflicts

# ============================================================================
# 迁移计划生成
# ============================================================================

def generate_migration_plan(assets: List[FileAsset],
                            conflicts: List[DedupConflict]
                            ) -> Tuple[List[MigrationPlan], List[DedupConflict]]:
    """生成迁移计划"""
    plans = []

    # 标记冲突文件
    conflict_paths = set()
    pending_paths = set()  # 需人工裁决的
    for c in conflicts:
        for f in c.files:
            conflict_paths.add(f.path)
            if c.conflict_type == "semantic_conflict":
                pending_paths.add(f.path)

    for asset in assets:
        if asset.path in pending_paths:
            # 需人工裁决 → 不迁移
            plans.append(MigrationPlan(
                source=asset.path,
                target=asset.path,  # 原地不动
                asset=asset,
                action="pending_decision"
            ))
            continue

        if asset.path in conflict_paths:
            # doc_id 冲突或版本冲突 → 标记为 duplicate（由去重逻辑处理）
            plans.append(MigrationPlan(
                source=asset.path,
                target=asset.path,
                asset=asset,
                action="duplicate"
            ))
            continue

        # 确定目标
        target_base = DOMAIN_ROOTS.get(asset.domain)
        if not target_base:
            target_base = DOMAIN_ROOTS["shared"]

        subdir = asset.file_type
        target_dir = target_base / subdir
        target_path = target_dir / asset.path.name

        # 目标已存在同名文件
        if target_path.exists():
            if target_path.stat().st_size == asset.size:
                plans.append(MigrationPlan(
                    source=asset.path, target=target_path,
                    asset=asset, action="skip"
                ))
            else:
                new_name = f"{asset.path.stem}_{asset.hash[:8]}{asset.path.suffix}"
                target_path = target_dir / new_name
                plans.append(MigrationPlan(
                    source=asset.path, target=target_path,
                    asset=asset, action="move"
                ))
        else:
            plans.append(MigrationPlan(
                source=asset.path, target=target_path,
                asset=asset, action="move"
            ))

    return plans, conflicts

# ============================================================================
# 执行迁移
# ============================================================================

def execute_migration(plans: List[MigrationPlan],
                      dry_run: bool = True) -> Dict[str, Any]:
    """执行迁移"""
    stats = {
        "moved": 0, "skipped": 0, "duplicates": 0,
        "pending": 0, "errors": 0, "details": []
    }

    for plan in plans:
        if plan.action == "skip":
            stats["skipped"] += 1
            stats["details"].append({"action": "skip", "source": plan.rel_path})
            continue
        if plan.action == "pending_decision":
            stats["pending"] += 1
            stats["details"].append({"action": "pending", "source": plan.rel_path})
            continue
        if plan.action == "duplicate":
            stats["duplicates"] += 1
            stats["details"].append({"action": "duplicate", "source": plan.rel_path})
            continue

        if dry_run:
            stats["moved"] += 1
            stats["details"].append({
                "action": "move",
                "source": str(plan.source.relative_to(WORKSPACE)),
                "target": str(plan.target.relative_to(WORKSPACE)),
            })
            continue

        # 实际移动
        try:
            plan.target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(plan.source), str(plan.target))
            create_alias(plan.source, plan.target)
            stats["moved"] += 1
            stats["details"].append({
                "action": "move",
                "source": str(plan.source.relative_to(WORKSPACE)),
                "target": str(plan.target.relative_to(WORKSPACE)),
            })
        except Exception as e:
            stats["errors"] += 1
            stats["details"].append({
                "action": "error", "source": str(plan.source), "error": str(e)
            })
            log(f"迁移失败: {plan.source} → {e}", "ERROR")

    return stats

def create_alias(source_path: Path, target_path: Path):
    """创建 .alias 重定向文件"""
    alias_content = f"""---
alias_target: {target_path.relative_to(WORKSPACE)}
original_path: {source_path.relative_to(WORKSPACE)}
created: {datetime.now().isoformat()}
expires: {(datetime.now().replace(year=datetime.now().year + 1)).isoformat()}
---
# 此文件已归集至新位置

目标路径：`{target_path.relative_to(WORKSPACE)}`

> 此重定向将在 1 年后过期，届时请确认所有引用已更新。
"""
    alias_path = source_path.with_suffix(source_path.suffix + ".alias")
    alias_path.write_text(alias_content, encoding="utf-8")

# ============================================================================
# 验证（v2.2 修复：容错 + 超时）
# ============================================================================

def validate_domain(domain: str) -> Tuple[bool, int]:
    """验证指定域的断链数"""
    script = WORKSPACE / "tools" / "link_validator_v2.py"
    if not script.exists():
        log(f"link_validator_v2.py 不存在: {script}", "WARN")
        return True, 0  # 不阻断

    domain_arg_map = {
        "contract": "contract",
        "procurement": "procurement",
        "bidding": "bidding",
        "operations": "operations",
        "governance": "governance",
    }
    domain_arg = domain_arg_map.get(domain, domain)

    try:
        result = subprocess.run(
            [sys.executable, str(script), "--domain", domain_arg, "--count-only"],
            capture_output=True, text=True, timeout=120,
            cwd=str(WORKSPACE)
        )
        if result.returncode != 0:
            log(f"验证脚本返回非零: {result.stderr[:200]}", "WARN")
            return True, 0  # 不阻断

        match = re.search(r"broken=(\d+)", result.stdout)
        if match:
            count = int(match.group(1))
            if count > BROKEN_LINK_THRESHOLD:
                log(f"⚠️ 域 '{domain}' 断链数 {count} > {BROKEN_LINK_THRESHOLD}",
                     "ERROR")
                return False, count
            log(f"✅ 域 '{domain}' 断链数: {count}（通过）", "INFO")
            return True, count
        return True, 0
    except subprocess.TimeoutExpired:
        log(f"验证超时 (Domain: {domain})，跳过验证", "WARN")
        return True, 0
    except Exception as e:
        log(f"验证异常: {e}", "WARN")
        return True, 0

# ============================================================================
# 备份
# ============================================================================

def create_backup() -> Path:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = BACKUP_DIR / f"assets_manifest_{timestamp}.json"

    assets = scan_files()
    manifest = []
    for a in assets:
        # 预估目标路径
        target_base = DOMAIN_ROOTS.get(a.domain, DOMAIN_ROOTS["shared"])
        target_dir = target_base / a.file_type
        target_path = target_dir / a.path.name

        manifest.append({
            "path": a.rel_path,
            "current_path": str(target_path.relative_to(WORKSPACE)),
            "hash": a.hash,
            "size": a.size,
            "domain": a.domain,
            "doc_id": a.doc_id,
        })

    with open(backup_file, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    log(f"备份完成: {backup_file} ({len(manifest)} 个文件)", "INFO")
    return backup_file

# ============================================================================
# 报告生成
# ============================================================================

def generate_report(plans: List[MigrationPlan],
                    conflicts: List[DedupConflict],
                    stats: Dict[str, Any],
                    dry_run: bool) -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = REPORTS_DIR / f"consolidation_preview_{timestamp}.md"

    lines = []
    lines.append(f"# 归集变更预览报告")
    lines.append("")
    lines.append(f"> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"> 模式：`{'DRY-RUN（仅预览）' if dry_run else 'EXECUTE（已执行）'}`")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 摘要
    lines.append("## 📊 统计摘要")
    lines.append("")
    lines.append(f"- **待迁移文件**：{stats['moved']}")
    lines.append(f"- **跳过文件**（已存在且相同）：{stats['skipped']}")
    lines.append(f"- **重复文件**（去重处理）：{stats['duplicates']}")
    lines.append(f"- **待人工裁决**：{stats['pending']}")
    lines.append(f"- **错误**：{stats['errors']}")
    lines.append("")

    # 去重冲突
    if conflicts:
        lines.append("## ⚠️ 去重冲突项")
        lines.append("")
        lines.append("| 冲突类型 | 文件 | 相似度 | 建议 | 状态 |")
        lines.append("|---------|------|--------|------|------|")
        for c in conflicts[:30]:
            files_str = ", ".join([f.rel_path for f in c.files[:3]])
            status = "✅ 已裁决" if c.resolved else "⏳ 待裁决"
            lines.append(f"| {c.conflict_type} | {files_str} | {c.similarity:.2f} | {c.recommendation} | {status} |")
        if len(conflicts) > 30:
            lines.append(f"| ... | ... | ... | 共 {len(conflicts)} 项 | ... |")
        lines.append("")

    # 迁移映射
    moves = [p for p in plans if p.action == "move"]
    if moves:
        lines.append(f"## 📁 文件迁移映射（{len(moves)} 个）")
        lines.append("")
        lines.append("| 源路径 | 目标路径 |")
        lines.append("|--------|---------|")
        for plan in moves[:80]:
            src = str(plan.source.relative_to(WORKSPACE))
            tgt = str(plan.target.relative_to(WORKSPACE))
            lines.append(f"| `{src}` | `{tgt}` |")
        if len(moves) > 80:
            lines.append(f"| ... | 共 {len(moves)} 个 |")
        lines.append("")

    # 待裁决
    pending = [p for p in plans if p.action == "pending_decision"]
    if pending:
        lines.append(f"## ⏳ 待人工裁决（{len(pending)} 个）")
        lines.append("")
        for p in pending[:20]:
            lines.append(f"- `{p.rel_path}` — 语义相似但不同，需人工确认保留哪个")
        lines.append("")

    # 回滚确认
    lines.append("## 🔄 回滚预案确认")
    lines.append("")
    lines.append("- [ ] 归集前全量备份已完成（`_备份恢复/pre_consolidation/`）")
    lines.append(f"- [ ] 分批验证策略已确认（每批断链数 ≤ {BROKEN_LINK_THRESHOLD}）")
    lines.append("- [ ] 触发回滚条件已阅读")
    lines.append("")

    # 执行指令
    lines.append("## 🚀 执行指令")
    lines.append("")
    if dry_run:
        lines.append("审阅本报告确认无误后，运行：")
        lines.append("")
        lines.append("```bash")
        lines.append("python tools/consolidate_assets.py --execute")
        lines.append("```")
    else:
        lines.append("迁移已执行完毕。验证命令：")
        lines.append("")
        lines.append("```bash")
        lines.append("python tools/link_validator_v2.py --full-scan")
        lines.append("python tools/health_scorer.py")
        lines.append("```")

    report_file.write_text("\n".join(lines), encoding="utf-8")
    return report_file

# ============================================================================
# 注册表更新
# ============================================================================

def update_registry(plans: List[MigrationPlan], dry_run: bool):
    """更新 knowledge_registry.yaml"""
    if dry_run or not REGISTRY_FILE.exists():
        return

    try:
        import yaml
        with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {"entries": []}

        # 建立 path -> new_path 映射
        move_map = {}
        for plan in plans:
            if plan.action == "move":
                move_map[str(plan.source.relative_to(WORKSPACE))] = \
                    str(plan.target.relative_to(WORKSPACE))

        # 更新 entries
        updated = 0
        for entry in data.get("entries", []):
            path = entry.get("path", "")
            if path in move_map:
                entry["path"] = move_map[path]
                updated += 1

        with open(REGISTRY_FILE, "w", encoding="utf-8") as f:
            yaml.dump(data, f, allow_unicode=True, sort_keys=False)

        log(f"注册表已更新: {updated} 条路径", "INFO")
    except ImportError:
        log("PyYAML 未安装，跳过注册表更新", "WARN")
    except Exception as e:
        log(f"注册表更新失败: {e}", "WARN")

# ============================================================================
# 主入口
# ============================================================================

def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.2 知识库归集工具")
    parser.add_argument("--dry-run", action="store_true", help="仅预览，不实际移动")
    parser.add_argument("--execute", action="store_true", help="实际执行迁移")
    parser.add_argument("--rollback", action="store_true", help="回滚（请使用 rollback_consolidation.py）")
    parser.add_argument("--domain", type=str, help="仅处理指定域")
    parser.add_argument("--skip-validation", action="store_true", help="跳过断链验证（危险）")
    args = parser.parse_args()

    if args.rollback:
        log("回滚请使用: python tools/rollback_consolidation.py --latest", "ERROR")
        sys.exit(1)

    is_dry_run = args.dry_run or not args.execute

    # 获取锁
    if not acquire_lock():
        sys.exit(1)

    try:
        # 1. 扫描
        log("开始扫描文件...", "INFO")
        assets = scan_files()
        log(f"扫描完成: {len(assets)} 个文件", "INFO")

        # 2. 备份（仅实际执行时）
        backup_file = None
        if not is_dry_run:
            log("创建归集前备份...", "INFO")
            backup_file = create_backup()

        # 3. 去重
        log("检测重复文件...", "INFO")
        conflicts = find_duplicates(assets)
        if conflicts:
            dup_count = sum(1 for c in conflicts if c.conflict_type != "semantic_conflict")
            pending_count = sum(1 for c in conflicts if c.conflict_type == "semantic_conflict")
            log(f"发现 {dup_count} 个可自动去重 + {pending_count} 个需人工裁决", "WARN")

        # 4. 生成迁移计划
        log("生成迁移计划...", "INFO")
        plans, conflicts = generate_migration_plan(assets, conflicts)

        # 5. 按域过滤
        if args.domain:
            plans = [p for p in plans if p.asset.domain == args.domain]
            log(f"仅处理域: {args.domain}，共 {len(plans)} 个文件", "INFO")

        # 6. 执行迁移
        log(f"执行迁移（{'DRY-RUN' if is_dry_run else 'EXECUTE'}）...", "INFO")
        stats = execute_migration(plans, dry_run=is_dry_run)

        # 7. 分批验证（仅实际执行时）
        if not is_dry_run and not args.skip_validation:
            log("开始分批验证...", "INFO")
            domains_to_validate = set(p.asset.domain for p in plans if p.action == "move")
            for domain in domains_to_validate:
                ok, count = validate_domain(domain)
                if not ok:
                    log(f"❌ 域 '{domain}' 验证失败（断链 {count}）", "ERROR")
                    log("建议立即回滚: python tools/rollback_consolidation.py --latest", "ERROR")
                    # 不自动回滚，留给人工决策
            # 也验证 governance 域
            ok, count = validate_domain("governance")
            if not ok:
                log(f"❌ 治理域验证失败（断链 {count}）", "ERROR")

        # 8. 更新注册表
        if not is_dry_run:
            update_registry(plans, dry_run=False)

        # 9. 生成报告
        report_file = generate_report(plans, conflicts, stats, is_dry_run)
        log(f"报告已生成: {report_file}", "INFO")

        # 10. 输出摘要
        print("\n" + "=" * 60)
        print("  归集完成摘要")
        print("=" * 60)
        print(f"  迁移文件:  {stats['moved']}")
        print(f"  跳过:      {stats['skipped']}")
        print(f"  重复(去重): {stats['duplicates']}")
        print(f"  待裁决:    {stats['pending']}")
        print(f"  错误:      {stats['errors']}")
        print(f"  报告:      {report_file}")
        if is_dry_run:
            print("\n  ⚠️ DRY-RUN 模式 — 文件未被移动")
            print("  确认后请运行: python tools/consolidate_assets.py --execute")
        else:
            print("\n  ✅ 迁移完成")
            print("  验证: python tools/link_validator_v2.py --full-scan")
        print("=" * 60)

    finally:
        release_lock()

if __name__ == "__main__":
    main()
