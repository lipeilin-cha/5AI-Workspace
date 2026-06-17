import json, os

logPath = os.path.expandvars(r'%APPDATA%\winclaw\.openclaw\cron\jobs.json')
with open(logPath, 'r', encoding='utf-8') as f:
    jobs = json.load(f)

# Stop ConfigHealthCheck-AutoRepair
for job in jobs:
    if job.get('name') == 'ConfigHealthCheck-AutoRepair':
        job['enabled'] = False
        print('STOPPED: ' + job['name'])
        print('  ID: ' + job['id'])
        print('  Schedule: ' + str(job['schedule']))
        break

with open(logPath, 'w', encoding='utf-8') as f:
    json.dump(jobs, f, ensure_ascii=False, indent=2)

print('ConfigHealthCheck-AutoRepair STOPPED')
