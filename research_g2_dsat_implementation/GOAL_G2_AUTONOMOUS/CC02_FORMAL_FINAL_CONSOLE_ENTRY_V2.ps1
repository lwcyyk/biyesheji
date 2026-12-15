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
$self=Read-Bootstrap $PSCommandPath 1985
$library=Read-Bootstrap 'D:\G2-CC02-FormalHostCode-V1\console_bbcbf4a1b48d6c58_p2.dll' 23552
$sha=[Security.Cryptography.SHA256]::Create()
try{$digest=([BitConverter]::ToString($sha.ComputeHash($library))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
if($digest -cne 'bbcbf4a1b48d6c586292ead68c2958e2c150b3dd265b9842e24896ab28068043'){throw 'CONSOLE_LIBRARY_SHA'}
$assembly=[Reflection.Assembly]::Load($library)
$null=[CC02FormalConsoleObserverV3]::Run($ExpectedHostPid,[long]::Parse($ExpectedHostCreated),'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_f47ff208f870f5ef.py','f47ff208f870f5efcc5fdeb2cbc8fd2824018f81cb20fadbb56bcd6ae166d185','D:\G2-CC02-FormalHostCode-V1\session_173d6fe6acdcbc6d873fb6e0a548405e.json','98923e06f2fe9b0619cb7b819041317e2b9f4436dbc35205f493e258ec5e17b4','467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec','D:\G2-CC02-FormalRecovery-V1\audit\091edb3d745049fdcbfa47b5727184e9\173d6fe6acdcbc6d873fb6e0a548405e\console.bin',($self.Length+$library.Length))
# Run leaves LastResult available in this same console. Native CREATE_NEW receipt
# owns the replay gate. No login, retries or post-run output writes occur here.
