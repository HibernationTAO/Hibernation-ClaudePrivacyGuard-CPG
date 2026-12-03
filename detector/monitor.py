#!/usr/bin/env python3
"""Lightweight live terminal monitor for Claude exit IPv4 & environment status."""

from __future__ import annotations

import argparse
import datetime as dt
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from check_exit_ip import fetch_exit_ip, parse_public_ipv4_list


def main() -> None:
    parser = argparse.ArgumentParser(description="Claude 固定出口实时巡检面板")
    parser.add_argument("--allow-ips", required=True, help="逗号分隔的允许公网 IPv4 列表")
    parser.add_argument("--proxy", default="", help="本地代理地址，如 http://127.0.0.1:7897")
    parser.add_argument("--interval", type=int, default=4, help="巡检间隔秒数（默认 4 秒）")
    args = parser.parse_args()

    allowlist = parse_public_ipv4_list(args.allow_ips)
    print(f"=== Hibernation-ClaudePrivacyGuard-CPG 实时巡检（间隔 {args.interval}s，按 Ctrl+C 退出）===")
    print(f"白名单: {sorted(allowlist)} | 代理: {args.proxy or '系统直连'}\n")

    try:
        while True:
            now = dt.datetime.now().strftime("%H:%M:%S")
            try:
                ip = fetch_exit_ip(args.proxy or None)
                status = "PASS · 精确匹配" if ip in allowlist else "BLOCK · 出口漂移"
                print(f"[{now}] [{status}] 当前公网出口: {ip}")
            except Exception as exc:
                print(f"[{now}] [BLOCK · 探活失败] {exc}")
            time.sleep(max(1, args.interval))
    except KeyboardInterrupt:
        print("\n巡检已停止。")


if __name__ == "__main__":
    main()
