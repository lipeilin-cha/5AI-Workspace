import os
import sys
import subprocess

def main():
    target_file = sys.argv[1]
    
    print(f"[SANITY] 正在检查核心文件: {target_file}")
    
    # 核心逻辑：强制从 Git 恢复
    try:
        # 1. 执行 Git Checkout 强制还原
        cmd = ["git", "-C", r"C:\WinClaw_Vault", "checkout", "--", target_file]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print("[SANITY] ✅ 成功：文件已被 Git 强制还原，宪法守护生效！")
            return True
        else:
            print(f"[SANITY] ❌ Git 还原失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"[SANITY] ❌ 发生异常: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python p0_sanity_check.py <file_path>")
    else:
        main()