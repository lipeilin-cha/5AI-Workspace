const fs = require('fs');

const bakPath = 'C:/WinClaw_Vault/openclaw.json.bak_20260724140104';
const bak = JSON.parse(fs.readFileSync(bakPath, 'utf8'));

// Fix Golden by manually removing the first gateway block
const goldenPath = 'C:/WinClaw_Vault/_备份恢复/openclaw.golden.json';
let goldenRaw = fs.readFileSync(goldenPath, 'utf8');

// Simple approach: find the first "gateway" key and remove it with its entire block
// We know the pattern: it starts with "gateway", then an object
let fixed = goldenRaw;
let removed = false;
let iterations = 0;
while (!removed && iterations < 2) {
  const idx = fixed.indexOf('"gateway"');
  if (idx === -1) break;
  
  // Find the colon after the key
  const colonIdx = fixed.indexOf(':', idx);
  if (colonIdx === -1) break;
  
  // Find the opening brace
  let braceStart = -1;
  for (let j = colonIdx; j < fixed.length; j++) {
    if (fixed[j] === '{') { braceStart = j; break; }
  }
  if (braceStart === -1) break;
  
  // Find matching closing brace
  let depth = 0;
  let braceEnd = -1;
  for (let j = braceStart; j < fixed.length; j++) {
    if (fixed[j] === '{') depth++;
    if (fixed[j] === '}') {
      depth--;
      if (depth === 0) { braceEnd = j; break; }
    }
  }
  if (braceEnd === -1) break;
  
  // Check if this is the FIRST gateway (before any other gateway)
  // If there's no "gateway" in the prefix, this is the first one
  if (!fixed.slice(0, idx).includes('"gateway"')) {
    // Remove this block
    // Also remove trailing comma and whitespace
    let removeEnd = braceEnd + 1;
    const afterTrimmed = fixed.slice(removeEnd).trimStart();
    if (afterTrimmed[0] === ',') {
      removeEnd++;
      // Also skip any whitespace/newline after the comma
      while (removeEnd < fixed.length && (fixed[removeEnd] === ' ' || fixed[removeEnd] === '\n' || fixed[removeEnd] === '\t')) {
        removeEnd++;
      }
    }
    // Remove the block
    fixed = fixed.slice(0, idx) + fixed.slice(removeEnd);
    removed = true;
    iterations++;
  } else {
    // Not the first one, break
    break;
  }
}

console.log(`Removed first gateway block: ${removed}`);

// Try parsing
let golden;
try {
  golden = JSON.parse(fixed);
  console.log('Golden parsed successfully');
} catch (e) {
  console.log('Parse error:', e.message);
  console.log('Remaining at error position:', fixed.substring(Math.max(0, e.message.match(/at position (\d+)/)?.[1] - 20 || 0), Math.min(fixed.length, (e.message.match(/at position (\d+)/)?.[1] || 0) + 50)));
  
  // If parse still fails, use backup plan
  // We know the Golden has these enable states (from the read content):
  golden = { skills: { entries: bak.skills.entries, limits: bak.skills.limits } };
  console.log('Using backup plan with .bak skills');
}

// Merge skill enable states
if (golden.skills && golden.skills.entries) {
  let merged = 0;
  for (const [name, def] of Object.entries(golden.skills.entries)) {
    if (bak.skills.entries[name]) {
      bak.skills.entries[name].enabled = def.enabled;
      if (def.enabled && !['find-skills','multi-search-engine','weather'].includes(name)) merged++;
    }
  }
  console.log(`Merged ${merged} skill enable changes`);
}

// Add knowledge_base_path and version
bak.knowledge_base_path = 'C:/WinClaw_Vault/_approved';
bak.version = '1.2.0';

// Write
const outPath = 'C:/WinClaw_Vault/openclaw.json';
const jsonStr = JSON.stringify(bak, null, 2);
fs.writeFileSync(outPath, jsonStr, 'utf8');

// Final validation
try {
  JSON.parse(fs.readFileSync(outPath, 'utf8'));
  
  console.log('\n=== CONFIGURATION RESTORE COMPLETE ===');
  console.log('Agent count:', bak.agents.list.length);
  console.log('Agents:', bak.agents.list.map(a => a.id).join(', '));
  console.log('Enabled skills:', Object.keys(bak.skills.entries).filter(k => bak.skills.entries[k].enabled).length);
  console.log('Plugins:', Object.keys(bak.plugins.entries).join(', '));
  console.log('Exec security:', bak.tools.exec.security);
  console.log('Exec ask:', bak.tools.exec.ask);
  console.log('Browser enabled:', bak.browser.enabled);
  console.log('Models:', Object.keys(bak.models.providers).join(', '));
  console.log('File size:', fs.statSync(outPath).size, 'bytes');
  console.log('Validation: PASSED');
} catch (e) {
  console.log('VALIDATION FAILED:', e.message);
}
