---
createTime: 2026-12-24 18:10
笔记ID: "20261224181008"
multiFile:
multiMedia:
description: 让 Linux 语音监听在 USB 麦克风和内置声卡之间自动切换。
笔记类型: 收集笔记
阐述日期:
tags: [机器人, Linux, ALSA]
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/工作领域/归档/卡片盒笔记主题索引卡/3D打印与机器人.canvas|3D打印与机器人]]"
---

## B 样机 USB 麦克风优先与内置收音回退
```meta-bind-embed
[[笔记抬头模块]]
```

> 来自 B 样机 Linux 语音服务，用于复现到其他项目。省略内部地址、原始录音与识别内容。

## 一、原理

用 ALSA 录音设备枚举决定优先级。原外接麦克风优先，其他 USB 次之，PCH 兜底。运行时复查设备，切换只替换录音子进程。遇到新流标记丢弃上一段的语音缓冲，重建语音活动检测器。

## 二、代码

独立模块 `mic_input.py`，不依赖运动程序。

```python
"""Hot-plug ALSA capture for the B prototype. No speech or robot commands."""
import os
from pathlib import Path
import re
import select
import subprocess
import time


INTERNAL = "plughw:CARD=PCH,DEV=0"


def candidates(preferred, root=Path("/sys/class/sound")):
    """Use capture PCMs only. ALSA card numbers can change on every plug."""
    found = set()
    for pcm in root.glob("pcmC*D*c"):
        match = re.fullmatch(r"pcmC(\d+)D(\d+)c", pcm.name)
        if not match:
            continue
        number, dev = match.groups()
        card = root / ("card" + number)
        try:
            name = (card / "id").read_text().strip()
            usb = any(re.fullmatch(r"usb\d+", p) for p in card.resolve().parts)
        except OSError:  # removed during enumeration
            continue
        device = f"plughw:CARD={name},DEV={dev}"
        if device in (preferred, INTERNAL) or usb:
            found.add(device)
    return sorted(found, key=lambda d: (d == INTERNAL, d != preferred, d))


def choose(devices, retry, now):
    for name in list(retry):
        if name not in devices or retry[name] <= now:
            del retry[name]
    return next((d for d in devices if d not in retry), None)


def _read(pipe, size):
    data = bytearray()
    while len(data) < size:
        if not select.select([pipe], [], [], 2)[0]:
            raise TimeoutError("麦克风无数据")
        chunk = os.read(pipe.fileno(), size - len(data))
        if not chunk:
            raise EOFError("录音中断")
        data.extend(chunk)
    return bytes(data)


def _close(proc):
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=1)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
    proc.stdout.close()


def capture(preferred, preferred_gain, rate, samples, log):
    """Yield (frame, gain). None marks a new stream, never join two utterances."""
    retry = {}
    while True:
        device = choose(candidates(preferred), retry, time.monotonic())
        if device is None:
            time.sleep(0.5)
            continue

        gain = preferred_gain if device == preferred and device != INTERNAL else 1.0
        proc = subprocess.Popen(
            ["arecord", "-q", "-D", device, "-f", "S16_LE", "-r", str(rate),
             "-c", "1", "-t", "raw"], stdout=subprocess.PIPE, bufsize=0)
        ready = False
        try:
            # The Dell analog input saturates briefly when capture starts.
            warmup = 1.5 if device == INTERNAL else 0.15
            for _ in range(round(warmup * rate / samples)):
                _read(proc.stdout, samples * 2)
            ready = True
            log("麦克风已就绪", device, "增益", gain)
            yield None, gain
            check_at = time.monotonic() + 1
            while True:
                frame = _read(proc.stdout, samples * 2)
                now = time.monotonic()
                if now >= check_at:
                    if choose(candidates(preferred), retry, now) != device:
                        break
                    check_at = now + 1
                yield frame, gain
        except (EOFError, OSError) as exc:
            log("麦克风不可用，重新选择", device, str(exc))
            retry[device] = time.monotonic() + (3 if ready or device == INTERNAL else 30)
        finally:
            _close(proc)
```

## 三、配置与核对

```bash
arecord -l
cat /proc/asound/cards
python3 - <<'CHECK'
from mic_input import candidates
print(candidates("plughw:CARD=Microphone,DEV=0"))
CHECK
```

用设备实际卡名匹配。原外接麦克风的增益为 6，内置为 1。以 16000 Hz、每帧 480 个样本读入，记录最新就绪设备。核对采集进程实际选用的设备及采集指针变化。

## 四、复现 Checklist

- [ ] 备份监听脚本与启动服务，确认双臂有支撑、急停生效、底盘静止。
- [ ] 仅重启语音服务，核对收音、唤醒、原命令路由和联锁。
- [ ] 实物插入、拔下和再次插入 USB 麦克风，确认没有双重监听。

## 五、踩坑记录

启动首秒有削波，预热后再送入检测。服务运行时仍可能没有输入，应检查实际采集设备。系统启动日志可显示首选设备，实际设备以最新就绪日志为准。

## 六、文件清单

项目 `outputs/B-XLeRobot语音/` 下有独立模块、监听增量补丁、离线测试和部署说明。此次实测内置收音，USB 热插拔用模拟设备验证。
