# -*- coding: utf-8 -*-
"""Monitor rule file changes and trigger auto-reload."""
import os, sys, time, json
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

ROOT = Path(__file__).resolve().parent.parent
WATCH_PATTERNS = ["*.md", "*.json"]

class ReloadHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if not event.is_directory:
            path = Path(event.src_path)
            if path.suffix in [".md", ".json"] and path.name.startswith("AGENTS"):
                print(f"[hot_reload] detected change: {path.name}")
                # signal to reload agent
                reload_flag = ROOT / ".system" / "reload.flag"
                reload_flag.write_text(str(time.time()))

def main():
    print("[hot_reload] starting file watcher...")
    observer = Observer()
    observer.schedule(ReloadHandler(), str(ROOT), recursive=True)
    observer.start()
    try:
        while True:
            time.sleep(10)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    main()
