#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinClaw v1.5 - Verify 2 (二次验证)
功能：对关键操作进行二次确认。
"""
import os, sys, hashlib

def verify_file(path, expected_hash):
    if not os.path.exists(path): return False
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest() == expected_hash

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: vrfy2.py <file_path> <expected_sha256>")
        sys.exit(1)
    if verify_file(sys.argv[1], sys.argv[2]):
        print("[VRFY2] Verification PASSED.")
        sys.exit(0)
    else:
        print("[VRFY2] Verification FAILED!")
        sys.exit(1)
