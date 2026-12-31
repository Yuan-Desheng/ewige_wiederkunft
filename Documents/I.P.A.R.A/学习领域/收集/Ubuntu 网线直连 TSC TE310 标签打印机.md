---
createTime: 2026-12-29 11:08
笔记ID: "20261229110837"
multiFile:
multiMedia:
description: 用独立网口给 TE310 分配地址，设置 300 dpi 标签队列并区分任务送达和实际出纸。
笔记类型: 收集笔记
阐述日期:
tags:
  - Linux
  - 打印机
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/学习领域/归档/卡片盒笔记主题索引卡/Linux.canvas|Linux]]"
---

## Ubuntu 网线直连 TSC TE310 标签打印机

```meta-bind-embed
[[笔记抬头模块]]
```

> 来自 Ubuntu 26.04 的标签机配置，用于复现到其他项目。仅适用独立网线直连，网络示例不含现场设备标识。

## 日常使用

电脑连 Wi-Fi 上网，网线直插打印机。电脑更换网络或打印机关机再开后，如直连配置没有自动恢复，手动选择 `TE310-Direct`。仅在网线直连打印机时启用，接入办公交换机前切回普通有线连接。打印选择 `TSC_TE310`、实际单张标签尺寸、100% 比例。首张核对走纸和扫码结果，再批量打印。

## 配置直连

[TE 系列规格](https://fs.tscprinters.com/system/files/te_series_en_web_20261016.pdf) 中 TE310 支持 ZPL 模拟。下例用 NetworkManager 提供单地址 DHCP，禁止从直连口转发，不接管默认路由。先用 `nmcli device status` 查独立网口名。网段冲突时连同下文打印地址一并替换。首次新建连接执行一次。

```bash
read -rp '直连打印机的网口名 ' eth
nmcli connection add type ethernet ifname "$eth" con-name TE310-Direct autoconnect no \
  ipv4.method shared ipv4.addresses 10.42.173.1/30 ipv4.never-default yes \
  ipv4.shared-dhcp-range '10.42.173.2,10.42.173.2' ipv6.method disabled \
  ipv4.routing-rules "priority 104 iif $eth type prohibit"
nmcli connection up TE310-Direct
```

打印机开启 DHCP 后，访问 `http://10.42.173.2/` 核对机型。若网络先于打印机启用，等待打印机取得地址。若打印机先开且仍未申请地址，正常重启打印机，检查直连配置是否仍处于活动状态。

## 生成标签驱动配置

适用于 CUPS 2.4，要求系统提供 `rastertolabel` 和 `drv:///sample.drv/zebra.ppd`。将下列代码保存为 `setup.py`。只在当前目录生成配置，安装时由 CUPS 复制。

```python
from pathlib import Path
import re, sys
w,h=map(int,sys.argv[1:3])
sizes=[(w,h),(40,30),(40,20),(40,25),(40,40),(30,20),(32,19),(50,25),(50,30),(50,40),(60,40),(70,50),(80,50),(100,100),(100,150)]
sizes=list(dict.fromkeys(sizes))
def label(a,b):return f'{min(a,b)}x{max(a,b)}mm'+('Rotated' if a>b else '')+'.Fullbleed'
p=Path('base.ppd').read_text()
p=p.replace('Zebra ZPL Label Printer','TSC TE310 CUPS ZPL').replace('*Manufacturer: "Zebra"','*Manufacturer: "TSC"').replace('zebra.ppd','te310.ppd').replace('"(ZPL Label Printer)"','"(TE310)"')
p=p.replace('*DefaultResolution: 203dpi','*DefaultResolution: 300dpi').replace('*DefaultMediaType: Saved','*DefaultMediaType: Thermal').replace('*DefaultzePrintMode: Saved','*DefaultzePrintMode: Tear')
p=re.sub(r'^\*(?:[a-zA-Z_]+\.)?Resolution (203|600)dpi/.*\n','',p,flags=re.M)
for key in ['PageSize','PageRegion','PaperDimension','ImageableArea']:
 p=re.sub(r'^\*(?:[a-zA-Z_]+\.)?'+key+r' .*\n','',p,flags=re.M)
 fields=[f'*Default{key}: '+label(w,h)]
 for a,b in sizes:
  dims=f'{a*72/25.4:.3f} {b*72/25.4:.3f}'
  data={'PageSize':f'<</PageSize[{dims}]/ImagingBBox null>>setpagedevice','PaperDimension':dims,'ImageableArea':'0 0 '+dims}
  fields.append(f'*{key} {label(a,b)}/{a} x {b} mm: "'+data.get(key,data['PageSize'])+'"')
 p=p.replace('*Default'+key+': w288h360','\n'.join(fields))
p=p.replace('*MaxMediaWidth: "576"','*MaxMediaWidth: "299"').replace('Width: 1 points 36 576','Width: 1 points 36 299')
for lang in re.search(r'\*cupsLanguages: "en (.*)"',p).group(1).split():
 for a,b in sizes:
  p+=f'*{lang}.PageSize {label(a,b)}/{a} x {b} mm: ""\n'
Path('TE310.ppd').write_text(p)
```

## 安装与验证

尺寸参数为标签宽度和进纸方向的长度，单位为毫米。本次为 40 × 30。使用具备打印机管理权限的账号运行。

```bash
/usr/lib/cups/daemon/cups-driverd cat drv:///sample.drv/zebra.ppd > base.ppd
python3 setup.py 40 30
cupstestppd TE310.ppd && lpadmin -p TSC_TE310 -E -D 'TSC TE310 - 300 dpi' \
  -v 'socket://10.42.173.2:9100/?waiteof=false&contimeout=10' \
  -P "$PWD/TE310.ppd" -o printer-is-shared=false -o printer-error-policy=abort-job
lpoptions -p TSC_TE310 -l
lpstat -p TSC_TE310
```

- [ ] 确认 `cupstestppd` 显示 PASS，打印机使用热转印和间隙感应，纸卷居中。
- [ ] 用同尺寸单页 PDF 试打一份。确认实物边缘、走纸和扫码，不要用 A4 系统测试页。
- [ ] 有线切换后确认当前选中直连配置，电脑 Wi-Fi 仍能上网。

## 排障

CUPS 完成只说明数据已送出。首次实机测试时队列已完成，简略查询 `<ESC>!?` 返回 `08`。详细查询 `<ESC>!S` 返回 `E@@H`，末位 `H` 为卡带，`D` 才是碳带耗尽。参考 [TSC 指令手册的状态查询表](https://fs.tscprinters.com/system/files/31-0000001-00_tspl_tspl2_programming_3_0.pdf#page=148) 和 [装带演示](https://www.youtube.com/watch?v=Hbude_-6w-0)。先确认带头贴在回收筒上、齿轮和纸筒同步转动、打印头下方的黑带平整，检查是否自动补打，避免重复提交。

## 实机对照结果

TE310 使用 40 × 30 mm 标签和碳带。间隙校准后设备识别为连续纸，试验按 32 mm 步长送纸，含估算的 2 mm 间隙。TEST 11 至 14 均在回退后报卡带。TEST 15 保持热转印和相同步长，临时关闭撕纸定位，回读为 OFF，再通过 CUPS 原始模式发送一张含二维码、文字和黑条的 TSPL 标签。

设备仍报告过回退，随后进入打印并恢复就绪。用户确认纸面出现二维码。试后已恢复并读回 Tear。仅验证了单次原生指令显色，尚未确认扫码、连续定位或 PDF 驱动输出，也不能据此断定撕纸定位是卡带原因。
