---
createTime: 2026-12-26 14:54
笔记ID: "20261226145455"
multiFile:
multiMedia:
description: 用双带槽、侧盒夹条与桌夹压板完成单盘静态试配。
笔记类型: 收集笔记
阐述日期:
tags:
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/工作领域/归档/卡片盒笔记主题索引卡/3D打印与机器人.canvas|3D打印与机器人]]"
---

## FR5 六点理线夹的建模与 A1 合盘校验

```meta-bind-embed
[[笔记抬头模块]]
```

> 用于复现到其他项目。openRobotWholeMachine 的 CadQuery、Bambu Studio 与 Blender 工作流，省略现场影像、通信和设备连接资料。

## 一、原理

侧盒实边夹 A → 前臂同侧 B/C → 上臂同侧 D/E → 桌夹压翼 F。宽带环抱直筒，窄带在独立上孔固定护套，保留腕、肘、肩三个外弯。见 [[FR5 与 AmazingHand 双板侧挂盒的参数化试配]]。仅断电静态试配。设计基于直径 80、90 mm 和护套 12 mm 的假设，实测后再定。

## 二、代码

### design.py

```python
"""FR5 / AmazingHand A-F, static fit, dimensions mm. CadQuery 2.8.
Local X transverse, Y along sleeve, Z away from the mounting surface.
"""
from pathlib import Path
import json
import cadquery as cq
import trimesh
import numpy as np

root = Path(__file__).resolve().parent
boxdir = root.parent/'2026-12-24-FR5-AmazingHand-双板安装盒'
FRONT, UPPER, BUNDLE, LINER = 80.,90.,12.,1.
R = (BUNDLE+2*LINER+1)/2
W = max(26., 2*R+10)
PITCH = 79.
V = cq.Vector

def box(x,y,z,w,d,h,f=0):
    p = cq.Workplane('XY').box(w,d,h,centered=(True,True,False))
    if f: p=p.edges('|Z').fillet(f)
    return p.translate((x,y,z))

def axial(radius,z):
    return cq.Solid.makeCylinder(radius,90,V(0,-45,z),V(0,1,0))

def slot(z,width,height):
    return box(0,0,z,2*W,width,height).edges('|X').fillet(.65)

def saddle(diameter=None):
    h,depth,low=(15,28,-4) if diameter else (12.4,24,0)
    p=box(0,0,low,W,depth,h+R-low).cut(axial(R,h+R))
    if diameter:
        r=diameter/2+LINER
        p=p.cut(axial(r,-r))
    p=p.edges('|Y').fillet(.85)
    if diameter: p=p.cut(slot(2.6,22,4))
    p=p.cut(slot(h-5.8,12,3.2))
    # Small edge breaks at strap exits and saddle ends.
    return p.edges().fillet(.36)

def end(anchor):
    if anchor=='A':
        base=box(-20,0,0,12,PITCH+10,4,4).union(box(-6.5,0,0,39,24,4,2))
        base=base.cut(cq.Workplane('XY',origin=(0,0,-1)).pushPoints(
            [(-18.2,i*PITCH/2) for i in (-1,1)]).circle(1.8).extrude(6))
    else:
        base=box(19.5,0,0,65,40,5,4)
    return base.edges('>Z').fillet(.5).union(saddle()).clean()

def upright(p,diameter):
    p=p.rotate((0,0,0),(1,0,0),90).translate((0,0,14))
    mark=cq.Workplane('XY',origin=(0,-5,28)).text(str(int(diameter)),5,-.6,
         font='DejaVu Sans',kind='bold',combine=False)
    return p.cut(mark)

def bounds(p):
    b=p.val().BoundingBox()
    return np.array([[b.xmin,b.ymin,b.zmin],[b.xmax,b.ymax,b.zmax]])

def export(p,name,step=True):
    assert p.val().isValid() and (not step or len(p.solids().vals())==1)
    if step:
        path=root/(name+'.step')
        cq.exporters.export(p,str(path))
        path.write_text(''.join(s.rstrip()+'\n' for s in path.read_text().splitlines()))
        q=cq.importers.importStep(str(path))
        assert q.val().isValid() and abs(q.val().Volume()-p.val().Volume())<.01
    stl=root/(name+'.stl')
    p.val().exportStl(str(stl),tolerance=.03,angularTolerance=.17,relative=False)
    mesh=trimesh.load_mesh(stl)
    assert mesh.is_volume and np.isclose(mesh.volume,p.val().Volume(),rtol=.002),name
    assert len(mesh.split())==(1 if step else 6)
    return mesh

def check_fit(a):
    lid=cq.importers.importStep(str(boxdir/'02-lid.step')).translate((0,0,32))
    tray=cq.importers.importStep(str(boxdir/'01-tray.step'))
    rail=a.rotate((0,0,0),(0,0,1),90).translate((0,125,34.4+LINER))
    pins=cq.Workplane('XY').pushPoints([(i*PITCH/2,106.8) for i in [-1,1]]).circle(1.5).extrude(45)
    for obj in (lid,tray):
        assert obj.intersect(rail).val().Volume()<1e-6
    for obj in (lid,tray,rail):
        assert obj.intersect(pins).val().Volume()<1e-6
    assert bounds(rail)[0,1]>91 and bounds(lid)[1,2]<34.401
    return dict(pitch=PITCH,stack=34.4+LINER+4,vent_gap=round(bounds(rail)[0,1]-91,2),
                pins='2 x D3 pass',interference_mm3=0)

def main():
    pieces={'A':end('A'),'BC':upright(saddle(FRONT),FRONT),
            'DE':upright(saddle(UPPER),UPPER),'F':end('F')}
    report={'lid':check_fit(pieces['A']),'layout':{}}
    for k,p in pieces.items():
        m=export(p.translate((0,0,0)),k)
        print(k, m.extents.round(2),round(m.volume))
    parts=[]
    for k,x,y in [('A',-50,34),('F',51,34),('B',-72,-26),('C',-24,-26),
                  ('D',24,-26),('E',72,-26)]:
        p=next(v for label,v in pieces.items() if k in label)
        if k=='A': p=p.rotate((0,0,0),(0,0,1),-90)
        b=bounds(p)
        assert abs(b[0,2])<.05,b
        p=p.translate((x-b[:,0].mean(),y-b[:,1].mean(),0))
        report['layout'][k]=bounds(p).round(4).tolist()
        parts.append(p.val())
    m=export(cq.Workplane(obj=cq.Compound.makeCompound(parts)),'plate',False)
    report['size']=m.extents.round(3).tolist()
    (root/'cad-check.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['lid'],report['size'])
if __name__=='__main__': main()
```

### slice.sh

```bash
#!/bin/bash
set -eu
cd "$(dirname "$0")"
bambu-studio --load-settings "machine.json;process.json" --load-filaments filament.json --orient 0 --arrange 1 --slice 0 --outputdir . --export-3mf FR5_AH_Clips_A-F_A1_PLAplus_20261226_v1.gcode.3mf plate.stl >slice.log 2>&1
head -13 plate_1.gcode
```

### review.py

```python
"""Check archived A1 toolpaths against all six CAD bounds."""
from pathlib import Path
import hashlib
import json
import re
import zipfile
from collections import Counter
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

root = Path(__file__).resolve().parent
file = next(root.glob('FR5_AH_Clips*.gcode.3mf'))
with zipfile.ZipFile(file) as z:
    assert z.testzip() is None
    plates = [n for n in z.namelist() if n.endswith('.gcode')]
    assert plates == ['Metadata/plate_1.gcode']
    raw = z.read(plates[0])
    assert hashlib.md5(raw).hexdigest() == z.read(plates[0]+'.md5').decode().strip().lower()
    meta = json.loads(z.read('Metadata/plate_1.json'))
    heights = [float(v) for v in re.findall(r'^; Z_HEIGHT: (.+)$',raw.decode(),re.M)]
    gcode = raw.decode()
    x = y = e = 0.0
    relative_e = False
    absolute_xyz = True
    layer = -1
    feature = 'Custom'
    speed = 0.0
    paths = {}
    speeds = []
    for line in gcode.splitlines():
        if line.startswith('; CHANGE_LAYER'):
            layer += 1
            paths[layer] = []
        if line.startswith('; FEATURE: '):
            feature = line.split(': ', 1)[1]
        cmd = line.split(';', 1)[0].strip()
        if cmd == 'M83': relative_e = True
        if cmd == 'M82': relative_e = False
        if cmd == 'G90': absolute_xyz = True
        if cmd == 'G91': absolute_xyz = False
        match = re.match(r'^(G0|G1|G2|G3|G92)\b(.*)', cmd)
        if not match: continue
        kind, tail = match.groups()
        v = {a: float(b) for a, b in re.findall(r'([XYEF])\s*([-+]?(?:\d*\.\d+|\d+))', tail)}
        if kind == 'G92':
            if 'E' in v: e = v['E']
            continue
        nx = (v['X'] if absolute_xyz else x + v['X']) if 'X' in v else x
        ny = (v['Y'] if absolute_xyz else y + v['Y']) if 'Y' in v else y
        de = v.get('E', 0) if relative_e else v.get('E', e) - e
        speed = v.get('F', speed)
        if layer >= 0 and de > 0 and np.hypot(nx - x, ny - y) > .00001 and feature != 'Custom':
            assert kind == 'G1', 'Arc fitting was disabled for exact segment rendering'
            assert 0 <= min(x, nx) <= max(x, nx) <= 256
            assert 0 <= min(y, ny) <= max(y, ny) <= 256
            paths[layer].append(((x, y), (nx, ny), feature))
            if layer==0: speeds.append((feature,speed / 60))
        x, y = nx, ny
        if 'E' in v: e = e + v['E'] if relative_e else v['E']
assert len(paths)==117 and np.allclose(heights,.2+np.arange(117)*.24)
assert not meta['is_seq_print'] and abs(meta['nozzle_diameter']-.4)<1e-4
for setting in ('curr_bed_type = Textured PEI Plate','brim_type = outer_only','brim_width = 4',
                'enable_support = 0','wall_loops = 4','sparse_infill_density = 20%',
                'textured_plate_temp = 60','nozzle_temperature = 220'):
    assert '; '+setting+'\n' in gcode,setting
assert max(v for f,v in speeds)<=15.01
layout=json.loads((root/'cad-check.json').read_text())['layout']
rect=np.array(list(layout.values()))[:,:,:2]
shift=128-(rect[:,0].min(0)+rect[:,1].max(0))/2
rect+=shift
fig,ax=plt.subplots(figsize=(10,6))
colors=['#225489','#805369','#018774','#018774','#bc6418','#bc6418']
spans=Counter()
for layer,segments in paths.items():
    lines=np.array([p[:2] for p in segments])
    brim=np.array([p[2]=='Brim' for p in segments])
    found=np.zeros(len(lines),dtype=int)
    for i,(lo,hi) in enumerate(rect):
        inside=((lines>=lo-4.6)&(lines<=hi+4.6)).all(axis=(1,2))
        found+=inside
        model=lines[inside&~brim].reshape(-1,2)
        if heights[layer] < layout[list(layout)[i]][1][2]-.15:
            assert len(model)>0
        assert ((model>=lo-.2)&(model<=hi+.2)).all()
        if layer==0:
            assert sum(inside&brim)>0
            ax.add_collection(LineCollection(lines[inside&brim],colors='#aac6d6',linewidths=.58))
            ax.add_collection(LineCollection(lines[inside&~brim],colors=colors[i],linewidths=.75))
            key=list(layout)[i]
            label={'B':'B   80','C':'C   80','D':'D   90','E':'E   90'}.get(key,key)
            ax.text((lo[0]+hi[0])/2,hi[1]+9,label,ha='center',va='center',weight='bold',color=colors[i],fontsize=14)
        z=heights[layer]
        center=(lo+hi)/2
        # Continuous open core of each strap tunnel, including walls and infill.
        # Also check whole line segments, not just endpoints.
        e=lines[inside&~brim]
        def clear(axis,mid,margin):
            assert ((e[:,:,axis].max(axis=1)<mid-margin)|
                    (e[:,:,axis].min(axis=1)>mid+margin)).all(),(layer,i,mid)
        if i<2 and 7.3<=z<=9.2:
            axis=0 if i==0 else 1
            clear(axis,center[axis],5.15)
        if i>=2:
            if 4<=z<=24: clear(1,lo[1]+22.5-4.6,1.5)
            if 9<=z<=19: clear(1,lo[1]+22.5-10.8,1.1)
        if i==0 and z<3.7:
            for dx in [-39.5,39.5]:
                hole=center+[dx,11.7]
                assert np.min(np.linalg.norm(model-hole,axis=1))>1.52
        for j in np.where(inside)[0]:
            if segments[j][2]=='Bridge':
                spans[(list(layout)[i],round(heights[layer],2))]=max(spans[(list(layout)[i],round(heights[layer],2))],round(float(np.linalg.norm(lines[j,1]-lines[j,0])),2))
    assert (found==1).all(),layer
ax.set(xlim=(28,228),ylim=(74,192),aspect='equal')
ax.axis('off')
fig.savefig(root/'paths.png',dpi=165,bbox_inches='tight',pad_inches=.02)
print(spans.most_common(14))
summary=dict(file=file.name,output_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
             gcode_sha256=hashlib.sha256(raw).hexdigest(),layers=len(paths),parts=6,
             inside_bed=True,brim_all=True,strap_cores=10,supports=False,first_layer_max_mm_s=max(v for f,v in speeds),
             time=re.search('total estimated time: (.*)',gcode)[1],
             grams=float(re.search(r'total filament weight .* : (.*)',gcode)[1]))
(root/'check.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)
```

### render.py

```python
"""Run blender -b -t 10 -P render.py -- art. Hardware and straps schematic."""
import bpy as b
from mathutils import Vector
import json, sys, math
from pathlib import Path

out = Path(sys.argv[-1]).resolve()
out.mkdir(exist_ok=True, parents=True)
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = 12
s.cycles.use_denoising = True
s.render.resolution_percentage = 100
s.render.film_transparent = True
s.world = b.data.worlds.new('Softbox')
s.world.color = (.62, .68, .76)
s.view_settings.view_transform = 'AgX'
s.view_settings.look = 'AgX - Medium High Contrast'
def aim(o, target):
    o.rotation_euler = (Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()

for pos, power, size in [((-50,70,-120),260000,110),((65,-40,-100),160000,100),((-65,-65,180),365000,130),((125,45,105),215000,115),((-35,150,85),180000,100)]:
    b.ops.object.light_add(type='AREA',location=pos)
    light = b.context.object
    light.data.energy = power
    light.data.shape = 'DISK'
    light.data.size = size
    aim(light,(0,40,15))
b.ops.object.camera_add()
cam = b.context.object
s.camera = cam
cam.data.type = 'ORTHO'
def render(name, target, direction, scale, w=1200, h=1200):
    cam.location = Vector(target)+Vector(direction)
    cam.data.ortho_scale = scale
    aim(cam,target)
    s.render.resolution_x, s.render.resolution_y = w,h
    s.render.filepath = str(out/(name+'.png'))
    b.ops.render.render(write_still=True)

def material(name, col, metal=0):
    m=b.data.materials.new(name)
    m.use_nodes=True
    shader=m.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=(*col,1)
    shader.inputs['Metallic'].default_value=metal
    shader.inputs['Roughness'].default_value=.38
    return m

tray=material('Floor',(.086,.21,.32))
post=material('Inside',(1,.295,.025))
back=material('Outside',(.006,.58,.44))
pcb=material('FR4',(.82,.89,.82))
steel=material('Fasteners',(.39,.49,.6),.72)
gold=material('Copper',(.87,.49,.115),.67)
black=material('Resin',(.012,.019,.029))
ivory=material('Socket',(.98,.83,.56))

def finish(o,m,r=0):
    o.data.materials.append(m)
    if r:
        bevel=o.modifiers.new('edge','BEVEL')
        bevel.width=r
        bevel.segments=3
        bevel.limit_method='ANGLE'
        o.modifiers.new('normals','WEIGHTED_NORMAL')
    return o

def mesh(file,x,y,z,m):
    b.ops.wm.stl_import(filepath=str(Path(file+'.stl').resolve()))
    o=b.context.object
    o.location=(x,y,z)
    return finish(o,m)

def cube(x,y,z,w,d,h,m,r=.12):
    b.ops.mesh.primitive_cube_add(location=(x,y,z+h/2))
    o=b.context.object
    o.dimensions=(w,d,h)
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,m,r)

def cyl(x,y,z,r,h,m,n=48,bevel=.07):
    b.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=(x,y,z+h/2))
    return finish(b.context.object,m,bevel)

navy=material('Saddle',(.025,.12,.25))
band=material('Wide',(.005,.43,.33))
slim=material('Retainer',(.12,.64,.95))
liner=material('Liner',(.095,.12,.16))
def clear():
    for obj in list(s.objects):
        if obj.type=='MESH': b.data.objects.remove(obj,do_unlink=True)
def along(x,z,r,d,m):
    o=cyl(x,0,z-d/2,r,d,m,96)
    o.rotation_euler[0]=math.pi/2
def ribbon(pts,width,m,t=1,close=True):
    # Strip along a centreline in XZ. Extrude its thickness with normals.
    verts=[(x,y,z) for x,z in pts for y in (-width/2,width/2)]
    faces=[(2*i,2*i+1,(2*i+3)%len(verts),(2*i+2)%len(verts))
           for i in range(len(pts)-int(not close))]
    geo=b.data.meshes.new('strap')
    geo.from_pydata(verts,[],faces)
    o=b.data.objects.new('strap',geo)
    s.collection.objects.link(o)
    o.data.materials.append(m)
    mod=o.modifiers.new('thickness','SOLIDIFY')
    mod.thickness=t
    mod.offset=0
    edge=o.modifiers.new('roundover','BEVEL')
    edge.width=.22
    edge.segments=3
def arc(x,z,r,a,d,n=48):
    return [(x+r*math.cos(math.radians(a+(d-a)*i/n)),z+r*math.sin(math.radians(a+(d-a)*i/n))) for i in range(n+1)]
def harness(z,length):
    along(0,z-.5,6,length,post)
    ribbon(arc(0,z,7,180,360),22,liner,.97,False)
    ribbon([(-13.9,z-11.8),(13.9,z-11.8),(14.1,z),(13.3,z+1)]
            +arc(0,z-.5,6.6,67,113)+[(-13.3,z+1),(-14.1,z)],10,slim)
def body():
    o=mesh('BC',0,-14,0,navy)
    o.rotation_euler[0]=-math.pi/2

body()
render('bare',(0,0,11),(74,-113,74),52,900,760)
along(0,-41,40,65,pcb)
ribbon(arc(0,-41,40.5,73,107),28,liner,.96,False)
ribbon([(-14,4.5),(14,4.5),(15,3.5)]+arc(0,-41,40.7,42,-222,128)+[(-15,3.5)],20,band,1.25)
harness(22.5,84)
render('bands',(0,0,0),(91,-110,74),106,960,860)
clear()
# Inverse of the A placement transform, lid lies below the printed rail.
o=mesh('../2026-12-24-FR5-AmazingHand-双板安装盒/02-lid',-125,0,-3.4,pcb)
o.rotation_euler[2]=-math.pi/2
cube(-20,0,-1,11.5,87,1,liner)
mesh('A',0,0,0,navy)
for y in (-39.5,39.5):
    cyl(-18.2,y,4,3,3,steel)
    cyl(-18.2,y,7,1.33,.1,black,6)
harness(19.9,89)
render('edge',(-34,0,7),(114,-58,116),145,1100,905)
clear()
mesh('F',0,0,0,navy)
harness(19.9,66)
cube(6,0,-12,94,74,12,pcb,1)
cube(41,0,17,41,10,6,tray,1)
cube(58,0,-22,7,10,43,tray,1)
cube(41,0,-22,40,10,6,tray,1)
cube(32,0,-16,22,13,4,liner)
cyl(34,0,5,8,3,liner)
cyl(34,0,8,2.4,22,steel)
cyl(34,0,29,5,7,black)
render('desk',(17,0,7),(56,-109,74),120,1080,920)
```

### guide.py

```python
"""Produce the A-F workshop sheets from the actual meshes and print paths."""
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from pathlib import Path
import json

pdfmetrics.registerFont(TTFont('cn','/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',subfontIndex=0))
pdfmetrics.registerFont(TTFont('bold','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
c=canvas.Canvas('guide.pdf',pagesize=(1140,790))
c.setTitle('FR5 × AmazingHand ｜ 六点理线夹 · A1 静态试配版')
ink='#143453'; gray='#435f73'; blue='#205b9a'; teal='#007864'; gold='#a65314'; bg='#f0f5f9'
def rect(x,y,w,h,color,r=0):
    c.setFillColor(HexColor(color))
    c.roundRect(x,790-y-h,w,h,r,stroke=0,fill=1)
def txt(x,y,t,size=16,col=ink,f='cn',align='left'):
    c.setFillColor(HexColor(col)); c.setFont(f,size)
    fn={'right':c.drawRightString,'left':c.drawString,'mid':c.drawCentredString}[align]
    fn(x,790-y,t)
def pic(src,x,y,w,h):
    a=ImageReader(src)
    c.drawImage(a,x,790-y-h,w,h,preserveAspectRatio=True,anchor='c',mask='auto')
def heading(num,title,desc):
    rect(0,0,1140,790,bg)
    rect(0,0,1140,6,teal)
    txt(36,38,'FR5   /   AMAZINGHAND      +      A1     •     V1',14,teal,'bold')
    txt(1104,38,'2026.12.26      /      0%d    —    02'%num,14,gray,'bold','right')
    txt(34,84,title,32)
    txt(36,116,desc,17,gray)
def foot(msg):
    rect(34,723,1072,48,ink,10)
    txt(53,754,msg,16,'#ffffff')
    c.showPage()
def cap(x,y,k,title,color=teal):
    rect(x,y,65,30,color,6)
    txt(x+32.5,y+21,k,15,'#ffffff','bold','mid')
    txt(x+77,y+23,title,20)
heading(1,'六点理线夹怎么装','先断开机械臂和手的电源，用软绳试排。橙色代表整束护套，浅蓝窄带固定护套，绿色宽带固定夹座。')
for x,w in [(34,317),(365,411),(790,316)]: rect(x,139,w,397,'#ffffff',13)
cap(50,158,'A','侧盒边夹 × 1',blue)
cap(382,158,'B – E','沿臂双带座 × 4')
cap(805,158,'F','桌边压板 × 1',gold)
pic('art/edge.png',44,197,297,215)
pic('art/bare.png',371,233,156,145)
pic('art/bands.png',515,195,255,220)
pic('art/desk.png',796,195,302,220)
for x,rows in [(51,['装在远离挂耳的盖板实边。','孔距 79 mm，加 1 mm 软垫。','这两颗换 M3×45，复核螺母。','插头后留直段，避开风槽和法兰。']),
               (383,['刻 80 的装前臂，刻 90 的装上臂。','下孔穿 20 mm 软带，贴软衬绕直筒。','上孔穿 10 mm 软带，跨过护套回扣。','夹口朝外，避开接缝，不压扁线皮。']),
               (806,['另备小桌夹，夹住右侧平翼。','夹爪只压平面，避开穿带孔。','离基座中心约 360 mm。','多余线放在 F 之后，绕开底座。'])]:
    for i,row in enumerate(rows): txt(x,434+i*27,row,15.7,ink if i==0 else gray)
rect(34,554,1072,151,'#ffffff',12)
txt(52,585,'软绳标记  /  mm',19)
txt(1082,585,'按崔战伟 12 月 25 日安装图  ·  两端尾线另量  ·  不按刻度裁线',15,gray,'cn','right')
rect(82,628,974,3,'#b1c9da')
for i,(k,d) in enumerate(zip('ABCDEF',[0,490,610,1055,1200,1625])):
    x=85+194*i
    rect(x-16,614,32,32,blue if i==0 else gold if i==5 else teal,16)
    txt(x,636,k,16,'#ffffff','bold','mid')
    txt(x,677,str(d),16,ink,'bold','mid')
    if i<5: txt(x+97,620,['腕外弯 490','直段 120','肘外弯 445','直段 145','肩外弯 425'][i],15,gray,'cn','mid')
foot('三个活动弯独立留量。腕部绕开 J4–J6，肘弯走肘背，肩弯避开 J1、J2。仅供断电静态试配，不据此上电运动。')
data=json.loads(Path('check.json').read_text())
assert data['time']=='3h 38m 1s' and data['grams']==66.66
heading(2,'一盘六件，保持文件里的朝向','A1  ·  0.4 mm 喷嘴  ·  纹理 PEI 板  ·  外置 PLA+  ·  单色打印。左图按实际 G-code 首层路径绘制，浅蓝为外沿。')
rect(34,139,650,391,'#ffffff',12)
pic('paths.png',42,145,634,377)
rect(700,139,406,391,'#ffffff',12)
txt(722,176,'切片预计',19)
txt(722,222,'3 h 38 min 01 s',26,teal,'bold')
txt(722,255,'66.66 g    /    22.35 m    /    117 层',18,gray)
rect(722,273,356,1,'#dae6eb')
for j,(a,d) in enumerate([('层高','首层 0.20，之后 0.24 mm'),('温度','喷嘴 220 ℃，热床 60 ℃'),('结构','4 圈墙，20% 螺旋体填充'),('附着','外沿 4 mm，无支撑'),('首层速度','外墙 12，填充 15 mm/s'),('摆放','A、F 平放，B–E 端面着床')]):
    txt(722,308+38*j,a,16,gray)
    txt(826,308+38*j,d,16)
rect(34,546,1072,159,'#ffffff',12)
for i,(h,rows) in enumerate([('先量三处',['直筒外径约 80 / 90 mm，需实测。','护套按外径 12 mm 设计。','槽宽 15，贴衬后净宽约 13 mm。']),
                           ('另备辅料',['20 mm 宽软带 4 条，10 mm 窄带 6 条。','1 mm 软衬、开口护套、独立桌夹。','M3×45 两颗，配 M3 螺母两枚。']),
                           ('出板后逐件检查',['冷却后去外沿，去除孔口毛刺。','检查桥接下垂、裂层及锐边。','先试穿软带，再用软绳检查夹持。'])]):
    x=[51,408,774][i];txt(x,582,h,19,teal)
    for j,t in enumerate(rows): txt(x,615+j*31,t,15.5,gray)
foot('本盘只包含六个硬质夹座。臂径、护套、桌夹和插头的实际空间仍需现场核对。若夹座会滑移、挤线或干涉，停止试装。')
c.save()
```

## 三、配置 / 命令

工作分支 work/fr5-amazinghand-20261222，版本 7e155e7，目录 `outputs/2026-12-26-FR5-AmazingHand-六点理线夹`。保留同级双板安装盒文件夹。环境需 CadQuery 2.8、numpy、trimesh、scipy、matplotlib、reportlab、DejaVu Sans、文泉驿正黑、Bambu Studio 02.08.02.61、Blender 5.1 及 Poppler。

```bash
python design.py
bash slice.sh
python review.py
blender -b -t 10 -P render.py -- art
python guide.py
pdftoppm -scale-to 1800 -png -singlefile guide.pdf guide
```

## 四、复现 Checklist

- [ ] 量直筒围长、护套外径、侧盒孔距及插头直段，更新模型。
- [ ] 核对六个实体、两孔穿销、软带孔、首层外沿和无支撑桥接。
- [ ] 核对 117 层、3 小时 38 分 1 秒、66.66 g。改版后重新核对，不能照搬时间与断言。
- [ ] 断电用软绳试排，检查线皮、夹持、软衬、桌夹和三处余量。现场未验证。

## 五、踩坑记录

- 离屏预览缺少 OSMesa，直接读归档 G-code 绘首层，并校验各零件所在范围。
- 侧盒 34.4 mm 加 1 mm 软垫、4 mm 夹条后只余 0.6 mm，实边两颗建议换 M3×45 并复核紧固余量。

## 六、文件清单

- 必须保留脚本、machine.json、process.json、filament.json、相邻侧盒 01-tray.step 和 02-lid.step。
- 渲染另需侧盒 02-lid.stl。检查输出为 cad-check.json、check.json、paths.png、guide.pdf。
- 打印文件只适用于已核对的 A1、0.4 mm、外置 PLA+ 和纹理 PEI 配置。用户选择暂不启动。

## 七、六夹座整机图与静态路径复现（2026-12-26）

仓库同目录，提交 c1441f4。初版简单曲线会穿过腕部和肘部，用六次贝塞尔曲线和两端直段控制走向。重新摆姿需重算轨迹。

### FR5 × AmazingHand 六点沿臂走线效果图

[整机](route-1.png) · [腕部和肩部特写](route-2.png) · [两页 PDF](route.pdf) · [夹座安装与打印](README.md)

按照 2026-12-25 收到的六点走线安装图，在指定的 FR5 V6.0 静态示例姿态装配本项目夹座和侧盒。按右手演示。侧盒周向角、手指姿态、插头外形及出线、台面、夹爪和软带均为示意。颜色用于辨认部件，不表示实际打印颜色或电气极性。

护套从侧盒 A 经腕外侧到 B，沿前臂至 C，越过肘背到 D，顺上臂至 E，从肩外侧悬空过渡到 F。两根线均在 F 之后留尾，图中只画出分线方向。不得按图裁线。试排先断开手和臂的供电，按实际手别、壳体、线材、夹点和现场 SOP 复核。

|段|示例中心线长度 mm|安装图参考 mm|
|---|---:|---:|
|A 至 B|490.06|490|
|B 至 C|120.00|120|
|C 至 D|445.05|445|
|D 至 E|145.00|145|
|E 至 F|425.02|425|

上表小数为绘图曲线的采样结果。此图的 Ø12 mm 护套中心线采样点至臂体网格表面最近距离约 11.2 mm，位于 C 至 D 段。扣除名义半径后示例余量只有约 5 mm，肘背应重点核对。此数值不含实物偏差、弯曲回弹、运动扫掠、装配误差等，不能作为最小安全间距或实机运行依据。没有对全运动范围做仿真。脚本不连接设备。

#### 图源与复现

- 机械臂来自 [FAIR-INNOVATION / frcobot_ros2](https://github.com/FAIR-INNOVATION/frcobot_ros2/tree/f2e4166af6994629ad94f8bc638f832f74b22060/fairino_description)，使用 fairino5_v6 的 URDF 和七个 STL 进行静态摆姿和重新着色。
- 灵巧手来自 [Pollen Robotics SAS 与 AmazingHand 贡献者](https://github.com/pollen-robotics/AmazingHand/tree/3e8241074df3436a3044ced4881e3bb2133aa725)，机械设计按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 署名。组合右手 MJCF、掌壳与背壳，重新着色、装配并渲染。本仓库仅提交成图与脚本。
- 本项目采用同目录夹座、render.py 及相邻两个目录的手腕转接和侧盒模型。以本目录为工作目录，环境需 Python、NumPy、SciPy、trimesh、ReportLab、Blender 5.1、Poppler、文泉驿正黑、DejaVu Sans。
- 将法奥仓库的 fairino_description/urdf/fairino5_v6.urdf 和 fairino_description/meshes/fairino5_v6 下的 STL 直接放到工作素材目录。在该目录中将 AmazingHand 的 Demo/AHSimulation/AHSimulation/AH_Right/mjcf 复制为 rhand 子目录，含 robot.xml 和 assets。再将 cad/stl 下的 Amazing Hand Parts - R-Palm_Shell.stl 和 Amazing Hand Parts - R-Top_Shell.stl 放在与 rhand 同级的工作素材目录内。

```bash
python route_geometry.py ./assets
blender -b -t 15 -P route_render.py -- ./assets
python route_sheet.py ./assets
pdftoppm -scale-to 2300 -png route.pdf route
```

改动图中姿态后应重新确定曲线控制点，测算线长并逐页核对标注。模型坐标用于静态示意，请勿将脚本里的姿态参数发送到控制器。

### route_geometry.py

```python
"""Offline geometry for FR5 V6 / AH. Inputs are the published URDF meshes and hand MJCF.
Run with python route_geometry.py /path/to/assets (fairino5_v6.urdf, *.STL, rhand/).
"""
from pathlib import Path
from scipy.spatial.transform import Rotation
from scipy.special import comb
import numpy as np
import trimesh as tm
import xml.etree.ElementTree as xml
import sys,json

src=Path(sys.argv[1])
def R(axis,a):
    return Rotation.from_euler(axis,a,degrees=True).as_matrix()
v=np.array
def tf(p=(0,0,0),r=np.eye(3)):
    a=np.eye(4)
    a[:3,:3]=r
    a[:3,3]=p
    return a
def coord(m):return m[:3,3]
def vec(t):return np.fromstring(t,sep=' ')
def unit(a):return a/np.linalg.norm(a)
def frame(P,Y,Z):return tf(P,np.stack([np.cross(Y,Z),Y,Z],axis=1))
def pose(e):
    return tf(1000*vec(e.get('pos','0 0 0')),Rotation.from_quat(np.roll(vec(e.get('quat','1 0 0 0')),-1)).as_matrix())
hand=[]
def handgeo(body,m):
    m=m@pose(body)
    for g in body.findall('geom'):
        if g.get('class')=='visual' and g.get('mesh'): hand.append([g.get('mesh'),(m@pose(g)).tolist()])
    for child in body.findall('body'):handgeo(child,m)
handgeo(xml.parse(src/'rhand/robot.xml').find('worldbody/body'),tf())
arm={'base':tf()}
a=tf()
for j,ang,n in zip(xml.parse(src/'fairino5_v6.urdf').findall('joint'),[0,-95,100,85,90,0],
                   ['shoulder','upperarm','forearm','wrist1','wrist2','wrist3']):
    o=j.find('origin')
    a=a@tf(1000*vec(o.get('xyz')),Rotation.from_euler('xyz',vec(o.get('rpy'))).as_matrix())@tf(r=R('z',ang))
    arm[n]=a
tool=tf(coord(a)+99*a[:3,2],R('z',-32)@R('x',180))
print('Tool',coord(tool),'axis',a[:3,2])
seat={}
seat['A']=tool@tf((0,125,53.4),R('z',90))
for k,dist in zip('BCDE',[240,120,270,125]):
    fore=k in 'BC'
    j=arm['forearm' if fore else 'upperarm']
    r=40 if fore else 45
    normal=j[:3,:3]@(R('x',-55 if fore else -21)@v([0,0,1.]))
    center=coord(j@tf((-dist,0,0 if fore else 138)))
    seat[k]=frame(center+(r+1)*normal,j[:3,0],normal)
seat['F']=tf([222,-284,0],R('z',-90))
points={k:coord(m@tf([0,0,19.4 if k in 'AF' else 22])) for k,m in seat.items()}
print({k:p.round(2) for k,p in points.items()})
def cubic(p,q,r,s):
    t=np.linspace(0,1,161)[:,None]
    return (1-t)**3*p+3*t*(1-t)**2*q+3*t**2*(1-t)*r+t**3*s
def length(c):return np.linalg.norm(np.diff(c,axis=0),axis=1).sum()
def join(*arr):return np.vstack([x[:-1] for x in arr]+[arr[-1][-1]])
cables={}
for k,l,nom in zip('ABCDE','BCDEF',[490,120,445,145,425]):
    p,q=points[k],points[l]
    u,w=seat[k][:3,1],seat[l][:3,1]
    if k in 'BD':
        c=np.linspace(p,q,80)
    else:
        control={
            'A':[58.599,67.531,-498.781,-134.109,478.954,-342.174,-237.842,596.722,-408.094,-134.748,632.895],
            'C':[14.229,14.944,28.769,-120.404,671.241,171.476,-96.616,708.411,148.096,-170.095,521.679],
            'E':[53.879,73.11,-3.372,-298.696,111.866,-9.965,-253.238,71.625,82.761,-304.293,2.054]
        }
        x=v(control[k])
        h,i=p+15*u,q-15*w
        ts=np.linspace(0,1,181)
        weights=np.stack([comb(6,j)*ts**j*(1-ts)**(6-j) for j in range(7)],1)
        seg=weights@np.vstack([h,h+x[0]*u,x[2:].reshape(3,3),i-x[1]*w,i])
        c=np.vstack([p,seg,q])
    assert abs(length(c)-nom)<.2
    print(k,l,'mm',round(length(c),2),c.min(0).round(),c.max(0).round())
    cables[k+l]=c
# Separate plug pigtails, exit to the right. Positions are schematic.
for k,y in [('USB',70),('DC',89)]:
    p=v([45.,y,27])
    q=v([31.,125.,72.8])+v([0,.72,2.71])*(1 if k=='USB' else -1)
    t=p+[48,0,0]
    r=47 if k=='USB' else 31
    b=(t+q)*.5
    b[0]=t[0]+r
    h=(q-t)*.28
    h[0]=0
    cables[k]=tm.transform_points(join(v([p,t]),cubic(t,t+[r*.58,0,0],b-h,b),
                   cubic(b,b+h,[t[0]+r*.32,q[1],q[2]],q)),tool)
cables['entry']=v([coord(tool@tf((31,125,72.8))),points['A']])
cables['exit']=v([points['F'],points['F']+[67,0,0]])
for tag,dy in [('pc',23),('supply',-23)]:
    p=cables['exit'][-1]+[0,2.8 if tag=='pc' else -2.8,0]
    cables[tag]=cubic(p,p+[30,0,0],p+[45,dy,-8],p+[89,dy,-12])
# A centerline to mesh surface distance check on this single illustrated pose.
mins={}
for key,m in arm.items():
    geom=tm.load(src/(key+'_link.STL')).apply_scale(1000).apply_transform(m)
    for k,c in cables.items():
        if k not in ('AB','BC','CD','DE','EF'):continue
        lo,hi=geom.bounds
        nearby=c[np.all((c>lo-35)&(c<hi+35),axis=1)]
        if len(nearby):
            d=tm.proximity.closest_point_naive(geom,nearby)[1].min()
            mins[k]=min(d,mins.get(k,1000))
print('Static samples, centerline to nearest arm mesh, mm',mins)
assert min(mins.values())>9
def plain(x):return x.tolist()
(src/'scene.json').write_text(json.dumps(dict(arm=arm,hand=hand,tool=tool,seat=seat,points=points,cables=cables),default=plain))
```

### route_render.py

```python
"""From the clips directory: blender -b -t 12 -P route_render.py -- assets_dir"""
from pathlib import Path
exec(Path('render.py').read_text().split('\nbody()')[0])
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
import os
d=json.loads((out/'scene.json').read_text())
test=os.getenv('DRAFT')
s.cycles.samples=4 if test else 18
s.cycles.max_bounces=5
s.world.color=(.58,.63,.74)
cam.data.clip_end=6000
for obj in list(s.objects):
    if obj.type=='LIGHT': b.data.objects.remove(obj,do_unlink=True)
for pos,power,size in [((-850,-500,1250),14500000,760),((620,-510,710),6200000,680),((30,490,800),13500000,570)]:
    b.ops.object.light_add(type='AREA',location=pos)
    lamp=b.context.object
    lamp.data.energy=power
    lamp.data.size=size
    aim(lamp,(-75,-100,300))

shell=material('Ceramic',(.78,.82,.85),.07)
orange=material('Sleeve',(.98,.115,.006))
cuff=material('Cuff',(.008,.35,.32))
sky=material('Tie',(.035,.59,.88))
dark=material('Carbon',(.023,.036,.056))
alloy=material('Tool face',(.33,.42,.51),.66)
ice=material('Platform',(.53,.63,.72))
table=material('Tabletop',(.79,.855,.903))
blue=material('USB',(.016,.18,.56))
dc=material('DC',(.18,.026,.018))
def T(x,y,z):return Matrix.Translation((x,y,z))
def R(axis,a):return Matrix.Rotation(math.radians(a),4,axis)
def put(o,m):
    o.matrix_world=m
    return o
cache={}
def part(path,m,mat,units=1):
    path=str(path)
    if path in cache:
        o=cache[path].copy()
        s.collection.objects.link(o)
    else:
        b.ops.wm.stl_import(filepath=path)
        o=b.context.object
        finish(o,mat)
        cache[path]=o
    return put(o,Matrix(m)@Matrix.Scale(units,4))
def group(m,fun):
    before=set(s.objects)
    fun()
    b.context.view_layer.update()
    for ob in set(s.objects)-before:ob.matrix_world=m@ob.matrix_world
def wire(points,r,mat):
    shape=b.data.curves.new('Harness','CURVE')
    shape.dimensions='3D'
    shape.bevel_depth=r
    shape.bevel_resolution=5
    shape.use_fill_caps=True
    spline=shape.splines.new('POLY')
    spline.points.add(len(points)-1)
    for pt,xyz in zip(spline.points,points):pt.co=(*xyz,1.)
    o=b.data.objects.new('Harness',shape)
    s.collection.objects.link(o)
    finish(o,mat)
for k,m in d['arm'].items():
    ob=part(out/(k+'_link.STL'),m,alloy if k=='wrist3' else shell,1000)
    b.context.view_layer.objects.active=ob
    b.ops.object.shade_smooth_by_angle(angle=math.radians(32))
tool=Matrix(d['tool'])
def adaptor():
    path='../2026-12-22-FR5-AmazingHand/wrist/'
    box='../2026-12-24-FR5-AmazingHand-双板安装盒/'
    for f in ('01-wrist','02-FR5'):
        part(path+f+'.stl',T(0,0,46)@R('Y',180),dark)
    part(box+'01-tray.stl',T(0,0,18),dark)
    part(box+'02-lid.stl',T(0,0,50),tray)
    for x in (-39.5,39.5):
        for y in (51.2,106.8):
            cyl(x,y,52.4 if y<60 else 57.4,3,3,steel)
            cyl(x,y,55.4 if y<60 else 60.4,1.4,.2,black,6)
    cube(26,79,22,34,40,1.6,band)
    cube(40,70,23,15,11,7,steel,1)
    cube(40,89,23,15,12,10,black,1)
    cube(55,70,23,23,10,8,blue,1)
    cube(55,89,22,23,11,10,dc,1)
    for y in (70,89):cube(69,y,24,7,6,6,black,1)
    cube(0,105.5,52.4,86,10,1,liner)
group(tool,adaptor)
hm=tool@T(0,0,46)@R('Z',-90)
for k,m in d['hand']:
    if k.startswith(('plain','std','ph_pan','parallel','bushing')):continue
    mat=shell if ('shell' in k or 'wrist' in k or 'frame' in k) else dark if 'scs' in k or 'plate' in k else steel
    part(out/'rhand/assets'/(k+'.stl'),hm@Matrix(m),mat,1000)
for k,mat in [('R-Palm_Shell',shell),('R-Top_Shell',shell)]:
    path=out.joinpath('rhand').resolve().parent/('Amazing Hand Parts - '+k+'.stl')
    if path.exists(): part(path,hm@Matrix(next(m for nm,m in d['hand'] if nm=='r_wrist_interface')),mat)

for k,data in d['seat'].items():
    def clip():
        if k in 'AF':
            part(k+'.stl',Matrix.Identity(4),navy)
            h=19.9
        else:
            fore=k in 'BC'
            part('BC.stl' if fore else 'DE.stl',T(0,-14,0)@R('X',-90),navy)
            r=41 if fore else 46
            ribbon(arc(0,-r,r-.5,74,106),28,liner,.96,False)
            ribbon([(-14,4.5),(14,4.5),(15,3.5)]+arc(0,-r,r-.3,42,-222,128)+[(-15,3.5)],20,cuff,1.3)
            h=22.5
        ribbon(arc(0,h,7,180,360),22,liner,.97,False)
        ribbon([(-13.9,h-11.8),(13.9,h-11.8),(14.1,h),(13.3,h+1)]+arc(0,h-.5,6.6,67,113)+[(-13.3,h+1),(-14.1,h)],10,sky)
        if k=='F':
            cube(41,0,17,41,10,6,tray,1)
            cube(58,0,-33,7,10,53,tray,1)
            cube(41,0,-33,40,10,6,tray,1)
            cube(32,0,-27,22,13,4,liner)
            cyl(34,0,5,8,3,liner)
            cyl(34,0,8,2.4,22,steel)
            cyl(34,0,29,5,7,black)
    group(Matrix(data),clip)
for name,pts in d['cables'].items():
    if name in ('USB','pc'): wire(pts,2.5,blue)
    elif name in ('DC','supply'):wire(pts,2.7,dc)
    else:wire(pts,6,orange)
cube(5,-35,-23,890,592,23,table,9)
cube(0,0,-.5,253,231,1,ice,.4)
for dx in (-108,108):
    for dy in (-98,98):cyl(dx,dy,.4,5,2,alloy)
def draw(name,target,direction,scale,w,h):
    pts={}
    cam.location=Vector(target)+Vector(direction)
    cam.data.ortho_scale=scale
    aim(cam,target)
    s.render.resolution_x,s.render.resolution_y=w,h
    b.context.view_layer.update()
    labels=dict(d['points'])
    for k in ('AB','CD','EF','USB','DC','pc','supply'):
        arr=d['cables'][k]
        for f in (0,.25,.5,.75,1):labels[k+str(f)]=arr[int(f*(len(arr)-1))]
    for k,pt in labels.items():
        u=world_to_camera_view(s,cam,Vector(pt))
        pts[k]=[round(u.x*w,1),round((1-u.y)*h,1)]
    (out/(name+'.json')).write_text(json.dumps(pts))
    s.render.resolution_percentage=40 if test else 100
    s.render.filepath=str(out/(name+'.png'))
    b.ops.render.render(write_still=True)
draw('whole',(-32,-110,327),(-126,-1520,414),1090,2300,1900)
draw('close',(-281,-120,478),(-50,-1440,-395),550,1850,1540)
draw('back',(65,-132,326),(1530,-920,700),888,1190,1830)
```

### route_sheet.py

```python
"""Generate annotated sheets from Blender renders and camera projections."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import sys,json
src=Path(sys.argv[1])
pdfmetrics.registerFont(TTFont('cn','/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'))
pdfmetrics.registerFont(TTFont('en','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
W,H=1150,1090
c=canvas.Canvas('route.pdf',pagesize=(W,H))
c.setTitle('FR5 × AmazingHand | 六点走线与三段活动弯')
navy='#11314B'
teal='#00776C'
orange='#BC480D'
muted='#405E72'
pale='#EFF5F8'
white='#FFFFFF'
def box(x,y,w,h,col,r=0):
    c.setFillColor(HexColor(col))
    c.roundRect(x,H-y-h,w,h,r,stroke=0,fill=1)
def tx(x,y,t,size=18,col=navy,bold=False,mid=False):
    c.setFillColor(HexColor(col))
    c.setFont('en' if bold else 'cn',size)
    (c.drawCentredString if mid else c.drawString)(x,H-y,t)
def line(pts,col=muted,w=1.55):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(w)
    c.setLineCap(1)
    p=c.beginPath()
    p.moveTo(pts[0][0],H-pts[0][1])
    for x,y in pts[1:]:p.lineTo(x,H-y)
    c.drawPath(p)
def dot(x,y,r,col):
    c.setFillColor(HexColor(col));c.circle(x,H-y,r,stroke=0,fill=1)
def view(name,x,y,u):
    w,h={'whole':(2300,1900),'close':(1850,1540),'back':(1190,1830)}[name]
    c.drawImage(str(src/(name+'.png')),x,H-y-h*u,w*u,h*u,mask='auto')
    return {k:(x+a*u,y+b*u) for k,(a,b) in json.loads((src/(name+'.json')).read_text()).items()}
def head(title,num):
    box(0,0,W,H,'#F4F8FA')
    box(0,0,W,8,teal)
    tx(36,43,'FR5   /   AMAZINGHAND      •      0'+str(num)+'   /   02',16,teal,True)
    tx(34,88,title,34)
def foot():
    line([(34,1044),(1116,1044)],'#B2C6D3',1)
    tx(35,1072,'模型来源   FAIRINO  ·  Pollen Robotics 与贡献者（AmazingHand，CC BY 4.0）   /   夹座与线束为本项目建模',14,muted)
    tx(956,1072,'静态试配    /    mm',16,teal)
    c.showPage()
def badge(x,y,k):
    dot(x,y,18,navy)
    tx(x,y+7,k,19,white,True,True)
def lead(pt,more,col=muted):
    line([pt]+more,white,4.2)
    line([pt]+more,col,1.6)
    dot(*pt,5,white)
    dot(*pt,3.3,col)
def label(k,x,y,title,desc):
    badge(x,y,k)
    tx(x+28,y+6,title,21)
    tx(x+28,y+32,desc,17,muted)
head('六个理线夹在机械臂上的位置',1)
for x,col,t in [(661,'#EB6515','双线护套'),(821,'#01897D','绕臂宽带'),(982,'#199ECA','束线窄带')]:
    box(x,67,25,10,col,5)
    tx(x+34,80,t,18)
p=view('whole',0,64,.5)
lead(p['A'],[(184,553),(56,553),(56,590)])
label('A',56,590,'侧盒实边','双线入套后固定')
lead(p['B'],[(351,206),(253,206),(253,155)])
label('B',253,155,'前臂靠腕','从肘轴向腕量 240')
lead(p['C'],[(550,155),(596,155)])
label('C',597,155,'前臂靠肘','从肘轴向腕量 120')
lead(p['D'],[(754,432),(839,432)])
label('D',839,432,'上臂靠肘','从肘轴向肩量 155')
lead(p['E'],[(751,598),(839,598)])
label('E',839,598,'上臂靠肩','从肩轴向肘量 125')
lead(p['F'],[(873,713),(902,713)])
label('F',902,713,'桌边固定','距基座中心约 360')
lead(p['AB0.5'],[(147,312),(40,312)],orange)
tx(38,292,'腕外弯  490',21,orange)
lead(p['CD0.5'],[(802,236),(988,236)],orange)
tx(816,219,'肘背外弯  445',21,orange)
lead(p['EF0.25'],[(495,730),(334,730)],orange)
tx(337,714,'肩外弯  425',21,orange)
tx(340,762,'悬空绕过底座',17,muted)
tx(36,1024,'从 A 顺着橙色护套走到 F。只在六个夹点固定，腕、肘、肩各留一个活动弯，多余的线放在 F 之后。',20)
foot()
head('手腕怎么绕，桌边怎么收',2)
tx(753,78,'蓝线为 USB 数据线，棕线为直流电源线。',18,muted)
def crop(x,y,w,h):
    c.saveState()
    p=c.beginPath();p.roundRect(x,H-y-h,w,h,14)
    c.clipPath(p,stroke=0)
    box(x,y,w,h,white)
crop(30,124,661,626)
a=view('close',-98,105,.46)
c.restoreState()
crop(710,124,410,626)
b=view('back',710,124,410/1190)
c.restoreState()
tx(55,165,'手腕下方看侧盒',23,teal)
tx(908,165,'从侧面看肩弯',23,teal)
def pin(view,k,x,y):
    lead(view[k],[(x,y)])
    badge(x,y,k)
pin(a,'A',162,619)
pin(a,'B',473,223)
pin(a,'C',626,214)
lead(a['AB0.25'],[(100,429),(48,429)],orange)
tx(50,406,'腕外侧',18,orange)
lead(a['USB0.5'],[(578,594),(646,594)],'#175397')
tx(563,621,'USB',17,'#175397',True)
lead(a['DC0.25'],[(558,464),(628,464)],'#943A20')
tx(564,452,'直流线',17,'#943A20')
pin(b,'D',1021,356)
pin(b,'E',1021,460)
pin(b,'F',1018,662)
lead(b['EF0.5'],[(752,589)],orange)
tx(729,564,'悬空',16,orange)
for x,y,t,desc in [
(35,799,'01   先给两个插头留直段','插头从侧盒伸出后再缓弯，两线并入开口护套，在 A 夹收住。'),
(35,898,'02   从 A 绕到 B','把线弯留在腕部外侧，绕开 J4 至 J6，避开法兰和转动缝。'),
(718,799,'03   从 C 跨肘到 D','绕肘背走，避开两臂合拢的夹角。'),
(718,898,'04   从 E 下到 F','线弯悬空避开 J1、J2，桌夹只压平翼。')]:
    tx(x,y,t,21,navy);tx(x,y+37,desc,18,muted)
box(30,964,1090,59,navy,10)
tx(48,1001,'先断电用软绳试排。图中长度用于定位，尾线另量。插头方向、弯曲半径及关节转动余量均须在实物上复核。',18,white)
foot()
c.save()
```

## 八、离线运动筛查（2026-12-26）

仓库同目录下 motion，提交 6e625ad。用于复现到其他项目。无设备参数和控制逻辑。

### FR5 × AmazingHand 六点走线运动筛查

[播放 64 秒 MP4](FR5-motion.mp4) · [桌夹对比](compare.png) · [腕弯](wrist.png) · [手部干涉](elbow.png) · [逐样本数据](checks.csv) · [初始装配、模型署名及来源](../route.md)

这组测试用安装图姿态和假定运动范围检查走线。没有实测任务轨迹、线材刚度、允许动态弯曲半径或整机安装偏差。没有连接、控制或授权运行设备。所有角度都是相对装配图的模型偏移，不能据此设置实机限位。现场提供的 FR5 安全 SOP 限空载手动体验，带手配置另需验收。

#### 先看结论

- **先改 F。** 模型桌面取基座中心为原点，向画面右侧为正 X。F 夹口中心从 (222, −284, 19.4) 沿桌边移至 (66, −284, 19.4) mm，朝向不变。J1 偏移 −60° 时，原 E–F 直距 481.6 mm，比 425 mm 长 56.6 mm，固定不滑移时几何上肯定不够。若两端各保持 15 mm 直段，路径下界约 492.8 mm。移动 F 后同姿态直距 371.6 mm，含两端直段的下界约 383.3 mm。图中旧位置的红线只是强制连接，不能把拉长量当作线材实际应变或直接加长数值。改位后松弯会接近桌面，仍需复核。
- **A、B 留作试配，关注绕腕。** 在 J6 偏移 −145° 的样本，A–B 中心线沿腕轴投影的展开方位跨度约 329°。这是整条空间曲线向轴向平面投影的极角范围，含远离腕筒的部分，不能据此认定实际缠了一圈。另一方向极端样本，局部弯曲半径估计约 16 mm。模型未计算扭转积累，不支持连续同向旋转的结论。
- **C、D 先试额外 20 mm 松量。** J3 偏移约 +20.5° 时，名义 445 mm 肘弯的求解线长超出给定约 7.3 mm。改为 465 mm，相同样本约 0.04 mm。这是定权重模型的几何偏差，不能证明必须加长 20 mm。加长也不能消除手与上臂的碰撞。固定手指姿态下，J3 偏移 +20.5° 到 +26° 之间用 0.1° 复查，首次采到手部与上臂网格相交约在 +22.1°。接触集中在靠肩的一端。碰撞姿态及之后的数据仅用于暴露问题。
- **B–C、D–E 可保留为试配起点。** 两段各自随一根连杆整体运动，直距维持 120、145 mm。在本次样本未检出护套被两个不同运动组从两侧夹住。未覆盖夹座内部挤压、摩擦磨损、细小接缝、夹带滑动或线束被带入缝隙的全过程。不能排除夹线。

#### 视频索引

|时间|场景|看点|
|---|---|---|
|00:00|J6 正反转|腕部急弯和投影绕行|
|00:10|J4、J5 偏转|A 的出线方向与腕壳|
|00:17|屈伸肘|C、D 绕行，手部碰上臂|
|00:24|肩部摆动|桌面松量|
|00:30|底座回转|固定 F 时 E–F 直距不足|
|00:38|六轴组合|原装位置 E–F 直距最长约 466 mm|
|00:43|F 沿桌边移 156 mm|复用同一回转，原线长不变|
|00:52|肘弯增加 20 mm|手部碰撞仍存在|
|00:59|并排对照|同一姿态比较两种 F 位置|

[原位置](base.png)与[移动后的 F](shift.png)按模型定位。实际夹装方向、USB 和电源插头、线材规格、护套直径、桌沿和手指姿态应重新核实。先断电用软绳试排并核对夹口直段与余量。不得按视频裁线或尝试重放动作。

#### 计算依据与限制

- 模型为 FAIRINO FR5 V6、Pollen Robotics 与贡献者的 AmazingHand 右手（机械设计 CC BY 4.0）、本项目侧盒、转接和夹座。重用父目录的姿态、局部网格和几何变换，静态手指整组随腕端运动。A 随末端，B/C 随前臂，D/E 随上臂，F 固定。J4 在参考姿态上先退 0.15°，避免 URDF 上限的舍入偏差。
- 每组独立从相同姿态开始，按前帧延续，关节增量最大约 2.8°。六组主场景共 477 个样本，片中加两组对照共 588 个样本，保持关键帧便于阅读。另测移动 F 后的六轴组合与四组弯曲刚度敏感性，合计 1335 条数据，含重复参考姿态。额外对照 reach66 的 E–F 最大直距约 358.9 mm。不是全关节空间遍历。
- A–B、C–D、E–F 用离散弹性线，每端沿夹槽预留 15 mm 导向，约每 10 mm 一节点。代价含轴向长度偏差、离散弯曲、下垂、相邻姿态连续性、近似自碰撞和表面接触。3 mm 网格查询接触，L-BFGS-B 数值求解，最多 640 步，有些帧到达迭代上限。弯曲权重 0.26，另测 0.11 与 0.62。权重未经力学标定。模型允许被迫拉长，能提示路径困难，不能计算真实拉力。刚度变化时腕弯半径估计约 16–17 mm，最小间隙可变为略有穿透，接近零的间隙一律视为潜在接触。
- 用约 2 mm 间距的中心线样本到三角网格距离减 6 mm 护套半径复查。检查跨组刚体网格相交，排除同组和相邻关节的装配界面。双面夹线候选按两不同运动组表面间隙各小于 3 mm 且最近方向点积归一化小于 −0.3 筛选，夹口附近略去本夹自身。此为筛查启发式，非认证阈值。线束端部插头尾线只作示意，不是独立柔性体。未做连续碰撞、材料摩擦、惯性、可动手指或实际负载仿真。
- 数据表中偏差等于求解折线长度减标称长度，负数可来自数值离散。直距缺口只计直线都无法连接的部分。视频用样条平滑显示，读数来自离散节点。红色用于突出明显长度偏差、导向长度不足或刚体相交，其他颜色也不表示获得实机运行许可。

#### 离线复现

先按[父目录说明](../route.md)准备外部几何资产。需要 Python 3.12、NumPy、SciPy、trimesh、numba、libigl、python-fcl、Pillow、ModernGL、glcontext、fast-simplification、Blender 5.1、FFmpeg、EGL 和 Noto Sans CJK。目录 ASSETS 和 JOB 使用绝对路径，JOB 使用空的工作目录。以下从 motion 目录运行。

```bash
export ASSETS=/path/to/assets
export JOB="$(mktemp -d)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
(cd .. && python route_geometry.py "$ASSETS" && blender -b -t 8 -P motion/export.py -- "$ASSETS")
python field.py
python solve.py wrist tilt elbow lift base shift reach
python variants.py
python audit.py
python audit.py elbow20 reach66 wristsoft wriststiff basesoft basestiff shiftsoft shiftstiff elbowsoft elbowstiff
python details.py
python results.py
python film.py proof
python film.py
ffmpeg -v error -i FR5-motion.mp4 -f null -
```

主场景与所有对照只写文件。改变姿态、尺寸、夹位或线长后需要重新检查碰撞、标注、对照数值和镜头。此目录不含控制器连接和运动下发代码。

### audit.py

```python
"""Sampled mesh and slack checks. No motion commands."""
from common import *
from field import tree,mesh
from solve import tests
from scipy.spatial.distance import cdist
import fcl,sys,itertools
def check(cases):
    rigid=names+list('ABCDEF')+['desk','tail']
    shapes={k:mesh(k) for k in rigid}
    models={}
    for k,v in shapes.items():
        model=fcl.BVHModel();model.beginModel(len(v)//3,len(v))
        model.addSubModel(v,np.arange(len(v),dtype=np.int32).reshape(-1,3));model.endModel()
        models[k]=fcl.CollisionObject(model)
    for case in cases:
        d=np.load(P/(case+'.npz'))
        qs=d['q']
        mm=np.array([move(q) for q in qs])
        mt={k:mm[:,owner[k]].copy() for k in rigid}
        for k in ('F','tail'): mt[k][:,:3,3]+=d['points'][-1]-ps[-1]
        rigid_bad=[]
        for i,m in enumerate(mm):
            for k,obj in models.items():
                t=mt[k][i]
                obj.setTransform(fcl.Transform(t[:3,:3],t[:3,3]))
            bs=[]
            for a,b in itertools.combinations(rigid,2):
                if owner[a]==owner[b]:continue
                if a in keys and b in keys and abs(owner[a]-owner[b])==1:continue
                if (a,b)==('shoulder','desk'):continue
                if fcl.collide(models[a],models[b],fcl.CollisionRequest(),fcl.CollisionResult()):bs.append(a+'_'+b)
            rigid_bad.append(','.join(bs))
        print(case,'rigid',[(z,rigid_bad.count(z)) for z in set(rigid_bad)],flush=True)
        curves=[]
        for i in range(len(qs)):
            c=[d[p][i] for p in pairs]
            curves.append([resample(c[0],251),resample(c[1],241),resample(c[2],261),
                           np.linspace(c[0][-1],c[1][0],61),np.linspace(c[1][-1],c[2][0],74)])
        pts=np.array([np.vstack(c) for c in curves])
        # Grouped minimum: arm only, tool, tabletop, non-owning clamps.
        allg=np.full((*pts.shape[:2],len(rigid)),500.,dtype='f')
        normals=np.zeros((*pts.shape[:2],len(rigid),3),dtype='f')
        for j,k in enumerate(rigid):
            t=mt[k]
            local=(pts-t[:,None,:3,3])@t[:,:3,:3]
            v=shapes[k]
            mask=np.all((local>=v.min(0)-65)&(local<=v.max(0)+65),axis=2)
            if k in 'ABCDEF' or k=='tail':
                for n,pair in enumerate(pairs+['BC','DE']):
                    if k in pair or (k=='tail' and pair=='EF'):
                        lo=sum(len(x) for x in curves[0][:n]);hi=lo+len(curves[0][n])
                        if k==pair[0]:mask[:,lo:lo+16]=False
                        else:mask[:,hi-16:hi]=False
            if not mask.any():continue
            if k not in cache:cache[k]=tree(v)
            tr,vs,f=cache[k]
            d2,_,near=tr.squared_distance(vs,f,local[mask])
            allg[:,:,j][mask]=np.sqrt(d2)-6
            normals[:,:,j][mask]=np.einsum('nij,nj->ni',t[np.where(mask)[0],:3,:3],near-local[mask])
        result=[]
        for i,m in enumerate(mm):
            anchors_i,u=anchors(m,d['points'])
            ch=np.linalg.norm(np.diff(anchors_i,axis=0)[::2],axis=1)
            free=bound(anchors_i,u)
            out=[]
            for n,pair in enumerate(pairs+['BC','DE']):
                l=sum(len(x) for x in curves[i][:n]);r=l+len(curves[i][n])
                a=allg[i,l:r]
                line=pts[i,l:r]
                j,k=np.unravel_index(a.argmin(),a.shape)
                armgap=a[:,:7].min()
                pinch=[]
                for x,y in itertools.combinations(range(len(rigid)),2):
                    if owner[rigid[x]]==owner[rigid[y]]:continue
                    idx=np.where((a[:,x]<3)&(a[:,y]<3))[0]
                    if len(idx):
                        s=normals[i,l:r,x][idx];t=normals[i,l:r,y][idx]
                        if np.any((s*t).sum(1)<-.3*np.linalg.norm(s,axis=1)*np.linalg.norm(t,axis=1)):
                            pinch.append(rigid[x]+'+'+rigid[y])
                z=d[pair][i] if n<3 else line
                seg=np.diff(z,axis=0);seglen=np.linalg.norm(seg,axis=1)
                angle=np.linalg.norm(np.diff(seg/seglen[:,None],axis=0),axis=1)
                radius=np.min((seglen[:-1]+seglen[1:])/np.maximum(2*angle,1e-9))
                selfg=np.triu_indices(len(line),k=19)
                selfmin=np.min(np.linalg.norm(line[selfg[0]]-line[selfg[1]],axis=1))-12
                sweep=0
                if n in [0,2]:
                    axisframe=m[6]@arm['wrist3'] if n==0 else np.eye(4)
                    xy=xyz(line,np.linalg.inv(axisframe))[:,:2]
                    sweep=np.ptp(np.unwrap(np.arctan2(xy[:,1],xy[:,0])))*180/np.pi
                L=list(d.get('route',lengths))+[120.,145.]
                L=L[n]
                out.append(dict(gap=float(a[j,k]),arm=float(armgap),hit=rigid[k],at=line[j].tolist(),
                         chord=float(ch[n]) if n<3 else L,lower=float(free[n]) if n<3 else L,
                         extra=float(seglen.sum()-L),radius=float(min(999,radius)),pinch=pinch,
                         sweep=float(sweep),selfgap=float(selfmin)))
            cc=curves[i]
            cross=min(cdist(cc[j],cc[k]).min() for j,k in [(0,1),(0,2),(1,2),(0,4),(2,3),(3,4)])-12
            result.append(dict(segments=out,rigid=rigid_bad[i],cross=cross))
        (P/(case+'.json')).write_text(json.dumps(result))
        for j in range(3):
            a=[r['segments'][j] for r in result]
            low=min(a,key=lambda z:z['gap'])
            print(pairs[j],low['hit'],*['%s %.1f'%(key,fun(t[key] for t in a)) for fun,key in [(min,'gap'),(min,'radius'),(max,'sweep'),(max,'extra'),(max,'chord'),(min,'selfgap')]],'pinch',set(u for t in a for u in t['pinch']),flush=True)
cache={}
if __name__=='__main__':check(sys.argv[1:] or list(tests))
```

### common.py

```python
"""Reference pose in mm. Offline relative rotations only. No device interface."""
from pathlib import Path
import json, os
import numpy as np
from scipy.spatial.transform import Rotation
P=Path(os.environ['JOB'])
S=json.loads((Path(os.environ['ASSETS'])/'scene.json').read_text())
arm={k:np.array(m) for k,m in S['arm'].items()}
keys=list(arm)
names=keys+['tool']
owner=dict(A=6,B=3,C=3,D=2,E=2,F=0,tool=6,desk=0,tail=0)
owner.update({name:i for i,name in enumerate(keys)})
ps=np.array([S['points'][k] for k in 'ABCDEF'])
us=np.array([S['seat'][k] for k in 'ABCDEF'])[:,:3,1]
fixed=[6,3,3,2,2,0]
pairs=['AB','CD','EF']
lengths=np.array([490.,445.,425.])
def move(q):
    m=np.eye(4)
    a=[m]
    for j,angle in zip(keys[1:],q):
        c=arm[j][:3,3]
        r=Rotation.from_rotvec(np.deg2rad(angle)*arm[j][:3,2]).as_matrix()
        b=np.eye(4);b[:3,:3]=r;b[:3,3]=c-r@c
        m=m@b
        a.append(m)
    return np.array(a+[m])
def xyz(x,m):
    return x@m[:3,:3].T+m[:3,3]
def anchors(m,points=ps):
    rot=m[fixed,:3,:3]
    return np.einsum('nij,nj->ni',rot,points)+m[fixed,:3,3],np.einsum('nij,nj->ni',rot,us)
def bound(p,u):
    return np.linalg.norm(np.diff(p,axis=0)[::2]-15*(u[::2]+u[1::2]),axis=1)+30
def resample(x,n):
    t=np.r_[0,np.linalg.norm(np.diff(x,axis=0),axis=1).cumsum()]
    return np.column_stack([np.interp(np.linspace(0,t[-1],n),t,y) for y in x.T])
```

### details.py

```python
from common import *
from field import tree,mesh
import fcl
def body(v):
    model=fcl.BVHModel();model.beginModel(len(v)//3,len(v))
    model.addSubModel(v,np.arange(len(v),dtype=np.int32).reshape(-1,3));model.endModel()
    return fcl.CollisionObject(model)
def detail():
    upper=body(mesh('upperarm'))
    with np.load(P/'rig.npz') as rig:
        target={k:body(rig[k]) for k in rig if k.startswith('tool_')}
    def test(deg):
        m=move([0,0,deg,-.15,0,0])[6]
        hits=[]
        for k,obj in target.items():
            obj.setTransform(fcl.Transform(m[:3,:3],m[:3,3]))
            req=fcl.CollisionRequest(num_max_contacts=8,enable_contact=True)
            res=fcl.CollisionResult()
            if fcl.collide(upper,obj,req,res):hits.append((k,np.mean([c.pos for c in res.contacts],axis=0).round(3).tolist()))
        return hits
    for deg in np.arange(20.5,26.01,.1):
        hit=test(deg)
        if hit:print('First sampled interference',deg,hit);break
    data=np.load(P/'elbow.npz')
    pos={i:test(q[2]) for i,q in enumerate(data['q']) if q[2]>20}
    print(pos)
    (P/'impact.json').write_text(json.dumps(pos))
    from scipy.optimize import brentq
    for pts in [ps,np.load(P/'shift.npz')['points']]:
        def gap(j):
            x,u=anchors(move([j,0,0,-.15,0,0]),pts)
            return np.linalg.norm(x[4]-x[5])-425
        print('chord zero crossings',brentq(gap,-135,0),brentq(gap,0,135))
if __name__=='__main__':detail()
```

### export.py

```python
"""Run from parent: blender -b -P motion/export.py -- ASSETS . Reuse exact rendering meshes."""
import os
from pathlib import Path
import numpy as np
source=Path('route_render.py').read_text().split('def draw(')[0]
source=source.replace("for k,m in d['arm'].items():","groups={}\nfor k,m in d['arm'].items():").replace('    b.context.view_layer.objects.active=ob','    groups[ob]=k\n    b.context.view_layer.objects.active=ob')
source=source.replace("for k,data in d['seat'].items():",'''for obj in s.objects:
    if obj.type=='MESH': groups.setdefault(obj,'tool')
for k,data in d['seat'].items():
    beforeclip=set(s.objects)''').replace('    group(Matrix(data),clip)','    group(Matrix(data),clip)\n    for ob in set(s.objects)-beforeclip: groups[ob]=k')
source=source.replace("    if name in ('USB','pc'):","    if len(name)==2 and name.isupper():continue\n    if name in ('USB','pc'):").replace('    else:wire(pts,6,orange)','    else:wire(pts,6,orange)\n    for ob in s.objects:\n        if ob.type=="CURVE":groups.setdefault(ob,"tool" if name in ("USB","DC","entry") else "tail")')
exec(source)
b.context.view_layer.update()
dep=b.context.evaluated_depsgraph_get()
geo={}
for obj in s.objects:
    if obj.type not in ('MESH','CURVE'):continue
    ob=obj.evaluated_get(dep)
    m=ob.to_mesh()
    m.calc_loop_triangles()
    tri=np.empty(len(m.loop_triangles)*3,dtype=np.int32)
    m.loop_triangles.foreach_get('vertices',tri)
    x=np.empty(len(m.vertices)*3,dtype='f')
    m.vertices.foreach_get('co',x)
    mat=np.array(ob.matrix_world)
    pts=x.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    col=obj.data.materials[0].name
    geo.setdefault(groups.get(obj,'desk')+'_'+col,[]).append(pts[tri].astype('f'))
    ob.to_mesh_clear()
np.savez(Path(os.environ['JOB'])/'rig.npz',**{k:np.vstack(a) for k,a in geo.items()})
print(list(geo))
```

### field.py

```python
from common import *
import igl
from scipy.ndimage import binary_fill_holes
from concurrent.futures import ProcessPoolExecutor
def tree(v):
    v=np.ascontiguousarray(v,dtype=float)
    f=np.arange(len(v),dtype=np.int64).reshape(-1,3)
    tr=igl.AABB();tr.init(v,f)
    return tr,v,f
def mesh(k):
    with np.load(P/'rig.npz') as obj:
        return np.vstack([obj[z] for z in obj if z.split('_')[0]==k and z!='tool_Sleeve'])
def sdf(k):
    tr,v,f=tree(mesh(k))
    st=3.0
    origin=np.floor(v.min(0))-18
    dim=np.ceil((v.max(0)+18-origin)/st).astype(int)
    x=np.indices(dim).reshape(3,-1).T*st+origin
    dist=np.sqrt(tr.squared_distance(v,f,x)[0]).reshape(dim)
    solid=binary_fill_holes(dist<2.7)
    dist[solid & (dist>=2.7)]*=-1
    print(k,len(v)//3,dim,flush=True)
    return dist.astype('f'),np.r_[origin,dim]
if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool:
        values=list(pool.map(sdf,names))
    shape=np.max([a.shape for a,t in values],axis=0)
    z=np.zeros((len(names),*shape),dtype='f')
    for i,(a,t) in enumerate(values):
        z[i,:a.shape[0],:a.shape[1],:a.shape[2]]=a
    np.save(P/'dist.npy',z)
    np.save(P/'meta.npy',np.array([t for a,t in values]))
```

### film.py

```python
"""Annotated silent motion study. Video frames repeat measured samples, never sent to hardware."""
from viewport import *
from PIL import ImageDraw,ImageFont
from functools import lru_cache
import subprocess,sys
W,H=1600,900
navy='#102c45';deep='#09233a';text='#16354a';muted='#506b80';mint='#54dec2';green='#007768'
red='#c92e37';orange='#bd5108';white='#ffffff';panel='#e1ebf1'
parts=['wrist','tilt','elbow','lift','base','reach','shift','elbow20']
titles=['手腕旋转','手腕俯仰与偏转','屈肘与伸肘','肩部摆动','底座回转','六轴联动','对照一   移动桌夹','对照二   增加肘弯余量']
order=[0,0,1,2,2,2,2,1]
rate=24
@lru_cache(None)
def font(n,b):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',n,index=2)
def txt(x,y,t,n=24,c=text,b=False,anc='lm'):
    dr.text((int(x),int(y)),str(t),font=font(n,b),fill=c,anchor=anc)
def box(x,y,w,h,c,r=0):
    dr.rounded_rectangle((x,y,x+w,y+h),r,fill=c)
def line(ps,col,width=2):dr.line(ps,fill=col,width=width,joint='curve')
def ring(x,y,r,col,fill=None,w=3):
    dr.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=col,width=w)
def lab(pt,name,dx,dy,hot=False):
    x,y=pt
    c=red if hot else navy
    p=(x+dx,y+dy)
    line([pt,p],white,5);line([pt,p],c,2)
    ring(x,y,4,white,c,1)
    ring(*p,17,white,c,2);txt(*p,name,20,white,True,'mm')
g=GL()
@lru_cache(None)
def info(k):
    return dict(np.load(P/(k+'.npz'))),json.load(open(P/(k+'.json')))
impact=json.load(open(P/'impact.json'))
def update(k,i,j,redflag):
    arr,metrics=info(k)
    q=arr['q'][i];m=move(q)
    c=[arr[name][i] for name in pairs]
    c.extend([np.array([c[0][-1],c[1][0]]),np.array([c[1][-1],c[2][0]])])
    g.update(m,c,arr['points'][5,0]-222,j,redflag)
    return m,c,anchors(m,arr['points'])[0]
def smallcam(k,j,m,curves,hit):
    if hit:return ([-65,-92,161],[-1,-.45,.32],320)
    if k=='wrist':return ([-259,-113,479],[0,0.025,-1],604)
    if k=='tilt':return (np.mean(curves[j],axis=0),[-1,-.6,.4],745)
    if j==1:return ([18,-120,538],[.9,-1.4,.84],545)
    return ((curves[2][0]+curves[2][-1])*.5,[-.43,-.9,1.68],820)
def axis(k,q):
    return {'wrist':f'J6  {q[5]:+.0f}°','tilt':f'J4  {q[3]:+.0f}°     J5  {q[4]:+.0f}°','elbow':f'J3  {q[2]:+.1f}°','elbow20':f'J3  {q[2]:+.1f}°',
            'base':f'J1  {q[0]:+.0f}°','lift':f'J2  {q[1]:+.0f}°','shift':f'J1  {q[0]:+.0f}°','reach':f'J1  {q[0]:+.0f}°     J2  {q[1]:+.0f}°     J3  {q[2]:+.0f}°'}[k]
def caption(k,i,a,q,hit):
    sid='近距离接触风险'
    if hit:return ('手部与上臂模型相交','此处是手部碰撞，不能判为夹线。','增加肘弯长度也无法消除这处干涉。',red)
    if k=='wrist':
        if q[5]<-60:return ('绕腕趋势明显','右图沿腕轴观察，橙线为护套投影。','投影角度不是线材扭转角，也不代表已打结。',orange)
        if q[5]>80:return ('留意手端急弯','A 夹跟随手部旋转，B 夹留在前臂。','弯曲半径需对照实际线材的动态规格。',orange)
        return ('观察 A 夹的出线方向','手端和前臂相对转动，余量在腕外侧移动。','右图为沿腕轴观察的投影，包含背面线段。',green)
    if k=='tilt':return ('护套贴近腕壳','A、B 之间需要独立活动弯。','不要把这段线束固定到转动接缝上。',orange)
    if k=='elbow20':return ('C–D 增至 465 mm','增加 20 mm 后，模型的拉长量减小。','仍需检查松弛时的回弯与壳体干涉。',green)
    if k=='elbow':
        if a['extra']>1:return ('肘背绕行受限','两夹在靠近，护套却需要绕过肘盖。','红线表示模型被迫拉长，不能推算拉力。',orange)
        return ('关注肘背外弯','观察 C 和 D 之间的弯曲，不走肘内夹角。','模型未检测到两面同时挤压。',green)
    if k=='lift':return ('留意底座外侧','肩部摆动会改变 E 到 F 的距离。','线弯过松可能扫到桌面，过紧可能拉动夹座。',orange)
    if k=='shift':return ('F 沿桌边向中间移 156 mm','F 标出新位置，灰色虚线指向原位置。','本组回转没有直距缺口，仍需复核桌面余量。',green)
    if a['chord']>425:return ('直线都不够长','红色线段是强制连线，实物可能拉扯或滑移。','模型未计算线材破坏、夹座滑脱或实际拉力。',red)
    if a['lower']>425:return ('出线方向已受限','两端各留 15 mm 直段后，剩余线长不足。','继续回转会使两夹之间的距离进一步增大。',orange)
    return ('比较移动端 E 和固定端 F','直距小于线长，只是必要条件。','还需为夹口直段、绕障和回弯留出长度。',green)

def render(k,i):
    global im,dr
    number=parts.index(k);j=order[number]
    d,results=info(k);n=len(results);q=d['q'][i];a=results[i]['segments'][j]
    hit=bool(results[i]['rigid'])
    danger=hit or a['extra']>2 or a['lower']>lengths[j]+.1
    m,c,p=update(k,i,j,danger)
    im=Image.new('RGB',(W,H),navy);dr=ImageDraw.Draw(im)
    tx=-37 if k not in ('tilt','reach','base','shift') else -55
    view=[-.115,-1,.33]
    if k in ('base','shift','reach'):
        view=Rotation.from_euler('z',q[0]*.68,degrees=True).apply(view)
    main,projection=g.draw((933,718),([tx if k!="reach" else -105,-89,320 if k!="reach" else 347],view,1330 if k=="reach" else 1215 if k in ('tilt','reach','base','shift') else 1155))
    im.paste(main,(16,98))
    def world(x):return np.array(projection(x))+[16,98]
    offsets=[(-61,36),(-33,-55),(38,-53),(58,-22),(60,19),(54,-42)]
    for ix,(name,pt) in enumerate(zip('ABCDEF',p)):
        if (k!="wrist" or i>0) and name not in pairs[j]:continue
        x,y=world(pt)
        dx,dy=offsets[ix]
        lab((x,y),name,dx if x>110 else 50,dy if y>168 else 48,danger and name in pairs[j])
    if hit:
        pt=impact[str(i)][-1][1]
        ring(*world(pt),27,red,None,4)
    if k=='shift':
        origin=world(ps[5]);dest=world(p[5])
        for s in range(0,10,2):line([tuple(origin+(dest-origin)*s/10),tuple(origin+(dest-origin)*(s+1)/10)],muted,3)
        ring(*origin,9,muted,white,2)
        txt(origin[0],origin[1]+23,'原 F',17,muted,True,'mm')
    box(37,114,405 if k=='reach' else 335,44,white,10)
    txt(53,135,'相对角度    '+axis(k,q),21,navy,True)
    if k=='reach':
        txt(45,183,f'J4  {q[3]:+.0f}°     J5  {q[4]:+.0f}°     J6  {q[5]:+.0f}°',18,muted)
    small,proj=g.draw((612,352),smallcam(k,j,m,c,hit),True)
    im.paste(small,(970,98))
    def close(pt):return np.array(proj(pt))+[970,98]
    if k=='wrist':
        path=[tuple(close(x)) for x in c[0]]
        line(path,white,10);line(path,'#f47817',7)
        ring(*close(xyz(np.array(S['tool'])[:3,3],m[6])),8,navy,white,3)
        for t,dx in ((0,-25),(-1,25)):lab(path[t],'A' if t==0 else 'B',dx,25)
    if hit:ring(*close(pt),44,red,None,5)
    tag='手部碰撞' if hit else ['沿腕轴投影' if k=='wrist' else '腕部侧视','肘背外侧','肩部俯视'][j]
    box(983,110,152,35,navy,7);txt(1059,127,tag,19,white,True,'mm')
    box(970,450,612,366,white)
    if j==2:
        slack=425-a['chord']
        labels=['E–F 直距','425 mm 减直距']
        vals=[f"{a['chord']:.1f} mm",f"{slack:+.1f} mm"]
    elif j==1:
        labels=['C–D 给定长度','模型拉长量']
        vals=[('465' if k=='elbow20' else '445')+' mm',f"{max(0,a['extra']):.1f} mm"]
    else:
        labels=['投影方位跨度' if k=='wrist' else 'A–B 直距','局部最小弯曲半径']
        vals=[f"{a['sweep']:.0f}°" if k=='wrist' else f"{a['chord']:.0f} mm",f"约 {a['radius']:.0f} mm"]
    for col in range(2):
        xx=1000+282*col
        txt(xx,490,labels[col],22,muted)
        txt(xx,541,vals[col],36,red if danger and col else navy,True)
    line([(1000,585),(1545,585)],panel,2)
    title,t1,t2,color=caption(k,i,a,q,hit)
    box(1001,617,7,34,color,3)
    txt(1024,633,title,30,color,True)
    txt(1000,701,t1,22,navy)
    txt(1000,743,t2,22,navy)
    txt(1000,788,'Ø12 mm 护套   /   夹点固定   /   不计扭转与摩擦',18,muted)
    txt(35,46,'FR5   ×   AmazingHand',29,mint,True)
    txt(454,46,'%02d   /   %s'%(number+1,titles[number]),34,white,True)
    txt(1554,46,'离线走线仿真     '+['A – B   腕弯','C – D   肘弯','E – F   肩弯'][j],24,white,True,'rm')
    txt(32,855,'关节角相对安装图姿态   ·   各组独立起算   ·   红色表示干涉或长度风险',21,white)
    txt(1560,855,'几何与准静态筛查    /    未连接实机',21,mint,True,'rm')
    for ix in range(8):
        xx=16+196*ix
        box(xx,884,189,6,'#33526a',2)
        if ix<=number:box(xx,884,189*(1 if ix<number else (i+1)/n),6,mint,2)
    return im
def endcard():
    global im,dr
    im=Image.new('RGB',(W,H),navy);dr=ImageDraw.Draw(im)
    txt(44,54,'底座转到相同角度，比较两个桌夹位置',38,white,True)
    txt(1554,54,'J1  −60°    /    E–F  425 mm',26,mint,True,'rm')
    for x,k in [(39,'base'),(814,'shift')]:
        m,c,p=update(k,65,2,k=='base')
        pic,coord=g.draw((746,434),([45,-126,145],[-.52,-1.05,.97],765),True)
        im.paste(pic,(x,121))
        for idx,key in [(4,'E'),(5,'F')]:
            px,py=coord(p[idx]);lab((px+x,py+121),key,-39 if idx==4 else 37,23 if idx==4 else -36)
        box(x,555,746,135,white)
        dist=info(k)[1][-1]['segments'][2]['chord']
        txt(x+29,594,('原位置' if k=='base' else 'F 左移 156 mm')+f'   /   直距 {dist:.1f} mm',27,text,True)
        txt(x+29,648,f'即使拉直也至少缺 {dist-425:.1f} mm' if k=='base' else '直距缩短，仍要检查弯曲和擦碰',29,red if k=='base' else green,True)
    txt(43,748,'先断电用软绳试排，复核腕部急弯、手与上臂间距及桌边松线。',32,white,True)
    txt(45,810,'未检出双面夹线不能排除夹线。角度、变形和碰撞只适用于本模型，不能用作实机限位或运动指令。',23,mint)
    txt(45,861,'FR5 V6  ·  FAIRINO     /     AmazingHand  ·  Pollen Robotics 与贡献者  ·  CC BY 4.0     /     本项目重新装配、着色及仿真',18,white)
    return im
def sequence():
    for k in parts:
        q=info(k)[0]['q'];n=len(q)
        for i in range(n):
            repeat=dict(wrist=1,tilt=1,elbow=2,lift=2,base=2,reach=1,shift=2,elbow20=2)[k]
            if i==0:repeat+=35 if k=='wrist' else 10
            if i==n-1:repeat+=38 if k in ('wrist','elbow','base','shift','elbow20') else 18
            if 0<i<n-1 and np.any((q[i]-q[i-1])*(q[i]-q[i+1])>1e-5):repeat+=19
            if k in ('elbow','elbow20') and i==42:repeat+=22
            yield k,i,repeat
if __name__=='__main__':
    if 'proof' in sys.argv:
        endcard().resize((800,450)).save(P/'proof.png')
        for k,i in [('wrist',0),('wrist',156),('tilt',44),('elbow',44),('lift',22),('base',65),('reach',28),('shift',65),('elbow20',42)]:
            render(k,i).resize((800,450)).save(P/(k+str(i)+'.png'))
    else:
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1600x900','-r',str(rate),'-i','-','-c:v','libx264','-threads','7','-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','FR5-motion.mp4'],stdin=subprocess.PIPE)
        count=0
        for k,i,repeat in sequence():
            if i==0:print(k,count/rate,flush=True)
            image=render(k,i)
            if (k,i) in [('base',65),('elbow',43),('wrist',156),('shift',65)]:image.save(k+'.png')
            data=image.tobytes()
            for _ in range(repeat):enc.stdin.write(data)
            count+=repeat
        last=endcard();last.save('compare.png');data=last.tobytes()
        for _ in range(120):enc.stdin.write(data)
        count+=120
        enc.stdin.close()
        assert enc.wait()==0
        print('frames',count,'seconds',count/rate)
```

### results.py

```python
"""Write non-command diagnostic data, one row per pose sample, lengths in mm."""
from common import *
import csv
cases=['wrist','tilt','elbow','lift','base','reach','shift','elbow20','reach66']
for k in ('wrist','elbow','base','shift'):cases.extend((k+'soft',k+'stiff'))
def report():
    with open('checks.csv','w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['组别','样本序号','腕弯投影跨度_deg','腕弯半径估计','腕弯几何偏差','肘弯给定','肘弯几何偏差',
                      '肩弯夹心直距','肩弯含两端直段下界','肩弯直距缺口','最小采样间隙','双面夹线候选','刚体相交'])
        for k in cases:
            a=json.load(open(P/(k+'.json')))
            d=np.load(P/(k+'.npz'))
            assert len(a)==len(d['q'])
            for i,row in enumerate(a):
                q=d['q'][i]
                p,u=anchors(move(q),d['points'])
                seg=row['segments']
                for j,pair in enumerate(pairs):
                    y=d[pair][i]
                    assert np.allclose(y[[0,-1]],p[2*j:2*j+2])
                    assert abs(np.linalg.norm(y[0]-y[-1])-seg[j]['chord'])<1e-5
                r,s,t=seg[:3]
                vals=[r['sweep'],r['radius'],r['extra'],465 if k=='elbow20' else 445,s['extra'],
                      t['chord'],t['lower'],max(t['chord']-425,0),min(x['gap'] for x in seg)]
                assert np.isfinite(vals).all()
                out.writerow([k,i,*[round(v,3) for v in vals],'/'.join(z for x in seg for z in x['pinch']) or '无',row['rigid'] or '无'])
if __name__=='__main__':report()
```

### solve.py

```python
"""Incremental discrete elastic line with end guides. Units are mm, weights are illustrative."""
from common import *
from scipy.optimize import minimize
from numba import njit
from time import monotonic
grid=np.load(P/'dist.npy',mmap_mode='r')
meta=np.load(P/'meta.npy')

@njit(cache=True)
def grad(x,ends,h,prev,mat,field,info,bend):
    n=len(prev)
    z=np.empty_like(prev)
    z[0],z[1],z[-2],z[-1]=ends[0],ends[1],ends[2],ends[3]
    z[2:n-2]=x.reshape(n-4,3)
    g=np.zeros_like(z)
    e=0.
    # axial penalty on unconstrained spans, curvature and quasi-static continuation
    for i in range(1,n-2):
        a,b,c=z[i+1,0]-z[i,0],z[i+1,1]-z[i,1],z[i+1,2]-z[i,2]
        l=np.sqrt(a*a+b*b+c*c+1e-12)
        e+=.5*24*(l-h)**2
        for j in range(3):
            t=24*(l-h)/l*(z[i+1,j]-z[i,j])
            g[i+1,j]+=t;g[i,j]-=t
    for i in range(1,n-1):
        for j in range(3):
            u=z[i-1,j]-2*z[i,j]+z[i+1,j]
            if i==1:u+=(z[0,j]-z[1,j])*(h/15.-1.)
            if i==n-2:u+=(z[n-1,j]-z[n-2,j])*(h/15.-1.)
            e+=.5*bend*u*u
            g[i-1,j]+=bend*u;g[i,j]-=2*bend*u;g[i+1,j]+=bend*u
            dif=z[i,j]-prev[i,j]
            e+=.5*.0015*dif*dif
            g[i,j]+=.0015*dif
        e+=.004*z[i,2];g[i,2]+=.004
    # contact, include midpoints
    for s in range(2,2*n-3):
        i=s//2
        t=(s%2)*.5
        a=z[i,0]*(1-t)+z[i+1,0]*t
        b=z[i,1]*(1-t)+z[i+1,1]*t
        c=z[i,2]*(1-t)+z[i+1,2]*t
        if c<6.5 and -440<a<450 and -331<b<261:
            e+=4*(c-6.5)**2
            g[i,2]+=8*(c-6.5)*(1-t);g[i+1,2]+=8*(c-6.5)*t
        for k in range(8):
            u=(mat[k,0,0]*a+mat[k,0,1]*b+mat[k,0,2]*c+mat[k,0,3]-info[k,0])/3
            if u<0 or u>=info[k,3]-1:continue
            v=(mat[k,1,0]*a+mat[k,1,1]*b+mat[k,1,2]*c+mat[k,1,3]-info[k,1])/3
            if v<0 or v>=info[k,4]-1:continue
            w=(mat[k,2,0]*a+mat[k,2,1]*b+mat[k,2,2]*c+mat[k,2,3]-info[k,2])/3
            if w<0 or w>=info[k,5]-1:continue
            ix,iy,iz=int(u),int(v),int(w)
            if field[k,ix,iy,iz]>13:continue
            u-=ix;v-=iy;w-=iz
            val=dx=dy=dz=0.
            for r in range(8):
                l1,l2,l3=r>>2,(r>>1)&1,r&1
                f=field[k,ix+l1,iy+l2,iz+l3]
                q1=u if l1 else 1-u
                q2=v if l2 else 1-v
                q3=w if l3 else 1-w
                val+=f*q1*q2*q3
                dx+=f*(2*l1-1)*q2*q3
                dy+=f*(2*l2-1)*q1*q3
                dz+=f*(2*l3-1)*q1*q2
            if val<6.8:
                e+=4*(val-6.8)**2
                for j in range(3):
                    force=8*(val-6.8)*(dx*mat[k,0,j]+dy*mat[k,1,j]+dz*mat[k,2,j])/3.
                    g[i,j]+=force*(1-t);g[i+1,j]+=force*t
    for i in range(n):
        for j in range(i+3,n):
            a=z[i,0]-z[j,0];b=z[i,1]-z[j,1];c=z[i,2]-z[j,2]
            d=a*a+b*b+c*c
            if d<169:
                l=np.sqrt(d+1e-8)
                e+=4*(l-13)**2
                for r in range(3):
                    val=8*(l-13)/l*(z[i,r]-z[j,r])
                    g[i,r]+=val;g[j,r]-=val
    return e,g[2:n-2].ravel()

# Each case starts separately. Angles relative to the installation view.
tests={
 'wrist':[(6,145),(6,-145)],
 'tilt':[(4,-55),(5,52),(5,-58)],
 'elbow':[(3,-35),(3,26)],
 'lift':[(2,-23),(2,18)],
 'base':[(1,60),(1,-60)],
 'shift':[(1,60),(1,-60)],
 'reach':[(1,-45),(1,40)]}
def motion(case):
    base=np.zeros(6);base[3]=-.15
    seq=[base]
    for axis,angle in tests[case]:
        q=base.copy();q[axis-1]=angle
        if case=='tilt' and axis==5:q[3]=-40
        if case=='reach':
            q[1:]=[14,-21,-29,-36,76] if angle<0 else [-14,16,-24,28,-62]
        n=max(22,int(np.ceil(abs(q-seq[-1]).max()/2.8)))
        seq.extend(np.linspace(seq[-1],q,n+1)[1:])
    return np.array(seq)
def run(case,bend=.26,shift=66,tag='',route=(490.,445.,425.),relocate=False):
    start=monotonic()
    p0=ps.copy()
    if case=='shift' or relocate:p0[5,0]=shift
    qs=motion(case)
    prev=[resample(np.array(S['cables'][pair]),n) for pair,n in zip(pairs,[49,45,43])]
    data=[[],[],[]];iters=[]
    old=move(np.zeros(6))
    steps=[(qs[0],ps,False)]*9
    if case=='shift' or relocate:
        steps.extend((qs[0],v,False) for v in np.linspace(ps,p0,28)[1:])
    steps.extend((q,p0,True) for q in qs)
    for q,p,save in steps:
        m=move(q);inv=np.linalg.inv(m)
        pts,dirs=anchors(m,p)
        for i,L in enumerate(route):
            a,b=pts[2*i:2*i+2];u,v=dirs[2*i:2*i+2]
            ends=np.array([a,a+u*15,b-v*15,b])
            c=prev[i]
            h=(L-30)/(len(c)-3)
            # Predict rigid motion of each end and transport the previous equilibrium.
            delta=m@np.linalg.inv(old)
            w=np.linspace(0,1,len(c))[:,None]
            prior=(1-w)*xyz(c,delta[fixed[i*2]])+w*xyz(c,delta[fixed[i*2+1]])
            guess=prior+(1-w)*(a-prior[0])+w*(b-prior[-1])
            out=minimize(grad,guess[2:-2].ravel(),args=(ends,h,prior,inv,grid,meta,bend),jac=True,method='L-BFGS-B',
                         options={'maxiter':640,'maxcor':12,'gtol':.0005,'ftol':1e-10})
            c=np.vstack((ends[:2],out.x.reshape(-1,3),ends[2:]))
            prev[i]=c
            if save:
                iters.append([out.nit,np.max(abs(out.jac))])
                data[i].append(c)
        old=m
    np.savez(P/(case+tag+'.npz'),q=qs,points=p0,iters=iters,route=route,**dict(zip(pairs,data)))
    print(case,tag,len(qs),np.quantile(iters,[.5,.95,1],axis=0).round(3).tolist(),round(monotonic()-start,1),flush=True)

if __name__=='__main__':
    import sys
    for k in sys.argv[1:]:run(k)
```

### variants.py

```python
from solve import run
from concurrent.futures import ProcessPoolExecutor
with ProcessPoolExecutor(5) as pool:
    jobs=[pool.submit(run,'elbow',route=(490.,465.,425.),tag='20'),pool.submit(run,'reach',relocate=True,tag='66')]
    for k in ['wrist','base','shift','elbow']:
        for b,tag in [(.11,'soft'),(.62,'stiff')]:jobs.append(pool.submit(run,k,bend=b,tag=tag))
    for j in jobs:j.result()
```

### viewport.py

```python
"""Off-screen OpenGL drawing of the CAD meshes and solver's world-space nodes."""
from common import *
import moderngl as gl
from PIL import Image
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

colors={'Ceramic':'e7edf1','Cuff':'008b81','Tie':'52ddf1','Tool face':'638096','Carbon':'243d52',
        'Floor':'37526e','Fasteners':'7b8b99','Resin':'172e47','Wide':'3f7376','USB':'2759a6','DC':'912d1b',
        'Liner':'172b40','Saddle':'144668','Sleeve':'e77423','Tabletop':'c4d5df','Platform':'8ca8ba'}
def rgb(hex):return tuple(int(hex[i:i+2],16)/255 for i in (0,2,4))
def unit(x):return x/(np.linalg.norm(x,axis=-1,keepdims=True)+1e-12)
def make_geom(v):
    tri=v.reshape(-1,3,3)
    n=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
    if len(v)>450000:
        import fast_simplification
        pt,idx=np.unique(v,axis=0,return_inverse=True)
        pt,idx=fast_simplification.simplify(pt,idx.reshape(-1,3),target_count=78000)
        return make_geom(pt[idx].reshape(-1,3).astype('f'))
    _,idx=np.unique(v,axis=0,return_inverse=True);idx=idx.ravel()
    avg=np.zeros((idx.max()+1,3))
    n=np.repeat(n,3,axis=0)
    np.add.at(avg,idx,n)
    avg=unit(avg)[idx]
    clean=np.sum(avg*n,axis=1)>.893
    n[clean]=avg[clean]
    return np.column_stack([v,n]).astype('f')
def tube(pts,dia=12):
    t=np.r_[0,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
    sp=CubicSpline(t,pts)
    tt=np.linspace(0,t[-1],120)
    x=sp(tt)
    tang=unit(sp(tt,1))
    basis=np.eye(3)[np.argmin(np.abs(tang[0]))]
    a=np.empty_like(tang)
    for j,r in enumerate(tang):
        basis=basis-r*np.dot(r,basis)
        basis/=max(1e-10,np.linalg.norm(basis))
        a[j]=basis
    b=np.cross(tang,a)
    ang=np.linspace(0,2*np.pi,15)[None,:,None]
    nor=a[:,None,:]*np.cos(ang)+b[:,None,:]*np.sin(ang)
    buf=np.concatenate([x[:,None,:]+nor*dia*.5,nor],axis=2)
    return np.stack([buf[:-1,:-1],buf[:-1,1:],buf[1:,1:],buf[:-1,:-1],buf[1:,1:],buf[1:,:-1]],axis=2).astype('f')
class GL:
    def __init__(self):
        self.ctx=ctx=gl.create_standalone_context(backend='egl')
        self.prog=prog=ctx.program(vertex_shader='''#version 330
        in vec3 a,b;uniform mat4 m,vp;out vec3 N,X;
        void main(){vec4 w=m*vec4(a,1.0);N=mat3(m)*b;X=w.xyz;gl_Position=vp*w;}''',
        fragment_shader='''#version 330
        in vec3 N,X;out vec4 frag;uniform vec3 tint,eye;uniform int desk;
        void main(){
        vec3 n=normalize(N);
        if(dot(n,eye)<0.) n=-n;
        vec3 l=normalize(vec3(-.48,-.55,.84));
        float v=max(0.,dot(n,eye));
        float s=max(0.,dot(l,n));
        float rim=pow(1.-v,3.);
        float shine=pow(max(0.,dot(normalize(l+eye),n)),36.);
        vec3 color=tint*(vec3(.61,.65,.71)+s*vec3(.42,.40,.38)+n.z*.07)
             +vec3(shine*.105+rim*.085);
        if(desk==1 && n.z>.96){
          vec2 a=abs(fract(X.xy/50.+.5)-.5);
          color*=1.-.056*(1.-smoothstep(.002,.013,min(a.x,a.y)));
          color*=1.-.26*exp(-dot(X.xy,X.xy)/12500.);
        }
        frag=vec4(color,1.);
        }''')
        self.objs=[]
        src=np.load(P/'rig.npz')
        for k in src:
            group,col=k.split('_',1)
            cached=P/('v_'+k+'.npy')
            if not cached.exists():np.save(cached,make_geom(src[k]))
            arr=np.load(cached)
            va=ctx.simple_vertex_array(prog,ctx.buffer(arr),'a','b')
            self.objs.append((group,col,va))
        self.fb={}
        self.wires=[]
        for i in range(5):
            b=ctx.buffer(reserve=119*14*6*6*4,dynamic=True)
            self.wires.append((b,ctx.simple_vertex_array(prog,b,'a','b')))
    def update(self,m,pts,xoff,active,red):
        self.mats=m
        self.xoff=xoff
        self.active=active
        self.red=red
        for (b,_),p in zip(self.wires,pts):
            b.write(tube(p))
    def draw(self,size,cam,focus=False):
        w,h=size
        ctx=self.ctx;prog=self.prog
        if size not in self.fb:
            self.fb[size]=(ctx.simple_framebuffer(size,samples=4),ctx.simple_framebuffer(size,components=3))
        fb,target=self.fb[size]
        fb.use()
        fb.clear(*rgb('f1f6f9'),1)
        ctx.enable(gl.DEPTH_TEST)
        center,view,width=cam
        z=unit(np.array(view))
        x=unit(np.cross([0,0,1],z));y=np.cross(z,x)
        vp=np.eye(4)
        vp[:3,:3]=[x*2/width,y*2*w/h/width,-z/2250]
        vp[:3,3]=-vp[:3,:3]@center
        def coord(p):
            c=vp[:3,:3]@p+vp[:3,3]
            return ((1+c[0])*w/2,(1-c[1])*h/2)
        prog['vp'].write(vp.T.astype('f').tobytes())
        prog['eye'].value=tuple(z)
        for group,col,va in self.objs:
            if focus and group=='desk' and self.active!=2:continue
            mat=self.mats[owner[group]]
            if group in ('F','tail'):
                mat=mat.copy();mat[0,3]+=self.xoff
            prog['m'].write(mat.T.astype('f').tobytes())
            prog['tint'].value=rgb(colors[col]);prog['desk'].value=int(group=='desk')
            va.render()
        prog['desk'].value=0
        prog['m'].write(np.eye(4,dtype='f').tobytes())
        for j,(_,va) in enumerate(self.wires):
            prog['tint'].value=rgb('ed3036' if j==self.active and self.red else 'ff7414' if self.active==j or self.active<0 else 'ce873f')
            va.render()
        ctx.copy_framebuffer(target,fb)
        return Image.frombytes('RGB',size,target.read(components=3,alignment=1),'raw','RGB',0,-1),coord
```


## 九、腕部走线与手部避碰复查（2026-12-26）

仓库 openRobotWholeMachine，分支 work/fr5-amazinghand-20261222，提交 3233b5276ef59049eb2672e1419fc1602f9c9d3c。进入 outputs/2026-12-26-FR5-AmazingHand-六点理线夹/motion/v2，沿用第八节的父目录依赖。视频 FR5-v2.mp4 完整解码 1835 帧，1600 × 900，24 fps。

### 对照与结果

|时间|比较|读图要点|
|---|---|---|
|00:00|F 改位|同一回转下最大直距 481.6 → 371.6 mm，消除直线都够不到的情况。|
|00:04|同一转腕幅度|紫点在法兰前方 110 mm，保持位置轨迹，允许掌面转向。|
|00:09|沿腕轴看 A–B|全程投影跨度最大值 329° → 236°。画面数值是当前帧，末帧分别为 329° 和 214°。|
|00:17|两轮回中|两种幅度都用多轴配合。J6 相对摆幅从 ±145° 减到 ±60°，两端方向差绝对峰值 193° → 17°。|
|00:27|屈肘全景|接近上臂前先改变手的朝向，让手指从侧面经过。|
|00:36|最近处放大|两边都加长肘弯并改 F。保留原手势仍有 6/177 个样本相交，改手势后 0/177，最小间隙 52.6 mm。|
|00:41|整套动作|连续 847 个姿态，中间不重置线形。转腕回中、屈肘退回、底座回转、组合伸展及返回。|
|00:54|组合动作回程|只在最后一组伸展与返回把三个腕轴的相对摆幅各减 25%，其余关节补偿位置。方向差峰值 100.5° → 19.5°，回中后 76.7° → 7.2°。|
|01:02|柔软度反例|相同的 847 个姿态，较软假设下方向差峰值约 169°。|
|01:10|总结|实际线束刚度未知，不可直接按动画运行或裁线。|

### 怎样选择

- **手部避碰**。单独改变夹位和线长只能让肘弯的最大长度偏差从约 12.7 mm 降到 0.2 mm，手指仍碰上臂。改姿态后，参考点位置保持，手部朝向最多改变 35.6°。这只适用于允许转向的过渡段。若抓取时必须保持掌面角度，应重新规划绕开上臂的过渡点，连同工件重新校核。
- **腕部绕线**。大幅转腕即使多轴配合，局部最小弯曲半径约从 16.5 增到 28.8 mm，朝向却最多改变 62.6°，两端方向差峰值仍高。优先减少不必要的转腕并安排回中。小幅转腕的两轮末端残差分别约 9.5°、9.6°。最后的组合段另需允许最高约 17.4° 的朝向差。
- **实际验证**。模型中的紫点为任取的参考点，未标定抓取 TCP。先核对手别、指形、出线方向、真实抓取姿态、护套外径与厂家允许的动态弯曲半径。在脱离设备的样件上给护套画纵向标线，用实际夹距和导向检查回中是否扭结、挤压或回弹。按现场 SOP 复核后再决定下一步。任务若要求连续同向转腕，需要单独评估旋转传输方案。
- **余量**。基准组合未筛出双面夹线或刚体相交。手部至上臂最近约 52.6 mm，但护套到腕部、前臂和上臂局部仅约 0.52、0.59、0.46 mm，按可能擦碰处理。较软假设的肩弯局部半径还降至约 11 mm。上述均非实机安全限值。

### 模型与可复算性

使用 FR5 V6 和 AmazingHand 右手的几何来源、原打印件与第一版求解器。手指固定，盒体与插头位置近似。按离散准静态柔性线和三角网格复查，未模拟速度、摩擦、惯性、材料扭转、夹内滑移、指关节、负载和实际防护区。筛查方法与 V1 相同，采样间可能漏碰。表中刚体间距只针对手部总成和上臂，0 表示接触或穿入。847 帧基准组合的三段共 2541 次求解中有 197 次达到迭代上限。亚毫米结果不能当作实物余量。

投影跨度取 A–B 折线绕腕轴的连续方位角极差，靠近轴时敏感，不能换算成实际缠绕圈数。方向差假设夹口锁定线束截面方向，将 A 端标记沿折线以最小旋转传递到 B 端，比较 B 端标记，跨帧展开并减掉初值。它只衡量几何扭转需求，不能给出真实扭角或扭矩。改变弯曲权重只是假设性敏感度试验，权重没有材料单位。

|连续组合|弯曲权重|峰值|回到起点的残差|
|---|---:|---:|---:|
|调整前 chain|0.26|100.5°|76.7°|
|调整后 combined7|0.26|19.5°|7.2°|
|同动作 soft7|0.11|169.0°|151.8°|
|同动作 stiff7|0.62|25.7°|18.5°|

#### 只改腕部留线的补充筛查

在相同组合动作下，把 A–B 单独改成 430、460、510 mm，其他两段沿用。下表为方向差绝对峰值（度），只用于比较，未对这些替代长度另做装配校验。

|A–B 长度|偏软 0.11|基准 0.26|偏硬 0.62|
|---|---:|---:|---:|
|430 mm|83.8|94.4|51.4|
|460 mm|137.6|85.0|20.4|
|490 mm|169.0|19.5|25.7|
|510 mm|184.5|28.2|不采用|

510 mm 偏硬组的求解折线超出给定长度约 27 mm，不能据此判断实际线形。没有一个替代长度在三组假设下都改善结果。保留原长供样件试排。使用 slack.py 可复算附加组。

### 离线复现

在父目录按原说明准备 ASSETS 和 JOB 并完成第一版数据计算，保留环境变量。下面从本目录执行。脚本只读写本地文件，未提供控制器轨迹。修改参数后需重新核对影片字幕、关键帧和片尾汇总。

```bash
export PYTHONPATH=.. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python screen.py
python simulate.py
python dense.py
python cycle.py
python chain.py
python rerun.py
python sensitivity.py
cases="base base2 wrist keep3 fullCycle shortCycle shortPlain oldBend controlBend newBend chain combined0 combined4 combined7"
python ../audit.py $cases soft7 stiff7
python gaps.py $cases
python report.py
python compare.py proof
python compare.py movie
ffmpeg -v error -i FR5-v2.mp4 -f null -
```

参照组 oldBend 为原装配，controlBend 只改线长与 F，newBend 另改姿态。短摆幅 shortPlain 仅转腕，shortCycle 带姿态补偿。其余分组名和表头见 CSV。初筛脚本 candidates.py 仅改变 B 点和导向位置，不作为安装面验证。既有零件、网格与上游署名见父目录。视频采用 Pollen Robotics 及贡献者的 AmazingHand 机械模型（CC BY 4.0），叠加本项目夹具、侧盒与示意布线。

### candidates.py

```python
from plan import *
choices=[((-10,-23),(-64,-25)),((-10,-20),(-58,-26)),((-15,-18),(-50,-19)),((0,-19),(-67,-30)),((-14,-26),(-55,-26)),((-20,-23),(-65,-37))]
def trial(n):
    name='option'+str(n)
    if n<len(choices):
        s=turn(ref('wrist'),*choices[n])
        run_path(name,s)
    else:
        # Exploratory B slide along the straight forearm. Guide tangent unchanged.
        slide=(35.,-35.)[n-len(choices)]
        try:
            solve.ps=ps.copy()
            solve.ps[1]-=us[1]*slide
            run_path(name,ref('wrist'))
        finally:solve.ps=ps
    return name,metrics(name)
if __name__=='__main__':
    with ProcessPoolExecutor(6) as pool:
        for t in pool.map(trial,range(len(choices)+2)):print(*t,flush=True)
```

### chain.py

```python
from palm import *
from twist import measure
def sequence():
    def home(k):return np.load(P/(k+'.npz'))['q']
    q=home('shortCycle')[:209]
    elbow=home('newBend')
    paths=[q,elbow[1:],elbow[-2::-1]]
    for name in ('base2','reach2'):
        a=home(name)
        if name=='reach2': a[:,5]*=60./76.
        # Return via the reverse path, also retract the forward transition.
        paths.extend([a[1:],a[-2::-1]])
    data=np.vstack(paths)
    assert np.max(np.abs(np.diff(data,axis=0)))<3.01
    return data
if __name__=='__main__':
    q=sequence()
    print(len(q))
    run_path('chain',q)
    print(metrics('chain'),abs(measure('chain')).max(),flush=True)
```

### compare.py

```python
"""Side-by-side visual audit of the actual pose and cable samples. No hardware APIs."""
import sys,subprocess
from functools import lru_cache
from viewport import GL
from twist import measure
from fit import at
from common import *
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial.transform import Rotation
W,H=1600,900
bg='#10293f';deep='#112f47';white='#ffffff';teal='#007464';accent='#64e3c9';slate='#425972'
risk='#bc303c';amber='#ab4a0e';plum='#6553b3';mist='#eff4f7'
g=GL()
@lru_cache(None)
def font(size,b):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',size,index=2)
def tx(x,y,t,size=22,col=deep,b=False,anchor='lm'):
    dr.text((x,y),str(t),fill=col,font=font(size,b),anchor=anchor)
def rect(x,y,w,h,col,r=0):dr.rounded_rectangle((x,y,x+w,y+h),r,fill=col)
def line(pts,col,w=2):dr.line(pts,fill=col,width=w,joint='curve')
def dot(x,y,r,col,fill=None,w=3):dr.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=col,width=w)
@lru_cache(None)
def load(k):
    d=dict(np.load(P/(k+'.npz')))
    d['check']=json.load(open(P/(k+'.json')))
    if (P/(k+'.gap')).exists():d['gap']=json.load(open(P/(k+'.gap')))['upper']
    d['tw']=measure(k)
    return d
def stick(uv,s,dx,dy,col):
    x,y=uv
    line([uv,(x+dx,y+dy)],white,5)
    line([uv,(x+dx,y+dy)],col,2)
    dot(x,y,4,white,col,1)
    dot(x+dx,y+dy,16,white,col,2)
    tx(x+dx,y+dy,s,19,white,True,'mm')
# scene title, left and right cases, left and right labels, caption
scenes=[
('先看肩弯和桌夹','base','base2','原位置','F 沿桌边内移 156 mm','两边肩弯都长 425 mm。红线是强制连接，直距超过给定线长时，实物会面临拉扯。'),
('转腕幅度不变，比较两种手势','wrist','keep3','原动作  ·  只转腕端','调整后  ·  多轴配合','紫点是法兰前方 110 mm 的参考点。两边参考点重合，但手掌朝向不同。'),
('沿腕轴看护套绕行','wrist','keep3','原动作  ·  沿腕轴投影','多轴配合  ·  沿腕轴投影','描线包含被遮挡的部分。投影跨度减小，不代表线材扭转消失。'),
('扭转风险随往返幅度变化','fullCycle','shortCycle','多轴配合  ·  大幅往返','多轴配合  ·  小幅往返','假设两端夹紧，估算护套两端的方向差。两组都回中，右侧改变了手的转动范围。'),
('屈肘时，让手绕开上臂','oldBend','newBend','原动作  ·  肘弯 445 mm','改变手势  ·  肘弯 465 mm','紫点走同一条路径。右侧调整手的朝向，让手指从上臂旁边经过。'),
('放大手指与上臂的最近处','controlBend','newBend','保留原手势  ·  肘弯 465 mm','改变手势  ·  肘弯 465 mm','两边都已移动 F 并加长肘弯。左边手指仍碰到上臂，右边靠改变姿态避开。'),
('连续复查  ·  中途不重置线形','combined7','combined7','整机视角','跟随视角','小幅转腕、屈肘、底座回转和六轴组合连续计算。画面时间经过压缩。'),
('再看组合动作的回程','chain','combined7','原组合动作  ·  已限制转腕幅度','调整后  ·  三个腕轴少转四分之一','末段保持紫点轨迹，改变手掌朝向。两边都回到起点，线形仍有差异，需留意反复运动。'),
('同一动作，护套更软会怎样','combined7','soft7','基准弯曲权重  ·  0.26','较软假设  ·  0.11','两个模型的机械臂动作完全一致。线形对弯曲权重很敏感，必须核对实际护套。')]
def motion_frame(scene,i,t):
    global dr,im
    title,ka,kb,la,lb,note=scenes[scene]
    im=Image.new('RGB',(W,H),bg);dr=ImageDraw.Draw(im)
    tx(32,45,f'{scene+1:02d}    /    {title}',34,white,True)
    tx(1568,46,'FR5   ×   AmazingHand     /     V2 离线仿真',24,accent,True,'rm')
    if scene==6:
        stage=0 if i<=208 else 1 if i<=560 else 2 if i<=690 else 3
        lb=['腕弯回中','屈肘与退回','桌夹与肩弯','多轴组合'][stage]
    for side,(name,label) in enumerate([(ka,la),(kb,lb)]):
        d=load(name)
        q=d['q'][i];m=move(q)
        chk=d['check'][i];ab,cd,ef=chk['segments'][:3]
        x=26+784*side
        c=[d[p][i] for p in pairs]
        c+=[np.array([c[0][-1],c[1][0]]),np.array([c[1][-1],c[2][0]])]
        j=0 if scene>=7 else 2 if scene==0 else 0 if scene<4 else 1 if scene<6 else [0,1,2,2][stage]
        alarm=bool(chk['rigid']) or ef['chord']>425
        cam=([-31,-100,330],[-.13,-1,.34],1275)
        aligned=scene==2
        follow=scene==6 and side
        if scene==7:cam=([-266,-30,404],[-.3,-1,.25],1000)
        elif scene==0:cam=([32,-190,157],[-.32,-1,.8],745)
        elif scene==1:cam=([-211,-104,405],[-.35,-1,.27],885)
        elif scene==2:cam=([-257,-104,473],[0,.00001,-1],625)
        elif scene==3:cam=([-255,-107,432],[-.3,-1,.26],775)
        elif scene==4:cam=([-136,-121,372],[-.42,-1,.38],1030)
        elif scene==5:cam=([-85,-96,211],[-.28,-1,.21],376)
        elif follow:
            if stage==0:cam=([-231,-87,427],[.4,-1,.22],750)
            elif stage==1:cam=([-134,-112,382],[-1,-1,.3],1080)
            else:cam=([28,-155,151],[-.36,-.9,1.12],858)
        if scene==8:
            cam=(xyz(np.array([0.,0.,25.]),m[6]@np.array(S['tool']))+[0,0,43],[-.36,-1,.29],895)
        if aligned:
            inv=np.linalg.inv(m[5])
            m=inv@m;c=[xyz(v,inv) for v in c]
        g.update(m,c,d['points'][5,0]-222,j,alarm)
        pic,project=g.draw((764,483),cam,scene in (1,2,3,4,5))
        im.paste(pic,(x,148))
        def loc(point):return np.array(project(point))+[x,148]
        def contained(a):return x+10<a[0]<x+754 and 155<a[1]<624
        rect(x,92,764,56,white)
        rect(x,92,7,56,teal if side else slate)
        tx(x+21,120,label,24,teal if side else slate,True)
        tag=f'J1  {q[0]:+.0f}°' if scene==0 else f'J6  {q[5]:+.0f}°' if scene<4 else f'样本 {i+1:03d}' if scene<6 else f'{i+1:03d} / {len(d["q"])}'
        tx(x+739,120,tag,21,slate,True,'rm')
        if scene in (1,4,7):
            p=loc(at(q));dot(*p,10,white,plum,2);dot(*p,17,plum,None,2)
        if scene==2:
            path=[tuple(loc(p)) for p in c[0]]
            line(path,white,10);line(path,'#ed7016',6)
            dot(*loc(np.array(S['tool'])[:3,3]),8,deep,white)
            for k,letter in ((0,'A'),(-1,'B')):
                px,py=path[k];stick((px,py),letter,39 if k==0 else -39,-37 if k==0 else 37,deep)
        if scene==0:
            for k,letter in ((0,'E'),(-1,'F')):
                px,py=loc(c[2][k]);stick((px,py),letter,40,-31 if py>440 else 30,deep)
        if scene in (4,5):
            gap,p1,p2=d['gap'][i]
            if gap<.001:
                dot(*loc([-57,-91,158]),30 if scene==4 else 48,risk,None,5)
            elif scene==5:
                x1,x2=loc(p1),loc(p2)
                if contained(x1) and contained(x2):
                    line([tuple(x1),tuple(x2)],white,7);line([tuple(x1),tuple(x2)],teal,4)
                    for u in [x1,x2]:dot(*u,6,white,teal,2)
        rect(x,631,764,111,white)
        if scene==0:read=[('E–F 直距',f'{ef["chord"]:.1f} mm'),('直距缺口',f'{max(0,ef["chord"]-425):.1f} mm')]
        if scene in (1,2):
            diff=Rotation.from_matrix(move(q)[6,:3,:3]@move(load('wrist')['q'][i])[6,:3,:3].T).magnitude()
            read=[('局部最小弯曲半径',f'约 {ab["radius"]:.0f} mm'),('手部朝向变化',f'{np.degrees(diff):.1f}°') if scene==1 else ('线束投影跨度',f'{ab["sweep"]:.0f}°')]
        if scene in (3,7,8):
            tw=d['tw'];peak=np.max(abs(tw[:i+1]))
            read=[('两端方向差估计',f'{tw[i]:+.0f}°'),('至今最大绝对值',f'{peak:.0f}°')]
            vals=tw[:i+1:2] if scene==3 else tw[690:i+1] if scene==7 else tw[:i+1:5]
            if len(vals)>1:
                rect(x+19,529,726,88,white,9)
                y0=585
                line([(x+32,y0),(x+733,y0)],'#b4c6d0')
                ps2=[(x+32+n*701/(208 if scene==3 else 156 if scene==7 else 169),y0-v*.23) for n,v in enumerate(vals)]
                line(ps2,(amber if side else teal) if scene==8 else (teal if side else amber),3)
                dot(*ps2[-1],5,white,(amber if side else teal) if scene==8 else (teal if side else amber),1)
        if scene in (4,5):
            delta=np.rad2deg(Rotation.from_matrix(move(q)[6,:3,:3]@move(load('oldBend')['q'][i])[6,:3,:3].T).magnitude())
            read=[('手部总成至上臂','模型相交' if alarm else f'{gap:.1f} mm'),('手部朝向变化',f'{delta:.1f}°')]
        if scene==6:
            read=[('腕部投影跨度',f'{ab["sweep"]:.0f}°'),('E–F 直距',f'{ef["chord"]:.1f} mm')] if not side else [('手部总成至上臂',f'{d["gap"][i][0]:.1f} mm'),('双面夹线候选','有' if any(z['pinch'] for z in chk['segments']) else '未检出')]
        for col,(key,val) in enumerate(read):
            left=x+23+col*376
            tx(left,660,key,20,slate)
            tx(left,706,val,32,risk if alarm else amber if scene==8 and side else teal if side else deep,True)
    tx(36,784,note,25,white,True)
    tx(36,845,'角度相对初始装配姿态    /    线束 Ø12 mm    /    仅作几何与准静态比较，未验证实机',20,accent)
    tx(1566,845,'FAIRINO   ·   AmazingHand  /  Pollen Robotics  ·  CC BY 4.0',16,white,False,'rm')
    for l in range(9):
        rect(25+l*172,880,163,6,'#395165',2)
        if l<=scene:rect(25+l*172,880,163*(1 if l<scene else t),6,accent,2)
    return im
testsamples=[(0,65),(1,52),(2,156),(3,416),(4,176),(5,176),(6,384),(7,837),(8,830)]
if __name__=='__main__' and 'proof' in sys.argv:
    for sc,i in testsamples:
        motion_frame(sc,i,1).resize((880,495)).save(P/f's{sc}.png')

def card():
    global im,dr
    im=Image.new('RGB',(W,H),bg);dr=ImageDraw.Draw(im)
    tx(58,69,'FR5   ×   AmazingHand     /     走线与避碰复查',39,white,True)
    tx(1536,71,'V2     /     离线模型',25,accent,True,'rm')
    rows=[
        ('两轮转腕','193°   →   17°','J6 从 ±145° 改为 ±60° 并回中，两端方向差峰值下降。'),
        ('手与上臂','相交   →   52.6 mm','保持一个参考点的路径，手部朝向最多改变 35.6°。'),
        ('连续动作','101°   →   20°','基准模型中，回程改善，回中后仍余约 7°。'),
        ('较软护套','20°   →   169°','同一动作换成较软假设，扭转风险仍在。')]
    for i,(key,value,bodytext) in enumerate(rows):
        y=145+i*141
        rect(56,y,1488,122,white,16)
        tx(90,y+59,key,29,slate,True)
        tx(339,y+59,value,36,teal,True)
        tx(771,y+59,bodytext,24,deep)
    tx(61,755,'护套局部间隙不足 1 mm，仍可能擦碰。方向差只反映几何变化，无法推算实际扭矩。',27,accent,True)
    tx(61,830,'未校准真实抓取点、手指动作和线材特性。请勿按片中角度驱动实机。',24,white)
    tx(1534,835,'FAIRINO   ·   AmazingHand  /  Pollen Robotics  ·  CC BY 4.0',16,white,False,'rm')
    return im

def movie():
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1600x900','-r','24','-i','-','-c:v','libx264','-threads','7','-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','FR5-v2.mp4'],stdin=subprocess.PIPE)
    count=0
    plans=[(0,65,1,1,27),(0,156,2,1,23),(0,156,1,1,30),(0,416,2,1,24),
           (0,176,1,1,36),(148,176,1,3,40),(0,846,3,1,20),(690,846,1,1,23),(0,846,5,1,25)]
    for sc,(first,last,stride,repeat,pause) in enumerate(plans):
        print(sc,count/24,flush=True)
        for i in sorted(set(range(first,last+1,stride))|{last}):
            frame=motion_frame(sc,i,(i-first)/(last-first))
            n=repeat+(pause if i==last else 0)
            if sc in (1,2) and i==52:n+=16
            if sc==7 and i==837:n+=25
            if i==last and sc in [0,2,3,4,5]:
                frame.save({0:'mount',2:'wrist',3:'cycle',4:'elbow',5:'clearance'}[sc]+'.png')
            if sc==7 and i==837:frame.save('return.png')
            if sc==8 and i==830:frame.save('soft.png')
            enc.stdin.write(frame.tobytes()*n)
            count+=n
    print('summary',count/24,flush=True)
    f=card();f.save('summary.png')
    for _ in range(144):enc.stdin.write(f.tobytes())
    enc.stdin.close()
    assert enc.wait()==0
if __name__=='__main__' and 'movie' in sys.argv:movie()
```

### cycle.py

```python
from screen import *
from twist import measure
def cycle(q):
    clip=np.vstack([q,q[-2:103:-1]])
    assert np.allclose(clip[0],clip[-1])
    return np.vstack([clip,clip[1:]])
def task(i):
    k,n,fitpath=i
    path=np.load(P/'keep3.npz')['q'] if fitpath else ref('wrist')
    if fitpath and n!=145:
        x=ref('wrist')
        x[:,5]*=n/145
        prop=turn(x,*trials[3])
        path=np.array([fit(j[None,:],r[None,:])[0] for j,r in zip(prop,x)])
    elif not fitpath:path[:,5]*=n/145
    run_path(k,cycle(path))
    x=measure(k)
    return k,metrics(k), np.round([x.min(),x.max(),x[208],x[-1]],2)
if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool:
        for x in pool.map(task,[('fullCycle',145,True),('shortCycle',60,True),('shortPlain',60,False),('midCycle',85,True),('origCycle',145,False)]):
            print(x,flush=True)
```

### dense.py

```python
from palm import *
from simulate import calc
def densify():
    old=ref('elbow')
    x=np.arange(len(old))
    fine=np.linspace(0,len(old)-1,(len(old)-1)*4+1)
    base=np.column_stack([np.interp(fine,x,r) for r in old.T])
    new=elbow_ik((-10,15,0),base)
    for a,b in zip(new,base):
        assert np.linalg.norm(at(a)-at(b))<1e-6
    with ProcessPoolExecutor(3) as pool:
        jobs=[pool.submit(run_path,k,s,.26,L,shift) for k,s,L,shift in [
            ('oldBend',base,(490.,445.,425.),False),
            ('newBend',new,(490.,465.,425.),True),
            ('controlBend',base,(490.,465.,425.),True)]]
        for j in jobs:j.result()
if __name__=='__main__':densify()
```

### fit.py

```python
"""Fit the other joints to keep one reference point, not the full hand orientation."""
from candidates import *
from scipy.optimize import least_squares
point=xyz(np.array([0.,0.,110.]),np.array(S['tool']))
def at(q):return xyz(point,move(q)[6])
def fit(qs,old):
    new=qs.copy()
    for i,q in enumerate(new):
        start=q[:3].copy() if i==0 else new[i-1,:3].copy()
        res=least_squares(lambda a:at(np.r_[a,q[3:]])-at(old[i]),start,bounds=([-90,-105,-195],[90,100,61]))
        q[:3]=res.x
    return new
def test(pair):
    old=ref('wrist')
    new=fit(turn(old,*pair),old)
    print('max point error',max(np.linalg.norm(at(q)-at(r)) for q,r in zip(old,new)))
    print(new.min(0).round(1),new.max(0).round(1),np.abs(np.diff(new,axis=0)).max(0).round(1))
    print('end lengths',np.max([bound(*anchors(move(q),np.load(P/'shift.npz')['points'])) for q in new],axis=0))
if __name__=='__main__':
    for pair in [choices[5],choices[0],choices[2]]:test(pair)
```

### gaps.py

```python
from details import body
import fcl
from common import *
from field import mesh
def get(cases):
    # Tool geometry includes the hand and side box as well as connector mockups.
    upper=body(mesh('upperarm'))
    tool=body(mesh('tool'))
    table=body(mesh('desk'))
    for k in cases:
        if not (P/(k+'.npz')).exists():continue
        gap=[];tab=[]
        for q in np.load(P/(k+'.npz'))['q']:
            m=move(q)
            for obj,t in [(upper,m[2]),(tool,m[6])]:
                obj.setTransform(fcl.Transform(t[:3,:3],t[:3,3]))
            def dist(obj):
                rr=fcl.DistanceResult()
                d=fcl.distance(tool,obj,fcl.DistanceRequest(enable_nearest_points=True),rr)
                if d<=0:return [0,[],[]]
                return [float(d),*[x.tolist() for x in rr.nearest_points]]
            gap.append(dist(upper))
            tab.append(dist(table)[0])
        print(k,'upper gap',round(min(a[0] for a in gap),2),'table',round(min(tab),2),flush=True)
        (P/(k+'.gap')).write_text(json.dumps(dict(upper=gap,desk=tab)))
if __name__=='__main__':
    import sys
    get(sys.argv[1:])
```

### palm.py

```python
from fit import *
from details import body
from field import mesh
import fcl

def elbow_ik(spec,old):
    # Bias only the approach to the upper arm.
    q=old.copy()
    f=np.clip((q[:,2]-2)/24,0,1)
    q[:,3:]+=f[:,None]*np.array(spec)
    return np.array([fit(j[None,:],r[None,:])[0] if j[2]>2 else j for j,r in zip(q,old)])
def select():
    tool=body(mesh('tool'));up=body(mesh('upperarm'));old=ref('elbow')[-1:]
    for pitch in (10,15,20,25,30,35,40):
        for tilt in (0,-10,-20):
            q=elbow_ik((tilt,pitch,0),old)[0]
            m=move(q)
            for obj,t in [(up,m[2]),(tool,m[6])]:
                obj.setTransform(fcl.Transform(t[:3,:3],t[:3,3]))
            gap=fcl.distance(tool,up,fcl.DistanceRequest(),fcl.DistanceResult())
            change=Rotation.from_matrix(m[6,:3,:3]@move(old[0])[6,:3,:3].T).magnitude()
            print(tilt,pitch,'g',round(gap,1),'angle',round(np.rad2deg(change),1),'offset',round(np.linalg.norm(at(q)-at(old[0])),2),flush=True)
if __name__=='__main__':select()
```

### plan.py

```python
"""Relative, offline model poses. No connection to robot hardware."""
from common import *
import solve
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
import io
ref=solve.motion
def run_path(name,qs,bend=.26,route=(490.,465.,425.),shift=True):
    try:
        solve.motion=lambda _:qs
        with redirect_stdout(io.StringIO()):
            solve.run(name,route=route,relocate=shift,bend=bend)
    finally:
        solve.motion=ref
def turn(qs,plus,minus,scale=1.):
    y=qs.copy()
    for q in y:
        f=q[5]/145.
        q[3:5]+=abs(f)*np.array(plus if f>=0 else minus)
        q[5]*=scale
    return y
def fold(qs):
    y=qs.copy()
    y[:,3]-=np.maximum(y[:,2],0)
    return y
def metrics(name):
    a=np.load(P/(name+'.npz')); lines=a['AB']
    stats=[]
    for c,q in zip(lines,a['q']):
        m=move(q)
        xy=xyz(c,np.linalg.inv(m[6]@arm['wrist3']))[:,:2]
        span=np.ptp(np.unwrap(np.arctan2(xy[:,1],xy[:,0])))*180/np.pi
        seg=np.diff(c,axis=0);seglen=np.linalg.norm(seg,axis=1)
        angle=np.linalg.norm(np.diff(seg/seglen[:,None],axis=0),axis=1)
        radius=np.min((seglen[:-1]+seglen[1:])/np.maximum(2*angle,1e-9))
        stats.append([span,radius,seglen.sum()-490,np.min(np.linalg.norm(xy,axis=1))])
    t=np.array(stats)
    return np.round([t[:,0].max(),t[:,1].min(),t[:,2].max(),t[:,3].min(),*t[-1,:2]],2)
def scan(j):
    sign,delta=j
    qs=ref('wrist')[:53].copy();qs[:,5]*=sign
    name='test'+str(sign)+'_'+str(delta[0])+'_'+str(delta[1])
    run_path(name,turn(qs,delta,delta))
    return (sign,delta,metrics(name))
def search():
    pool=ProcessPoolExecutor(7)
    choices=[(s,(a,b)) for s in [1,-1] for a in [0,-30,-55,-75] for b in [-55,-30,0,30,55]]
    for sign,p,v in pool.map(scan,choices):print(sign,*p,*v,flush=True)
if __name__=='__main__':search()
```

### recover.py

```python
"""Compare wrist postures in the multi-joint reach, same point path."""
from chain import *
def alternative(scale):
    refpath=sequence()[690:769]
    y=refpath.copy()
    y[:,3:]=y[0,3:]+(y[:,3:]-y[0,3:])*np.array(scale)
    out=fit(y,refpath)
    err=max(np.linalg.norm(at(q)-at(p)) for q,p in zip(out,refpath))
    delta=max(np.degrees(Rotation.from_matrix(move(q)[6,:3,:3]@move(p)[6,:3,:3].T).magnitude()) for q,p in zip(out,refpath))
    assert err<1e-4 and abs(np.diff(out,axis=0)).max()<4
    return np.vstack([out,out[-2::-1]]),round(delta,2)
configs=[(1,1,.7),(.8,.8,1),(1,.8,1),(1,1,.85),(.9,.9,.9),(.7,1,1),(1,1,1),(.75,.75,.75)]
def check(i):
    name='recover'+str(i)
    path,delta=alternative(configs[i])
    run_path(name,path)
    t=measure(name)
    return i,configs[i],delta,metrics(name),round(abs(t).max(),2),round(t[-1],2)
if __name__=='__main__':
    with ProcessPoolExecutor(6) as pool:
        for r in pool.map(check,range(len(configs))):print(r,flush=True)
```

### report.py

```python
"""Aggregate from the solver and sampled audits, excluding any render interpolation."""
import csv
from fit import at
from twist import *
def report(k):
    data=np.load(P/(k+'.npz'))
    rows=json.loads((P/(k+'.json')).read_text())
    q=data['q']
    assert len(q)==len(rows)
    ab,cd,ef,*_=list(zip(*(a['segments'] for a in rows)))
    tw=measure(k)
    gap=P/(k+'.gap')
    if k in ('soft7','stiff7'):
        assert np.array_equal(q,np.load(P/'combined7.npz')['q'])
        gap=P/'combined7.gap'
    assert gap.exists()
    ref=dict(keep3='wrist',newBend='oldBend',controlBend='oldBend',
             combined0='chain',combined4='chain',combined7='chain').get(k)
    if ref:
        old=np.load(P/(ref+'.npz'))['q']
        error=max(np.linalg.norm(at(a)-at(b)) for a,b in zip(q,old))
        assert error<1e-4
        rot=max(np.degrees(Rotation.from_matrix(move(a)[6,:3,:3]@move(b)[6,:3,:3].T).magnitude()) for a,b in zip(q,old))
    return [k,len(q),sum(bool(a['rigid']) for a in rows),
            min(u[0] for u in json.loads(gap.read_text())['upper']) if gap.exists() else '',
            max(abs(tw)),tw[-1],max(a['sweep'] for a in ab),min(a['radius'] for a in ab),
            max(a['chord'] for a in ef),max(a['extra'] for a in cd),
            min(a['gap'] for s in [ab,cd,ef] for a in s),
            sum(any(r['pinch'] for r in a['segments']) for a in rows),
            min(a['cross'] for a in rows),ref or '',error if ref else '',rot if ref else '',
            int((data['iters'][:,0]>=640).sum())]
if __name__=='__main__':
    with open('checks.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('组别 样本数 刚体相交样本 手部至上臂最小mm AB方向差绝对峰值度 AB末帧方向差度 AB最大投影跨度度 AB最小弯曲半径mm EF最大直距mm CD最大长度偏差mm 活动段最小表面间距mm 双面夹线候选样本 非邻段最小间距mm 位姿对照组 参考点最大偏移mm 手部朝向最大差度 求解达上限段帧数'.split())
        for key in 'base base2 wrist keep3 fullCycle shortCycle shortPlain oldBend controlBend newBend chain combined0 combined4 combined7 soft7 stiff7'.split():
            w.writerow([round(float(t),5) if isinstance(t,float) else t for t in report(key)])
```

### rerun.py

```python
from recover import *
def entire(idx):
    name='combined'+str(idx)
    q=sequence()
    q[690:],delta=alternative(configs[idx])
    run_path(name,q)
    t=measure(name)
    return name,delta,metrics(name),round(abs(t).max(),2),round(t[-1],2)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        for r in pool.map(entire,[0,4,7]):print(r,flush=True)
```

### runv2.py

```python
from palm import *
from simulate import calc
def build():
    old=ref('elbow')
    paths={'elbowV':elbow_ik((-10,15,0),old),'elbowAlt':elbow_ik((-10,10,0),old)}
    # Matched start, positive roll, negative roll, return. Compare a second cycle.
    prior=np.load(P/'keep3.npz')['q']
    reverse=np.linspace(prior[-1],prior[0],53)[1:]
    paths['repeatV']=np.vstack([prior,reverse,prior[1:],reverse])
    jobs=[(k,s,.26) for k,s in paths.items()]
    for b,tag in [(.11,'soft'),(.62,'stiff')]:
        jobs.extend([('keep3'+tag,prior,b),('elbowV'+tag,paths['elbowV'],b)])
    with ProcessPoolExecutor(6) as pool:
        for data in pool.map(calc,jobs):print(data,flush=True)
if __name__=='__main__':build()
```

### screen.py

```python
from fit import *
trials=[((-12,-22),(-37,-15)),((-15,-24),(-40,-18)),((-12,-22),(-42,-22)),((-12,-22),(-46,-21)),((-10,-20),(-45,-16)),((-5,-21),(-30,-16)),((-10,-20),(-39,-16))]
def test_fit(i):
    k='keep'+str(i)
    old=ref('wrist')
    prop=turn(old,*trials[i])
    # Fit each pose independently, validate continuity before running an offline study.
    y=np.array([fit(t[None,:],r[None,:])[0] for t,r in zip(prop,old)])
    error=max(np.linalg.norm(at(q)-at(r)) for q,r in zip(old,y))
    jump=np.max(np.abs(np.diff(y,axis=0)))
    if error>1e-4 or jump>3:return (k,'drop',error,jump)
    run_path(k,y)
    return (k,error,jump,metrics(k))
if __name__=='__main__':
    with ProcessPoolExecutor(6) as pool:
        for data in pool.map(test_fit,range(len(trials))):print(data,flush=True)
```

### sensitivity.py

```python
from rerun import *
def sensitivity(job):
    k,b=job
    run_path(k,np.load(P/'combined7.npz')['q'],bend=b)
    x=measure(k)
    return k,metrics(k),max(abs(x)),x[-1]
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:
        for s in pool.map(sensitivity,[('soft7',.11),('stiff7',.62)]):print(s,flush=True)
```

### simulate.py

```python
from screen import *
def calc(data):
    k,qs,bend=data
    run_path(k,qs,bend)
    return k,metrics(k)
def extras():
    v=[('fold2',fold(ref('elbow'))),('base2',ref('base')),('reach2',ref('reach')),('roll2',ref('wrist')),('flex2',ref('tilt')),('raise2',ref('lift'))]
    with ProcessPoolExecutor(6) as pool:
        for data in pool.map(calc,[(k,s,.26) for k,s in v]):print(data,flush=True)
if __name__=='__main__':extras()
```

### slack.py

```python
"""Vary the free wrist segment only, keeping all other segment solutions."""
from sensitivity import *
def vary(job):
    case,w,L=job
    label=case+'_'+str(L)
    base=dict(np.load(P/(case+'.npz')))
    # The solver optimizes discrete spans independently. Reuse the other two.
    run_path(label,base['q'],bend=w,route=(float(L),))
    part=dict(np.load(P/(label+'.npz')))
    base['AB']=part['AB']
    base['iters'][::3]=part['iters']
    base['route'][0]=float(L)
    np.savez(P/(label+'.npz'),**base)
    t=measure(label)
    v=metrics(label)
    return label,round(max(abs(t)),1),round(t[-1],1),v[0],v[1],round(v[2]+490-L,2)
if __name__=='__main__':
    with ProcessPoolExecutor(6) as pool:
        for r in pool.map(vary,[(k,w,L) for L in (430,460,510) for k,w in [('soft7',.11),('combined7',.26),('stiff7',.62)]]):print(*r,flush=True)
```

### twist.py

```python
"""Rotation-minimizing transport of a notional stripe between clamped cable ends."""
from common import *
def mismatch(c,rot):
    # Vectorized minimum-angle rotation between successive discrete tangents.
    delta=np.diff(c,axis=1)
    t=delta/np.linalg.norm(delta,axis=2,keepdims=True)
    a=rot[:,6,:3,:3]@np.array(S['seat']['A'])[:3,2]
    b=rot[:,3,:3,:3]@np.array(S['seat']['B'])[:3,2]
    for i in range(t.shape[1]-1):
        u,v=t[:,i],t[:,i+1]
        k=np.cross(u,v)
        kv=np.cross(k,a)
        a=a+kv+np.cross(k,kv)/(1+(u*v).sum(1,keepdims=True))
    r=np.unwrap(np.arctan2((np.cross(a,b)*t[:,-1]).sum(1),(a*b).sum(1)))
    return np.degrees(r-r[0])
def measure(name):
    f=np.load(P/(name+'.npz'))
    return mismatch(f['AB'],np.array([move(q) for q in f['q']]))
if __name__=='__main__':
    for name in ['wrist','roll2','keep3','option5','repeatV','tilt','oldBend','newBend','reach2']:
        x=measure(name)
        print(name,np.round([x.min(),x.max(),x[-1],np.max(np.abs(np.diff(x)))],1))
```


## 十、BC-R1 旋转理线夹与三段扭转分配（2026-12-26）

openRobotWholeMachine / work/fr5-amazinghand-20261222 / 8592f1632f0cf7b37843c8f83cb05fd4836caa08。进入 outputs/2026-12-26-FR5-AmazingHand-六点理线夹/motion/swivel。视频完整解码 1401 帧，1600 × 900，24 fps。

### 试制件

- 单套 STEP 总装含 4 个打印件、2 颗简化螺钉和 2 枚螺母。单件分别为弧底座、上盖、下半转芯、有标记的上半转芯。两套合盘 STL为 8 个独立封闭实体，113.6 × 71.8 × 29 mm，未切片。上端凸缘、底座侧翼和横孔需在切片器中检查支撑，避免把支撑接触面放到滑动面上。
- B、C 分别从肘轴沿前臂向腕量 240、120 mm，复用 原夹座的 20 mm 软带和底弧 R41，按臂径 80 mm、底衬 1 mm 设计。槽口 22 × 4 mm，护套轴线距底弧中心接触面 22 mm。A、D、E、F 保持 V2 的位置。每套另配 M3×20 内六角圆柱头 2 颗，普通 M3 六角螺母 2 枚。模型假设头径 5.5、高 3、螺母对边 5.5、厚 2.4 mm。无止退结构，仅作断电样件试配。
- 转芯内孔 Ø13.6，外径 Ø20，座孔 Ø20.9，单边名义游隙 0.45 mm。两端凸缘外径 23.6 mm，内侧间距 24 mm，座宽 23 mm，居中时每端余 0.5 mm。实测护套外径若为 12 mm，内衬单边约有 0.8 mm 空间。内衬应与转芯一起转，不可伸入外侧滑动面。图中省略衬垫和螺纹，配色只区分零件。
- 试配先在桌面将两片半套包在线束外面，转芯置于座孔，凸缘在座孔外侧。底部放螺母，上盖放平，从上方穿螺钉，对称合拢至壳体贴合。检查半套错位、轴向窜出、凸缘刮蹭、转芯卡滞、线套打滑、紧固件松脱和衬垫挤压。轴套没有单独的键或锁扣，靠外壳包围、凸缘和内衬配合。未验证保持力、磨耗和耐久。
- 两根实际线束及接头均断开设备，另用样件观察纵向标线和夹座标记。先验证空载能转，再观察护套能否带动轴套、回中是否积扭和肘段是否受力。标线错位、护套压扁、关节夹线、插头受拉或紧固件松动时停止试配。保留两端应力释放，遵守现场设备 SOP。不得按模型参数直接运行实机或裁线。

### 仿真对照

|片段|工况|固定夹|只换 B|B 和 C 都可自由转动|
|---|---|---:|---:|---:|
|00:06|大幅转腕两轮|193.4°|161.7°|94.8°|
|00:17|大幅转腕，肘段 C–D 峰值|10.9°|10.9°|89.2°|
|00:28|优化后的连续动作|19.5°|16.3°|15.9°|
|00:41|同一连续动作，偏软假设|169.0°|141.3°|96.9°|

除肘段一行外，数据为腕段 A–B 相对起始状态的估算扭角绝对峰值。它反映几何方向差如何分配，无法换算成线芯应力、实际圈数或寿命。图中紫色标记是轴套相对外座的角度。各段极值可能出现在不同帧。

- 大幅转腕时双夹自由转动使腕段峰值低约 51%，同时肘段上升。三段中最大的单位长度扭角从约 41.7 降至 20.4°/100 mm。采用有阻力假设，腕段峰值回升至 117.3°。若转芯卡死，退回固定夹结果。优化动作的残余扭角从 7.2° 增至 11.1°，说明峰值降低不保证回中复位。
- 含大幅、小幅、组合、偏软、偏硬共 3375 个采样姿态，含重复位置。双夹旋转包络与异组刚体未检出相交，B 最近为 wrist2，约 22.2 mm，C 最近为 upperarm，约 58.8 mm。距前臂约 1 mm 供底衬，护套与裸孔最小估计约 0.75 mm，贴衬后可能接触。转芯每 5° 一次做网格间距检查，最小约 0.448 mm。未包含加工误差、偏心或变形。
- 扭转结果与刚体和护套间距均由程序计算。沿用 V2 已求得的中心线、弯曲权重与指形，不反向计算扭转引发的甩线、缠绕、侧移和插头载荷。已有的近腕段亚毫米擦碰风险仍在。B、C 与前臂同组，旋转外包络按半径 11.81 mm、长度 29 mm 的圆柱保守处理。近场护套至裸夹体间距以中心线采样点到网格的距离减 6 mm 估算，未做连续碰撞验证。

### 计算方法

A、D 固定，B、C 的转角分别为 b、c。先将截面标记沿 A–B 和 C–D 的离散折线作最小旋转传递，从两端方向差减去初值，得到 u 和 v。B–C 两端随同一连杆运动，初始方向差变化为零。三段的扭角为 u+b、c−b、v−c，总和恒为 u+v。假设护套与内衬无相对滑动，沿线扭转刚度相同，按夹口宽度近似扣除占用长度，三段有效长度 463.5、91、436.5 mm。为公平比较，各方案使用同一长度约定。

固定夹取 b=c=0。只转 B 时锁定 c。理想轴套通过最小化各段扭角平方除以两倍有效长度之和，求解准静态平衡。阻力组另加等效系数 0.05°/mm 乘两个转角相对上帧变化的绝对值之和，仅用于敏感度试验。没有根据实测标定静摩擦、起转力矩、线芯扭转刚度或夹紧力。

### 离线复现

先按上一版完成 JOB 和 ASSETS 数据准备，保留环境变量与依赖，另需 CadQuery 2.8。以下在本目录执行。视频沿用 FAIRINO FR5 与 Pollen Robotics 及贡献者的 AmazingHand 机械模型（CC BY 4.0），来源见原走线图。

```bash
export PYTHONPATH=..:../v2 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python cad.py
python fitcheck.py
python model.py
python verify.py
python animation.py proof
python animation.py movie
ffmpeg -v error -i BC-R1.mp4 -f null -
```

更换几何或线长后，需更新 V2 中心线、模型的有效长度、碰撞包络和片尾汇总。以上均为离线文件操作。

### animation.py

```python
"""Swivel R1 / silent engineering comparison, 24 fps."""
from display import *
import subprocess,sys
studio=Studio()
navy='#102a40';dark='#123957';grey='#425e74';aqua='#64e9cb';green='#007965';amber='#ab510e';purple='#62499e'
white='#ffffff';bg='#f1f6f9';line='#ccdae3'
@lru_cache(None)
def font(sz,b):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',sz,index=2)
def text(x,y,s,sz=21,c=navy,b=False,align='lm'):
    dr.text((x,y),s,font=font(sz,b),fill=c,anchor=align)
def box(x,y,w,h,c,r=0):
    dr.rounded_rectangle((x,y,x+w,y+h),r,fill=c)
def dot(x,y,r,c,w=2):
    dr.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=white,width=w)
def marker(x,y,s,dx,dy,c=dark):
    for color,width in [(white,6),(c,2)]:dr.line((x,y,x+dx,y+dy),color,width)
    dot(x,y,5,c);dot(x+dx,y+dy,18,c)
    text(x+dx,y+dy,s,21,white,True,'mm')
def begin(idx,title,desc,t):
    global dr,im
    im=Image.new('RGB',(1600,900),navy);dr=ImageDraw.Draw(im)
    text(37,47,'0'+str(idx+1)+'    /    '+title,35,white,True)
    text(1564,47,'FR5    ×    AmazingHand      /      BC-R1   旋转理线夹',23,aqua,True,'rm')
    text(35,783,desc,25,white,True)
    text(35,841,'线束外径 12 mm    ·    离线估算    ·    只分析扭转分配，未做实物验证',20,aqua)
    text(1564,841,'FAIRINO     /     AmazingHand   ·   Pollen Robotics   ·   CC BY 4.0',17,white,False,'rm')
    for i in range(6):
        box(32+i*257,877,248,6,'#36556c',2)
        if i<=idx:box(32+i*257,877,248*(1 if i<idx else t),6,aqua,2)
def panel(x,y,w,h,label,sub=''):
    box(x,y,w,h,white)
    text(x+20,y+29,label,23,dark,True)
    text(x+w-20,y+29,sub,19,grey,True,'rm')
def whole(x,y,w,h,key,i,mode,cam):
    pic,points=studio.full(key,i,mode,(w,h),cam)
    im.paste(pic,(x,y))
    for name,(u,v),dx,dy in zip('ABCD',points,[-37,-26,24,37],[30,-33,-33,20]):
        if 10<u<w-10 and 7<v<h-7:
            marker(x+u,y+v,name,dx if u>55 else 40,dy if v>55 and v<h-50 else (37 if v<=55 else -37),green if name in 'BC' else dark)
def zoom(x,y,w,h,angle):
    pic,pr=studio.macro(angle,(w,h),view=(.12,-1,.12),width=74)
    im.paste(pic,(x,y))
    for theta,col in [(0,grey),(angle,purple)]:
        pt=xyz(np.array([[0,-14.5,30.1],[0,-14.5,32.5],[0,-14.5,35.7]]),spin(theta))
        path=[(x+pr(p)[0],y+pr(p)[1]) for p in pt]
        dr.line(path,white,9)
        dr.line(path,col,5)
        dot(*path[1],7,col)
def intro(t):
    begin(0,'让护套转动，外座留在前臂上','B 和 C 用同款夹座，替换原来的固定夹。两片金色轴套包住护套，两端凸缘挡住轴向窜动。',t)
    panel(29,94,890,642,'安装位置','A 接侧盒     /     D 接上臂')
    whole(29,154,890,582,'fullCycle',0,'BC',([-160,-91,438],[-.41,-1,.32],878))
    sep=(1+np.cos(np.pi*np.clip((t-.29)/.43,0,1)))/2
    panel(934,94,636,642,'分体轴套','装配示意   ·   省略衬垫')
    pic,p=studio.macro(0,(636,510),sep,(.68,-1,.38),76+40*sep,hardware=sep<.001)
    im.paste(pic,(934,154))
    if sep>.96:
        for tag,pt,xx,yy in [('上盖',(14,0,52),1444,193),('转芯',(8,-11,35),1398,324),('弧底座',(11,-10,-4),1375,576)]:
            u,v=p(pt);a,b=934+u,154+v
            dr.line([a,b,xx,yy],dark,2);dot(a,b,5,dark)
            box(xx-3,yy-18,87,36,white,5);text(xx+38,yy,tag,20,navy,True,'mm')
    text(1252,701,'每处 4 个打印件，配 2 颗 M3×20 和 2 枚螺母',21,green,True,'mm')
    return im
def motion(sc,i,t):
    key=['','fullCycle','fullCycle','combined7','soft7'][sc]
    f,data=case(key);q=f['q'][i];v=data['BC'][i]
    title=['','只换 B，还是 B 和 C 一起换？','扭转从腕部转移到哪里？','小幅转腕、屈肘和组合回程','护套偏软时，再比较转动阻力'][sc]
    desc=['','左图是双旋转夹。右侧比较同一时刻三种装法，轴套越顺滑，腕部越容易把扭转分给后面两段。',
          '白线标记护套方向。腕段负担降低，前臂和肘段会分担扭转。橙色路径仍可能绕腕。','沿用上一版避碰动作。各组保持相同轨迹和手部朝向，只改变理线夹能否转动。',
          '同样的动作换成偏软护套，双旋转夹仍有明显残余扭转。转动阻力为假设值，尚未实测。'][sc]
    begin(sc,title,desc,t)
    first=sc in (1,2)
    panel(29,94,890,642,'双旋转夹   /   '+('大幅转腕' if first else '连续动作'),f'J6   {q[-1]:+.0f}°     ·     {i+1} / {len(f["q"])}')
    camera=([-160,-91,438],[-.41,-1,.32],878) if first else ([-80,-86,405],[-.27,-1,.36],1170)
    if sc==2:camera=([-175,-85,459],[-.74,-1,.59],842)
    whole(29,154,890,582,key,i,'BC',camera)
    panel(934,94,636,642,'B 夹放大   /   理想自由转动','灰色为起点，紫色跟着转芯')
    zoom(934,154,636,318,v[0])
    text(961,500,f'B 轴套   {v[0]:+.1f}°',23,purple,True)
    text(1544,500,f'C 轴套   {v[1]:+.1f}°',23,purple,True,'rm')
    dr.line([955,526,1550,526],line,2)
    text(959,551,'各段估算扭角绝对值' if sc==2 else '腕段 A–B 估算扭角绝对值',20,grey,True)
    text(1544,551,'当前值     /     已达峰值',18,grey,False,'rm')
    names=['固定夹','只换 B','B + C'] if sc!=4 else ['固定夹','有阻力','自由转动']
    if sc==2:names=['腕段 A–B','前臂 B–C','肘段 C–D']
    for j,(s,c) in enumerate(zip(names,[amber,grey,green])):
        y=594+51*j
        mode=['fixed','B' if sc!=4 else 'drag','BC'][j]
        values=abs(data[mode][:i+1,2] if sc!=2 else data['BC'][:i+1,2+j])
        text(958,y,s,20,c,True)
        x0=1080
        scale=100 if sc==2 else 25 if sc==3 else 200
        box(x0,y-6,238,12,'#e1ebf1',5)
        if values[-1]>.01:box(x0,y-6,238*min(1,values[-1]/scale),12,c,5)
        text(1543,y,f'{values[-1]:.1f}°   /   {values.max():.1f}°',21,c,True,'rm')
    return im
def end(t):
    begin(5,'结论  /  两个旋转夹能分担扭转，不能消除绕腕','优先验证轴套能否顺畅转动、回中是否积扭，并观察肘段是否被拧紧。不要按动画角度驱动实机。',t)
    panel(29,94,746,642,'结构参考','上盖与底座固定，金色转芯可转动')
    pic,_=studio.macro(0,(746,582),1,(.7,-1,.32),116)
    im.paste(pic,(29,154))
    panel(790,94,780,642,'腕段估算扭角峰值','单位为度   /   自由转动假设')
    for i,row in enumerate([['工况','固定','只换 B','B + C'],['大幅转腕','193.4','161.7','94.8'],['优化动作','19.5','16.3','15.9'],['偏软护套','169.0','141.3','96.9']]):
        y=200+i*77
        if not i%2:box(811,y-33,738,66,bg,5)
        for j,(x,txt) in enumerate(zip([832,1137,1320,1507],row)):
            text(x,y,txt,23 if not i else 27,green if j==3 else dark,True,'lm' if j==0 else 'rm')
    for j,s in enumerate(['B 和 C 各装一套，先保留原线长。','扭转会传向肘段，两端插头仍需卸力。','旋转夹没有改变线束中心线，仍需限制连续同向转腕。']):
        dot(837,543+64*j,6,green)
        text(861,543+64*j,s,23,navy)
    return im
if __name__=='__main__' and 'proof' in sys.argv:
    for i,pic in enumerate([intro(.1),motion(1,76,.4),motion(2,76,.4),motion(3,765,.7),motion(4,830,.97),end(1)]):
        pic.resize((880,495)).save(P/f'r{i}.png')

def encode():
    proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1600x900','-r','24','-i','-','-c:v','libx264','-threads','6','-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','BC-R1.mp4'],stdin=subprocess.PIPE)
    n=0
    def write(pic,repeat=1):
        nonlocal n
        buf=pic.tobytes()
        for _ in range(repeat):proc.stdin.write(buf)
        n+=repeat
    intro(.1).save('mount.png')
    for i in range(150):write(intro(i/149))
    for sc,stride in [(1,2),(2,2),(3,3),(4,4)]:
        print(sc,n/24,flush=True)
        stop=416 if sc<=2 else 846
        samples=sorted(set(range(0,stop+1,stride))|{stop}|({830} if sc==4 else set()))
        for i in samples:
            frame=motion(sc,i,i/stop)
            if sc==1 and i==284:frame.save('turn.png')
            if sc==2 and i==284:frame.save('spans.png')
            if sc==4 and i==830:frame.save('drag.png')
            write(frame,30 if (sc<3 and i==284) or (sc==4 and i==830) or (sc==3 and i==384) else 1)
        write(frame,19)
    print('end',n/24,flush=True)
    card=end(1);card.save('comparison.png');write(card,144)
    proc.stdin.close();assert proc.wait()==0
    print(n/24,n)
if __name__=='__main__' and 'movie' in sys.argv:encode()
```

### cad.py

```python
"""B/C coaxial split swivel. Seat in original coordinates, millimetres."""
import cadquery as cq
import numpy as np
import trimesh,json
from pathlib import Path
V=cq.Vector
def box(x,y,z,w,d,h,r=0):
    p=cq.Workplane('XY').box(w,d,h,centered=(True,True,False))
    if r:p=p.edges('|Z').fillet(r)
    return p.translate((x,y,z))
def along(r,y=-25,d=50,z=22):
    return cq.Workplane(obj=cq.Solid.makeCylinder(r,d,V(0,y,z),V(0,1,0)))
def vertical(x,z,r,h):
    return cq.Workplane('XY',origin=(x,0,z)).circle(r).extrude(h)
def build():
    base=box(0,0,-4,26,28,13,1).cut(along(41,z=-41))
    base=base.cut(box(0,0,2.6,40,22,4).edges('|X').fillet(.65))
    base=base.edges().fillet(.32)
    foot=base.union(box(0,0,8.4,25.5,23,4.7,1))
    bore=along(10.45)
    foot=foot.union(box(0,0,12,42,23,10,3)).cut(bore)
    lid=box(0,0,22,42,23,13.8,3).edges('>Z').fillet(1.2).cut(bore)
    fast=[]
    for x in [-16.5,16.5]:
        through=vertical(x,8,1.8,35)
        hexcut=cq.Workplane('XY',origin=(x,0,11)).polygon(6,6.1,circumscribed=True).extrude(3.7)
        foot=foot.cut(through).cut(hexcut)
        lid=lid.cut(through).cut(vertical(x,31,3.5,9))
        nut=cq.Workplane('XY',origin=(x,0,12.3)).polygon(6,5.5,circumscribed=True).extrude(2.4).cut(vertical(x,11,1.54,5))
        bolt=vertical(x,11,1.5,20).union(vertical(x,31,2.75,3)).cut(cq.Workplane('XY',origin=(x,0,32.5)).polygon(6,2.5,circumscribed=True).extrude(2))
        fast.extend([nut,bolt])
    bush=along(10,-12,24).union(along(11.8,-14.5,2.5)).union(along(11.8,12,2.5)).cut(along(6.8))
    bush=bush.edges('%CIRCLE').filter(lambda e:abs(e.Center().y)>14).fillet(.65)
    # Shallow index on one half of both end faces, clear of the bearing.
    for y in [-14.5,14.5]:
        bush=bush.cut(box(0,y,29.9,1.5,1,2.8))
    low=bush.intersect(box(0,0,0,40,40,22))
    high=bush.intersect(box(0,0,22,40,40,20))
    return dict(base=foot,cap=lid,lower=low,upper=high,hardware=cq.Workplane(obj=cq.Compound.makeCompound([a.val() for a in fast])))
def dump():
    parts=build()
    paths={};arr={};data={}
    colors=['194b68','147f89','d68513','ffbc38','96a7b5']
    assembly=cq.Assembly(name='BC-R1')
    for (k,p),c in zip(parts.items(),colors):
        assert p.val().isValid()
        assembly.add(p,name=k,color=cq.Color(*[int(c[i:i+2],16)/255 for i in (0,2,4)]))
        tmp=Path('hardware-preview.stl') if k=='hardware' else Path(k+'.stl')
        p.val().exportStl(str(tmp),tolerance=.02,angularTolerance=.085,relative=False)
        m=trimesh.load_mesh(tmp)
        assert m.is_volume and abs(m.volume/p.val().Volume()-1)<.002
        arr[k]=m.triangles.reshape(-1,3)
        if k=='hardware':tmp.unlink();continue
        assert len(m.split())==1
        data[k]=dict(dimensions=m.extents.round(3).tolist(),volume=round(m.volume,2))
        # Individual STLs and full plate stand on an axial end.
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
        m.apply_translation(-m.bounds[0]);m.export(tmp)
        paths[k]=m
    assembly.export('BC-R1.step')
    p=Path('BC-R1.step')
    p.write_text(''.join(s.rstrip()+'\n' for s in p.read_text().splitlines()))
    read=cq.importers.importStep(str(p))
    assert len(read.solids().vals())==8 and all(s.isValid() for s in read.solids().vals())
    for i,(k,v) in enumerate(parts.items()):
        for l,w in list(parts.items())[i+1:]:
            assert v.val().intersect(w.val()).Volume()<1e-5,(k,l)
    plate=[]
    for x in [0,60]:
        for k,(dx,dy) in zip(paths,[(0,0),(0,35),(0,60),(30,60)]):
            plate.append(paths[k].copy().apply_translation([x+dx,dy,0]))
    m=trimesh.util.concatenate(plate)
    assert m.is_volume and len(m.split())==8
    m.export('BC-R1-x2.stl')
    np.savez(Path(__import__('os').environ['JOB'])/'swivel.npz',**arr)
    print(data,m.extents)
if __name__=='__main__':dump()
```

### display.py

```python
"""Offscreen rendering of CAD and transported nodes. Purely illustrative colors."""
import viewport as vp
from model import *
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
def trans(z):
    a=np.eye(4);a[2,3]=z;return a
def spin(deg):
    a=np.eye(4);a[:3,:3]=Rotation.from_euler('y',deg,degrees=True).as_matrix()
    return trans(22)@a@trans(-22)
@lru_cache(None)
def reference(key):
    f=case(key)[0]
    t=vp.unit(np.diff(f['AB'][0],axis=0))
    m=move(f['q'][0])
    a=m[6,:3,:3]@np.array(S['seat']['A'])[:3,2]
    b=m[3,:3,:3]@np.array(S['seat']['B'])[:3,2]
    for u,v in zip(t,t[1:]):
        k=np.cross(u,v);z=np.cross(k,a)
        a+=z+np.cross(k,z)/(1+u@v)
    return np.degrees(np.arctan2(np.cross(a,b)@t[-1],a@b))
@lru_cache(None)
def case(key):
    return dict(np.load(P/(key+'.npz'))),dict(np.load(P/(key+'_sw.npz')))
def ribbon(points,normal,theta):
    # Lay down a thin stripe, with the prescribed net twist about the polyline.
    d=np.diff(points,axis=0)
    t=vp.unit(d)
    n=normal.copy()
    normals=[n]
    for a,b in zip(t,t[1:]):
        k=np.cross(a,b);v=np.cross(k,n)
        n=n+v+np.cross(k,v)/(1+a@b)
        normals.append(n)
    normals=np.vstack([normals,n])
    tang=vp.unit(np.vstack([t[0],t[1:]+t[:-1],t[-1]]))
    norms=vp.unit(normals-tang*(normals*tang).sum(1,keepdims=True))
    ss=np.r_[0,np.linalg.norm(d,axis=1).cumsum()]
    s=np.linspace(0,ss[-1],120)
    f=CubicSpline(ss,points);a=vp.unit(f(s,1))
    b=CubicSpline(ss,norms)(s)
    b=vp.unit(b-a*(a*b).sum(1,keepdims=True))
    angle=np.deg2rad(theta)*np.clip((s-14)/(s[-1]-28),0,1)
    r=b*np.cos(angle[:,None])+np.cross(a,b)*np.sin(angle[:,None])
    return f(s)+r*6
class Studio(vp.GL):
    def __init__(self):
        super().__init__()
        self.orig=self.objs.copy();self.w=self.wires.copy()
        vp.colors.update(base='164564',cap='007c83',upper='ffc13d',lower='c87811',hardware='9cacbd',mark='fffbed')
        self.parts=[]
        for i,(k,v) in enumerate(np.load(P/'swivel.npz').items()):
            arr=vp.make_geom(v)
            va=self.ctx.simple_vertex_array(self.prog,self.ctx.buffer(arr),'a','b')
            self.parts.append((k,va))
            for j in (0,1):vp.owner[k+str(j)]=8+j*5+i
        self.strip=[]
        for i in range(3):
            buf=self.ctx.buffer(reserve=119*14*6*6*4,dynamic=True)
            self.strip.append((buf,self.ctx.simple_vertex_array(self.prog,buf,'a','b')))
            vp.owner['stripe'+str(i)]=18
    def set_parts(self,m,mode,turn,sep=0,local=False):
        self.mats=list(m)
        for j,key in enumerate('BC'):
            pose=np.eye(4) if local else m[3]@np.array(S['seat'][key])
            for k,va in self.parts:
                name=k+str(j)
                delta={'base':-19,'lower':-8,'upper':8,'cap':20,'hardware':0}[k]*sep
                t=spin(turn[j]) if k in ('upper','lower') else np.eye(4)
                self.mats.append(pose@trans(delta)@t)
                if local and (j or k=='hardware' and sep>0):continue
                if not local and key not in mode:continue
                self.objs.append((name,k,va))
        self.mats.append(np.eye(4))
    def macro(self,turn,size,sep=0,view=(.32,-1,.28),width=69,hardware=True):
        self.objs=[];self.wires=self.w[:1]
        self.wires[0][0].write(vp.tube(np.array([[0,-220,22],[0,220,22]])))
        self.active=0;self.red=False
        self.set_parts(np.tile(np.eye(4),(8,1,1)),'BC',[turn,0],sep,True)
        if not hardware:self.objs=[x for x in self.objs if x[1]!='hardware']
        self.strip[0][0].write(vp.tube(xyz(np.array([[0,-220,28],[0,220,28]]),spin(turn)),1.0))
        self.objs.append(('stripe0','mark',self.strip[0][1]))
        return self.draw(size,([0,0,19],view,width))
    def full(self,key,i,mode,size,cam):
        f,d=case(key);r=d[mode][i];theta=r[2:5]
        choices='BC' if mode=='drag' else mode
        self.objs=[(a,b,v) for a,b,v in self.orig if not(a in choices and b in ('Saddle','Tie'))]
        self.wires=self.w
        m=move(f['q'][i])
        curves=[f[k][i] for k in pairs]
        for j in [0,1]:curves.append(np.array([curves[j][-1],curves[j+1][0]]))
        self.update(m,curves,f['points'][5,0]-222,-1,False)
        self.set_parts(m,choices,r[:2])
        for j,(k,x) in enumerate(zip('ABC',[curves[0],curves[3],curves[1]])):
            a=m[fixed[j]]@np.array(S['seat'][k])@spin([reference(key),r[0],r[1]][j])
            stripe=ribbon(x,a[:3,2],theta[j])
            self.strip[j][0].write(vp.tube(stripe,1.25))
            self.objs.append(('stripe'+str(j),'mark',self.strip[j][1]))
        pic,proj=self.draw(size,cam,True)
        return pic,[proj(p) for p in [curves[0][0],curves[0][-1],curves[1][0],curves[1][-1]]]
```

### fitcheck.py

```python
"""Sweep the nominal split journal in the actual housing meshes."""
from details import body
from model import *
import fcl
import trimesh
a=np.load(P/'swivel.npz')
rot=body(np.vstack([a[k] for k in ['lower','upper']]))
station=body(np.vstack([a[k] for k in ['base','cap','hardware']]))
r=[]
for angle in range(0,360,5):
    R=Rotation.from_euler('y',angle,degrees=True).as_matrix()
    ctr=np.array([0.,0.,22.])
    rot.setTransform(fcl.Transform(R,ctr-R@ctr))
    d=fcl.distance(rot,station,fcl.DistanceRequest(),fcl.DistanceResult())
    assert d>.44
    r.append(d)
plate=trimesh.load_mesh('BC-R1-x2.stl')
shells=plate.split(only_watertight=False)
assert len(shells)==8 and all(x.is_volume for x in shells)
assert all(abs(x.bounds[0,2])<.001 for x in shells)
print('degrees step=5, min nominal radial clearance',min(r),'plate',plate.extents)
```

### model.py

```python
"""Offline torsional equilibrium of three serial spans. Absolute units mm, degrees."""
from common import *
import csv
cases=['fullCycle','shortCycle','combined7','soft7','stiff7']
def mis(c,m,i,j):
    # Actual segment tangents and frame directions at the guide ends.
    v=np.diff(c,axis=1)
    t=v/np.linalg.norm(v,axis=2,keepdims=True)
    a=m[:,fixed[i],:3,:3]@np.array(S['seat']['ABCDEF'[i]])[:3,2]
    b=m[:,fixed[j],:3,:3]@np.array(S['seat']['ABCDEF'[j]])[:3,2]
    assert max(abs((a*t[:,0]).sum(1)))<1e-5 and max(abs((b*t[:,-1]).sum(1)))<1e-5
    for n in range(t.shape[1]-1):
        x,y=t[:,n],t[:,n+1]
        k=np.cross(x,y);v=np.cross(k,a)
        a=a+v+np.cross(k,v)/(1+(x*y).sum(1,keepdims=True))
    w=np.unwrap(np.arctan2((np.cross(a,b)*t[:,-1]).sum(1),(a*b).sum(1)))
    return np.degrees(w-w[0])
# Coil twist relative to the reference pose. Coil orientation increases around +Y.
D=np.array([[1.,0.],[-1.,1.],[0.,-1.]])
# Free lengths subtract approx. half contact width at each clamp.
L=np.array([490.-12-14.5,120.-29.,465.-14.5-14.])
def calc(k):
    f=np.load(P/(k+'.npz'))
    m=np.array([move(q) for q in f['q']])
    r=np.column_stack([mis(f['AB'],m,0,1),np.zeros(len(m)),mis(f['CD'],m,2,3)])
    # Minimize torsional strain energy sum(theta^2/L) with optional dry drag.
    out={'raw':r}
    for label,n,drag in [('fixed',0,0),('B',1,0),('BC',2,0),('drag',2,.05)]:
        z=np.zeros(2);sol=[]
        for row in r:
            last=z.copy()
            for iteration in range(150):
                prev=z.copy()
                for i in range(n):
                    u=D[:,i];h=(u*u/L).sum()
                    g=(u*(row+D@z)/L).sum()
                    dx=z[i]-g/h-last[i]
                    z[i]=last[i]+np.sign(dx)*max(0.,abs(dx)-drag/h)
                if np.max(abs(prev-z))<1e-9:break
            sol.append(z.copy())
        turn=np.array(sol);tw=r+turn@D.T
        assert np.allclose(r.sum(1),tw.sum(1))
        if n and not drag:assert np.max(abs((tw/L)@D[:,:n]))<1e-7
        out[label]=np.column_stack([turn,tw,tw/L*100])
    np.savez(P/(k+'_sw.npz'),**out)
    return out
if __name__=='__main__':
    with open('comparison.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('动作 夹座 帧数 B转幅峰值度 C转幅峰值度 AB峰值度 BC峰值度 CD峰值度 AB每100mm峰值度 BC每100mm峰值度 CD每100mm峰值度 三段每100mm最大值度 末帧AB度'.split())
        for name in cases:
            for mode,v in calc(name).items():
                if mode=='raw':continue
                w.writerow([name,mode,len(v),*np.max(abs(v),axis=0).round(2),round(abs(v[:,5:]).max(),2),round(v[-1,2],2)])
```

### verify.py

```python
"""Rigid clearance of both new guides using their full rotational envelopes."""
from model import *
from details import body
from field import mesh,tree
import fcl
from concurrent.futures import ProcessPoolExecutor
def evaluate(name):
    f=np.load(P/(name+'.npz'))
    data=np.load(P/'swivel.npz')
    box=np.vstack(list(data.values()))
    # Complete rotor outer surface is bounded by the 23.6 mm flange sweep.
    from trimesh.creation import cylinder
    env=cylinder(radius=11.81,height=29,sections=128).triangles.reshape(-1,3)[:,[0,2,1]]+[0,0,22]
    geom=np.vstack([box,env])
    seat=np.array([S['seat'][k] for k in 'BC'])
    mm=np.array([move(q) for q in f['q']])
    parts=names+list('ADEF')+['desk','tail']
    sizes={k:mesh(k) for k in parts}
    objects={k:body(v) for k,v in sizes.items()}
    def placed(obj,m):
        obj.setTransform(fcl.Transform(m[:3,:3],m[:3,3]))
        return obj
    rows=[]
    tr,v,faces=tree(box)
    for a,k in enumerate('BC'):
        # Both supports are on the same forearm, use a consistent local frame.
        v0=xyz(geom,seat[a]);obj=body(v0)
        center=v0.mean(0);r=np.linalg.norm(v0-center,axis=1).max()
        inv=np.linalg.inv(mm[:,3])
        best=1e6;hit='';moving=1e6;other=''
        for key,x in sizes.items():
            trans=mm[:,owner[key]].copy()
            if key in ['F','tail']:trans[:,:3,3]+=f['points'][-1]-ps[-1]
            rel=inv@trans
            if owner[key]==3:rel=rel[:1]
            test=(center-rel[:,:3,3])[:,None,:]@rel[:,:3,:3]
            lo=np.linalg.norm((np.maximum(test-x.max(0),0)+np.maximum(x.min(0)-test,0))[:,0],axis=1)-r
            for i in np.argsort(lo):
                if lo[i]>(best if owner[key]==3 else moving):break
                d=fcl.distance(obj,placed(objects[key],rel[i]),fcl.DistanceRequest(),fcl.DistanceResult())
                if d<best:best=d;hit=key
                if owner[key]!=3 and d<moving:moving=d;other=key
        trans=np.linalg.inv(seat[a])@inv
        cablemin=1e6
        for key in pairs:
            x=f[key]
            # Spatial sampling, outside first 16 mm of the intended bore.
            x=np.stack([resample(z,301) for z in x])
            local=(x@np.swapaxes(trans[:,:3,:3],1,2))+trans[:,None,:3,3]
            near=local[np.linalg.norm(local-[0,0,22],axis=2)<65]
            if len(near):
                d=tr.squared_distance(v,faces,near)[0]
                cablemin=min(cablemin,float(np.sqrt(d.min())-6))
        rows.append([name,k,hit,round(best,3),other,round(moving,3),round(cablemin,3)])
    return rows
if __name__=='__main__':
    with open('clearance.csv','w',encoding='utf-8-sig',newline='') as f, ProcessPoolExecutor(4) as pool:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['分组','位置','最近刚体','外壳与旋转包络至刚体mm','最近异组刚体','异组刚体间距mm','近场护套至裸夹体mm'])
        for r in pool.map(evaluate,cases):
            print(r,flush=True);w.writerows(r)
```


## 十一、BC-R1 单套合盘（2026-12-26）

openRobotWholeMachine / work/fr5-amazinghand-20261222 / aecb5f4f3f380c9b8d42d2aa2232bb0fd5e8699c。进入 outputs/2026-12-26-FR5-AmazingHand-六点理线夹/motion/swivel/print-one。

切片包 · 单套 STL · 实际首层路径 · 装配与零件 · 登记草稿

弧底座、上盖、上半及下半转芯各一件，共 4 件，1 盘，仅够 B 或 C 一处。A1，0.4 mm 喷嘴，外置 INFINITRI PLA+，纹理 PEI，220 / 60 ℃。首层 0.20 mm，12 / 15 mm/s，后续 0.16 mm，4 圈墙，20% Gyroid，外沿 5 mm，仅热床自动普通支撑。

**总估时 2 小时 5 分 4 秒，26.66 g（8.94 m，含支撑等）。** G-code 头部模型打印时间为 1 小时 58 分 28 秒，另计准备等时间。未向打印机上传或启动。仅保留最终切片。

- 竖放初稿的转芯上凸缘在 26.60 mm 处形成悬空路径。终稿改为两半转芯沿剖分面平放，支撑在内孔下，保留轴套外侧的滑动面。底座两翼下也有支撑。相较初稿增加 7 分 44 秒及 0.75 g。打印后清除支撑、外沿和毛刺，检查内槽、转芯接合面、两侧凸缘与穿带孔。先断电桌面试配。
- 校验依据压缩包回读的单盘 G-code。核对压缩包完整性、内部校验码、203 个层高位置（含独立支撑层）、路径边界、4 个零件的外沿、穿带孔中段和半套槽内模型路径。切片器离屏渲染缺少 OSMesa，另按实际首层生成路径图。脚本不能验证实际附着、拆支撑效果或转动阻力。
- 夹具按套好两根线后的束径约 12 mm 设计，转芯裸孔为 13.6 mm。标称 Φ13 mm 的护线管需核对标称口径和装入线后的外径。若装线后外径恰为 13 mm，单边仅余 0.3 mm，不能按原 0.8 mm 假设选内衬。先用软绳模拟腕、肘、肩活动弯，按实物复核两端尾线，不照图裁线。

### 复现

使用上级 CAD 单件 STL 与六夹座目录的 machine.json 和 filament.json。需要 Bambu Studio 02.08.02.61、Python、NumPy、trimesh、matplotlib、Noto Sans CJK。以下命令在本目录运行，会覆盖同名切片，请先另存。

```bash
bash slice.sh
python review.py
```

参数或版本变化时需重新核对时间、层数与路径规则。

### prepare.py

```python
"""One BC-R1 set, millimetres, split faces down on both rotor halves."""
from pathlib import Path
import trimesh,numpy as np,json
parts=[]; bounds={}
for name,x,y in [('base',-32,-20),('cap',32,-20),('lower',-30,22),('upper',30,22)]:
    p=trimesh.load_mesh('../'+name+'.stl')
    assert p.is_volume and len(p.split())==1
    if name in ('lower','upper'):
        p.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2 if name=='upper' else np.pi/2,[1,0,0]))
    p.apply_translation([x,y,0]-np.r_[p.bounds.mean(0)[:2],p.bounds[0,2]])
    parts.append(p)
    bounds[name]=p.bounds.round(4).tolist()
plate=trimesh.util.concatenate(parts)
plate.export('BC-R1-x1.stl')
assert len(trimesh.load_mesh('BC-R1-x1.stl').split(only_watertight=False))==4
Path('layout.json').write_text(json.dumps(bounds,indent=2)+'\n')
settings=json.loads(Path('../../../process.json').read_text())
settings.update(layer_height='0.16',enable_support='1',support_type='normal(auto)',support_on_build_plate_only='1',support_threshold_angle='30',support_top_z_distance='0.2',support_object_xy_distance='0.40',brim_width='5')
Path('process.json').write_text(json.dumps(settings,indent=2,ensure_ascii=False)+'\n')
```

### slice.sh

```bash
#!/bin/bash
set -eu
cd "$(dirname "$0")"
python prepare.py
bambu-studio --load-settings "../../../machine.json;process.json" --load-filaments ../../../filament.json --orient 0 --arrange 1 --slice 0 --outputdir . --export-3mf FR5_AH_BC-R1_x1_A1_PLAplus_20261226_v1.gcode.3mf BC-R1-x1.stl >slice.log 2>&1
head -14 plate_1.gcode
```

### review.py

```python
"""Check archived A1 toolpaths against the four part footprints."""
from pathlib import Path
import hashlib
import json
import re
import zipfile
from collections import Counter
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

root = Path(__file__).resolve().parent
file = next(root.glob('FR5_AH_BC-R1*.gcode.3mf'))
with zipfile.ZipFile(file) as z:
    assert z.testzip() is None
    plates = [n for n in z.namelist() if n.endswith('.gcode')]
    assert plates == ['Metadata/plate_1.gcode']
    raw = z.read(plates[0])
    assert hashlib.md5(raw).hexdigest() == z.read(plates[0]+'.md5').decode().strip().lower()
    meta = json.loads(z.read('Metadata/plate_1.json'))
    heights = [float(v) for v in re.findall(r'^; Z_HEIGHT: (.+)$',raw.decode(),re.M)]
    gcode = raw.decode()
    x = y = e = 0.0
    relative_e = False
    absolute_xyz = True
    layer = -1
    feature = 'Custom'
    speed = 0.0
    paths = {}
    speeds = []
    for line in gcode.splitlines():
        if line.startswith('; CHANGE_LAYER'):
            layer += 1
            paths[layer] = []
        if line.startswith('; FEATURE: '):
            feature = line.split(': ', 1)[1]
        cmd = line.split(';', 1)[0].strip()
        if cmd == 'M83': relative_e = True
        if cmd == 'M82': relative_e = False
        if cmd == 'G90': absolute_xyz = True
        if cmd == 'G91': absolute_xyz = False
        match = re.match(r'^(G0|G1|G2|G3|G92)\b(.*)', cmd)
        if not match: continue
        kind, tail = match.groups()
        v = {a: float(b) for a, b in re.findall(r'([XYEF])\s*([-+]?(?:\d*\.\d+|\d+))', tail)}
        if kind == 'G92':
            if 'E' in v: e = v['E']
            continue
        nx = (v['X'] if absolute_xyz else x + v['X']) if 'X' in v else x
        ny = (v['Y'] if absolute_xyz else y + v['Y']) if 'Y' in v else y
        de = v.get('E', 0) if relative_e else v.get('E', e) - e
        speed = v.get('F', speed)
        if layer >= 0 and de > 0 and np.hypot(nx - x, ny - y) > .00001 and feature != 'Custom':
            assert kind == 'G1', 'Arc fitting was disabled for exact segment rendering'
            assert 0 <= min(x, nx) <= max(x, nx) <= 256
            assert 0 <= min(y, ny) <= max(y, ny) <= 256
            paths[layer].append(((x, y), (nx, ny), feature))
            if layer==0: speeds.append((feature,speed / 60))
        x, y = nx, ny
        if 'E' in v: e = e + v['E'] if relative_e else v['E']
layout=json.loads((root/'layout.json').read_text())
rect=np.array(list(layout.values()))[:,:,:2]
shift=128-(rect[:,0].min(0)+rect[:,1].max(0))/2
rect+=shift
z=np.array(heights)
assert len(paths)==len(z)==203
assert np.all(np.diff(z)>0) and z[0]==.2 and abs(z[-1]-28)<.1
assert not meta['is_seq_print'] and abs(meta['nozzle_diameter']-.4)<1e-4
for setting in ('curr_bed_type = Textured PEI Plate','brim_type = outer_only','brim_width = 5',
                'enable_support = 1','support_on_build_plate_only = 1','wall_loops = 4',
                'sparse_infill_density = 20%','textured_plate_temp = 60','nozzle_temperature = 220',
                'layer_height = 0.16','printer_model = Bambu Lab A1','filament_vendor = INFINITRI'):
    assert '; '+setting+'\n' in gcode,setting
assert max(v for f,v in speeds)<=15.01
summary=json.loads((root/'result.json').read_text())
assert summary['return_code']==0 and len(summary['sliced_plates'])==1
plate=summary['sliced_plates'][0]
assert not plate['warning_message']
from matplotlib.font_manager import FontProperties
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
fig,ax=plt.subplots(figsize=(10,7.4))
ax.axis('off')
ax.set(aspect='equal',xlim=(64,192),ylim=(81,179))
labels=['01   弧底座','02   上盖','03   下半转芯','04   上半转芯']
counts=[Counter() for _ in rect]
for layer,segments in paths.items():
    lines=np.array([p[:2] for p in segments])
    found=np.zeros(len(lines),dtype=int)
    brim=np.array([p[2]=='Brim' for p in segments])
    support=np.array([p[2].startswith('Support') for p in segments])
    model=~(brim|support)
    for i,(lo,hi) in enumerate(rect):
        inside=((lines>=lo-8.5)&(lines<=hi+8.5)).all(axis=(1,2))
        found+=inside
        area=lines[inside&model]
        if len(area):
            assert ((area>=lo-.22)&(area<=hi+.22)).all()
            counts[i]['model']+=1
        if any(inside&support):counts[i]['support']+=1
        if layer==0:
            assert any(inside&brim) and len(area)
            for typ,col in [(brim,'#a6c1d5'),(support,'#d77619'),(model,'#145175' if i<2 else '#007560')]:
                ax.add_collection(LineCollection(lines[inside&typ],colors=col,linewidths=1.75))
            ax.text((lo[0]+hi[0])/2,hi[1]+7,labels[i],fontproperties=font,fontsize=14,ha='center',color='#153752')
        if i in (2,3) and z[layer]<5.7 and len(area):
            dx=area[:,:,0]-(lo[0]+hi[0])/2
            assert (dx[:,0]*dx[:,1]>0).all() and np.min(abs(dx))>3.0
        if i==0 and 3.6<z[layer]<24 and len(area):
            # Projected 20 mm band tunnel, h=2.6..6.6 above saddle datum.
            dy=area[:,:,1]-(hi[1]-1.994-4.6)
            assert (dy[:,0]*dy[:,1]>0).all() and np.min(abs(dy))>1.65
    assert (found==1).all(),layer
assert all(0.16*(q['model']-1)+.2>layout[k][1][2]-.18 for q,k in zip(counts,layout))
assert counts[0]['support'] and counts[2]['support'] and counts[3]['support']
ax.text(128,83,'BC-R1    /    A1      ·      1 套 4 件      ·      橙色为支撑，浅蓝为外沿',ha='center',fontproperties=font,fontsize=13,color='#143854')
fig.savefig(root/'paths.png',dpi=150,bbox_inches='tight',pad_inches=.1)
check=dict(file=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
    gcode_sha256=hashlib.sha256(raw).hexdigest(),layers=len(paths),parts=4,
    paths_per_part=dict(zip(layout,counts)),inside_bed=True,brim_all=True,
    first_layer_max_mm_s=max(v for f,v in speeds),time=re.search('total estimated time: (.*)',gcode)[1],
    grams=float(re.search(r'total filament weight .* : (.*)',gcode)[1]))
assert round(plate['total_predication'])==7504 and abs(check['grams']-plate['filaments'][0]['total_used_g'])<.01
(root/'check.json').write_text(json.dumps(check,indent=2)+'\n')
print(check)
```

## 十二、双旋转夹 A–F 实装辨认与混合排版（2026-12-26）

- 机械臂支座合计 12 件。A 侧盒夹条 1 件，B、C 各 4 件，用上一节的平放转芯版，D、E 为刻 90 的上臂夹各 1 件，F 桌边压板 1 件。B、C 取代原刻 80 的固定座。各用两颗 M3×20、两枚普通螺母，转芯两端凸缘在外。A 原 M3×40 换两颗 M3×45。B–E 穿 20 mm 宽带，A、D、E、F 穿 10 mm 窄带。开口护套装线后若外径 13 mm，每侧与转芯裸孔只余 0.3 mm，1 mm 衬主要用在底弧，不能照搬到转芯。
- 安装图及复现脚本取 openRobotWholeMachine 的 31a0379，进入 outputs/2026-12-26-FR5-AmazingHand-六点理线夹，按 mount-r1/README.md 重建。图中夹点与实物臂径待核，先断电静态试装。腕外、肘背、肩外分段留弯，B、C 上方不跨绑。
- 与三组桌面样件合排后共 21 件。为隔离个人资料，完整包只留于本机 ~/Documents/Codex/2026-12-26/FR5-AF-Desk21。复现时复制到新目录，保留 sources、machine.json、filament.json、process.json，依次运行下列命令。原始 STL 通过各部件包围盒与布局记录对应，保留方向和比例。首层 12/15 mm/s、0.20 mm 等层高、4 圈墙、20% Gyroid、3 mm 外沿、仅热床普通支撑。实际路径图由 G-code 生成。一个对象包含 21 个独立封闭实体。逐件统计出料层，检查支撑、孔槽、热床边界及外沿净距。150 层，7 小时 51 分钟，126.55 g，42.43 m。实际量与时间另记。

```bash
python3 prepare.py
bash slice.sh
python3 review.py
```

## 十三、混合盘局部补件（2026-12-27）

- 用原 G-code 首层和取件前的全盘照按前后方向核对。B 两半转芯与 D、E 上臂固定座为空。V2.0 右弧、V2.2 两弧及台座受废丝影响，V2.3 左弧形状可疑，保守补 1 件。同版弧件可互换。补打数与报废数分开。机器人项目工作分支 3d8b3b6 的六点夹目录中，`repair-bde-1227` 仅有 4 件模型、参数和脚本。混合盘在本机 `~/Documents/Codex/2026-12-27/FR5-AF-Repair9`，该合盘后续已暂停，按下方更新执行。
- 直接沿用 V2.2 中段朝下的打印姿态，背靠支撑的插片悬空，模型首层面积仅约 24.50 mm²，实际路径没有单件外沿。绕 Y 轴转 180° 后两个平插片接触热床，单件模型首层面积 83.79 mm²。装配时中段仍要朝下。保持其他零件方向与所有尺寸不变，9 个独立对象、外沿 8 mm、间隙 0.08 mm、首层 10 / 12 mm/s，喷嘴 220 ℃、纹理 PEI 60 ℃。包内 154 个层高位置，首层均有外沿，含支撑与外沿的路径包围盒最小间距约 9.54 mm，离边至少 13.58 mm。未实打。
- 复制补打目录后执行以下命令。旧盘位置图还需要同目录树的上一日归档。以 G-code 校验结果为准，保留本盘单独的现场确认。实际时间和用料待现场核实。

```bash
bash slice.sh
python3 review.py
python3 compare.py
```

- 2026-12-27 后续安排。因另一项目结构待修改，暂停九件混合盘。当前候选盘改回 `FR5-AF-Repair4`，只补 B 转芯上、下半及 D、E 夹座。暂不启动。A、C、F 数量可见，清丝后需复查夹槽、孔位和凸缘，成形质量待验。

## 十四、保留 FR5 坐标，加入独立配合试片（2026-12-27）

- 仅本机保留新一盘 Fit8 的切片、模型及操作说明。沿用 Repair4 四个零件的源模型、原坐标、方向和配置，另加 2 片量规和 2 根带试轴样条。不带旧台座。试片尺寸为工艺试验值，后续实件尺寸须另测。整个混合盘按个人料安排。
- 复制本地合盘目录，在副本内用同一 Python 环境按顺序运行 `python3 coupons.py`、`bash slice.sh`、`python3 review.py`、`python3 fit_guide.py`。运行环境和依赖见目录 README.md。检查 STEP 的 4 个实体和各档配合、单盘对象名、压缩包及路径摘要、各件首层、支撑范围和通孔。查矩形孔时先裁切线段到孔的纵向范围，再测横向最近距离，避免斜填充包围盒误报。
- 8 件 1 盘，154 个层高位置，含外沿与支撑最小路径包围盒间距 9.875 mm，距板边 10.839 mm。预计 3 小时 42 分 30 秒、40.48 g。此时新盘未上传或启动，设备上旧四件文件保持未启动。不可沿用旧确认。
