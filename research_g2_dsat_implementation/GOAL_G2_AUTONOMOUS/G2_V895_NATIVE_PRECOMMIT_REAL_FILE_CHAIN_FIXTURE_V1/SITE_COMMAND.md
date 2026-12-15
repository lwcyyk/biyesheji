# V895 Windows 文件交接诊断

在管理员 PowerShell PID 32396 执行一次。

```powershell
$g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V895_NATIVE_PRECOMMIT_REAL_FILE_CHAIN_FIXTURE_V1\handoff_from_existing_console.ps1'; $g2Expected='6b9cc612ab92cf7e8bd9e7bd701ae57bcb7af429301296c4366e203a21247915'; $g2Stream=[IO.FileStream]::new($g2Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $g2Bytes=[byte[]]::new(10766); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V895_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V895_WRAPPER_SHORT'};$g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V895_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally {$g2Stream.Dispose()}
```
