# V738 启动组件六件保护发布

在管理员 Windows PowerShell PID 11848 执行整行一次，回传末行或原样报错。成功末行为 V738_PUBLICATION_TERMINAL_EVIDENCE_READY。

```powershell
$cc02Wrapper='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V738_NATIVE_STARTUP_COMPONENT_PUBLICATION_V1\publish_from_existing_console.ps1'; $cc02Handle=[IO.FileStream]::new($cc02Wrapper,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $cc02Bytes=[byte[]]::new(14895); if($cc02Handle.Length -ne $cc02Bytes.Length -or $cc02Handle.Read($cc02Bytes,0,$cc02Bytes.Length) -ne $cc02Bytes.Length){throw 'V738_WRAPPER_LENGTH'}; $cc02Hash=[Security.Cryptography.SHA256]::Create(); try {$cc02Digest=([BitConverter]::ToString($cc02Hash.ComputeHash($cc02Bytes))).Replace('-','').ToLowerInvariant()} finally {$cc02Hash.Dispose()}; if($cc02Digest -cne '9053ee38a84d284f529e9713d6986c787cbd9df6d4d95545a9514cfce691184d'){throw 'V738_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($cc02Bytes))) -ExpectedWrapperSha256 '9053ee38a84d284f529e9713d6986c787cbd9df6d4d95545a9514cfce691184d' } finally {$cc02Handle.Dispose()}
```
