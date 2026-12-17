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

### 视频与网页排查

- **从开箱看到装好。** Back to Engineering 视频开头约 0:08–0:20 提到 3D 模型、接线图、装配说明和代码，入口见上表。视频展示了实装过程，细节配合固定版配图。 [YouTube 实装视频](https://www.youtube.com/watch?v=tt-g_fi-eGU&t=8s)
- **中文补充。** 看 B 站的散件装配合集，以及另一套教程中的「3.71 腿部舵机安装示例」。Kev 的图文第 6–8 节讲机械装配与接线，第 9–12 节讲配置和首走。 [散件装配合集](https://www.bilibili.com/video/BV1JoNqzqEmj/) · [腿部舵机示例所在合集](https://www.bilibili.com/video/BV1LPCwB6EBc) · [Kev 的课程](https://www.kevsrobots.com/learn/open_duck_mini/)
- **Chrome 打开 Documentation 报错。** 现场现象是首页能打开，普通窗口和无痕窗口点 Documentation 都可能报 `Something went wrong`。Codex 内置浏览器已打开 2D 接线章节和截图对应的分步装配。优先从 Tnkr 首页进入 Documentation 后点目录。若后续还要查 Chrome 根因，在首页打开开发者工具，清空 Console 再点 Documentation，保留第一条新错误。当前原因未定位。需要看图时可用上表的 GitHub 原图。 [Chrome 网络面板说明](https://developer.chrome.com/docs/devtools/network/overview)
