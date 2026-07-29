fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'

with open(fpath, 'rb') as f:
    data = f.read()

# Find the P.2 line in raw bytes
target = b'p2Content = Get-Content "$root\\_governance\\'
idx = data.find(target)
if idx >= 0:
    # Find the end of this line
    end = data.find(b'\n', idx)
    line = data[idx:end]
    print(f'Line bytes: {line}')
    
    # The emoji 📜 is U+F0 9F 93 9C in UTF-8
    # Look for it in the line
    emoji_bytes = b'\xf0\x9f\x93\x9c'
    if emoji_bytes in line:
        print(f'Found emoji at offset {line.find(emoji_bytes)}')
        # Replace emoji+space with empty
        fixed_line = line.replace(emoji_bytes + b' ', b'')
        print(f'Fixed line: {fixed_line}')
        data = data[:idx] + fixed_line + data[end:]
        
        with open(fpath, 'wb') as f:
            f.write(data)
        print('P.2 fixed: removed emoji from MOC file path')
    else:
        print('No emoji found in line, checking for other garbage...')
        print(f'Hex: {line.hex()}')
else:
    print('Line not found')
