#!/bin/sh
# 容器内临时脚本：替换 WORKSPACE 后运行 L2/L3 chaos 演练
cp /vault/tools/chaos_runner.py /tmp/cr.py
sed -i 's|WORKSPACE = r"C:\\WinClaw_Vault"|WORKSPACE = "/vault"|' /tmp/cr.py
grep -n 'WORKSPACE =' /tmp/cr.py
echo "=== 运行 $1 $2 ==="
python3 /tmp/cr.py --level "$1" --sandbox --scenario "$2" --out /vault/_reports/phase2_chaos
