#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Knowledge Health Check (Final Fixed)
修复：修正统计阶段的变量作用域问题。
"""
import os, sys, json, re
from datetime import datetime
from collections import defaultdict, Counter

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
APPROVED = os.path.join(VAULT, "_approved")
REPORT = os.path.join(VAULT, "logs", "knowledge_health.json")

STRICT_DOMAINS = {"contract_mgmt"}
LOOSE_DOMAINS = {"bidding", "procurement", "finance"}

TYPE_ALIASES = {
    "reg": "reg", "rule": "reg",
    "doc": "document", "document": "document",
    "template": "template", "模板": "template",
    "sop": "sop", "case": "case", "entity": "entity"
}

def read_file_text(filepath):
    try:
        with open(filepath, "rb") as f: raw = f.read()
        if raw.startswith(b"\xef\xbb\xbf"): return raw[3:].decode("utf-8"), "utf-8-sig"
        try: return raw.decode("utf-8"), "utf-8"
        except: pass
        try: return raw.decode("gbk"), "gbk"
        except: pass
        return raw.decode("latin-1"), "latin-1"
    except: return "", "read_error"

def normalize_type(t):
    if not t: return None
    return TYPE_ALIASES.get(str(t).strip(), str(t).strip())

def parse_frontmatter(content):
    if not content.startswith("---"): return None
    try:
        end = content.index("---", 3)
        fm_text = content[3:end].strip()
    except ValueError: return None
    fm = {}
    for line in fm_text.split("\n"):
        line = line.strip()
        if not line or line.startswith("#"): continue
        m = re.match(r'(\w[\w_]*)\s*:\s*(.*)', line)
        if not m: continue
        key, val = m.group(1), m.group(2).strip().strip('"').strip("'")
        if val.startswith("[") and val.endswith("]"):
            items = val[1:-1].split(",")
            fm[key] = [i.strip().strip('"').strip("'") for i in items if i.strip()]
        else: fm[key] = val
    return fm

def get_domain_from_path(filepath):
    rel = filepath.replace(APPROVED + os.sep, "")
    parts = rel.split(os.sep)
    if parts and parts[0] in STRICT_DOMAINS | LOOSE_DOMAINS: return parts[0]
    return "unknown"

def check_file(filepath):
    rel_path = filepath.replace(APPROVED + os.sep, "").replace(os.sep, "/")
    res = {"path": rel_path, "has_fm": False, "errors": [], "warnings": [], "fm": {}, "encoding": "?"}
    
    content, enc = read_file_text(filepath)
    res["encoding"] = enc
    if not content: return res
    
    fm = parse_frontmatter(content)
    if not fm: res["errors"].append("Missing Frontmatter"); return res
    
    res["has_fm"] = True
    res["fm"] = fm
    if "type" in fm: fm["type"] = normalize_type(fm["type"])

    if fm.get("type") == "redirect" or "superseded_by" in fm or "redirect" in rel_path.lower():
        return res

    domain_path = get_domain_from_path(filepath)
    is_strict = domain_path in STRICT_DOMAINS

    if "id" not in fm or not fm["id"]: res["errors"].append("Missing: id")
    if "type" not in fm or not fm["type"]: res["errors"].append("Missing: type")

    fm_domain = fm.get("domain")
    fm_category = fm.get("category")
    if fm_domain: pass
    elif fm_category: fm["domain"] = fm_category
    elif domain_path != "unknown":
        if not is_strict: fm["domain"] = domain_path
        else: res["errors"].append(f"Missing: domain (strict={domain_path})")
    else: res["errors"].append("Missing: domain (cannot infer)")

    if is_strict:
        if "trust_level" not in fm or not fm["trust_level"]:
            res["errors"].append("Missing: trust_level (strict)")
    elif "trust_level" not in fm: fm["trust_level"] = "L0"

    if "effective_date" not in fm: res["warnings"].append("Missing: effective_date")
    return res

def main():
    print("[HEALTH] Scanning (Final Fixed Mode)...")
    all_files = []
    for r, _, fs in os.walk(APPROVED):
        for f in fs:
            if f.endswith(".md"): all_files.append(os.path.join(r, f))
    
    results = [check_file(fp) for fp in all_files]
    total = len(results)
    has_fm = sum(1 for r in results if r["has_fm"])
    compliant = sum(1 for r in results if r["has_fm"] and not r["errors"])

    enc_counter = Counter(r["encoding"] for r in results)
    type_c = Counter(); domain_c = Counter(); trust_c = Counter()
    strong = weak = broken = 0
    
    for r in results:
        fm = r["fm"]
        if "type" in fm: type_c[fm["type"]] += 1
        if "domain" in fm: domain_c[fm["domain"]] += 1
        if "trust_level" in fm: trust_c[str(fm["trust_level"])] += 1
        
        # ===== 核心修正：统计逻辑 =====
        if "relates" in fm and fm["relates"]:
            # 判断当前文件是否为附件（附件不产生出链统计）
            current_filename = os.path.basename(r["path"])
            if current_filename.startswith(("附件", "附表", "redirect")):
                continue 
            
            # 统计强弱链接
            if fm.get("relates_strength") == "weak":
                weak += len(fm["relates"])
            else:
                strong += len(fm["relates"])
            
            # 检查链接是否有效
            for target in fm["relates"]:
                tc = target.strip('"').strip("'")
                # 构建候选路径
                candidate_abs = os.path.join(APPROVED, tc.replace("/", os.sep))
                candidate_rel = os.path.join(os.path.dirname(r["path"]), tc.replace("/", os.sep))
                
                if not os.path.exists(candidate_abs) and not os.path.exists(candidate_rel):
                    # 如果目标文件不是附件，才记为断链
                    target_basename = os.path.basename(tc)
                    if not target_basename.startswith(("附件", "附表")):
                        broken += 1
                        r["warnings"].append(f"Broken relates: {tc}")
        # ============================

    report = {
        "timestamp": datetime.now().isoformat(),
        "total_files": total,
        "files_with_fm": has_fm,
        "compliance_rate": round(compliant/total*100, 2) if total else 0,
        "encodings": dict(enc_counter),
        "types": dict(type_c), "domains": dict(domain_c), "trust": dict(trust_c),
        "connectivity": {"strong": strong, "weak": weak, "broken": broken},
        "error_summary": dict(Counter(e for r in results for e in r["errors"])),
        "samples": {
            "errors": [{"path": r["path"], "errs": r["errors"]} for r in results if r["errors"]][:10],
            "warnings": [{"path": r["path"], "warns": r["warnings"]} for r in results if r["warnings"]][:10]
        }
    }
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as f: json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"\n=== WinClaw Health Report (Fixed) ===")
    print(f"  Total:           {total}")
    print(f"  With Frontmatter: {has_fm} ({has_fm/total*100:.1f}%)")
    print(f"  Compliant:        {compliant} ({report['compliance_rate']}%)")
    print(f"\n--- Connectivity (Attachments Filtered) ---")
    print(f"  Strong: {strong}  Weak: {weak}")
    print(f"  🔴 Broken (Real): {broken}")
    print(f"\n📄 Report: {REPORT}")

if __name__ == "__main__":
    main()
