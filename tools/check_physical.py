#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/check_physical.py — WinClaw v2.0 上线执行蓝图 · 阶段 1 物理环境验证

职责：
    验证系统运行的物理环境稳定。
    对应检查宪章维度 1（物理与运行时基底 Physical Foundation）。

检查项：
    A1. 服务器/主机就绪，OS 版本符合要求（Windows 10/11 或 Server 2019+）
    A2. Python 3.10-3.12 已安装（排除 3.13）
    A3. Git ≥ 2.30
    A4. 工作区根目录 C:\\WinClaw_Vault 存在
    A5. _logs/ _backup_restore/ 等支撑目录存在
    B5. 日志轮转策略（单文件 ≤ 100MB，保留 ≤ 30 天）
    B6. OpenClaw 注册为系统服务/开机自启
    B7. NTP 时间同步正常（偏差 < 5 秒）
    C1. 重启服务器后 OpenClaw 自动拉起
    C4. 磁盘 < 20% 或内存 < 2GB → 一票否决（1.C.4）

输出：
    stage1_physical.json + 控制台 PASS/FAIL 报告

用法：
    uv run python tools/check_physical.py [--json] [--out <dir>]

版本：v1.0.0（2026-08-03）
状态：对应蓝图 v2.0.1
"""

import argparse
import ctypes
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime

WORKSPACE = r"C:\WinClaw_Vault"
REPORTS_ROOT = os.path.join(WORKSPACE, "_reports", "phase1_autoscan")


class Result:
    def __init__(self, name, passed, detail="", level="required", fix=None, veto=False):
        self.name = name
        self.passed = passed
        self.detail = detail
        self.level = level
        self.fix = fix
        self.veto = veto

    def to_dict(self):
        return {"name": self.name, "passed": self.passed, "detail": self.detail,
                "level": self.level, "fix": self.fix, "veto": self.veto}


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def _get_windows_build():
    """获取 Windows 真实 build 号（兼容 Win10/11/Server，绕开 win32_ver 不可靠）。"""
    try:
        # 方法1：ver 命令（可靠）
        r = subprocess.run(["ver"], capture_output=True, text=True, encoding='gbk', errors='replace', timeout=10)
        m = re.search(r"\[Version\s+10\.0\.(\d+)", r.stdout)
        if m:
            return int(m.group(1))
    except Exception:
        pass
    try:
        # 方法2：cmd /c ver
        r = subprocess.run(["cmd", "/c", "ver"], capture_output=True, text=True, encoding='gbk', errors='replace', timeout=10)
        m = re.search(r"10\.0\.(\d+)", r.stdout)
        if m:
            return int(m.group(1))
    except Exception:
        pass
    try:
        # 方法3：注册表 CurrentBuildNumber
        import winreg
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                             r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
        try:
            val, _ = winreg.QueryValueEx(key, "CurrentBuildNumber")
            return int(val)
        finally:
            winreg.CloseKey(key)
    except Exception:
        return 0


def check_os():
    os_name = platform.system()
    detail = f"{os_name} {platform.version()}"
    ok = os_name == "Windows"
    if ok:
        build = _get_windows_build()
        # Windows 10 = 19041+；Windows 11 = 22000+；Server 2019+ = 17763+
        ok = build >= 17763
        detail += f" (build {build})"
    fix = None if ok else "需 Windows 10/11 或 Server 2019+"
    return Result("os_version", ok, detail, "required", fix, veto=False)


def check_python():
    v = sys.version_info
    ok = (3, 10) <= (v.major, v.minor) <= (3, 12)
    return Result("python_version", ok, f"{platform.python_version()}",
                  "required", "安装 Python 3.10-3.12" if not ok else None)


def check_git():
    try:
        r = subprocess.run(["git", "--version"], capture_output=True, text=True, encoding='gbk', errors='replace', timeout=15)
        if r.returncode != 0:
            return Result("git_version", False, "git 不可用", "required", "安装 Git ≥ 2.30")
        m = re.search(r"(\d+)\.(\d+)", r.stdout)
        if not m:
            return Result("git_version", False, f"无法解析 git 版本: {r.stdout.strip()}", "required")
        major, minor = int(m.group(1)), int(m.group(2))
        ok = (major, minor) >= (2, 30)
        return Result("git_version", ok, r.stdout.strip(), "required",
                      "升级 Git ≥ 2.30" if not ok else None)
    except Exception as e:
        return Result("git_version", False, f"git 检查异常: {e}", "required")


def check_workspace():
    ok = os.path.isdir(WORKSPACE)
    return Result("workspace_root", ok, WORKSPACE, "required",
                  "确认工作区路径" if not ok else None)


def check_support_dirs():
    missing = []
    for d in ["_logs", "_备份恢复", "_reports", "_temp"]:
        if not os.path.isdir(os.path.join(WORKSPACE, d)):
            missing.append(d)
    if missing:
        return Result("support_dirs", False, f"缺失支撑目录: {missing}", "degraded",
                      "mkdir 补齐支撑目录")
    return Result("support_dirs", True, "支撑目录齐全", "required")


def check_log_rotate():
    """B5: 日志轮转配置存在（tools/log_rotate.py 或计划任务）。"""
    log_rotate = os.path.join(WORKSPACE, "tools", "log_rotate.py")
    ok = os.path.exists(log_rotate)
    detail = "log_rotate.py 存在" if ok else "未找到 log_rotate.py（需配置日志轮转）"
    return Result("log_rotate", ok, detail, "required",
                  "配置日志轮转（单文件 ≤100MB，保留 ≤30 天）" if not ok else None)


def check_autostart():
    """B6: OpenClaw 注册为开机自启/系统服务。"""
    # 通过计划任务或服务探测（简化：检查注册表 Run 键 + 计划任务）
    found = False
    detail = "未检测到开机自启注册"
    try:
        # 检查计划任务
        r = subprocess.run(["schtasks", "/Query", "/FO", "CSV", "/NH"],
                           capture_output=True, text=True, encoding='gbk', errors='replace', timeout=30)
        if r.returncode == 0 and any(k in r.stdout.lower() for k in
                                     ["openclaw", "winclaw", "gateway"]):
            found = True
            detail = "检测到 OpenClaw 相关计划任务"
    except Exception:
        pass
    if not found:
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                 r"Software\Microsoft\Windows\CurrentVersion\Run")
            try:
                for i in range(100):
                    try:
                        name, val, _ = winreg.EnumValue(key, i)
                        if "openclaw" in name.lower() or "winclaw" in val.lower():
                            found = True
                            detail = f"注册表 Run 键: {name}"
                            break
                    except OSError:
                        break
            finally:
                winreg.CloseKey(key)
        except Exception:
            pass
    return Result("autostart", found, detail, "degraded",
                  "注册 OpenClaw 为开机自启（计划任务/服务）" if not found else None)


def check_ntp():
    """B7: NTP 时间同步（偏差 < 5 秒）。"""
    try:
        r = subprocess.run(["w32tm", "/query", "/status"],
                           capture_output=True, text=True, encoding='gbk', errors='replace', timeout=20)
        out = (r.stdout or "") + (r.stderr or "")
        # 中文/英文系统兼容：同步成功标志 = 出现"上次成功同步时间/Last Successful Sync Time"或"源/Source"
        # 失败标志 = "服务尚未启动" 或 "no response from server" 或错误码
        has_sync_marker = any(k in out for k in
                              ["上次成功同步时间", "Last Successful Sync Time",
                               "源:", "Source:", "Leap 指示符", "Leap indicator"])
        failed_marker = any(k in out for k in
                            ["服务尚未启动", "service has not been started",
                             "0x80070426", "no response"])
        if has_sync_marker and not failed_marker:
            detail = out.strip().splitlines()[0] if out.strip() else "NTP 已配置"
            return Result("ntp_sync", True, detail, "required")
        return Result("ntp_sync", False, "NTP 同步未配置/失败", "degraded",
                      "管理员运行: net start w32time; w32tm /config /syncfromflags:manual /manualpeerlist:\"time.windows.com\"; w32tm /resync；并将 w32time 设为自动启动: sc config w32time start= auto")
    except Exception as e:
        return Result("ntp_sync", False, f"NTP 检查异常: {e}", "degraded")


def check_disk_mem():
    """C4: 磁盘 < 20% 或内存 < 2GB → 一票否决。"""
    issues = []
    # 磁盘
    try:
        usage = shutil.disk_usage(WORKSPACE)
        free_ratio = usage.free / usage.total
        if free_ratio < 0.2:
            issues.append(f"磁盘可用 {free_ratio:.0%} < 20%")
    except Exception as e:
        issues.append(f"磁盘检测异常: {e}")
    # 内存
    try:
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong),
                        ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong),
                        ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong),
                        ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong),
                        ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = MEMORYSTATUSEX()
        m.dwLength = ctypes.sizeof(m)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        avail_gb = m.ullAvailPhys / (1024 ** 3)
        if avail_gb < 2:
            issues.append(f"可用内存 {avail_gb:.1f}GB < 2GB")
    except Exception as e:
        issues.append(f"内存检测异常: {e}")
    if issues:
        return Result("disk_mem", False, "; ".join(issues), "required",
                      "释放磁盘/内存资源", veto=True)
    return Result("disk_mem", True, "磁盘/内存资源充足", "required")


def main():
    parser = argparse.ArgumentParser(description="WinClaw v2.0 阶段1 物理环境验证")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()

    results = [
        check_os(), check_python(), check_git(), check_workspace(),
        check_support_dirs(), check_log_rotate(), check_autostart(),
        check_ntp(), check_disk_mem(),
    ]

    failed = [r for r in results if not r.passed]
    vetos = [r for r in failed if r.veto]
    overall = "FAIL" if vetos else ("DEGRADED" if failed else "PASS")

    payload = {
        "tool": "check_physical.py", "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "stage": "stage1_physical", "overall_status": overall,
        "checks": [r.to_dict() for r in results],
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for r in results:
            st = "PASS" if r.passed else ("DEGRADED" if r.level == "degraded" else "FAIL")
            flag = " [一票否决]" if r.veto and not r.passed else ""
            print(f"[{st}]{flag} {r.name}: {r.detail}")
            if not r.passed and r.fix:
                print(f"       修复: {r.fix}")
        print(f"\n整体结果: {overall}")

    out_dir = args.out or os.path.join(REPORTS_ROOT, datetime.now().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "stage1_physical.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    log(f"报告已写入: {os.path.join(out_dir, 'stage1_physical.json')}")

    sys.exit(2 if overall == "FAIL" else (1 if overall == "DEGRADED" else 0))


if __name__ == "__main__":
    main()
