# R702 单文件保护发布

在 PID 31048 的原管理员 Windows PowerShell 中执行整行一次。回传末行或原样报错。

```powershell
if ($PID -ne 31048) { throw 'R702_EXISTING_ADMIN_CONSOLE_REQUIRED' }; $g2Console=[Diagnostics.Process]::GetCurrentProcess(); try {$g2Born=$g2Console.StartTime.ToFileTimeUtc().ToString()} finally {$g2Console.Dispose()}; if ($g2Born -cne '134410971836257375') {throw 'R702_CONSOLE_INSTANCE'}; & 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(8959);f.close();assert len(b)==8958 and sha256(b).hexdigest()=='60f6879ce8714cf2a13c8fe0f0b4654379e2b44975e6271ee313a25ebdf468fe';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V703_R47_R702_PUBLICATION_HANDOFF_V1\launch_from_existing_console.py'; "R702 publication exit=$LASTEXITCODE"
```
