# -*- coding: utf-8 -*-
"""Create/restore RAG knowledge base snapshots."""
import os, sys, json, shutil
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
KB_DIR = ROOT / "knowledge"
SNAPSHOT_DIR = KB_DIR / "snapshots"

def create_snapshot():
    """Create a timestamped snapshot of the knowledge base."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    snap_path = SNAPSHOT_DIR / f"kb_snapshot_{timestamp}"
    snap_path.mkdir(parents=True, exist_ok=True)
    
    file_count = 0
    for f in KB_DIR.rglob("*"):
        if f.is_file() and ".snapshots" not in str(f) and "cache" not in str(f):
            rel = f.relative_to(KB_DIR)
            dest = snap_path / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            file_count += 1
    
    manifest = {"timestamp": timestamp, "file_count": file_count}
    (snap_path / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    print(f"[rag_snapshot] created: {snap_path.name} ({file_count} files)")

def list_snapshots():
    """List all available snapshots."""
    if not SNAPSHOT_DIR.exists():
        print("[rag_snapshot] no snapshots found")
        return
    for d in sorted(SNAPSHOT_DIR.iterdir(), reverse=True):
        if d.is_dir():
            manifest = d / "manifest.json"
            if manifest.exists():
                info = json.loads(manifest.read_text())
                print(f"  {d.name} - {info['file_count']} files - {info['timestamp']}")

def restore_snapshot(snapshot_name):
    """Restore knowledge base from a snapshot."""
    snap_path = SNAPSHOT_DIR / snapshot_name
    if not snap_path.exists():
        print(f"[rag_snapshot] snapshot not found: {snapshot_name}")
        sys.exit(1)
    
    # Clear current KB (keep snapshots dir)
    for item in KB_DIR.iterdir():
        if item.name not in ("snapshots", "cache"):
            if item.is_file():
                item.unlink()
            else:
                shutil.rmtree(item)
    
    # Restore from snapshot
    for f in snap_path.rglob("*"):
        if f.is_file() and f.name != "manifest.json":
            rel = f.relative_to(snap_path)
            dest = KB_DIR / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
    
    print(f"[rag_snapshot] restored: {snapshot_name}")

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "list"
    if action == "create":
        create_snapshot()
    elif action == "list":
        list_snapshots()
    elif action == "restore":
        restore_snapshot(sys.argv[2])
    else:
        print("Usage: python rag_snapshot.py [create|list|restore <name>]")
