var fs = require('fs');
var c = JSON.parse(fs.readFileSync('C:\\Users\\lipeilin\\AppData\\Roaming\\winclaw\\.openclaw\\openclaw.json', 'utf8'));
var ids = c.agents.list.map(function(a) { return a.id; });

console.log('=== 当前配置状态 ===');
console.log('Total agents:', ids.length);
console.log('Agent IDs:', ids.join(', '));

// 1. 检查 ghost agent (agent-N pattern)
var ghosts = ids.filter(function(id) {
    return /^agent-\d+$/.test(id);
});

// 2. 检查非核心 agent
var coreIds = new Set([
    'main', 'contract', 'procurement', 'bid', 'analysis',
    'winclaw-copilot', 'lingxi-graph', 'winclaw-sys', 'winclaw-sys-fs',
    'system-analyst'
]);
var nonCore = ids.filter(function(id) {
    return !coreIds.has(id);
});

console.log('\nGhost agents (agent-N):', ghosts.length ? ghosts.join(', ') : 'none');
console.log('Non-core agents:', nonCore.length ? nonCore.join(', ') : 'none');

// 3. 清理
var cleaned = c.agents.list.filter(function(a) {
    return !/^agent-\d+$/.test(a.id);
});
c.agents.list = cleaned;

console.log('\n=== 清理后 ===');
console.log('Agent IDs:', c.agents.list.map(function(a) { return a.id; }).join(', '));

// 写入
fs.writeFileSync('C:\\Users\\lipeilin\\AppData\\Roaming\\winclaw\\.openclaw\\openclaw.json', JSON.stringify(c, null, 2));
console.log('配置已更新');

// 检查 workspace-agent 目录
var path = require('path');
try {
    var entries = fs.readdirSync('C:\\Users\\lipeilin\\AppData\\Roaming\\winclaw\\.openclaw\\');
    var wsDirs = entries.filter(function(d) { return /^workspace-agent-/.test(d); });
    console.log('\nworkspace-agent 目录:', wsDirs.length ? wsDirs.join(', ') : 'none (已清理)');
} catch(e) {
    console.log('workspace-agent 检查失败:', e.message);
}
