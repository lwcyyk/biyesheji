$ErrorActionPreference='Stop'
$root=(Get-Location).ProviderPath
$utf8=[Text.UTF8Encoding]::new($false,$true)
function Read-Record([string]$leaf){Get-Content -LiteralPath (Join-Path $root $leaf) -Raw|ConvertFrom-Json -AsHashtable}
function Get-Digest([byte[]]$value){[Convert]::ToHexStringLower([Security.Cryptography.SHA256]::HashData($value))}
function Get-Lock([string]$leaf){
    $path=Join-Path $root $leaf
    $raw=[IO.File]::ReadAllBytes($path)
    [ordered]@{path=$path;bytes=$raw.Length;sha256=Get-Digest $raw}
}
function Write-NewRecord([string]$leaf,$value){
    $raw=$utf8.GetBytes(($value|ConvertTo-Json -Depth 30 -Compress)+[char]10)
    $file=[IO.FileStream]::new((Join-Path $root $leaf),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$file.Write($raw);$file.Flush($true)}finally{$file.Dispose()}
}
function Add-LedgerProperty([string]$leaf,[string]$key,$value){
    $path=Join-Path $root $leaf
    $original=[IO.File]::ReadAllBytes($path)
    $text=$utf8.GetString($original)
    $parsed=$text|ConvertFrom-Json -AsHashtable
    if($parsed.Contains($key)){throw ('Ledger key already exists '+$key)}
    $last=$text.LastIndexOf('}')
    if($last -lt 0 -or $text.Substring($last+1).Trim().Length -ne 0){throw 'Ledger suffix'}
    $insertion=','+[char]10+($key|ConvertTo-Json -Compress)+':'+($value|ConvertTo-Json -Depth 30 -Compress)
    $updated=$text.Insert($last,$insertion)
    if($updated.Remove($last,$insertion.Length) -cne $text){throw 'Prior ledger recovery'}
    $null=$updated|ConvertFrom-Json -AsHashtable
    $before=Get-Digest $original
    $snapshot=$leaf+'.before-v28-'+$before+'.bin'
    if([IO.File]::Exists((Join-Path $root $snapshot))){throw 'Unexpected prior snapshot'}
    $save=[IO.FileStream]::new((Join-Path $root $snapshot),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$save.Write($original);$save.Flush($true)}finally{$save.Dispose()}
    $stage=$path+'.v28-new'
    $f=[IO.FileStream]::new($stage,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$f.Write($utf8.GetBytes($updated));$f.Flush($true)}finally{$f.Dispose()}
    if((Get-Digest ([IO.File]::ReadAllBytes($path))) -cne $before){throw 'Concurrent ledger update'}
    [IO.File]::Move($stage,$path,$true)
    [ordered]@{ledger=$path;beforeSha256=$before;afterSha256=Get-Digest ($utf8.GetBytes($updated));priorExactlyRecoverable=$true;priorSnapshot=(Join-Path $root $snapshot)}
}
$entry=Read-Record 'CC02_FORMAL_JOINT_RESOURCE_OBSERVER_CHECKPOINT_V1.json'
$entry.at=[DateTimeOffset]::Now.ToString('o')
$entry.schedulerStatusObserved='active'
$key='cc02_formal_joint_owner_observer_public_rehearsal_checkpoint_v1'
$source=Get-Lock '..\..\auth-lifecycle\scripts\cc02_windows_host.py'
if($source.sha256 -cne $entry.host_sha256){throw 'Checkpoint source conflict'}
$expected=@(
 @('..\..\auth-lifecycle\tests\test_cc02_pre_writer_recovery_driver.py','708734e9457e37f32d35eefd4fb569a73d2319021c8c74c06ea676af8f64a786'),
 @('..\..\auth-lifecycle\scripts\run_cc02_pre_writer_recovery.py','c14b42ec885ce32c8def1fc801f50b6a9715bd43e908eadb92fb2619b5340607'),
 @('..\..\auth-lifecycle\tests\test_job_membership_native_qualification.py','bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73')
)
$preserved=@(foreach($row in $expected){$locked=Get-Lock $row[0];if($locked.sha256 -cne $row[1]){throw 'Historical engineering baseline'};$locked})
$files=@(Get-ChildItem -LiteralPath $root -File|Where-Object {($_.Name -like 'CC02_FORMAL*' -or $_.Name -eq 'CC02_PUBLIC_REHEARSAL_EXPORT_V1.ps1') -and $_.LastWriteTime -ge [datetime]'2026-11-27T17:02:00'}|Sort-Object Name|ForEach-Object {Get-Lock $_.Name})
$goalChange=Add-LedgerProperty 'GOAL_STATE.json' $key $entry
$sourceChange=Add-LedgerProperty 'SOURCE_LOCK.json' $key ([ordered]@{at=$entry.at;goalEntry=$key;files=$files;currentHost=$source;preservedEngineering=$preserved;goalUpdate=$goalChange;priorBytesExactlyRecoverable=$true;formalStarts=0;goalComplete=$false})
Write-NewRecord 'CC02_FORMAL_JOINT_CHECKPOINT_REGISTRATION_RECEIPT_V1.json' ([ordered]@{goal=$goalChange;source=$sourceChange;filesLocked=$files.Count;formalStarts=0;goalComplete=$false})
[ordered]@{registered=$key;filesLocked=$files.Count;hostBytes=$source.bytes;hostSha256=$source.sha256;formalStarts=0;goalComplete=$false}|ConvertTo-Json -Compress