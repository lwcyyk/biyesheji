# V696 Job 外 Entry 原柄诊断

在 PID 31048 的原管理员 Windows PowerShell 粘贴整行执行一次，回传末两行或原样报错。

```powershell
if ($PID -ne 31048 -or $PSVersionTable.PSEdition -ne 'Desktop' -or -not [Environment]::Is64BitProcess) { throw 'V696_EXISTING_ADMIN_WINDOWS_POWERSHELL_REQUIRED' }; $g2Console=[Diagnostics.Process]::GetCurrentProcess(); try {$g2Born=$g2Console.StartTime.ToFileTimeUtc().ToString()} finally {$g2Console.Dispose()}; if ($g2Born -cne '134410971836257375') {throw 'V696_CONSOLE_INSTANCE'}; & 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);n=int(sys.argv[2]);h=sys.argv[3];f=p.open('rb',buffering=0);b=f.read(n+1);f.close();assert len(b)==n and sha256(b).hexdigest()==h;sys.argv=[str(p),*sys.argv[4:]];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p),'FROZEN_BYTES':n,'FROZEN_SHA':h})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V696_NATIVE_JOB_FREE_ENTRY_BOUND_WITNESS_PREFLIGHT_V1\probe.py' 28101 'd42abc7779d940debdd86883243d5309bfb6b98a96581dc2e9d9799ecf2c2989' 'e7d09bd10717a938eb33b42e4d728328e8d300702c94fd658ddd2bf84f90fb3f' --console-pid $PID --console-created $g2Born; "V696 preflight exit=$LASTEXITCODE"
```
