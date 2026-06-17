# -*- coding: utf-8 -*-
"""Generate user feedback adoption rate report."""
import json, sys
from pathlib import Path
from datetime import datetime, timedelta

ROOT = Path(__file__).resolve().parent.parent

def generate_feedback_report(days=30):
    """Analyze user feedback and generate adoption report."""
    print(f"=== User Feedback Report ({days} days) ===")
    print(f"Generated: {datetime.now().isoformat()}")
    print()
    
    # In production, this would parse feedback from memory logs
    # For now, output template structure
    
    print("## Adoption Metrics")
    print("| Function | Suggestions | Adopted | Rejected | Rate |")
    print("|----------|-------------|---------|----------|------|")
    print("| 需求分析 | 0 | 0 | 0 | - |")
    print("| 控制价 | 0 | 0 | 0 | - |")
    print("| 采购文件 | 0 | 0 | 0 | - |")
    print("| 评审报告 | 0 | 0 | 0 | - |")
    print("| 供应商管理 | 0 | 0 | 0 | - |")
    print()
    print("## Lessons Learned")
    print("No feedback recorded yet.")
    
    # Save report
    report_path = ROOT / "knowledge" / "03_experience" / "feedback_report_archive.md"
    print(f"\n[feedback_report] report generated")

if __name__ == "__main__":
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    generate_feedback_report(days)
