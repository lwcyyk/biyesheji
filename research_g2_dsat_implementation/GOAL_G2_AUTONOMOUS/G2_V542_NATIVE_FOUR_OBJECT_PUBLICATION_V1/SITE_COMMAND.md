# V542 四对象保护发布

在 PID 为 30756 的既有管理员 Windows PowerShell 中执行下面整行一次。入口核对实际出生时间、令牌、映像和 Job 状态，再保持父目录与四个来源的读句柄。目标已存在或任何首项失败时停止，现场原样保留。四个二进制均作为数据发布。正式角色启动额度不由此入口支出。

```powershell
if ($PID -ne 30756) { throw 'V542_EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(15436);f.close();assert len(b)==15435 and sha256(b).hexdigest()=='bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df';sys.argv=[str(p),sys.argv[2]];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1\prepare_protected.py' --publish; "V542 publication exit=$LASTEXITCODE"
```

回传退出码即可。若退出非 0，请保留现场并回传完整输出。工具随后在普通令牌下独立回读。

```powershell
& 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(15436);f.close();assert len(b)==15435 and sha256(b).hexdigest()=='bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df';sys.argv=[str(p),sys.argv[2]];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1\prepare_protected.py' --independent-readback
```
