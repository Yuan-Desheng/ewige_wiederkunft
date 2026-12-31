---
createTime: 2026-12-15 09:53
笔记ID: "20261215095312"
multiFile:
multiMedia:
description: 两个发信域共用一个汇总报告邮箱时的 DMARC 记录、跨域授权与验收。
笔记类型: 收集笔记
阐述日期:
tags:
  - DNS
  - DMARC
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/工作领域/归档/卡片盒笔记主题索引卡/AI任务邮箱.canvas|AI任务邮箱]]"
---

## 双域名 DMARC 观察与跨域报告

```meta-bind-embed
[[笔记抬头模块]]
```

> 来自 AI 任务邮箱的域名认证配置，涉及飞书邮箱、阿里云和火山引擎。用于复现到其他项目，域名和邮箱已替换为示例。

## 一、原理

两个发信域分别发布观察策略，报告都送至主域的独立邮箱。接收报告的域还要发布一条 TXT，明确同意接收另一个域的报告。只授权指定域，避免通配。

[DMARC 的观察模式](https://www.rfc-editor.org/rfc/rfc9989.html#section-5.1.5)用于了解正常邮件的认证情况。`p=none` 不要求收件方隔离或拒收验证失败的邮件。自动处理邮件的业务系统仍需独立核实发件人身份。

## 二、DNS 记录

以下示例以 `example.com` 为报告接收域，`example.net` 为第二个发信域。替换两个域名后再使用。两家控制台均使用默认线路，TTL 设为 600 秒。

| 所在解析区 | 主机记录 | 类型 | 用途 |
| --- | --- | --- | --- |
| `example.com` | `_dmarc` | TXT | 主域观察 |
| `example.com` | `example.net._report._dmarc` | TXT | [跨域授权](https://www.rfc-editor.org/rfc/rfc9990.html#section-4)，值为 `v=DMARC1` |
| `example.net` | `_dmarc` | TXT | 第二个域观察 |

两条 `_dmarc` 的完整记录值相同。

```text
v=DMARC1; p=none; rua=mailto:dmarc@example.com; fo=1; adkim=r; aspf=r
```

## 三、配置与查询

如经办人无法进入飞书后台，请超级管理员在「企业设置 → 管理员权限 → 管理员角色」中选取或创建具备邮箱权限的角色，添加经办人并保存。按实际需要授权，详见[分配管理员权限](https://www.feishu.cn/hc/zh-CN/articles/360043495213-管理员创建管理员角色及分配权限)。

授权后进入「产品设置 → 邮箱」。在「地址管理 → [邮件组](https://www.feishu.cn/hc/zh-CN/articles/360049067762-管理员创建邮件组)」核对外部来信权限，在「安全与反垃圾 → DKIM 身份验证」核对域名签名状态。

先由邮箱管理员确认专用地址允许外部发信，避免把报告投递到自动创建任务的邮箱。核实自有域的 [DKIM 签名](https://www.feishu.cn/hc/zh-CN/articles/386580981044-管理员为域名配置-dkim)，使用后台生成的选择器和公钥，发布后回到后台验证。保留原有 SPF、MX。

在各解析区查找已有策略，若有则先核对用途，避免同一主机重复发布 DMARC。控制台会追加域名后缀，主机记录按表填写。提交后用下面的命令核查。

```bash
primary=example.com
secondary=example.net
for domain in "$primary" "$secondary"; do
  dig +short MX "$domain"
  dig +short TXT "$domain" | grep -i 'v=spf1'
  for ns in $(dig +short NS "$domain"); do
    dig @"$ns" +norecurse +noall +comments +answer +authority TXT "_dmarc.$domain"
  done
done
for ns in $(dig +short NS "$primary"); do
  dig @"$ns" +norecurse +noall +comments +answer +authority TXT "$secondary._report._dmarc.$primary"
done
```

## 四、复现 Checklist

- [ ] 每个发信域有且仅有一条有效 DMARC 策略，报告地址一致。
- [ ] 在报告接收域查到针对第二个发信域的授权，MX 和 SPF 与变更前一致。
- [ ] 专用邮箱收到两个域的实际汇总报告，确认正常发信来源和转发路径的认证情况。
- [ ] 有足够样本后再评估隔离和拒收，未收到报告时不能据此判断没有误判。

## 五、踩坑记录

- 连续添加多条记录时，控制台可能保留上一次主机名并清空线路。提交前逐项核对完整域名、默认线路和启用状态。
- 刚发布时可能查到旧的 `NXDOMAIN`。查看返回的 SOA 剩余缓存时间，并通过不同网络或公共 DNS 的 HTTPS 接口交叉核对。不要重复新增。
- 如需撤回，仅回退本次变更，并先核实其他域是否仍依赖报告授权。

## 六、变更清单

部署涉及两个 DNS 解析区、一个报告收件地址及各域的 DKIM 状态核验，无需修改业务源码。DNS 可查询与报告实际送达要分别验收。
