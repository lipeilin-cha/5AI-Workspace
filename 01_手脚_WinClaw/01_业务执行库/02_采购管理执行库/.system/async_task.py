# -*- coding: utf-8 -*-
"""Background task execution with completion notification."""
import json, sys, time, subprocess
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
TASK_QUEUE = ROOT / ".system" / "task_queue.json"

def submit_task(command, description, notify=True):
    """Submit a long-running task to background queue."""
    task = {
        "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
        "command": command,
        "description": description,
        "submitted_at": datetime.now().isoformat(),
        "status": "queued",
        "notify": notify
    }
    
    # Load existing queue
    queue = []
    if TASK_QUEUE.exists():
        queue = json.loads(TASK_QUEUE.read_text())
    
    queue.append(task)
    TASK_QUEUE.write_text(json.dumps(queue, ensure_ascii=False, indent=2))
    
    print(f"[async_task] submitted: {description}")
    print(f"[async_task] estimated duration: 10+ seconds")
    return task["id"]

def run_next():
    """Run the next queued task."""
    if not TASK_QUEUE.exists():
        return None
    
    queue = json.loads(TASK_QUEUE.read_text())
    pending = [t for t in queue if t["status"] == "queued"]
    
    if not pending:
        # Clean up completed tasks older than 7 days
        cutoff = datetime.now().timestamp() - 7 * 86400
        queue = [t for t in queue if t["status"] != "completed" or 
                 datetime.fromisoformat(t["submitted_at"]).timestamp() > cutoff]
        TASK_QUEUE.write_text(json.dumps(queue, ensure_ascii=False, indent=2))
        return None
    
    task = pending[0]
    task["status"] = "running"
    task["started_at"] = datetime.now().isoformat()
    TASK_QUEUE.write_text(json.dumps(queue, ensure_ascii=False, indent=2))
    
    print(f"[async_task] running: {task['description']}")
    start = time.time()
    
    try:
        result = subprocess.run(task["command"], shell=True, capture_output=True, text=True, timeout=300)
        task["status"] = "completed" if result.returncode == 0 else "failed"
        task["output"] = result.stdout[:500]
        task["error"] = result.stderr[:500] if result.stderr else None
    except subprocess.TimeoutExpired:
        task["status"] = "timeout"
    except Exception as e:
        task["status"] = "failed"
        task["error"] = str(e)
    
    task["completed_at"] = datetime.now().isoformat()
    task["duration_seconds"] = round(time.time() - start, 1)
    TASK_QUEUE.write_text(json.dumps(queue, ensure_ascii=False, indent=2))
    
    print(f"[async_task] completed: {task['description']} ({task['duration_seconds']}s)")
    return task

def list_tasks():
    """List all tasks."""
    if not TASK_QUEUE.exists():
        print("[async_task] no tasks")
        return
    
    queue = json.loads(TASK_QUEUE.read_text())
    for t in queue[-10:]:
        print(f"  {t['id'][:8]} | {t['status']:10s} | {t['description']}")

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "list"
    if action == "submit":
        submit_task(sys.argv[2], sys.argv[3])
    elif action == "run":
        run_next()
    elif action == "list":
        list_tasks()
    else:
        print("Usage: python async_task.py [submit <cmd> <desc>|run|list]")
