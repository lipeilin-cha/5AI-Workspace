"""
WinClaw Safety Check - v1.3
最小可用版本：检查 _approved/ 目录下文件权限，输出异常记录到日志
"""
import os
import datetime
import stat

LOG_DIR = os.path.join(os.environ.get("USERPROFILE", "."), "WinClaw_logs")
LOG_PATH = os.path.join(LOG_DIR, "safety_check.out.log")
APPROVED_DIR = os.path.join(os.environ.get("WINCLAW_HOME", "."), "_approved")

# 创建目录
os.makedirs(LOG_DIR, exist_ok=True)

timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
anomalies = []
checked = 0

# 检查 _approved/ 目录
if os.path.isdir(APPROVED_DIR):
    for root, dirs, files in os.walk(APPROVED_DIR):
        for fname in files:
            if fname.endswith(".md"):
                fpath = os.path.join(root, fname)
                checked += 1
                try:
                    # 检查文件权限
                    file_stat = os.stat(fpath)
                    mode = file_stat.st_mode
                    
                    # 检查是否只读（Unix 风格）
                    if not (mode & stat.S_IWUSR):
                        anomalies.append(f"{fname}: read-only (no write permission)")
                    
                    # 检查文件是否可访问
                    with open(fpath, "r", encoding="utf-8") as f:
                        _ = f.read()
                except PermissionError:
                    anomalies.append(f"{fname}: permission denied")
                except Exception as e:
                    anomalies.append(f"{fname}: {str(e)}")
else:
    anomalies.append("_approved/ directory not found")

# 检查 _approved/ 是否为只读
try:
    test_file = os.path.join(APPROVED_DIR, ".write_test")
    with open(test_file, "w") as f:
        f.write("")
    os.remove(test_file)
except (PermissionError, OSError):
    anomalies.append("_approved/ directory: read-only (cannot write)")

result = "OK" if not anomalies else "WARN"
log_entry = f"[{timestamp}] SafetyCheck [{result}] Checked {checked} files - Anomalies: {len(anomalies)} - " + ("; ".join(anomalies[:10]) if anomalies else "No issues")

with open(LOG_PATH, "a", encoding="utf-8") as f:
    f.write(log_entry + "\n")

print(log_entry)
exit(0)