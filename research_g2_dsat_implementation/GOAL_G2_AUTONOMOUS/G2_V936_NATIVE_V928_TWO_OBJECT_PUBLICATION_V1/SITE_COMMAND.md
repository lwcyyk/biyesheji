# V936 Native V928 两件保护发布

在 PID 14520 的管理员 Windows PowerShell 运行整行一次。

```powershell
if ($PID -ne 14520 -or (Get-Process -Id $PID).StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617') { throw 'V936_CONSOLE_INSTANCE_CHANGED' }; $g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V936_NATIVE_V928_TWO_OBJECT_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Expected='66e769a3810cdf5674c031e6e77303bc170733176dfc4555c7b0920d420aa7ab'; $g2Stream=[IO.File]::OpenRead($g2Path); try { $g2Bytes=[byte[]]::new(14868); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V936_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V936_WRAPPER_SHORT'}; $g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V936_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally {$g2Stream.Dispose()}
```
