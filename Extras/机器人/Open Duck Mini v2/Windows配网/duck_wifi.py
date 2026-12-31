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
