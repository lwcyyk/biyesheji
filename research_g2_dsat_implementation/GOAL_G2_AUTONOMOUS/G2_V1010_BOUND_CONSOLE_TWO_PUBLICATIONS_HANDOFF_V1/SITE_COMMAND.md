# 已绑定控制台的两项保护发布

在原管理员 Windows PowerShell 窗口 PID 14520 复制整行执行一次。两项均未启动时，顺序为 V973、V998。

```powershell
$g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V1010_BOUND_CONSOLE_TWO_PUBLICATIONS_HANDOFF_V1\run_two_frozen_publications.ps1'; $g2Expected='79521700d72012ef832544954239c99a91b82525eb1d055ea2b0d1c8abb8b208'; $g2Stream=[IO.File]::OpenRead($g2Path); try { $g2Bytes=[byte[]]::new(3441); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V1010_HANDOFF_LENGTH'}; $g2At=0; while($g2At -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2At,$g2Bytes.Length-$g2At); if($g2Read -le 0){throw 'V1010_HANDOFF_SHORT'}; $g2At+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V1010_HANDOFF_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) } finally {$g2Stream.Dispose()}
```

两项均成功时回传每项的 TERMINAL_EVIDENCE_READY 行。若停止或报错，回传原样输出，保留已生成回证。
