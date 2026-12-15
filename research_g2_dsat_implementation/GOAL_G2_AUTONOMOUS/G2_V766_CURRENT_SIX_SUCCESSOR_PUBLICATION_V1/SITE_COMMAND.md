# V766 当前六件保护发布

在 PID 11848 的原管理员 Windows PowerShell 窗口，将下面整行执行一次。V759 旧命令留档。若已执行 V759，先回传它的末行以处理实际结果。V766 成功末行为 V766_PUBLICATION_TERMINAL_EVIDENCE_READY；报错时回传原样输出。

```powershell
$g2Wrapper='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V766_CURRENT_SIX_SUCCESSOR_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Stream=[IO.FileStream]::new($g2Wrapper,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $g2Bytes=[byte[]]::new(16212); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V766_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V766_WRAPPER_SHORT'}; $g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Hash=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Hash -cne '7d84412decd4d37f153a49a7415640f8bde4e2081bb52d1a5fc099fc629eee2f'){throw 'V766_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Hash } finally {$g2Stream.Dispose()}
```
