# V900

管理员 Windows PowerShell PID 32396，单次独立诊断。回传最后一行或原始报错。

```powershell
$g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V898_NATIVE_FIXTURE_NESTED_CUSTODY_V1\handoff_from_existing_console_v900.ps1'; $g2Expected='4e00a0a4e631e298eb993cd907840fce8e13d84fd9fb3bec3ed63e372c3715ca'; $g2Stream=[IO.FileStream]::new($g2Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $g2Bytes=[byte[]]::new(12008); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V900_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V900_WRAPPER_SHORT'};$g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V900_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally {$g2Stream.Dispose()}
```
