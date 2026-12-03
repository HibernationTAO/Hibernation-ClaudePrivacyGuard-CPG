---
name: Hibernation-ClaudePrivacyGuard-CPG
description: Windows Claude 固定公网 IPv4 白名单校验、本地残留只读盘点、独立 Brave/Edge 隐私环境与实时巡检技能。
version: 1.0.0
---

# Hibernation-ClaudePrivacyGuard-CPG Skill

当用户需要在 Windows 上排查 Claude 本地残留、配置固定公网 IPv4 出口校验、创建无调试独立 Brave 隐私环境或执行 8 项放行/阻断验收时，严格按以下顺序执行：

1. **只读盘点优先**：运行 `python scripts/layout_inventory.py`，向用户逐项汇报存在的目录与文件用途。未经用户逐项确认，严禁批量删除任何文件或凭据。
2. **精确 IPv4 校验**：要求用户提供允许的公网 IPv4 列表（最多 8 个，拒绝内网/回环地址），运行 `python scripts/check_exit_ip.py --allow-ips <IP列表> --proxy <本地代理>` 验证真实出口。
3. **无调试独立浏览器**：确保独立 Brave 完整退出后运行 `python scripts/configure_brave_privacy.py`，原子写入 `webrtc.ip_handling_policy = disable_non_proxied_udp` 并回读验证。绝不附着 CDP/WebDriver 或注入伪装脚本。
4. **放行与阻断双向验收**：对照 `references/acceptance.md` 完成 8 项验收测试与 4 个检测站实测，最后启动 `python detector/monitor.py` 巡检。
5. **隐私底线**：严禁在日志或回复中输出明文密码、Cookie、OAuth Token 或完整代理凭据。
