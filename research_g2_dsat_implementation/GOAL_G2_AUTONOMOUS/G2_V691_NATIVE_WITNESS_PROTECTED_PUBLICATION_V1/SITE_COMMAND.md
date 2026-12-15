# V691 十二件保护发布

PID 31048 的原管理员 Windows PowerShell 中执行整行一次。此命令只复制冻结原字节及保全独立退出回证。

```powershell
$cc02Wrapper='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V691_NATIVE_WITNESS_PROTECTED_PUBLICATION_V1\publish_from_existing_console.ps1'; $cc02Handle=[IO.FileStream]::new($cc02Wrapper,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $cc02Bytes=[byte[]]::new(13577); if($cc02Handle.Length -ne $cc02Bytes.Length -or $cc02Handle.Read($cc02Bytes,0,$cc02Bytes.Length) -ne $cc02Bytes.Length){throw 'V691_WRAPPER_LENGTH'}; $cc02Hash=[Security.Cryptography.SHA256]::Create(); try {$cc02Digest=([BitConverter]::ToString($cc02Hash.ComputeHash($cc02Bytes))).Replace('-','').ToLowerInvariant()} finally {$cc02Hash.Dispose()}; if($cc02Digest -cne 'c2123d2ff3d00cc834c2fd1ce94ca96f67c35603ec4a36e8b5825baaa2596d47'){throw 'V691_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($cc02Bytes))) -ExpectedWrapperSha256 'c2123d2ff3d00cc834c2fd1ce94ca96f67c35603ec4a36e8b5825baaa2596d47' } finally {$cc02Handle.Dispose()}
```
