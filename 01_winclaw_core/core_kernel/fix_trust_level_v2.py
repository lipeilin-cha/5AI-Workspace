# Fix: Move trust_level from AFTER closing --- INTO frontmatter
# CORRECTED v2: preserves opening '---\n' delimiter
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
            
            m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
            if not m:
                continue
            
            fm = m.group(1)
            if 'trust_level:' in fm:
                continue  # Already inside frontmatter
            
            # trust_level is after the closing ---
            after = content[m.end():]
            
            if 'trust_level:' not in after:
                continue
            
            # Remove trust_level line from after position
            tl_pos = after.find('trust_level:')
            line_end = after.find('\n', tl_pos)
            if line_end >= 0:
                after_clean = after[:tl_pos] + after[line_end+1:]
            else:
                after_clean = after[:tl_pos]
            
            # Build new content: opening --- + new frontmatter + closing --- + rest
            new_fm = fm + '\ntrust_level: L1'
            new_content = '---\n' + new_fm + '\n---\n' + after_clean
            
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            moved += 1
            if moved % 100 == 0:
                print(f'Progress: {moved} files...')
            
        except Exception as e:
            errors += 1

print(f'Moved trust_level into frontmatter: {moved}')
print(f'Errors: {errors}')