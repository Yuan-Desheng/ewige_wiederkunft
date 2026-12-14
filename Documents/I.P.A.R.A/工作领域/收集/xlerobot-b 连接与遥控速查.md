---
createTime: 2026-11-30 13:11
笔记ID: "20261130131134"
multiFile:
multiMedia:
description: XLeRobot B 样机的 SSH、遥控、相机、视觉干跑、桌沿测距及小乐机器人部署速查。
笔记类型: AI整理
阐述日期:
tags:
  - 机器人
  - XLeRobot
  - Xbox
aliases:
  - xlerobot-b 常用命令
cssclasses: ai-note
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/工作领域/归档/卡片盒笔记主题索引卡/3D打印与机器人.canvas|3D打印与机器人]]"
---

## xlerobot-b 连接与遥控速查

```meta-bind-embed
[[笔记抬头模块]]
```

### 常用入口

2026-12-04 复核。样机当前局域网 IP 是 **`192.168.66.12`**。Legion 的 `ssh xlerobot-b` 使用样机的 `.local` 主机名，并通过原主机密钥完成登录。

| 用途 | 从哪里开始 |
| --- | --- |
| 连接车载笔记本 | 在 Legion 运行 `ssh xlerobot-b` |
| 网页操作或练习 | 先按 [[#网页键盘遥控]] 启动。实车 [8772](http://127.0.0.1:8772/)，只读 [8771](http://127.0.0.1:8771/)，模拟 [8770](http://127.0.0.1:8770/) |
| Xbox 整车遥控 | 见 [[#SSH 和 Xbox 整车遥控]] 的启动、检查和停止命令 |
| 电脑或手机看三路相机 | 在 Legion 运行 `xlerobot-camera.sh`，打开终端打印的局域网 URL |
| 单帧检测或模型复测 | 见 [[#视觉 Agent 干跑]]。车载干跑写入样机日志，Legion 上的 Coding Plan 试用写入本地项目日志。 |
| 拿信封、靠近桌沿 | 见 [[#信封抓取与靠桌进度]] |
| 小乐机器人 | Legion 打开 [8787 部署状态](http://127.0.0.1:8787/)或 [8788 隔离控制台](http://127.0.0.1:8788/)，服务检查见 [[#小乐机器人部署]] |
| 查询整机入库和序列号 | [[B 样机 XLeRobot 整机入库操作记录]] |

### SSH 和 Xbox 整车遥控

在 Legion 登录，或单独检查 SSH 通路。

```bash
ssh xlerobot-b
# 只检查连接和远端主机名
ssh -T -o BatchMode=yes -o ConnectTimeout=6 xlerobot-b hostname
```

别名使用 `xlerobot-b-dell-pro-14-essential-pv14250.local`。12 月 3 日原 `.lan` 解析落到了代理地址，旧 IP `192.168.66.93` 也已失效。名称解析异常时，可给 SSH 临时指定已核对的地址，继续沿用现有主机密钥。网络再次变化时，在车载笔记本上用 `ip -br -4 address show scope global` 查它的 Wi-Fi 地址。

```bash
ssh -o HostName=192.168.66.12 xlerobot-b
```

把 Xbox 手柄连接到车载笔记本，松开按键并让摇杆回中。蓝牙反复掉线时可改用 USB 数据线。按用途运行其中一条。

```bash
# 检查脚本、两块驱动板串口和服务状态
ssh xlerobot-b '~/xlerobot-dev/start_xbox.sh --check'

# 启动整车遥控
ssh xlerobot-b '~/xlerobot-dev/start_xbox.sh'

# 跟踪最近 20 行日志
ssh xlerobot-b 'journalctl --user -u xlerobot-b-official-xbox.service -n 20 -f'

# 停止服务，释放串口
ssh xlerobot-b 'systemctl --user stop xlerobot-b-official-xbox.service'
```

启动后等终端打印就绪提示。若提示右肘越限，本次右臂禁用，见 [[#历史调试记录]]。停止查看日志只会退出日志跟踪。要换用网页或桌面遥控，先停整车服务。

- 十字键上下控制前进和后退，左右控制原地转向，松开即停车。直行目标设为 **0.27 m/s**，实车带载速度待测。
- 左右摇杆操作对应手臂。`LT` 控制左爪，`RT` 控制右爪，每按一次切换开合，松开保持。
- `X/B` 控制头部左右转，`A/Y` 控制上下摆。按 **View**（两个方框）退出整车遥控。

### 网页键盘遥控

#### 启动和切换

在 Legion 终端按用途运行其中一条命令，再从上面的入口打开网页。实车模式通过 SSH 连接 `xlerobot-b`。

```bash
# 实车键盘遥控，127.0.0.1:8772
"/home/yuan/code/smart_vision/openRobotWholeMachine/outputs/B-XLeRobot键盘遥控/start_web.sh" --hardware --port 8772

# 实车只读监看，127.0.0.1:8771
"/home/yuan/code/smart_vision/openRobotWholeMachine/outputs/B-XLeRobot键盘遥控/start_web.sh" --monitor --port 8771

# 模拟模式，127.0.0.1:8770
"/home/yuan/code/smart_vision/openRobotWholeMachine/outputs/B-XLeRobot键盘遥控/start_web.sh"
```

两块舵机串口由一个实车会话独占。切换网页只读、网页遥控、Xbox 或桌面键盘前，先退出原会话。关闭网页后，可在启动终端按 **Ctrl+C** 停服务。只读页用于看状态，模拟页用于练习键位。

#### 网页键位

实车页显示「实车」「已连接」后，点击页面空白处，松开操作键。先按住 **空格**，等「遥控已启用」再按下表键位。松开空格、按 **Esc**、切换标签页或窗口失焦都会暂停输入。松键后，已受控的机械臂关节会转为当前位置保持。

| 关节或动作 | 左臂 | 右臂 |
| --- | --- | --- |
| 1 号 · 底座旋转 | `Q` / `E` | `U` / `O` |
| 2 号 · 大臂抬落 | `1` / `2` | `7` / `8` |
| 3 号 · 肘部弯伸 | `T` 展开 / `G` 折叠 | `P` / `;` |
| 4 号 · 手腕俯仰 | `R` / `F` | `Y` / `H` |
| 5 号 · 手腕旋转 | `Z` / `C` | `N` / `M` |
| 6 号 · 夹爪合拢 / 打开 | `V` / `B` | `,` / `.` |
| 2–4 号联动平移夹爪 | `W/S/A/D` | `I/K/J/L` |

- 大臂点动用主键盘上方数字键。分号、逗号和句号用英文键位。
- 头部 7 号用 `[` 左转、`]` 右转。头部 8 号用 `PgUp` 抬头、`PgDn` 低头。
- 底盘用 `↑` / `↓` 前进或后退，`←` / `→` 原地转向。

状态面板按左臂、右臂、头部、底盘显示 **17 只舵机**。双臂和头部看实际位置、目标位置及限位，三只轮子看实际与目标速度。各行还显示温度、扭矩、报警和读数时间。

#### 按键无响应时怎么查

| 现象 | 检查与操作 |
| --- | --- |
| 页面未连接、SSH 超时或串口忙 | 在 Legion 试 `ssh xlerobot-b`。确认车载笔记本已唤醒、连上局域网。关闭正在占用串口的遥控或只读会话，再刷新网页。 |
| 「机器人收到的按键」没有变化 | 核对当前是 `8772` 实车遥控页。点击空白处，先松开操作键，再按住空格。输入超时后松开空格，重新启用。 |
| 有按键回执，目标没变 | 看「可控」范围和页面提示。左肘停在折叠上限时，按 `T` 向展开方向退出。左大臂 `1/2` 被拦截时，核对肘部、腕部位置和保持扭矩。 |
| 目标变了，实际没跟上 | 松键，记录姿势、按键、目标和实际值。以同一姿势短拨反向，并核对负载、电流、报警。联动要同时看 2–4 号。 |

用空爪、行程中段做双向短拨，留意松键后的净位移。越限拦截和输入超时可先用虚拟舵机验证。遇到碰擦、线束拉紧或关节顶住，松键并检查现场间隙。

#### 实车限位与点动复测

下表单位为编码器计数。「限位」是舵机标定范围，「可控」是网页软件命令范围。

| 舵机 | 标定范围 | 网页可控范围 |
| --- | --- | --- |
| 左大臂 2 号 | 794–3300 | 818–3276 |
| 右大臂 2 号 | 1288–3774 | 1312–3750 |
| 左肘 3 号 | 848–3068 | **872–2228** |
| 右肘 3 号 | 997–3161 | 1021–3137 |
| 左爪 6 号 | 930–2413 | 在标定范围内开合 |
| 右爪 6 号 | 1366–2921 | 在标定范围内开合 |

- **左肘折叠保护。** 现场在左大臂约 905、左肘 2252 时确认两段臂仍有间隙。程序保留 24 格余量，把折叠目标限制在 **2228**。读到 2231 时，`G` 会被拦截，`T` 仍可展开。左大臂点动允许左肘保持在 **2234** 以内，肘部和腕部均须有保持扭矩。虚拟舵机已验证 2234 允许、2235 拦截，以及联动时左肘的限位和反向退出。
- **网页位置目标差为 48 格。** 12 月 3 日将双臂、夹爪和头部共 14 只舵机的最大目标差统一为 48 格，沿用点动速率和行程保护。这个数是目标位置可以比实际位置领先多少，舵机出力设置沿用原值。新版已在虚拟总线验证双向点动，实车已验证右大臂和双爪的相关动作。
- **夹爪合拢。** 网页用标定下限作为合拢目标。12 月 3 日实车核对左爪下限 930、右爪下限 1366，现场确认右爪空夹可以合拢。松开空格会改用当前读数作为保持目标，夹住薄物后有没有打滑以实测为准。
- **12 月 2 日单关节点动记录。** 双臂 12 只、头部 2 只舵机均双向响应。左大臂 `2`、`1` 松键后分别净移动 33、53 格。此前将左大臂 P 从 24 试到 32 后只短暂移动 9 格，松键回到原位，已恢复 P24。右大臂 P 为 32。
- **联动还有跟随异常。** 实车短拨左臂 `S/D`、右臂 `K/J` 时，对应的 2–4 号收到了目标，但主要是 4 号手腕在动，2、3 号没充分跟上。这几项平移留待复测，调姿时可先用单关节键。
- **停止逻辑已离线验证。** 松键、停用或输入超时（约 0.35 秒）后，已运动关节会用实测位置作为新的保持目标。硬限位测试用虚拟舵机完成，实车以小幅动作验证响应。

### 摄像头

#### 在局域网启动三路实时预览

在 Legion 终端运行脚本。它通过 SSH 启动 B 样机的预览程序，并在 Legion 的局域网地址上开启访问。

```bash
xlerobot-camera.sh
```

脚本装在 `~/.local/bin/xlerobot-camera.sh`。如果终端找不到命令，可用这个路径直接运行。

手机和电脑连接同一局域网，打开终端单独打印的 `http://<Legion 的局域网 IP>:8766/`。预览无需登录。手机打不开时，先在 Legion 用同一个地址确认页面已启动，再核对手机 Wi-Fi 和完整 URL。看完可在启动脚本的终端按 **Ctrl+C** 结束。

- 点击小画面可切换主画面。「单路」模式用下拉框选相机，「全屏」和「抓拍」针对当前主画面。抓拍 JPEG 下载到操作设备的浏览器下载目录。
- 头部 C920 网页预览及抓拍为 **1920×1080**，两路腕部为 **640×480**。标题旁显示实际收到的分辨率。
- 网页抓拍和使用现有 JPEG 的干跑可保持预览。用脚本直接从 C920 取新帧前，在所有占用头部相机的设备上暂停或关闭预览，再等几秒释放相机。
- 键盘可用 `1`–`3` 切换主画面、空格暂停或继续、`F` 全屏、`S` 抓拍。某路画面中断时可点「重连」。

#### 抓一张头部 C920 照片

先暂停或退出实时预览。在 Legion 终端运行，640×480 照片会复制到当前目录并用默认图片查看器打开。需要 1080p 照片时可在网页上选头部相机后点「抓拍」。

```bash
shot="c920-$(date +%Y%m%d-%H%M%S).jpg"
ssh xlerobot-b "~/xlerobot-vision/start_vision.sh capture --save ~/xlerobot-vision/logs/$shot" &&
  scp "xlerobot-b:/home/xlerobot-b/xlerobot-vision/logs/$shot" "./$shot" &&
  xdg-open "./$shot"
```

### 视觉 Agent 干跑

离线模式可从 C920 直接取一帧，也可用 `--input-image` 读取已有 JPEG。直接取图前先释放头部相机。下面三条命令分别用于纸卡、站姿和坐姿。

```bash
ssh xlerobot-b '~/xlerobot-vision/start_vision.sh offline --task paper-card'
ssh xlerobot-b '~/xlerobot-vision/start_vision.sh offline --task approach-person'
ssh xlerobot-b '~/xlerobot-vision/start_vision.sh offline --task approach-seated-person'
```

- 干跑每次处理一帧，只在日志中记录左转、右转、前进或结束，样机不会移动。日志路径会显示在终端，保存在样机的 `~/xlerobot-vision/logs/`。
- 现场验「靠近一个人」时，让一位成人全身入镜，分别站在车体左前、右前和正前方稍远处。每换一个站位运行一次，核对日志中的左转、右转和前进。真人对照与底盘点动待验。
- 坐姿验收请一位成人独自坐着、正脸朝相机。依次在车体左前、右前和正前稍远处对照左转、右转、前进，再用无人画面核对结束。离线版以正脸位置判方向，坐姿由现场确认。
- 云端真人干跑需另行确认参与者同意。Gemini 在 12 月 2 日复查时从样机直连超时，车载 `~/xlerobot-vision/.env` 未配置 `GOOGLE_API_KEY`。

#### 智谱 GLM 视觉干跑

车载私有配置 `~/xlerobot-vision/.env` 在 12 月 2 日确认已配置 `ZHIPU_API_KEY`。复测先用已知场景的合成 JPEG。下面命令发送样机上保存的合成信封图，预期建议左转，终端打印日志路径。

```bash
ssh xlerobot-b 'cd ~/xlerobot-vision &&
  ./start_vision.sh glm --model glm-4.1v-thinking-flash --task paper-card \
    --input-image logs/envelope-directions-2026-12-02-qOAZqg6S/left.jpg \
    --target "a vivid magenta paper envelope with a visible flap" --allow-upload'
```

| 模型 | 已核实状态 |
| --- | --- |
| `glm-4.1v-thinking-flash` | 12 月 3 日用新版车载脚本实测。合成图左、右、空白、居中偏远四项符合预期，近距停止未通过。左侧用例耗时 2140 ms，`executed=false`，日志 `vision-1PaRjUHY.log`。 |
| `glm-4v-flash` | 12 月 2 日通过 C920 桌面单帧到动作日志的流程，日志 `vision-LzANKF6r.log`。 |
| `glm-4.6v-flash` | 现有免费默认模型，12 月 2 日返回 HTTP 429 / 1305，模型访问量过大。 |
| `glm-5.3-flash` | 12 月 3 日在 Legion 通过 Claude Code 的 Coding Plan 试用成功。车载标准 API 实测返回 HTTP 429 / 1113（账户欠费），日志 `vision-NNaLQsE6.log`。 |

12 月 2 日，`glm-4.1v-thinking-flash` 把左侧实拍信封判成前进，见 `vision-7pacwmff.log`。12 月 3 日，`glm-5.3-flash` 对实拍左、右信封分别给出左转和右转，右侧用例在修订提示词后通过。同日另一组实拍信封也判为居中，空桌调用超时。上述测试均为 `executed=false`。实拍上传前先核对将要发送的画面。

详细结果在项目仓库的 `attachments/2026-11-30-B-XLeRobot头部相机与视觉Agent干跑.md`。[智谱 GLM-5.3-Flash 模型文档](https://docs.bigmodel.cn/cn/guide/models/vlm/glm-5.3-flash)

### 信封抓取与靠桌进度

| 事项 | 截至 12 月 4 日的实测状态 |
| --- | --- |
| 大模型发起抓取 | C920 实拍信封经 `glm-5.3-flash` 返回 `pick_envelope`。用已有示教片段核对 93 条遥测及五个点位，通过离线检查，`executed=false`。 |
| 右臂实车 | 手动能把信封抬离桌面。录下的抬起阶段稳定约 3 秒，当时合拢键仍按着。空爪在离桌车位完成进退，实际取物位的间隙及松键后的夹持待验。 |
| 换到木桌 | GLM 识别到桌沿信封。右大臂连续三次回读 1283，低于标定下限 1288，扭矩关闭，抓取未下发。 |
| 靠近桌沿 | 卷尺照片中，上层白色网篮的前沿到木桌边约 **36 cm**。车保持原位，黑白标记纸朝桌内移约 10 cm，C920 算出的变化为 **10.47 cm**。底盘净空与行驶停车仍待验收。 |

遥控照常从 `8772` 进入。示教和离线验收日志在项目仓库 `outputs/B-XLeRobot视觉干跑/logs/`，操作与回读详见 `attachments/2026-12-02-B-XLeRobot网页键盘遥控与验收.md`。

### 小乐机器人部署

12 月 4 日在 Legion 的 RTX 4060 部署了小乐机器人的 ACT 抓取模型。B 样机用合成腕部图和六个关节值测试，收到 100 步动作建议，推理 0.74 秒，未下发运动指令。[Legion 8787](http://127.0.0.1:8787/) 显示 SSH、ACT 和 ROS 安装状态，实车控制台由车载端 ROS 后端提供。语音关闭，服务未设置开机自启。

在 Legion 检查本地服务和车载机的推理通路。

```bash
systemctl --user is-active xlerobot-home-act-gpu xlerobot-home-act-tunnel xlerobot-home-preview
ssh xlerobot-b 'curl -fsS http://127.0.0.1:8786/healthz'
```

车载 ROS 2 Jazzy 已安装，小乐机器人的 `ros2_ws` 已编译 20 个 ROS 包。[8788 隔离控制台](http://127.0.0.1:8788/) 显示头部 C920、右腕和左腕画面，复用 `xlerobot-camera.sh` 启动的相机服务。直接读摄像头取单帧前，先关掉 8766 和 8788 中正在看该相机的页面。状态栏分别显示任务后端未启动、地图未激活和定位未启动。实车取送还需完成三轮全向底盘、相机与传感器、标定和建图的适配。部署版本、联调结果及当前缺项见项目的 [小乐机器人部署与验收](file:///home/yuan/code/smart_vision/openRobotWholeMachine/attachments/2026-12-04-B-XLeRobot小乐机器人部署与验收.md)。

12 月 4 日实拍干跑。右腕 640×480 和 6 个由实测临时换算的关节值送入 ACT，收到 100×6 个动作数值，推理 35.9 ms，`executed=false`。右大臂仍读到 1283，低于下限 1288。进入实车抓取前需核对关节零位、方向及取物姿态。车载日志 `~/xlerobot-vision/logs/act-right-wrist-20261204-9lewrcpk/act-dry-run.json`。

只读复查中右大臂连续 10 次为 1283，扭矩关、无报警。1288 来自 12 月 1 日手动行程采样。旧 Xbox 几何参考换算到当前编码器后，右大臂零位为 2395、肘为 2043，完整 ACT 关节坐标仍待校准。旧示教有实际抓信封的关节读数，复测需同时取得该姿态的右腕画面。

固定车位干跑已接到现有木桌工位。把白信封放在蓝垫前沿，黑白标记留在原位。这条流程自动识别信封、只读核对右臂六轴、检查预抓取条件，并可用当前停车姿态调用 ACT 做诊断。13:10 实测识别和推理通过，右大臂仍低于下限，木桌预抓取待验证。车载日志 `~/xlerobot-vision/logs/fixed-envelope-20261204-wo92m2jp/dry-run.json`。

13:18 经现场确认，只让右大臂低速回限，实际从 1283 回到 **1308**，目标 1312，保持扭矩。原始限位 1288–3774 和零偏未改，其他关节与三轮保持静止。13:19 复拍识别到木桌上的信封，夹爪实际间隙待预抓取到位后验收。

13:32 Legion 重启后恢复 8787、8788、三路相机画面和 ACT。右大臂仍在 **1308**，再次拍到木桌信封，ACT 返回 100×6 个数值，`executed=false`。停车姿势下右大臂和腕部俯仰的临时模型输入超过训练范围，木桌预抓取和间隙仍待验收。重启恢复命令已补到项目部署记录，车载复测日志为 `~/xlerobot-vision/logs/fixed-envelope-20261204-86laoy5q/dry-run.json`。

13:47 [8788 控制台](http://127.0.0.1:8788/) 的「发起取物递送」接入干跑。输入「信封」后点击「开始干跑」，可看到实拍识别、ACT 推理和当前阻塞；三路相机、取消和重提都通过。实车取送仍缺三轮底盘接入、导航测距与地图，以及木桌到右臂的实机标定。项目部署记录含恢复命令及验收日志。

#### 12 月 12 日固定车位胶棒复测

保持车和桌子不动，7 号标记纸平贴在胶棒旁的蓝垫上。关闭占用摄像头的预览后，在 Legion 执行以下命令。车载端独立采集头部和左右腕各 6 张照片，只检查静止画面，结果保存在打印出的目录中。

```bash
ssh xlerobot-b 'PYTHONPATH="$HOME/xlerobot-vision" ~/xlerobot-dev/.venv/bin/python -B ~/xlerobot-vision/fixed-envelope/capture_glue_survey.py'
```

- 查看 `survey.json` 的 `views` 和 `projection_blockers`。退出码 2 表示桌面投影未通过，黑框中间拱起时即使能读出编号也会被拒绝。退出码 0 仅代表能得到平面投影，不能直接用于右臂运动。
- ROS 干跑已区分远处候选与近距目标。出现 `glue_stick_outside_pickup` 表示已看到候选，未调用 ACT。当前仍需复核桌面到右臂的标定、夹口间隙及离桌保持，详见项目「固定车位抓胶棒计划与进度」。

原 7 号纸出现折痕时，可改用小乐仓库 `assets/calibration_boards/head_4x4_ids_0-15_40mm.pdf`，A4 原尺寸单面打印，平贴硬板。每格黑框边长 40 mm，间隙 12 mm。现场能看全 16 格后执行下列命令。

```bash
ssh xlerobot-b 'PYTHONPATH="$HOME/xlerobot-vision" ~/xlerobot-dev/.venv/bin/python -B ~/xlerobot-vision/fixed-envelope/capture_glue_survey.py --board'
```

新模式逐格留出检查。坐标原点在标定板中心，与旧单标记的左上角原点不同。通过后仍需独立验证右臂手眼和预抓取间隙。

### 2026-12-14 恢复动力后的右肩复测

两块串口板可见但 17 个舵机均超时，恢复动力后全部可读。三路相机正常。右肩抬升轴单独点动，目标 1325，读数 1312→1316，关扭矩后 1313。头部画面没有确认有效抬升，本次不能作标定点。底盘无写入。12 月 12 日成功抬臂前，肘部和腕部先到 2409、3138，今天起点是 2393、3165。后续先核对起姿差异和低位受力，暂不增加扭矩。以下命令只复算存档，更新现场目录内的 `optical-check.json`。

```bash
ssh xlerobot-b '~/xlerobot-dev/.venv/bin/python -B ~/xlerobot-vision/logs/power-20261214-7qots0fc/replay_optical.py'
```

### 2026-12-13 复查头部相机和右夹爪 23 号

**右肩方向和抬升复核**。右肩水平读数 1656→1694，23 号在头部画面向右 9.43、向上 31.77 px，支持水平轴沿用正号，不能据此推断机械零位。抬升轴目标 1330，实际 1318，未在 1.6 秒内进入 ±10 格，退出后回读 1312。旧 29 步脚本用 ±12 格。下次先排查低位负载、关节间隙及抬升跟随，禁止把未到位帧当作采样目标。底盘无写入，当前手眼结果未激活。

下列离线命令从日志生成 `shoulder-balanced.json`，不发动作。

```bash
ssh xlerobot-b 'bash -s' <<'REPLAY'
set -e
source /opt/ros/jazzy/setup.bash
source ~/xlerobot-home-service-demo/ros2_ws/install/setup.bash
cd ~/xlerobot-vision/logs
/usr/bin/python3 -B cal-b-20261213-y8avpqnn/replay_shoulder.py
REPLAY
```

**侧照和实拍复查**。旧照片可辨认腕线从外侧垂下，拍摄时尚未装 23 号。当前三路图在 `cal-b-20261213-tta1zs12/`。固定头部重拍 6 帧均解码，原版均超过 1.2 px。三组腕部角度下，头部画面中 23 号朝右下的边都有弯曲迹象。先检查标记背板能否托住整个白边，尤其靠夹爪的角，整面平贴。重新固定后需单独采样。肩部方向及横摆时线缆余量尚未核实。本次未发运动指令。

车载重算只读取旧数据，更新 `cal-b-20261213-iy5vj8et/` 的诊断报告，不改标定配置。

```bash
ssh xlerobot-b 'bash -s' <<'RECHECK'
set -e
source /opt/ros/jazzy/setup.bash
source ~/xlerobot-home-service-demo/ros2_ws/install/setup.bash
cd ~/xlerobot-vision/logs
/usr/bin/python3 -B cal-b-20261213-iy5vj8et/recheck.py
RECHECK
```

**扩大旋转跨度后仍未通过手眼验收**。头部保持 2323、2938，对焦 19。只动右腕两轴，88 帧的腕旋转实测 1253–1629 格，跨度 33.05°。保留漂移选 20 组、另 6 组验证，验证 RMS 0.372 mm / 0.370°，其中 10 个拟合和 1 个验证姿态的角点超差。筛掉超差后，入选组最大旋转 13.71°。全部姿态的固定爪原点估算跨度 0.22、2.63、4.33 mm，仍需两个轴各 50 mm。临时参数仅供离线检查，底盘零写入。新路线只做了视野预测，肩部横摆前还要核对右肘后方线缆与篮口空间。

只读原图和关节日志复算两组结果，输出到新的临时目录。命令不打开串口。

```bash
ssh xlerobot-b 'bash ~/xlerobot-vision/logs/cal-b-20261213-s2e3wal3/replay_wrist.sh'
```

**晚间更新**。补白边后，固定头部 2323、2938，对焦 19，23 号初始识别 6/6 通过。已自动采集并选取 20 个右臂姿态初算，底盘零写入。旋转跨度 8.51°，估算最大单轴跨度 9.43 mm，未达到 30° 及两个轴各 50 mm。静止复拍发现标记一侧两角漂移，独立验证未通过，未启用参数。车载 `~/xlerobot-vision/logs/cal-b-20261213-zddy1152/motion-audit.json` 保存核对结果。标记或相机位置改变后重新采样。

换纸后按同角度复拍，7 组独立复核 RMS 从 1.359 升至 1.733 px。整板旋转 90° 后降至 1.560 px，仍未通过 1 px 要求。14 号从左列移到上排后误差仍最大，原位置附近的 7 号误差仅 0.81 px。优先用平整硬板整面支撑纸张，检查悬空和局部起伏。未启用新参数。对照数据见车载 `~/xlerobot-vision/logs/board-rot90-20261213-fw5jasz_/rotation.json`。

本轮暂停调整纸张，保留校验结果，离线继续。19 张中 18 张检测到唯一胶棒。以旋转后的板中心为原点，X 轴从 0 号指向 3 号，Y 轴从 0 号指向 12 号，胶棒中心投影中位数约 (−263.1, −46.8) mm。未计胶棒高度，不可当作夹爪目标。右臂手眼仍缺多姿态数据。以下命令只重算存档并写 `glue-projection-only.json`。

```bash
ssh xlerobot-b 'source /opt/ros/jazzy/setup.bash && source ~/xlerobot-home-service-demo/ros2_ws/install/setup.bash && cd ~/xlerobot-vision/logs && /usr/bin/python3 -B board-rot90-20261213-fw5jasz_/glue_projection_only.py'
```

桌面用 4×4 的 0–15 号板，单个黑框 40 mm，中心间隔 52 mm。原文件在项目 `upstream/xlerobot_home_service_demo/assets/calibration_boards/head_4x4_ids_0-15_40mm.pdf`，按 A4 原尺寸单面打印。右夹爪用独立的 23 号，黑框 60 mm，四周留白。压平纸时保持机器人不动。

在 Legion 上用以下命令复算 12 月 13 日第一批实拍数据。只读取存档图像和关节记录，不打开串口。车载端用 ROS Jazzy 系统 Python 运行小乐的检测器。项目工具 `outputs/B-XLeRobot视觉干跑/audit_handeye_inputs.py` 已随该批日志保存。

```bash
ssh xlerobot-b 'source /opt/ros/jazzy/setup.bash && source ~/xlerobot-home-service-demo/ros2_ws/install/setup.bash && cd ~/xlerobot-vision/logs && /usr/bin/python3 -B cal-b-20261213-8lts42pz/audit_handeye_inputs.py cal-b-20261213-9b7b1edq cal-b-20261213-qsz1wtt2 cal-b-20261213-8lts42pz --tag-dir cal-b-20261213-id4ftpbg'
```

- `views[].aligned` 按 16 个标记的中心确定每个角的位置，重排成上游所需的右下、左下、左上、右上顺序。对照 `raw` 可发现角点顺序不一致。首批 12 组拟合、7 组复核均未通过 1 px 要求。
- `tag23[].adaptive` 记录另一组参数识别到的编号及误差。当前姿态头部水平 2384、俯仰 2922 时能识别 23 号。6 张读数均超过 1.2 px，同一姿态不能充当多组手眼样本。头部角度仅用于查找标记，不能当作右臂关节目标。未生成实车控制参数。

### 历史调试记录

- 11 月 23–24 日先调试的是后来装在左侧的单臂。11 月 29 日的记录显示右臂从左臂复制了初始标定。
- 较早的排查记录曾列出左肘 **870–3061**、右肘 **1189–2897**、左爪 **941–2380**、右爪 **1425–2530**。右肘曾在启动时读到 **3188**，遥控由此停用右臂。随后一次启动通过双臂检查。停机前可用右摇杆小幅点动，把右臂停在有余量的姿态。若再次越限，先退出遥控并托住右前臂，确认右肘扭矩关闭后再轻调，避免硬掰或直接放宽标定。
- 12 月 1 日左大臂一次点动从 **832** 到 **839**，发出的目标为 **867**。舵机无报警，静止电压 **12.1 V**。当时已加入电流、负载、电压和目标位置回读，现场无法安全收臂，未做收臂姿势对照。

相关记录见 [[2026-11-23至24日 B 样机 SO101 标定与 Xbox 调试]]。
