# -*- coding: utf-8 -*-
"""Generate audit reports from audit.log."""
import json, sys
from pathlib import Path
from datetime import datetime, timedelta

ROOT = Path(__file__).resolve().parent.parent
AUDIT_LOG = ROOT.parent / "cross_index" / "audit.log"

def parse_audit_log(days=30):
    """Parse audit log entries within the given time range."""
    if not AUDIT_LOG.exists():
        print("[audit_viewer] no audit log found")
        return []
    
    cutoff = datetime.now() - timedelta(days=days)
    entries = []
    
    with open(AUDIT_LOG) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
                ts = datetime.fromisoformat(entry.get("timestamp", ""))
                if ts >= cutoff:
                    entries.append(entry)
            except (json.JSONDecodeError, ValueError):
                # Skip non-JSON lines (plain text audit entries)
                entries.append({"raw": line})
    
    return entries

def generate_report(days=30):
    entries = parse_audit_log(days)
    
    success = sum(1 for e in entries if e.get("status") == "success")
    failed = sum(1 for e in entries if e.get("status") != "success")
    
    print(f"=== Audit Report (last {days} days) ===")
    print(f"Total operations: {len(entries)}")
    print(f"Success: {success}, Failed: {failed}")
    print(f"Success rate: {success/len(entries)*100:.1f}%" if entries else "No data")
    
    # Group by action
    actions = {}
    for e in entries:
        action = e.get("action", e.get("raw", "unknown"))
        actions[action] = actions.get(action, 0) + 1
    
    print("\nTop Actions:")
    for action, count in sorted(actions.items(), key=lambda x: -x[1])[:10]:
        print(f"  {action}: {count}")
    
    return entries

if __name__ == "__main__":
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    if sys.argv[1] == "--month" and sys.argv[2] == "last":
        days = 30
    generate_report(days)
