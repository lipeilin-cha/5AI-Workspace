#!/usr/bin/env python3
# message_bus.py — 智能体消息总线
# 启动: uv run python message_bus.py --port 9876
# 客户端: uv run python message_bus.py --send "agent:task"

import asyncio
import json
import sys
import os
import websockets
from datetime import datetime

AUDIT_LOG = r"D:\5AI-Workspace\cross_index\audit.log"
connected = {}  # {agent_id: websocket}

def audit(action, target, detail=""):
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "from": "message_bus",
        "to": target,
        "action": action,
        "detail": detail
    }
    with open(AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

async def handler(websocket):
    agent_id = None
    try:
        async for message in websocket:
            data = json.loads(message)
            action = data.get('action', '')
            
            if action == 'register':
                agent_id = data.get('agent_id', 'unknown')
                connected[agent_id] = websocket
                audit('register', agent_id)
                await websocket.send(json.dumps({'status': 'registered', 'agent_id': agent_id}))
                print(f'[bus] {agent_id} connected ({len(connected)} active)')
            
            elif action == 'broadcast':
                sender = data.get('from', 'unknown')
                payload = data.get('payload', {})
                targets = data.get('targets', [])
                msg = json.dumps({'from': sender, 'action': 'broadcast', 'payload': payload, 'timestamp': datetime.now().isoformat()})
                
                sent = 0
                for tid in targets:
                    if tid in connected:
                        await connected[tid].send(msg)
                        sent += 1
                audit('broadcast', ','.join(targets) if targets else 'all', f'sent={sent}')
                await websocket.send(json.dumps({'status': 'sent', 'targets': sent}))
            
            elif action == 'ping':
                await websocket.send(json.dumps({'status': 'pong', 'agents': len(connected)}))
    
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        if agent_id and agent_id in connected:
            del connected[agent_id]
            audit('disconnect', agent_id)
            print(f'[bus] {agent_id} disconnected ({len(connected)} active)')

async def main():
    port = 9876
    for i, arg in enumerate(sys.argv):
        if arg == '--port' and i+1 < len(sys.argv):
            port = int(sys.argv[i+1])
    
    # Send mode: client
    if '--send' in sys.argv:
        idx = sys.argv.index('--send')
        msg = sys.argv[idx+1] if idx+1 < len(sys.argv) else 'ping'
        try:
            async with websockets.connect(f'ws://localhost:{port}') as ws:
                await ws.send(json.dumps({'action': 'ping'} if msg == 'ping' else json.loads(msg)))
                response = await ws.recv()
                print(response)
        except Exception as e:
            print(f'[bus] Error: {e}')
        return
    
    print(f'[bus] Starting on ws://localhost:{port}')
    async with websockets.serve(handler, "localhost", port):
        print(f'[bus] Message bus running. Agents: register with {{"action":"register","agent_id":"xxx"}}')
        await asyncio.Future()  # run forever

if __name__ == '__main__':
    asyncio.run(main())
