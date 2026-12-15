# R47 V468 单次准备入口

已登记用户的 V458 准备额度决定。在已绑定管理员 Windows PowerShell 控制台执行以下代码一次。该过程保留原发布进程终态和双路 EOF，输出落盘后供普通回读。

```powershell
if ($PID -ne 30756) { throw 'EXISTING_R47_ADMIN_CONSOLE_REQUIRED' }
$p = 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V468_R47_APPROVED_PREPARATION_V1\launch_from_existing_console.py'
$loader = "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);n=int(sys.argv[2]);f=p.open('rb',buffering=0);b=f.read(n+1);f.close();assert len(b)==n and sha256(b).hexdigest()==sys.argv[3];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
& 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c $loader $p 13401 '19f1d08128682d0fb51b67047e32d06a0a94e5baf76248c7ccfe3867bdd79ba6'
"R47 preparation exit=$LASTEXITCODE"
```

只需回传退出码。若报错或停在原柄保管，保留窗口与落盘记录。正式回归的单次准入独立。
