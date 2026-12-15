#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$identity=[Security.Principal.WindowsIdentity]::GetCurrent()
try{
    $admin=([Security.Principal.WindowsPrincipal]::new($identity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if(-not $admin -or $identity.User.Value -cne 'S-1-5-21-3999791725-3004789629-844009965-1001'){throw 'PREPARATION_ADMINISTRATOR_REQUIRED'}
    $account=$identity.Name
}finally{$identity.Dispose()}
$path=Join-Path $root 'CC02_CURRENT_BOOT_SECONDARY_LOGON_PREP_ACTUAL_V1.json'
if([IO.File]::Exists($path)){throw 'PREPARATION_RECEIPT_ALREADY_PRESENT'}
$before=Get-CimInstance Win32_Service -Filter "Name='seclogon'"
$startRequests=0
$issue=$null
try{
    if($before.State -ceq 'Stopped'){
        $startRequests=1
        Start-Service -Name seclogon -ErrorAction Stop
    }elseif($before.State -cne 'Running'){throw 'UNEXPECTED_SERVICE_TRANSITION'}
}catch{$issue=$_.Exception.GetType().FullName}
$after=Get-CimInstance Win32_Service -Filter "Name='seclogon'"
$record=[ordered]@{
    schema='cc02-current-boot-secondary-logon-preparation-v1';recordedAt=[DateTimeOffset]::Now.ToString('o')
    account=$account;ownerSid='S-1-5-21-3999791725-3004789629-844009965-1001';elevated=$true
    before=$before.State;after=$after.State;startTypeBefore=$before.StartMode;startTypeAfter=$after.StartMode
    startRequests=$startRequests;automaticRetries=0;issue=$issue
    pass=($null -eq $issue -and $after.State -ceq 'Running' -and $before.StartMode -ceq $after.StartMode)
    authority='Researcher existing environment authorization and broad continuation authorization'
    formalFourPhaseStarts=0;remainingFormalFourPhaseRuns=1;credentialReads=0;accountChanges=0;aclChanges=0
}
$f=[IO.FileStream]::new($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$bytes=[Text.UTF8Encoding]::new($false,$true).GetBytes(($record|ConvertTo-Json -Depth 8 -Compress)+[char]10);$f.Write($bytes,0,$bytes.Length);$f.Flush($true)}finally{$f.Dispose()}
if(-not $record.pass){exit 2}
