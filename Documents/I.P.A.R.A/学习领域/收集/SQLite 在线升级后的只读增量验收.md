---
createTime: 2026-12-16 10:07
笔记ID: "20261216100701"
multiFile:
multiMedia:
description: 对照 SQLite 发布前快照与运行库，区分正常追加、历史变更和统计口径差异。
笔记类型: 收集笔记
阐述日期:
tags:
  - SQLite
  - DevOps
aliases:
cssclasses:
卡片盒笔记主题:
  - "[[Documents/I.P.A.R.A/学习领域/归档/卡片盒笔记主题索引卡/DevOps.canvas|DevOps]]"
---

## SQLite 在线升级后的只读增量验收

> 来自幼儿园现场系统的 Python、SQLite 发布验收方法，用于复现到其他项目。示例已脱敏，采用通用文件路径。

## 一、原理

用发布前快照固定稳定的自增主键上界，对两个库的历史范围逐行按序摘要，再单独统计之后的新增。适用于列顺序不变且 rowid 稳定的追加表。允许纠错的表要另核审计日志。

## 二、代码

将下面的完整示例保存为 verify.py。仅输出总数和比对结果。

```python
from pathlib import Path
import hashlib
import sqlite3
import sys
from contextlib import closing

def connect(path):
    db = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)
    db.execute('PRAGMA query_only=ON')
    db.execute('BEGIN')
    return db

def digest(db, cutoff):
    h = hashlib.sha256()
    n = 0
    for row in db.execute('SELECT rowid, * FROM meals WHERE rowid<=? ORDER BY rowid', (cutoff,)):
        h.update(repr(row).encode('utf-8'))
        h.update(bytes([10]))
        n += 1
    return n, h.digest()

with closing(connect(sys.argv[1])) as old, closing(connect(sys.argv[2])) as live:
    for conn in (old, live):
        assert conn.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert not conn.execute('PRAGMA foreign_key_check').fetchone()
    limit = old.execute('SELECT coalesce(max(rowid),0) FROM meals').fetchone()[0]
    baseline = digest(old, limit)
    result = digest(live, limit)
    print('旧行数', baseline[0], '历史内容一致', result == baseline)
    print('边界后新增行数', live.execute('SELECT count(*) FROM meals WHERE rowid>?', (limit,)).fetchone()[0])
    if result != baseline:
        raise SystemExit('历史发生变化，按稳定业务主键进一步核实')
```

## 三、配置与命令

使用 Python 3 标准库，在已有只读权限的环境内执行。替换为实际文件路径，其他项目按表结构调整表名。

```bash
python3 verify.py before.db current.db
```

## 四、复现 Checklist

- [ ] 确认备份为一致的在线快照，核实旧表字段与主键。
- [ ] 完整性、外键、历史摘要、新增业务时间依次复核。
- [ ] 将事件去重人数、识别成功人数和页面人数分别对照，只导出汇总。

## 五、踩坑记录

运行库写入时不使用 immutable 模式。WAL 相关共享文件需要事先存在且可读。表重建或 VACUUM 可能导致 rowid 改变，此时改用稳定业务主键。两次独立抽样间可能有正常增长。

## 六、文件清单

必需 verify.py、发布前一致快照、授权可读的运行库及其配套 WAL 文件。复核界面时另需当前发布模板和隔离测试账号。
