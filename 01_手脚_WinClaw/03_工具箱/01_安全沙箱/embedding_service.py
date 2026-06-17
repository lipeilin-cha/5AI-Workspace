#!/usr/bin/env python3
# embedding_service.py — 向量记忆服务（纯Python关键词索引版）
# 用法: uv run python embedding_service.py index|search "query"

import os, sys, json, re

INDEX_FILE = r"D:\5AI-Workspace\cross_index\cache\keyword_index.json"
LIBRARIES = [
    r"D:\5AI-Workspace\合同管理库",
    r"D:\5AI-Workspace\采购管理库",
    r"D:\5AI-Workspace\投标管理库",
    r"D:\5AI-Workspace\经营分析库",
]

def tokenize(text):
    """中文分词 + 英文分词混合"""
    # 中文：按字符级2-gram + 词级拆分
    tokens = set()
    # 英文/数字词
    for w in re.findall(r'[a-zA-Z0-9_]+', text):
        tokens.add(w.lower())
    # 中文2-gram
    cleaned = re.sub(r'[^\u4e00-\u9fff]', '', text)
    for i in range(len(cleaned)-1):
        tokens.add(cleaned[i:i+2])
    # 单个中文字
    for ch in cleaned:
        tokens.add(ch)
    return list(tokens)

def index_files(force=False):
    os.makedirs(os.path.dirname(INDEX_FILE), exist_ok=True)
    
    if os.path.exists(INDEX_FILE) and not force:
        with open(INDEX_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"[index] Loaded {len(data['docs'])} documents from cache")
        return len(data['docs'])
    
    docs = []
    for lib in LIBRARIES:
        for root, dirs, files in os.walk(lib):
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['tmp','archive','node_modules']]
            for fn in files:
                if fn.endswith('.md'):
                    path = os.path.join(root, fn)
                    try:
                        with open(path, 'r', encoding='utf-8') as f:
                            content = f.read()[:5000]
                    except:
                        continue
                    if len(content) < 50:
                        continue
                    rel = os.path.relpath(path, r"D:\5AI-Workspace")
                    tokens = tokenize(content)
                    docs.append({
                        'id': rel.replace('\\', '/'),
                        'source': rel,
                        'library': rel.split('\\')[0] if '\\' in rel else rel.split('/')[0],
                        'tokens': tokens,
                        'snippet': content[:200]
                    })
    
    data = {'docs': docs, 'count': len(docs), 'updated': __import__('datetime').datetime.now().isoformat()}
    with open(INDEX_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    print(f"[index] Indexed {len(docs)} documents")
    return len(docs)

def search(query, n=5, library=None):
    if not os.path.exists(INDEX_FILE):
        print("[search] No index found. Run 'index' first.")
        return []
    
    with open(INDEX_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    query_tokens = set(tokenize(query))
    if not query_tokens:
        return []
    
    scored = []
    for doc in data['docs']:
        if library and doc['library'] != library:
            continue
        doc_tokens = set(doc['tokens'])
        overlap = len(query_tokens & doc_tokens)
        if overlap > 0:
            # Jaccard-like score + bonus for matching more query tokens
            score = overlap / (len(query_tokens) + len(doc_tokens) - overlap + 1) * (overlap / len(query_tokens))
            scored.append((score, doc))
    
    scored.sort(key=lambda x: x[0], reverse=True)
    
    results = []
    for score, doc in scored[:n]:
        results.append({
            'source': doc['source'],
            'score': round(score, 4),
            'library': doc['library'],
            'snippet': doc['snippet']
        })
    return results

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: index|search <query> [--force] [--lib <name>]")
        sys.exit(1)
    
    action = sys.argv[1]
    if action == 'index':
        force = '--force' in sys.argv
        count = index_files(force=force)
        print(f"Total indexed: {count}")
    elif action == 'search':
        if len(sys.argv) < 3:
            print("Usage: search <query>")
            sys.exit(1)
        query = sys.argv[2]
        lib = None
        if '--lib' in sys.argv:
            idx = sys.argv.index('--lib')
            lib = sys.argv[idx+1] if idx+1 < len(sys.argv) else None
        results = search(query, n=5, library=lib)
        for i, r in enumerate(results):
            print(f"\n--- Result {i+1} ({r['library']}, score={r['score']}) ---")
            print(f"  Source: {r['source']}")
            print(f"  {r['snippet'][:120]}...")
        if not results:
            print("No results found.")
