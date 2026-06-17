# -*- coding: utf-8 -*-
"""Collect function call metrics and write to SQLite database."""
import sqlite3, json, sys, time
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / ".system" / "metrics.db"

def init_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            function_name TEXT NOT NULL,
            start_time TEXT,
            status TEXT,
            duration_ms INTEGER,
            user TEXT DEFAULT 'system'
        )
    """)
    conn.commit()
    return conn

def record_metric(function_name, status, duration_ms, user="系统"):
    conn = init_db()
    conn.execute(
        "INSERT INTO metrics (timestamp, function_name, status, duration_ms, user) VALUES (?, ?, ?, ?, ?)",
        (datetime.now().isoformat(), function_name, status, duration_ms, user)
    )
    conn.commit()
    conn.close()
    print(f"[collect_metrics] recorded: {function_name} {status} ({duration_ms}ms)")

def query_metrics(function_name=None, days=30):
    conn = init_db()
    query = "SELECT function_name, status, COUNT(*), AVG(duration_ms) FROM metrics WHERE timestamp >= date('now', ?) "
    params = [f"-{days} days"]
    if function_name:
        query += "AND function_name = ? "
        params.append(function_name)
    query += "GROUP BY function_name, status ORDER BY function_name"
    
    rows = conn.execute(query, params).fetchall()
    conn.close()
    
    print(f"[collect_metrics] last {days} days:")
    for row in rows:
        print(f"  {row[0]:30s} {row[1]:10s} count={row[2]:4d} avg={row[3]:.0f}ms")
    return rows

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "query"
    if action == "record":
        record_metric(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    elif action == "query":
        fn = sys.argv[2] if len(sys.argv) > 2 else None
        query_metrics(fn)
    else:
        print("Usage: python collect_metrics.py [record fn status ms|query [fn]]")
