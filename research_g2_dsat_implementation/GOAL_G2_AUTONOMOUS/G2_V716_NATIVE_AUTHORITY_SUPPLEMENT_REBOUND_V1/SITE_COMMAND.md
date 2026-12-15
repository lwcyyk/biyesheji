# V716 七件补件的保护发布

V715 现场预检通过后，在同一个管理员 PowerShell 窗口 PID 11848 执行整行一次，回传末行或原样报错。

```powershell
$cc02Wrapper='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V716_NATIVE_AUTHORITY_SUPPLEMENT_REBOUND_V1\publish_from_existing_console.ps1'; $cc02Handle=[IO.FileStream]::new($cc02Wrapper,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { $cc02Bytes=[byte[]]::new(15617); if($cc02Handle.Length -ne $cc02Bytes.Length -or $cc02Handle.Read($cc02Bytes,0,$cc02Bytes.Length) -ne $cc02Bytes.Length){throw 'V716_WRAPPER_LENGTH'}; $cc02Hash=[Security.Cryptography.SHA256]::Create(); try {$cc02Digest=([BitConverter]::ToString($cc02Hash.ComputeHash($cc02Bytes))).Replace('-','').ToLowerInvariant()} finally {$cc02Hash.Dispose()}; if($cc02Digest -cne 'e2205b853a5155273f12232d5d370b38c5834002679982671460e028beac31d1'){throw 'V716_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($cc02Bytes))) -ExpectedWrapperSha256 'e2205b853a5155273f12232d5d370b38c5834002679982671460e028beac31d1' } finally {$cc02Handle.Dispose()}
```
