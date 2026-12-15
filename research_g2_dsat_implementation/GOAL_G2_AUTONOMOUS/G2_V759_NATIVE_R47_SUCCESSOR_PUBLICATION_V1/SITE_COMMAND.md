# V759 三件后继保护发布

在已绑定的管理员 Windows PowerShell PID 11848 执行整行一次，回传末行。报错时原样回传，保留现场。
成功末行为 V759_PUBLICATION_TERMINAL_EVIDENCE_READY。独立普通回读随后复核三件原物。

```powershell
$g2Wrapper='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V759_NATIVE_R47_SUCCESSOR_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Stream=[IO.FileStream]::new($g2Wrapper,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $g2Bytes=[byte[]]::new(14988); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V759_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V759_WRAPPER_SHORT'}; $g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Hash=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Hash -cne 'de7d062eddceabeceafcd1471da5e6d3ec4ef3ca294c68840fd7ba9952c89813'){throw 'V759_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Hash } finally {$g2Stream.Dispose()}
```
