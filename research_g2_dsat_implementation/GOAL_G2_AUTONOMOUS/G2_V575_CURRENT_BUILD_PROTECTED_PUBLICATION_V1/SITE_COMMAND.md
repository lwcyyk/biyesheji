在既有 PID30756 管理员 Windows PowerShell 中执行下面整行一次；执行后只需回传退出码。该命令仅发布冻结五件输入，正式角色启动0，凭据读取0。

```powershell
if ($PID -ne 30756) { throw 'V575_EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(12223);f.close();assert len(b)==12222 and sha256(b).hexdigest()=='8dcb9bea641b987fbcabff6ecfe5647f3ef3200c6fca5313f19736949893c557';sys.argv=[str(p),'--publish'];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V575_CURRENT_BUILD_PROTECTED_PUBLICATION_V1\publish_frozen.py'; "V575 publication exit=$LASTEXITCODE"
```
