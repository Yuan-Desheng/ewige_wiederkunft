---
createTime: 2026-12-24 10:08
笔记ID: "20261224100800"
multiFile:
multiMedia:
description: 用两组可调支座处理电路板原版 CAD 缺失孔位。
笔记类型: 收集笔记
阐述日期:
tags:
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/工作领域/归档/卡片盒笔记主题索引卡/3D打印与机器人.canvas|3D打印与机器人]]"
---

## FR5 与 AmazingHand 双板侧挂盒的参数化试配

```meta-bind-embed
[[笔记抬头模块]]
```

> 用于复现到其他项目。openRobotWholeMachine 的 CadQuery 静态试配，省略现场照片及设备信息。

## 一、原理

[原版](https://github.com/pollen-robotics/AmazingHand/tree/3e8241074df3436a3044ced4881e3bb2133aa725/cad)的底座内底平面没有板孔。用外圈两个已知孔作为支耳的定位基准，其余两组 PCB 用浮动垫块。调整窗中心按估计孔距设置，板孔需现场核验。

## 二、代码

design.py

```python
"""Twin PCB enclosure. CadQuery 2.8.0, all dimensions mm. Static fit only.
XY origin = FR5 axis, Z positive toward hand. Fit-hole pitches are design
assumptions, NOT measurements. See README for the adjustable mount limits.
"""
from pathlib import Path
from itertools import product
from math import sqrt
from collections import Counter
import json
import struct
import cadquery as cq

ROOT = Path(__file__).resolve().parent
WRIST = ROOT.parent / '2026-12-22-FR5-AmazingHand' / 'wrist'
# x centre, y relative to near edge, target screw spacing X and Y
BOARDS = {'B': (-15, 27, 25, 32), 'A': (25, 32, 23, 32)}
Y = 47
R = 39 / sqrt(2)
EARS = [(-R, R), (R, R)]
POSTS = list(product((-39.5, 39.5), (Y+4.2, Y+59.8)))
W = cq.Workplane


def box(x, y, z, w, d, h, fillet=0):
    p = W('XY').box(w,d,h,centered=(True,True,False))
    if fillet:
        p = p.edges('|Z').fillet(fillet)
    return p.translate((x,y,z))


def circles(points, z, height, radius):
    return W('XY',origin=(0,0,z)).pushPoints(points).circle(radius).extrude(height)


def pads(key):
    x,y,px,py = BOARDS[key]
    return [(x+i*px/2, Y+y+j*py/2) for i,j in product((-1,1),repeat=2)]


def base():
    body = box(0,Y+32,0,90,64,32,5).cut(box(0,Y+32,3,85.2,59.2,31,3))
    # Continuous open-top entries avoid threading the connectors through small holes.
    body = body.cut(box(0,Y,6,28,10,30))
    body = body.cut(box(45,Y+32,3,9,48.4,30))
    for x,y in EARS:
        body = body.union(box(x,(y-6+Y+6)/2,0,12,Y+6-(y-6),3,5))
    body = body.cut(circles(EARS,-1,5,2.3))
    body = body.union(circles(POSTS,1,31,3.6)).cut(circles(POSTS,-1,35,1.7))
    for key in BOARDS:
        for x,y in pads(key):
            body = body.cut(box(x,y,-1,6.6,6.6,6,1.3))
    return body.clean()


def cap():
    p = box(0,Y+32,0,90,64,2.4,5).cut(circles(POSTS,-1,5,1.7))
    for x in range(-30,31,6):
        p = p.cut(box(x,Y+32,-1,2.6,24,5,1.2))
    return p


def slider(upper):
    p = box(0,0,0,12,12,1.8,1.3)
    if upper:
        p = p.union(circles([(0,0)],1.8,4.2,2.3))
    return p.cut(circles([(0,0)],-1,8,1.2))


def save_step(obj, stem):
    path = ROOT/(stem+'.step')
    obj.exportStep(str(path))
    path.write_text(''.join(s.rstrip()+'\n' for s in path.read_text().splitlines()))
    q = cq.importers.importStep(str(path))
    assert q.val().isValid() and len(q.solids().vals()) == len(obj.Solids())


def save_stl(obj, stem):
    path = ROOT/(stem+'.stl')
    obj.exportStl(str(path), tolerance=.012, angularTolerance=.09)
    seen = Counter()
    for f in struct.iter_unpack('<12fH',path.read_bytes()[84:]):
        a,b,c = f[3:6],f[6:9],f[9:12]
        for edge in ((a,b),(b,c),(c,a)):
            seen[tuple(sorted(edge))]+=1
    assert set(seen.values()) == {2}, stem


def mount_parts():
    return [cq.importers.importStep(str(WRIST/f)).val().rotate((0,0,0),(0,1,0),180)
            .translate((0,0,28)) for f in ['01-wrist.step','02-FR5.step']]


def main():
    tray, lid, top, lower = [o.val() for o in [base(),cap(),slider(True),slider(False)]]
    volumes = {}
    for stem,part in zip(('01-tray','02-lid','03-standoff','04-backing'),(tray,lid,top,lower)):
        assert part.isValid() and len(part.Solids())==1
        save_step(part,stem)
        save_stl(part,stem)
        volumes[stem] = round(part.Volume(),2)
    hardware = [part.translate((x,y,0)) for row,part in enumerate([top,lower])
                for y in [row*32,row*32+16] for x in [0,16,32,48]]
    save_stl(cq.Compound.makeCompound(hardware),'05-pad-set')
    wrist, disc = mount_parts()
    cover = lid.translate((0,0,32))
    assembled = [tray,cover,wrist,disc]
    for key in BOARDS:
        for x,y in pads(key):
            assembled.extend([top.translate((x,y,3)), lower.translate((x,y,-1.8))])
    save_step(cq.Compound.makeCompound(assembled),'06-fit')
    for i,obj in enumerate(assembled):
        for other in assembled[:i]:
            if obj.distance(other)<0.0001:
                assert obj.intersect(other).Volume()<1e-5, i
    assert tray.distance(wrist) < 1e-5 and tray.distance(cover)<1e-5
    def free(tool, objects):
        for obj in objects:
            assert tool.intersect(obj).Volume()<1e-5
    for x,y in EARS:
        free(cq.Solid.makeCylinder(2.2,24,cq.Vector(x,y,-19)),assembled[:4])
    for x,y in POSTS:
        free(cq.Solid.makeCylinder(1.6,38,cq.Vector(x,y,-1)),assembled[:4])
    for key in BOARDS:
        for x,y in pads(key):
            free(cq.Solid.makeCylinder(1.1,13,cq.Vector(x,y,-2)),assembled)
            for dx,dy in product((-2,2),repeat=2):
                free(cq.Solid.makeCylinder(1.1,6,cq.Vector(x+dx,y+dy,-1)),[tray])
                free(top.translate((x+dx,y+dy,3)),[tray])
    # Envelope checks only. PCB parts and plugs not dimensioned in upstream STEP.
    free(box(-15,Y+27,9,31,38,20).val(),assembled)
    free(box(25,Y+32,9,29,38,20).val(),assembled)
    free(box(43,Y+32,7,16,40,19).val(),[tray,cover])
    free(box(0,40,7,24,25,10).val(),assembled)
    log = dict(unit='mm',volumes=volumes,ear_centres=EARS,
               candidate_centres={k:pads(k) for k in BOARDS},
               verified='STEP and STL integrity, digital fit and nominal clearance probes only')
    (ROOT/'check.json').write_text(json.dumps(log,indent=2)+'\n')
    print(log)


if __name__ == '__main__':
    main()
```

source_check.py

```python
"""Compare the two fixed base STL files and check the STEP tray face.
Arguments: upstream base STEP, upstream base STL, Juxi base STL.
"""
from pathlib import Path
from hashlib import sha256
import sys
import cadquery as cq
import numpy as np

step, original, juxi = map(Path,sys.argv[1:])
assert sha256(step.read_bytes()).hexdigest() == 'c43a18930fedd13d33f21e6aa878b6a6153aed8fdfd36d2c147ee3939dbfb7f9'
assert sha256(original.read_bytes()).hexdigest() == 'f30cd988543ba43ecabac40c9058bcd4a371a47317fc863c5a70e98fd2604611'
assert original.read_bytes() == juxi.read_bytes()
s = cq.importers.importStep(str(step)).val().translate((-24.5,101,11.5)).rotate((0,0,0),(1,0,0),-90)
f = max((f for f in s.Faces() if f.geomType()=='PLANE'),key=lambda face:face.Area())
assert abs(f.Center().z-44)<1e-6 and len(f.Wires())==2
assert abs(f.Area()-np.pi*(64**2-28**2)) < 1e-4
v = np.fromfile(original,offset=84,dtype='3f4,(3,3)f4,u2')['f1'].reshape(-1,3)
r = np.hypot(v[:,0]-24.5,v[:,2]+11.5)
radii = np.unique(r[v[:,1]==-145].round(1))
assert np.allclose(radii,[28,64])
print('STL identical. STEP floor: annulus, R28 to R64, no board holes.')
```

## 三、配置 / 命令

保留原项目 outputs 内两级目录，进入双板安装盒目录运行。

```bash
uv run --with cadquery==2.8.0 python design.py
```

## 四、复现 Checklist

- [ ] 复核底座具体版本，按纸样核准 A、B 两板孔心。
- [ ] 检查侧窗、线束、支耳及电路板背面绝缘间距。
- [ ] 重新生成并回读模型，断电桌面试配，不带载。

## 五、踩坑记录

同名底座无法提供商用版安装柱。滑块极限位置可能碰角柱，需要同时核对侧窗和端部孔位。数模干涉检查不含实际板件和接头。

## 六、文件清单

- 必须保留 2026-12-22-FR5-AmazingHand/wrist 中的 01-wrist.step、02-FR5.step。
- 2026-12-24-FR5-AmazingHand-双板安装盒 中的 design.py 生成 CAD，source_check.py 校核两个上游来源，07-guide.pdf 用于纸样比对。参数调整后须重做纸样。

## 双板安装示意图

在双板安装盒目录下用 Blender 5.1.1 运行 `blender -b -t 12 -P mount_render.py -- /tmp/ah-mount`，再运行 `python mount_sheet.py /tmp/ah-mount` 和 `pdftoppm -png -singlefile -scale-to 2400 09-mount.pdf 09-mount`。排版依赖 ReportLab、文泉驿正黑和 DejaVu Sans。示意图和代码随 6e93596 保存。

每个孔由器件面向盒外依次穿过电路板、带柱支座、盒底调节窗、平背垫，再用螺母固定。板背离盒内底 6 mm，柱头要避开焊点。板件和紧固件仅作示意，挂耳朝下时右侧窗供 USB 和电源插拔。
