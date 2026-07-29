import sys, os, json, glob
sys.stdout = open(sys.stdout.fileno(), mode='w', encoding='utf-8', buffering=1)

root = os.getcwd()
approved_dir = os.path.join(root, '_approved')

all_files = sorted(glob.glob(os.path.join(approved_dir, '**/*.md'), recursive=True))
print(f'Files in _approved/: {len(all_files)}')

idx = {}
for f in all_files:
    rel = os.path.relpath(f, root)
    idx[rel] = {
        "title": os.path.basename(f).replace('.md', ''),
        "type": "doc",
        "status": "active"
    }

idx_path = os.path.join(root, 'cross_index', 'index.json')
os.makedirs(os.path.dirname(idx_path), exist_ok=True)
with open(idx_path, 'w', encoding='utf-8') as fh:
    json.dump(idx, fh, ensure_ascii=False, indent=2)

with open(idx_path, 'r', encoding='utf-8') as fh:
    verified = json.load(fh)
print(f'Index entries: {len(verified)}')
print(f'Match: {len(verified)} == {len(all_files)}')
