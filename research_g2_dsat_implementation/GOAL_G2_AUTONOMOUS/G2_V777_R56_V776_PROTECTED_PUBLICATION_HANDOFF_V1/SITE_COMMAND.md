# R56 V776 单次保护发布

在 PID 11848 的原管理员 Windows PowerShell 窗口执行整行一次，并回传实际退出码或原样报错。

```powershell
if ($PID -ne 11848) { throw 'V777_EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(13560);f.close();assert len(b)==13559 and sha256(b).hexdigest()=='3966865688a29e7fd015d08baa29ba9d80b08ec9fa1a1bba669499ad5bb9fc70';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V777_R56_V776_PROTECTED_PUBLICATION_HANDOFF_V1\launch_from_existing_console.py'; "R56 V776 publication exit=$LASTEXITCODE"
```
