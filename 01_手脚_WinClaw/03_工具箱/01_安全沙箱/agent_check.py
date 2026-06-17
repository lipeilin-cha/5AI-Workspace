# -*- coding: utf-8 -*-
"""
智能体配置完整性检查方案 v1.0
用途：一键检查 OpenClaw 智能体的 7 大维度配置完整性
用法：uv run python agent_check.py [agent_id]
示例：uv run python agent_check.py contract
"""

import json, os, sys, glob
from datetime import datetime, timedelta

OPENCLAW_JSON = r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json'

# ============================================================
# 7 大维度检查项
# ============================================================

def load_config():
    with open(OPENCLAW_JSON, 'r', encoding='utf-8') as f:
        return json.load(f)

def find_agent(cfg, agent_id):
    for a in cfg['agents']['list']:
        if a['id'] == agent_id:
            return a
    return None

def check_dim1_soul(agent, workspace):
    """维度1：角色与职责 (SOUL.md)"""
    results = []
    soul_path = os.path.join(workspace, 'SOUL.md')
    
    if not os.path.exists(soul_path):
        results.append(('SOUL.md 文件', 'MISSING', 'RED'))
        return results
    
    with open(soul_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = {
        '核心身份定义': any(kw in content for kw in ['身份', '定位', '智能体']),
        '职责清单': '核心职责' in content or '职责' in content,
        '工作红线': '红线' in content or '禁止' in content,
        '输出格式规范': '输出' in content or '格式' in content,
        '文档输出规则': 'docx' in content.lower() or '文档输出' in content,
        '业务线映射': any(kw in content for kw in ['合同', '采购', '投标', '经营']),
    }
    
    for check, passed in checks.items():
        status = 'OK' if passed else 'MISSING'
        color = 'GREEN' if passed else 'RED'
        results.append(('SOUL.md - {}'.format(check), status, color))
    
    return results

def check_dim2_user(workspace):
    """维度2：用户画像 (USER.md)"""
    results = []
    user_path = os.path.join(workspace, 'USER.md')
    
    if not os.path.exists(user_path):
        results.append(('USER.md 文件', 'MISSING', 'RED'))
        return results
    
    with open(user_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = {
        '基本信息（称呼/身份）': any(kw in content for kw in ['老板', '身份', '负责人']),
        '工作偏好': '偏好' in content,
        '输出风格': '表格' in content or '清单' in content,
        '每日关注点': '每日关注' in content or '早上' in content,
    }
    
    for check, passed in checks.items():
        status = 'OK' if passed else 'MISSING'
        color = 'GREEN' if passed else 'YELLOW'
        results.append(('USER.md - {}'.format(check), status, color))
    
    return results

def check_dim3_memory(workspace, agent_id):
    """维度3：记忆体系 (MEMORY.md + memory/)"""
    results = []
    
    # MEMORY.md
    mem_path = os.path.join(workspace, 'MEMORY.md')
    if os.path.exists(mem_path):
        size_kb = round(os.path.getsize(mem_path) / 1024, 1)
        results.append(('MEMORY.md', '{} KB'.format(size_kb), 'GREEN' if size_kb < 3 else 'YELLOW'))
        
        with open(mem_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        mem_checks = {
            '核心信息/架构': any(kw in content for kw in ['核心信息', '智能体架构', '业务线']),
            '已完成事项': '已完成' in content or '完成事项' in content,
            '待办列表': '待办' in content,
            '教训记录': '教训' in content,
        }
        for check, passed in mem_checks.items():
            results.append(('MEMORY.md - {}'.format(check), 'OK' if passed else 'MISSING',
                          'GREEN' if passed else 'YELLOW'))
    else:
        results.append(('MEMORY.md', 'MISSING', 'RED'))
    
    # memory/ 目录
    mem_dir = os.path.join(workspace, 'memory')
    if os.path.exists(mem_dir):
        files = [f for f in os.listdir(mem_dir) if f.endswith('.md')]
        recent = 0
        today = datetime.now().strftime('%Y-%m-%d')
        for f in files:
            if f.startswith(today):
                recent += 1
        
        results.append(('memory/ 日志文件数', str(len(files)), 'GREEN' if len(files) >= 1 else 'YELLOW'))
        results.append(('memory/ 今日日志', 'YES' if recent > 0 else 'MISSING',
                      'GREEN' if recent > 0 else 'YELLOW'))
    else:
        results.append(('memory/ 目录', 'MISSING', 'RED'))
    
    return results

def check_dim4_agents(workspace, agent_id, agent_cfg):
    """维度4：行为准则 (AGENTS.md x2)"""
    results = []
    
    # agentDir AGENTS.md (系统注入)
    agent_agents = os.path.join(
        r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\agents',
        agent_id, 'agent', 'AGENTS.md'
    )
    
    if os.path.exists(agent_agents):
        with open(agent_agents, 'r', encoding='utf-8') as f:
            content = f.read()
        
        agent_checks = {
            '知识库初始化规则': any(kw in content for kw in ['知识库', 'KNOWLEDGE']),
            '记忆强制规则': '记忆' in content or '日志' in content,
            '文件存储规范': '存储规范' in content or '存放规则' in content,
            '跨智能体协作': 'cross_index' in content or '主智能体' in content,
            'API限流处理': '限流' in content,
        }
        for check, passed in agent_checks.items():
            results.append(('agent AGENTS.md - {}'.format(check), 'OK' if passed else 'MISSING',
                          'GREEN' if passed else 'RED'))
    else:
        results.append(('agent AGENTS.md', 'MISSING', 'RED'))
    
    # 工作区 AGENTS.md
    ws_agents = os.path.join(workspace, 'AGENTS.md')
    if os.path.exists(ws_agents):
        size_kb = round(os.path.getsize(ws_agents) / 1024, 1)
        results.append(('工作区 AGENTS.md', '{} KB'.format(size_kb), 'GREEN'))
    else:
        results.append(('工作区 AGENTS.md', 'MISSING', 'YELLOW'))
    
    return results

def check_dim5_tools(workspace, agent_cfg):
    """维度5：工具与附件 (TOOLS.md + Attachments)"""
    results = []
    
    # TOOLS.md
    tools_path = os.path.join(workspace, 'TOOLS.md')
    if os.path.exists(tools_path):
        with open(tools_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        tools_checks = {
            '工具清单/配置': any(kw in content for kw in ['工具', '配置', '用途']),
            '路径信息': '/' in content or '\\' in content,
            '外部依赖说明': '外部' in content or '依赖' in content,
        }
        for check, passed in tools_checks.items():
            results.append(('TOOLS.md - {}'.format(check), 'OK' if passed else 'MISSING',
                          'GREEN' if passed else 'YELLOW'))
    else:
        results.append(('TOOLS.md', 'MISSING', 'RED'))
    
    # Attachments 挂载
    atts = agent_cfg.get('attachments', {})
    results.append(('Attachments 挂载数', str(len(atts)),
                  'GREEN' if len(atts) >= 3 else ('YELLOW' if len(atts) >= 1 else 'RED')))
    
    # Skills 挂载
    skills = agent_cfg.get('skills', [])
    results.append(('Skills 挂载', '{} 个'.format(len(skills)) if skills else 'NONE',
                  'GREEN' if len(skills) >= 1 else 'YELLOW'))
    if skills:
        results.append(('Skills 列表', ', '.join(skills), 'GREEN'))
    
    return results

def check_dim6_security(agent_cfg):
    """维度6：安全配置"""
    results = []
    
    tools = agent_cfg.get('tools', {})
    exec_cfg = tools.get('exec', {})
    
    # exec ask 模式
    ask_mode = exec_cfg.get('ask', 'off')
    results.append(('exec.ask 模式', ask_mode,
                  'GREEN' if ask_mode == 'always' else 'YELLOW'))
    
    # 模型配置
    model = agent_cfg.get('model', {})
    primary = model.get('primary', 'NONE')
    fallbacks = model.get('fallbacks', [])
    results.append(('主力模型', primary, 'GREEN' if primary != 'NONE' else 'RED'))
    results.append(('Fallback 模型', str(len(fallbacks)), 'GREEN' if len(fallbacks) >= 1 else 'YELLOW'))
    
    return results

def check_dim7_workspace(workspace):
    """维度7：工作区完整性"""
    results = []
    
    # 核心配置文件
    core_files = ['SOUL.md', 'USER.md', 'TOOLS.md', 'HEARTBEAT.md', 'KNOWLEDGE.md', 'MEMORY.md']
    for f in core_files:
        fp = os.path.join(workspace, f)
        status = 'OK' if os.path.exists(fp) else 'MISSING'
        results.append(('核心文件 - {}'.format(f), status,
                      'GREEN' if os.path.exists(fp) else 'RED'))
    
    # 目录结构
    dirs = [d for d in os.listdir(workspace) 
            if os.path.isdir(os.path.join(workspace, d)) 
            and not d.startswith('.')]
    results.append(('业务子目录数', str(len(dirs)), 'GREEN' if len(dirs) >= 5 else 'YELLOW'))
    
    # 根目录裸放文件
    root_files = [f for f in os.listdir(workspace) 
                  if os.path.isfile(os.path.join(workspace, f))]
    core_count = sum(1 for f in core_files if f in root_files)
    bare = len(root_files) - core_count
    results.append(('根目录裸放文件（非核心）', str(bare),
                  'GREEN' if bare == 0 else 'YELLOW'))
    
    # knowledge/ 目录
    kb_dir = os.path.join(workspace, 'knowledge')
    if os.path.exists(kb_dir):
        kb_files = sum(1 for _ in glob.glob(os.path.join(kb_dir, '**', '*.md'), recursive=True))
        results.append(('knowledge/ .md 文件', str(kb_files), 'GREEN' if kb_files >= 5 else 'YELLOW'))
    else:
        results.append(('knowledge/ 目录', 'MISSING', 'YELLOW'))
    
    return results

# ============================================================
# 主流程
# ============================================================

def main():
    agent_id = sys.argv[1] if len(sys.argv) > 1 else 'contract'
    
    print()
    print('=' * 70)
    print('  OpenClaw Agent Configuration Audit')
    print('  Agent: {} | Time: {}'.format(agent_id, datetime.now().strftime('%Y-%m-%d %H:%M')))
    print('=' * 70)
    
    cfg = load_config()
    agent = find_agent(cfg, agent_id)
    
    if not agent:
        print('\n[ERROR] Agent "{}" not found in openclaw.json'.format(agent_id))
        return
    
    workspace = agent.get('workspace', '')
    print('\nWorkspace: {}'.format(workspace))
    print('Model: {} (fallback: {})'.format(
        agent.get('model', {}).get('primary', '?'),
        len(agent.get('model', {}).get('fallbacks', []))
    ))
    
    all_results = []
    all_results.extend(check_dim1_soul(agent, workspace))
    all_results.extend(check_dim2_user(workspace))
    all_results.extend(check_dim3_memory(workspace, agent_id))
    all_results.extend(check_dim4_agents(workspace, agent_id, agent))
    all_results.extend(check_dim5_tools(workspace, agent))
    all_results.extend(check_dim6_security(agent))
    all_results.extend(check_dim7_workspace(workspace))
    
    # 按维度分组输出
    dims = ['维度1: SOUL.md', '维度2: USER.md', '维度3: 记忆体系',
            '维度4: AGENTS.md', '维度5: 工具/附件', '维度6: 安全',
            '维度7: 工作区']
    
    dim_idx = 0
    current_dim = 1
    
    reds = 0
    yellows = 0
    greens = 0
    
    print()
    for item, status, color in all_results:
        # Detect dimension change
        if current_dim == 1 and item.startswith('维度2'): pass
        elif current_dim == 1 and 'SOUL' not in item and '维度' not in item:
            pass  # still dim1
        
        if item.startswith('维度'):
            continue
        
        icon = {'GREEN': '[OK]', 'YELLOW': '[WARN]', 'RED': '[FAIL]'}.get(color, '[?]')
        print('  {} {}: {}'.format(icon, item, status))
        
        if color == 'RED': reds += 1
        elif color == 'YELLOW': yellows += 1
        else: greens += 1
    
    print()
    print('-' * 70)
    print('  SUMMARY: {} OK | {} WARN | {} FAIL'.format(greens, yellows, reds))
    
    if reds > 0:
        print('  [ACTION REQUIRED] {} critical items need fixing'.format(reds))
    elif yellows > 0:
        print('  [REVIEW] {} items could be improved'.format(yellows))
    else:
        print('  [ALL GREEN] Configuration is complete')
    print('-' * 70)
    print()

if __name__ == '__main__':
    main()
