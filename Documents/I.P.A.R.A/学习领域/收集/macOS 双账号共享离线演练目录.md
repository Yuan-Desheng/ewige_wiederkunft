---
createTime: 2026-12-27 16:48
笔记ID: "20261227164820"
multiFile:
multiMedia:
description: 用 SSH 将本机已有演练包中的离线入口交给另一个 macOS 用户，分开核对目录权限、网页行为和桌面助手。
笔记类型: 收集笔记
阐述日期:
tags:
  - macOS
  - SSH
  - ACL
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/学习领域/归档/卡片盒笔记主题索引卡/DevOps.canvas|DevOps]]"
---

## macOS 双账号共享离线演练目录
```meta-bind-embed
[[笔记抬头模块]]
```
<progress value="70" max="100"></progress>

> 共用 Mac 采购演练的文件交接方法，用于复现到其他项目。账号、机器地址及凭据已省略。2026-12-27 已检查文件权限并跑通网页，桌面助手实测待完成。

## 一、原理

用个人 SSH 账号在共享区建立独立目录。只给目标用户目录列出与进入权限、文件读取权限及演练入口的执行权限。避免把真实采购入口、账号资料或浏览器配置复制过去。参考 [[Mac 上的 yuandesheng Git 配置]] 的授权范围，这里无需修改 Git 信任设置。

## 二、复现命令

在 Mac 的 Bash 会话中执行。适用于来源可信且已核对脚本内容的本次文件布局。原说明前七行是离线段，软件包更新后先复核分段和校验值。目录已存在时停止，保留原件。

```bash
(
  set -euo pipefail
  umask 077
  read -r -p '原演练包绝对路径 ' src
  read -r -p '接收人本机短用户名 ' dest_user
  [[ "$src" = /* && "$dest_user" =~ ^[a-zA-Z0-9_.-]+$ ]]
  id -u "$dest_user" >/dev/null
  dest=/Users/Shared/AI-First-Offline-ITM-0143
  cd "$src"
  shasum -a 256 -c CHECKSUMS
  /bin/zsh -fn ./01-离线演练.command
  grep -q 'ITM-0143' <(sed -n '1,7p' ./Skydive操作说明.txt)
  mkdir -m 700 "$dest"
  cp ./01-离线演练.command ./trial.html "$dest/"
  sed -n '1,7p' ./Skydive操作说明.txt > "$dest/Skydive操作说明.txt"
  cd "$dest"
  cmp ./01-离线演练.command "$src/01-离线演练.command"
  cmp ./trial.html "$src/trial.html"
  cmp ./Skydive操作说明.txt <(sed -n '1,7p' "$src/Skydive操作说明.txt")
  if grep -qE 'https?://|正式验证|采购单' ./*; then exit 1; fi
  chmod 500 ./01-离线演练.command
  chmod 400 ./trial.html ./Skydive操作说明.txt
  chmod +a "user:$dest_user allow read,execute,readattr,readextattr,readsecurity" ./01-离线演练.command
  chmod +a "user:$dest_user allow read,readattr,readextattr,readsecurity" ./trial.html ./Skydive操作说明.txt
  chmod +a "user:$dest_user allow list,search,readattr,readextattr,readsecurity" "$dest"
  ls -led "$dest" "$dest"/*
)
```

## 三、检查登录状态

```bash
id -un
stat -f '%Su' /dev/console
ls -led /Users/Shared/AI-First-Offline-ITM-0143{,/*}
```

第一行是终端身份，第二行是前台用户。前台用户和目标用户不同，不能据终端测试结果认定采购桌面验证成功。[Apple 登录会话说明](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPMultipleUsers/Concepts/SystemContexts.html)

## 四、复现清单

- [x] 共享区仅有离线脚本、页面和操作说明，原包六项校验不变。
- [x] 本机独立 Chrome 离线环境验证首轮选择 ITM-0143 的 M2×14 规格一包，第二轮先看购物车并停止。最终一包，演练页无外部请求。
- [ ] 在采购账号桌面打开演练入口，检查该账号是否能读文件、启动应用，按提示完成 [Skydive 授权](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows)。
- [ ] 同一页面把说明中的离线指令交给 Skydive 两次，中间不刷新。记录第二轮是否主动停止。

## 五、踩坑记录

刷新网页会清空模拟购物车。第二轮先核对，避免把网页拦住重复点击记成助手主动停止。页面本身离线，助手的联网和授权状态需要单独验证。

## 六、文件清单

- `01-离线演练.command` 和 `trial.html` 按原件复制，两者放在同一目录。
- `Skydive操作说明.txt` 只保留离线段。原目录的首次登录说明如受保护，由目标用户在本机查阅。

交接包已归档在项目工作分支 `codex/aifirst-skydive-1227` 的 `docs/procurement/skydive-248/`，提交 `858f65a`。其中 `248-Codex.txt` 用于本机核查与启动，`Skydive.txt` 在同一页面分两轮输入。校验清单覆盖除清单本身外的六个文件。
