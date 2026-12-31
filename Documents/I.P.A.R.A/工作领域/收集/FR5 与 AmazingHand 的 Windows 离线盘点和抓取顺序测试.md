---
createTime: 2026-12-30 17:11
笔记ID: "20261230171116"
multiFile:
multiMedia:
description: 仅枚举本机可见的 USB 串口，用合成事件验证抓持、低抬、放回和释放的必要顺序。
笔记类型: 收集笔记
阐述日期:
tags:
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/工作领域/归档/卡片盒笔记主题索引卡/3D打印与机器人.canvas|3D打印与机器人]]"
---

## FR5 与 AmazingHand 的 Windows 离线盘点和抓取顺序测试

```meta-bind-embed
[[笔记抬头模块]]
```

> 用于复现到其他项目。来源为 openRobotWholeMachine 的 Windows PowerShell 与 Python 离线检查。省略现场网络、人员、邮件和授权资料。

## 一、原理

将系统识别、外设通信、机械动作和抓取结果分开记录。电脑端检查只读本地即插即用信息，筛选历史匹配的适配器。另用纯 Python 检查事件顺序。设备可以不接，人工合成的事件不能当作现场证据。

## 二、代码

### inventory.ps1

```powershell
# Windows PowerShell 5.1+. Local PnP enumeration only. Never opens a port.
$ErrorActionPreference = 'Stop'
$ports = @(Get-CimInstance -ClassName Win32_PnPEntity -Filter "PNPClass='Ports' AND Present=TRUE")
$observed = @(foreach ($item in $ports) {
    if ($item.Name -notmatch '\((COM[0-9]+)\)') { continue }
    $port = $Matches[1]
    $usb = if ($item.DeviceID -match 'VID_[0-9A-F]{4}&PID_[0-9A-F]{4}') {
        $Matches[0].ToUpperInvariant()
    } else { 'unknown' }
    [pscustomobject]@{
        Port = $port
        UsbId = $usb
        Status = $item.Status
        DriverError = $item.ConfigManagerErrorCode
        MatchesPreviousAdapter = ($usb -eq 'VID_1A86&PID_55D3')
    }
})
$found = @($observed | Where-Object { $_.MatchesPreviousAdapter })
$state = if ($found.Count -eq 0) {
    'NO_MATCH'
} elseif ($found.Count -gt 1) {
    'AMBIGUOUS'
} elseif ($found[0].Status -ne 'OK' -or $found[0].DriverError -ne 0) {
    'CHECK_DRIVER'
} else {
    'USB_CANDIDATE_ONLY'
}
[pscustomobject]@{
    Time = [DateTimeOffset]::Now.ToString('o')
    PowerShell = $PSVersionTable.PSVersion.ToString()
    GitAvailable = [bool](Get-Command git.exe -CommandType Application -ErrorAction SilentlyContinue)
    PyLauncherAvailable = [bool](Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue)
    Ports = $observed
    Result = $state
    NotTested = @('Serial communication', 'Servo power and identity', 'FR5', 'Motion')
} | ConvertTo-Json -Depth 4
```

### test_sequence.py

```python
"""Offline acceptance examples using synthetic observations. No hardware API."""

import unittest

# Each token represents an independently observed fact, never a command.
EXPECTED = (
    "ready",
    "pregrasp_clear",
    "arm_still_at_grasp",
    "grip_verified",
    "clear_of_support",
    "stable_hold",
    "supported_and_arm_still",
    "released",
    "retreated",
)


def check_trial(observations):
    """Return the first discrepancy. Do not resume a trial after a fault."""
    for index, fact in enumerate(observations):
        if index >= len(EXPECTED) or fact != EXPECTED[index]:
            return "rejected", index, fact
    if len(observations) < len(EXPECTED):
        return "incomplete", len(observations), EXPECTED[len(observations)]
    return "complete", len(EXPECTED), None


class TrialOrder(unittest.TestCase):
    def test_complete_example(self):
        self.assertEqual(check_trial(EXPECTED)[0], "complete")

    def test_partial_and_empty_records(self):
        for step, fact in enumerate(EXPECTED):
            with self.subTest(step=step):
                self.assertEqual(check_trial(EXPECTED[:step]), ("incomplete", step, fact))

    def test_no_lift_without_grip_evidence(self):
        record = EXPECTED[:3] + EXPECTED[4:]
        self.assertEqual(check_trial(record), ("rejected", 3, "clear_of_support"))

    def test_no_release_above_support(self):
        record = EXPECTED[:6] + EXPECTED[7:]
        self.assertEqual(check_trial(record), ("rejected", 6, "released"))

    def test_command_ack_does_not_prove_contact(self):
        self.assertEqual(check_trial(EXPECTED[:3] + ("ack",))[0], "rejected")

    def test_fault_followed_by_normal_events_still_fails(self):
        for fault in ("link_lost", "stale_feedback", "slip", "timeout", "stop"):
            for step in range(len(EXPECTED)):
                with self.subTest(step=step, fault=fault):
                    record = EXPECTED[:step] + (fault,) + EXPECTED[step:]
                    self.assertEqual(check_trial(record), ("rejected", step, fault))

    def test_repeated_or_extra_events(self):
        for step in range(len(EXPECTED)):
            record = EXPECTED[: step + 1] + EXPECTED[step:]
            self.assertEqual(check_trial(record)[0], "rejected")


if __name__ == "__main__":
    unittest.main()
```

## 三、配置与命令

把上面两个文件保存到同一目录。使用 Windows PowerShell 5.1 和独立的 Python 3.12，无需第三方包。

```powershell
py -0p
powershell.exe -NoProfile -File .\inventory.ps1
py -3.12 -I -B .\test_sequence.py -v
```

## 四、复现 Checklist

- [ ] 上一台设备的适配器标识只作候选线索，换硬件时先核实。
- [ ] 核对当前在场的串口和状态，多台同型控制板不能靠端口号盲选。
- [ ] 7 个顺序测试通过，异常后补齐事件依然判为失败。
- [ ] 单独登记未验证的手部通信、供电、实际动作和承载。

## 五、踩坑记录

- Windows 上的默认 Python 可能来自无关环境，用启动器明确选择，不覆盖旧环境。
- 命令已收到无法说明手指接触有效。低抬前要有独立抓持证据，松手前要确认已被托住。测试只校验顺序，现场必须另核实物。
- 跨机核对文件摘要时，Git 自动转换文本行尾可能引起差异。先比较提交，再按属性检查文本。二进制文件应逐字节一致。

## 六、文件清单

| 文件 | 用途 |
| --- | --- |
| `checks/inventory.ps1` | Windows 只读枚举 |
| `checks/test_sequence.py` | 合成事件顺序回归 |
| `record.md` | 可选的现场记录模板 |

物理固定与线束另见 [[FR5 六点理线夹的建模与 A1 合盘校验]]。
