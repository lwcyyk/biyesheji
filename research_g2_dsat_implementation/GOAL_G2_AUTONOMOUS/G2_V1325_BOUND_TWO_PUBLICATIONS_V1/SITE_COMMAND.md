# 现场一次交接

两项都未执行时，在原管理员 Windows PowerShell 窗口 PID 14520 复制下面整行一次。入口先校验两项输入和既有记录，随后依次运行 V1324 和 V1274。若以前已执行任一单项，请保留已有回证，跳过本合并入口。

```powershell
$f='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V1325_BOUND_TWO_PUBLICATIONS_V1\run_once.ps1'; $h='a31a3a411b2ff9a5885bdf41972758b2fd3a78fafa64d7aeb4c3113c50dc87c3'; $s=[IO.File]::OpenRead($f); try { if($s.Length -ne 6195 -or (Get-FileHash -InputStream $s -Algorithm SHA256).Hash -ine $h){throw 'V1325_SOURCE_CHANGED'}; & $f } finally { $s.Dispose() }
```

回传两个末行标记即可。有报错请原样保留、停止并回传。当前仅发布四份 Native 和两份 R47 源码，各有独立的退出回证。没有正式派发。请勿再执行单项发布指令。
