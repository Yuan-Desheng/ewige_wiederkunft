---
createTime: 2026-12-17 15:31
笔记ID: "20261217153155"
multiFile:
multiMedia:
description: C 样机树莓派首启实测、SSH 登录命令、密码状态及同事独立接入方法。
笔记类型: 收集笔记
阐述日期:
tags:
  - 机器人
  - OpenDuckMini
  - 树莓派
  - SSH
aliases:
  - openduck 登录速查
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/工作领域/归档/卡片盒笔记主题索引卡/3D打印与机器人.canvas|3D打印与机器人]]"
---

## C 样机树莓派首次启动与 SSH 登录
```meta-bind-embed
[[笔记抬头模块]]
```

> Open Duck Mini v2 · Raspberry Pi Zero 2 W · 2026-12-17 首启实测。可用于其他树莓派项目。已省略内网地址、无线网络名称、凭据和密钥内容。

### 下次怎么登录

用烧录时的电脑连到同一局域网，打开终端执行以下命令。

```bash
ssh openduck@openduck.local
```

左边的 `openduck` 是用户名，右边的 `openduck.local` 是设备名。结束操作输入 `exit` 退出远程终端，树莓派会继续运行。

**没有可用的账号密码。** 树莓派保存公钥，电脑用配对的私钥证明身份。只知道用户名和设备名无法登录。若出现 `Enter passphrase for key`，询问的是本机私钥的保护口令。

### 首次启动与实测

用 32 GB microSD 卡写入 Raspberry Pi OS Lite 64 位（Trixie），预设主机名和用户名为 `openduck`，地区 CN，时区 Asia/Shanghai，配置 2.4 GHz Wi-Fi 和 SSH 公钥。首次启动用独立 5 V 电源接 `PWR IN`。写卡记录见 `openRobotWholeMachine` 提交 `d595bb1` 的 `outputs/2026-12-17-C样机-树莓派系统卡与首启.md`。

| 检查项 | 2026-12-17 的结果 |
|---|---|
| 设备 | Raspberry Pi Zero 2 W Rev 1.0，Debian 13 |
| 无线连接 | wlan0 已连接，2462 MHz |
| 首启与存储 | cloud-init 已完成，根分区 29G，可用 26G |
| SSH | 连续登录成功，服务运行中，已设开机启动 |
| 认证 | 账号密码已锁定，密码与键盘交互认证均关闭。授权文件仅有一把公钥，指纹与写卡电脑一致 |
| 下一步 | 尚未启用 I²C，待检测 BNO055。未安装机器人运行程序 |

登录后可在树莓派上复查。

```bash
hostname
whoami
tr -d '\000' </proc/device-tree/model
echo
cloud-init status
df -h /
systemctl is-active ssh
systemctl is-enabled ssh
hostname -I
```

### 同事怎么接入

**尚未给同事授权。** 现有 `openduck` 账号能免密执行管理员命令。建议每人单独使用普通账号，按实际调试需要追加权限。无需共享私钥或开启密码登录。

1. 同事在自己的电脑上查找公钥。Windows PowerShell 用 `Get-Content "$HOME\.ssh\id_ed25519.pub"`，macOS 或 Linux 用 `cat ~/.ssh/id_ed25519.pub`。
2. 如果没有可用密钥，运行 `ssh-keygen -t ed25519`，按提示保存并设置自己的保护口令。若提示覆盖已有文件，先取消，避免覆盖旧密钥。
3. 同事只发送以 `.pub` 结尾的公钥文件，另通过可信渠道核对 `ssh-keygen -lf ~/.ssh/id_ed25519.pub` 显示的 SHA256 指纹。没有 `.pub` 后缀的同名文件是私钥，留在原电脑。
4. 设备管理员确认人员和权限后，在树莓派上建立独立账号，将核验过的公钥追加到该账号家目录下的 `.ssh/authorized_keys`。目录和文件归该账号所有，权限分别为 `700` 和 `600`。
5. 例如分配的账号为 `duckdev`，同事在同一局域网执行 `ssh duckdev@openduck.local`，首次连接时与管理员核对主机指纹，登录后用 `whoami` 核对身份。结束协作时撤销该账号的授权。

### 连不上先看报错

- `Could not resolve hostname` 初次开机时遇到过。等系统启动后重试，仍失败就检查同一局域网及路由器分配的当前地址。换用地址时也要核对主机指纹。
- `Permission denied (publickey)` 先检查用户名、当前电脑使用的密钥和对应账号的授权文件。
- 出现主机密钥变更警告时先暂停连接，核实设备是否重装、名称是否指向其他机器。

相关资料 · [[C 样机 Open Duck Mini v2 装配与调试速查]] · [树莓派官方 SSH 指南](https://www.raspberrypi.com/documentation/computers/remote-access.html) · [OpenSSH 服务端认证设置](https://man.openbsd.org/sshd_config)
