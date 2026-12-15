# V633 五件保护发布

在 PID 30756 的原管理员 Windows PowerShell 窗口执行整行一次。回传最后一行，报错时回传原样输出。成功标识为 V634_PUBLICATION_TERMINAL_EVIDENCE_READY。

```powershell
$cc02Wrapper='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V634_NATIVE_V633_PROTECTED_PUBLICATION_V1\publish_from_existing_console.ps1'; $cc02Handle=[IO.FileStream]::new($cc02Wrapper,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $cc02Bytes=[byte[]]::new(13572); if($cc02Handle.Length -ne $cc02Bytes.Length -or $cc02Handle.Read($cc02Bytes,0,$cc02Bytes.Length) -ne $cc02Bytes.Length){throw 'V634_WRAPPER_LENGTH'}; $cc02Hash=[Security.Cryptography.SHA256]::Create(); try {$cc02Digest=([BitConverter]::ToString($cc02Hash.ComputeHash($cc02Bytes))).Replace('-','').ToLowerInvariant()} finally {$cc02Hash.Dispose()}; if($cc02Digest -cne '3c72a71733bf52ce9b13a352cba31119a78169575236e9b107d1768be2e1ba6b'){throw 'V634_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($cc02Bytes))) -ExpectedWrapperSha256 '3c72a71733bf52ce9b13a352cba31119a78169575236e9b107d1768be2e1ba6b' } finally {$cc02Handle.Dispose()}
```
