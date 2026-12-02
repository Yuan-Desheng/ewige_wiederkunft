---
createTime: 2026-11-30 13:11
笔记ID: "20261130131134"
multiFile:
multiMedia:
description: XLeRobot B 样机的 SSH、Xbox 遥控、三路摄像头预览和视觉 Agent 干跑入口。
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

### SSH 和整车遥控

免密登录

```bash
ssh xlerobot-b
```

从自己的电脑直接启动整车 Xbox 遥控。先连接蓝牙 Xbox 手柄，松开按键并让摇杆回中。

```bash
ssh xlerobot-b /home/xlerobot-b/xlerobot-dev/start_xbox.sh
```

按 IP 用密码登录。先把占位符换成登录密码，或用下一条命令交互输入。

```bash
sshpass -p '【已脱敏】' ssh -p 22 xlerobot-b@192.168.66.93
ssh -p 22 xlerobot-b@192.168.66.93
```

查看遥控日志

```bash
ssh xlerobot-b 'journalctl --user -u xlerobot-b-official-xbox.service -n 20 -f'
```

按手柄的 **View** 键（两个方框）退出整车遥控。

### 摄像头

#### 在局域网启动三路实时预览

在 Legion 终端运行脚本。它通过 SSH 启动 B 样机的预览程序，并在 Legion 的局域网地址上开启访问。

```bash
xlerobot-camera.sh
```

脚本装在 `~/.local/bin/xlerobot-camera.sh`。如果终端找不到命令，可用这个路径直接运行。

终端会单独打印地址。同一局域网中的电脑和手机可同时打开 [三路实时预览](http://192.168.66.92:8766/)，无需登录。若 Legion 的 IP 变化，使用终端刚打印的地址。看完先关网页，再在启动预览的终端按 **Ctrl+C** 停止。

- 点击小画面可设为主画面。切到「单路」后，用下拉框选相机。「全屏」和「抓拍」针对当前主画面，抓拍下载到 Legion。
- 头部 C920 网页预览及网页抓拍为 **1920×1080**，两路腕部相机为 **640×480**。主画面标题旁会显示收到的实际分辨率。
- 抓图或视觉干跑前，在所有观看设备上暂停或关闭预览，再等几秒让相机释放。做完点「继续」。某路画面中断时可点「重连」。
- 键盘可用 `1`–`3` 切换主画面、空格暂停或继续、`F` 切换全屏、`S` 抓拍。

#### 抓一张头部 C920 照片

先暂停或退出实时预览。在 Legion 终端运行，640×480 照片会复制到当前目录并用默认图片查看器打开。需要 1080p 照片时可在网页上选头部相机后点「抓拍」。

```bash
shot="c920-$(date +%Y%m%d-%H%M%S).jpg"
ssh xlerobot-b "~/xlerobot-vision/start_vision.sh capture --save ~/xlerobot-vision/logs/$shot" &&
  scp "xlerobot-b:/home/xlerobot-b/xlerobot-vision/logs/$shot" "./$shot" &&
  xdg-open "./$shot"
```

### 视觉 Agent 干跑

先暂停或退出相机预览，等几秒释放 C920。从 Legion 启动找纸卡、站姿或坐姿验收。

```bash
ssh xlerobot-b '~/xlerobot-vision/start_vision.sh offline'
ssh xlerobot-b '~/xlerobot-vision/start_vision.sh offline --task approach-person'
ssh xlerobot-b '~/xlerobot-vision/start_vision.sh offline --task approach-seated-person'
```

- 干跑每次处理一帧，只在日志中记录左转、右转、前进或结束，样机不会移动。日志路径会显示在终端，保存在样机的 `~/xlerobot-vision/logs/`。
- 现场验「靠近一个人」时，让一位成人全身入镜，分别站在车体左前、右前和正前方稍远处。每换一个站位运行一次，核对日志中的左转、右转和前进。真人对照与底盘点动待验。
- 坐姿验收请一位成人独自坐着、正脸朝相机。依次在车体左前、右前和正前稍远处对照左转、右转、前进，再用无人画面核对结束。离线版以正脸位置判方向，坐姿由现场确认。GLM 版将启动命令中的任务改成 `approach-seated-person`，模型会根据人物和椅子是否清楚判断坐姿。
- Gemini 版需要样机能访问 Google 的 API，并在样机 `~/xlerobot-vision/.env` 配置 `GOOGLE_API_KEY`。11 月 30 日复核时直连超时，本机也尚未配置密钥。启用 Gemini 会把测试画面和任务指令发给 Google，拍到测试人员时需先取得同意。

#### 智谱 GLM 视觉干跑

样机的私有 `~/xlerobot-vision/.env` 已配置 `ZHIPU_API_KEY`。机器人接入的是智谱开放平台免费视觉模型 `glm-4.6v-flash`。11 月 30 日用合成图测试时接口返回 429 / 1305，表示模型访问量过大。

暂停或退出相机预览后，确认参与者同意，才能启动下面的测试。命令会把当前 C920 测试画面和任务指令发送给智谱 AI，选择的动作只写日志。

```bash
ssh xlerobot-b '~/xlerobot-vision/start_vision.sh glm --task approach-person --allow-upload'
```

[智谱免费视觉模型文档](https://docs.bigmodel.cn/cn/guide/models/free/glm-4.6v-flash)

### 底盘与双臂

- 十字键上下控制前进和后退，左右控制原地转向，松开即停车。直行目标设为 **0.27 m/s**，实车带载速度待测。
- LT 控制左爪，RT 控制右爪。每按一次切换开合，松开保持。
- 11 月 23–24 日先调试的是后来装在左侧的单臂。11 月 29 日的记录显示右臂从左臂复制了初始标定。
- 2026-12-01 样机当前标定为左肘 **870–3061**、右肘 **1189–2897**、左爪 **941–2380**、右爪 **1425–2530**，单位为编码器计数。右肘曾在启动时读到 **3188**，遥控由此停用右臂。随后一次启动通过双臂检查。停机前可用右摇杆小幅点动，把右臂停在有余量的姿态。若再次越限，先退出遥控并托住右前臂，确认右肘扭矩关闭后再轻调，避免硬掰或直接放宽标定。

相关记录见 [[2026-11-23至24日 B 样机 SO101 标定与 Xbox 调试]]。
