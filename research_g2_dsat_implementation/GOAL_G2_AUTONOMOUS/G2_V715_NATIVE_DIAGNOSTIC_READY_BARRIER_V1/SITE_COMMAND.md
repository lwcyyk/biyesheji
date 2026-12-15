# V715 就绪屏障的单次现场预检

在重启后核验过的管理员 Windows PowerShell PID 11848 里执行整行一次，回传末两行或原样报错。

```powershell
if ($PID -ne 11848 -or $PSVersionTable.PSEdition -ne 'Desktop' -or -not [Environment]::Is64BitProcess) { throw 'V715_EXISTING_ADMIN_WINDOWS_POWERSHELL_REQUIRED' }; $g2Console=[Diagnostics.Process]::GetCurrentProcess(); try {$g2Born=$g2Console.StartTime.ToFileTimeUtc().ToString()} finally {$g2Console.Dispose()}; if ($g2Born -cne '134411094075636605') {throw 'V715_CONSOLE_INSTANCE'}; & 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);n=int(sys.argv[2]);h=sys.argv[3];f=p.open('rb',buffering=0);b=f.read(n+1);f.close();assert len(b)==n and sha256(b).hexdigest()==h;sys.argv=[str(p),*sys.argv[4:]];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p),'FROZEN_BYTES':n,'FROZEN_SHA':h})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V715_NATIVE_DIAGNOSTIC_READY_BARRIER_V1\probe.py' 30071 '6e2f302863dabf47ff70b1f2596d42b24ab9fe1b15e3dedb1f379245b1727be6' 'e7d09bd10717a938eb33b42e4d728328e8d300702c94fd658ddd2bf84f90fb3f' --console-pid $PID --console-created $g2Born; "V715 preflight exit=$LASTEXITCODE"
```
