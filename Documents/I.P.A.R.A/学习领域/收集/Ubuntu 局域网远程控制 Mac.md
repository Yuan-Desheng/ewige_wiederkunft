---
createTime: 2026-11-24 16:45
笔记ID: "20261124164514"
multiFile:
multiMedia:
description: Ubuntu 通过 WireGuard 或局域网 IP 直连 Mac、Windows 和 Ubuntu 的 RustDesk，记录连接入口、白名单排错、键鼠、剪贴板和 SFTP。
笔记类型: 收集笔记
阐述日期:
tags:
  - Ubuntu
  - macOS
  - RustDesk
  - WireGuard
  - SFTP
aliases:
  - RustDesk 局域网远控
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/学习领域/归档/卡片盒笔记主题索引卡/Linux.canvas|Linux]]"
---

## Ubuntu 局域网远程控制 Mac

```meta-bind-embed
[[笔记抬头模块]]
```

> 在同一局域网从 Ubuntu 操作 Mac、Windows 11 和 Ubuntu 24.04，复制代码并传输文件。原有设备通过点对点 WireGuard 隧道连接，新增的 Intel iMac 使用局域网 IP 直连。两种方式均使用 RustDesk 1.5.3。实际地址、账号和凭证【已脱敏】。

### 日常使用

1. 在主控 Ubuntu 右键 **RustDesk** 应用图标，选 **Mac（局域网）**、**Windows 11（局域网）** 或 **Ubuntu 24.04（局域网）**。也可以在 RustDesk 的「控制远程桌面」输入目标的 WireGuard 地址和端口 `21118`。
2. 输入被控端的 RustDesk 固定密码，或选 **Request approval** 请对方点击 **Accept**。连接成功后，点时钟图标进入「最近访问过」，确认卡片底部显示隧道 IP，再用 **⋮ → 添加到收藏** 保存入口。
3. 传几个文件可以用 RustDesk 的 **File Transfer**。需要独立传目录时，在 Ubuntu 文件管理器按 `Ctrl + L`，打开 `sftp://MAC_USER@MAC_WG_IP`，用 Mac 上获准远程登录的账号登录。常用目录可以加到侧栏书签。

`MAC_WG_IP` 和 `MAC_USER` 是占位符，使用时替换成实际的隧道地址和 Mac 用户名。

主控机的快捷入口保存在 `~/.local/share/applications/rustdesk.desktop`。如果换了设备地址，也要更新对应菜单项的 `--connect` 参数。

连接 Intel iMac 时，在 RustDesk 的「控制远程桌面」输入 `IMAC_LAN_IP:21118`，并使用该 iMac 的 RustDesk 固定密码。`IMAC_LAN_IP` 是 iMac 的局域网地址占位符。菜单中的 **Mac（局域网）** 入口对应原有 MacBook 的 WireGuard 地址。

### 键鼠与剪贴板

- **Mac 系统权限**。在 **System Settings → Privacy & Security** 中，给 RustDesk 开启 **Accessibility** 和 **Screen & System Audio Recording**。前者用于键鼠控制，后者用于显示远端画面。找不到 RustDesk 时，在对应权限页添加 `/Applications/RustDesk.app`。如果系统提示退出并重新打开，按提示操作后再连。 [RustDesk macOS 权限指南](https://rustdesk.com/docs/en/client/mac/)
- **RustDesk 剪贴板权限**。在 Mac 的 RustDesk 中打开 **Settings → Security → Permissions**，确认 **Enable clipboard** 已开启。Ubuntu 远控窗口的 **Disable clipboard** 保持未勾选。先复制一段中文和多行代码，在另一端用 **Edit → Paste** 粘贴，再反向测试。单独验证图片剪贴板和文件复制粘贴，文件也可以通过 **File Transfer** 或 SFTP 传送。 [RustDesk 剪贴板和文件传输设置](https://rustdesk.com/docs/en/self-host/client-configuration/advanced-settings/)

#### 字母键触发快捷键或无法复制粘贴

适用于 Ubuntu（Niri / Wayland）使用 RustDesk 1.5.3 控制 MacBook 时，鼠标仍能操作，但单按字母会选中项目、切换应用或触发其他快捷键。这个现象可能是修饰键的松开事件丢失。 [RustDesk 修饰键问题记录](https://github.com/rustdesk/rustdesk/discussions/15084)

1. **先释放修饰键**。用鼠标点一下远控画面里的输入框，分别按下并松开 `Ctrl`、`Alt`、`Win` 和 `Shift`，一次只按一个键。随后单按几个字母，检查输入框里是否出现对应文字。
2. **用两端各自的复制粘贴键**。远控窗口顶部工具栏的键盘与鼠标菜单保留 **1:1 传输**，让 **交换 Control 键和 Command 键** 保持关闭。在 Ubuntu 本机用 `Ctrl+C` / `Ctrl+V`。在远控窗口操作 Mac 时，用同一块键盘的 `Win+C` / `Win+V`，对应 Mac 的 `⌘C` / `⌘V`。如果 `Win+V` 打开了 Ubuntu 的剪贴板历史，先点击远控画面再试，也可直接用 Mac 应用的 **Edit → Paste** 或输入框右键菜单里的 **Paste**。
3. **验证剪贴板同步**。连接后在 Ubuntu 重新复制一段短文本，切到 Mac 输入框粘贴。再在 Mac 复制另一段短文本，回 Ubuntu 粘贴核对。若 Mac 菜单和快捷键都取不到新内容，检查 Mac 的 **Enable clipboard** 已开启、Ubuntu 会话的 **Disable clipboard** 未勾选。
4. **仍有异常就重连**。关闭当前 MacBook 远控窗口，从 RustDesk 收藏或应用菜单的 **Mac（局域网）** 连回同一台设备。在 Mac 的 Spotlight 或文本编辑器里试打几个字母，然后重新复制短文本，按上一条双向复测。

**只有 Mac 版 ChatGPT／Codex 输入框粘贴无反应时**，先点击输入框，再点 Mac 顶部菜单的 **Edit → Paste and Match Style**，也可按 `Win+Shift+V`。2026-12-07 在 Control／Command 交换关闭的情况下，实测这两种方式都能把 Ubuntu 剪贴板里的带格式文本以目标样式插入输入框，`Win+V` 粘贴纯文本也通过。

### 配置复现

#### WireGuard 连接

Mac 监听局域网 UDP `51820`，Ubuntu 连接 Mac 的局域网地址。双方各生成一对密钥，只交换公钥。先选一对与现有网络不冲突的隧道地址，然后把下面的占位符替换成实际配置。使用 `/32` 只为对端安装路由。 [WireGuard 快速入门](https://www.wireguard.com/quickstart/)

Mac 的 `/etc/wireguard/wgmac-lan.conf` 由 root 管理，文件权限为 `0600`。

```ini
[Interface]
PrivateKey = MAC_PRIVATE_KEY
Address = MAC_WG_IP/32
ListenPort = 51820

[Peer]
PublicKey = UBUNTU_PUBLIC_KEY
AllowedIPs = UBUNTU_WG_IP/32
```

Ubuntu 的 NetworkManager 导入以下内容作为 `wgmac-lan.conf`。

```ini
[Interface]
PrivateKey = UBUNTU_PRIVATE_KEY
Address = UBUNTU_WG_IP/32

[Peer]
PublicKey = MAC_PUBLIC_KEY
AllowedIPs = MAC_WG_IP/32
Endpoint = MAC_LAN_IP:51820
PersistentKeepalive = 25
```

在 Apple Silicon Mac 上通过 Homebrew 安装 `wireguard-tools`。用 Homebrew 的 Bash 启动 `wg-quick`。需要开机启动时，用 launchd 执行同一条命令并把 `/opt/homebrew/bin` 加入服务的 `PATH`。若 Mac 的局域网 IP 变了，更新 Ubuntu 配置里的 `Endpoint`，也可在 DHCP 服务端为 Mac 保留地址。

```bash
brew install wireguard-tools
sudo env PATH=/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin \
  /opt/homebrew/bin/bash /opt/homebrew/bin/wg-quick up /etc/wireguard/wgmac-lan.conf
```

在 Ubuntu 上导入并启用自动连接。导入后将含私钥的临时配置从日常工作目录移走。

```bash
nmcli connection import type wireguard file ./wgmac-lan.conf
nmcli connection modify wgmac-lan connection.autoconnect yes ipv4.never-default yes
nmcli connection up wgmac-lan
ip -4 route show dev wgmac-lan
```

#### RustDesk 和 SFTP

1. 在两端安装对应架构的 RustDesk 客户端。Mac 端授予本笔记列出的系统权限。 [RustDesk 官方安装包](https://github.com/rustdesk/rustdesk/releases/tag/1.5.3)
2. 在 Mac 端 **Settings → Security** 开启 **Enable direct IP access**，端口用 `21118`，在 **Use IP Whitelisting** 里只填 Ubuntu 的 WireGuard 地址。按需在 **Password** 处设置独立的 RustDesk 固定密码。直接 IP 模式由 WireGuard 提供传输加密，从 Ubuntu 连接 Mac 的隧道地址。 [RustDesk 直连设置](https://rustdesk.com/docs/en/self-host/client-configuration/advanced-settings/) · [RustDesk 维护者的加密说明](https://github.com/rustdesk/rustdesk/issues/3714)
3. 在 Mac 的 **System Settings → General → Sharing → Remote Login** 开启远程登录，把允许范围设为指定账号。Ubuntu 可以通过端口 `22` 使用 SSH 或 SFTP。 [Apple 远程登录指南](https://support.apple.com/guide/mac-help/allow-a-remote-computer-to-access-your-mac-mchlp1066/mac)

#### Intel iMac 局域网直连

1. 在 iMac 上安装 RustDesk 1.5.3 的 Intel（x86-64）版。在 macOS 13 的 **System Settings → Privacy & Security** 中为 RustDesk 开启 **Screen Recording** 和 **Accessibility**，然后退出并重新打开 RustDesk。
2. 在 iMac 上开启 **Enable direct IP access**，端口用 `21118`。**Use IP Whitelisting** 只填主控 Ubuntu 的局域网 IPv4 地址（`/32`），认证方式使用 RustDesk 固定密码。
3. Ubuntu 先用 `ip -4 route get "$IMAC_LAN_IP"` 查看路由，核对输出中的 `src` 与 iMac 白名单一致，再用 `nc -vz -w 3 "$IMAC_LAN_IP" 21118` 检查端口。

### 常见故障

| 现象 | 处理 |
| --- | --- |
| RustDesk 连不上 | 用目标机对应的 `wgmac-lan`、`wgwin-lan` 或 `wgubu-lan` 检查隧道。以 Mac 为例，先运行 `nmcli connection up wgmac-lan`，再检查 `ip -4 route show dev wgmac-lan`。确认目标机开机、局域网 IP 和 WireGuard 端点一致。 |
| Intel iMac 的 RustDesk 端口拒绝连接 | 检查 iMac 上的 RustDesk 是否运行、是否开启 **Enable direct IP access**，再复测 `21118`。 |
| 登录错误「你的 IP 已被对方阻止」 | 检查当前会话标题。发现页卡片底部如果显示数字 ID，连接可能会走公共中继。本次日志确认了中继来源触发白名单。关闭报错标签，使用目标机的 WireGuard 地址或应用图标里的局域网入口。 |
| 能看到画面，但无法操作键鼠 | 在 Mac 的 **Accessibility** 开启 RustDesk，并确认本次会话允许键盘和鼠标。已可通过 ToDesk 或现场操作时，从那里进入 Mac 的系统设置。 |
| 单按字母会选中项目、切换应用或触发快捷键 | 按 [[#字母键触发快捷键或无法复制粘贴]] 释放修饰键，检查键盘映射，必要时重连。 |
| 两台电脑能操作，文字无法粘贴 | Ubuntu 本机用 `Ctrl+C` / `Ctrl+V`，远控 Mac 用 `Win+C` / `Win+V`。按 [[#字母键触发快捷键或无法复制粘贴]] 用 Mac 应用菜单复测并检查剪贴板权限。 |
| 最近记录出现两张相同设备卡片 | 同一个地址写成 `MAC_WG_IP` 或 `MAC_WG_IP:21118` 会留下两条记录。保留常用那条，从另一张卡片的 **⋮ → 删除** 清理重复记录。 |
| Mac 重启后远控不可用 | 分别检查 WireGuard 和 RustDesk。当前只配置了 WireGuard 开机启动，RustDesk 后台服务和整机重启后的远控待验收。 |

对照白名单时，在主控机把 `TARGET_WG_IP` 设为目标的隧道地址，再运行以下命令。第一行输出中的 `dev` 应是目标对应的 WireGuard 接口，`src` 应是被控端 RustDesk 白名单里允许的主控地址。第二行检查 RustDesk 端口。端口可达后，再登录验证画面。

```bash
ip -4 route get "$TARGET_WG_IP"
nc -vz -w 3 "$TARGET_WG_IP" 21118
```

### 验收记录

- [x] 三条 WireGuard 隧道和三台被控机的 RustDesk 端口均可达。
- [x] Mac 局域网直连收到画面，补齐辅助功能授权后键盘和鼠标可用。
- [x] Windows 11 局域网直连通过密码登录，主控机收到桌面画面。
- [x] 三台机器均已设置 RustDesk 固定密码，Mac SFTP 上传和下载已往返比对。
- [x] 2026-11-27，Ubuntu 使用固定密码直连 Intel iMac，收到远程桌面画面。Ubuntu 与 iMac 的文字剪贴板双向实测通过，中文和换行均正常。
- [x] 2026-12-07，Ubuntu 控制 MacBook 时出现字母触发快捷键。重连后在 Mac Spotlight 验证了普通字母输入。同日关闭 Control / Command 交换后再次复测，Ubuntu 复制的纯文本能用 `Win+V` 粘贴到 Mac，在 Mac 用 `Win+C` 复制的纯文本也能回到 Ubuntu。
- [ ] 在 Ubuntu 24.04 的 Wayland 共享提示中选择屏幕，验收远程画面与键鼠。
- [ ] 验证其余设备的双向文字剪贴板，并测试 RustDesk 文件传输、外网断开时的新建连接，以及锁屏和重启后的重连。

### 新增 Windows 和 Ubuntu 受控端

主控端为每台受控机使用独立的 WireGuard 连接。RustDesk 的直连白名单只填主控端在对应隧道上的地址。在 Ubuntu 主控端用下面的命令查对端路由，然后在 RustDesk 输入对应的隧道地址和端口 `21118`。

```bash
ip -4 route show dev wgwin-lan
ip -4 route show dev wgubu-lan
```

| 受控机 | 主控端配置 | 受控端服务和首次连接 |
| --- | --- | --- |
| Windows 11 | `wgwin-lan` | WireGuard 隧道服务和 RustDesk 服务均配置自动启动。使用固定密码连接。 |
| Ubuntu 24.04 | `wgubu-lan` | `wg-quick@wgubu-lan.service` 和 `rustdesk.service` 均配置自动启动。使用固定密码连接后，按 Wayland 共享提示选择屏幕。 |

服务启动和不同桌面会话的限制可查官方文档。 [WireGuard Windows 服务文档](https://git.zx2c4.com/wireguard-windows/about/docs/enterprise.md) · [RustDesk Linux 与 Wayland 说明](https://rustdesk.com/docs/en/client/linux/)
