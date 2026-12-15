# V881 三件代码保护发布

在 PID 32396 的现有管理员 Windows PowerShell 中执行一次。

```powershell
$g2Path='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V881_NATIVE_PRECOMMIT_COMPONENT_PUBLICATION_V1\publish_from_existing_console.ps1'; $g2Expected='ad93037c9745e2a4ce8488ddec9fc470ebd6dc7c0a3ad916abf3d4b62c7ebf36'; $g2Stream=[IO.FileStream]::new($g2Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $g2Bytes=[byte[]]::new(15596); if($g2Stream.Length -ne $g2Bytes.Length){throw 'V881_WRAPPER_LENGTH'}; $g2Offset=0; while($g2Offset -lt $g2Bytes.Length){$g2Read=$g2Stream.Read($g2Bytes,$g2Offset,$g2Bytes.Length-$g2Offset); if($g2Read -le 0){throw 'V881_WRAPPER_SHORT'};$g2Offset+=$g2Read}; $g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Actual=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; if($g2Actual -cne $g2Expected){throw 'V881_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 $g2Expected } finally {$g2Stream.Dispose()}
```
