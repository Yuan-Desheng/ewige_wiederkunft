---
createTime: 2026-12-30 17:47
笔记ID: 20261230174728
multiFile:
multiMedia:
description: 用可校验的 Git 离线包完成开发机交接，独立保留运行环境。
笔记类型: 收集笔记
阐述日期:
tags: [Git, 开发环境, 交接]
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/学习领域/归档/卡片盒笔记主题索引卡/软件工程.canvas|软件工程]]"
---
## 换开发机时用 Git Bundle 交接提交与校验

```meta-bind-embed
[[笔记抬头模块]]
```

<progress value="100" max="100"></progress>

> guildFlow 开发机交接，Git 与 PowerShell。用于复现到其他项目。已省略服务器、账号、业务素材和所有凭据。

## 一、原理

接收方暂时没有远端权限时，用 Git Bundle 传递指定分支及其可达历史。分开校验整个包的 SHA-256 和目标提交。离线包不带工作区未提交的改动、运行时依赖、数据库或个人登录态。历史本身可能含敏感信息，只能发往已授权的工作机。

## 二、代码

源机在干净且已完成远端回读的仓库执行。此例适用于原工作分支已经快进合入主线的交接。

```bash
set -eu
umask 077
branch=$(git branch --show-current)
test -n "$branch"
test "$branch" != main
test -z "$(git status --porcelain)"
test "$(git rev-parse HEAD)" = "$(git rev-parse main)"
file="$(mktemp -d)/handoff.bundle"
git bundle create "$file" "refs/heads/$branch" refs/heads/main
git bundle verify "$file"
git rev-parse HEAD
git branch --show-current
sha256sum "$file"
```

## 三、配置 / 命令

用公司批准的传输渠道把 handoff.bundle 放在目标机空目录，在该目录运行 PowerShell。摘要和提交从可信的原机核对，远端地址不含口令。

```powershell
$ErrorActionPreference = 'Stop'
$branch = Read-Host '工作分支'
$expected = Read-Host '完整提交号'
$digest = Read-Host '离线包 SHA256'
$remote = Read-Host '原仓库 SSH 克隆地址'
if (Test-Path .\repo) { throw '目标目录已存在' }
if ((Get-FileHash .\handoff.bundle -Algorithm SHA256).Hash -ne $digest) { throw '包校验失败' }
git -c core.autocrlf=false clone --no-tags -b $branch .\handoff.bundle .\repo
if ($LASTEXITCODE) { throw '克隆失败' }
Set-Location .\repo
git config core.autocrlf false
git remote set-url origin $remote
if ((git remote get-url origin) -ne $remote) { throw '远端不匹配' }
git fsck --no-dangling --no-progress
if ($LASTEXITCODE) { throw '对象不完整' }
if ((git rev-parse HEAD) -ne $expected) { throw '版本不符' }
if ((git branch --show-current) -ne $branch) { throw '分支不符' }
if (git status --porcelain) { throw '工作区有变更' }
git status -sb
```

## 四、复现 Checklist

- [ ] 源机核对已提交改动和被忽略的必要配置，敏感配置独立重建。
- [ ] 目标机核对包摘要、提交、分支、工作区，跑可执行的本地测试。
- [ ] 检查仓库是否另需 LFS 对象或子模块。确认离线副本完整后清理交接包。
- [ ] 目标机单独申请权限并验证远端读写。正式服务迁移另做备份恢复和切换演练。

## 五、踩坑记录

本地 origin 跟踪分支一致只说明副本匹配。重新指向原远端后，仍要用新机自己的授权验证访问。Windows 原生工具可跑前端测试，涉及 POSIX 文件锁的服务另在兼容环境验证。

## 六、文件清单

| 项目 | 处理方式 |
|---|---|
| handoff.bundle | 私下传输，校验后清理 |
| 依赖锁文件、环境说明 | 跟随仓库，在新机重建 |
| 模型身份、私钥、数据库和素材 | 不放入离线代码包，分别管理 |
