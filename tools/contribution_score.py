#!/usr/bin/env python3
"""WinClaw v1.5 - Contribution Score (五维贡献度评分)
功能：每次被引用+1分，每月28日归一化
"""

import json, os, sys
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
SCORE_FILE = os.path.join(WINCLAW_HOME, "cross_index", "contribution_scores.json")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "contribution.log")

DEFAULT_SCORES = {
    "nodes": {},
    "last_normalized": None,
    "total_references": 0
}

def load_scores():
    if os.path.exists(SCORE_FILE):
        with open(SCORE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return dict(DEFAULT_SCORES)

def save_scores(scores):
    os.makedirs(os.path.dirname(SCORE_FILE), exist_ok=True)
    with open(SCORE_FILE, "w", encoding="utf-8") as f:
        json.dump(scores, f, ensure_ascii=False, indent=2)

def increment(node_id, count=1):
    scores = load_scores()
    if node_id not in scores["nodes"]:
        scores["nodes"][node_id] = {"score": 0, "first_ref": datetime.now().isoformat()}
    scores["nodes"][node_id]["score"] += count
    scores["nodes"][node_id]["last_ref"] = datetime.now().isoformat()
    scores["total_references"] += count
    save_scores(scores)
    _log(f"INCREMENT {node_id}: +{count} (total: {scores['nodes'][node_id]['score']})")
    return scores["nodes"][node_id]["score"]

def normalize():
    """每月28日归一化：所有分数按 max_score 归一化为 0-100"""
    scores = load_scores()
    if not scores["nodes"]:
        return
    max_score = max(n["score"] for n in scores["nodes"].values())
    if max_score == 0:
        return
    for node_id in scores["nodes"]:
        scores["nodes"][node_id]["score"] = round(
            (scores["nodes"][node_id]["score"] / max_score) * 100, 2
        )
    scores["last_normalized"] = datetime.now().isoformat()
    save_scores(scores)
    _log(f"NORMALIZE: {len(scores['nodes'])} nodes normalized (max={max_score})")

def stats():
    scores = load_scores()
    total = len(scores["nodes"])
    active = sum(1 for n in scores["nodes"].values() if n["score"] > 0)
    print(f"  Total nodes tracked: {total}")
    print(f"  Active nodes (score>0): {active}")
    print(f"  Total references: {scores['total_references']}")
    print(f"  Last normalized: {scores.get('last_normalized', 'never')}")
    top = sorted(scores["nodes"].items(), key=lambda x: x[1]["score"], reverse=True)[:10]
    if top:
        print(f"  Top 10 nodes:")
        for nid, data in top:
            print(f"    {nid}: {data['score']} pts")
    return scores

def _log(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "increment" and len(sys.argv) > 2:
            count = int(sys.argv[3]) if len(sys.argv) > 3 else 1
            increment(sys.argv[2], count)
        elif cmd == "normalize":
            normalize()
        elif cmd == "stats":
            stats()
        else:
            print(f"Usage: {sys.argv[0]} <increment|normalize|stats> [node_id] [count]")
    else:
        stats()
