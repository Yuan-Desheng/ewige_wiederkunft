---
createTime: 2026-12-04 15:10
笔记ID: "20261204151054"
multiFile:
multiMedia:
description: Open Duck Mini v2 C 样机的现场认件、断电试装、接线核对、校准和首次走路入口。
笔记类型: 收集笔记
阐述日期:
tags:
  - 机器人
  - OpenDuckMini
  - 3D打印
aliases:
  - C 样机装配速查
  - Open Duck Mini v2 装配
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/工作领域/归档/卡片盒笔记主题索引卡/3D打印与机器人.canvas|3D打印与机器人]]"
---

## C 样机 Open Duck Mini v2 装配与调试速查

```meta-bind-embed
[[笔记抬头模块]]
```

> 工作台速查。适用于项目 C 样机，硬件以 Open Duck Mini v2 固定提交为准，软件用 Open_Duck_Mini_Runtime 的 v2 分支。

### 先打开哪份资料

| 要做的事 | 入口 |
| --- | --- |
| 看可以逐步展开的 3D 装配动画 | [Tnkr 装配说明](https://tnkr.ai/open-duck-mini/open-duck-mini-v2#assembly-instructions) |
| 核孔位、舵机朝向和左右件 | [固定版官方装配图](https://github.com/apirrone/Open_Duck_Mini/blob/b23317a485b3cec7d8417f352478778b3475173c/docs/assembly_guide.md) · [Onshape 整机 CAD](https://cad.onshape.com/documents/64074dfcfa379b37d8a47762/w/3650ab4221e215a4f65eb7fe/e/0505c262d882183a25049d05) |
| 查打印件、源 STL 或物料 | [固定版打印指南](https://github.com/apirrone/Open_Duck_Mini/blob/b23317a485b3cec7d8417f352478778b3475173c/docs/print_guide.md) · [源 STL](https://github.com/apirrone/Open_Duck_Mini/tree/b23317a485b3cec7d8417f352478778b3475173c/print) · [中文 BOM](https://zihao-ai.feishu.cn/wiki/AfAtw69vRigXaRk5UkbcrAiLnJw?from=from_copylink) |
| 看中文教程 | [上游 README 推荐的中文教程](https://zihao-ai.feishu.cn/wiki/space/7488517034406625281) |
| 看接线图 | [Tnkr Electronics & Wiring](https://tnkr.ai/open-duck-mini/open-duck-mini-v2#electronics--wiring) · [Tnkr Help Center 接线链接](https://tnkr.ai/open-duck-mini/open-duck-mini-v2?tab=help-center#electronics--wiring) · [电源与总线原图](https://raw.githubusercontent.com/apirrone/Open_Duck_Mini/b23317a485b3cec7d8417f352478778b3475173c/docs/open_duck_mini_v2_wiring_diagram.png) · [排针与线束原图](https://raw.githubusercontent.com/apirrone/Open_Duck_Mini/b23317a485b3cec7d8417f352478778b3475173c/docs/wiring.png) |
| 配舵机、校准和跑步态 | [舵机配置和 ID](https://github.com/apirrone/Open_Duck_Mini/blob/b23317a485b3cec7d8417f352478778b3475173c/docs/configure_motors.md) · [Runtime v2](https://github.com/apirrone/Open_Duck_Mini_Runtime/blob/v2/README.md) · [步态模型](https://github.com/apirrone/Open_Duck_Mini/blob/b23317a485b3cec7d8417f352478778b3475173c/BEST_WALK_ONNX_2.onnx) |

**3D 动画怎么开。** 在 Tnkr 点 **Documentation → Assembly Instructions → Select phase**，选一个阶段，再点步骤右侧的 **Expand step**。左边是 3D 展示，右边是说明和 **Parts Needed**。视频里显示的第 6 步 **Add Roll Motor Bottom to Trunk Assembly**，在本次查看的页面是 **Trunk Assembly 的第 11 步**。按标题查找即可。装脚腿依次选 **Feet Assembly → Assemble the Shins → Assemble the Thighs → Assemble the Hips**。接线章节下的 **Wiring Overview** 看总图，**Servo Connection Map** 查总线。 [Tnkr 项目首页](https://tnkr.ai/open-duck-mini/open-duck-mini-v2)

### 整机怎么分

- **脚和腿**负责支撑与步态。每腿 5 颗总线舵机，依次是髋转向、髋侧倾、髋俯仰、膝和踝。脚底硬板承力，TPU 软垫防滑，两脚共 4 个 SS-10 开关。
- **躯干和颈头**把两腿连在承力骨架上。颈头 4 颗主舵机分别管颈俯仰、头俯仰、头转向和头侧倾。头壳容纳树莓派，背壳容纳电源部分。两颗 SG90 用于天线动作。
- **电控**由树莓派 Zero 2 WH 读取 BNO055 姿态、脚触地和关节反馈，通过微雪 Bus Servo Adapter (A) 向舵机发角度目标。用预训练步态配 Xbox，先验站稳、平地走几步和停住。灯光、声音和天线可以后做。 [上游 v2 项目说明](https://github.com/apirrone/Open_Duck_Mini/blob/b23317a485b3cec7d8417f352478778b3475173c/README.md)

### 脚、腿和髋部现场盘点

脚、腿、髋部共 **26 件**，挂腿试配另列躯干上、下骨架 **2 件**。每个 NO.号对应一件，NO.066 是空号。左右按机器人自己朝前区分。脚掌件两脚通用。每条腿的大腿、小腿各配 **一左型侧板、一右型侧板和一垫块**。两种髋支架按整机左右分。

![[Extras/机器人/Open Duck Mini v2/C-01-脚和腿.png]]

![[Extras/机器人/Open Duck Mini v2/C-02-躯干颈部头壳.png]]

两张图为项目按固定版 STL 制作的认件图。模型来自 Antoine Pirrone 的 Open Duck Mini v2，适用 Apache 2.0。 [源模型](https://github.com/apirrone/Open_Duck_Mini/tree/b23317a485b3cec7d8417f352478778b3475173c/print) · [[Extras/机器人/Open Duck Mini v2/LICENSE-Apache-2.0.txt|许可文本]]

| NO.号 | 打印件 | 应有 | 现有 | 试配和缺件影响 |
| --- | --- | ---: | :---: | --- |
| 062–063 | 脚掌顶板 `foot_top` | 2 | | 两脚各 1，每件配 M3 嵌件 2 个。踝舵机输出侧朝顶板。缺件卡踝舵机固定试配。 |
| 064–065 | 脚掌侧板 `foot_side` | 2 | | 两脚各 1，配顶板和舵机固定件。缺件卡脚掌合体。 |
| 067–068 | 脚底硬板 `foot_bottom_pla` | 2 | | 两脚各 1，每件配软垫、M3 嵌件 2 个、M3×6 螺丝 2 颗。缺件卡脚底合体。 |
| 069–072 | 腿部左型侧板 `knee_to_ankle_left_sheet` | 4 | | 左右大腿、小腿各 1。缺件卡对应腿段合板。 |
| 073–076 | 腿部右型侧板 `knee_to_ankle_right_sheet` | 4 | | 左右大腿、小腿各 1。小腿合板前先穿踝舵机线。缺件卡对应腿段和小腿走线定位。 |
| 077–080 | 腿部垫块 `leg_spacer` | 4 | | 四个腿段各 1，每件配 M3 嵌件 4 个。缺件时不能按设计间距固定两侧板。 |
| 081 | 左髋支架 `left_roll_to_pitch` | 1 | | 左腿专用。缺件卡左髋与左大腿合体。 |
| 082 | 右髋支架 `right_roll_to_pitch` | 1 | | 右腿专用。缺件卡右髋与右大腿合体。 |
| 083–084 | 横滚电机下座 `roll_motor_bottom` | 2 | | 左右各 1，圆凸台对躯干下骨架轴承。缺件卡对应髋装入躯干。 |
| 085–086 | 横滚电机上座 `roll_motor_top` | 2 | | 左右各 1，先对髋转向舵机底部。缺件卡转向与侧倾组件合体。 |
| 087 | 躯干下骨架 `trunk_bottom` | 1 | | 配 6804ZZ 轴承 2 个及图示 M3 嵌件。缺件时双腿仍可分别干装。 |
| 088 | 躯干上骨架 `trunk_top` | 1 | | 配下骨架及 M3×10 螺丝 2 颗。缺件卡躯干合体和最终挂腿。 |
| 112–113 | TPU 95A 脚底软垫 `foot_bottom_tpu` | 2 | | 每脚 1 片，与硬板对孔，并试触地开关行程。缺件仍可干装腿，完整脚底待试。 |

脚和腿另外点 **C001 舵机 10 颗**、随附舵盘及固定件、总线线、**SS-10 无柄开关 4 个**、脚与腿垫块的 **M3×3×4.2 热熔螺母 24 个**，躯干嵌件按图另计。脚底用 M3×6 共 4 颗，躯干上下用 M3×10 共 2 颗。现有数量留给现场，发现瑕疵或缺件记具体 NO.号。

**打印记录口径。** 11 月 27 日交接为 **36 个源 STL、51 件计划打印**。11 月 30 日邮件回顾使用了 aifirst 当时入库 **13 件**及生产清单估算 **缺 25 种、31 件、约 42 小时**。这两份是不同时间和口径的快照。现有成品数量、质量和耗材余量按现场与后续记录核对。邮件中另有 B 的验收项及进行中的视觉案例，B 的操作资料见 [[xlerobot-b 连接与遥控速查]]。

### 脊柱与双腿舵机位置图

![[Extras/机器人/Open Duck Mini v2/C样机-脊柱与双腿舵机位置图.png]]

正面看，右腿在图左。装脊柱先取颈俯仰 30，装脚取右踝 14、左踝 24。向上接膝关节 13、23，再接髋俯仰 12、22。组装躯干时把右侧 10 与 11、左侧 20 与 21 分别配对。图中关节间距已拉开，插口和舵盘方向以装配照片为准。[官方 ID 表](https://github.com/apirrone/Open_Duck_Mini/blob/v2/docs/configure_motors.md) · [飞书躯干装配](https://zihao-ai.feishu.cn/wiki/TsAlwutu8iLAnqkfUyMc02qwnZf)

### 脊柱、双腿和双脚的螺丝

![[Extras/机器人/Open Duck Mini v2/C样机-螺丝安装位置图.png]]

从 C21 取 M3 内六角圆柱头螺丝。量长度从螺丝头下沿量到末端。舵机外壳的小孔用盒内自攻螺丝。

| 位置 | 螺丝 | 备料数量 |
| --- | --- | --- |
| 脊柱上下骨架 NO.087、088 | M3×10 | 共 2 颗 |
| 脊柱内 30 号颈俯仰舵机 | 舵机自带自攻螺丝 | 4 颗 |
| 小腿两侧板和长垫块 | M3×6 | 每条 4 颗，共 8 颗 |
| 大腿两侧板和长垫块 | M3×6 | 按每个垫块 4 个嵌件估算，共 8 颗 |
| 脚底软垫和硬板 | M3×6 | 每脚 2 颗，共 4 颗 |
| 脚掌顶板和侧板 | M3×10 | 每脚 2 颗，共 4 颗 |
| 踝舵机 14、24 号 | 舵机自带螺丝 | 每脚 8 颗，共 16 颗 |

腿侧板的四颗先各拧入几圈，对齐后再拧紧。膝、髋等舵机外壳的自攻螺丝按实际孔位另取。 [脊柱](https://zihao-ai.feishu.cn/wiki/Lb2kwv4OZiJhBhkgTyWctQvjngT) · [腿部](https://zihao-ai.feishu.cn/wiki/GYbIwEwPrijSE0kd6zccAKwSnof) · [脚部](https://zihao-ai.feishu.cn/wiki/Hr4DwOTIQicvrvkfCnGc7nWSn64)

### 断电试装、接线与站走顺序

1. **先盘点并干装。** 缺料时可以先试脚掌舵机孔位、硬板和软垫贴合、轴承座和腿侧板走线。左右髋分袋。大腿的小孔位和舵机朝向按照片核对，正式锁舵盘等台架对零后。
2. **台架逐颗配置。** 核对供电后只接一颗，写 ID、读回并贴签。右腿 **10–14**，左腿 **20–24**，都按髋转向、髋侧倾、髋俯仰、膝、踝排序。**30–33** 依次是颈俯仰、头俯仰、头转向、头侧倾。脚本让舵机到零位后按图对舵盘。 [官方舵机配置图](https://github.com/apirrone/Open_Duck_Mini/blob/b23317a485b3cec7d8417f352478778b3475173c/docs/configure_motors.md)
3. **机械合体。** 躯干骨架 → 双脚 → 小腿 → 大腿 → 髋与腿合体 → 颈与头 → 电控与外壳。小腿合板前先穿踝线。头底板和机身中段上壳按原图提前套入，避免返拆。
4. **接线后校准。** 先支撑机身、让双脚离地，验证 IMU 方向和左右触地，运行 `check_motors.py` 做逐关节检查。用 `find_soft_offsets.py` 找偏移，写入 `~/duck_config.json`。校准时关节会动，先留足活动空间。
5. **先站，再小步走。** 用 `v2_rl_walk_mujoco.py` 加载 `BEST_WALK_ONNX_2.onnx`，可用 `start_paused` 先暂停策略。舵机启动时仍会到预设姿态。托住机身检查脚掌贴地与左右站姿，再在平整防滑地面给少量前进指令。Xbox **A** 暂停策略，舵机仍可能出力。 [Runtime v2 调试和行走](https://github.com/apirrone/Open_Duck_Mini_Runtime/blob/v2/README.md)

### C 和 B 的电源差异

**C 是 STS3215-C001，7.4 V，装 14 颗、备 2 颗。B 是 STS3215-C018，12 V。** 按舵机铭牌、原包装 SKU 和电源标签逐一核对，贴标分放。B 的 12 V 电源和诱骗线禁止接到 C 的舵机板。

- C 的两节 18650 串联，经 2S BMS 和开关，分两路。舵机板 DC 口接电池电压，标称 **7.4 V**、满电约 **8.4 V**。另一路经 UBEC 降到 **5 V** 给树莓派。
- **2026-12-10 实物供电核对。** 上一条记的是项目电源拓扑。C1 采购型号 `STS3215-C001` 的飞特规格书列额定输入 **4–7.4 V**，微雪 C2 不给舵机电源稳压。用户已报充电后 **8.2 V**，先独立验收电池包。配置 C001 的 ID 时，可用约 **7.0 V** 的限流稳压电源接 C2 绿色端子，核对极性后单独接一只舵机。整机电池供电方案需结合实物舵机型号、电压范围和开关、接头额定电流重新核对。 [飞特规格书](https://files.seeedstudio.com/wiki/reComputer-Jetson/lerobot/STS3215-C001-20230624.pdf#page=3) · [微雪接线示例](https://docs.waveshare.com/Bus_Servo_Adapter_A/Product-Wiring-Example#usb-control) · [微雪 FAQ](https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ)
- **2026-12-11 实物纠正。** C12 袋内实际是好盈 Hobbywing UBEC 5A 2–8S。[[Documents/I.P.A.R.A/0-收集箱/AI笔记/2026-12-10|12 月 10 日记录]]里按采购方案画的是恒吉版。好盈版选压针在 INPUT 端，共三根。6 V 用跳线帽套离圆柱电容较远的两根。5 V 为拔掉跳线帽，7.4 V 为套靠近电容的两根。 [好盈中文版说明书](https://oss.hobbywing.com/pdf/pdfcn/UBEC5Acn.pdf)
- **用 C12 给 C2 临时供电。** 取出电芯、拔掉充电 USB，再设置 6 V 档和接线。C11 的 P+／P− 接 C12 输入，绕开 C13 和 C15。装回电芯，先量 C12 输出为正的约 6.0 V，再断电接 C2 绿色端子。恢复给树莓派使用时切回 5 V 并实测。

![[Extras/机器人/Open Duck Mini v2/C12-好盈UBEC5A-实物6V跳线与接线图.png]]

- 树莓派 USB 数据口接微雪板 USB-C，微雪板 USB 模式用 **B** 位跳帽。BNO055 按参考图用 **3.3 V**，左脚 **GPIO22／物理针 15**，右脚 **GPIO27／物理针 13**。
- 日后首次上电核验，先断开树莓派和舵机负载，查 DC 端极性与电压、UBEC 输出极性与 5 V，再接负载。 [官方 Electronics 章节](https://github.com/apirrone/Open_Duck_Mini/blob/b23317a485b3cec7d8417f352478778b3475173c/docs/assembly_guide.md#electronics) · [微雪板说明](https://docs.waveshare.com/Bus_Servo_Adapter_A/Product-Wiring-Example)

### 14 只舵机的整机供电

![[Extras/机器人/Open Duck Mini v2/C样机14只舵机供电接线图.png]]

1. **从现有线束分电。** C11 P+／P− 与 C14 的红黑分接继续用于充电。P+ 另走主保险和额定直流总开关，P− 作为公共负极。开关后的电源分给 C12 和新增舵机稳压。原 C13 小开关和 C15 DC 圆头退出动力路径。C10 弹簧触点、C11、主线和接头需验证额定载流、带载压降与温升。
2. **把动力线和数据线分开。** 原 C12 设 5 V 给树莓派，新增稳压设 6 V，带配电块给右腿 10–14、左腿 20–24、头颈 30–33 分路供电。C2 绿色端子从 6 V 配电取电，舵机口只引 D，V 留空，负极经配电共地。各组供电引线和接头按该组电流核对，必要时分段注电。 [微雪 FAQ](https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ) · [官方舵机 ID](https://github.com/apirrone/Open_Duck_Mini/blob/b23317a485b3cec7d8417f352478778b3475173c/docs/configure_motors.md#configure-the-motors)
3. **按 2S 实际负载选稳压。** 好盈 UBEC 10A 2–6S，编号 30603000，支持 6.0 V，厂标持续 10 A / 瞬时 20 A。作为整机试装候选。C001 在 6 V 额定负载下每只 0.5 A，14 只合计约 7 A，起动和卡滞可高于此值。用限流台源先测 5 V 与 6 V 输出，再架空逐组测，最后记录站立、起步的电流峰值和最低电压。换接电池后再复核低电量时的稳压余量与电池线束温升，确认后定型。 [好盈 30603000](https://www.hobbywing.com/products/ubec-10a-2-6s152) · [飞特规格书第 3 页](https://files.seeedstudio.com/wiki/reComputer-Jetson/lerobot/STS3215-C001-20230624.pdf#page=3)

### 树莓派系统卡与首次启动

登录命令、现场验证结果和同事授权方法见 [[C 样机树莓派首次启动与 SSH 登录]]。

- 2026-12-17 用 C5 32 GB 卡写入 [Raspberry Pi OS Lite 64 位 Trixie](https://downloads.raspberrypi.com/raspios_lite_arm64/images/raspios_lite_arm64-2026-12-16/)，回读通过。按 [Open Duck 手动安装路线](https://github.com/apirrone/Open_Duck_Mini_Runtime/tree/v2#raspberry-pi-zero-2w-setup)准备系统，尚未安装机器人程序。
- 复现时选 Zero 2 W，全新卡先核对容量与原文件，配置主机名、用户名均为 `openduck`，CN、Asia/Shanghai，2.4 GHz Wi-Fi 与 SSH 公钥。网络凭据不入库，首启配置镜像不外传。双频同名时确认存在 2.4 GHz 广播。
- 首启前断开电池、UBEC 和外设。插卡后用独立 5 V 电源接 PWR IN，等待几分钟，执行 `ssh openduck@openduck.local`。登录后用 `cloud-init status --long` 和 `df -h /` 核实初始化与扩容。
- 2026-12-17 首启实测通过。首次解析失败后稍等再试，连续两次成功登录 Raspberry Pi Zero 2 W Rev 1.0。无线频率 2462 MHz，SSH 运行且已设开机启动，初始化状态为 `done`，根分区 29G、可用 26G。尚无 `/dev/i2c-1`，下一步启用 I²C 并检测 BNO055。
- 2026-12-17 17:11 已通过 SSH 核实树莓派 Zero 2 W 识别到微雪板 USB 串口。系统显示 QinHeng USB Single Serial（1a86:55d3），驱动 cdc_acm，设备 /dev/ttyACM0，当前账号具备读写权限。仅核对 USB 枚举，未打开串口、未给舵机发指令。
- 2026-12-17 后续已装 [Runtime v2](https://github.com/apirrone/Open_Duck_Mini_Runtime/tree/32c10f596df38e9e23995b44dc23d0e48d8a43dc)。SSH 登录后运行 `workon open-duck-mini-runtime`，再运行 `python ~/duck-install/check_runtime_offline.py`。独立 CPython 3.11.15，补齐 gpiod 及 Pi PWM 依赖，59 个包检查通过。官方模型在 CPU 上离线推理 101 → 14，参考轨迹读取通过。
- 运行记录位于 openRobotWholeMachine 的 `outputs/2026-12-17-C样机-OpenDuck-v2运行环境/`，分支 `codex/c-pi-mount-1216`，提交 `5e38e5f`。未启用自启动，未校准关节。配置 start_paused 只暂停策略，程序启动仍可使能电机。等待换新 IMU 及动力供电核对，暂不运行步态。
- 脚底开关先接前端各一只，断电后按物理针号接右脚 14 的 NO→13、COM→9，左脚 24 的 NO→15、COM→25。树莓派已部署 ~/duck-install/test_feet.py，激活环境后执行，仅读取两路上拉输入。首次 3 秒空读两脚松开，实物触发待测。图和脚本已同步至工作分支 eb1781f。
- C 样机已装机，原舵机 ID 与实际关节位置未必一致。微雪板接回本机，已用系统认证临时授权当前串口，确认 FT SCServo Debug Qt 打开 ttyACM0。未代写 ID。已打开桌面单页图并同步项目 codex/c-pi-mount-1216 的 5f65d76，含 14 关节、三路串接示例和触地开关。逐只断电换线、写 ID 并读回，整机供电待单独核对。
- FT SCServo Debug Qt 两次在 Set 读取空选择时崩溃（偏移 0x2363f，尚未执行本次写入）。备份并替换本机程序，20 轮离线回归通过，已重启修复版。改号前等搜索结束，重新选择 Programming 地址 5 的 ID 行。补丁与测试已同步 codex/c-pi-mount-1216 的 a3a7052，见 outputs/2026-12-17-C样机-OpenDuck-v2运行环境/servo-qt/。实际改号需重新搜索核对。
- 改号提示「请先打开串口、完成搜索并选择舵机」时先看搜索按钮。现场截图已发现 24 号，但仍在 Ping ID 247，程序拦截了本次写入 11 的操作。等按钮恢复 Search，选中列表中的目标舵机，确认地址 5 读回原编号再输入新值。修改后重新搜索核对，尚未确认本次最终编号。
- 经授权已将本机微雪板上唯一响应的 STS3215 从 24 改为 11（目标为右髋侧摆，安装位置由现场确认）。两次全扫确认旧编号 24 单独在线且 11 空闲，解锁后仅改地址 5，地址 55 已重新锁定为 1。写后全扫、重新打开串口全扫均仅有 11，读回 ID 为 11。未发送运动指令，未断电复测，已重开配置软件。
- 下一只 STS3215 已从 22 改为 12。改前两次扫描仅 22 响应，改后全扫及重开串口复扫均仅 12 响应，地址 5 读回 12，地址 55 读回 1。未发送运动指令，未断电复测。
- STS3215 已从 21 改为 13（右膝编号）。改前两次全扫仅 21 响应，改后全扫及重新打开串口复扫均仅 13 响应，地址 5 读回 13，地址 55 读回 1。未发运动指令，未断电复测。
- STS3215 已从 10 改为 14（右踝编号）。改前两次全扫仅 10 响应，改后全扫及重新打开串口复扫均仅 14 响应，地址 5 读回 14，地址 55 读回 1。未发运动指令，未断电复测。右髋 10 号尚需单独核对。
- 按用户更正，将当前唯一响应的 STS3215 从 14 改为 21，未写入 20。全扫及重新打开串口复扫均仅 21 响应，地址 5 读回 21，地址 55 读回 1。未发运动指令。无法凭同号判断是否和上一步是同一实体，整机联调时复核 14。
- 本次将当前唯一响应的 STS3215 从 13 改为 20。两次写前全扫均仅 13 响应，写后全扫及重开串口复扫均仅 20 响应，地址 5 读回 20，地址 55 读回 1。未发运动指令，未断电复测。
- 当前唯一响应的 STS3215 从 12 改为 22。改前两次全扫仅 12 响应，写后全扫及重开串口复扫均仅 22 响应，地址 5 读回 22，地址 55 读回 1。未发运动指令，未断电复测。
- 当前唯一响应的 STS3215 从 11 改为 23。改前两次全扫仅 11 响应，写后全扫及重开串口复扫均仅 23 响应，地址 5 读回 23，地址 55 读回 1。未发运动指令，未断电复测。
- 当前唯一响应的 STS3215 从 20 改为 24。改前两次全扫仅 20 响应，写后全扫及重开串口复扫均仅 24 响应，地址 5 读回 24，地址 55 读回 1。未发运动指令，未断电复测。
- 用户反馈编号已设好，进入串线阶段。按[官方总图](https://raw.githubusercontent.com/apirrone/Open_Duck_Mini/b23317a485b3cec7d8417f352478778b3475173c/docs/open_duck_mini_v2_wiring_diagram.png)可由微雪两口各接一腿，左腿再串头颈。STS3215 双口等效。建议断电接线、分组核对 ID，整机供电和负载未验收。[微雪 FAQ](https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ)注明整板最大 5A 且不稳压。
- 更正走线说明。官方蓝色虚线表示左腿与颈部总线相连，未指明 24 必须直连 30。若沿用先从 20 接到 24 的顺序，24 和 30 各剩一个空口，可用一根足够长的同规格三芯线对接，关节处留余量。没有合适线时先分组。[社区整机侧面实拍](https://github.com/seanmayer/open-duck-mini-build/blob/main/photos/assembly/full-servo-assembly-2026-10-03.jpg)只作为走线参考，图中编号和本机不同。
- 复核 [Tnkr 装配教程](https://tnkr.ai/open-duck-mini/open-duck-mini-v2?tab=help-center#electronics--wiring) 的 Left and right motors 步骤。白色 D/V/G 双口朝上、USB-C 朝下时，左腿接左口 Bus 1，右腿接右口 Bus 2。两口电气等效。GitHub v2 总图将颈部画在左腿这一路，未指定 24 到 30 或 33 到 30 再到 20 的具体串线顺序。
- 双口板接三组线的具体建议（未实接验证）：保留组内连线，取一根原装三芯线跨接 30 号颈根和 20 号左髋，Bus 1 接 33，Bus 2 接 10，14 和 24 末端空口留空。若 20 已接板，先断电并把该线舵机端移至 33。须确认到 33 的线够长、关节活动不扯线，九只同一路的带载供电能力尚未验证。

### 树莓派 I²C 与 BNO055 检测

2026-12-17 通过 SSH 启用 I²C。运行 `sudo raspi-config nonint do_i2c 0` 后，`sudo raspi-config nonint get_i2c` 返回 `0`，启动参数已写入，`/dev/i2c-1` 立即出现，无需重启。GPIO2 为 SDA1，GPIO3 为 SCL1。

- 初测在 `0x28` 和 `0x29` 均收到系统 I/O 错误，未确认芯片。预期从寄存器 `0x00` 读到 `0xA0`。见 [Bosch 数据手册](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bno055-ds000.pdf#page=58)。
- 15:50 接线调整、重新上电后复测。I²C 总线 100 kHz，设备节点仍在。开机一分钟后再次读取两个候选地址仍报 I/O 错误，无法据此确认故障点。先核实两端插针和实际供电。
- 16:22 用户实测 VIN、SCL、SDA、REST 对地均约 3.3 V。100 kHz 基线读失败。在 `/boot/firmware/config.txt` 中增加 `dtparam=i2c_arm_baudrate=10000` 后重启。核对设备树和 `3f804000.i2c_div` 均为 10000 Hz，0x28 和 0x29 的组合读、分步读、直接读均报 I/O 错误。10 kHz 保留用于对照，下一步断电后换短线交叉验证。恢复默认速度时只删除本次加入的频率行并重启。
- [Bosch 表 4-4、4-7](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bno055-ds000.pdf#page=99) 规定普通 I²C 需 PS1 和 PS0 均为低电平。[树莓派用户](https://github.com/fm4dd/pi-bno055#background)与 [Arduino 社区](https://forum.arduino.cc/t/gy-bno055-issues/551978/4) 在部分 GY-BNO055 板上分别闭合两组模式焊盘后恢复通信。16:25 本机读 0x28、0x29、HID 地址 0x40 均失败，无法据此推断 UART。先核实模块正面轴标旁焊盘与电路，未确认前勿焊。
- HW-921 实拍方向为排针朝上、XYZ 在左。四块小铜片从左至右记为 1、2、3、4（仅为观察编号）。疑似跳线为 1–2 和 3–4，照片未见明显锡桥。完全断电、拔下模块后逐组测量并核对 GND，切勿将中间两片或四片一起连锡。尚未验证实际电路。
- 用户实测两组内部均未蜂鸣。MT-1236 蜂鸣阈值约 30 Ω，不能据此确认开路或模式。断电将模块与其他线路完全分离，切换电阻档，短接表笔记录基准，黑笔固定 GND，红笔依次测 1、2、3、4，按显示单位记录读数，再核实每组是否有一侧接地。
- 2026-12-17 补购备选为 [Adafruit 2472](https://www.adafruit.com/product/2472) 四孔 BNO055。[原厂 PCB](https://github.com/adafruit/Adafruit-BNO055-Breakout-PCB/blob/master/Adafruit%20BNO055.brd) 孔中心距 21.59 × 15.24 mm，购买前向卖家核实实物及 2.54 mm 直公排针。原母对母线可复用，按 VIN、GND、SDA、SCL 分别接，跳过 3Vo。未确认旧模块损坏。
- 关机断电后按树莓派物理针号核对 VIN → 1（3.3 V）、GND → 30、SCL/RX → 5、SDA/TX → 3，重新上电复测。见 [排针图](https://pinout.xyz/)。

### 视频与网页排查

- **从开箱看到装好。** Back to Engineering 视频开头约 0:08–0:20 提到 3D 模型、接线图、装配说明和代码，入口见上表。视频展示了实装过程，细节配合固定版配图。 [YouTube 实装视频](https://www.youtube.com/watch?v=tt-g_fi-eGU&t=8s)
- **中文补充。** 看 B 站的散件装配合集，以及另一套教程中的「3.71 腿部舵机安装示例」。Kev 的图文第 6–8 节讲机械装配与接线，第 9–12 节讲配置和首走。 [散件装配合集](https://www.bilibili.com/video/BV1JoNqzqEmj/) · [腿部舵机示例所在合集](https://www.bilibili.com/video/BV1LPCwB6EBc) · [Kev 的课程](https://www.kevsrobots.com/learn/open_duck_mini/)
- **Chrome 打开 Documentation 报错。** 现场现象是首页能打开，普通窗口和无痕窗口点 Documentation 都可能报 `Something went wrong`。Codex 内置浏览器已打开 2D 接线章节和截图对应的分步装配。优先从 Tnkr 首页进入 Documentation 后点目录。若后续还要查 Chrome 根因，在首页打开开发者工具，清空 Console 再点 Documentation，保留第一条新错误。当前原因未定位。需要看图时可用上表的 GitHub 原图。 [Chrome 网络面板说明](https://developer.chrome.com/docs/devtools/network/overview)

### 2026-12-18 分组读回

- 主机已通过 SSH 安装只读脚本，未设置自启动。微雪板 USB 接好后，核对序列号和串口空闲，确认舵机电源和分组后再手动执行。仅发送单播 PING、READ，两轮通过后仍需核对安装位置和动力供电。
- 树莓派上执行 `~/.virtualenvs/open-duck-mini-runtime/bin/python ~/duck-install/check_servo_ids.py right`。right 为 10–14，left 为 20–24，head 为 30–33，left-head 为左腿和头颈，all 为全组。测试时先分开 30 与 20，左腿单测将 20 直接连微雪板。断电换组。
- 适配器输出测直流电压，黑笔 COM 接圆头外壁、红笔 VΩ 接内壁，核对约正 5 V。禁止用 8.15 V 原电池直通 C001。单组静态通信通过不能代替满载供电验收。
- 截至准备时主机未枚举到微雪板，17 项为模拟回包测试，实物检测待续。
- **2026-12-18 整机静态通信通过**　SSH 运行 check_servo_ids.py all，微雪 /dev/ttyACM0 连续两次全扫均为 14 只 STS3215，无缺失或额外编号。10–14 均自报 5.2 V，20–24、30–33 均自报 5.1 V。仅 PING 和 READ，未发运动指令；关节位置及带载供电待验证。
- 11:28 通过 SSH 核对 test_feet.py 与本机一致，GPIO22、27 未占用。只读 3 秒均显示松开，已释放输入。右脚 NO/COM 接物理 13/9，左脚接 15/25；待现场按压验证触发与复位。
- **2026-12-18 双脚开关实测通过**　树莓派重新联网后 SSH 执行 test_feet.py，按提示顺序读到双松、仅左、双松、仅右、双松、右先触发后双按、双松。两路独立触发、同时触发和复位均正常，已退出并释放 GPIO，未控制舵机。
- SG90 两轮测试已发送，第二轮物理 32 脚（GPIO12）慢摆 1 次，停 4 秒，33 脚（GPIO13）慢摆 2 次。50 Hz、1420–1580 µs，分别回到 1500 µs 后释放；复查两脚低电平，树莓派未报欠压。装配图标左 32 右 33，当前 antennas.py 标左 33 右 32，需以现场观察核对。
- 前两轮现场未看清，经确认仅对物理 32 脚单独发出 3 次慢摆，指令结束并释放输出。未确认实际哪只耳朵动作，不据此改左右映射。
- 现场确认两只 SG90 尚未安装，物理 32 脚（GPIO12）控制标记为 3 号的舵机。随后仅对 33 脚（GPIO13）发出 3 次慢摆，回中指令完成后释放输出，实际动作待确认。
- 2026-12-18 14:08:24 重插后微雪 ttyACM0 恢复，14 只 STS3215 两轮位置电压一致，状态均 0x00。仅 READ，未使能或回零。30 号为 4014，未校准前避免全体回中。 按 ID/原始值/相对2048的度数/伏特记录：10/1576/-41.5/5.2，11/510/-135.2/5.2，12/3323/112.1/5.2，13/2660/53.8/5.2，14/675/-120.7/5.2，20/1631/-36.7/5.1，21/525/-133.9/5.1，22/1859/-16.6/5.1，23/1338/-62.4/5.1，24/2973/81.3/5.1，30/4014/172.8/5.1，31/3796/153.6/5.1，32/1586/-40.6/5.1，33/3798/153.8/5.1。
- SSH 确认本机 duck_config.json 的 14 个 joints_offsets 均为 0，与示例一致，不能证明已校准。保留现状，先核对断电机械姿态及每个 ID，再逐关节采集参考位。[官方脚本](https://github.com/apirrone/Open_Duck_Mini_Runtime/blob/v2/scripts/find_soft_offsets.py)会快速回零。[社区实装](https://github.com/seanmayer/open-duck-mini-build/blob/main/docs/build-log.md#2026-10-10---full-servo-chain-check-and-s09-mechanical-limit-test)曾在直接发 2048 时触碰机械限位。
- 现场三视图见线束跨腿、膝与颈部活动区。14:15:36 只读复扫 14 只状态均 0，5.0–5.2 V。原始值按 10–14、20–24、30–33 分别为 1372/24/3781/3432/320，1526/285/1515/215/3685，474/3680/1262/3795。与照片非同步，不能推断装配偏角。先整理线束、确认关节映射，禁止按本次读数直接全体回中。
- 右膝映射初测，SSH 只读，14 只扭矩均关。
- 用户反馈可能误触，13 号变化不计为验证通过。已对照 servo-map.png 确认目标为机器人自身右膝，待供电复查后单关节重测。
- 检查后 SSH 再测，14 只扭矩关闭，初始 5.0–5.2 V。
- 用户确认微雪板接树莓派 USB 和电池支路。待断开板端后独立量 DC 插头电压及极性，区分电池直出与稳压输出。微雪板不稳压，C001 额定 4–7.4 V。供电合规后单测 23 号与替换线。
- 用户实测 DC 圆头 5.12 V。
- 左腿隔离复测实际全扫仍有 14 只。
- 再次 SSH 全扫仍有 10–14、20–24、30–33 共 14 个 ID。
- 拔掉微雪板两路三针插头并重新上电后，SSH 确认 /dev/ttyACM0 在线，单播 PING 0–253 两轮均无响应、无残留数据，符合空总线预期。下一步断电单接左腿，预期仅 20–24。
- 左腿独立接入后两轮全扫仅有 20–24。
- 更换 23–24 三芯线并报告上电后，两次 SSH 全扫均为 0 个 ID，微雪 ttyACM0 仍在。无换线后电压数据，不能判定新线好坏。建议断电移除新线，仅接 20–23 复查。
- 用户确认先前电源未接好。
- 24 号直连微雪板，两轮全扫仅此一只 STS3215。
- 再换线后两轮全扫均有 20–24 五只。
- 仅接 23、24，两轮全扫均吻合。
- 加入 22 号后两轮全扫仅 22、23、24。
- 21–24 两轮全扫一致，SSH 静态只读 95 秒，每只 1455 次，扭矩关闭，无报警或通信错误。
- 换 21–22 线后两轮全扫仅 21–24，SSH 只读 95 秒，每只 1454 次，无报警、无通信错误，扭矩均关。
- 更换 23–24 线后两轮仅 21–24 在线。
- 核对 [微雪 FAQ](https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ)、[飞特 C001 规格](https://files.seeedstudio.com/wiki/reComputer-Jetson/lerobot/STS3215-C001-20230624.pdf#page=3) 和 [社区案例](https://github.com/huggingface/lerobot/issues/2387)。
- 当前接线核查，SSH 两轮全扫仅 20–24 五只 STS3215 在线，均报 5.2 V，比四只对照多出 20 号。共用总线无法据此判断分支和接线顺序，需照片或断电隔离单支复扫。
- 恢复整机后两轮全扫均为 14 只，初读扭矩均关。
- 右腿验证前 SSH 实扫仍有 14 只，初读扭矩均关闭。
- 用户报告动右膝时仅 14 号明显变化，预期 13 号，未完成交叉验证。用户现场确认全部 ID 位置正确并要求继续。监测已结束并核验串口释放。下一步断电检查机械方向和走线，主动校准前复核右膝与脚踝。
- 新站姿照片初查：双脚朝向一致、左右腿大致对称。侧图近侧腿侧板有疑似未装螺丝的孔，需对照背面垫块铜嵌件。颈部、髋膝间线圈及脚底开关接头需整理。未确认髋俯仰安装方向或机械零位，未驱动。
- 16:44:34–36 站姿只读快照。14 只三轮原始位置完全一致，扭矩均关闭，电压 5.0–5.2 V，状态均 0。10=1187、11=139、12=3325、13=3909、14=4054、20=1437、21=161、22=1852、23=118、24=3651、30=249、31=3394、32=1034、33=3738。未执行运动或写入，不能直接作为机械零位。
- 只读核对 Pi 及上游 find_soft_offsets.py：确认后使能整机并快速回零，未执行。官方先单机回零装舵盘再做软件补偿。下一步断电单接右脚踝实物读 ID，消除此前右膝活动时 14 号变化的歧义。
- 不拔线 SSH 读取 14 只，偏移寄存器均 0，位置限值 0–4095，扭矩关闭。用户选择只看官方步骤。末段多个关节位置变化，未验证单关节映射，已结束监测释放串口。未执行运动或校准。
- 无拆卸方案研究：[C001 规格书 §7-14](https://files.seeedstudio.com/wiki/reComputer-Jetson/lerobot/STS3215-C001-20230624.pdf#page=5) 支持把当前位置设为中位 2048。Pi Runtime 32c10f5 分开定义零位与启动姿势；以旧站姿假设零位，右膝 3909 加 1.379 rad 约 4808，超单圈范围，硬件置中后约 2947。仅离线估算。待核对机械参考姿势、13/14 及供电，先单关节验证再回读，避免重复补偿。本轮只查文件，未访问舵机或改配置。
- 16:55:59 SSH 只读备份 14 只原始地址 0–70，两轮配置相同、扭矩关闭、偏移均 0。Pi ~/duck-install/zero-20261218 和 openRobotWholeMachine 的 codex/c-zero-1218（31cca3d，outputs/2026-12-18-C样机-舵机零位）已核对 SHA256SUMS。python3 -B midpoint.py 默认离线预览；本机和 Pi 均通过 5 项模拟测试。未向舵机写入，未验证真机校准或掉电保持。
- 备用 C001 台架试验方案：断电隔离两支整机线，微雪 B 档只接一只空载备件，沿用确认极性的 5.12 V 支路。先全扫、按实际 ID 独立备份和对轴标记，再单次置中、回读及断电验证。现有 midpoint.py 绑定整机 14 ID 与备份，不能直接用于备件。本轮仅核对资料，未接串口。
- 用户选择跳过备件，确认整机支撑及头架正中。已单次置中 32 号，位置 1034→2048、偏移原码 0→3062，三次复读一致。用户确认未转动、重新上电，SSH 复核仍为 2048，14 只扭矩关闭，其余配置不变。进度 1/14，待核实 33 水平、30/31 俯仰。openRobotWholeMachine 分支 codex/c-zero-1218，40f574e，outputs/2026-12-18-C样机-舵机零位。
- 33 号头部侧倾完成一次电子置中，3739→2048，偏移原码 1691，三次回读一致，全组复核扭矩均关，32 号仍 2048。进度 2/14，33 号待下次上电复核，勿重复写入。记录已同步 openRobotWholeMachine 的 codex/c-zero-1218 分支 5fb059a。
- 31 号点头轴按用户确认的水平姿势置中，3394→2048，三次一致，偏移原码 1346。随后用户主动移动至 2287，偏移未变。仅改 31 号，进度 3/14，31、33 待断电保持复核。openRobotWholeMachine 分支 codex/c-zero-1218，541c5d3。
- 颈部照片复核：官方 robot_motors.xml 第 534–605 行给出 30 到 31 轴距 66 mm，零位连线沿机身向上。侧照接近对齐，SSH 三轮 30/31/32/33 为 78/2224/2050/2047，31 偏离已存中位约 15.5°，需机身摆正后复核；未写入。
- 用户要求停止电压检查。仅核对本地 midpoint.py，写入前后均会校验电压，未运行程序或访问硬件。30 号仍未写入。
- 按要求取消程序额外电压门槛，保留舵机报警及其他检查。30 号置中一次，78 → 2048，偏移原码 4018，三次回读一致，14 只扭矩关闭。已完成 4/14，30、31、33 待下次上电复核。openRobotWholeMachine 分支 codex/c-zero-1218，提交 15a93d5。
- 10 号右髋旋转置中一次，1129 → 2048，偏移原码 2967，三次回读一致，14 只扭矩关闭。进度 5/14，10、30、31、33 待下次上电复核。openRobotWholeMachine 分支 codex/c-zero-1218，提交 4446e11。
- 11 号右髋侧摆置中一次，181 → 2048，偏移原码 3914，三次回读一致，14 只扭矩关闭。进度 6/14，10、11、30、31、33 待下次上电复核。openRobotWholeMachine 分支 codex/c-zero-1218，提交 876e0cc。
- 13 号首次预检未通过，此后 8 只连续 60 轮通过。12–14、20–24 分别单次置中，三次回读 2047–2048。14/14 偏移与日志一致，扭矩和报警为 0。下次上电复核偏移，运动前复核 13/14 对应关节和带载供电。openRobotWholeMachine 分支 codex/c-zero-1218，提交 7401ee5。
- 现场重新上电后，SSH 三轮只读共 42 次，14/14 舵机地址 0–39 全部与校准后记录一致，扭矩和报警为 0。31 号位置 2224，偏移仍为 1346，无需重写。未测试运动。openRobotWholeMachine 分支 codex/c-zero-1218，提交 f36c75c。
- 手动单独弯右膝仅 13 号明显变化，先动脚掌后弯膝时 14 号先变、13 号随后变化。确认 13 右膝、14 右踝，未驱动。openRobotWholeMachine 分支 codex/c-zero-1218，提交 88be917。
- 官方关节表与配置已核对，软件偏移全零。脚底两路均有触发和释放。用户先左后右，程序先右后双脚，第三轮缺少双脚松开基线，待单测 24 号脚，暂不换线。无运动。openRobotWholeMachine 分支 codex/c-zero-1218，提交 0d2489f。
- 单测 24 号脚通过。17:45:16 仅左路按下，17:45:18 恢复双松，右路始终松开。左脚 GPIO22 映射正确，无需换线。已释放输入，待单测右脚。openRobotWholeMachine 分支 codex/c-zero-1218，提交 8fe318c。
- 单测 14 号脚通过。17:46:34 仅右路按下，17:46:37 恢复双松，左路始终松开。确认左 GPIO22、右 GPIO27 独立触发和复位，无需换线。已释放输入，未驱动。openRobotWholeMachine 分支 codex/c-zero-1218，提交 c960483。
- 接续 IMU 检查。SSH 见 /dev/i2c-1，GPIO2、3 复用正常，启动配置 10 kHz。读 0x28 和 0x29 寄存器 0x00 均返回 Errno 121，尚未确认新板到货或接入，不能据此判坏。未驱动舵机。
- 已按用户要求清理专项记录，后续不主动监测或提醒电压。32 号悬空限幅程序已部署，8 项离线测试通过，未确认现场固定条件，未试动。openRobotWholeMachine 分支 codex/c-zero-1218，提交 196da8d。
- 32 号悬空往返通过。首次同位置目标自动使能，保护退出后修正程序，两端各 10 项测试通过。现场再次确认后实测 2049 → 2076 → 2054，回差 5 格。14 只扭矩关闭，32 号临时限值保留 100/1000。openRobotWholeMachine 分支 codex/c-zero-1218，提交 bae6adb。
- 33 号悬空侧倾通过。实测 2049 → 2079 → 2050，回差 1 格。14 只扭矩关闭，32、33 临时限值 100/1000。下一步先核对 31 号姿态。openRobotWholeMachine 分支 codex/c-zero-1218，提交 b97c4a9。
- 31 号悬空点头通过。2305 → 2273 → 2301，回差 4 格。14 只扭矩关闭，未重校或回中。现场希望同一轮测试合并确认。openRobotWholeMachine 分支 codex/c-zero-1218，提交 b565c2a。
- 11 轴顺序试动程序已部署，18 项离线测试通过。本轮在首轴使能前退出，复查全组扭矩为 0，实机运动通过 3/14。openRobotWholeMachine 分支 codex/c-zero-1218，提交 4e62a3a。
- 30 号颈根跟踪未通过，14 号右脚踝 2124→2112 后中断，卸力回包未确认，独立回读全组扭矩和运动标志为 0。勿直接使能旧目标。完整通过 3/14，另 9 只未试。openRobotWholeMachine 分支 codex/c-zero-1218，提交 03a2bc4。
- 跳过 30、14 后，24 号目标 2047 反馈 2063。现场确认后再跳过左踝，13 号目标 1944 反馈 1928，跟踪保护退出。全部卸力。通过 3/14，未通过 4 只，剩 23、12、22、11、21、10、20 未试。openRobotWholeMachine 分支 codex/c-zero-1218，提交 76fc191。
- 23 号左膝 1991→2015→1999，回差 8 格超过 6 格验收线。12 号起点回读无效，未偏转。全组扭矩关，随后 700 次静态采样均可解析。22、11、21、10、20 尚未试动。openRobotWholeMachine 分支 codex/c-zero-1218，提交 0df84a7。
- 五轴试动中 22 号停留在 2123，11 号 2014→2029 后回程中断，卸力后 2028。两次复核全组扭矩关闭，21、10、20 尚未启动。openRobotWholeMachine 分支 codex/c-zero-1218，提交 69cf3b2。
- 21、10、20 悬空单轴往返均通过，返回偏差分别 5、2、4 格。14 只扭矩关闭，临时上限均 100/1000。累计通过 6/14，优先复测 23 号回差。openRobotWholeMachine 分支 codex/c-zero-1218，提交 1104971。
- 八轴复测在 23 号左膝写入起点 1999 后回读无效，未发摆动指令，余七只未启动。全组卸力，静态 1400 次采样均有效，累计通过 6/14。下次单测 23 并细分报文错误。openRobotWholeMachine 分支 codex/c-zero-1218，提交 bdee406。
- 单测左膝 23 号，起点写入后首帧 46 字节完整但校验失败，未摆动，全组卸力。22～24 静态 900 帧均有效，下一步调整写后回读间隔做对照。openRobotWholeMachine codex/c-zero-1218 提交 6c2562c。
- 左膝 23 起点写入后延时 20 ms，实测 20.137 ms，1999 → 2022 → 2005，无通信错误，返回误差恰为上限 6，全组已卸力。累计 7/14，单次通过尚不能确认根因。openRobotWholeMachine codex/c-zero-1218 提交 407b7b7。
- 七轴复测已加 20 ms 延时。13 号通信正常，目标 1931 实测 1915 触发停机，卸力后稳定在 1897。全组卸力，余六轴未启动，检查右膝负载与干涉后重新核对起点。openRobotWholeMachine codex/c-zero-1218 提交 c32751b。
- 跳过 13，14 号回程偏差 16 刻度停机，无帧错误。全组卸力，余五只未启动。未发动作的右膝、左髋位置变化约 66°、40°，待断电检查支架与机身、重核起点。openRobotWholeMachine codex/c-zero-1218 提交 239dc57。
- 用户确认双腿姿态变化为主动调整。13 号只读复核三次无故障、已卸力，当前位置 1499 与旧目标 1931 相差约 38°。上轮为软件跟随偏差停机，无锁待解，未写入，重测前须更新起点。
- 13 号只读采集 30 次均为 1499，全组卸力。用户要求暂停，未改参数、未发动作指令。恢复前重新采集，不沿用旧目标。
- 暂停监测，转回机械组装。先核对头底板与机身中上壳是否已套入，再按官方 Head、Body 章节试装头部轴承、双耳与树莓派，整理线束，给新 IMU 留检修空间。
- 头部先核对 NO.095 底板和 NO.102 中上壳，再对照官方孔位准备 NO.094 的 M3 嵌件。NO.096/097 是左右天线座，树莓派四根矮柱另留，未确认实装。
- 用户已装好头壳热熔嵌件。下一步在 NO.094 头壳的 Ø32.2 mm 台阶座试装 C23 轴承 6804ZZ（20×32×7 mm）一只，再装双耳 SG90。依据采购清单 v4 与官方 Head 章节。
- **两只 SG90 单独试动通过**　现场确认物理 33 脚（GPIO13）控制 5 号，物理 32 脚（GPIO12）控制 3 号。按当前 antennas.py 保持接线时，建议机器人自身左耳装 5 号、右耳装 3 号。3、5 是实物标签。安装后需复核方向与行程。
- **10:39 复查**　通过 SSH 确认 openduck 已识别此前的微雪板，USB 1a86:55d3，序列号匹配，驱动 cdc_acm，/dev/ttyACM0 可读写，未见占用。仅查 USB 枚举，舵机外接供电和 14 只 ID 仍待分组核验。

### 2026-12-19 头部装配
- 树莓派已装好。核对飞书实物图，SG90 从头壳内侧固定，白轴朝外，直装半圆耳座时省略白舵盘。按现有程序建议左 5 右 3，待实装。
- 用户确认两只耳部 SG90 已固定。半圆耳座是否锁紧待确认，先核中位再固定，穿线后试合头颈。
- 两耳当前未接线，尚未重新回中。保留半圆耳座待装，恢复原接线后用 50 Hz、1500 µs 回中，再断电安装。
- 头壳合体前需核对 NO.093 横滚安装座、NO.095 头底板与 NO.102 机身中段上壳，预穿线。扬声器、射灯和摄像头按选装处理。
- 用户说明黄色头壳照片来自飞书作者，不能据此判定本机已装扩展板、眼灯或扬声器。本机两只 SG90 已固定，接线和回中待完成。
- 计划恢复 SG90 接线，5 号信号接物理 33，3 号接 32，红接 UBEC 5V 输出，棕接输出负极并与树莓派共地（可用物理 34）。尚未确认接好或上电。
- 用户确认已接线。SSH 登录成功，GPIO12 和 GPIO13 均为空闲输入，已核实机上 antennas.py 采用 50 Hz、1500 µs 中位。
- 现场确认后，GPIO12 右耳 3 号、GPIO13 左耳 5 号依次各发送 50 个 1500 µs 中位脉冲。两路结束后均低电平，无位置反馈，装耳座前先断舵机电源。
- 用户确认两只耳轴收到回中指令后均有转动，实际角度未测。下一步断开舵机电源，固定左右半圆耳座。
- 实物照片显示已装白色十字舵盘。按飞书直装半圆耳座时取下舵盘，复用中心螺丝，保留白色输出轴。
- 飞书给出两种装法，直装打印耳座或[只安装白色舵盘](https://zihao-ai.feishu.cn/wiki/CGwDw7UMjiSdCDk2nebc4sTHnAh#AHCKdyZVboGPVXx2bNGcd2ARnJf)。现有十字舵盘可保留，换耳座时再拆。
- 用户选方案一，现场确认后再向右 3、左 5 各发 50 个 1500 µs 回中脉冲，两路结束后均为低电平。待断电换半圆耳座，角度无反馈。
- 用户确认两耳已装好。下一步断电检查 NO.093 四耳座、NO.095 头底板、NO.102 中上壳，先穿 USB 和线束，后对准后轴承与前安装座试合，暂不封壳。参照[飞书穿线图](https://zihao-ai.feishu.cn/wiki/H2BgwQvKjiSbtpklRMDcglkSnTc#FhhIdv321oBZGtxrIdAcaHDBnE1)。
- 旧颈部正侧照已标注。疑似 NO.093 在 33 号下方，飞书图四耳朝上，需核对俯视和头壳内景后再定，避免直接拆舵盘。
- 头部穿线保留 Micro USB PWR IN 独立供电线，USB OTG 接微雪。电池方案需确认 UBEC 的 5 V 支路余量与极性，整机供电未验证。
- 12 月 18 日采购复核表机器人 C 未列 Micro USB 公头转红黑裸线。C18 和 C19 是两端带头的数据线，C24 是散线。
- Micro USB 裸线供电计划从好盈 UBEC 5 V 输出并联独立支路至 PWR IN，先用带标识的母座测试板核对插头极性。飞书输出端图有反接勘误，实物未接。
- 已在 UBEC 旧照标注磁环与输出插头之间的两处候选并联点。实物须先确认 5 V 档和极性，分开绝缘，尚未焊接验证。
- 2026-12-21 用户确认双耳已接。保留原输出线，断电错开开窗并焊，每个接头独立绝缘。先在 USB 测试板确认 VBUS 对 GND 约为正 5 V，再断电接 PWR IN。
- 焊接后通过 SSH 登录 openduck.local（192.168.66.32），确认 Zero 2 W 刚启动，throttled=0x0。照片中焊点裸露，需关机断电后逐个绝缘，双耳带载尚未验证。
- 用户确认焊点绝缘完成。复查主机名未解析、旧 IP 超时，未驱动舵机。下一步恢复双耳供电并与树莓派一起试机，之后整理头颈线束。
- 用户确认双耳已接回并上电。初测 mDNS 无应答，旧 IP 192.168.66.32 不可达，尚未发动作指令。
- 稍后 SSH 恢复。按 antennas.py 左 GPIO13（5 号）一次、右 GPIO12（3 号）两次，50 Hz、1500 μs 向单侧偏 75 μs 后回中，PWM 已停。启动 ID 未变，throttled=0x0。实际动作待现场反馈。
- 现场确认双耳都动。下一步关机断电，先试穿 095、102，再沿壳边理线，保留颈部活动余量。对照[飞书头颈安装](https://zihao-ai.feishu.cn/wiki/OLI4wnypjiq5N9kUwqwcZCX1n0e#Wen5dl3xpogCc9xt7npc90Djncf)核对 093 与后轴承，随舵机 M3 固定。头盖 M3×8 另用，未确认合体。
- 用户确认头部已装到颈架。照片中多条线横跨活动区，需断电整理、核对轴承和安装座后试合盖，未做合体后动作测试。
- 用户完成头部理线和微雪 USB 接线。SSH 确认 1a86:55d3，cdc_acm，/dev/ttyACM0 有读写权限。未操作舵机，线束活动余量待现场检查。
- [背部接线图](https://zihao-ai.feishu.cn/wiki/O9biwu9OLipWpIki0PhcnmJTnrc#LIoPd7cQgoukHrxrdhXcnF9Pnpf)显示作者 UBEC 在微雪板下方左侧底台。好盈 50×17×10 mm 需先试合避让磁环、USB 及电池。背板开关朝上朝外，BMS 朝内，[安装参考](https://zihao-ai.feishu.cn/wiki/O9biwu9OLipWpIki0PhcnmJTnrc#WiHddxR6xoUQRLxwFOhctt0nnZg)，背板螺丝长度待确认。
- 选用白色 Micro USB 线改接 UBEC，关机断开所有电源并拔掉两端，保留 PWR IN 侧插头，通过母座转接板确认 VBUS 与 GND 后并联。尚未确认施工或验收。
- [好盈 5A 跳线说明](https://oss.hobbywing.com/pdf/pdfen/UBEC5A.pdf) 三针留空为 5 V，不能取电。免焊备选为带螺丝端子的舵机电源分配板，先核对极性和载流能力。
- 找到 [Adafruit 树莓派供电实拍](https://learn.adafruit.com/raspberry-pi-selfie-bot?view=all#add-the-micro-usb-connector-2971521)。其 Y 分支在电池端，当前样机需保留耳朵并在 UBEC 5 V 输出侧分支。
- 对照[飞书 UBEC 特写](https://zihao-ai.feishu.cn/wiki/P7hqwyaXLiql7Vk1U4Sck9REnub#NHtNdYSFOoO3zDxht54cQE7Anqd)，总图中电池盒左下带圆贴的独立绿板是 UBEC，作者用扩展板接 5 V。本机保留好盈 UBEC，Micro USB 供电尚待核实。
- 已标出作者图中的 UBEC、DC 分支与扩展板供电口。标图仅用于定位，输出极性按板上 5V、GND 和实测确认。
- 用户确认头部轴承已装。后续提供对应步骤直达链接。跳过眼睛，参照[安装树莓派](https://zihao-ai.feishu.cn/wiki/CGwDw7UMjiSdCDk2nebc4sTHnAh#Ax61dFjBYooSxOx2Ixncb7lTnDc)和[安装耳朵小舵机](https://zihao-ai.feishu.cn/wiki/CGwDw7UMjiSdCDk2nebc4sTHnAh#JPjdd0XC7oqd12x8VtBccifon7e)。扩展板接法与当前直连方案不同。

## C06 买家资料复核（2026-12-21）

- 中文译本在同分支 `96ae4e5` 的 `output/2026-12-21-OpenDuck-v2-中英对照.zip`。完整解压后打开 `00-打开目录.html`，每章“对照英文”跳至原版对应章节。保留原版命令和图片，中文翻译未替代原始文件。预制镜像为社区版，勿与原版手动安装混用。

- 后续更正：按用户要求对外采用官方原文，旧自编指南仅供内部参考。仓库 openRobotWholeMachine 分支 `codex/c06-buyer-guide-1221` 提交 `b029536` 收录 `output/2026-12-21-OpenDuck-v2-官方原文.zip`。硬件 b23317a、Runtime 32c10f5，包含原文与两张接线图。上游装配指南明确标为 incomplete，未核定与客户实物逐项匹配。

- 在公司项目的 `output/pdf/` 按日期找到 C06 指南源 HTML 和 PDF。两幅信号与编号图已内嵌，手机离线可读，外链需联网。
- [ ] 核对 [装配指南](https://github.com/apirrone/Open_Duck_Mini/blob/b23317a485b3cec7d8417f352478778b3475173c/docs/assembly_guide.md) 和 [Runtime](https://github.com/apirrone/Open_Duck_Mini_Runtime/blob/32c10f596df38e9e23995b44dc23d0e48d8a43dc/README.md) 的版本、编号、物理针号、暂停时的使能行为。软件更新后先复核原文，再修订。
- [ ] 逐单检查电源、舵机、充电模块和线束，单独提供与实物对应的配电说明。通用接线参考不能证明整机已经调试。
- [ ] 复用 HTML 的打印样式导出 PDF，按 510 × 963 CSS 像素分页、无页边距、保留背景。核对七页、链接、图中文字和 390 像素布局。对外仅提供买家版，排除内部地址和调试凭据。

### 2026-12-22 外壳认件

- 照片右下 101 从两腿之间向上托，右中 102 长孔套颈根，左下 095 大圆孔套头颈，黑平板 100 封胸，098/099 为腿外罩。先试合闭孔件，再固定背包。105–111 眼灯、射灯和扬声器配件可暂缓，照片未确认全套。
- [飞书眼睛实拍](https://zihao-ai.feishu.cn/wiki/CGwDw7UMjiSdCDk2nebc4sTHnAh#EcXZd35KYoLRkcxU26wcAiL5n7e) 外圈夹薄片，内侧每眼一片灯珠背板。官方打印清单 bulb ×1 与飞书双背板数量不同，先试孔。[射灯](https://zihao-ai.feishu.cn/wiki/Ktq4wcXH5il36jkbT4Qcc0nPnie#Qplfd2vAOoasCnxH3iAcyyVJnqe) 位于头侧前端，灯口朝前。方片疑似扬声器接口，非必装。

## 2026-12-22 天线杆

- 上游 b23317a，取 mini_bdx/robots/open_duck_mini_v2/antenna.stl 与同坐标天线座，按两端圆心连线投影并换算为 mm。直径 1.8 × 144，顶端直径 3.8 × 6，总长 150。座上两处通孔约 1.8，贯穿跨度约 41.2，露出约 109。原材料与固定方式未查实，1.75 mm 丝材是替代建议。

## 2026-12-22 头壳配件方向

- 上游 b23317a 的 print 目录 head、bulb、left_eye、right_eye、speaker_interface、speaker_stand 按共同坐标导入，不单独居中。前壁 X=117～120，灯板 X=115～117，眼框孔底 X=123，负 Y 为机器人右侧。接口板沿支架面法向对孔。详见 openRobotWholeMachine 的 codex/c06-buyer-guide-1221 提交 214bf96，outputs/2026-12-22-OpenDuck-头部四件安装示意图.png。

## 2026-12-22 头部相机预留

- head.stl 在 X=113.8 有四柱，Y=0/-12.5，Z=142.61/163.61；光轴 Y=0、Z=153.11。孔径最窄 7.75 mm，柱高 3.2 mm。树莓派 Camera Module 2 图纸 RP-008149-DS-1 孔距吻合，镜座干涉和暗角待实装。C-opt7 不买。

## 2026-12-22 在装样机售出与复购计划

- 计划 1 套自用，另 1 套可按散件备售。每套装机 14 只 C001，另核旧备件和 IMU 换货状态。
- 项目 12 月 18 日物流与采购逐项复核表「3D打印机」「分项核算」显示，公共 PLA+ 3 卷 153 元、PETG 2+1 卷 177.51 元、TPU 95A 1 卷 138.35 元。标准 44 件每套 PLA+ 1127.70 g、TPU 34.66 g，7 件选配另用 PLA+ 28.01 g。均为核算值。两套零库存时建议 PLA+ 3 卷（1 kg/卷），TPU 先核余量，未下单。

## 2026-12-24 再装一台前的逐项复核
- 以 [固定版打印指南](https://github.com/apirrone/Open_Duck_Mini/blob/b23317a485b3cec7d8417f352478778b3475173c/docs/print_guide.md) 的 STL 文件名联接装机表、切片、验收、现场实物和装箱。基础件共 29 种 44 件，其中脚底软垫两件。灯光、眼睛与扬声器等 7 件另列。已安装再随箱的配件只算一次。
- 先按图号确认上一套去向，再扣除合格的可复用实物。完工和验收可能隔日，不能用入账日期证明仍在库。采购包装、单台消耗、备用与领用应分列。
- 开关先量带线板后深度再定后壳。四孔传感器先试配。电气方案核准后才对比原线束与分线板，记录首末端电压、缺失编号、换线及换位结果，勿把新增分线板当成故障已解决的证据。
