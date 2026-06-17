import os

workspaces = [
    ("主工作区", "D:/4bendiku"),
    ("合同管理库", "D:/4bendiku/合同管理库"),
    ("采购管理库", "D:/4bendiku/采购管理库"),
    ("投标管理库", "D:/4bendiku/投标管理库"),
    ("经营分析库", "D:/4bendiku/经营分析库"),
    ("contract-shadow", "D:/4bendiku/contract-shadow"),
    ("purchase-shadow", "D:/4bendiku/purchase-shadow"),
    ("reality-checker", "D:/4bendiku/reality-checker"),
]

# Directories to skip (depth-0 only for large dirs)
SKIP_DIRS = {".git", "__pycache__", ".venv", "node_modules", ".chroma_db"}

OUT = "D:/4bendiku/cross_index/工作区目录结构快照.md"

lines = []
lines.append("# WinClaw 工作区目录结构快照")
lines.append("")
lines.append("> 生成时间: 2026-06-11 15:25")
lines.append("")

for name, root in workspaces:
    if not os.path.exists(root):
        lines.append("## %s — MISSING" % name)
        continue
    
    lines.append("## %s" % name)
    lines.append("")
    lines.append("```")
    
    def walk(dirpath, prefix="", depth=0, max_depth=4):
        """Generate tree with depth limit"""
        if depth > max_depth or os.path.basename(dirpath) in SKIP_DIRS:
            return
        
        try:
            entries = sorted(os.scandir(dirpath), key=lambda e: (not e.is_dir(), e.name.lower()))
        except PermissionError:
            return
        
        dirs = [e for e in entries if e.is_dir()]
        files = [e for e in entries if e.is_file()]
        
        for i, d in enumerate(dirs):
            is_last = (i == len(dirs) - 1) and (len(files) == 0)
            connector = "└── " if is_last else "├── "
            lines.append(prefix + connector + d.name + "/")
            new_prefix = prefix + ("    " if is_last else "│   ")
            walk(d.path, new_prefix, depth + 1, max_depth)
        
        for i, f in enumerate(files):
            is_last = (i == len(files) - 1)
            connector = "└── " if is_last else "├── "
            lines.append(prefix + connector + f.name)
    
    lines.append(name + "/")
    walk(root)
    lines.append("```")
    lines.append("")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print("Saved to:", OUT)
print("Lines:", len(lines))
