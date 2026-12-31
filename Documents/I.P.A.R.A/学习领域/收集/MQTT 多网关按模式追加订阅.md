---
createTime: 2026-12-23 13:04
笔记ID: "20261223130400"
multiFile:
multiMedia:
description: 按运行模式保留既有 MQTT 订阅，并在重连时恢复指定设备的精确主题。
笔记类型: 收集笔记
阐述日期:
tags: [MQTT, Python]
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/学习领域/归档/卡片盒笔记主题索引卡/DevOps.canvas|DevOps]]"
---

## MQTT 多网关按模式追加订阅

```meta-bind-embed
[[笔记抬头模块]]
```

> 来自物联网现场接入的独立 Python / Paho 验证示例，用于复现到其他项目。仅使用虚拟主题和本机测试服务，省略生产配置及身份信息。

## 一、原理

先选择当前模式，再组合主设备及额外设备主题。在每次连接成功回调中重新订阅。原始记录保留设备来源，业务汇总以同一对象和时间窗口为键。

## 二、代码

保存为 `check.py`，用本机测试代理演示。

```python
import json
from pathlib import Path
import paho.mqtt.client as mqtt

config = json.loads(Path("demo.json").read_text())
mode = config["modes"][config["active_mode"]]
topics = list(dict.fromkeys([mode["data"], mode["heartbeat"], *mode.get("extra_topics", [])]))
if any(not t or "+" in t or "#" in t for t in topics):
    raise ValueError("Use exact topics only")

def connected(client, userdata, flags, reason, props):
    if reason.is_failure:
        raise RuntimeError(str(reason))
    for topic in topics:
        rc, mid = client.subscribe(topic)
        if rc != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(str(rc))
        print("request", mid, topic)

def ack(client, userdata, mid, reasons, props):
    print("ack", mid, [str(reason) for reason in reasons])

def receive(client, userdata, message):
    print(message.topic, len(message.payload), message.retain)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = connected
client.on_subscribe = ack
client.on_message = receive
client.connect("127.0.0.1", 1883)
client.loop_forever()
```

## 三、配置与命令

将以下文件保存为 `demo.json`。

```json
{"active_mode":"demo","modes":{"demo":{"data":"lab/a/data","heartbeat":"lab/a/heartbeat","extra_topics":["lab/b/data","lab/b/heartbeat"]}}}
```

本机已安装 Mosquitto 及其客户端时，分别在三个终端运行代理、监听器、测试发送命令。

```bash
mosquitto -p 1883
```

```bash
python3 -m venv .venv
.venv/bin/python -m pip install paho-mqtt==2.1.0
.venv/bin/python check.py
```

```bash
for topic in lab/a/data lab/a/heartbeat lab/b/data lab/b/heartbeat; do
    mosquitto_pub -h 127.0.0.1 -t "$topic" -m demo
done
```

## 四、复现 Checklist

- [ ] 四个请求各有成功的订阅回执。
- [ ] 重启测试代理后可重新收到两路消息。
- [ ] 业务端分别验证单路、双路重叠、按分钟汇总。

## 五、踩坑记录

顶层通配配置可能被模式内的单设备配置覆盖。排查时要核对最终加载的主题。收到订阅回执后还要核对消息到达时间、来源和持久化结果。分钟行唯一不能证明传感器报文逐条去重。

## 六、文件清单

`check.py` 和 `demo.json` 为本地演示必需。接入实际项目时替换连接参数、认证方式和接收回调。
