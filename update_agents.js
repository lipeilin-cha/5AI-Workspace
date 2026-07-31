const fs = require('fs');
const path = require('path');

const src = 'C:/WinClaw_Vault/openclaw.json';
const dst = 'C:/WinClaw_Vault/openclaw_tmp.json';

const data = JSON.parse(fs.readFileSync(src, 'utf8'));
const before = data.agents.list.map(a => a.id);
data.agents.list = data.agents.list.filter(a => a.id !== 'agent-7' && a.id !== 'agent-8');
const after = data.agents.list.map(a => a.id);

fs.writeFileSync(dst, JSON.stringify(data, null, 2), 'utf8');

console.log('Before:', before.join(', '));
console.log('After:', after.join(', '));
console.log('Removed:', before.filter(id => !after.includes(id)).join(', '));
