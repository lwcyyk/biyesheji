# V677 Job 外权源连接诊断

在从 Windows 桌面打开的管理员 Windows PowerShell 中执行整行一次。回传退出码或原样报错。

```powershell
if ($PSVersionTable.PSEdition -ne 'Desktop' -or -not [Environment]::Is64BitProcess) { throw 'V677_WINDOWS_POWERSHELL_DESKTOP_REQUIRED' }; $g2Console = [Diagnostics.Process]::GetCurrentProcess(); try { $g2Born = $g2Console.StartTime.ToFileTimeUtc().ToString() } finally { $g2Console.Dispose() }; & 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);n=int(sys.argv[2]);h=sys.argv[3];f=p.open('rb',buffering=0);b=f.read(n+1);f.close();assert len(b)==n and sha256(b).hexdigest()==h;sys.argv=[str(p),*sys.argv[4:]];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p),'FROZEN_BYTES':n,'FROZEN_SHA':h})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V677_NATIVE_JOB_FREE_AUTHORITY_BRIDGE_PREFLIGHT_V1\probe.py' 18599 'd148271a7de4f11f7bbf07fe2a2a4006e833d12193ee76ca26fda4999d6e92c7' '6a66ac0c4582ea7874c47ae50fa61dfd454f67a19fcd606999fe30dce4de0712' --console-pid $PID --console-created $g2Born; "V677 preflight exit=$LASTEXITCODE"
```
