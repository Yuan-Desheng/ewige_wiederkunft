---
createTime: 2026-12-25 14:16
笔记ID: "20261225141609"
multiFile:
multiMedia:
description: 已有专属网络、可信指纹和登录授权时才使用的热点方法，首次接入请用读卡器。
笔记类型: 收集笔记
阐述日期:
tags:
  - 机器人
  - OpenDuckMini
  - 树莓派
  - SSH
  - Agent
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/工作领域/归档/卡片盒笔记主题索引卡/3D打印与机器人.canvas|3D打印与机器人]]"
---

## 机器鸭用手机热点联网与 SSH 登录
```meta-bind-embed
[[笔记抬头模块]]
```

<progress value="80" max="100"></progress>

> 已有专属网络、可信指纹和登录授权时才使用的热点方法，首次接入请用读卡器。 来源为 Open Duck Mini v2 C06 的 Zero 2 W 和 Raspberry Pi OS Lite 64 位交接记录。用于复现到其他项目。已省略真实网络名、地址、密码和密钥。

[[Extras/机器人/Open Duck Mini v2/Windows配网/OpenDuck-Windows配网.zip|客户完整资料包]] · [[Extras/机器人/Open Duck Mini v2/Windows配网/04-热点提示词.txt|单独复制本篇提示词]]

**适合已经有专用热点、且电脑能登录小鸭子的人。** 改手机热点名只能帮设备找网络，不能给新电脑授权。这台发出时沿用了调试网络，未预设买家专用热点。首次接手请先用 Windows + Agent，读卡器不兼容时再用 Ubuntu 启动 U 盘。操作见 [[机器鸭用 Windows 读卡器配置 Wi-Fi 与 SSH|读卡器方案]]。

## 先把这段发给你的 Agent

将本篇笔记交给 Agent，再复制下面一段。手机上设置热点、输入口令和核对设备指纹由你亲自完成。换网前先保存本篇，避免断网后无法查看下一步。

```text
我用 Windows 电脑给自己的 Open Duck Mini v2 C06 配网。主板为树莓派 Zero 2 W，原卡已装 Raspberry Pi OS Lite 64 位，用户名 openduck。请按本地能力做只读检查，做不到就一次只教我一步，等我反馈。只操作这台设备。不读出、保存或索要密码、私钥、旧无线网配置或系统镜像。口令由我在不被录屏或记录的本地终端输入。若没有私密输入方式，就让我自己打开终端。不要操作舵机、接线、校准和步态。

请按《04-手机热点联网与SSH登录.md》指导我免取卡接入。第一步只确认我是否有机器鸭记住的专用热点设置、当前电脑是否已获授权，以及热点是否允许两台设备互访。不要向我要具体密码。若缺少专用网络或登录授权，说明缺哪项，改看读卡器篇，暂不修改设置。

条件齐全时，引导我自己配置手机热点，核实 2.4 GHz、名称和安全设置相符。确认供电安全、舵机动力断开后，由我启动树莓派。指导电脑加入热点，先对照可信主机指纹，再用已有授权登录。不要新建钥匙替代已授权钥匙。登录被拒时不要反复试密码或放宽 SSH 限制。

换到家里 Wi-Fi 前让我确认，提醒我换网会断开会话。由我在自己的交互终端使用 nmcli --ask 输入密码。先给我一份掉线后的重连步骤。家庭网登录验证成功后再恢复手机设置。

验证时让电脑和小鸭子都接入家庭局域网。优先用 openduck.local，解析失败再用我从路由器确认的地址。首次连接由我核对树莓派主机指纹，指纹不符或没有可信依据就停下。登录后运行 whoami、hostname 和 nmcli -t -f DEVICE,TYPE,STATE device status，前两项应为 openduck，确认 wlan0 已连接，再由我确认是目标家庭网。报告已验证项、未验证项和下一步，不能把看到设备或工具写卡成功算作登录成功。
```

## 一、先判断能不能免取卡

| Agent 先问你 | 条件不满足时 |
|---|---|
| 你有这台小鸭子已经记住、可以交给你使用的专属网络吗？ | 不用猜原网络密码，改看读卡器篇 |
| 这台电脑已有登录授权，且能核对小鸭子的主机指纹吗？ | 缺公钥授权先用读卡器。仅缺指纹时请联系店铺核对 |
| 手机支持 2.4 GHz，且允许接入的两台设备互相访问吗？ | 确认手机设置，或改用读卡器直接配置家庭网 |

## 二、你设置热点，Agent 协助检查

1. 安卓在个人热点设置中选择 2.4 GHz。iPhone 可在“设置 → 通用 → 关于本机 → 名称”修改设备名，在“个人热点”打开“允许其他人加入”，如有“最大兼容性”也打开。先记下原设置。
2. 只有在你有专属网络设置时，才把名称、密码和加密方式设成机器鸭已保存的值。大小写和空格都要一致。不要使用他人的网络凭据。
3. 电脑加入热点。按收货指南确认供电和舵机动力隔离后，由你启动树莓派，等一两分钟。请 Agent 帮你确认两台设备能否互访。不要把电脑的 USB 线插到微雪板上尝试联网。

## 三、在 Windows 登录并换到家庭 Wi-Fi

在 PowerShell 输入下行。这里假定已授权的私钥叫 duck，实际名字不同要改路径。登录前通过交接记录核对树莓派主机指纹，不能确认时不要接受。

```powershell
ssh -o IdentitiesOnly=yes -i "$HOME\.ssh\duck" openduck@openduck.local
```

如果电脑原来用默认钥匙登录成功，也可以用下行。

```powershell
ssh openduck@openduck.local
```

进入小鸭子的命令行后，先检查身份。两行都应显示 openduck。

```bash
whoami
hostname
```

确认家里有 2.4 GHz 网络后，把 HomeWiFi 换成真实名称，保留引号。在提示出现后由你自己输入无线网密码。

```bash
nmcli device wifi list
sudo nmcli --ask device wifi connect "HomeWiFi"
```

小鸭子换网时，原来的 SSH 窗口可能马上断开。让电脑也改连家里路由器，再运行前面的登录命令。路由器里的设备地址可能变了。登录后用下列命令确认当前网络，完成后再恢复手机原设置。

```bash
nmcli -t -f NAME,DEVICE connection show --active
hostname -I
nmcli -t -f DEVICE,TYPE,STATE device status
```

## 四、完成检查

- [ ] 确认机器鸭已保存专属网络，手机打开热点后能自动重连。
- [ ] 在热点下用已授权的电脑试登录。
- [ ] 你的电脑和小鸭子能互访。换到家庭网后重新登录成功。
- [ ] 独立登录后，请店铺协助核对并清理不再使用的旧授权。

## 五、连接失败时看这里

- **手机只显示一台设备**　核对频段、名称、密码和加密方式。Zero 2 W 只能用 2.4 GHz。只改名称一般不够。
- **找不到 openduck.local**　热点可能不转发设备名。用实际分配给小鸭子的地址替换命令中 @ 后面的部分。不要照搬以前的地址。
- **连接超时**　确认双方都在线、热点无设备隔离。仍超时，检查 SSH 服务和网络，不要把 SSH 端口开放到公网。
- **Permission denied**　已经连到登录服务，但身份没通过。确认账号和私钥。不要向任何人提供私钥，也不要使用调试电脑的私钥。
- **第一次根本登不上去**　不能靠登录后才能执行的命令解决。改用读卡器，或由店铺安排现场协助。

## 六、文件清单与依据

| 项目 | 如何处理 |
|---|---|
| 电脑上的 duck 私钥 | 仅留在你的电脑，已有授权时不要重新生成覆盖 |
| duck.pub 公钥 | 应与树莓派登记的公钥对应 |
| 树莓派主机指纹 | 由可信交接记录或读卡器工具提供，与电脑公钥指纹用途不同 |

参考 [苹果个人热点](https://support.apple.com/zh-cn/119837)、[树莓派无线网设置](https://www.raspberrypi.com/documentation/computers/configuration.html)、[Zero 2 W 规格](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/)、[远程连接](https://www.raspberrypi.com/documentation/computers/remote-access.html)。这套方法尚未在你的手机上验证。

### 店铺留档

本机附件位于 Extras。跨电脑取件请在 openRobotWholeMachine 的 codex/duck-packing-1222 分支打开 `outputs/2026-12-25-OpenDuck-Windows配网/`。转发该目录里的 ZIP 即可。
