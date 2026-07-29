fpath = r'C:\WinClaw_Vault\WinClaw_知识库合规验收终验清单_v13.ps1'

with open(fpath, 'rb') as f:
    content = f.read().decode('utf-8-sig')

# Check for corrupted MOC path in P.2 section
lines = content.split('\n')
for i, line in enumerate(lines):
    if 'p2Content' in line and 'MOC' in line:
        print(f'Line {i+1}: {repr(line)}')
        # Check for the corrupted emoji character(s)
        # In the pre-fix version, it was the 📜 char which got corrupted
        # Let's find and remove non-ASCII garbage before '治理中枢'
        import re
        # Replace any non-ASCII/garbage prefix before 治理中枢 in the path
        new_line = re.sub(r'(.+治理中枢 MOC\.md")', lambda m: m.group(0), line)
        # Actually, let's just manually fix: remove garbage before 治理中枢
        idx = line.find('治理中枢')
        if idx > 0:
            before = line[:idx]
            after = line[idx:]
            # Find the opening quote for $root
            quote_idx = before.rfind('"')
            if quote_idx >= 0:
                new_line = before[:quote_idx+1] + after
                lines[i] = new_line
                print(f'Fixed -> {repr(new_line)}')
            else:
                print('Could not find opening quote')
        break

content = '\n'.join(lines)
with open(fpath, 'wb') as f:
    f.write(b'\xef\xbb\xbf')
    f.write(content.encode('utf-8'))
print('Done')
