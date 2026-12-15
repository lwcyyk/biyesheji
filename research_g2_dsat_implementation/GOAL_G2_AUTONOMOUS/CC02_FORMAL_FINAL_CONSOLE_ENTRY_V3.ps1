#requires -Version 5.1
param([int]$ExpectedHostPid=7764,[string]$ExpectedHostCreated='134401724923287145')
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if($PSVersionTable.PSEdition -ne 'Desktop' -or -not [Environment]::Is64BitProcess -or $PID -ne $ExpectedHostPid){throw 'QUALIFIED_EXISTING_CONSOLE_REQUIRED'}
function Read-Bootstrap([string]$Path,[int]$Length){
    $f=[IO.FileStream]::new($Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
    try{if($f.Length -ne $Length){throw 'BOOTSTRAP_LENGTH'};$raw=[byte[]]::new($Length);if($f.Read($raw,0,$raw.Length) -ne $raw.Length){throw 'BOOTSTRAP_SHORT_READ'};return ,$raw}finally{$f.Dispose()}
}
# Two source inputs: open / length / one exact read / close = eight prepaid calls.
$self=Read-Bootstrap $PSCommandPath 1982
$library=Read-Bootstrap 'D:\G2-CC02-FormalHostCode-V1\console_c6022eef15cf747a.dll' 23552
$sha=[Security.Cryptography.SHA256]::Create()
try{$digest=([BitConverter]::ToString($sha.ComputeHash($library))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
if($digest -cne 'c6022eef15cf747ae2fe5c9a0637c9748e81ed8d8ec040e99d362b80cd4cd46e'){throw 'CONSOLE_LIBRARY_SHA'}
$assembly=[Reflection.Assembly]::Load($library)
$null=[CC02FormalConsoleObserverV4]::Run($ExpectedHostPid,[long]::Parse($ExpectedHostCreated),'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py','1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d','D:\G2-CC02-FormalHostCode-V1\session_8df78163ee91670e593baa79d43be1e0.json','78d679dfdb30f1a74bbd929b77edeb9c691a9ec93597a226a68d7d96353e64b9','467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec','D:\G2-CC02-FormalRecovery-V2\audit\5c3e6aa9380ac998373acef46eb9b71a\8df78163ee91670e593baa79d43be1e0\console.bin',($self.Length+$library.Length))
# Run leaves LastResult available in this same console. Native CREATE_NEW receipt
# owns the replay gate. No login, retries or post-run output writes occur here.
