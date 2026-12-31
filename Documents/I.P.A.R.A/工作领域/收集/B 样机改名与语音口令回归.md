---
createTime: 2026-12-24 18:28
笔记ID: "20261224182818"
multiFile:
multiMedia:
description: 同步机器人唤醒、问答自称和页面称呼，保留示教草稿。
笔记类型: 收集笔记
阐述日期:
tags: [机器人, 语音]
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/工作领域/归档/卡片盒笔记主题索引卡/3D打印与机器人.canvas|3D打印与机器人]]"
---

## B 样机改名与语音口令回归
```meta-bind-embed
[[笔记抬头模块]]
```

> 来源为 B 样机 Python 监听和网页控制项目，供同版系统复现。省略内网地址、现场影像与用户语音。

## 一、原理

唤醒词识别、对话身份、网页提示和备用入口分别处理。录音设备和运动逻辑沿用原配置。保留旧名字兼容入口、示教草稿键和已校验的动作包。

## 二、代码

### stage_xiaoda.py

```python
"""Prepare a renamed copy of the B robot files. Never edit a running service."""
import argparse
import ast
from pathlib import Path
import shutil

FILES = (
    "voice/listen.py", "voice/brain.py", "voice/companion.py",
    "console/approach.py", "console/voice_jobs.py", "console/index.html",
    "console/calib.html", "console/skill_center/center.html",
)
# Keep the previous name as a compatibility alias for existing demos.
WAKE = r"(?:[小晓曉]\s*[达達答哒]|小乐|小樂|晓乐)"


def rename(name, source):
    text = source.replace("小乐", "小达")
    if name in ("voice/listen.py", "voice/companion.py"):
        lines = text.splitlines(keepends=True)
        index, = [i for i, line in enumerate(lines) if line.startswith("WAKE = ")]
        pattern = WAKE
        if name.endswith("companion.py"):
            pattern = r"^(?:嗯|啊|诶|哎|喂|那个|你好|嗨|嘿|哈喽)*" + WAKE + "{1,3}"
        lines[index] = f'WAKE = re.compile(r"{pattern}")\n'
        text = "".join(lines)
    elif name == "voice/brain.py":
        text = text.replace("你是办公室移动机器人「小达」的大脑，",
                            "你是办公室移动机器人「小达」，自我介绍时用「小达」这个名字。")
    elif name == "console/index.html":
        text = text.replace("B 样机遥操作", "小达 · B 样机遥操作")
    elif name == "console/skill_center/center.html":
        # Keep the localStorage key so previously taught poses remain accessible.
        text = text.replace('download="xiaole-skills.json"', 'download="xiaoda-skills.json"')
    if text == source or "小达" not in text:
        raise ValueError(f"Unexpected source version: {name}")
    if name.endswith(".py"):
        ast.parse(text, name)
    return text


def stage(original, output):
    if output.exists():
        raise FileExistsError(output)
    for name in FILES:
        src = original / name
        dst = output / name
        text = rename(name, src.read_text(encoding="utf-8"))
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8")
        shutil.copymode(src, dst)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    stage(args.original, args.output)
```

### check_xiaoda.py

```python
"""Isolated checks on a staged copy. No camera, microphone, or robot I/O."""
import ast
from pathlib import Path
import re
import sys
import threading
from unittest.mock import Mock

from stage_xiaoda import FILES


def check(root):
    files = {n: (root / n).read_text(encoding="utf-8") for n in FILES}
    for n, text in files.items():
        assert "小达" in text, n
        assert "小乐" not in "".join(line for line in text.splitlines()
                                  if not line.startswith("WAKE = ")), n
    assert "xiaole.teach.v1" in files["console/skill_center/center.html"]
    assert "小达，过来" in files["console/index.html"]
    assert "小达」这个名字" in files["voice/brain.py"]
    for filename in ("voice/companion.py", "voice/listen.py"):
        line, = [s for s in files[filename].splitlines() if s.startswith("WAKE = ")]
        wake = re.compile(ast.literal_eval(ast.parse(line).body[0].value.args[0]))
        for name in ("小达", "小達", "小答", "晓达", "小乐"):
            assert wake.search(name + "，握手")
        assert not wake.search("到达办公室")
        assert not wake.search("小，过来")
    # Compile only the two routing functions and their regular expressions.
    # No service initialization or imported motion code runs in this check.
    tree = ast.parse(files["voice/listen.py"])
    tree.body = [s for s in tree.body if
                 (isinstance(s, ast.FunctionDef) and s.name in {"handle", "fast_cmd"})
                 or (isinstance(s, ast.Assign) and isinstance(s.targets[0], ast.Name)
                     and s.targets[0].id in {"WAKE", "COME", "SHAKE", "STOP", "FILL"})]
    brain = Mock()
    brain.skills.names.return_value = ["挥手", "举双手"]
    env = dict(re=re, threading=Mock(), brain=brain, BRAIN=True, think=Mock(),
               time=Mock(), busy=threading.Event(), say=Mock(), log=Mock(),
               shut_up=Mock(), auto=Mock(), fast_run=Mock(), FOLLOW_S=30)
    env["time"].time.return_value = 1234
    exec(compile(tree, "isolated_voice", "exec"), env)
    handle = env["handle"]
    handle("小达")
    env["say"].assert_called_with("我在")
    for command in ("挥手", "举双手", "过来", "握手", "你叫什么名字"):
        handle("小达，" + command)
        args = env["threading"].Thread.call_args.kwargs
        assert args["args"][0] == command
        assert args["target"] is env["fast_run" if command in ("挥手", "举双手") else "think"]
    handle("停")
    env["auto"].assert_called_once_with("stop")
    env["BRAIN"] = False
    for command, task in [("过来", "come"), ("握手", "shake")]:
        handle("小达，" + command)
        env["auto"].assert_called_with(task)
    print("PASS: name, wake, dialogue, actions, stop, legacy routes, draft key")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
```

## 三、配置与命令

将两个脚本放到同一目录，使用同版 voice 和 console 源码副本。在离线环境生成新文件并检查。

```bash
out="$(mktemp -d)/ready"
python3 -B stage_xiaoda.py original "$out"
python3 -B check_xiaoda.py "$out"
```

## 四、复现 Checklist

- [ ] 备份、比对文件，确认用户现场能支撑手臂。
- [ ] 急停后核对车轮、任务、手臂和遥测，按原服务联锁更新并重启。
- [ ] 核对网页、相机和麦克风，恢复用户指定的待命状态。
- [ ] 区分口令文字匹配与真人唤醒结果。

## 五、踩坑记录

主页面只在进程启动时读取，更新磁盘文件后还要重启控制台并刷新浏览器。变更本地存储键会让旧示教草稿不可见。

## 六、文件清单

项目 outputs/B-XLeRobot语音/ 下有两份脚本和日期对应的部署说明。原程序仅在车载机备份。另见 [[B 样机 USB 麦克风优先与内置收音回退]]。
