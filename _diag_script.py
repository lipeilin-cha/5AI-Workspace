fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'

with open(fpath, 'rb') as f:
    raw = f.read()

print('First 4 bytes:', [hex(x) for x in raw[:4]])
print('Has UTF-8 BOM:', raw[:3] == b'\xef\xbb\xbf')

if raw[:2] == b'\xff\xfe':
    content = raw.decode('utf-16-le')
    print('UTF-16 LE detected! Converting to UTF-8 BOM...')
    with open(fpath, 'wb') as f:
        f.write(b'\xef\xbb\xbf')
        f.write(content.encode('utf-8'))
    print('Converted')
elif raw[:3] == b'\xef\xbb\xbf':
    content = raw.decode('utf-8-sig')
    print('Already UTF-8 BOM')
else:
    content = raw.decode('utf-8')
    print('Plain UTF-8')

lines = content.split('\n')
print(f'Total lines: {len(lines)}')
print(f'Line 1: {repr(lines[0][:80])}')

# Check P.2
for i, l in enumerate(lines):
    if 'P.2' in l and 'match' in l:
        print(f'P.2 check L{i+1}: {repr(l[:120])}')

# Check P.5
for i, l in enumerate(lines):
    if 'P.5' in l:
        print(f'P.5 L{i+1}: {repr(l[:120])}')

# Check P.6  
for i, l in enumerate(lines):
    if 'P.6' in l:
        print(f'P.6 L{i+1}: {repr(l[:120])}')
