# V708 Native 七件补充保护发布

待 V695 完成独立回读及绑定，并取得 V696 现场通过回证后，在原管理员 PowerShell 窗口执行整行一次。回传末行或原样报错。

```powershell
$cc02Wrapper='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V708_NATIVE_AUTHORITY_PUBLICATION_SUPPLEMENT_V1\publish_from_existing_console.ps1'; $cc02Handle=[IO.FileStream]::new($cc02Wrapper,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $cc02Bytes=[byte[]]::new(14913); if($cc02Handle.Length -ne $cc02Bytes.Length -or $cc02Handle.Read($cc02Bytes,0,$cc02Bytes.Length) -ne $cc02Bytes.Length){throw 'V708_WRAPPER_LENGTH'}; $cc02Hash=[Security.Cryptography.SHA256]::Create(); try {$cc02Digest=([BitConverter]::ToString($cc02Hash.ComputeHash($cc02Bytes))).Replace('-','').ToLowerInvariant()} finally {$cc02Hash.Dispose()}; if($cc02Digest -cne 'a1c53252ee05263f0f8bd7063012b51b04116fa202ed3bfeb671bb9e4e1a5d1f'){throw 'V708_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($cc02Bytes))) -ExpectedWrapperSha256 'a1c53252ee05263f0f8bd7063012b51b04116fa202ed3bfeb671bb9e4e1a5d1f' } finally {$cc02Handle.Dispose()}
```
