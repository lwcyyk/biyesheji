# R702 单文件保护发布，重启后窗口

在管理员 Windows PowerShell PID 11848 中执行整行一次，回传末行或原样错误输出。

```powershell
if ($PID -ne 11848) { throw 'R702_EXISTING_ADMIN_CONSOLE_REQUIRED' }; $g2Console=[Diagnostics.Process]::GetCurrentProcess(); try {$g2Born=$g2Console.StartTime.ToFileTimeUtc().ToString()} finally {$g2Console.Dispose()}; if ($g2Born -cne '134411094075636605') {throw 'R702_CONSOLE_INSTANCE'}; & 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(8959);f.close();assert len(b)==8958 and sha256(b).hexdigest()=='e75309954d15896d268af9b00449917ab1553965e78a1d4c1ca40a9b6df49268';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V719_R47_R702_REBOOT_CONSOLE_HANDOFF_V1\launch_from_existing_console.py'; "R702 publication exit=$LASTEXITCODE"
```
