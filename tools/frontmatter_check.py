import os, re, random, glob
from pathlib import Path

vault = Path("C:/WinClaw_Vault")
approved_kb = vault / "_approved" / "业务知识库"

approved_files = list(approved_kb.rglob("*.md"))
print(f"Total _approved files: {len(approved_files)}")

samples = random.sample(approved_files, min(5, len(approved_files)))
print(f"\n=== Frontmatter check (5 approved samples) ===\n")

valid_types = {"contract", "bid", "analysis", "decision", "rule", "note", "template", "report"}
valid_statuses = {"staging", "approved", "archived", "needs_revision"}
valid_owners = {"main", "contract", "procurement", "bid", "analysis", "system-analyst", "lipeilin"}
required_fields = ["id", "title", "type", "status", "owner", "created", "updated", "tags", "related"]

for f in samples:
    path_str = str(f).replace(str(vault) + "\\", "")
    content = f.read_text(encoding="utf-8")
    
    fm_match = re.search(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if not fm_match:
        print(f"NO_FM  {path_str}")
        print("   No frontmatter found\n")
        continue
    
    fm_text = fm_match.group(1)
    
    # Simple field extraction
    fields_found = {}
    for line in fm_text.split("\n"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            key, val = line.split(":", 1)
            fields_found[key.strip()] = val.strip()
    
    missing = [fld for fld in required_fields if fld not in fields_found]
    if missing:
        print(f"MISSING {path_str}")
        print(f"   Missing: {missing}")
    else:
        issues = []
        ft = fields_found.get("type", "")
        fs = fields_found.get("status", "")
        fo = fields_found.get("owner", "")
        if ft not in valid_types:
            issues.append(f"invalid type: {ft}")
        if fs not in valid_statuses:
            issues.append(f"invalid status: {fs}")
        if fo not in valid_owners:
            issues.append(f"invalid owner: {fo}")
        
        if issues:
            print(f"WARN   {path_str}")
            for i in issues:
                print(f"   {i}")
        else:
            print(f"PASS   {path_str}")
            print(f"   status={fs}, type={ft}, owner={fo}")
    print()

# Also check staging files
staging_kb = vault / "_staging" / "业务知识库"
staging_files = list(staging_kb.rglob("*.md"))
print(f"\nTotal staging files: {len(staging_files)}")

staging_samples = random.sample(staging_files, min(5, len(staging_files)))
print("=== Frontmatter check (5 staging samples) ===\n")

for f in staging_samples:
    path_str = str(f).replace(str(vault) + "\\", "")
    content = f.read_text(encoding="utf-8")
    fm_match = re.search(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if not fm_match:
        print(f"NO_FM  {path_str}")
        print("   No frontmatter found\n")
        continue
    
    fm_text = fm_match.group(1)
    fields_found = {}
    for line in fm_text.split("\n"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            key, val = line.split(":", 1)
            fields_found[key.strip()] = val.strip()
    
    missing = [fld for fld in required_fields if fld not in fields_found]
    if missing:
        print(f"MISSING {path_str}")
        print(f"   Missing: {missing}")
    else:
        issues = []
        ft = fields_found.get("type", "")
        fs = fields_found.get("status", "")
        fo = fields_found.get("owner", "")
        if ft not in valid_types:
            issues.append(f"invalid type: {ft}")
        if fs not in valid_statuses:
            issues.append(f"invalid status: {fs}")
        if fo not in valid_owners:
            issues.append(f"invalid owner: {fo}")
        
        # Staging check: status should be staging or needs_revision
        if fs not in ("staging", "needs_revision"):
            issues.append(f"staging file has status={fs} (expected staging/needs_revision)")
        
        if issues:
            print(f"WARN   {path_str}")
            for i in issues:
                print(f"   {i}")
        else:
            print(f"PASS   {path_str}")
            print(f"   status={fs}, type={ft}, owner={fo}")
    print()
