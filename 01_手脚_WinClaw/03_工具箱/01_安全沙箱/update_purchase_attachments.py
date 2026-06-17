import json
import sys
import os

# File paths to check and mount
files_to_check = [
    ("KNOWLEDGE.md", r"D:\5AI-Workspace\采购管理库\KNOWLEDGE.md"),
    ("供应商评估标准", r"D:\5AI-Workspace\采购管理库\knowledge\02_规则库\供应商评估标准.md"),
    ("动态比价权重模型", r"D:\5AI-Workspace\采购管理库\knowledge\02_规则库\动态比价权重模型.md"),
    ("五阶段SOP", r"D:\5AI-Workspace\采购管理库\knowledge\01_基础库\五阶段采购流程SOP.md"),
    ("金额阈值", r"D:\5AI-Workspace\采购管理库\knowledge\02_规则库\金额阈值与审批路径.md"),
    ("合规红线手册", r"D:\5AI-Workspace\采购管理库\knowledge\02_规则库\法规库\采购合规红线手册.md"),
    ("采购品类编码", r"D:\5AI-Workspace\采购管理库\knowledge\01_基础库\采购品类编码.md"),
    ("供应商分级体系", r"D:\5AI-Workspace\采购管理库\knowledge\01_基础库\供应商分级体系.md"),
]

# Read the JSON file (try multiple encodings)
json_path = r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json"

for enc in ["utf-8", "gbk", "gb2312", "utf-16"]:
    try:
        with open(json_path, "r", encoding=enc) as f:
            data = json.load(f)
        print(f"Read JSON with encoding: {enc}")
        break
    except Exception as e:
        print(f"Encoding {enc} failed: {e}")
        continue
else:
    print("FATAL: Could not read JSON file")
    sys.exit(1)

# Ensure purchase agent exists
agents_list = data.get("agents", {}).get("list", [])
purchase_agent = None
for agent in agents_list:
    if agent.get("id") == "purchase":
        purchase_agent = agent
        break

if not purchase_agent:
    print("ERROR: purchase agent not found!")
    sys.exit(1)

# Check which files exist and build attachments
existing_attachments = {}
if "attachments" in purchase_agent:
    existing_attachments = purchase_agent["attachments"]

new_attachments = {}
for name, path in files_to_check:
    exists = os.path.exists(path)
    status = "EXISTS" if exists else "MISSING"
    print(f"  Check: {name} -> {path} [{status}]")
    if exists:
        # Determine type based on path
        if name == "KNOWLEDGE.md":
            atype = "knowledge_index"
        elif "法规" in path or "红线" in name:
            atype = "compliance_rule"
        elif "评估" in name or "考核" in name:
            atype = "evaluation_standard"
        elif "流程" in name or "SOP" in name:
            atype = "process_sop"
        elif "阈值" in name or "审批" in name:
            atype = "approval_rule"
        elif "分级" in name:
            atype = "classification_standard"
        elif "品类" in name or "编码" in name:
            atype = "category_code"
        elif "权重" in name or "比价" in name:
            atype = "pricing_model"
        else:
            atype = "knowledge_file"
        
        new_attachments[name] = {
            "path": path,
            "type": atype
        }

# Preserve existing attachments that are not being replaced
for k, v in existing_attachments.items():
    if k not in new_attachments:
        new_attachments[k] = v

# Update the purchase agent's attachments
purchase_agent["attachments"] = new_attachments

# Count
total = len(new_attachments)
print(f"\nTotal attachments for purchase agent: {total}")
print(f"New attachments added: {len(new_attachments) - len(existing_attachments)}")

# Write back
output_path = json_path
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"\nUpdated {output_path} successfully")
