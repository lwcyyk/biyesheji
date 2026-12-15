# R56 V619 单次保护发布

在 PID 30756 的原管理员 Windows PowerShell 窗口执行整行一次，并回传实际退出码或原样报错。

```powershell
if ($PID -ne 30756) { throw 'V620_EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(13559);f.close();assert len(b)==13558 and sha256(b).hexdigest()=='cca9767ae9e75f093e8500e5a3f9f469d8cdc9eeedcb2315fd620ccf388d8b66';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V620_R56_V619_PUBLICATION_HANDOFF_V1\launch_from_existing_console.py'; "R56 V619 publication exit=$LASTEXITCODE"
```
