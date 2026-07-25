# Fix: Move trust_level from after --- into frontmatter
import os, re

root = r'C:\WinClaw_Vault\_approved'
moved = 0
errors = 0

for dirpath, dirs, files in os.walk(root):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Check if trust_level is in frontmatter (between first --- pair)
            m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
            if not m:
                continue
            
            fm = m.group(1)
            if 'trust_level:' in fm:
                continue  # Already in frontmatter
            
            # trust_level is outside frontmatter - move it in
            # Find trust_level after the closing ---
            closing = m.end()
            after = content[closing:]
            
            if 'trust_level:' not in after:
                continue
            
            # Extract trust_level value and remove it from after position
            tl_match = re.search(r'trust_level:\s*(\S+)', after)
            if not tl_match:
                continue
            
            tl_value = tl_match.group(1)
            
            # Remove trust_level from after position
            # Also handle any leading/trailing whitespace and newlines
            tl_pos = after.find('trust_level:')
            if tl_pos >= 0:
                # Remove from trust_level: to end of line
                line_end = after.find('\n', tl_pos)
                if line_end >= 0:
                    after_clean = after[:tl_pos] + after[line_end+1:]
                else:
                    after_clean = after[:tl_pos]
            else:
                after_clean = after
            
            # Insert trust_level into frontmatter
            new_fm = fm + '\ntrust_level: ' + tl_value
            new_content = content[:m.start()] + new_fm + '\n---\n' + after_clean
            
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            moved += 1
            
        except Exception as e:
            errors += 1

print(f'Moved trust_level into frontmatter: {moved} files')
print(f'Errors: {errors}')