# -*- coding: utf-8 -*-
"""Manage undo snapshots for write operations."""
import json, sys, shutil, os
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
UNDO_LOG = ROOT / ".system" / "undo_log.json"

def record_undo(file_path):
    """Save a snapshot of the file before modification."""
    fp = Path(file_path)
    if not fp.exists():
        return None
    
    timestamp = datetime.now().isoformat()
    snapshot_dir = ROOT / ".system" / "undo_snapshots"
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    
    snap_name = f"{fp.stem}_{timestamp.replace(':', '-').replace('.', '-')}{fp.suffix}"
    snap_path = snapshot_dir / snap_name
    shutil.copy2(fp, snap_path)
    
    # Update undo log
    log = []
    if UNDO_LOG.exists():
        log = json.loads(UNDO_LOG.read_text())
    
    log.append({
        "timestamp": timestamp,
        "original": str(fp),
        "snapshot": str(snap_path)
    })
    
    # Keep only last 50 entries
    if len(log) > 50:
        old_entries = log[:-50]
        log = log[-50:]
        for old in old_entries:
            old_snap = Path(old["snapshot"])
            if old_snap.exists():
                old_snap.unlink()
    
    UNDO_LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2))
    print(f"[undo_manager] recorded snapshot for: {fp.name}")
    return snap_path

def undo_last():
    """Restore the most recent file snapshot."""
    if not UNDO_LOG.exists():
        print("[undo_manager] nothing to undo")
        return False
    
    log = json.loads(UNDO_LOG.read_text())
    if not log:
        print("[undo_manager] nothing to undo")
        return False
    
    last = log.pop()
    original = Path(last["original"])
    snapshot = Path(last["snapshot"])
    
    if not snapshot.exists():
        print(f"[undo_manager] snapshot missing: {snapshot}")
        UNDO_LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2))
        return False
    
    shutil.copy2(snapshot, original)
    UNDO_LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2))
    print(f"[undo_manager] restored: {original.name} from {last['timestamp']}")
    return True

def list_undos():
    """List recent undo entries."""
    if not UNDO_LOG.exists():
        print("[undo_manager] no undo history")
        return
    
    log = json.loads(UNDO_LOG.read_text())
    for i, entry in enumerate(log[-10:], 1):
        print(f"  {i}. {Path(entry['original']).name} - {entry['timestamp']}")

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "list"
    if action == "record":
        record_undo(sys.argv[2])
    elif action == "undo":
        undo_last()
    elif action == "list":
        list_undos()
    else:
        print("Usage: python undo_manager.py [record <path>|undo|list]")
