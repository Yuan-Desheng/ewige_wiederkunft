---
createTime: 2026-11-24 20:30
笔记ID: 20261124203016
multiFile:
multiMedia:
description: 记录共用 Mac 的 TK-SEA 工作目录、旧检出归档，以及 Git 署名、SSH 和 Obsidian 双账号配置。
笔记类型: AI整理
阐述日期:
tags:
  - AI幼儿园
  - Git
  - Gitea
aliases:
  - Mac Git 配置备忘
cssclasses:
  - ai-note
卡片盒笔记主题:
---

## Mac 上的 yuandesheng Git 配置
```meta-bind-embed
[[笔记抬头模块]]
```

关联 [[AI 幼儿园项目]]、[[机智视达办公网络拓扑（现状与改造方案）]] 和 [[NAS SMB 网络磁盘挂载]]。TK-SEA 双账号权限和公司远端最近核对于 2026-12-14。248 上的公司 Git 最近核对于 2026-12-31，见下方实测。早期认证失败记录仅代表当时状态。

### 248 仓库所有者的公司 Git 直连（2026-12-31）

**结论**　以 macOS 用户 `yuandesheng` 运行 Git 时，[[镜枢 V2 物资管理]] 已能直接拉取、推送公司 Gitea 工作分支，无需先传离线包。共享目录的当前桌面用户为 `cuizhanwei`，本次未切换到该账号实测，也没有更改该账号的配置。

- **原因**　共享仓库的 `core.sshCommand` 引用当前用户家目录下的专用密钥。两个 macOS 账号的家目录不同。仓库所有者原先缺少该文件，默认身份也未获接受。修改 Git 提交署名或目录权限无法补齐 SSH 身份。
- **处理**　在仓库所有者账号下新建独立 Ed25519 密钥，仅向本人 Gitea 账号登记公钥。原 SSH 配置已备份，新增的匹配规则仅在公司 Git 主机、Git 服务账号和指定 SSH 端口三项同时相符时选择专用身份，保持严格主机指纹校验。没有从其他账号或机器复制私钥。
- **验证**　不使用 SSH 代理时，服务器回显账号正确。AI First 实际拉取两个物资分支，第四轮任务书在 `d7bb76e`。用已有提交创建临时远端工作分支，回读 SHA 一致后删除并确认清理。未切换原工作区或改动业务分支。机器人和 TK-SEA 主仓库各自的远端 HEAD 读取通过，仅镜枢做了写验证。

在 Codex 当前终端核对运行身份和项目目录。下面的命令不切换分支，最后两行显示的完整提交号应相同。

```bash
id -un
cd /Users/yuandesheng/code/aifirst-enterprise
git status --short --branch
git config --show-origin --get core.sshCommand
branch=codex/aifirst-materials-qa4-1231
GIT_TERMINAL_PROMPT=0 git fetch --no-tags origin "refs/heads/$branch:refs/remotes/origin/$branch"
git rev-parse "refs/remotes/origin/$branch"
git ls-remote --exit-code origin "refs/heads/$branch"
```

### 248 当前桌面 Codex 的复核（2026-12-31）

**原有方式已验证过，可继续沿用。** 当前桌面和 Codex 均由 `cuizhanwei` 运行。直接打开 `/Users/yuandesheng/code/aifirst-enterprise`，仓库的 `core.sshCommand` 使用 `~/.ssh/id_ed25519_gitea_yuandesheng_mac`。`~` 指向运行 Git 的用户主目录。共享仓库和 Git 元数据仍有桌面账号的读写权限。两个账号各用自己的密钥。

- 对照「AI First 固定资产管理｜库位迁移与实物台账」和 Mac 的第二轮推送记录。最初的 `1a09548` 由 Ubuntu 代推，12 月 15 日 Mac 直接快进推送到 `aeaa4e9`，再从公司 Git 重新克隆复测。共享仓库的 reflog 还记录了 12 月 16 日推送 `4323cde`。
- 原桌面公钥仍登记在公司 Git，最近使用时间为 12 月 25 日 14:38。此时间适用于该密钥的所有仓库。12 月 31 日实测拉取和推送的是仓库所有者。另一台电脑 SSH 登录桌面账号受阻，不影响在 Mac 桌面直接使用 Git，也不能据此判断桌面今天的认证结果。

在当前桌面的终端执行 `bash /Users/Shared/ai-first-verify-git-248.sh`。脚本核对账号及镜枢远端、拉取第四轮验收分支，使用已有提交创建临时分支，核对远端 SHA 后按指定 SHA 删除。待记录 FETCH、PUSH、CLEAN 三步结果。未变更桌面账号的 SSH 配置。

### 新开发机的 Git 身份核验（2026-12-16）

- 新 Mac 的系统登录名与 Git 账号可以不同。先备份用户 Git 配置、SSH 配置和项目本地配置，再复用本机已登记的个人专用密钥，无需从别的机器迁移私钥。
- 在当前 macOS 用户范围内将 Git 默认提交显示名设为 `yuandesheng`，邮箱使用本人公司邮箱。SSH 规则只匹配公司 Git 主机、服务账号和端口，项目通过 `core.sshCommand` 显式选择同一密钥，保留主机指纹校验。其他仓库有本地覆盖时需单独核对。
- 在项目目录用 `git var GIT_AUTHOR_IDENT` 和 `git var GIT_COMMITTER_IDENT` 检查有效署名，再用 SSH 身份回显核实远端账号。AI First 已通过远端分支读取、拉取预演与推送预演。没有实际提交或推送，分支保护仍以真实推送时的服务端校验为准。

### 当前工作目录

- 248 上的 TK-SEA 主仓库为 `/Users/yuandesheng/code/tk-sea-seller`。所有者为 `yuandesheng`，桌面账号 `cuizhanwei` 可直接进入并读写。日常开发可在当前桌面完成。
- 原 `/Users/cuizhanwei/code/yuandesheng` 已于 2026-11-25 从原路径移出，归档在 `/Users/cuizhanwei/code/.archive/2026-11-25/yuandesheng`。归档包含幼儿园资料库、内层应用库和机器人库。移动后已核对幼儿园资料库仍在 `174e828`，机器人库仍在 `5d84ec6`。
- 机器人项目在 `/Users/yuandesheng/code/openRobotWholeMachine`，使用 macOS 的 `yuandesheng` 账号打开。它与 TK-SEA 是同级的独立仓库。2026-11-25 通过 Git bundle 对齐到 [Gitea](http://192.168.66.170:39979/yuandesheng/openRobotWholeMachine) 的 `master`（`5d84ec6`），工作区干净，`origin` 指向 Gitea，提交署名为 `yuandesheng <yuandesheng@jizhishida.com>`。当时的公钥认证未通过。2026-12-31 已在该 macOS 账号下验证远端读取。

### TK-SEA 双账号与公司远端（2026-12-14）

- **目录权限**　主仓库和 `.git` 已配置双账号 ACL。用 `cuizhanwei` 在两处创建、读写并清理了临时文件，确认新文件继承双方读写权限。该账号的 Git `safe.directory` 已添加主仓库绝对路径。
- **远端**　主仓库的 `origin` 指向公司 Gitea，地址为 `ssh://git@192.168.66.170:36731/yuandesheng/tk-sea-seller.git`。原 Codeup 保留为 `codeup`，仅供读取，已禁用向它推送。
- **身份**　主仓库和 8101 副本均配置了仓库级署名 `yuandesheng <yuandesheng@jizhishida.com>`。在 `cuizhanwei` 会话中，SSH 使用 `~/.ssh/id_ed25519_gitea_yuandesheng_mac`，Gitea 回读身份为 `yuandesheng`。已验证拉取、临时 Git 引用读写和 049 模拟推送。
- **同步记录**　主仓库 `master` 从 `cd1ab8b8` 快进 327 个提交到 `44318827`，与 Gitea 一致。8101 工作台使用独立源码目录 `/Users/cuizhanwei/Library/Application Support/TK-SEA 8101/source`，049 分支为 `37297977`。运行版本需从工作台和引擎另行核对。

在主仓库核对当前账号、提交署名和分支进度时，可执行以下命令。最后一行依次显示本地领先和落后的提交数。

```bash
repo=/Users/yuandesheng/code/tk-sea-seller
id -un
git -C "$repo" var GIT_AUTHOR_IDENT
git -C "$repo" remote get-url origin
git -C "$repo" fetch origin
git -C "$repo" status --short --branch
git -C "$repo" rev-list --left-right --count master...origin/master
```

### AI First 固定资产开发（2026-12-15）

- 在 Mac 的 Codex 中打开 `/Users/yuandesheng/code/aifirst-enterprise`，与 TK-SEA 和机器人项目同级。项目与 Git 元数据属于 `yuandesheng`。开发资料和《第一期开发提示词.md》在同级的 `aifirst-enterprise-notes/`。原检出和原资料保存在 `/Users/cuizhanwei/code/.archive/2026-12-15/ai-first-relocation/`。
- 本次从 `origin/main` 的 `cac41ff` 接续 `codex/fixed-assets-sandbox`，三个初稿仍未提交。仓库内单独配置提交署名。桌面账号通过项目目录的继承 ACL 和仅限该仓库的 Git 信任设置工作，用其已有的专用 SSH 身份验证了远端拉取。12 月 15 日仓库所有者的 SSH 认证未通过。12 月 31 日已配置独立身份并完成实际拉取和临时分支推送。
- 在新路径重建 Python 3.12 环境，安装依赖时使用 `uv pip install --link-mode copy` 让新文件继承目录权限。两个账号各完成 227 项回归。切换账号运行测试时检查 `test_s81_mainline.py` 的四个固定临时日志文件，前一账号的私有文件可能导致权限错误。仅归档确认来自本次测试的日志。

### 公司 Gitea 地址与同步故障（2026-12-09 至 10）

| 入口 | 地址 | 12 月 10 日核对结果 |
|---|---|---|
| 公司局域网 Gitea SSH | `192.168.66.170:36731` | Ubuntu 和 `cuizhanwei` 的 Mac 都能读取远端 `master`，Ubuntu 已验证推送成功 |
| 公司 NAS 的 Tailscale 节点 `dxp4800-nas` | `100.92.228.2:36731` | 节点显示离线，TCP 36731 实测连接超时 |
| `cuizhanwei` 的 Mac SSH | `100.72.31.49:22` | 用于远程进 Mac，12 月 9 日曾用于传 Git 增量包 |

- 局域网仓库地址 `ssh://git@192.168.66.170:36731/yuandesheng/openRobotWholeMachine.git`
- Tailscale 仓库地址 `ssh://git@100.92.228.2:36731/yuandesheng/openRobotWholeMachine.git`

12 月 9 日早上，Ubuntu 在 TCP 已连接后收到 `kex_exchange_identification: Connection closed by remote host`。SSH 在密钥认证前断开，拉取和推送都失败。本地提交 `6e3c64c` 已生成，随后通过 SSH 把 Git bundle 交给 Mac，由 Mac 在临时仓库快进推送。Ubuntu 缓存的 `origin/master` 还在 `85a6627`，因此一度显示领先一个提交。服务端当时关闭连接的具体原因仍需查日志。

12 月 10 日，两机在公司局域网合并并推送到 `9d81930`，随后核对 Ubuntu、Mac 工作树和 Gitea `master` 三处一致。Mac 商品工作树位于 `/Users/cuizhanwei/.codex/worktrees/taobao-materials-20261209/openRobotWholeMachine`。这个工作树原来缺少远端和上游，现已将 `origin` 指向公司 Gitea，并设置跟踪 `origin/master`。

#### 下次排查顺序

在实际工作的项目目录执行以下只读查询，先核对工作树、分支和真实远端提交。

```bash
git rev-parse --show-toplevel
git status --short --branch
git remote -v
git ls-remote --exit-code origin refs/heads/master
```

- 远端可读且本机只显示领先一个提交时，先比对 `git rev-parse HEAD` 与远端返回的提交。两者相同就执行 `git fetch origin master` 刷新缓存，再用 `git rev-list --left-right --count HEAD...origin/master` 核对。`0 0` 表示一致。
- `origin` 不存在时，先确认所在目录是不是临时工作树。用上面的完整局域网 URL 替换 `git ls-remote` 中的 `origin`。直连成功后再核对这个工作树应绑定的远端和分支。
- 局域网握手断开时，用 `ssh -v -o BatchMode=yes -o ConnectTimeout=5 -p 36731 git@192.168.66.170` 查看断开阶段。握手前断开记下时间供查服务端日志。若返回 `Permission denied (publickey)`，检查当前系统账号使用的 SSH 密钥及其 Gitea 登记。
- 走 Tailscale 前用 `tailscale ping --c 1 --timeout 3s 100.92.228.2` 和 `nc -vz -w 5 100.92.228.2 36731` 核对节点及端口。公司内网可用时优先用局域网地址。若 Ubuntu 直连仍失败而 Mac 能读 Gitea，可沿用已验证的 Git bundle 交接，再由 Mac 快进推送并独立回读远端。

### 幼儿园两个仓库的位置（2026-11-24 历史记录）

以下保留当时的检出位置及 Git 配置。表中的 `cuizhanwei` 路径已随旧目录归档。

| macOS 用户 | 资料仓库根目录 | 应用仓库位置 |
|---|---|---|
| `yuandesheng` | `/Users/yuandesheng/code/smart_vision/aiKindergartenSystem` | 根目录下的 `ai-kindergarden/` |
| `cuizhanwei` | `/Users/cuizhanwei/code/yuandesheng/aiKindergartenSystem` | 根目录下的 `ai-kindergarden/` |

两个仓库分别维护自己的 `.git`，`main` 都跟踪 `origin/main`。资料仓库的远端是 `yuandesheng/aiKindergartenSystem.git`，应用仓库的远端是 `zhanwei/ai-kindergarden.git`。SSH 使用 Gitea 的 `36731` 端口，具体内网地址以仓库里 `git remote get-url origin` 的输出为准。资料仓库忽略内层应用目录，六杯验证原始日志和其他本地归档也不随 Git 同步。

### 署名与推送身份

- **提交署名**由各仓库的 `.git/config` 决定。两种检出的配置都是 `user.name = yuandesheng`，`user.email` 使用 `yuandesheng` 的公司邮箱。这个过程只写了仓库内的配置。Mac 的 `yuandesheng` 账号原先已有同一署名的全局默认值。
- **Gitea 推送身份**由 SSH 密钥决定。`cuizhanwei` 的两个工作副本都在仓库内设置了 `core.sshCommand`，使用 `~/.ssh/id_ed25519_gitea_yuandesheng_mac` 并校验 Gitea 的 SSH 主机指纹。对应公钥已登记到 Gitea 的 `yuandesheng` 账号，名称为 `cuizhanwei-mac/gitea-yuandesheng`。
- `/Users/yuandesheng/` 下的两个副本是通过 Git bundle 对齐的。2026-11-24 再次实测时，以该 macOS 账号直连 Gitea 仍返回 `Permission denied (publickey)`。当时使用 `cuizhanwei` 桌面的副本拉取和推送。

### 幼儿园仓库原核对步骤（历史记录）

以下命令记录 2026-11-24 的核对方式。恢复或重新检出后，先将命令中的目录替换为有效路径。操作应用代码时应再进入 `ai-kindergarden/`。

```bash
cd /Users/cuizhanwei/code/yuandesheng/aiKindergartenSystem
git rev-parse --show-toplevel
git var GIT_AUTHOR_IDENT
git remote get-url origin
git status --short --branch
git fetch --prune origin
git rev-list --left-right --count main...origin/main
```

最后一行的两个数字分别表示本地领先和落后的提交数，`0 0` 表示提交一致。工作区干净、当前在 `main` 且本地只落后时，用 `git merge --ff-only origin/main` 安全更新。提交前先看 `git diff --cached`，推送前可用 `git push --dry-run origin HEAD` 检查。若重开终端后 SSH 公钥认证失败，可在 `cuizhanwei` 会话执行 `ssh-add ~/.ssh/id_ed25519_gitea_yuandesheng_mac`，按提示在当地终端输入私钥口令。

2026-11-24，两个 `cuizhanwei` 工作副本都成功以 `yuandesheng` 从 Gitea 克隆并通过 SSH 试推送。核对时资料仓库 `main` 为 `174e828`，应用仓库 `main` 为 `f9dc5c56`。这两个提交号是当日记录，查看现在是否一致时以 `git fetch` 和状态命令为准。

### Obsidian 笔记仓库的双账号读写

2026-11-24，Mac 上的 Codex 在 `/Users/yuandesheng/code/ewige_wiederkunft` 拉取时，提示无法写入 `.git/FETCH_HEAD`。桌面上的 ChatGPT 进程由 `cuizhanwei` 运行，仓库及 `.git` 由 `yuandesheng` 所有。用 `cuizhanwei` 直接执行 Git 还触发了 `detected dubious ownership`。这两个问题分别由 macOS 文件权限和 Git 的仓库信任配置处理。

先按幼儿园仓库的做法，在 `/Users/cuizhanwei/code/yuandesheng/ewige_wiederkunft` 建立桌面账号自己的副本，验证拉取成功。确认要让两个账号共用原目录后，再对原仓库配置以下权限。

1. 由仓库所有者 `yuandesheng` 给 `cuizhanwei` 增加原检出的读写 ACL，包括工作区、`.git` 和已有的所有者可写文件。
2. 在仓库目录上为两个账号设置目录和文件的继承 ACL。任一账号新建笔记、目录或 Git 元数据后，另一方也能继续写入。
3. 在 `cuizhanwei` 的 Git 用户配置中，仅把原仓库的绝对路径加入 `safe.directory`。这一步让 Git 信任该仓库的所有权关系，实际读写由 ACL 授权。

#### 核对当前账号和权限

```bash
repo=/Users/yuandesheng/code/ewige_wiederkunft
id -un
stat -f '%Su' /dev/console
ls -led "$repo" "$repo/.git" "$repo/.git/FETCH_HEAD"
git -C "$repo" status --short --branch
```

首次给 `cuizhanwei` 添加 Git 信任时，在该账号的终端执行以下命令。ACL 生效后，可用同一组命令核对拉取和提交署名。

```bash
repo=/Users/yuandesheng/code/ewige_wiederkunft
if ! git config --global --get-all safe.directory | grep -Fqx "$repo"; then
  git config --global --add safe.directory "$repo"
fi
git -C "$repo" var GIT_AUTHOR_IDENT
git -C "$repo" pull --ff-only origin master
git -C "$repo" status --short --branch
```

#### 验证结果

- `cuizhanwei` 在原目录成功执行 `git pull --ff-only`，并完成临时 Git 引用的创建和删除。
- 两个账号分别确认可以写入对方新建的文件，完成后清理了验证文件。
- 原目录的 `master` 与 `origin/master` 同步在 `77614ed`，工作区干净。Mac Codex 界面里的提交待下次实际编辑时验证。

### TK-SEA 的 Codex Git 权限排查（2026-11-27 历史记录）

以下记录保留当时的排查过程。2026-12-14 已完成双账号授权和远端切换，日常操作见上方「TK-SEA 双账号与公司远端」。

- 原仓库 `/Users/yuandesheng/code/tk-sea-seller` 目录模式为 `700`，所有者是 `yuandesheng`。Codex 的命令以 `cuizhanwei` 运行时，在原目录启动 shell 即报 `Permission denied`。从 `/private/tmp` 用 `git -C` 指向原目录，或审批后在沙箱外执行，仍无法进入。
- 同项目的「启动原生工作台和专用 Chrome」对话在 `/private/tmp/tksea-043-dev.NnDXbW` 执行 Git。这个工作树由 `cuizhanwei` 持有，公共 Git 目录为 `/private/tmp/tksea-043-origin.b001rE/.git`，`origin` 指向 Codeup。对话记录确认 `git fetch origin` 成功，随后把提交 `a6bd4fc9` 推送到了 `codex/tksea-20261118-043-batch-parity`。临时路径以成功命令记录中的 `cwd` 为准。

#### 下次先确认用户、执行目录和远端

如果 Codex 在目标目录无法启动命令，从 `/private/tmp` 等可进入的目录执行下面的检查。也可以把 `repo` 换成另一个对话成功运行 Git 的目录。

```bash
repo=/Users/yuandesheng/code/tk-sea-seller
id -un
ls -lde "$repo"
git -C "$repo" rev-parse --show-toplevel --git-common-dir
git -C "$repo" remote get-url origin
```

- `cannot change to ...: Permission denied` 是 macOS 目录访问问题。必须用原仓库时，从 `yuandesheng` 的会话运行，或由仓库所有者向指定账号授予 ACL。执行 `git fetch` 还需要写入 Git 元数据。
- `detected dubious ownership` 是 Git 的仓库所有权检查。确认信任仓库后，可用 `git -c safe.directory="$repo" -C "$repo" rev-parse --git-dir` 验证单次信任设置。持续共用时参见上面的 Obsidian 双账号方案。SSH 返回 `Permission denied (publickey)` 时，应检查连接该远端所用的 SSH 身份。 [Git safe.directory 文档](https://git-scm.com/docs/git-config#Documentation/git-config.txt-safedirectory)
- 如果任务允许使用副本，先核对其 `origin`，再在当前用户拥有的副本里运行 Git。本次只确认了临时副本指向 Codeup，原仓库的 `origin` 尚待核实。

#### 通过本机 Codeup 副本读取邮件和时间线（2026-11-27）

原仓库仍无法由 `cuizhanwei` 访问。本次改用本机已有的 `/private/tmp/tksea-043-origin.b001rE`，先核对该副本的 `origin` 指向 Codeup，再执行 `git fetch origin`。成功读取时，`origin/master` 的完整 SHA 为 `b286a0114a59ebca2d68b8ff670848d19ce0f1af`，正是待核对的 `b286a011`。

以下命令可在该副本仍存在时复用。先固定获取后的 SHA 并检查提交包含关系，再从同一 SHA 读取两封邮件和 README 的 11 月 17 日、11 月 23 日时间线。`core.quotepath=false` 让 `ls-tree` 输出不加引号的中文路径，便于按文件名前缀匹配。

```bash
(
  set -euo pipefail
  repo=/private/tmp/tksea-043-origin.b001rE
  git -C "$repo" remote get-url origin
  git -C "$repo" fetch origin
  sha=$(git -C "$repo" rev-parse --verify 'origin/master^{commit}')
  printf '读取的提交 SHA = %s\n' "$sha"
  git -C "$repo" merge-base --is-ancestor b286a011 "$sha"

  for prefix in 1794901433 1795441307; do
    email_path=$(git -c core.quotepath=false -C "$repo" ls-tree -r --name-only "$sha" -- email/ |
      grep -E "^email/${prefix}")
    git --no-pager -C "$repo" show "$sha:$email_path"
  done

  git --no-pager -C "$repo" show "$sha:README.md" | grep -n -E '^\| 11-(17|23) \|'
)
```

两封邮件及 README 第 21、22 行均已读到。Codeup `master` 的 `b286a011` 是任务 047 的合并提交，经 `merge-base --is-ancestor b9a049e9` 确认已包含邮件里的评审提交。本次仅更新副本的 Git 远端跟踪引用并读取提交内容，工作树未改动。
