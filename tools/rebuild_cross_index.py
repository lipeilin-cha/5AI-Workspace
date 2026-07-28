#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Rebuild Cross Index (索引重建)
功能：全文索引重建，支持 --full-rebuild, --source, --target。
"""
import os, sys, json, glob
from datetime import datetime

VAULT = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
INDEX_DIR = os.path.join(VAULT, "cross_index")
INDEX_FILE = os.path.join(INDEX_DIR, "index.json")

def build_index(source_dir):
    index = {}
    for md in glob.glob(os.path.join(source_dir, "**/*.md"), recursive=True):
        rel = os.path.relpath(md, VAULT)
        index[rel] = {
            "size": os.path.getsize(md),
            "mtime": datetime.fromtimestamp(os.path.getmtime(md)).isoformat(),
            "keywords": []  # 简化：实际应提取关键词
        }
    return index

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--full-rebuild", action="store_true")
    parser.add_argument("--source", default=os.path.join(VAULT, "_approved"))
    parser.add_argument("--target", default=INDEX_FILE)
    args = parser.parse_args()
    
    print(f"[INDEX] Building index from {args.source}...")
    os.makedirs(os.path.dirname(args.target), exist_ok=True)
    
    index = build_index(args.source)
    with open(args.target, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
    
    print(f"[INDEX] Index built with {len(index)} entries. Saved to {args.target}")

if __name__ == "__main__":
    main()
