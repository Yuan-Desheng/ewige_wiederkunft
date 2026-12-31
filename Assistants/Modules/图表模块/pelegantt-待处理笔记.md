
```mermaid
gantt
    title 待处理笔记
    dateFormat X
    axisFormat %s

    section 逾期
    紧急处理 : 0, ${dateCount("阐述日期", "overdue", propertyFilter("iscompleted", false))}

    section 今日
    现在处理 : 0, ${dateCount("阐述日期", "today", propertyFilter("iscompleted", false))}

    section 本周
    本周处理 : 0, ${dateCount("阐述日期", "weekRemaining", propertyFilter("iscompleted", false))}

    section 远期
    得空处理 : 0, ${dateCount("阐述日期", "later", propertyFilter("iscompleted", false))}
```
