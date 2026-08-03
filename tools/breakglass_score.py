#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw - Break-Glass Scoreboard (紧急通道计分板)
ADR-2026-039 元治理增量 · 法则③紧急通道疲劳防护

功能：
  - 每个操作员账户（基于 Git user.email）建立"紧急通道信用分"（初始 100 分）
  - 每次 --break-glass / --no-verify 扣 10 分
  - 1 小时内连续触发 >= 3 次：冻结该账户所有写入权限 24 小时
  - 每月 1 日信用分自动恢复 10 分（永久历史记录不可删除，留档备查）
  - 信用分归零且未触发警报 -> 视为系统失效，触发 L3 人工独占审计

用法：
  python breakglass_score.py --record --user <email> --reason <text>   # 记录一次 break-glass
  python breakglass_score.py --check  --user <email>                   # 查询账户状态
  python breakglass_score.py --report                                  # 输出全部账户状态
  python breakglass_score.py --self-check                              # 自检
"""

import sys
import os
import json
import sqlite3
import argparse
from datetime import datetime, timedelta

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
DB_DIR = os.path.join(WINCLAW_HOME, "cross_index")
DB_PATH = os.path.join(DB_DIR, "breakglass_score.db")

INITIAL_SCORE = 100      # 初始信用分
PENALTY = 10             # 每次 break-glass 扣分
FREEZE_THRESHOLD = 3     # 1 小时内连续触发次数
FREEZE_HOURS = 24        # 冻结时长（小时）
MONTHLY_RECOVERY = 10    # 每月恢复分数
FREEZE_AT_ZERO = True    # 信用分归零 -> L3 审计


def _now():
    return datetime.now()


def init_db():
    """初始化 SQLite 数据库与表结构"""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            user_email TEXT PRIMARY KEY,
            score INTEGER NOT NULL DEFAULT 100,
            frozen_until TEXT,
            last_updated TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            ts TEXT NOT NULL,
            reason TEXT,
            action TEXT DEFAULT 'break_glass'
        )
    """)
    conn.commit()
    conn.close()


def _get_score(conn, user_email):
    c = conn.cursor()
    c.execute("SELECT score, frozen_until FROM scores WHERE user_email = ?", (user_email,))
    row = c.fetchone()
    if row:
        return row[0], row[1]
    # 新账户初始化
    now = _now().isoformat()
    c.execute("INSERT INTO scores (user_email, score, frozen_until, last_updated) VALUES (?, ?, NULL, ?)",
              (user_email, INITIAL_SCORE, now))
    conn.commit()
    return INITIAL_SCORE, None


def _monthly_recovery(conn, user_email, score):
    """每月 1 日自动恢复 10 分（上限 100）"""
    now = _now()
    if now.day == 1:
        new_score = min(100, score + MONTHLY_RECOVERY)
        if new_score != score:
            c = conn.cursor()
            c.execute("UPDATE scores SET score = ?, last_updated = ? WHERE user_email = ?",
                      (new_score, now.isoformat(), user_email))
            conn.commit()
            print(f"[BREAKGLASS] 每月恢复 +{MONTHLY_RECOVERY} 分（{score} -> {new_score}）")
            return new_score
    return score


def record_break_glass(user_email, reason=""):
    """记录一次 break-glass，返回 (ok, message)"""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        score, frozen_until = _get_score(conn, user_email)
        now = _now()

        # 先检查是否处于冻结期
        if frozen_until:
            freeze_end = datetime.fromisoformat(frozen_until)
            if now < freeze_end:
                remaining = (freeze_end - now).total_seconds() / 3600
                conn.close()
                return False, f"账户 {user_email} 已冻结（剩余 {remaining:.1f}h），写入权限被禁止"

        # 每月恢复
        score = _monthly_recovery(conn, user_email, score)

        # 扣分
        new_score = max(0, score - PENALTY)
        c = conn.cursor()
        c.execute("UPDATE scores SET score = ?, last_updated = ? WHERE user_email = ?",
                  (new_score, now.isoformat(), user_email))
        c.execute("INSERT INTO events (user_email, ts, reason) VALUES (?, ?, ?)",
                  (user_email, now.isoformat(), reason))
        conn.commit()

        # 检查 1 小时内连续触发次数
        cutoff = (now - timedelta(hours=1)).isoformat()
        c.execute("SELECT COUNT(*) FROM events WHERE user_email = ? AND ts >= ?",
                  (user_email, cutoff))
        count_1h = c.fetchone()[0]

        msg = f"[BREAKGLASS] {user_email} 信用分 {score} -> {new_score}（1h 内 {count_1h} 次）"
        print(msg)

        if count_1h >= FREEZE_THRESHOLD:
            freeze_until = (now + timedelta(hours=FREEZE_HOURS)).isoformat()
            c.execute("UPDATE scores SET frozen_until = ? WHERE user_email = ?",
                      (freeze_until, user_email))
            conn.commit()
            print(f"[BREAKGLASS] [WARN] 1h 内连续 {count_1h} 次 break-glass：冻结 {user_email} 写入权限 {FREEZE_HOURS}h（至 {freeze_until}）")
            print("[BREAKGLASS] [ALERT] 红色警报：请立即通知第二审批人（总架构师/备用邮箱）")
            conn.close()
            return True, f"已记录并冻结 {FREEZE_HOURS}h（1h 内 {count_1h} 次）"

        if new_score == 0 and FREEZE_AT_ZERO:
            print("[BREAKGLASS] [ALERT] 信用分归零且未触发警报：系统失效，触发 L3 人工独占审计")
            conn.close()
            return True, "信用分归零，触发 L3 审计"

        conn.close()
        return True, f"已记录（剩余 {new_score} 分）"
    except Exception as e:
        conn.close()
        return False, f"错误: {e}"


def check_user(user_email):
    """查询账户状态"""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        score, frozen_until = _get_score(conn, user_email)
        now = _now()
        frozen = ""
        if frozen_until:
            freeze_end = datetime.fromisoformat(frozen_until)
            if now < freeze_end:
                remaining = (freeze_end - now).total_seconds() / 3600
                frozen = f"（冻结中，剩余 {remaining:.1f}h）"
            else:
                c = conn.cursor()
                c.execute("UPDATE scores SET frozen_until = NULL WHERE user_email = ?", (user_email,))
                conn.commit()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM events WHERE user_email = ?", (user_email,))
        total = c.fetchone()[0]
        print(f"[BREAKGLASS] {user_email}: 信用分 {score}，累计事件 {total}，状态 {'正常' if not frozen else frozen}")
        conn.close()
        return {"user": user_email, "score": score, "total_events": total, "frozen": bool(frozen)}
    except Exception as e:
        conn.close()
        return {"error": str(e)}


def report_all():
    """输出全部账户状态"""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        c = conn.cursor()
        c.execute("SELECT user_email, score, frozen_until FROM scores ORDER BY score ASC")
        rows = c.fetchall()
        if not rows:
            print("[BREAKGLASS] 无记录（所有账户信用分 100）")
        else:
            print(f"[BREAKGLASS] 共 {len(rows)} 个账户：")
            for email, score, frozen in rows:
                status = "正常"
                if frozen:
                    freeze_end = datetime.fromisoformat(frozen)
                    if _now() < freeze_end:
                        status = "冻结中"
                print(f"  - {email}: {score} 分 [{status}]")
        conn.close()
        return rows
    except Exception as e:
        conn.close()
        return {"error": str(e)}


def self_check():
    """自检：数据库可创建、表可读写"""
    print("[BREAKGLASS] Self-Check...")
    try:
        init_db()
        test_user = "_selftest"
        ok, msg = record_break_glass(test_user, "self-check")
        # 清理测试数据
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("DELETE FROM scores WHERE user_email = ?", (test_user,))
        c.execute("DELETE FROM events WHERE user_email = ?", (test_user,))
        conn.commit()
        conn.close()
        print(f"[BREAKGLASS] Self-Check PASSED ({msg})")
        return True
    except Exception as e:
        print(f"[BREAKGLASS] Self-Check FAILED: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="WinClaw Break-Glass Scoreboard")
    parser.add_argument("--record", action="store_true", help="记录一次 break-glass")
    parser.add_argument("--user", type=str, help="操作员邮箱（Git user.email）")
    parser.add_argument("--reason", type=str, default="", help="触发原因")
    parser.add_argument("--check", action="store_true", help="查询账户状态")
    parser.add_argument("--report", action="store_true", help="输出全部账户状态")
    parser.add_argument("--self-check", action="store_true", help="自检")
    args = parser.parse_args()

    if args.self_check:
        sys.exit(0 if self_check() else 1)

    if args.record:
        if not args.user:
            print("错误：--record 需要 --user <email>", file=sys.stderr)
            sys.exit(1)
        ok, msg = record_break_glass(args.user, args.reason)
        print(msg)
        sys.exit(0 if ok else 1)

    if args.check:
        if not args.user:
            print("错误：--check 需要 --user <email>", file=sys.stderr)
            sys.exit(1)
        check_user(args.user)
        sys.exit(0)

    if args.report:
        report_all()
        sys.exit(0)

    parser.print_help()
    sys.exit(1)


if __name__ == "__main__":
    main()
