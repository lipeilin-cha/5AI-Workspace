
def compute_similarity(text1, text2):
    """
    生产级相似度算法（§3.7.4-1 落地版）
    基于 difflib.SequenceMatcher，适合文档标题/短文本相似度检测
    特性：
    1. 无额外依赖（Python标准库）
    2. 预处理：去空格、转小写、过滤特殊字符
    3. 返回：0.0~1.0 的相似度得分
    """
    from difflib import SequenceMatcher
    import re
    
    if not text1 or not text2:
        return 0.0
    
    # 预处理：统一格式，提升匹配准确率
    def normalize(t):
        t = t.strip().lower()
        t = re.sub(r'[^\w\s]', '', t)  # 过滤标点
        t = re.sub(r'\s+', ' ', t)      # 合并空格
        return t
    
    t1_norm = normalize(text1)
    t2_norm = normalize(text2)
    
    if not t1_norm or not t2_norm:
        return 0.0
    
    # 计算相似度（ratio方法返回0~1的浮点数）
    return SequenceMatcher(None, t1_norm, t2_norm).ratio()

def detect_similar_notes(vault_path, threshold=0.85):
    """
    扫描Vault内相似文档（§3.7.4-1 核心功能）
    threshold: 相似度阈值（默认0.85，可根据业务调整）
    """
    import os, json
    from datetime import datetime
    
    log_path = os.path.join(vault_path, "logs", "sync_notes.log")
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    
    def log(msg):
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now().isoformat()}] {msg}\n")
    
    similar_pairs = []
    md_files = []
    
    # 收集所有md文件
    for root, dirs, files in os.walk(vault_path):
        if any(exclude in root for exclude in ['.git', '_metrics', 'logs', 'cross_index', '_archive']):
            continue
        for f in files:
            if f.endswith('.md') and os.path.getsize(os.path.join(root, f)) > 0:
                md_files.append(os.path.join(root, f))
    
    log(f"Scanning {len(md_files)} files for similarity (threshold={threshold})")
    
    # 两两比较（优化：只比较同目录文件，减少计算量）
    for i in range(len(md_files)):
        for j in range(i + 1, len(md_files)):
            f1, f2 = md_files[i], md_files[j]
            # 只比较同目录文件（降低误报率）
            if os.path.dirname(f1) != os.path.dirname(f2):
                continue
            try:
                content1 = open(f1, encoding="utf-8", errors="ignore").read(1000)  # 只读前1000字符
                content2 = open(f2, encoding="utf-8", errors="ignore").read(1000)
                sim = compute_similarity(content1, content2)
                if sim >= threshold:
                    rel_f1 = os.path.relpath(f1, vault_path)
                    rel_f2 = os.path.relpath(f2, vault_path)
                    similar_pairs.append((rel_f1, rel_f2, sim))
                    log(f"Similar pair found: {rel_f1} <-> {rel_f2} (sim={sim:.2f})")
            except Exception as e:
                log(f"Error comparing {f1} and {f2}: {e}")
    
    log(f"Found {len(similar_pairs)} similar pairs")
    return similar_pairs
