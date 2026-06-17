import subprocess
PORT = 18789
result = subprocess.run(f"netstat -ano | findstr :{PORT}", shell=True, capture_output=True, text=True)
for line in result.stdout.splitlines():
    parts = line.strip().split()
    if parts and parts[-1].isdigit():
        pid = parts[-1]
        subprocess.run(f"taskkill /PID {pid} /F", shell=True)
        print(f"已杀死 PID: {pid}")
