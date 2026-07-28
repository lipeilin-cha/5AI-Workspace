# -*- coding: utf-8 -*-
import os, sys

GOV = r"C:\WinClaw_Vault\_governance"
for f in os.listdir(GOV):
    if "MOC" in f and not f.startswith("."):
        # 用 bytes 打印避免 GBK 崩溃
        print(f"NAME_BYTES: {f.encode('utf-8')}")
        print(f"NAME_STR:   {f}")
