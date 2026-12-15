# V567 修正后的发行者准备取证入口

已有总授权适用于这次必要的机械配对修正。此入口限一次新的准备创建调用，使用独立 V567 目录和单次槽。V545 的 UNKNOWN、启动调用数和原始文件保留，旧额度保持已消耗。

本次只修正 stdout、stderr 读写端的配对。源程序、四个保护对象、SDK、进程描述符、启动环境、身份检查、来源保管、一次恢复、双流 EOF 和收尾判据沿用原冻结范围。正式 Native 额度保持 0 次已用、1 次剩余。此次入口会创建一个准备进程，Entry、ROOT 和 S 创建数为 0。

请在 PID 30756、创建 FILETIME 134406621264898708 的既有管理员 PowerShell 中完整执行下面一行一次。入口会重新核对真实权限、映像、出生时间及 Job 状态。槽已存在、首次失败或不明状态时保留现场。回传最后的退出码或完整报错。

```powershell
if ($PID -ne 30756) { throw 'V567_EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(13392);f.close();assert len(b)==13391 and sha256(b).hexdigest()=='4e732197540b40d6539298adfdd833606f8825a56224501895f94d5a74669a8f';sys.argv=[str(p), '--prepare-issuer-once'];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V567_ISSUER_READINESS_PIPE_DIRECTION_FIX_V1\observe_issuer_readiness.py'; "V567 issuer readiness exit=$LASTEXITCODE"
```

源码为 13391 字节，SHA-256 为 4e732197540b40d6539298adfdd833606f8825a56224501895f94d5a74669a8f。
