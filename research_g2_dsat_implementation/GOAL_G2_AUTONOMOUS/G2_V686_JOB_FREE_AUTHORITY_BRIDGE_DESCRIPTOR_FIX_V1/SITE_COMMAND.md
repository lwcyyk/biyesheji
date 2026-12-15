# V686 已核管理员控制台的描述符诊断

在 PID 31048 的原管理员 Windows PowerShell 执行整行一次。回传末两行或原样报错。

```powershell
if ($PID -ne 31048 -or $PSVersionTable.PSEdition -ne 'Desktop' -or -not [Environment]::Is64BitProcess) { throw 'V686_EXISTING_ADMIN_WINDOWS_POWERSHELL_REQUIRED' }; $g2Console=[Diagnostics.Process]::GetCurrentProcess(); try {$g2Born=$g2Console.StartTime.ToFileTimeUtc().ToString()} finally {$g2Console.Dispose()}; if ($g2Born -cne '134410971836257375') {throw 'V686_CONSOLE_INSTANCE'}; & 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);n=int(sys.argv[2]);h=sys.argv[3];f=p.open('rb',buffering=0);b=f.read(n+1);f.close();assert len(b)==n and sha256(b).hexdigest()==h;sys.argv=[str(p),*sys.argv[4:]];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p),'FROZEN_BYTES':n,'FROZEN_SHA':h})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V686_JOB_FREE_AUTHORITY_BRIDGE_DESCRIPTOR_FIX_V1\probe.py' 21031 'b2f623a2f83655ac87e17ab4b9885043a53fd400566bf686d7ea18f7288edb9a' '6a66ac0c4582ea7874c47ae50fa61dfd454f67a19fcd606999fe30dce4de0712' --console-pid $PID --console-created $g2Born; "V686 preflight exit=$LASTEXITCODE"
```
