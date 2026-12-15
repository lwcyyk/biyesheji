# V545 保护发行者准备资格核验

先完成 V542 四对象实际发布及普通账户独立回读，核对两份回证。之后在既有 PID 30756 的管理员 PowerShell 执行本命令一次。入口检查同一主令牌、映像、出生时刻、无 Job 以及四份目标的同物摘要。只创建一次 V541 发行者准备进程，不启动 Entry、ROOT、S 或正式 Native。出现不明创建、超时或关闭状态时保留原证据和原句柄，不重试。

```powershell
if ($PID -ne 30756) { throw 'V545_EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(13392);f.close();assert len(b)==13391 and sha256(b).hexdigest()=='8e82a46c106f32070d6ba5124974946da3bece8ab80cec7146ebf5ebf21913f9';sys.argv=[str(p), '--prepare-issuer-once'];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V545_PROTECTED_ISSUER_READINESS_ENTRY_V1\observe_issuer_readiness.py'; "V545 issuer readiness exit=$LASTEXITCODE"
```

仅回传退出码。非零或保管停点请保留现场并回传原始输出。
