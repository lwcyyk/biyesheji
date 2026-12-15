# R56 V771 单次保护发布

在 PID 11848 的原管理员 Windows PowerShell 窗口执行整行一次，并回传实际退出码或原样报错。

```powershell
if ($PID -ne 11848) { throw 'V772_EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(13560);f.close();assert len(b)==13559 and sha256(b).hexdigest()=='09edc211bf504e122b0ad0adaa4b29b688f3219ddc060f83ea0e0c20c428e94d';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V772_R56_V771_PROTECTED_PUBLICATION_HANDOFF_V1\launch_from_existing_console.py'; "R56 V771 publication exit=$LASTEXITCODE"
```
