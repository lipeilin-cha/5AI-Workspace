fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'

with open(fpath, 'rb') as f:
    content = f.read().decode('utf-8-sig')

lines = content.split('\n')
for i, line in enumerate(lines):
    if 'p5Obj' in line and 'nodes' in line:
        print(f'L{i+1}: {line.strip()}')
        lines[i] = line.replace(
            'if ($p5Obj.nodes) { $p5Obj.nodes.PSObject.Properties.Count }',
            'if ($p5Obj.PSObject.Properties) { ($p5Obj.PSObject.Properties).Count }'
        )
        print(f'  -> Fixed')
    if 'p5Obj = $p5Json' in line:
        print(f'L{i+1}: {line.strip()}')

content = '\n'.join(lines)
with open(fpath, 'wb') as f:
    f.write(b'\xef\xbb\xbf')
    f.write(content.encode('utf-8'))
print('Done')
