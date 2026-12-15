# V935 R56 V912 单次保护发布

在 PID 14520 的已核管理员 Windows PowerShell 运行整行一次。

```powershell
if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617') { throw 'V935_CONSOLE_INSTANCE_CHANGED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(13941);f.close();assert len(b)==13940 and sha256(b).hexdigest()=='178ab5ee8b7ee5674d48d381d4fb6f8e7ef576c71aedbb3afc4e9c6061ac1e4d';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V935_R56_V912_CONSOLE_REBIND_V1\launch_from_existing_console.py'; "R56 V912 publication exit=$LASTEXITCODE"
```
