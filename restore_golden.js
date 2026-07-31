const fs = require('fs');
const path = require('path');

const goldenPath = 'C:/WinClaw_Vault/_备份恢复/openclaw.golden.json';
const outPath = 'C:/WinClaw_Vault/openclaw.json';

// Golden has duplicate "gateway" key. Node's JSON.parse will keep the last one.
// We need to fix this manually by parsing the raw text.
let raw = fs.readFileSync(goldenPath, 'utf8');

// Fix duplicate gateway: keep only the last occurrence
// Find all "gateway" keys and remove all but the last
const gatewayMatches = [...raw.matchAll(/"gateway"\s*:/g)];
if (gatewayMatches.length > 1) {
  // Remove all gateway keys except the last one
  let fixed = raw;
  // We'll do this by splitting and reconstructing
  // Find positions of all gateway keys
  const positions = gatewayMatches.map(m => m.index);
  // Remove all except the last
  for (let i = 0; i < positions.length - 1; i++) {
    // Find the end of this gateway object (matching braces)
    const start = positions[i];
    const colonPos = start + '"gateway"'.length;
    const colonStr = '"gateway":';
    // Find the matching brace
    let braceStart = raw.indexOf('{', start);
    if (braceStart === -1) continue;
    let depth = 0;
    let braceEnd = braceStart;
    for (let j = braceStart; j < raw.length; j++) {
      if (raw[j] === '{') depth++;
      if (raw[j] === '}') depth--;
      if (depth === 0) {
        braceEnd = j;
        break;
      }
    }
    fixed = fixed.slice(0, start) + fixed.slice(braceEnd + 1);
  }
  raw = fixed;
}

const data = JSON.parse(raw);

// Remove ghost agents
data.agents.list = data.agents.list.filter(a => a.id !== 'agent-7' && a.id !== 'agent-8');

// Write the fixed file
fs.writeFileSync(outPath, JSON.stringify(data, null, 2), 'utf8');

console.log('Restored successfully!');
console.log('Remaining agents:', data.agents.list.map(a => a.id).join(', '));
console.log('File size:', fs.statSync(outPath).size, 'bytes');
