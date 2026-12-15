$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$live=Join-Path $root 'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2'
$out=Join-Path $root 'R56_V3_EXTERNAL_MEMORY_OBSERVER_V1'
if(Test-Path -LiteralPath $out){throw 'NEW_OBSERVER_SCOPE_REQUIRED'}
[void][IO.Directory]::CreateDirectory($out)
$watch=[Diagnostics.Stopwatch]::StartNew()
$samples=[Collections.Generic.List[object]]::new()
$counts=[ordered]@{eventReads=0;cimSnapshots=0;processPropertySamples=0;sampleErrors=0;fileCreates=1;finalWrites=0}
$births=@{}
$guardId=0
$guardBorn=$null
$supervisorId=0
$launcherId=0
$reason='OBSERVATION_WINDOW_ENDED'
while($watch.Elapsed.TotalSeconds -lt 90 -and $samples.Count -lt 768){
    $eventsPath=Join-Path $live 'events.jsonl'
    if(Test-Path -LiteralPath $eventsPath){
        $counts.eventReads++
        try{
            $raw=[IO.File]::ReadAllText($eventsPath)
            if([Text.Encoding]::UTF8.GetByteCount($raw) -gt 16384){throw 'EVENT_BOUND'}
            $lines=$raw.Split("`n")
            foreach($line in $lines){
                if($line.EndsWith('}')){
                    try{
                        $e=$line|ConvertFrom-Json
                        if($e.stage -eq 'GUARD_CREATED'){$guardId=[int]$e.pid;$guardBorn=[string]$e.created}
                    }catch{}
                }
            }
        }catch{}
    }
    if($guardId -gt 0){
        $counts.cimSnapshots++
        $procs=@(Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='guard_fixture.exe'" -ErrorAction SilentlyContinue)
        $family=[Collections.Generic.HashSet[int]]::new()
        [void]$family.Add($guardId)
        $g=@($procs|Where-Object ProcessId -eq $guardId)
        if($g.Count -eq 1){$supervisorId=[int]$g[0].ParentProcessId;[void]$family.Add($supervisorId)}
        $s=@($procs|Where-Object ProcessId -eq $supervisorId)
        if($s.Count -eq 1){
            $candidateParent=[int]$s[0].ParentProcessId
            if(@($procs|Where-Object ProcessId -eq $candidateParent).Count -eq 1){$launcherId=$candidateParent;[void]$family.Add($launcherId)}
        }
        foreach($p in $procs){if([int]$p.ParentProcessId -eq $guardId){[void]$family.Add([int]$p.ProcessId)}}
        [void]$family.Add($PID)
        foreach($id in $family){
            if($samples.Count -ge 768){break}
            $process=$null
            try{
                $process=[Diagnostics.Process]::GetProcessById($id)
                $born=$process.StartTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture)
                if($id -eq $guardId -and $born -cne $guardBorn){throw 'GUARD_PID_BIRTH_MISMATCH'}
                if($births.ContainsKey($id) -and $births[$id] -cne $born){throw 'PID_REUSE_OBSERVED'}
                $births[$id]=$born
                $counts.processPropertySamples++
                $samples.Add([ordered]@{pid=$id;created=$born;process=$process.ProcessName;elapsedTicks=$watch.ElapsedTicks;
                    workingSet=$process.WorkingSet64;peakWorkingSet=$process.PeakWorkingSet64;
                    privateBytes=$process.PrivateMemorySize64;peakPagedMemory=$process.PeakPagedMemorySize64;
                    observer=($id -eq $PID);handleOrigin='post-discovery .NET metadata query'})
            }catch{
                $counts.sampleErrors++
                $type=$_.Exception.GetType().Name
                if($type.Length -gt 32){$type=$type.Substring(0,32)}
                $samples.Add([ordered]@{pid=$id;elapsedTicks=$watch.ElapsedTicks;issueType=$type;memory='UNKNOWN'})
            }finally{if($null -ne $process){$process.Dispose()}}
        }
    }
    if(Test-Path -LiteralPath (Join-Path $live 'launcher.actual.json')){$reason='FROZEN_LAUNCHER_TERMINAL_RECORD_PRESENT';break}
    Start-Sleep -Milliseconds 25
}
if($samples.Count -ge 768){$reason='OBSERVER_SAMPLE_BOUND'}
$watch.Stop()
$result=[ordered]@{schema='r56-v3-external-memory-observer/1';state='OBSERVATIONS_ONLY';stopReason=$reason;
 observerPid=$PID;clockFrequency=[Diagnostics.Stopwatch]::Frequency;elapsedTicks=$watch.ElapsedTicks;
 guardPid=$guardId;guardCreated=$guardBorn;supervisorPid=$supervisorId;launcherPid=$launcherId;
 sampleCount=$samples.Count;counts=$counts;samples=$samples.ToArray();
 R5ContinuousEnforcement='NOT_ESTABLISHED';terminalLifetimePeakCompleteness='UNKNOWN_UNTIL_MATCHED_TO_ORIGINALS';
 missingSamples='UNKNOWN, never zero';formalNativeStarts=0;protectedWrites=0;credentialsRead=0;
 managementUsage='read-only process identity query; no service start/configuration or process creation through WMI';
 observerCostsIncludedAsSeparateActor=$true}
$bytes=[Text.UTF8Encoding]::new($false).GetBytes(($result|ConvertTo-Json -Depth 8 -Compress)+"`n")
if($bytes.Length -gt 524288){throw 'OBSERVER_EVIDENCE_BOUND_PRESERVE_IN_MEMORY'}
$path=Join-Path $out 'actual.json'
$f=[IO.FileStream]::new($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$f.Write($bytes,0,$bytes.Length);$f.Flush($true)}finally{$f.Dispose()}
[pscustomobject]@{state=$result.state;stopReason=$reason;samples=$samples.Count;bytes=$bytes.Length;guard=$guardId}|ConvertTo-Json -Compress
