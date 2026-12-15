# V714 权源监听校验的单次现场预检

在原管理员 Windows PowerShell PID 31048 执行整行一次，回传末两行或原样报错。

```powershell
if ($PID -ne 31048 -or $PSVersionTable.PSEdition -ne 'Desktop' -or -not [Environment]::Is64BitProcess) { throw 'V714_EXISTING_ADMIN_WINDOWS_POWERSHELL_REQUIRED' }; $g2Console=[Diagnostics.Process]::GetCurrentProcess(); try {$g2Born=$g2Console.StartTime.ToFileTimeUtc().ToString()} finally {$g2Console.Dispose()}; if ($g2Born -cne '134410971836257375') {throw 'V714_CONSOLE_INSTANCE'}; & 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);n=int(sys.argv[2]);h=sys.argv[3];f=p.open('rb',buffering=0);b=f.read(n+1);f.close();assert len(b)==n and sha256(b).hexdigest()==h;sys.argv=[str(p),*sys.argv[4:]];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p),'FROZEN_BYTES':n,'FROZEN_SHA':h})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V714_NATIVE_JOB_FREE_ENTRY_PREFLIGHT_REQUIRE_FIX_V1\probe.py' 28149 '328fc4ee0596bd9919d991023bac6920f7e2115732f24b3c5b24c214d69e324b' 'e7d09bd10717a938eb33b42e4d728328e8d300702c94fd658ddd2bf84f90fb3f' --console-pid $PID --console-created $g2Born; "V714 preflight exit=$LASTEXITCODE"
```
