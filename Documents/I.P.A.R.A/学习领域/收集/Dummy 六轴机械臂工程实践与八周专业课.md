---
createTime: 2026-12-15 17:34
笔记ID: "20261215173408"
multiFile:
multiMedia:
description: 以 Dummy 六轴机械臂为目标的机械、电气、固件、运动控制及工程验收路线。
笔记类型: 收集笔记
阐述日期:
tags:
  - 具身智能
  - 间隔复习
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/工作领域/归档/卡片盒笔记主题索引卡/3D打印与机器人.canvas|3D打印与机器人]]"
---

## Dummy 六轴机械臂工程实践与八周专业课

```meta-bind-embed
[[笔记抬头模块]]
```

> 第一阶段要能从需求出发，独立设计、实现、测量并讲解一台桌面六轴机械臂。前八周只做第一次工程评审。每封邮件用这个工程问题练专业术语和基础句型。对照表见 [[英语听读与表达八周练习]]。

三年总览见 [[机器人工程与英语三年学习计划]]。前八周截至 2027 年 2 月 8 日，随后用六天复核作品。2 月 15 日起按月推进项目，基础课按 56 天循环复习。

## 先从自己手上的 SO101 开始

今天先回答一个问题：如果把一只 100 g 的物体从关节前方 20 cm 移到 30 cm，关节要多承担多少静力矩？按水平力臂算，负载这一项从 0.196 N·m 增到 0.294 N·m，增加约 50%。把夹爪、连杆和加速度算进去，才能继续考虑选型。先画受力图，不需要开机。

[稚晖君的原视频与 DummyStudio 演示](https://www.bilibili.com/video/BV12341117rG/) · [作者的 Dummy-Robot 工程](https://github.com/peng-zhihui/Dummy-Robot) · [[具身智能机械臂课程分集索引]]

原作以闭环步进关节、谐波减速、CAN 多轴通信和自研控制为特点。按仓库的 4.Model、1.Hardware、2.Firmware、3.Software 依次追踪零件、接口、控制和显示。视频的两部分分别展示 RoboDK 和自制上位机。阅读时区分原版、后续改型设想、公开源码与已发布的可执行程序。

### 稚晖君在 Dummy 里做了哪些工程取舍

最值得复用的方法是把一个要求追到不同环节。以小体积下的精细操作为例，减速器影响力矩和回差，驱动器决定怎样测量电机转角，总线影响穿过关节的线束，运动学决定关节怎样配合。最终仍要在工具端测量结果。

| 回看线索 | 重点问题 | 在自己项目上怎么验证 |
|---|---|---|
| 约 02:18 起，结构和传动 | 原版用了闭环步进、谐波减速和 CNC 铝件，体积、负载、成本如何取舍？ | 在 SO101 草图上标出力臂和转轴，估算同一物体放得更远会多出多少力矩。 |
| 约 04:42 起，电路与布线 | 作者参考 XDrive 重做驱动板，加入 CAN，让多个关节共用通信线和供电线。 | 给自己的一个关节写清设备地址、指令单位、回报单位和正方向，先查它实际使用的总线。 |
| 约 06:23 起，装配与验证 | 为什么已经有编码器，还要拿表测末端？ | 将编码器反馈、按模型计算的末端位置和独立实测值分开记录。量表的分度值不能直接当成整机精度。 |
| 后段，手持控制器与葡萄演示 | 人决定动作，机械臂跟随，动作缩放和去抖各解决什么问题？ | 在仿真里对同一段手势做原样回放和缩小回放，比较移动距离、抖动和延迟。 |

时间以[英文版转写](https://readray.ai/ko/notes/220153)为近似定位，未逐帧核对 B 站版本。遥操作参见[演示报道](https://www.36kr.com/p/1446453614864263)。[作者说明](https://github.com/peng-zhihui/Dummy-Robot#readme)区分了视频中的 RoboDK 适配、后续 DummyStudio 和公开固件，动力学与轨迹跟踪的完成度也有单独说明。

### 沿着一个关节读源码

以下以公开提交 `84453f1` 为准，不假定视频当时运行的是同一版本。

1. 在[关节参数](https://github.com/peng-zhihui/Dummy-Robot/blob/84453f1391c4442b5387a799571b7f67418afa2d/2.Firmware/Core-STM32F4-fw/Robot/instances/dummy_robot.cpp#L20-L31)里找到第二轴的减速比 30。忽略弹性和回差，关节角度变化 12°，对应电机转动 12 ÷ 360 × 30 = 1 圈。
2. 读[角度指令与回调](https://github.com/peng-zhihui/Dummy-Robot/blob/84453f1391c4442b5387a799571b7f67418afa2d/2.Firmware/Core-STM32F4-fw/Robot/actuators/ctrl_step/ctrl_step.cpp#L238-L261)，看驱动如何换算方向和单位。回报的电机圈数可推算关节角，减速器之后的形变仍要在输出端检查。
3. 读[运动指令](https://github.com/peng-zhihui/Dummy-Robot/blob/84453f1391c4442b5387a799571b7f67418afa2d/2.Firmware/Core-STM32F4-fw/Robot/instances/dummy_robot.cpp#L71-L156)。`MoveL` 对目标位姿求逆解，检查限位，选出一组角度再调用 `MoveJ`。仅凭这个函数无法确认工具尖端全程走直线，还要检查上层是否连续发送插值点，以及实际运动轨迹。

**可手算的验证**　两根杆各长 100 mm，第一杆从水平向右开始逆时针转 90°，第二杆相对第一杆始终逆时针弯 90°。末端从 (100, 100) 到 (−100, 100)。第一杆转到 45° 时末端在 (0, 141.42)，两端连线的中点却在 (0, 100)，相差约 41.42 mm。这是教学模型的几何差异，与 Dummy 实测误差无关。试着让末端沿直线走，第二个关节还能保持 90° 吗？

**同步英语**　target position（目标位置），path（路径）。用 `doesn't mean` 说明推理的边界。*Reaching the target doesn't mean the robot followed a straight path.* 到达目标并不意味着机械臂走的是直线。

### 先做一张对照图

把 SO101 作为现成观察对象。对每个关节记录轴线、驱动类型、反馈来源、零位、传动、控制接口和未知项。再画 Dummy 的相应方案。单独列出夹爪开合，核实哪些自由度真正决定工具位姿，不靠电机数量推断轴数。

## 作品验收

下列是个人练习建议。原作者没有给这份练习设定门槛。以每天 20 分钟计算，八周只有约 19 小时，复杂作品另需持续项目时间。每项都应说明由谁设计、借用了什么、证据来自仿真还是实物。

| 进度 | 要交出的证据 | 验收问题 |
|---|---|---|
| 8 周内先尝试 | 关节选型草图、虚拟单轴响应曲线、二连杆正逆解和同步回放 | 改变臂长后能否先预测，再用三个手算姿态及十个仿真点核对？ |
| 单关节样机 | 参数化 CAD、选型计算、控制及反馈记录、误差曲线 | 固定条件下能否解释零位、回差、超调、延迟对结果的不同影响？ |
| 多轴原型 | 机械装配、原理图与 PCB、固件、通信字典、标定表、上位机 | 能否复现一个失效，定位到结构、电路、控制或显示中的具体一层？ |
| 六轴成品 | 自己定义的负载和臂展、工作空间、定位误差、重复性、节拍、演示、物料及复现资料 | 预先声明测试条件和通过标准。在三个位置各重复十次，用独立参照区分偏差和离散度。 |
| 独立改型 | 改臂长、负载或末端后，重新选择传动、调整参数并复测 | 哪一项预测错了？你用什么证据修正设计？ |

## 每日节奏

每个时段一封邮件。08:30 复述昨天的工程原理和英文例句，14:00 学今天的概念及基础句型，17:00 用英文描述练习，20:30 闭卷自测后核对答案。复习间隔为 1、3、7、14、30 天。

先纸笔、仿真和源码阅读。保留每周一页结果，未验证项如实标注。[[从电学到机器人与 AI 工程的八周学习清单]] 保留原工作选修。

## 第 1 周　电学与机器人供电

本周输出为从开路电池到关节峰值电流的一张供电图。

| 日期 | 主题 | 闭卷题 | 实践 | 自查要点 | 对应英语 |
|---|---|---|---|---|---|
| 12/15 | 电荷与电势差 | 一节没有接负载的电池，两端还有电压吗？ | 画一个开路和一个闭合回路，标出测量电压的两个点。 | 电压是两点的电势差。开路时可以有电压，外部没有持续电流。 | voltage 电压、current 电流<br>There is voltage across the battery, but no current flows through the open circuit. |
| 12/16 | 电流、电阻与欧姆定律 | 对理想电阻，电压不变而阻值加倍，电流怎么变？ | 用纸笔算 12 V 下 4 Ω 和 8 Ω 两个电阻各自的电流，写明单位。 | 用 I=U/R，阻值加倍时电流减半。电机不能简单当作固定电阻。 | resistance 电阻、current 电流<br>If we double the resistance and keep the voltage constant, the current drops by half. |
| 12/17 | 功率与电能 | 为什么同样是 5 Ah，两块电池的能量可能不同？ | 比较标称 7.4 V 和 12 V 的两块 5 Ah 电池，估算带 10 W 恒定负载的理想时长。 | 直流功率 P=UI，标称能量可用标称电压乘安时数估算，单位 Wh。 | power 功率、energy 电能<br>How much power does the motor use? |
| 12/18 | 串并联与压降 | 舵机信号线看起来串在一起，供电就一定串联吗？ | 画出三只并联负载，假设各取 0.5 A，估算总电流和 0.2 Ω 共用路径上的压降。 | 通信拓扑和供电拓扑要分别看。并联支路电流相加，共用线路的电阻会造成压降。 | voltage drop 压降、wire 导线<br>The more current the wire carries, the greater the voltage drop. |
| 12/19 | 电学史与测量 | 不知道电子的存在，能先发现欧姆定律吗？ | 用静电、电池、磁针偏转、电阻、电子五张纸卡排一条发现顺序，写出每一步能回答的新问题。 | 先观察现象，再建立可测量的量。持续电流和磁效应让比较电流大小成为可能。 | magnetic field 磁场、electric current 电流<br>First, an electric current creates a magnetic field. Then the needle moves. |
| 12/20 | 认识电路板 | GND、供电和信号端分别表达什么？ | 只看板卡说明图，圈出直流电源、GND、信号端和万用表符号，列出两个未知参数。 | 区分参考点、供电和信号。不同设备的引脚、电压和测量档位均须以资料为准。 | ground 参考地、pin 引脚<br>What is the ground pin for? |
| 12/21 | 元件与供电复盘 | 舵机启动时板子偶尔重启，怎么提出可验证的假设？ | 用纸面案例列出供电、信号和软件三种原因，各写一种需要查看的证据。 | 先区分峰值电流、压降和软件复位。电容储能、二极管单向导通、MOS 管可作开关。 | capacitor 电容器、circuit 电路<br>Could you explain what this capacitor does in the circuit? |

## 第 2 周　舵机、传动与反馈

本周输出为一张 SO101 与 Dummy 的关节对照表。

| 日期 | 主题 | 闭卷题 | 实践 | 自查要点 | 对应英语 |
|---|---|---|---|---|---|
| 12/22 | 电机与舵机 | 舵机和直流电机为什么可以同时出现在一个装置里？ | 画出目标角度、控制器、电机、减速器、位置反馈的闭环。 | 电机负责运动，舵机还包含驱动、传动、测量与控制部分。 | servo 舵机、motor 电机<br>This servo has a motor and a controller. |
| 12/23 | 有刷、无刷与步进 | 电刷、电子换相和步进脉冲分别解决什么问题？ | 做一张三行对照表，写出换相、控制方式和常见误差。 | 换相方式和位置控制方式是不同划分角度。步进指令发出后仍可能丢步。 | stepper motor 步进电机、step 步<br>A stepper motor can miss steps. |
| 12/24 | 霍尔传感器与编码器 | 电机轴的位置读数一定等于机械臂末端位置吗？ | 在关节示意图上标出传感器位置，举一个有读数却有位置误差的例子。 | 霍尔元件感知磁场。编码器位置、减速比、回差和连杆几何共同影响末端估计。 | magnetic encoder 磁编码器、angle 角度<br>How does a magnetic encoder measure an angle? |
| 12/25 | 串行总线与舵机 ID | 读到了 ID 1，是否已经证明所有关节都正常？ | 用六个虚拟关节做 ID 表，模拟一个缺失和一个重复的地址。 | 一个地址有响应只证明相应通信有回应。还要核对期望清单、映射与反馈。 | serial bus 串行总线、device 设备<br>There are six devices on the serial bus. |
| 12/26 | 标定与遥操作 | 主臂向上动，从臂却向下动，先查什么？ | 纸面给两个关节设置相反方向，手算三组目标角度，画出映射。 | 对照关节映射、方向、零点、范围和单位。主从跟随用观测值生成目标。 | teleoperation 遥操作、joint 关节<br>Do you mean the joint moves in the wrong direction during teleoperation? |
| 12/27 | 反馈、PWM 与 PID | 目标 90°、实际 87°，这 3° 代表什么？ | 给一段目标与实际角度序列画误差曲线，标出超调和稳态偏差。 | 误差是目标减反馈。比例响应当前误差，积分反映累计偏差，微分关注变化趋势。PWM 占空比与关节角度不是同一物理量。 | feedback 反馈、target 目标<br>With feedback, the arm gets closer to the target. |
| 12/28 | 结构与装配 | 换过支架或重新装配后，哪些数据值得重查？ | 对照 B 样机支架和 C 样机装配笔记，列出切片方向、孔距、干涉、零位四个检查项。 | 结构尺寸、材料、公差、回差和相机相对位置都会影响复现。 | backlash 回差、gear 齿轮<br>I checked the gears for backlash yesterday. |

## 第 3 周　机械设计与 CAD

本周输出为一页力矩估算和参数草图。

| 日期 | 主题 | 闭卷题 | 实践 | 自查要点 | 对应英语 |
|---|---|---|---|---|---|
| 12/29 | 从任务写设计指标 | 抓取 100 g 的物体，是否意味着只要考虑这 100 g？ | 给桌面搬运任务画出工作区，写清负载、臂展、允许误差和节拍，未知值标待测。 | 还要计入夹爪、连杆自重、姿态和加速度。设计指标需要标明测量条件。 | payload 有效载荷、gripper 夹爪<br>My goal is to lift a 100-gram payload with this gripper. |
| 12/30 | 力臂和静力矩 | 100 g 物体水平伸出 20 cm，重力产生多大力矩？ | 增加一只 50 g 夹爪，将伸出距离改成 30 cm，再算一次并列出遗漏项。 | 静态估算为 0.1 × 9.81 × 0.2 ≈ 0.196 N·m。这只是负载一项。 | torque 力矩、joint 关节<br>How much torque does this joint need? |
| 12/31 | 减速与传动 | 理想减速比增大一倍，输出转速和转矩怎么变？ | 比较 SO101 的集成舵机与 Dummy 的闭环步进加减速模组，列出三项设计取舍。 | 输入相同时，理想转速减半、转矩加倍。实际还受效率、刚度和回差影响。 | gear ratio 减速比、output speed 输出转速<br>With this gear ratio, the output speed is lower than the input speed. |
| 01/01 | 轴承与支撑 | 为什么电机能转动连杆，不代表输出轴能承受所有外力？ | 画出末端到基座的受力路径，标出关节轴、支撑和紧固件。 | 驱动力矩、径向载荷和倾覆力矩不同。结构要给载荷提供明确的传递路径。 | bearing 轴承、load 载荷<br>We added a bearing because the load increased. |
| 01/02 | 参数化 CAD | 改动孔距时，怎样避免整个草图变形？ | 为已有腕部相机做一个简化支架草图，改变一个尺寸，检查孔位关系。 | 先定基准面和约束，再用参数表达孔距、板厚和间隙。 | constraint 约束、sketch 草图<br>Could you show me the constraints in this sketch? |
| 01/03 | 加工与公差 | 同一模型用打印和铣削制作，为什么装配结果可能不同？ | 用图纸标出三处关键尺寸、允许偏差及测量方法，把未实测的值标为假设。 | 材料、加工方向、配合公差和变形影响实际几何。 | tolerance 公差、diameter 直径<br>Is the tolerance on the diameter 0.1 or 0.2 millimeters? |
| 01/04 | 第一次设计评审 | 延长一段连杆的代价只包括材料吗？ | 交一页结构方案，附参数草图、简化力矩表、两种设计的取舍与一个未解决风险。 | 还会影响近端力矩、刚度、惯量、工作空间和线束。 | design review 设计评审、link 连杆<br>Let's compare two link lengths at the design review. |

## 第 4 周　电路、PCB 与嵌入式

本周输出为控制板信号图、传感器接口和模拟状态机。

| 日期 | 主题 | 闭卷题 | 实践 | 自查要点 | 对应英语 |
|---|---|---|---|---|---|
| 01/05 | 读懂控制系统 | 上位机、主控、驱动器和编码器各解决什么问题？ | 对照 Dummy 仓库的硬件目录，用两种颜色画供电路径与命令反馈路径。 | 上位机提供人机交互，主控协调运动，驱动器执行控制，编码器返回测量值。 | block diagram 框图、controller 控制器<br>The block diagram shows which controller is responsible for timing. |
| 01/06 | 原理图阅读 | 原理图上没有画在一起的引脚，可能属于同一信号吗？ | 找一个编码器接口，离线列出电源、参考、时钟和数据端的用途，未知项留空。 | 网络标号和层次端口可以表达连接。阅读时结合引脚名、数据手册和网络表。 | schematic 原理图、connector 连接器<br>Where can I find the connector on this schematic? |
| 01/07 | 驱动和电流采样 | 为什么编码器已经测到角度，驱动器还可能需要电流采样？ | 画电流、速度、位置三层反馈示意图，写明各自测什么。 | 角度反映位置，电流反映电气状态并与电磁转矩有关，二者回答的问题不同。 | current sensing 电流采样、driver 驱动器<br>The driver uses current sensing to monitor the motor current. |
| 01/08 | PCB 与可测试性 | 一张原理图能否说明电路板容易调试？ | 在 KiCad 或纸上画一个仅用于学习的编码器转接板，标出待核对的电气与机械约束。 | 还要考虑布局、回流路径、接插件、机械干涉、测试点和标识。 | test point 测试点、label 标记<br>Make sure each test point has a label. |
| 01/09 | 嵌入式 C 与 STM32 | 为什么命令里数值 900 不一定是 900 度？ | 用 C 或 Python 写纯函数，把以 0.1° 为单位的有符号整数转换为角度，测试负数和越界。 | 需要约定单位、符号、字长、字节序和比例，先解码再校验。 | firmware 固件、unit 单位<br>Remember to check the units in the firmware. |
| 01/10 | 定时器与 RTOS | 一秒平均运行一千次，就等于每毫秒都准时吗？ | 虚构十个采样时间戳，算出相邻时间差、最大偏差，标出迟到帧。 | 平均频率会掩盖抖动和超期。周期任务、通信和日志的时间要求不同。 | deadline 截止时间、task 任务<br>The task runs every millisecond, but it can miss a deadline. |
| 01/11 | 固件分层评审 | 上位机断开时，模拟关节应该处于什么状态？ | 画模拟状态机，写出正常命令、超时、非法目标、恢复四个测试用例。 | 在状态机中明确未就绪、待命、运行与故障，定义超时、恢复条件和状态反馈。 | state machine 状态机、connection 连接<br>What happens if the state machine detects a lost connection? |

## 第 5 周　单轴闭环与 CAN

本周输出为同一组目标在三种条件下的响应曲线。

| 日期 | 主题 | 闭卷题 | 实践 | 自查要点 | 对应英语 |
|---|---|---|---|---|---|
| 01/12 | 角度测量与零点 | 编码器读到零，机械臂就处于模型零位吗？ | 用三组模拟读数换算关节角，检查零点、方向和单位。 | 测量零点、装配零位和模型定义可能不同。方向、传动比和偏置都要记录。 | zero offset 零点偏置、encoder 编码器<br>I'm not sure how to set the encoder's zero offset. |
| 01/13 | 离散反馈 | 同一组位置数据，采样间隔改变，估算速度会变吗？ | 用五组时间和角度算速度，再加入一次延迟观察误差。 | 速度要除以实际时间差。采样延迟和测量噪声会影响反馈。 | sampling interval 采样间隔、velocity 速度<br>The sampling interval changed from two to five milliseconds. |
| 01/14 | 单轴闭环模型 | 控制器给出目标，为什么位置不会瞬间到达？ | 在电脑上建立一个虚拟关节，输入阶跃目标，画目标和实际两条曲线。 | 惯量、阻尼、负载和执行器能力会限制响应。模型应明确简化条件。 | step response 阶跃响应、delay 延迟<br>I noticed a delay in the step response. |
| 01/15 | 比较 PID 响应 | 到得快和停得稳如何同时评价？ | 仅在仿真中改一个控制参数，对照两次曲线并标出明显差别。 | 可比较上升时间、超调、稳定时间与稳态偏差，保持其他条件不变。 | overshoot 超调、gain 增益<br>I changed only one gain, and the overshoot decreased. |
| 01/16 | 总线与帧格式 | 同一条总线上如何区分不同关节和不同消息？ | 给虚拟关节写一张消息字典，包含标识、方向、单位、序号与超时。 | 结合标识符和协议约定解释数据字段。CAN 本身不会定义机器人角度的单位。 | CAN bus CAN 总线、frame 数据帧<br>Can you give me an example of a frame on the CAN bus? |
| 01/17 | 命令与反馈对齐 | 收到最新一帧反馈，就一定是本次命令的结果吗？ | 把三条命令和三条乱序反馈配对，解释过期数据如何污染误差曲线。 | 需要比较时间戳、序号、采样周期和缓存滞后。 | timestamp 时间戳、command 命令<br>If I understand correctly, this timestamp is earlier than the command time. |
| 01/18 | 单轴验收 | 只展示一次到位截图，能证明控制效果吗？ | 提交虚拟单轴的正常、延迟和丢帧三组曲线，写下一项可以改进的指标。 | 需要连续轨迹、同条件复测、偏差统计和异常案例。 | tracking error 跟踪误差、limit 上限<br>In two out of three tests, the tracking error stayed below the limit. |

## 第 6 周　坐标系与运动学

本周输出为平面二连杆求解与独立校验记录。

| 日期 | 主题 | 闭卷题 | 实践 | 自查要点 | 对应英语 |
|---|---|---|---|---|---|
| 01/19 | 坐标系与旋转 | 向右移动 10 mm，是相对桌面还是夹爪？ | 给基座、关节、工具分别画坐标轴，写清毫米、米和角度约定。 | 位姿必须指定参考系。旋转顺序和坐标轴方向都会影响结果。 | reference frame 参考坐标系、base 底座<br>We measure the position relative to the base reference frame. |
| 01/20 | 二连杆正运动学 | 两段各 100 mm，关节角为 0°、90°，末端在哪里？ | 自己写平面正解函数，用伸直、直角和折回三个姿态手算验证。 | 以水平向右为零，逆时针为正，第二角相对第一段时，末端在 (100, 100) mm。 | forward kinematics 正运动学、joint angle 关节角<br>Forward kinematics gives us the tool position based on the joint angles. |
| 01/21 | 工作空间与逆解 | 同一个目标点为什么有时可以有两种关节姿态？ | 用长 120、80 mm 的连杆判断距离原点 20、100、220 mm 三个点的几何可达性。 | 平面二连杆常有肘上、肘下两支解。几何可达还需要满足关节限制。 | inverse kinematics 逆运动学、solution 解<br>There may be two solutions to this inverse kinematics problem. |
| 01/22 | 奇异位形与连续性 | 机械臂接近伸直时，为什么小位移也可能要求关节大幅变化？ | 对比正常姿态和伸直附近的三个目标点，记录关节角变化。 | 某些方向的运动能力变弱，逆解会变得敏感。连续选解与可达性要分开处理。 | singularity 奇异位形、direction 方向<br>Near a singularity, the arm may lose the ability to move in a certain direction. |
| 01/23 | 从模型到 DH 参数 | URDF 里的坐标能直接照抄到 DH 表里吗？ | 为二连杆列一张参数表，画每一行对应的坐标轴，标明采用的约定。 | 两者表达关节和连杆的方式不同，须对齐坐标系、零位和变换顺序。 | DH parameters DH 参数、axis 轴线<br>What's the difference between these two sets of DH parameters? |
| 01/24 | 六轴姿态与工具偏移 | 换一个更长的夹爪，哪些计算需要更新？ | 在模型里给末端增加 30 mm 偏移，比较两种工具方向下基坐标中的变化。 | 法兰与工具中心之间的变换改变，关节角不变时工具尖端也可能改变。 | tool center point 工具中心点、flange 法兰<br>A longer tool will change the position of the tool center point relative to the flange. |
| 01/25 | 运动学校验 | 正解与逆解回算一致，几何尺寸就一定正确吗？ | 对十个可达点做逆解再正解，另加两个不可达点和三个独立手算姿态。 | 往返测试能验证内部一致性，同一错误模型也可能自洽。还要有独立参照。 | round-trip test 往返测试、position 位置<br>I checked the position by running a round-trip test. |

## 第 7 周　多轴轨迹与上位机

本周输出为能看见目标、反馈和时延的双轴模拟演示。

| 日期 | 主题 | 闭卷题 | 实践 | 自查要点 | 对应英语 |
|---|---|---|---|---|---|
| 01/26 | 关节空间与直线运动 | 起点终点一致，夹爪中间走过的路线也相同吗？ | 在二连杆模型中画两条连接相同端点的轨迹，比较中间点。 | 关节角线性插值一般不会产生末端直线。关节空间和笛卡尔空间要分开检查。 | joint space 关节空间、path 路径<br>The path is straight in joint space, but the tool moves along a curve. |
| 01/27 | 梯形速度规划 | 为什么很短的行程可能到不了设定最高速度？ | 分别画长行程和短行程的位置、速度曲线，检查速度曲线面积。 | 加速后需要足够距离减速，短行程可能只有三角形速度曲线。 | velocity profile 速度曲线、peak speed 峰值速度<br>The move is too short to reach the planned peak speed. |
| 01/28 | 多轴同步到达 | 两个关节一个转 20°、一个转 80°，同速就能同时到吗？ | 给两轴设置同一段 2 秒的仿真时间，画曲线并比较到达时刻。 | 统一完成时间，分别规划各轴速度，检查每一轴的约束。 | synchronization 同步、joint 关节<br>With synchronization, both joints stop at the same time. |
| 01/29 | 示教与回放 | 只保存几个角度点，会丢掉哪些信息？ | 给三个路点设计一份 JSON，加入时间、关节数组、单位与版本。 | 还要保留时间、单位、坐标、工具状态和版本。示教点与完整采样轨迹粒度不同。 | waypoint 路点、trajectory 轨迹<br>I'm going to save three waypoints along this trajectory. |
| 01/30 | 上位机与仿真 | 如何一眼看出显示的是命令值还是反馈值？ | 用熟悉的 Vue 或 Python 画一个双轴面板草图，给每个控件标读写方向。 | 目标、反馈、误差、状态和数据时间分开显示。过期数据应有标记。 | telemetry 遥测数据、actual position 实际位置<br>The telemetry display shows the actual position. |
| 01/31 | 交互与异常 | 连续拖动滑块和依次执行三个路点，应该用同一种队列吗？ | 用模拟消息演示积压和断连，检查界面能否正确显示过期状态。 | 实时目标通常关心最新值，顺序示教关心每一步的执行与确认。 | timeout 超时、command queue 命令队列<br>The app cleared the command queue after a timeout. |
| 02/01 | 双轴联调评审 | 怎样证明模型、规划器和上位机说的是同一种角度？ | 用同一份模拟日志完成两轴回放，标注两轴到达时间差和最大跟踪误差。 | 对照输入、单位换算、发送、接收、回读和显示，逐层定位误差。 | integration test 集成测试、timing 时序<br>Could you help me check the timing during the integration test? |

## 第 8 周　改型与工程评审

本周输出为改型前后对照、90 秒讲解和下一步样机验证清单。

| 日期 | 主题 | 闭卷题 | 实践 | 自查要点 | 对应英语 |
|---|---|---|---|---|---|
| 02/02 | 个人作品定义 | 沿用开源方案时，什么能证明你做了自己的设计？ | 从缩短连杆、换末端或改变减速比中选一项，写出对至少三个子系统的影响。 | 独立提出约束、比较方案、预测改动后果并验证，保留选择和失败的依据。 | specification 规格要求、weight 重量<br>I chose the lighter part over the cheaper one to meet the weight specification. |
| 02/03 | 整机接口评审 | 控制板、机械结构和软件谁负责定义零位？ | 汇总一张机械、电气、固件、上位机接口表，给未验证项标记待测。 | 用统一接口文档约定方向、单位、零位、版本和误差处理，避免各层自行假设。 | interface contract 接口约定、unit 单位<br>I'll check the units. Can you review the interface contract? |
| 02/04 | 误差预算 | 编码器分辨率高，末端就一定准吗？ | 在仿真中给一个关节加入 1° 偏置，比较伸展和弯曲时的末端偏差。 | 几何尺寸、回差、挠曲、零位和控制误差都可能影响结果。重复性与绝对准确度应分开。 | error budget 误差预算、offset 偏置<br>This error might be caused by a small offset. |
| 02/05 | 重复性与准确度 | 每次都偏向同一侧 5 mm，表现好还是不好？ | 对三个目标各生成十次模拟结果，计算平均偏差与散布，并明确标为模拟。 | 结果可以很集中却存在系统偏差。应分别报告均值偏差和离散程度。 | repeatability 重复性、deviation 偏差<br>On average, the tool tip was two millimeters from the target. |
| 02/06 | 可复现的失效分析 | 出现偏差时如何避免一次改了三处却不知道哪处有效？ | 选择一个错误零点或延迟样例，写最小复现、修正与回归结果。 | 先固定基线，再逐项改变条件，保留原始记录、假设和反证。 | fault isolation 故障定位、offset 偏置<br>The error disappeared after I corrected the offset. |
| 02/07 | 工程表达与交接 | 另一位工程师能从你的资料复现演示吗？ | 写一页 README 和 90 秒演示提纲，区分借用、自研、仿真与实测。 | 交代版本、物料清单、接线与接口图、模型、运行步骤、预期结果及已知限制。 | bill of materials 物料清单、assembly 装配体<br>Let me show you the bill of materials for this assembly. |
| 02/08 | 八周作品评审 | 如果臂长改变 20%，你能独立预测并验证影响吗？ | 提交改型前后对照表、演示和三项待验证问题，选下一轮最薄弱的一项。 | 依次复算力矩、工作空间和误差，修改模型，重跑对照。整机还需独立的样机验证。 | design validation 设计验证、prototype 原型<br>So far, we have tested the model. Next, we will build a prototype. |
