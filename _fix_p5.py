fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'

with open(fpath, 'rb') as f:
    content = f.read().decode('utf-8-sig')

# Fix P.5: replace the nodes-based count with a flat count
old_p5 = '$p5Obj = $p5Json | ConvertFrom-Json\n$idxCount = if ($p5Obj.nodes) { $p5Obj.nodes.PSObject.Properties.Count } else { 0 }'
new_p5 = '$p5Obj = $p5Json | ConvertFrom-Json\n$idxCount = if ($p5Obj.PSObject.Properties) { ($p5Obj.PSObject.Properties).Count } else { 0 }'

if old_p5 in content:
    content = content.replace(old_p5, new_p5)
    print('P.5 index count logic fixed')
else:
    print('P.5 pattern not found - may have been previously modified')
    # Find the P.5 lines
    for i, line in enumerate(content.split('\n')):
        if 'p5Obj' in line:
            print(f'  L{i+1}: {line.strip()}')

with open(fpath, 'wb') as f:
    f.write(b'\xef\xbb\xbf')
    f.write(content.encode('utf-8'))
print('Done')
