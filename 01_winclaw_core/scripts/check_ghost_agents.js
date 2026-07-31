var fs = require('fs');
var c = JSON.parse(fs.readFileSync('C:\\Users\\lipeilin\\AppData\\Roaming\\winclaw\\.openclaw\\openclaw.json', 'utf8'));
var ids = c.agents.list.map(function(a) { return a.id; });

// Check for ghost agents
var ghosts = ids.filter(function(id) {
    return /^agent-\d+$/.test(id);
});

// Check for non-core agents
var coreIds = new Set([
    'main', 'contract', 'procurement', 'bid', 'analysis',
    'winclaw-copilot', 'lingxi-graph', 'winclaw-sys', 'winclaw-sys-fs',
    'system-analyst'
]);
var nonCore = ids.filter(function(id) {
    return !coreIds.has(id);
});

process.stdout.write('Total agents: ' + ids.length + '\n');
process.stdout.write('Agent IDs: ' + ids.join(', ') + '\n');
process.stdout.write('Ghost agents (agent-N): ' + (ghosts.length ? ghosts.join(', ') : 'none') + '\n');
process.stdout.write('Non-core agents: ' + (nonCore.length ? nonCore.join(', ') : 'none') + '\n');

// Check workspace-agent dirs
var fs_extra = require('fs');
var path = require('path');
try {
    var wsDirs = fs_extra.readdirSync('C:\\Users\\lipeilin\\AppData\\Roaming\\winclaw\\.openclaw\\')
        .filter(function(d) { return /^workspace-agent-/.test(d); });
    process.stdout.write('workspace-agent dirs: ' + (wsDirs.length ? wsDirs.join(', ') : 'none') + '\n');
} catch(e) {
    process.stdout.write('workspace-agent dirs: none (error: ' + e.message + ')\n');
}
