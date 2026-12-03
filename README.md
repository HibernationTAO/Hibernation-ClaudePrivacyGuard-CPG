# Hibernation-ClaudePrivacyGuard-CPG

> Windows 环境下 Claude 固定公网 IPv4 白名单校验、本地残留只读盘点、独立 Brave/Edge 隐私环境配置与出口实时巡检开源工具箱 & Agent Skill。  
> 由 **eden (`HibernationTAO`)** 维护，遵循 MIT 开源协议。

## 核心工程设计（Fail-Closed 思路）

1. **只读盘点，逐项授权清理 (`scripts/layout_inventory.py`)**
   - 自动扫描本机 `.claude`、桌面端数据目录（含 `%LOCALAPPDATA%\Claude-Data`）、各浏览器独立配置目录，只报告路径与大小，绝不输出凭据值、绝不静默删除。
2. **精确公网 IPv4 白名单校验 (`scripts/check_exit_ip.py`)**
   - 不以模糊的“美国地区”放行，而是精确比对出口公网 IPv4；一旦发生 IP 漂移、代理断开或探活超时，立即返回非零阻断信号。
3. **无调试独立浏览器 + WebRTC 防泄露 (`scripts/configure_brave_privacy.py`)**
   - 为 Brave 创建隔离的独立用户资料目录，不附着 CDP / WebDriver 调试端口，显式原子写入 `Default/Preferences` 中的 `webrtc.ip_handling_policy = disable_non_proxied_udp`。
4. **实时出口与环境巡检 (`detector/monitor.py`)**
   - 按周期巡检当前出口公网 IPv4 是否命中白名单、本地时区与 WebRTC 策略状态，一目了然。

## 目录结构

```text
Hibernation-ClaudePrivacyGuard-CPG/
├── SKILL.md                          # Agent Skill 定义（支持 Codex / Antigravity）
├── README.md                         # 项目文档
├── LICENSE                           # MIT License
├── scripts/
│   ├── layout_inventory.py           # 本地 Claude 残留只读盘点脚本
│   ├── check_exit_ip.py              # 精确公网 IPv4 白名单探活校验脚本
│   └── configure_brave_privacy.py    # 独立 Brave 隐私资料与 WebRTC 策略配置
├── detector/
│   └── monitor.py                    # 实时出口与环境巡检面板
└── references/
    └── acceptance.md                 # 8 项放行/阻断验收矩阵与 4 站检测清单
```

## 快速开始

```bash
# 1. 只读盘点本机残留（不删除任何文件）
python scripts/layout_inventory.py

# 2. 校验当前出口是否在指定公网 IPv4 白名单内（通过代理端口）
python scripts/check_exit_ip.py --allow-ips 1.2.3.4 --proxy http://127.0.0.1:7897

# 3. 初始化独立 Brave 隐私目录并写入 disable_non_proxied_udp
python scripts/configure_brave_privacy.py --profile-dir "%LOCALAPPDATA%\EdenClaudeBrave"

# 4. 启动实时出口巡检
python detector/monitor.py --allow-ips 1.2.3.4 --proxy http://127.0.0.1:7897
```

## 客观边界声明

本工具专注于规范本地环境隔离、降低 DNS/WebRTC 隐性泄露与出口 IP 漂移风险，**并非官方认证的“百分百免封方案”**。本地清理不会抹除云端历史记录，长期稳定仍需配合固定单一安全入口、本人真实证件与正常个人使用。
