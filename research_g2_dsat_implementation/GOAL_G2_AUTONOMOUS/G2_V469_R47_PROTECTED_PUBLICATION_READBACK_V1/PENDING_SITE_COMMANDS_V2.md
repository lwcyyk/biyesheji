# 后续两项现场命令

在原管理员 Windows PowerShell 控制台执行。若提示符仍为 `>>`，先按 Ctrl+C。每个代码块都是一条独立命令，按顺序分别粘贴。若已出现启动槽或回证，保留本次现场。

## V442 诊断

```powershell
if ($PID -ne 30756) { throw 'EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(19431);f.close();assert len(b)==19430 and sha256(b).hexdigest()=='34392675b8980ebf19b5fdcda0b40d7e68dc59c0a72faaadf5edcd6a6c5b642d';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V442_PROTECTED_ISSUER_BIRTH_LAB_V1\publish_and_observe_v2.py'; "V442 exit=$LASTEXITCODE"
```

## R56 V26 保护发布

```powershell
if ($PID -ne 30756) { throw 'EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(13472);f.close();assert len(b)==13471 and sha256(b).hexdigest()=='43c6303f3e3459c67e383de578196b7d2a1924d19ba530ac6e081e9855f6b068';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V465_R56_V26_EXISTING_CONSOLE_ENTRY_V2\launch_from_existing_console.py'; "R56 V26 exit=$LASTEXITCODE"
```

只需回传两项退出码。若报错或停在原柄保管，回传第一条错误或停点并保留窗口与落盘文件。
