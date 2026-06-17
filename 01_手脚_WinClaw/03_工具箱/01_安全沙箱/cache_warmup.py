# cache_warmup.py — 知识库启动预热

import json, os, time
from pathlib import Path

CACHE_DIR = r"D:\5AI-Workspace\.cache"
KB_ROOTS = [
    r"D:\5AI-Workspace\合同管理库\knowledge",
    r"D:\5AI-Workspace\采购管理库\knowledge",
    r"D:\5AI-Workspace\投标管理库\knowledge",
    r"D:\5AI-Workspace\经营分析库\knowledge",
]

def load_qualifications():
    """Load company qualification list"""
    paths = [
        r"D:\5AI-Workspace\投标管理库\knowledge\01_基础库\公司信息.md",
        r"D:\5AI-Workspace\采购管理库\知识库\01_基础库\公司资质与许可清单.md",
    ]
    for p in paths:
        if os.path.exists(p):
            return {"source": p, "size": os.path.getsize(p)}
    return {"source": "not_found"}

def load_kpi_targets():
    """Load KPI targets"""
    p = r"D:\5AI-Workspace\经营分析库\KPI数据\KPI目标值.csv"
    if os.path.exists(p):
        return {"source": p, "size": os.path.getsize(p)}
    return {"source": "not_found"}

def load_supplier_basics():
    """Load supplier basic info"""
    p = r"D:\5AI-Workspace\采购管理库\06_供应商\供应商档案模板.md"
    if os.path.exists(p):
        return {"source": p, "size": os.path.getsize(p)}
    return {"source": "not_found"}

def stat_knowledge_files():
    """Count knowledge files by status"""
    total = 0
    ok = 0
    expired = 0
    for kb in KB_ROOTS:
        if not os.path.exists(kb):
            continue
        for root, dirs, files in os.walk(kb):
            for f in files:
                if f.endswith('.md') or f.endswith('.json') or f.endswith('.csv'):
                    total += 1
                    fp = os.path.join(root, f)
                    mtime = os.path.getmtime(fp)
                    days_ago = (time.time() - mtime) / 86400
                    if days_ago > 90:
                        expired += 1
                    else:
                        ok += 1
    return {"total": total, "ok": ok, "expired": expired}

def main():
    os.makedirs(CACHE_DIR, exist_ok=True)
    
    results = {
        "warmed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "qualifications": load_qualifications(),
        "kpi_targets": load_kpi_targets(),
        "supplier_basics": load_supplier_basics(),
        "knowledge_stats": stat_knowledge_files(),
    }
    
    # Save cache
    cache_file = os.path.join(CACHE_DIR, "warmup.json")
    with open(cache_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"预热完成: {cache_file}")
    print(f"  资质: {results['qualifications']['source']}")
    print(f"  KPI: {results['kpi_targets']['source']}")
    print(f"  供应商: {results['supplier_basics']['source']}")
    print(f"  知识文件: {results['knowledge_stats']['total']} (OK={results['knowledge_stats']['ok']}, EXPIRED={results['knowledge_stats']['expired']})")

if __name__ == '__main__':
    main()
