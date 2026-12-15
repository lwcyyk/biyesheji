# V905 R56 V903 单次保护发布

在 PID 32396 的原管理员 Windows PowerShell 执行整行一次，回传最后一行或原始报错。

```powershell
if ($PID -ne 32396) { throw 'V905_EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(13560);f.close();assert len(b)==13559 and sha256(b).hexdigest()=='6f8558185469aaaea41c4accc3da9ad41de9ec7f9f88ab13f8b99e5a68eab761';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V905_R56_V903_PROTECTED_PUBLICATION_HANDOFF_V1\launch_from_existing_console.py'; "R56 V903 publication exit=$LASTEXITCODE"
```
