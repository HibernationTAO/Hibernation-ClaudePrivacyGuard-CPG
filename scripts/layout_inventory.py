#!/usr/bin/env python3
"""Read-only inventory of local Claude / Anthropic data directories on Windows."""

from __future__ import annotations

import os
from pathlib import Path


def dir_size_mb(path: Path) -> float:
    total = 0
    if path.is_file():
        return round(path.stat().st_size / (1024 * 1024), 2)
    for root, _, files in os.walk(path):
        for name in files:
            try:
                total += (Path(root) / name).stat().st_size
            except OSError:
                pass
    return round(total / (1024 * 1024), 2)


def main() -> None:
    home = Path.home()
    local_app = Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local"))
    roaming_app = Path(os.environ.get("APPDATA", home / "AppData" / "Roaming"))

    candidates = [
        ("Claude Code 用户目录", home / ".claude"),
        ("Claude Code 全局配置", home / ".claude.json"),
        ("Claude Desktop (Roaming)", roaming_app / "Claude"),
        ("Claude Desktop 新版数据 (Claude-Data)", local_app / "Claude-Data"),
        ("Claude MSIX 包目录", local_app / "Packages"),
        ("Brave 默认配置目录", local_app / "BraveSoftware" / "Brave-Browser" / "User Data"),
        ("Edge 默认配置目录", local_app / "Microsoft" / "Edge" / "User Data"),
        ("Chrome 默认配置目录", local_app / "Google" / "Chrome" / "User Data"),
    ]

    print("=== Hibernation-ClaudePrivacyGuard-CPG · 只读本地残留盘点 ===\n")
    found_any = False

    for label, path in candidates:
        if label == "Claude MSIX 包目录" and path.exists():
            matches = [p for p in path.iterdir() if "claude" in p.name.lower()]
            for m in matches:
                found_any = True
                print(f"[存在] {label}: {m} ({dir_size_mb(m)} MB)")
            continue

        if path.exists():
            found_any = True
            kind = "目录" if path.is_dir() else "文件"
            print(f"[存在] {label} ({kind}): {path} ({dir_size_mb(path)} MB)")
        else:
            print(f"[未发现] {label}: {path}")

    print("\n说明：以上为纯只读盘点，未读取任何凭据值，也未执行任何删除操作。")
    if found_any:
        print("如需清理，请先完整退出所有浏览器及 Claude 后台进程，再逐项确认处理。")


if __name__ == "__main__":
    main()
