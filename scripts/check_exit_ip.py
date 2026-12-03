#!/usr/bin/env python3
"""Fail-closed public IPv4 exit allowlist checker for Claude privacy guard."""

from __future__ import annotations

import argparse
import ipaddress
import sys
import urllib.request


ENDPOINTS = [
    "https://api.ipify.org",
    "https://ifconfig.me/ip",
    "https://icanhazip.com",
]


def parse_public_ipv4_list(raw: str) -> set[str]:
    result: set[str] = set()
    for token in raw.replace(";", ",").replace(" ", ",").split(","):
        token = token.strip()
        if not token:
            continue
        ip = ipaddress.IPv4Address(token)
        if not ip.is_global:
            raise ValueError(f"拒绝非公网 IPv4 地址: {token}")
        result.add(str(ip))
    if not result:
        raise ValueError("白名单不能为空，请至少提供 1 个公网 IPv4。")
    if len(result) > 8:
        raise ValueError("白名单最多支持 8 个公网 IPv4。")
    return result


def fetch_exit_ip(proxy: str | None, timeout: float = 6.0) -> str:
    handlers = []
    if proxy:
        handlers.append(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    opener = urllib.request.build_opener(*handlers)
    opener.addheaders = [("User-Agent", "Hibernation-ClaudePrivacyGuard-CPG/1.0")]

    last_err: Exception | None = None
    for url in ENDPOINTS:
        try:
            with opener.open(url, timeout=timeout) as resp:
                ip = resp.read().decode("utf-8").strip()
                ipaddress.IPv4Address(ip)
                return ip
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"无法获取当前公网 IPv4（Fail-Closed 阻断）: {last_err}")


def main() -> int:
    parser = argparse.ArgumentParser(description="校验当前出口公网 IPv4 是否命中白名单")
    parser.add_argument("--allow-ips", required=True, help="逗号分隔的公网 IPv4 白名单（最多 8 个）")
    parser.add_argument("--proxy", default="", help="本地代理地址，例如 http://127.0.0.1:7897")
    args = parser.parse_args()

    try:
        allowlist = parse_public_ipv4_list(args.allow_ips)
        current_ip = fetch_exit_ip(args.proxy or None)
    except Exception as exc:
        print(f"[BLOCKED] {exc}")
        return 2

    if current_ip in allowlist:
        print(f"[ALLOW] 当前出口 {current_ip} 精确命中白名单。")
        return 0

    print(f"[BLOCKED] 当前出口 {current_ip} 不在白名单 {sorted(allowlist)} 内，已触发阻断！")
    return 1


if __name__ == "__main__":
    sys.exit(main())
