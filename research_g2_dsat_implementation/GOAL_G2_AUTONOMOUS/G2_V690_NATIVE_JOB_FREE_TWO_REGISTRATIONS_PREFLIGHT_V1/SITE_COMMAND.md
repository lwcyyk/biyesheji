# V690 Job 外三端点诊断

在 PID 31048 的原管理员 Windows PowerShell 粘贴整行执行一次，回传末两行或原样报错。

```powershell
if ($PID -ne 31048 -or $PSVersionTable.PSEdition -ne 'Desktop' -or -not [Environment]::Is64BitProcess) { throw 'V690_EXISTING_ADMIN_WINDOWS_POWERSHELL_REQUIRED' }; $g2Console=[Diagnostics.Process]::GetCurrentProcess(); try {$g2Born=$g2Console.StartTime.ToFileTimeUtc().ToString()} finally {$g2Console.Dispose()}; if ($g2Born -cne '134410971836257375') {throw 'V690_CONSOLE_INSTANCE'}; & 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);n=int(sys.argv[2]);h=sys.argv[3];f=p.open('rb',buffering=0);b=f.read(n+1);f.close();assert len(b)==n and sha256(b).hexdigest()==h;sys.argv=[str(p),*sys.argv[4:]];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p),'FROZEN_BYTES':n,'FROZEN_SHA':h})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V690_NATIVE_JOB_FREE_TWO_REGISTRATIONS_PREFLIGHT_V1\probe.py' 26650 '4502a38e4dd858af1246efffb691fa1c454a697075f04656bd108266ae698651' '607f37d706b9d766dab37f835cf599cbee392b41e9e96a94dbf991d23bfadedf' --console-pid $PID --console-created $g2Born; "V690 preflight exit=$LASTEXITCODE"
```
