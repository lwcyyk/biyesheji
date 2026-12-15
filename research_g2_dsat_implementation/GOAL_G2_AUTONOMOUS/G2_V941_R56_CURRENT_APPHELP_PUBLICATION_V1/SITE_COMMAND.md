# V941 R56 单次准备发布

在已绑定的 PID 14520 管理员窗口执行整行一次。

```powershell
if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617') { throw 'V941_CONSOLE_INSTANCE_CHANGED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(13779);f.close();assert len(b)==13778 and sha256(b).hexdigest()=='0238a89f3f23bbc3ab0a6be61c80184e61626df6303b5b307d30a5b22867f004';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V941_R56_CURRENT_APPHELP_PUBLICATION_V1\launch_from_existing_console.py'; "R56 V941 publication exit=$LASTEXITCODE"
```
