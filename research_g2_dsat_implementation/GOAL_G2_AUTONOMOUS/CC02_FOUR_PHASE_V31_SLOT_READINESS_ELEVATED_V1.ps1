$ErrorActionPreference='Stop'
$base=$PSScriptRoot
Set-Location -LiteralPath $base
$identity=[Security.Principal.WindowsIdentity]::GetCurrent();try{if(-not [Security.Principal.WindowsPrincipal]::new($identity).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'ACTUAL_ADMIN_REQUIRED'}}finally{$identity.Dispose()}
$u=[Text.UTF8Encoding]::new($false,$true)
$chain=Get-Content 'CC02_FOUR_PHASE_R8_FINAL_BOUNDARY_HOST_CHAIN_BUILD_V1.json' -Raw|ConvertFrom-Json -AsHashtable
$raw=[IO.File]::ReadAllBytes([IO.Path]::Combine($base,$chain.binding.native.leaf))
if([Convert]::ToHexStringLower([Security.Cryptography.SHA256]::HashData($raw)) -cne $chain.binding.native.sha256){throw 'Current native source'}
$asm=[Reflection.Assembly]::Load($raw);$native=$asm.GetType('CC02SyntheticRunner.Native',$true);$bt=$asm.GetType('CC02SyntheticRunner.Budget',$true)
$m=[Activator]::CreateInstance($bt,[object[]]@(51005,$false));$m.Deadline=[Diagnostics.Stopwatch]::GetTimestamp()+30*[Diagnostics.Stopwatch]::Frequency;$m.TailDeadline=$m.Deadline+10*[Diagnostics.Stopwatch]::Frequency
$ps=[IO.File]::ReadAllText([IO.Path]::Combine($base,$chain.binding.source),$u)
$root='C:\ProgramData\G2-CC02-SlotQualification-V1'
$folders=[Collections.Generic.List[object]]::new();$slots=[Collections.Generic.List[object]]::new()
$map=@{volume='C:\';parent='C:\ProgramData';root=$root;tool=$root+'\tool';staging=$root+'\staging';published=$root+'\published';authority=$root+'\authority';verifier=$root+'\verifier'}
foreach($match in [regex]::Matches($ps,'(?m)^    (volume|parent|root|tool|staging|published|authority|verifier) = @\([^\r\n]*?''([a-f0-9]{48})'',''([a-f0-9]{64})''\)')){
    $n=$match.Groups[1].Value;$pin=$null;$issue=$null;$at=$m.Calls
    try{$pin=$native.GetMethod('PinFolder').Invoke($null,[object[]]@($m,$map[$n],$match.Groups[2].Value,$match.Groups[3].Value,$false))}catch{$issue=$_.Exception.GetBaseException().Message}
    finally{if($null -ne $pin){$native.GetMethod('Close').Invoke($null,[object[]]@($m,$pin,$true))}}
    $folders.Add([ordered]@{name=$n;path=$map[$n];id=$match.Groups[2].Value;daclSha=$match.Groups[3].Value;issue=$issue;state=$(if($null -eq $issue){'PASS_READONLY'}else{'UNKNOWN'});calls=$m.Calls-$at;closed=($null -ne $pin -and $pin.IsClosed)})
}
if($folders.Count -ne 8){throw 'Frozen folder list parse'}
foreach($leaf in @('staging\SYN_A.raw','published\SYN_A.raw','authority\SYN_A.claim','authority\SYN_B.claim','verifier\initial.json','verifier\ordinary-before.json','verifier\writer.json','verifier\restart.json','verifier\after.json')){
    $issue=$null
    try{$native.GetMethod('RequireMissing').Invoke($null,[object[]]@($m,[IO.Path]::Combine($root,$leaf)))}catch{$issue=$_.Exception.GetBaseException().Message}
    $slots.Add([ordered]@{relative=$leaf;state=$(if($null -eq $issue){'ABSENT_CONFIRMED'}else{'UNKNOWN_OR_OCCUPIED'});issue=$issue})
}
$account=Get-CimInstance Win32_UserAccount -Filter "LocalAccount=True AND Name='G2CC02SlotV1'"|Select-Object Name,SID,Disabled,Lockout,Status
$boot=(Get-CimInstance Win32_OperatingSystem).LastBootUpTime
$record=[ordered]@{schema='cc02-v31-current-folders-slots-account-elevated-readonly-v1';actualPid=$PID;recordedAt=[DateTimeOffset]::Now.ToString('o');boot=$boot.ToString('o');sourceSha=$chain.binding.native.sha256;folders=$folders;slots=$slots;account=$account;service=(Get-Service seclogon).Status.ToString();observerReceiptAbsent=(-not [IO.File]::Exists([IO.Path]::Combine($base,'CC02_FOUR_PHASE_ADMIN_OBSERVER_ACTUAL_V1.bin')));calls=$m.Calls;readRequests=$m.Reads;tailCalls=$m.TailCalls;actualAclChanges=0;writeOpens=0;credentialReads=0;processStarts=0;formalStarts=0;remaining=1;continuity='READONLY_PINS_CLOSED_FORMAL_RUN_RECHECKS_AND_RETAINS_ORIGINALS'}
$f=[IO.FileStream]::new([IO.Path]::Combine($base,'CC02_FOUR_PHASE_V31_SLOT_READINESS_ELEVATED_ACTUAL_V1.json'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read);try{$f.Write($u.GetBytes(($record|ConvertTo-Json -Depth 12 -Compress)+[char]10));$f.Flush($true)}finally{$f.Dispose()}
$record|ConvertTo-Json -Depth 10 -Compress