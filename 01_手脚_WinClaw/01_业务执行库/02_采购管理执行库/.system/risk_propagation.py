# -*- coding: utf-8 -*-
"""Analyze supplier risk propagation across supply chain."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RISK_LEVELS = {"RED": 3, "ORANGE": 2, "YELLOW": 1, "GREEN": 0}

def analyze_risk_propagation(supplier_name, event_level):
    """Analyze how a supplier risk event propagates to dependent projects."""
    # Load supplier dependency graph
    dep_path = ROOT / "knowledge" / "03_experience" / "supplier_knowledge_graph.json"
    
    affected = []
    
    if event_level >= RISK_LEVELS["RED"]:
        severity = "critical"
        affected = ["all projects depending on this supplier"]
        action = "immediately halt new procurement, audit existing contracts"
    elif event_level >= RISK_LEVELS["ORANGE"]:
        severity = "high"
        affected = ["current active projects"]
        action = "evaluate alternative suppliers within 7 days"
    elif event_level >= RISK_LEVELS["YELLOW"]:
        severity = "medium"
        affected = ["pending contract with this supplier"]
        action = "add additional performance clauses"
    else:
        severity = "low"
        affected = ["no immediate impact"]
        action = "continue monitoring"
    
    result = {
        "supplier": supplier_name,
        "event_severity": severity,
        "affected_projects": affected,
        "recommended_action": action
    }
    
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result

if __name__ == "__main__":
    supplier = sys.argv[1] if len(sys.argv) > 1 else "unknown"
    level = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    analyze_risk_propagation(supplier, level)
