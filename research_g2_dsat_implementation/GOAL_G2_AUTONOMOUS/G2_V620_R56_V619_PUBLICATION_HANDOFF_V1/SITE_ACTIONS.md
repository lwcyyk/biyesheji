# G2 当前现场操作

在原管理员 Windows PowerShell 窗口（PID 30756）执行下列独立命令。每项发布执行一次，回传最后一行或原样报错。状态不明的项目保留现有文件和槽。

1. 发布 R615 的一个 Supervisor 后继。 [R615 命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V616_R47_R615_PUBLICATION_HANDOFF_V1/SITE_COMMAND.md)
2. 发布 Native V610 的五个后继及独立退出回证。 [V610 命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V617_NATIVE_V610_PROTECTED_PUBLICATION_V1/SITE_COMMAND.md)
3. 发布 R56 V619 的 16 个候选文件和一个新保护目录。 [R56 V619 命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V620_R56_V619_PUBLICATION_HANDOFF_V1/SITE_COMMAND.md)

V577 原句柄只读回证可以独立补齐。在同一窗口运行下列一行并回传 JSON 或原样报错。

```powershell
& 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V588_V577_CONSOLE_CUSTODY_READBACK_V1\read_custody.ps1'
```

这些操作的正式启动次数都为 0。实际发布终态落盘后，普通工具依各自范围回读 File ID、摘要和权限。
