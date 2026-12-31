---
createTime: 2026-12-13 16:25
笔记ID: "20261213162553"
multiFile:
multiMedia:
description: 通过 Docker Compose 部署 Homebox，用受限 SSH 接入公司设备台账并验证备份。
笔记类型: 收集笔记
阐述日期:
tags:
  - Homebox
  - Docker
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/学习领域/归档/卡片盒笔记主题索引卡/Linux.canvas|Linux]]"
---

## Homebox 公司设备台账私有部署
```meta-bind-embed
[[笔记抬头模块]]
```

> 来源于公司设备台账项目，使用 Homebox、Docker Compose、SQLite 和 OpenSSH，用于复现到其他项目。服务器地址、登录信息和真实密钥均已省略。

## 一、原理

适合少数管理员按位置和标签查设备、登记序列号、采购、保修、维修及附件。领用人和状态通过模板记录，审批、签收或自动归还提醒需另行评估。首次使用从应用菜单打开 Homebox，进入「模板」查看「设备入库」。一台设备一条记录。

```text
本机浏览器 → 127.0.0.1:7745 → systemd 用户套接字
  → SSH 专用密钥 → 受限命令 socat → 服务器回环端口 → Homebox → /data
```

[项目说明](https://github.com/sysadminsmedia/homebox) · [v0.27.1 发行说明](https://github.com/sysadminsmedia/homebox/releases/tag/v0.27.1) · [配置项](https://github.com/sysadminsmedia/homebox/blob/v0.27.1/docs/src/content/docs/en/quick-start/configure/index.mdx)

## 二、代码

### 服务器首次安装

仅在全新目录执行。服务器已装 Docker Compose v2 或更新版、OpenSSL、带 sqlite3 模块的 Python 3.7+、curl、socat、GNU tar、flock 和 crond。用管理员运行。临时容器不发布端口，创建首个用户后切回禁止自助注册的正式配置。

```bash
set -euo pipefail
umask 077
test ! -e /opt/homebox
mkdir -m 700 /opt/homebox
cd /opt/homebox
install -d -m 700 -o 65532 -g 65532 data
printf 'HBOX_AUTH_API_KEY_PEPPER=%s\n' "$(openssl rand -base64 48)" >.env
chmod 400 .env
cat >compose.yaml <<'YAML'
services:
  homebox:
    image: ghcr.io/sysadminsmedia/homebox:0.27.1-rootless@sha256:6bb4472e91d3084d292ce654772e26df765d01aa0d38aa7077a7bb07b7d44ac7
    restart: unless-stopped
    ports:
      - "127.0.0.1:7745:7745"
    volumes:
      - ./data:/data
    env_file: .env
    environment:
      TZ: Asia/Shanghai
      HBOX_OPTIONS_ALLOW_REGISTRATION: "false"
      HBOX_OPTIONS_ALLOW_ANALYTICS: "false"
      HBOX_OPTIONS_GITHUB_RELEASE_CHECK: "false"
      HBOX_OPTIONS_AUTO_INCREMENT_ASSET_ID: "true"
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    mem_limit: 512m
    cpus: 0.5
    logging:
      driver: local
      options:
        max-size: 10m
        max-file: "3"
YAML
docker compose config -q
docker compose run -d --name homebox-bootstrap --no-deps -e HBOX_OPTIONS_ALLOW_REGISTRATION=true homebox
trap 'docker stop homebox-bootstrap >/dev/null 2>&1 || true' EXIT
ip=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' homebox-bootstrap)
test -n "$ip"
curl -fsS --retry 8 --retry-connrefused "http://$ip:7745/api/v1/status"
python3 - "$ip" <<'PYREG'
import getpass,json,sys,urllib.request
email=getpass.getpass('Login email: ')
pwd=getpass.getpass('New password: ')
assert email and len(pwd)>=16
req=urllib.request.Request('http://'+sys.argv[1]+':7745/api/v1/users/register',data=json.dumps(dict(name='设备管理员',email=email,password=pwd)).encode(),headers={'Content-Type':'application/json'})
assert urllib.request.urlopen(req,timeout=15).status==204
PYREG
docker stop homebox-bootstrap
trap - EXIT
docker rm homebox-bootstrap
docker compose up -d --wait --wait-timeout 90
curl -fsS http://127.0.0.1:7745/api/v1/status
```

### 本机访问

本机普通用户先生成专用密钥，确认目标主机指纹并将公钥传给服务器管理员。仅替换接下来服务器脚本中的 `PUBLIC_KEY` 为完整公钥行。

```bash
umask 077
mkdir -m 700 ~/.local/share/homebox
ssh-keygen -q -t ed25519 -N '' -C homebox-local -f ~/.local/share/homebox/access
cat ~/.local/share/homebox/access.pub
```

在服务器上以管理员身份配置单用途账户。

```bash
set -euo pipefail
umask 077
! getent passwd homebox-link || exit 1
test ! -e /var/lib/homebox-link
useradd -r -d /var/lib/homebox-link -M -s /bin/sh homebox-link
install -d -m 755 /var/lib/homebox-link
install -d -m 755 /var/lib/homebox-link/.ssh
cat > /var/lib/homebox-link/.ssh/authorized_keys <<'KEY'
restrict,command="/usr/bin/socat STDIO TCP4:127.0.0.1:7745" PUBLIC_KEY
KEY
chmod 644 /var/lib/homebox-link/.ssh/authorized_keys
```

本机执行下列命令，先替换 `server.example.invalid`。使用 SSH 已核实的主机记录。

```bash
set -e
umask 077
mkdir -p ~/.config/systemd/user ~/.local/share/applications
cat > ~/.local/share/homebox/ssh.conf <<'SSHCFG'
Host homebox-private
    HostName server.example.invalid
    User homebox-link
    IdentityFile ~/.local/share/homebox/access
    IdentitiesOnly yes
    BatchMode yes
    StrictHostKeyChecking yes
    ForwardAgent no
    RequestTTY no
    ControlPath ~/.local/share/homebox/mux
    ServerAliveInterval 20
    ServerAliveCountMax 3
    ConnectTimeout 8
SSHCFG
cat > ~/.config/systemd/user/homebox.socket <<'CONFIG'
[Unit]
Description=Homebox local web access
Wants=homebox-link.service
[Socket]
ListenStream=127.0.0.1:7745
Accept=yes
MaxConnections=24
NoDelay=true
[Install]
WantedBy=sockets.target
CONFIG
cat > ~/.config/systemd/user/homebox@.service <<'CONFIG'
[Unit]
Description=Homebox private web session
[Service]
ExecStart=/usr/bin/ssh -F %h/.local/share/homebox/ssh.conf -T homebox-private
StandardInput=socket
StandardOutput=socket
StandardError=journal
CONFIG
cat > ~/.config/systemd/user/homebox-link.service <<'CONFIG'
[Unit]
Description=Homebox private SSH connection
StartLimitIntervalSec=0
[Service]
ExecStart=/usr/bin/ssh -F %h/.local/share/homebox/ssh.conf -MN homebox-private
Restart=always
RestartSec=8
[Install]
WantedBy=default.target
CONFIG
cat > ~/.local/share/applications/homebox.desktop <<'CONFIG'
[Desktop Entry]
Version=1.0
Type=Application
Name=Homebox 公司设备台账
Exec=xdg-open http://127.0.0.1:7745/
Icon=folder-documents
Terminal=false
Categories=Office;
CONFIG
systemctl --user daemon-reload
systemctl --user enable --now homebox.socket
curl -fsS http://127.0.0.1:7745/api/v1/status
```

### 新台账初始化

本机安装 Python requests 后执行。仅适用于未录入任何设备、刚生成默认家庭位置的全新集合。脚本会清理示例位置，生成 3 个办公位置、6 个标签和 1 个模板。

```python
from pathlib import Path
import requests
s=requests.Session()
s.trust_env=False
from getpass import getpass
email=input('Email: ')
pwd=getpass('Password: ')
def api(path,method='GET',obj=None):
 r=s.request(method,'http://127.0.0.1:7745/api/v1/'+path,json=obj,timeout=25)
 if not r.ok:
  print(method,path,r.status_code,r.text[:180] if 'users/' not in path else '')
  r.raise_for_status()
 return r.json() if r.content and r.content.strip() else None
s.headers['Authorization']=api('users/login','POST',dict(username=email,password=pwd))['token']
assert {x['name'] for x in api('entities?isLocation=true')['items']} == {'Living Room','Garage','Kitchen','Bedroom','Bathroom','Office','Attic','Basement'}
assert api('entities?isLocation=false')['total']==0
print(api('groups','PUT',dict(name='公司设备台账',currency='CNY')))
print(api('users/self/settings','PUT',dict(language='zh-CN',overrideFormatLocale='zh-CN')))
tags={'Appliances':'电脑','IOT':'网络设备','Electronics':'显示器','Servers':'服务器','General':'办公外设','Important':'其他设备'}
for t in api('tags'):
 if t['name'] in tags:
  t['name']=tags[t['name']]
  api('tags/'+t['id'],'PUT',{k:t[k] for k in ['id','name','color','description','icon','parentId']})
print([t['name'] for t in api('tags')])
locs={'Living Room':'办公区','Garage':'设备库','Kitchen':'会议室'}
for e in api('entities?isLocation=true')['items']:
 name=e['name']
 if name in locs:
  api('entities/'+e['id'],'PUT',dict(name=locs[name],id=e['id'],assetId=e['assetId'],quantity=1,entityTypeId=e['entityType']['id']))
 elif name in ['Bedroom','Bathroom','Office','Attic','Basement'] and e['entityType']['isLocation'] and not e['description']:
  api('entities/'+e['id'],'DELETE')
print([t['name'] for t in api('entities?isLocation=true')['items']])
payload=dict(name='设备入库',description='每台设备一条记录。序列号、型号、采购和保修信息填在系统自带字段，内部编号和领用信息填在自定义字段。',defaultQuantity=1,includePurchaseFields=True,includeWarrantyFields=True,fields=[dict(name=n,type='text',textValue='') for n in ['公司资产编号','使用部门','领用人','领用日期（YYYY-MM-DD）','使用状态']])
assert not api('templates')
a=api('templates','POST',payload)
print(a['name'], [t['name'] for t in a['fields']])
api('users/logout','POST')
```

## 三、配置与命令

服务器管理员安装备份脚本，系统时区为 Asia/Shanghai。归档含私密配置，禁止复制到公开仓库。

```bash
set -e
umask 077
cd /opt/homebox
cat > backup.sh <<'SCRIPT'
#!/bin/bash
set -euo pipefail
umask 077
cd /opt/homebox
mkdir -p backups
exec 9>backups/.lock
flock -n 9 || exit 1
test -s data/homebox.db
need=$(du -sk data | cut -f1)
avail=$(df -Pk . | awk 'NR==2 {print $4}')
if ((avail < 2*need + 5242880)); then
  logger -p user.err -t homebox 'Insufficient disk space for backup'
  exit 1
fi
tmp=$(mktemp -d backups/.work.XXXXXXXX)
trap 'rm -rf -- "$tmp"' EXIT
mkdir "$tmp/data"
python3 - "$tmp/data/homebox.db" <<'PYDB'
import sqlite3,sys
from contextlib import closing
with closing(sqlite3.connect('file:data/homebox.db?mode=ro',uri=True,timeout=10)) as src, closing(sqlite3.connect(sys.argv[1])) as dest:
    src.backup(dest)
    if dest.execute("PRAGMA quick_check").fetchall()!=[('ok',)]:
        raise RuntimeError("Homebox snapshot integrity check failed")
PYDB
chown 65532:65532 "$tmp/data/homebox.db"
tar --exclude='data/homebox.db' --exclude='data/homebox.db-wal' --exclude='data/homebox.db-shm' -cf "$tmp/base.tar" compose.yaml .env backup.sh data
tar -rf "$tmp/base.tar" -C "$tmp" data/homebox.db
gzip -1 "$tmp/base.tar"
gzip -t "$tmp/base.tar.gz"
mv "$tmp/base.tar.gz" "backups/homebox-$(date +%F).tar.gz"
find backups -maxdepth 1 -name 'homebox-????-??-??.tar.gz' -type f -mtime +6 -delete
SCRIPT
chmod 700 backup.sh
./backup.sh
test ! -e /etc/cron.d/homebox
echo '20 3 * * * root /usr/bin/nice -n 10 /opt/homebox/backup.sh || /usr/bin/logger -p user.err -t homebox "Backup failed"' > /etc/cron.d/homebox
chmod 644 /etc/cron.d/homebox
systemctl is-active crond
```

隔离恢复验证使用当天备份和独立容器。新建测试记录仅发生在副本。先确认测试所用容器名和网络名空闲。

```bash
set -euo pipefail
cd /opt/homebox
tmp=$(mktemp -d /opt/homebox/.restore.XXXXXXXX)
trap 'docker rm -f homebox-restore-test >/dev/null 2>&1 || true; rm -rf -- "$tmp"' EXIT
tar -xzf "backups/homebox-$(date +%F).tar.gz" -C "$tmp"
cd "$tmp"
python3 - <<'CHECKDB'
import sqlite3
c=sqlite3.connect('file:data/homebox.db?immutable=1',uri=True)
assert c.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
c.close()
CHECKDB
docker compose -p hbxrestore run -d --no-deps --name homebox-restore-test homebox >/dev/null
ip=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' homebox-restore-test)
test -n "$ip"
for i in $(seq 1 15); do if curl -fs "http://$ip:7745/api/v1/status" >/dev/null; then break; fi; sleep 1; done
python3 - "$ip" <<'PYRESTORE'
import json,sys,urllib.request,getpass
login=dict(username=getpass.getpass('Email: '),password=getpass.getpass('Password: '))
base='http://'+sys.argv[1]+':7745/api/v1/'
h={'Content-Type':'application/json'}
def api(route,body=None):
 req=urllib.request.Request(base+route,headers=h,data=json.dumps(body).encode() if body else None)
 return json.load(urllib.request.urlopen(req,timeout=10))
h['Authorization']=api('users/login',login)['token']
assert api('groups')['currency']=='CNY'
before=api('entities')['total']
loc=api('entities?isLocation=true')['items'][0]
t=next(t for t in api('templates') if t['name']=='设备入库')
asset=api('templates/'+t['id']+'/create-item',dict(name='restore-check',parentId=loc['id'],quantity=1))
item=api('entities/'+asset['id'])
print('restored item',item['assetId'], [f['name'] for f in item['fields']])
assert len(item['fields'])==5 and api('entities')['total']==before+1
PYRESTORE
docker rm -f homebox-restore-test
docker network rm hbxrestore_default
```

### 已有台账换机

2026-12-13 迁移使用同一 v0.27.1 版本，目标机锁定 Linux amd64 子镜像摘要 `sha256:0d90e0ea77f582e774e0345892e2daac285c58b612dc380670a86f0648482978`，对应上方多架构镜像的同一构建。资源上限 0.5 核、512 MiB。目标机没有 SQLite 命令行工具，改用 Python 标准库在线备份。

1. 对照 `df -h`、`free -m` 和 `docker stats --no-stream` 评估实机。该脚本为系统盘预留 5 GiB，另需两倍数据目录大小的临时空间。测试环境上传区、备份区和会话目录清理前分别约 12.16、11.88、11.82 GiB。已按单次授权去掉 75 个上传区重复程序。服务器上的 `homebox-migration-duplicates-*.jsonl` 包含原路径、保留副本路径、大小、时间、模式和散列。此授权不延续到后续操作。
2. 准备目标镜像和受限访问账号，暂停本机 `homebox.socket` 和 `homebox-link.service`，确保旧入口不再写入。旧机执行 `/opt/homebox/backup.sh`，通过 SSH 传输最新归档并核对 SHA-256。不要在目标上执行首次注册或空台账初始化。
3. 将归档解到目标机空的 `/opt/homebox`，保留原 `.env`、数据与属主。使用本篇备份脚本和资源上限。在目录内执行 `docker compose config -q` 和 `docker compose up -d`，检查 `/api/v1/status`、镜像构建号、绑定地址与注册状态，比较两端账号、集合、设备、标签和模板计数。检查新机产出的备份能否恢复。
4. 更新本机 `ssh.conf` 的 `HostName`，启动 `homebox.socket`。验证原账号登录和模板，启用新机定时任务。停旧容器、停旧机备份计划、禁用旧机专用公钥，再次验证本机入口。旧机 `cron.disabled`、`access.disabled` 和业务数据在原部署目录内，仅供回退。
5. 回退前先阻断新写入。新机如已录入设备，须先将最新备份同步回旧机，确认两边数据一致后再切换，避免新旧双写。旧机副本不会跟随新机更新。

### 可选的公网 HTTPS 入口

在本机 SSH 访问的基础上增加独立域名。以下使用示例域名，请替换为实际域名。需要域名 A 记录指向服务器，80、443 由 Nginx 接收，已有 acme.sh 及其定时任务。证书私钥和账号信息不随笔记保存。保留本机入口，容器继续仅监听回环地址。

```bash
set -euo pipefail
umask 077
domain=homebox.example.com
site=/etc/nginx/conf.d/$domain.conf
dest=/etc/nginx/ssl/$domain
test ! -e "$site"
test ! -e "$dest"
test -d /var/www/acme
cd /opt/homebox
test ! -e compose.before-https
cp -p compose.yaml compose.before-https
cat > "$site" <<'HTTP'
server {
    listen 80;
    server_name homebox.example.com;
    location ^~ /.well-known/acme-challenge/ { root /var/www/acme; allow all; }
    location / { return 301 https://homebox.example.com$request_uri; }
}
HTTP
chmod 644 "$site"
nginx -t
systemctl reload nginx
/root/.acme.sh/acme.sh --issue --server letsencrypt -w /var/www/acme -d "$domain" --keylength ec-256
install -d -m 700 "$dest"
/root/.acme.sh/acme.sh --install-cert --ecc -d "$domain" --key-file "$dest/privkey.pem" --fullchain-file "$dest/fullchain.pem" --reloadcmd '/usr/sbin/nginx -t && /usr/bin/systemctl reload nginx'
chmod 600 "$dest/privkey.pem"
cp -p "$site" site.http-only
cat > "$site" <<'HTTPS'
server {
    listen 80;
    server_name homebox.example.com;
    location ^~ /.well-known/acme-challenge/ { root /var/www/acme; allow all; }
    location / { return 301 https://homebox.example.com$request_uri; }
}

map $http_upgrade $hb_connection {
    default upgrade;
    '' close;
}
map $uri $hb_auth_client {
    default "";
    ~^/api/v1/users/(login|forgot-password|reset-password|register)/?$ $binary_remote_addr;
}
limit_req_zone $hb_auth_client zone=hb_auth_limit:1m rate=10r/m;
log_format hb_private '$remote_addr [$time_local] "$request_method $uri" $status $body_bytes_sent';

server {
    listen 443 ssl http2;
    server_name homebox.example.com;
    ssl_certificate /etc/nginx/ssl/homebox.example.com/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/homebox.example.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    server_tokens off;
    access_log /var/log/nginx/homebox-access.log hb_private;
    add_header Strict-Transport-Security "max-age=15552000" always;
    add_header X-Robots-Tag "noindex, nofollow" always;
    client_max_body_size 12m;
    location / {
        limit_req zone=hb_auth_limit burst=8 nodelay;
        limit_req_status 429;
        proxy_pass http://127.0.0.1:7745;
        proxy_http_version 1.1;
        proxy_set_header Host homebox.example.com;
        proxy_set_header X-Forwarded-Host homebox.example.com;
        proxy_set_header X-Forwarded-Proto https;
        proxy_set_header X-Forwarded-Port 443;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header Forwarded "";
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection $hb_connection;
        proxy_cookie_flags ~ secure;
        proxy_read_timeout 3600s;
        proxy_send_timeout 120s;
    }
}
HTTPS
nginx -t
if ! grep -q HBOX_OPTIONS_TRUST_PROXY compose.yaml; then
  sed -i '/HBOX_OPTIONS_ALLOW_REGISTRATION:/a\      HBOX_OPTIONS_TRUST_PROXY: "true"' compose.yaml
fi
docker compose config -q
docker compose up -d --pull never
curl -fsS --retry 8 --retry-all-errors --retry-delay 1 http://127.0.0.1:7745/api/v1/status
systemctl reload nginx
install -m 600 "$site" nginx-homebox.conf
curl -fsS --retry 3 --retry-all-errors "https://$domain/api/v1/status"
curl -sS -o /dev/null -w '%{http_code}\n' "https://$domain/api/v1/entities"
/root/.acme.sh/acme.sh --list | grep -F "$domain"
```

核对重定向、证书域名、匿名资产接口 401、无邀请注册 403、登录后 WebSocket 握手 101、两个入口的集合 ID 一致。公网代理将请求体上限设为 12 MiB，大型集合导入使用私有入口。换机时还需重新配置 Nginx 和证书，应用备份不包含证书私钥。

## 四、复现 Checklist

- [ ] 服务器确认端口空闲、镜像摘要一致、容器健康，服务仅绑定回环地址。
- [ ] 本机验证登录、中文、人民币、位置和模板。无邀请的注册请求应返回 403。
- [ ] 重启容器后复查台账，在备份副本中用模板新建设备并核对 5 个字段。
- [ ] 接入新电脑需要单独授权访问通道和台账账户。异机加密备份另行安排。

## 五、踩坑记录

- 首次安装直接关闭注册会导致无法建立首个账户。把首次注册限制在不发布端口的临时容器中。
- 用户 socket 加上对连接服务的 `After` 依赖会与 `sockets.target` 形成启动环。保留 `Wants`，运行 `systemd-analyze --user verify` 复查。
- SQLite 使用 WAL，直接复制主文件可能漏掉已提交的记录。先用 `.backup` 做快照，再打包附件，尽量避开大量附件变更。每天 03:20 同机备份，保留约 7 天，不能恢复整盘丢失。

## 六、文件清单

| 位置 | 用途 |
| --- | --- |
| `/opt/homebox/compose.yaml`、`.env`、`data/` | 服务、密钥和业务数据，恢复时一起保留 |
| `/opt/homebox/backup.sh`、`backups/`、`/etc/cron.d/homebox` | 备份和计划 |
| `/var/lib/homebox-link/.ssh/authorized_keys` | 限制公钥只能连接本机应用端口 |
| `~/.local/share/homebox/`、`~/.config/systemd/user/homebox*` | 私有连接配置，私钥禁止外发 |
| `~/.local/share/applications/homebox.desktop` | 可选的应用菜单入口 |

## 七、存放位置编号与核对

- 在「位置」中复用已有区域，先确认空占位是否可改名。层级依次为区域、机柜或货架、层、可选的料盒位或格位。机柜可直接存放设备。
- 用位置名称保存现场编码。机柜暂不建档，货架名用 ①–④ 加中文大写架名，避免浏览器按本地语言排序时贰号架显示在壹号架之前。办公区壹号架在衣架旁、贰号架在实验桌旁，设备间叁号架有蓝色料盒、肆号架按整层管理。四架第三级统一只显示“第1层、第2层……”，顶板为第 1 层。各层用途待定。料盒编码中的层号与格号补足两位。例如 `C-03-01` 表示叁号架第 3 层的第 1 个料盒。面向货架，每排从左向右，蓝盒上排 01–05、下排 06–10。物品移位时保留资产编号。
- 办公区第四级直接使用现场手写号，不补前导零。未贴号的层按整层定位。跨多个贴号的物品只在最左贴号登记一次，在物品备注写明架、层、起止号。对照表按同层从左到右计算并分字母段生成备注，不会自动锁定其余位置，摆放前仍需检查实物。
- 批量建档前私下留存位置快照。按父子顺序创建，写入中断时重新读取位置树，核对名称、上级和类型后再补缺。最后检查编号唯一性、完整路径和资产数量。含内部链接的对照表只留在本机。

### A4 位置标签试打

1. 核对当前集合位置树和完整位置列表，按位置唯一标识关联。二维码编码为已部署的 HTTPS 入口加 `/location/<位置 UUID>`，标签文字使用现场位置编号，区域根节点用原生编号。二维码不包含登录凭证。
2. A4 纵向每页 4 列 × 9 行，每格 50 × 30 mm。无间隙居中时左右边距各 5 mm，上下各 13.5 mm。收到实际刀模后，以首格左上角和相邻两格的起点距离校正边距与步距。
3. 导出带边框和 50 mm 标尺的试打版及无框版，逐格解码核对位置链接。普通纸按实际大小 100% 单面打印第一页，实测标尺并试扫四角与中间的二维码。套准实物后再用无框版。含内部位置链接的 PDF 留在本机私有目录。

### 从采购清单到现场上架

1. 以到货表的物料编号和行号为索引。采购表用于核对型号、包装和采购批次，多张表包含同一批物料时只保留一次收货记录。缺编号的行先用行号定位。
2. 整机和项目在用件只核实去向。对部分装机的批次，现场只清点剩余可用量，注明个、袋、卷或套。未确认的数值留空，实收和应收不一致时先核计量单位、拆包和领用记录。
3. 先试一个料盒，一袋一个物料编号，同盒不同规格分袋。物料袋写物料号，料盒贴位置码。核对现场数量和实际位置后再录入。离线盘点页通过下载已填副本保留记录，与正式台账分开维护。
