# V654 七件保护发布

在 PID 30756 的原管理员 Windows PowerShell 窗口执行整行一次。回传最后一行，报错时回传原样输出。成功标识为 V655_PUBLICATION_TERMINAL_EVIDENCE_READY。

```powershell
$cc02Wrapper='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V655_NATIVE_V654_PROTECTED_PUBLICATION_V1\publish_from_existing_console.ps1'; $cc02Handle=[IO.FileStream]::new($cc02Wrapper,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $cc02Bytes=[byte[]]::new(13573); if($cc02Handle.Length -ne $cc02Bytes.Length -or $cc02Handle.Read($cc02Bytes,0,$cc02Bytes.Length) -ne $cc02Bytes.Length){throw 'V655_WRAPPER_LENGTH'}; $cc02Hash=[Security.Cryptography.SHA256]::Create(); try {$cc02Digest=([BitConverter]::ToString($cc02Hash.ComputeHash($cc02Bytes))).Replace('-','').ToLowerInvariant()} finally {$cc02Hash.Dispose()}; if($cc02Digest -cne '7fe0c08acab89dd6d9ed0abb12ef246367f71b8cb684dfd51b533cb7698dccc4'){throw 'V655_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($cc02Bytes))) -ExpectedWrapperSha256 '7fe0c08acab89dd6d9ed0abb12ef246367f71b8cb684dfd51b533cb7698dccc4' } finally {$cc02Handle.Dispose()}
```
