---
createTime: 2026-04-27 16:08
笔记ID: 20260427160850
multiFile:
multiMedia:
description:
笔记类型: 收集笔记
阐述日期:
tags:
  - AI
  - Skill
  - 动画
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/学习领域/归档/卡片盒笔记主题索引卡/Artificial Intelligence.canvas|Artificial Intelligence]]"
---

##  Skill
```meta-bind-embed
[[笔记抬头模块]]
```
<progress value="10" max="100" style="width: 100%;"></progress>

**[AI-Animation-Skill](https://github.com/Unclecheng-li/AI-Animation-Skill)**
使用 AI 生成 HTML 演示动画的工具集，让视频创作者能够快速将科普文本转换为炫酷的演示动画。

### Codex 用户级 Flow Lean 和机器人技能（2026-12-29）

目标是跨项目使用简洁表达，涉及 SO101 时优先读取 LeRobot。在新会话验证，安装、允许自动调用和真实读取分别留证。

1. 先对用户级和项目级技能执行 `skills/list`，排除重名，确认没有覆盖全局指令的 `AGENTS.override.md`。保留原始全局指令备份。
2. 从 [Flow Lean](https://github.com/FlorianBruniaux/flow-lean/tree/eebb401d9855ee705880f46b600f95c62410d452/skills/flow-lean) 和 [Robotics Agent Skills](https://github.com/arpitg1304/robotics-agent-skills/tree/d55c5290d0876ea758fcf5f5af983105ad67e30b/skills) 获取对应目录。使用内置安装工具校验和复制整个技能目录到 `~/.agents/skills/`。按仓库版本保留 references、scripts、evals 和许可证。不要把评测样例里嵌套的同名文件装成第二份。
3. 在 `~/.codex/AGENTS.md` 追加以下偏好。

```markdown
## Flow Lean 默认表达

- 每个新会话处理首个任务时，自动读取并应用用户级技能 `flow-lean` 的 `SKILL.md`，默认使用 `concise` 模式。后续任务沿用，除非用户另有要求。先做事、先给结论，用简洁直接的语言说明结果。用户要求详细讲解时再展开。
- 已获授权、能够自主完成的操作直接做，减少无意义的解释和重复确认。遇到错误主动分析原因、修复并验证。已验证通过的步骤没有新证据就不重复执行。保留必要的安全检查、重要风险提示和真实的验证边界。

## 机器人调试技能选择

- 涉及 SO101、SO-101、SO-ARM101、LeRobot、机械臂、主从臂联调、舵机校准或遥操作时，自动按问题选用已安装的技能，先阅读相应的 `SKILL.md` 并应用，无需用户输入 @Skill。涉及 SO101 系列、LeRobot 或其主从臂跟随问题时优先使用 `lerobot`。
- 按需补充技能。ROS 2 节点和通信使用 `ros2`，软件架构和控制逻辑使用 `robotics-software-principles`，仿真、测试和回归验证使用 `robotics-testing`，设备启动、服务依赖和系统联调使用 `robot-bringup`。只加载与当前问题相关的技能。
- 分清官方硬性要求、设备实际限制和一般性建议，说明关键判断的依据。不得自行增加没有技术依据的限制或前置条件。
```

4. 通过桌面内置 Codex 和独立 CLI 的 `skills/list` 强制刷新，检查项目与主目录下均为用户级、各一份且启用。两次独立只读会话分别使用「帮我检查当前项目的运行环境。」和「SO101 主臂动了，但是从臂不跟随，帮我排查原因。」。按工具返回的 SKILL.md 正文及成功状态判断加载。两条均完整命中 flow-lean，第一条完整命中 robot-bringup，第二条完整命中 lerobot。未触发 ros2、robotics-software-principles 和 robotics-testing。
5. 备份、文件校验清单和测试摘要在本机 `~/.codex/backups/skill-install-20261229-112246/`。Git 克隆失败时可以使用同一作者的 GitHub 源码归档，并核对目录及版本。测试没有连接机器人。
