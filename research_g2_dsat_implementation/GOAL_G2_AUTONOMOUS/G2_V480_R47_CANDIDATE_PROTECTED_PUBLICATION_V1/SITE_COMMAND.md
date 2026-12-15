# R478 单文件保护发布

在 PID 为 30756 的既有管理员 PowerShell 窗口执行以下整行。脚本先核对窗口创建时刻、映像和实际令牌，再发布一个文件并保存原进程及双流回证。已存在目标、启动槽或回证时入口会停止。若退出码非 0，保留原样并回传完整输出。

```powershell
if ($PID -ne 30756) { throw 'R478_EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\Program Files\Python314\python.exe' -I -S -B -X utf8 -c "import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(8738);f.close();assert len(b)==8737 and sha256(b).hexdigest()=='3e6275cc80785f667e14d26b7f81d31d3f9c5de07f51b230cea72f1dbb0ad31e';exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})" 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V480_R47_CANDIDATE_PROTECTED_PUBLICATION_V1\launch_from_existing_console.py'; "R478 publication exit=$LASTEXITCODE"
```

执行后回传 R478 publication exit 的输出。此操作仅新增经 CREATE_NEW 创建的 R478 监督器文件。旧版 129 文件记录作为历史证据保留，后继清单包含 130 个文件。
