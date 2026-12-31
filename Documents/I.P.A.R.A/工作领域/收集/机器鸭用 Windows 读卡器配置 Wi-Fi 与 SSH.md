---
createTime: 2026-12-25 14:16
笔记ID: "20261225141610"
multiFile:
multiMedia:
description: 本单首次接入先用 Windows + Agent，通过 WSL 2 和 USB 读卡器离线配网，备用 Ubuntu 启动 U 盘。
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

## 机器鸭用 Windows 读卡器配置 Wi-Fi 与 SSH
```meta-bind-embed
[[笔记抬头模块]]
```

<progress value="80" max="100"></progress>

> 本单首次接入先用 Windows + Agent，通过 WSL 2 和 USB 读卡器离线配网，备用 Ubuntu 启动 U 盘。 来源为 Open Duck Mini v2 C06 的 Zero 2 W 和 Raspberry Pi OS Lite 64 位交接记录。用于复现到其他项目。已省略真实网络名、地址、密码和密钥。

[[Extras/机器人/Open Duck Mini v2/Windows配网/OpenDuck-Windows配网.zip|客户完整资料包]] · [[Extras/机器人/Open Duck Mini v2/Windows配网/01-Windows首选提示词.txt|单独复制本篇提示词]]

**先用 Windows + Agent，不用提前做启动 U 盘。** 全部解压到电脑本地新文件夹，把 [[Extras/机器人/Open Duck Mini v2/Windows配网/01-Windows首选提示词.txt|01 首选提示词]] 交给电脑上的 Agent。它可以帮你检查、解释和准备命令。钥匙口令、Wi-Fi 密码和写入确认由你在自己的终端输入，输入密码时屏幕不会显示字符。

[[Extras/机器人/Open Duck Mini v2/Windows配网/Windows配网.pdf|手机查看 PDF]] · [[Extras/机器人/Open Duck Mini v2/Windows配网/Windows配网.html|网页说明]] · [[Extras/机器人/Open Duck Mini v2/Windows配网/02-Ubuntu备用提示词.txt|02 备用提示词]] · [[Extras/机器人/Open Duck Mini v2/Windows配网/03-回到Windows后继续.txt|03 登录提示词]]

## 一、先认识这张卡

小鸭子用的是树莓派 Zero 2 W，32 GB 原卡上已经有系统和程序。Windows 通常只能打开小分区 `bootfs`。真正要写入的 Wi-Fi 设置和登录公钥在另一个分区 `rootfs`。首选方案用 WSL 2 在 Windows 里运行 Linux，通过 usbipd-win 临时接管 USB 读卡器。电脑仍用 Windows，安装组件时可能需要重启。

| 看到的情况 | 接下来做什么 |
|---|---|
| 有普通 Intel 或 AMD Windows 10/11 电脑、USB 读卡器 | 先做第二节，再走第三节 |
| 不能使用 WSL 2、读卡器无法接入或只看见 USB 设备没看到磁盘 | 释放读卡器后，按第四节用备用 U 盘 |
| 只有内置非 USB 卡槽 | 不强行转发，可按第四节试用 Ubuntu 识别原卡 |
| 卡片异常、脚本摘要不一致、主机或公钥指纹不对、写入或卸载失败 | 停下并联系店铺。换路线不能解决身份或数据异常 |
| 已有机器鸭记住的专属热点、获授权电脑和可信主机指纹 | 可另看 [[机器鸭用手机热点联网与 SSH 登录|热点说明]]，本单首次配置跳过 |

只用自己的可信电脑和原卡。准备可见的 **2.4 GHz WPA2 个人网络**，网络名 1–32 字节，密码 8–63 个可打印的英文字符、数字、空格或符号。企业网、网页认证、隐藏网络和仅 WPA3 网络不适用。确认正常关机并断电才取卡，建议先备份原卡。遇到格式化、修复、初始化一律取消。不要刷机，不要用微雪板 USB 线代替网络连接。

## 二、在 Windows 准备好电脑钥匙

在解压目录空白处右键，选“在终端中打开”，使用 PowerShell。请勿把私钥、卡镜像或密码发给 Agent。需要输入口令时，离开录屏、共享屏幕或带记录的 Agent 终端。

### 1. 让 Agent 先检查

```powershell
Get-FileHash .\Check-Windows.ps1
Get-FileHash .\duck_wifi.py
```

与下列 SHA256 比较，忽略大小写。摘要用于核对复制是否完整，资料请从店铺获取。

```text
ce51a8b573d7a616e9fc764b5d300cd701d3376512354f7db1acc9370c77e338  Check-Windows.ps1
94e21fffb7cf9a1bb5f3d8da650676b9e0e77ac288c4d216cb5b9ea2cc08f771  duck_wifi.py
```

```powershell
.\Check-Windows.ps1
```

这一步只列出工具和设备。若电脑限制运行脚本，不改执行策略，按下一组命令手动核对。缺少的命令先跳过，遇到安装提示先取消。安装组件需你同意，备用路线不需要 WSL 或 usbipd。

```powershell
Get-Command ssh.exe
Get-Command ssh-keygen.exe
Get-Disk
wsl --list --verbose
usbipd list
Test-Path "$HOME\.ssh\duck"
Test-Path "$HOME\.ssh\duck.pub"
```

### 2. 在自己的 PowerShell 生成钥匙

没有 ssh 或 ssh-keygen 时，在 Windows 的“可选功能”添加 **OpenSSH 客户端**。如果 duck 和 duck.pub 已经成对存在且属于你，跳过生成。只有一个文件或不清楚来源就停下。两者都不存在才运行下列命令，自己设置并记好钥匙口令，出现覆盖提示请拒绝。

```powershell
New-Item -ItemType Directory -Force "$HOME\.ssh" | Out-Null
ssh-keygen -t ed25519 -C duck -f "$HOME\.ssh\duck"
```

拍下公钥指纹中以 SHA256 开头的部分。确认解压目录没有同名公钥，再复制。

```powershell
ssh-keygen -lf "$HOME\.ssh\duck.pub"
if (Test-Path .\duck.pub) { throw 'Stop. Check existing duck.pub' } else { Copy-Item -LiteralPath "$HOME\.ssh\duck.pub" -Destination .\duck.pub }
```

**duck 不带后缀，是私钥，只留在电脑里。** duck.pub 是可以登记到树莓派的公钥。两条路线使用这一对钥匙。

## 三、首选 Windows + Agent

### 1. 确认 Windows 能临时使用读卡器

在 `wsl --list --verbose` 中确认 Ubuntu 的 VERSION 为 2。推荐已初始化的 Ubuntu 24.04。没有时，经本人同意可在管理员 PowerShell 运行下面缺少的安装项。电脑若要求重启，请保存工作并按提示重启。首次打开 Ubuntu 要创建本地 Linux 用户和口令。受管理的电脑请先联系管理员，不降级安全设置。

```powershell
wsl --install -d Ubuntu-24.04
winget install --interactive --exact --id dorssel.usbipd-win
```

usbipd-win 会安装服务和防火墙规则，绑定后共享设置会保留。仅在可信网络、可信 WSL 环境使用。Windows 打开 Ubuntu 并保持运行。下例按实际发行版名称替换。在解压文件夹的 PowerShell 中执行，进入 Linux 后核对目录。

```powershell
wsl -d Ubuntu-24.04 --cd "$PWD"
```

```bash
pwd
ls duck_wifi.py duck.pub
command -v python3 ssh-keygen lsblk mount umount
```

若缺命令，先让 Agent 确认 Ubuntu 软件源可用，经同意在 Ubuntu 中执行 `sudo apt update` 和 `sudo apt install python3 openssh-client util-linux mount`。工具不要求 WSL 运行 NetworkManager。

### 2. 只把读卡器交给 WSL

另开 PowerShell，插读卡器前后各看一次 `usbipd list` 和 `Get-Disk`。对照新增设备、型号和约 32 GB 容量。关掉卡上打开的文件及资源管理器窗口。不要选系统盘、移动硬盘或 USB 集线器。不能唯一确定就停下。同一读卡器无需反复拔插。

在管理员 PowerShell 执行下面几行。输入**刚刚核对的**读卡器 BUSID，记下原状态。已经 Shared 的跳过 bind，已经 Attached 或被占用的先停下。只对本次确认的读卡器使用这些命令。不加强制参数，保留这个窗口用于恢复。接入期间 Windows 暂时不能用该读卡器，运行中的其他 WSL 2 发行版也能看到它。

```powershell
$bus = Read-Host 'Reader BUSID'
usbipd bind --busid $bus
usbipd attach --wsl --busid $bus
usbipd list
```

返回 Ubuntu，检查是否出现同一读卡器下的两个分区。应看到约 32 GB 的 USB 磁盘、vfat 的 bootfs 和 ext4 的 rootfs，挂载点都为空。不能只凭 lsusb 就判断可以配网。普通 `wsl --mount` 不支持这类读卡器。

```bash
lsblk -p -o NAME,TYPE,SIZE,TRAN,FSTYPE,LABEL,MOUNTPOINTS
sudo python3 -I -B ./duck_wifi.py
```

先看 lsblk 结果再运行脚本。若 WSL 只看见 USB 设备却看不见磁盘，按本节第 4 步释放后转备用。若看见磁盘但标签、容量或系统异常，先停下。

### 3. 先检查，再由你写卡

只有显示 **CHECK OK** 后才继续。将 Windows key 与电脑上拍下的公钥指纹逐字核对，另存 Pi host key 的 SHA256，登录时要用。回到自己的私密 Ubuntu 终端，仍在同一目录执行下面一行。

```bash
sudo python3 -I -B ./duck_wifi.py --apply
```

两组指纹都要与检查时相同。输入 `YES`，输入家庭 Wi-Fi 名称，再输入两遍密码。确认无误后输入 `SAVE`。脚本添加公钥，新建或更新此卡的 OpenDuck-Home 配置，保留其他网络和公钥。Wi-Fi 凭据会保存在卡上，请妥善保管原卡。**READY** 表示写入、回读和卸载完成。此时还没有验证联网。

### 4. 释放读卡器

先在 Ubuntu 重新运行 lsblk，确认读卡器两个分区均未挂载，关闭占用设备的程序。再回到保留的管理员 PowerShell，先看状态。仅在已接入时执行 detach，只有本次新绑定的读卡器才执行 unbind。每步检查结果，最后确认恢复接入前的状态。未成功卸载时不要拔卡。

```powershell
usbipd list
usbipd detach --busid $bus
usbipd unbind --busid $bus
usbipd list
```

Windows 重新看到卡后，取消格式化提示，安全弹出。成功后**直接跳到第五节**。兼容性不足且没写入时，再用下面的备用方案。

## 四、备用 Ubuntu 启动 U 盘

把 [[Extras/机器人/Open Duck Mini v2/Windows配网/02-Ubuntu备用提示词.txt|备用提示词]] 给 Agent。提前把 PDF 和 Windows 公钥指纹存到手机，电脑重启后 Agent 可能不在线。已准备钥匙的不用重做第二节。

1. **先拔掉读卡器和其他移动硬盘。** 准备可清空的 16 GB 或更大 U 盘，用 [Rufus](https://rufus.ie/) 选择 [Ubuntu Desktop 24.04 LTS](https://releases.ubuntu.com/24.04/) 的 AMD64 桌面 ISO。按 [Ubuntu 制盘说明](https://ubuntu.com/desktop/docs/en/latest/how-to/create-a-bootable-usb-stick/) 核对目标和容量，确认后制作。**制作时会清空选中的 U 盘。** 完成后安全弹出 U 盘。
2. 插入小鸭子的读卡器。核对原卡的 bootfs 盘符和容量，把解压目录中的 `duck_wifi.py` 和 `duck.pub` 两个文件复制到 bootfs 最外层。不要复制私钥，不要覆盖同名文件。确认文件名没有多出的 .txt。安全弹出读卡器并拔下。
3. 插入启动 U 盘，重启电脑，从一次性启动菜单选择该 U 盘。选择 **Try Ubuntu / 试用 Ubuntu**，不要安装。遇到恢复密钥或安全限制就停下，请电脑管理员协助。
4. 进入 Ubuntu 桌面后才插读卡器。只在“文件”中打开 bootfs，不点 rootfs。若系统自动打开 rootfs，先关闭它的窗口，在“磁盘”里核准同一张卡的 rootfs，仅卸载该分区。无法分辨就停下。在 bootfs 空白处右键选择“在终端打开”。

```bash
lsblk -p -o NAME,TYPE,SIZE,TRAN,FSTYPE,LABEL,MOUNTPOINTS
sha256sum duck_wifi.py
sudo python3 -I -B ./duck_wifi.py --live
```

确认 bootfs 挂在 /media/ 下、rootfs 未挂载、脚本摘要与第二节一致，再执行检查。看到 **CHECK OK** 后对照 Windows 公钥指纹，拍下 Pi host key，亲自执行下行。

```bash
sudo python3 -I -B ./duck_wifi.py --live --apply
```

再次核对两组指纹，输入 YES、Wi-Fi 名称、两遍密码，最后输入 SAVE。出现 **READY** 后关闭终端和文件窗口，确认 rootfs 已卸载，安全弹出读卡器。关闭试用系统，按提示拔掉启动 U 盘，回到 Windows。

## 五、两条路线最后都要验证 SSH

把 [[Extras/机器人/Open Duck Mini v2/Windows配网/03-回到Windows后继续.txt|03 登录提示词]] 给 Agent。小鸭子断电时装回原卡，核实供电和开关接线，确认舵机动力已隔离后只给树莓派上电。不确定就先联系店铺。等一两分钟，电脑接入同一家庭局域网，在自己的 PowerShell 运行下行。

```powershell
ssh -o HostKeyAlgorithms=ssh-ed25519 -o IdentitiesOnly=yes -i "$HOME\.ssh\duck" openduck@openduck.local
```

首次连接时对照 **Pi host key**，完全相同才输入 `yes`。提示 passphrase 时输入电脑钥匙口令。主机身份警告或指纹不一致就停下，不删记录、不跳过校验。登录后逐行执行以下命令。

```bash
whoami
hostname
nmcli -t -f DEVICE,TYPE,STATE device status
nmcli -t -f NAME,DEVICE connection show --active
```

- [ ] 前两行结果都是 `openduck`。
- [ ] 无线接口 wlan0 已连接，活动连接为 `OpenDuck-Home`，路由器中能确认小鸭子在目标家庭网。
- [ ] 退出后能再次登录。验证成功后可请店铺协助核对并清理不用的旧授权。不要启动步态或舵机程序。

## 六、停在哪一步就查哪一步

| 屏幕提示 | 处理 |
|---|---|
| STOP 或卸载报错 | 停止操作，保留最后一行错误，勿强拔。写入过程中中断可能已有部分更改，请联系店铺 |
| 找不到 openduck.local | 在路由器已连接设备列表确认小鸭子的实际地址，只替换命令里 @ 后面的部分 |
| 连接超时 | 检查 2.4 GHz 家庭网、路由器设备隔离和设备是否在线。不向公网开放 SSH |
| Permission denied | 核对账号、电脑钥匙和已登记公钥。不要反复猜密码、借用他人私钥或放宽 SSH 设置 |
| 需要协助 | 只提供所在步骤和已打码的错误提示。不要分享密码、私钥或整卡数据 |

工具文件为 [[Extras/机器人/Open Duck Mini v2/Windows配网/Check-Windows.ps1|Windows 只读检查]] 和 [[Extras/机器人/Open Duck Mini v2/Windows配网/duck_wifi.py|离线配网工具]]。此流程针对本单原卡，尚未在你的电脑、读卡器和家庭网络上实测。

参考 [微软 WSL 安装](https://learn.microsoft.com/windows/wsl/install)、[WSL 的 USB 接入](https://learn.microsoft.com/windows/wsl/connect-usb)、[磁盘挂载限制](https://learn.microsoft.com/windows/wsl/wsl2-mount-disk)、[Windows OpenSSH](https://learn.microsoft.com/windows-server/administration/openssh/openssh_keymanagement)、[试用 Ubuntu](https://ubuntu.com/desktop/docs/en/latest/tutorial/try-ubuntu-desktop/)、[NetworkManager 配置](https://networkmanager.dev/docs/api/latest/nm-settings-keyfile.html) 和 [树莓派远程访问](https://www.raspberrypi.com/documentation/computers/remote-access.html)。

## 可直接复制给 Agent 的提示词

### 01-Windows首选提示词

```text
请按《Windows读卡器配网与SSH登录.md》帮我给自己的 Open Duck Mini v2 原装 32 GB 卡配网。首选 Windows + Agent。先只读检查，能在本机做的检查由你完成，不能操作时一次只教我一步。使用包内原版工具，不在线改写脚本，不操作机器人运动功能。任何密码、私钥、卡镜像、旧网络配置都不读取、不上传。需要口令或确认时，把命令给我，由我在无记录的本地终端完成。

1. 先检查 OpenSSH、WSL 2 的 Ubuntu、usbipd-win 和读卡器。核对脚本摘要后可运行 Check-Windows.ps1，受限时按笔记逐条检查，不能绕过策略。需要安装软件、管理员权限、重启或改 USB 共享时，先解释影响并等我确认。只用我自己的可信环境。
2. 检查 duck 钥匙对是否已存在，只核对公钥指纹。需要新建时让我亲自生成，不能覆盖旧文件。仅复制 duck.pub 到本地解压目录。取卡前由我确认已关机断电。拒绝初始化、修复或格式化。按接入前后差异核实 USB 读卡器及容量，让我确认唯一 BUSID，记录原共享状态。不要转发其他设备，不用强制选项。
3. 保持 WSL 2 运行。按笔记绑定并接入后用 lsblk 确认同一张卡的 bootfs 与 rootfs 都未挂载，在解压目录运行不带 --apply 的只读检查。若 WSL 不支持读卡器，确认已卸载后解除接入，恢复原共享状态，再问我是否切换 02。若卡、账号、指纹或文件校验异常，停下联系店铺，不以备用方案跳过检查。
4. 见到 CHECK OK 后让我核对 Windows key、保存 Pi host key。我本人运行带 --apply 的命令并核对指纹，亲自输入 YES、网络名、密码和 SAVE。你不要替我输入或记录。只有 READY 且已正常卸载才能按笔记断开并继续 03。STOP 时核对挂载状态，不强拔、不盲目重试。
```

### 02-Ubuntu备用提示词

```text
我的 Windows 环境不能用首选读卡器方案，准备改用 Ubuntu 启动 U 盘。请先读《Windows读卡器配网与SSH登录.md》备用部分。如果上一步是错卡、指纹异常、已尝试写入但没有 READY 或卸载失败，请停止，不要换系统强行操作。先确认 WSL 已释放读卡器，恢复本次更改的 USB 共享状态。

一次只教我一步。只处理我的机器鸭原卡。电脑沿用刚才的 duck 钥匙对，没有才按笔记在 Windows 新建，绝不覆盖。不读取私钥、密码、原网络或卡镜像。不要让任何密码进入对话、日志或录屏。提醒我提前将 PDF 和 Windows 公钥指纹保存在手机，Ubuntu 里可能没有 Agent。

制盘前让我拔掉读卡器及其他移动硬盘，确认可清空的空 U 盘和容量，由我在 Rufus 中亲自确认。只试用 Ubuntu，不安装、不改 Windows 分区或安全设置。制盘完成弹出 U 盘，再插读卡器。核对原卡后，只将已核验的 duck_wifi.py 和 duck.pub 放到 bootfs 顶层，不覆盖已有文件。先安全弹出读卡器，再从 U 盘启动。

请在重启前把后续步骤交给我。试用 Ubuntu 后才插卡，只打开 bootfs，保持 rootfs 未挂载。先运行带 --live 的检查，核对两组指纹，看到 CHECK OK 后我本人运行带 --live --apply 的命令，自己输入 YES、网络名、密码和 SAVE。STOP 就停下，不操作舵机。READY 后按 PDF 弹出并关机，回 Windows 后用 03 继续。
```

### 03-回到Windows后继续

```text
我已完成读卡器操作，现在在 Windows，请接着验证我的 Open Duck Mini v2 是否能登录。不要重新制作 U 盘或写卡。先问我工具是否显示 READY、是否保存了 Pi host key 指纹、是否断电装回原卡，以及供电和舵机动力隔离是否已确认。缺任何一项请说明下一步，不要猜测成功或让我盲目通电。

确认树莓派已启动、电脑接入同一家庭网后，检查 Windows 是否有 ssh 和原来创建的 duck 钥匙文件，只检查是否存在，不读取私钥。请指导我在自己的 PowerShell 运行
ssh -o HostKeyAlgorithms=ssh-ed25519 -o IdentitiesOnly=yes -i "$HOME\.ssh\duck" openduck@openduck.local
由我核对 Pi host key，亲自输入钥匙口令，不要收集密码。身份不符就停下，不能删除旧指纹或关闭校验。只查联网和登录，不启动运动程序。

验证时让电脑和小鸭子都接入家庭局域网。优先用 openduck.local，解析失败再用我从路由器确认的地址。首次连接由我核对树莓派主机指纹，指纹不符或没有可信依据就停下。登录后运行 whoami、hostname、nmcli -t -f DEVICE,TYPE,STATE device status 和 nmcli -t -f NAME,DEVICE connection show --active，前两项应为 openduck，确认 wlan0 已连接 OpenDuck-Home，再由我确认是目标家庭网。报告已验证项、未验证项和下一步，不能把看到设备或工具写卡成功算作登录成功。
```

### 店铺留档

本机附件位于 Extras。跨电脑取件请在 openRobotWholeMachine 的 codex/duck-packing-1222 分支打开 `outputs/2026-12-25-OpenDuck-Windows配网/`。转发该目录里的 ZIP 即可。

### 附录　Check-Windows.ps1 完整源码

```powershell
# Read-only inventory. No administrator rights, USB changes or card writes.
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'Run in Windows PowerShell.' }
$missing = @()
foreach ($tool in 'ssh.exe','ssh-keygen.exe','wsl.exe','usbipd.exe') {
    $found = Get-Command $tool -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { Write-Host "[FOUND] $tool" }
    else { $missing += $tool; Write-Host "[MISSING] $tool" }
}
if ($missing -notcontains 'wsl.exe') {
    Write-Host 'Check for an initialized Ubuntu distribution with VERSION 2. Cancel any installer prompt.'
    & wsl.exe --list --verbose
    if ($LASTEXITCODE -ne 0) { Write-Warning 'WSL not ready.' }
}
if ($missing -notcontains 'usbipd.exe') {
    & usbipd.exe list
    if ($LASTEXITCODE -ne 0) { Write-Warning 'USB service unavailable.' }
}
try {
    Get-Disk | Select-Object -Property @('Number','BusType','Size','IsBoot','IsSystem','IsReadOnly') | Format-Table -AutoSize
} catch { Write-Warning 'Cannot check disks. Do not guess the card.' }
$key = Join-Path $HOME '.ssh\duck'
$secretExists = Test-Path -LiteralPath $key -PathType Leaf
$publicExists = Test-Path -LiteralPath "$key.pub" -PathType Leaf
if ($secretExists -and $publicExists) {
    Write-Host 'Existing duck pair. Do not overwrite. Verify ownership.'
    if ($missing -notcontains 'ssh-keygen.exe') { & ssh-keygen.exe -lf "$key.pub" }
} elseif ($secretExists -or $publicExists) {
    throw 'Incomplete key pair. Stop. Do not overwrite.'
} else { Write-Host 'No duck pair yet.' }
Get-FileHash -LiteralPath (Join-Path $PSScriptRoot 'duck_wifi.py') -Algorithm SHA256 | Select-Object -ExpandProperty Hash
Write-Host 'INVENTORY ONLY. Reader compatibility is still unknown.'
```

### 附录　duck_wifi.py 完整源码

```python
"""Open Duck original 32 GB card. Check first, apply only on explicit request."""
import argparse
from contextlib import contextmanager
import warnings
import uuid
import getpass
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import sys

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def candidate(rows, live, source):
    boots = [r for r in rows if r['type']=='part' and r['label']=='bootfs'
             and r['fstype']=='vfat' and r['pkname']]
    check(len(boots)==1, '需要唯一的 bootfs。请核对读卡器及分区。')
    boot=boots[0]
    disk=boot['pkname']
    disks=[r for r in rows if r['path']==disk and r['type']=='disk']
    check(len(disks)==1, '无法确定物理磁盘。')
    dev=disks[0]
    check(dev['tran']=='usb' or (live and re.fullmatch(r'/dev/mmcblk[0-9]+',disk)),
          '未识别为支持的读卡器。')
    check(28000000000 <= dev['size'] <= 35000000000, '仅适用 32 GB 原卡。')
    children=[r for r in rows if r['pkname']==disk]
    roots=[r for r in children if r['type']=='part' and r['fstype']=='ext4'
           and r['label']=='rootfs']
    check(len(children)==2 and len(roots)==1, '同一张卡应有 bootfs 和 rootfs 两个分区。')
    root=roots[0]
    for row in (dev,boot,root):
        check(row['ro'] in (False,0) and row['path'].startswith('/dev/'), '设备只读或路径异常。')
        mounts=[m for m in row['mountpoints'] if m]
        if row is boot and live:
            check(mounts==[str(source)] and str(source).startswith('/media/'),
                  '请从本卡 bootfs 顶层运行。')
        else:
            check(not mounts, '分区已挂载。停止并检查，不能强制卸载。')
    check(boot['partuuid'] and root['partuuid'] and boot['partuuid']!=root['partuuid'],
          '无法核对分区标识。')
    check(not any(r['pkname'] in (root['path'],boot['path']) for r in rows),
          '分区正在使用。')
    return (root['path'],boot['path'],dev['size'],boot['partuuid'],root['partuuid'])

def detect(live,source):
    columns='PATH,LABEL,FSTYPE,MOUNTPOINTS,PKNAME,TYPE,SIZE,TRAN,RO,PARTUUID'
    rows=json.loads(subprocess.check_output(['lsblk','-Jblp','-o',columns]))['blockdevices']
    return candidate(rows,live,source)

@contextmanager
def mounted(device,write):
    # Never recursively delete a mount point, even when umount fails.
    path=Path(tempfile.mkdtemp(prefix='duck-card-',dir='/run'))
    options=('rw' if write else 'ro,noload')+',nodev,nosuid,noexec'
    try:
        subprocess.run(['mount','-t','ext4','-o',options,device,str(path)],check=True)
        try:
            yield path
        finally:
            subprocess.run(['umount',str(path)],check=True)
    finally:
        if not path.is_mount():
            path.rmdir()

def safe(base, name):
    p = base
    for part in name.split('/'):
        p = p / part
        check(not p.is_symlink() and not p.is_mount(), 'Unexpected link or mount: '+name)
    if p.exists():
        check(p.is_file() or p.is_dir(), 'Unexpected file type: '+name)
    return p

def fp(key):
    out=subprocess.run(['ssh-keygen','-l','-f','-'], input=key+b'\n',
                       capture_output=True,check=True).stdout.split()
    return out[1].decode('ascii')

def inspect_card(boot, root):
    check(safe(root,'etc/hostname').read_text().strip()=='openduck','Wrong hostname.')
    check(safe(root,'home/openduck/duck-install/check_runtime_offline.py').is_file(),
          'Preinstalled runtime not found. Stop and contact the shop.')
    rows=[x.split(':') for x in safe(root,'etc/passwd').read_text().splitlines()
          if x.startswith('openduck:')]
    check(len(rows)==1 and rows[0][5]=='/home/openduck','Wrong account.')
    uid,gid=map(int,rows[0][2:4])
    check(uid>0 and gid>0 and safe(root,'home/openduck').stat().st_uid==uid,'Unexpected owner.')
    nm=safe(root,'etc/NetworkManager/system-connections')
    check(nm.is_dir(),'Missing NetworkManager profiles folder.')
    pub=safe(boot,'duck.pub').read_bytes().strip().split()
    check(len(pub)>=2 and pub[0]==b'ssh-ed25519','Expected the Windows .pub file, not a private key.')
    key=b' '.join(pub[:2])
    host=safe(root,'etc/ssh/ssh_host_ed25519_key.pub').read_bytes().strip()
    check(host.startswith(b'ssh-ed25519 '),'Missing device public key.')
    ak=safe(root,'home/openduck/.ssh/authorized_keys')
    if ak.parent.exists():
        check(ak.parent.stat().st_uid==uid and not ak.parent.stat().st_mode & 0o022,
              'Unexpected SSH folder permissions.')
    if ak.exists():
        check(ak.is_file() and ak.stat().st_uid==uid and ak.stat().st_nlink==1,
              'Unexpected authorized_keys ownership.')
    profile=safe(nm,'openduck-home.nmconnection')
    check(not profile.exists() or (profile.is_file() and
          profile.stat().st_uid==0 and profile.stat().st_nlink==1 and
          b'id=OpenDuck-Home' in profile.read_bytes().splitlines()),'Name conflict.')
    return uid,gid,ak,key,fp(key),fp(host),profile

def wifi(ssid,passwd):
    check(1<=len(ssid.encode())<=32 and not any(c in ssid for c in '\n\r\0'),
          'Wi-Fi name must be 1 to 32 bytes.')
    check(re.fullmatch('[ -~]{8,63}',passwd),'Use a WPA2 password of 8-63 printable ASCII characters.')
    # NetworkManager accepts the SSID as a semicolon-terminated byte array.
    raw=''.join(str(c)+';' for c in ssid.encode())
    pwd=passwd.replace('\\','\\\\').replace(' ','\\s')
    data=('[connection]\nuuid='+str(uuid.uuid4())+'\nautoconnect=true\nautoconnect-priority=100\nid=OpenDuck-Home\ntype=wifi\ninterface-name=wlan0\n'
          '[wifi]\nmode=infrastructure\nssid='+raw+'\n[wifi-security]\nkey-mgmt=wpa-psk\npsk='+pwd+
          '\n[ipv4]\nmethod=auto\n[ipv6]\nmethod=auto\n')
    return data.encode()

def atomic(path,data,uid,gid):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        temp=Path(f.name)
        try:
            os.fchmod(f.fileno(),0o600)
            os.fchown(f.fileno(),uid,gid)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
            os.replace(temp,path)
        finally:
            temp.unlink(missing_ok=True)

def save(info,profile):
    uid,gid,ak,key,_,_,target=info
    if not ak.parent.exists():
        ak.parent.mkdir(mode=0o700)
        os.chown(ak.parent,uid,gid)
    old=ak.read_bytes() if ak.exists() else b''
    if not any(row.split()[:2]==key.split() for row in old.splitlines()):
        check(not any(key.split()[1] in row.split() for row in old.splitlines()),
              'Existing restricted key. Please contact support.')
        merged=old+(b'\n' if old and not old.endswith(b'\n') else b'')+key+b' duck-owner\n'
        atomic(ak,merged,uid,gid)
    atomic(target,profile,0,0)
    os.sync()
    check(target.stat().st_uid==0 and ak.stat().st_uid==uid and target.read_bytes()==profile and stat.S_IMODE(target.stat().st_mode)==0o600
          and any(row.split()[:2]==key.split() for row in ak.read_bytes().splitlines()),
          'Read-back failed. Keep card powered off and contact support.')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--live',action='store_true',help='Ubuntu Live, running from bootfs')
    parser.add_argument('--apply',action='store_true',help='interactive setup after inspection')
    args=parser.parse_args()
    check(os.geteuid()==0, '请在 Linux 终端用 sudo 运行。')
    check(args.live != ('microsoft' in os.uname().release.lower()),
          'WSL 下不要加 --live。试用 Ubuntu 时请加 --live。')
    os.umask(0o077)
    warnings.simplefilter('error',getpass.GetPassWarning)
    source=Path(__file__).resolve().parent
    device=detect(args.live,source)
    print('32 GB / bootfs + rootfs:',device[1],device[0])
    with mounted(device[0],False) as root:
        info=inspect_card(source,root)
        print('Windows key / 核对电脑公钥指纹:',info[4])
        print('Pi host key / 保存树莓派主机指纹:',info[5])
        print('OpenDuck-Home /', '将更新已有配置' if info[-1].exists() else '将新建配置')
        identity=info[:2]+info[3:6]+(info[-1].exists(),)
    if not args.apply:
        print('CHECK OK / 只读核对完成，rootfs 已卸载。尚未写入。')
        return
    check(sys.stdin.isatty() and sys.stderr.isatty(),'请打开自己的交互终端。')
    check(input('两组指纹与检查时一致，授权此电脑请输入 YES: ').strip()=='YES','已取消。')
    ssid=input('2.4 GHz Wi-Fi 名称 / SSID: ')
    pwd=getpass.getpass('Wi-Fi 密码 / password (hidden): ')
    check(pwd==getpass.getpass('再输一次 / repeat: '),'两次输入不同。')
    profile=wifi(ssid,pwd)
    print('将添加电脑公钥并写入 OpenDuck-Home。保留其他网络与已授权的公钥。')
    check(input('确认写入请输入 SAVE: ').strip()=='SAVE','已取消。')
    check(detect(args.live,source)==device,'卡片发生变化，停止。')
    with mounted(device[0],True) as root:
        current=inspect_card(source,root)
        check(current[:2]+current[3:6]+(current[-1].exists(),)==identity,'身份变化，停止。')
        save(current,profile)
    print('READY / 写入回读完成，rootfs 已卸载。尚未验证联网和 SSH。')

if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,subprocess.CalledProcessError,EOFError,KeyboardInterrupt,
            getpass.GetPassWarning,KeyError,IndexError,TypeError) as exc:
        print('STOP / 未完成。请检查挂载状态，勿强拔或格式化。',
              str(exc) if type(exc) is ValueError else type(exc).__name__)
        sys.exit(1)
```
