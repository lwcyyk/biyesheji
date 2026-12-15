# G2 V465 现场入口

以下两项沿用各自的单次范围。请在已核验的管理员 Windows PowerShell 窗口中执行所需代码块。当前窗口 PID 为 30756。发生停止或 UNKNOWN 时保留现场和落盘记录。

## V442 独立发行者诊断

```powershell
if ($PID -ne 30756) { throw 'EXISTING_V442_CONSOLE_REQUIRED' }
$p = 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V442_PROTECTED_ISSUER_BIRTH_LAB_V1\publish_and_observe_v2.py'
$loader = "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(19431);f.close();assert len(b)==19430 and sha256(b).hexdigest()=='34392675b8980ebf19b5fdcda0b40d7e68dc59c0a72faaadf5edcd6a6c5b642d';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
& 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c $loader $p
```

原始回证落在既有 V442 目录。该诊断有独立额度，正式 Native 单列。

## R56 V26 保护发布

```powershell
if ($PID -ne 30756) { throw 'EXISTING_V465_CONSOLE_REQUIRED' }
$p = 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V465_R56_V26_EXISTING_CONSOLE_ENTRY_V2\launch_from_existing_console.py'
$loader = "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(13472);f.close();assert len(b)==13471 and sha256(b).hexdigest()=='43c6303f3e3459c67e383de578196b7d2a1924d19ba530ac6e081e9855f6b068';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
& 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c $loader $p
```

此入口仅执行一次 V26 保护发布。发布后，我会读取原发布进程终态和双流，并用 V464 做独立普通回读。若窗口停在原柄保管，保留窗口和回证，避免重启同一入口。正式 W 仍由自身准入门控制。
