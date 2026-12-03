#!/usr/bin/env python3
"""Configure an isolated Brave profile with WebRTC non-proxied UDP disabled."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path


def main() -> None:
    default_dir = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "EdenClaudeBrave"
    parser = argparse.ArgumentParser(description="初始化独立 Brave 隐私配置并原子写入 WebRTC 防泄露策略")
    parser.add_argument("--profile-dir", default=str(default_dir), help="独立 Brave 用户资料目录")
    args = parser.parse_args()

    profile_root = Path(args.profile_dir)
    default_sub = profile_root / "Default"
    default_sub.mkdir(parents=True, exist_ok=True)
    prefs_path = default_sub / "Preferences"

    data: dict = {}
    if prefs_path.exists():
        data = json.loads(prefs_path.read_text(encoding="utf-8"))

    webrtc = data.setdefault("webrtc", {})
    webrtc["ip_handling_policy"] = "disable_non_proxied_udp"

    intl = data.setdefault("intl", {})
    intl["accept_languages"] = "en-US,en"

    # Atomic write to avoid partial Preferences corruption
    fd, tmp_name = tempfile.mkstemp(dir=str(default_sub), prefix="prefs_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp_f:
            json.dump(data, tmp_f, ensure_ascii=False, indent=2)
        os.replace(tmp_name, prefs_path)
    finally:
        if os.path.exists(tmp_name):
            os.remove(tmp_name)

    verified = json.loads(prefs_path.read_text(encoding="utf-8"))
    policy = verified.get("webrtc", {}).get("ip_handling_policy")
    print(f"[OK] 已原子写入: {prefs_path}")
    print(f"[VERIFY] webrtc.ip_handling_policy = {policy}")
    print(f"[LAUNCH] 推荐日常无调试启动参数: brave.exe --user-data-dir=\"{profile_root}\" --lang=en-US")


if __name__ == "__main__":
    main()
