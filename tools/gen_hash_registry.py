# -*- coding: utf-8 -*-
"""gen_hash_registry.py — 重新生成 rule_hash_registry.yaml

用法:
  uv run python -X utf8 tools/gen_hash_registry.py

规则文件变更后运行本脚本刷新哈希注册表，然后提交。
本脚本为幂等操作：重新计算全部哈希并覆盖 registry 文件。
"""
import sys, os, hashlib, datetime

VAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(VAULT, "_governance", "agents", "rule_hash_registry.yaml")


def sha256_file(fp):
    h = hashlib.sha256()
    with open(fp, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def list_md_files(base, exclude_dirs=()):
    out = []
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        for fn in files:
            if fn.endswith((".md", ".yaml", ".json")):
                out.append(os.path.relpath(os.path.join(root, fn), VAULT))
    return sorted(out)


def collect_gov_rules():
    """_governance/ 规则类文件（main + system-analyst 共用）"""
    gov_base = os.path.join(VAULT, "_governance")
    files = []
    top_excludes = {
        "WinClawAI_白皮书v1.6_修订中", "grace_period.json", "P4_DELIVERY_REPORT.md",
    }
    for fn in sorted(os.listdir(gov_base)):
        fp = os.path.join(gov_base, fn)
        if os.path.isfile(fp) and fn.endswith((".md", ".yaml", ".json")) and fn not in top_excludes:
            files.append(f"_governance/{fn}")
    for f in list_md_files(os.path.join(gov_base, "ADR"), exclude_dirs={"draft"}):
        files.append(f)
    for f in list_md_files(os.path.join(gov_base, "规则")):
        files.append(f)
    for f in list_md_files(os.path.join(gov_base, "specs")):
        files.append(f)
    return sorted(set(files))


def collect_proc_rules():
    """_approved/procurement/02_规则库/ 规则文件（procurement）"""
    pro_base = os.path.join(VAULT, "_approved", "procurement", "02_规则库")
    files = []
    if os.path.exists(pro_base):
        for fn in sorted(os.listdir(pro_base)):
            fp = os.path.join(pro_base, fn)
            if os.path.isfile(fp) and fn.endswith((".md", ".json")):
                files.append(f"_approved/procurement/02_规则库/{fn}")
    return sorted(files)


def build_rule_set(rule_id, path, files):
    return {
        "id": rule_id,
        "path": path,
        "status": "active",
        "algorithm": "sha256",
        "files": [{"path": f, "hash": sha256_file(os.path.join(VAULT, f))} for f in files],
    }


def main():
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S+08:00")
    gov_files = collect_gov_rules()
    pro_files = collect_proc_rules()
    rule_sets = [
        build_rule_set("rule-system-v3.0", "_governance/", gov_files),
        build_rule_set("rule-purchase-v2.1", "_approved/procurement/02_规则库/", pro_files),
        build_rule_set("rule-evolution-v1.0", "_governance/", gov_files),
    ]

    lines = []
    lines.append("# rule_hash_registry.yaml — 规则内容哈希注册表")
    lines.append("# 用途: agent 启动时校验规则文件完整性（防篡改/防意外修改）")
    lines.append("# 维护: 规则文件变更后运行 `uv run python -X utf8 tools/gen_hash_registry.py` 重新生成")
    lines.append(f"version: \"1.0\"")
    lines.append(f"generated_at: \"{now}\"")
    lines.append("rule_sets:")
    for rs in rule_sets:
        lines.append(f"  - id: \"{rs['id']}\"")
        lines.append(f"    path: \"{rs['path']}\"")
        lines.append(f"    status: \"{rs['status']}\"")
        lines.append(f"    algorithm: \"{rs['algorithm']}\"")
        lines.append("    files:")
        for f in rs["files"]:
            lines.append(f"      - path: \"{f['path']}\"")
            lines.append(f"        hash: \"{f['hash']}\"")
    content = "\n".join(lines) + "\n"

    with open(REGISTRY, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"✅ registry 已刷新: {REGISTRY}")
    for rs in rule_sets:
        print(f"   rule_set {rs['id']}: {len(rs['files'])} 个文件")
    print("请 review 后提交 git。")


if __name__ == "__main__":
    main()
