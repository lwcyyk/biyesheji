#requires -Version 7.0
# Production Run only. Historical descriptor admission remains in Runner V12.
[CmdletBinding()]
param(
    [Parameter(Mandatory,ParameterSetName='Run')][switch]$ExecuteApprovedRun,
    [Parameter(Mandatory,ParameterSetName='Run')][Collections.Generic.Queue[byte[]]]$NativeSource,
    [Parameter(Mandatory,ParameterSetName='Run')][Collections.Generic.List[IO.Pipes.NamedPipeClientStream]]$BootPipes,
    [Parameter(Mandatory,ParameterSetName='Run')][Func[IO.Pipes.NamedPipeClientStream,int,bool]]$VerifiedControl,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidatePattern('\A[0-9a-f]{48}\z')][string]$ExpectedMasterId,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidatePattern('\A[0-9a-f]{64}\z')][string]$ExecutionApprovalSha256,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{64}\z')][string]$ProbeSha256,
    [Parameter(Mandatory)][ValidateRange(40427,65536)][int]$ProbeLength,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidatePattern('\A[0-9a-f]{48}\z')][string]$ProbeFileId,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidatePattern('\A[0-9a-f]{64}\z')][string]$StagingSd,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidatePattern('\A[0-9a-f]{64}\z')][string]$PublishedSd,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidatePattern('\A[0-9a-f]{64}\z')][string]$ClaimSd,
    [Parameter(Mandatory)][ValidateRange(1,2147483647)][int]$OrdinaryHostPid,
    [Parameter(Mandatory)][ValidateRange(1,[long]::MaxValue)][long]$OrdinaryHostCreated,
    [Parameter(Mandatory)][ValidateLength(1,511)][string]$OrdinaryHostImage,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidateRange(1,2147483647)][int]$SupervisorPid,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidateRange(1,[long]::MaxValue)][long]$SupervisorCreated,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidateLength(1,511)][string]$SupervisorImage,
    [Parameter(Mandatory,ParameterSetName='Run')][long]$SupervisorWorkDeadline,
    [Parameter(Mandatory,ParameterSetName='Run')][long]$SupervisorTailDeadline,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{32}\z')][string]$EvidenceId
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = 'C:\ProgramData\G2-CC02-SlotQualification-V1'
$image = 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
$imageSha = 'd8f182560210d43baaf767d482ad1dc1207372522e91413b9d5e515a875e552d'
$ordinarySid = 'S-1-5-21-3999791725-3004789629-844009965-1001'
$ownerSid = 'S-1-5-21-3999791725-3004789629-844009965-1008'
$names = @{
    tool = 'tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V16.ps1'
    stage = 'staging\SYN_A.raw'
    published = 'published\SYN_A.raw'
    claim = 'authority\SYN_A.claim'
    fresh = 'authority\SYN_B.claim'
    initial = 'verifier\initial.json'
    before = 'verifier\ordinary-before.json'
    writer = 'verifier\writer.json'
    restart = 'verifier\restart.json'
    after = 'verifier\after.json'
}
$folders = [ordered]@{
    volume = @('C:\','b15eeaec8deaec5e05000000000005000000000000000000','9883229953ef0673df9d964decd6f2363795c46090c20a397a006c4ff7a8c6ea')
    parent = @('C:\ProgramData','b15eeaec8deaec5eda010000000001000000000000000000','c0811643edc9703aa06642dfe053b7a0c3062cbaba03b6b169bde6962248f6a6')
    root = @($root,'b15eeaec8deaec5e69361a000000fc000000000000000000','786af9a43d981408c18dfbc7558f2ae01f3732016d4f6fa577f899f95ab66bf6')
    tool = @(($root+'\tool'),'b15eeaec8deaec5eb5792100000088000000000000000000','c84a705b33a658fb95e8db5aa7105c9725fbc4dcb3ac71e52c578a8d7235da23')
    staging = @(($root+'\staging'),'b15eeaec8deaec5e0483210000001b000000000000000000','3b480f9e1890d942ab98452f40f84b87cdc51e8a730003be05481d67751d7a87')
    published = @(($root+'\published'),'b15eeaec8deaec5e5d0322000000d3000000000000000000','97949a1bdbecf66ed389f55ded337f67a33d280b357361b94086b4443aa78a95')
    authority = @(($root+'\authority'),'b15eeaec8deaec5e5f5a22000000bb010000000000000000','cb8548511dd94ab06c915ae0fd3630982bc311c3b657040a21dec78d9df15834')
    verifier = @(($root+'\verifier'),'b15eeaec8deaec5e587422000000a3010000000000000000','c84a705b33a658fb95e8db5aa7105c9725fbc4dcb3ac71e52c578a8d7235da23')
}
$utf8 = [Text.UTF8Encoding]::new($false,$true)
$fixture = [byte[]] @(83,89,78,45,65,33,10)
$recordSddl = 'O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;FR;;;'+$ordinarySid+')(A;;FR;;;'+$ownerSid+')'


function Require([bool]$Value,[string]$Code) {
    if (-not $Value) { throw [InvalidOperationException]::new($Code) }
}
function SlotPath([string]$Name) { return [IO.Path]::Combine($root,$names[$Name]) }
function HashBytes([byte[]]$Bytes) {
    return [CC02SyntheticRunner.Native]::Sha($Bytes)
}
function JsonBytes($Value,[int]$Cap=8192) {
    $bytes = $utf8.GetBytes((ConvertTo-Json -InputObject $Value -Depth 10 -Compress) + [char]10)
    Require ($bytes.Length -le $Cap) 'RECORD_LENGTH'
    return ,$bytes
}
function Write-Seal([string]$Name,[byte[]]$Bytes,[int]$Count=-1) {
    if($Count -lt 0){$Count=$Bytes.Length}
    Require ($Name -in @('initial','before','writer','restart') -and $Count -le $Bytes.Length -and $Count -le 8192) 'SEAL_SCOPE'
    $file = [CC02SyntheticRunner.Native]::NewRecord($meter,(SlotPath $Name),$recordSddl)
    $sealed = $false
    try { [CC02SyntheticRunner.Native]::WriteRecordPrefix($meter,$file,$Bytes,$Count); $sealed=$true }
    finally { [CC02SyntheticRunner.Native]::Close($meter,$file,(-not $sealed)) }
    return [CC02SyntheticRunner.Native]::ShaPrefix($Bytes,$Count)
}
function Journal($Object,[switch]$Tail) {
    $line = JsonBytes $Object 8192
    [CC02SyntheticRunner.Native]::WriteRecord($meter,$journal,$line,[bool]$Tail)
    $script:journalBytes += $line.Length
}
function Small-Issue($Value) {
    if ($null -eq $Value) { return $null }
    if ($Value -cmatch '\A[A-Za-z0-9_]{1,96}\z') { return $Value }
    return 'UNRECOGNIZED_FAILURE_CODE'
}
function Invoke-Phase([string]$Phase,[string]$EvidenceSha) {
    $argv = '"'+$image+'" -NoLogo -NoProfile -NonInteractive -File "'+(SlotPath 'tool') +
        '" -Phase '+$Phase+' -InitialSha256 '+$initialSha+' -SourceSha256 '+$ProbeSha256+' -BootId '+$boot+
        ' -WorkDeadlineTicks '+$meter.Deadline+' -CleanupDeadlineTicks '+
        [Math]::Min($meter.TailDeadline,$meter.Deadline+30*[Diagnostics.Stopwatch]::Frequency)
    if ($EvidenceSha) { $argv += ' -PhaseEvidenceSha256 '+$EvidenceSha }
    if ($Phase -in @('ObserverBefore','ObserverAfter')) {
        $argv += ' -CaptureId '+$EvidenceId+' -CaptureServerPid '+$PID
    }
    Require ($argv.Length -le 700) 'PINNED_ARGUMENT_WIDTH'
    $frame.Begin()
    $argv=[Collections.Generic.List[string]]@($argv)
    $result = [CC02SyntheticRunner.Native]::Launch($meter,$evidence,$frame,$Phase,$image,$argv,$ordinaryParent,$password,$EvidenceId)
    $argv=$null
    if ($null -ne $result.WriterToken) { $owned.Add($result.WriterToken) }
    if ($null -ne $result.OriginalProcess) { $owned.Add($result.OriginalProcess) }
    if ($null -ne $result.Error -and -not $result.ResumeIssued) {
        $script:birthFailure=[ordered]@{
            phase=$Phase; pid=$result.Pid; birthConfirmed=$result.BirthConfirmed
            created=[string]$result.Created; exited=[string]$result.Exited
            stopIssued=$result.StopIssued; stopWin32=$result.StopWin32
            terminal=$result.Terminal; exitCode=$result.ExitCode; issue=(Small-Issue $result.Error)
        }
    }
    $complete=$null -eq $result.Error -and $result.Terminal -and $result.OutEof -and $result.ErrEof -and
        -not $result.TimedOut -and $result.ExitCode -eq 0 -and $frame.StderrLength -eq 0
    $phaseRecord = [ordered]@{
        phase=$Phase; pid=$result.Pid; created=[string]$result.Created; exited=[string]$result.Exited
        terminal=$result.Terminal; stdoutEof=$result.OutEof; stderrEof=$result.ErrEof
        exitCode=$result.ExitCode; timeout=$result.TimedOut; issue=(Small-Issue $result.Error)
    }
    if($result.PendingReads -ne 0){
        Require ($result.PendingReads -in 1,2,3 -and
            $result.Error -cin @('PIPE_OWNERSHIP_UNKNOWN','CLEANUP_UNCONFIRMED')) 'PENDING_READ_STATE'
        $phaseRecord.pendingReads=$result.PendingReads
    }
    $script:pending = JsonBytes $phaseRecord 320
    Require $complete 'PHASE_NOT_CONFIRMED'
    $count=$frame.Render($script:pending,$null)
    [CC02SyntheticRunner.Native]::WriteRecordPrefix($meter,$journal,$frame.Wire,$count)
    $script:journalBytes += $count
    $script:pending = $null
    if ($Phase -ne 'Writer') {
        [CC02SyntheticRunner.Native]::Close($meter,$result.OriginalProcess)
        [void]$owned.Remove($result.OriginalProcess)
    }
    $observed = ConvertFrom-Json -InputObject ($utf8.GetString($frame.Stdout,0,$frame.StdoutLength)) -AsHashtable -ErrorAction Stop
    $roleSid = if ($Phase -in @('ObserverBefore','ObserverAfter')) {$ordinarySid} else {$ownerSid}
    Require ($observed.schema -ceq 'cc02-slot-phase-2' -and $observed.phase -ceq $Phase -and
        $observed.verdict -ceq 'PASS' -and $observed.tokenSid -ceq $roleSid -and $observed.initialSha -ceq $initialSha -and
        $observed.sourceSha -ceq $ProbeSha256 -and $observed.bootId -ceq $boot -and $observed.run -ceq $run -and
        $observed.pid -eq $result.Pid -and $observed.created -ceq [string]$result.Created -and
        $observed.bCreateCalls -eq 0 -and $observed.allowsLaunch -is [bool] -and -not $observed.allowsLaunch) 'PHASE_RECEIPT_SCOPE'
    return @{ Native=$result; Child=$observed }
}
function Assert-CredentialBuffer($Password) {
    # Bound the named credential store and its temporary UTF-16 copy.
    # The operating system and CLR resident cost still belongs to R5.
    Require ((2L*($Password.Length+1)) -le 1024) 'CREDENTIAL_NAMED_BUFFER_LIMIT'
}
function Clear-CompletedRecoveryCredential($Budget,[ref]$Owned) {
    Require ($null -ne $Owned.Value) 'RECOVERY_CREDENTIAL_MISSING'
    $Budget.Charge()
    $credential=$Owned.Value
    $Owned.Value=$null
    try { $credential.Dispose() }
    catch { throw [InvalidOperationException]::new('CREDENTIAL_CLOSE_UNCONFIRMED') }
    finally { $credential=$null }
}
function Close-Evidence($Budget,$Pipes) {
    $complete=$true
    foreach($pipe in $Pipes) {
        try { [CC02SyntheticRunner.Native]::Close($Budget,$pipe,$true) }
        catch { $complete=$false }
    }
    return $complete
}

$owned = [Collections.Generic.List[IDisposable]]::new()
$journal = $null
$script:journalBytes = 0L
$locator = $null
$password = $null
$meter = $null
$script:pending = $null
$script:birthFailure = $null
$frame = $null
$verdict = 'UNKNOWN'
$issue = $null
$pipes=$BootPipes.ToArray()
$BootPipes.Clear()
$evidence=$null
try {
    Require ($ExecuteApprovedRun -and $IsWindows -and [Environment]::Is64BitProcess) 'APPROVED_WINDOWS_RUN_REQUIRED'
    Require ($StagingSd -cne $PublishedSd) 'DISTINCT_DESCRIPTOR_PINS'
    # Late failure can share the fourth Probe with only the post-resume
    # closing set. Pre-resume failures can carry more handles, but at most
    # three earlier successful Probes have produced tails.
    Require ($ProbeLength -eq 50717 -and $ProbeSha256 -ceq '3c1b2e7af985a8e860f65b5a1d229d711b37ae504d3f78e568bccb2e54da46c6' -and $ProbeFileId -ceq 'b15eeaec8deaec5e45dc030000000d000000000000000000') 'PROBE_VOLUME_FACTS_SOURCE'
    $normalProbePlan=78+105+101+129
    $probeReadPlan=2563145+4*($ProbeLength-40427)+4*1080-43*(4096-320)+37*(400-32)-23*896-14*632+16-4*495616-33*1024-14*632-144
    $runnerReadPlan=768930+$ProbeLength+1304+80-13*(4096-320)+3*(400-32)-7*632
    # This is the known internal allocation. The protected entry must
    # admit the joint launch, monitoring, terminal and persistence costs.
    $earlyTail=42+34+17+9
    $lateTail=57+25+17+3+2
    $internalWork=$normalProbePlan+310+71+20+4+4
    Require ($internalWork -le 896 -and [Math]::Max($earlyTail,$lateTail) -le 128) 'R2_PLAN_EXCEEDS_ENVELOPE'
    Require (($probeReadPlan+$runnerReadPlan+16384+228+8192 +32768+50688+9736+4096) -le (4MB-512KB)) 'R2_READ_PLAN_EXCEEDS_ENVELOPE'
    Require (-not ('CC02SyntheticRunner.Native' -as [type])) 'FRESH_RUNNER_HOST_REQUIRED'
    # The pinned startup binder has already verified the physical source. Take ownership once.
    Require ($NativeSource.Count -eq 1) 'RUN_NATIVE_INPUT_COUNT'
    $nativeBytes=$NativeSource.Dequeue()
    try {
        Require ($null -ne $nativeBytes -and $nativeBytes.Length -eq 50688) 'RUN_NATIVE_LENGTH'
        $nativeDigest=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($nativeBytes)).ToLowerInvariant()
        Require ($nativeDigest -ceq '6ab29fb909c7cc5175ab70e2c77858c13439ef30f096cfc489dc9be2b8ee8f6b') 'RUN_NATIVE_SHA'
        $nativeAssembly=[Reflection.Assembly]::Load($nativeBytes)
        Require ($null -ne $nativeAssembly.GetType('CC02SyntheticRunner.Native',$false,$false)) 'RUN_NATIVE_TYPE'
    } finally {$nativeBytes=$null}
    $meter = [CC02SyntheticRunner.Budget]::new($ProbeLength)
    $start = [Diagnostics.Stopwatch]::GetTimestamp()
    $frequency=[Diagnostics.Stopwatch]::Frequency
    Require ($SupervisorWorkDeadline -gt $start -and $SupervisorTailDeadline -gt $SupervisorWorkDeadline -and
        $SupervisorWorkDeadline - $start -le 120*$frequency -and
        $SupervisorTailDeadline - $SupervisorWorkDeadline -le 30*$frequency) 'GLOBAL_SUPERVISOR_WINDOW'
    $meter.StartWork($start)
    $meter.Deadline=[Math]::Min($meter.Deadline,$SupervisorWorkDeadline)
    $meter.TailDeadline=[Math]::Min($meter.TailDeadline,$SupervisorTailDeadline)
    Require ($SupervisorPid -ne $PID -and $SupervisorPid -ne $OrdinaryHostPid) 'EXCLUSIVE_SUPERVISOR_ROLE'
    Require ($pipes.Count -eq 2 -and $pipes[0].IsConnected -and $pipes[1].IsConnected) 'BOOT_PIPES_REQUIRED'
    $evidence=[CC02SyntheticRunner.Native+Evidence]::new($meter,$pipes[0],$pipes[1],$SupervisorPid,$VerifiedControl)
    $owned.Add($evidence.SelectRecipient($meter,$SupervisorPid,$SupervisorCreated,$SupervisorImage))
    $evidence.VerifyRunSupervisor($meter)
    $evidence.BindApprovedJournal($ExpectedMasterId)
    $meter.Charge(1,512)
    $id=[Security.Principal.WindowsIdentity]::GetCurrent()
    try {
        $admin=[Security.Principal.WindowsPrincipal]::new($id)
        Require ($id.User.Value -ceq $ordinarySid -and $admin.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) 'TRUSTED_ADMIN_SCOPE'
        [CC02SyntheticRunner.Native]::RequireImpersonate($meter,$id.Token)
    } finally { $meter.Charge(); $id.Dispose() }
    $meter.Charge()
    Require ((Get-Service -Name seclogon -ErrorAction Stop).Status.ToString() -eq 'Running') 'SECONDARY_LOGON_REQUIRED'
    $ordinaryToken = $null
    $ordinaryParent = [CC02SyntheticRunner.Native]::BindOrdinaryDesktop($meter,$OrdinaryHostPid,$OrdinaryHostCreated,$OrdinaryHostImage,[ref]$ordinaryToken)
    $owned.Add($ordinaryParent)
    $owned.Add($ordinaryToken)
    $folderSeal=[ordered]@{}
    $syncPins=@{}
    foreach ($e in $folders.GetEnumerator()) {
        $v=$e.Value
        $maySync=$e.Key -in @('staging','published','authority')
        $handle=[CC02SyntheticRunner.Native]::PinFolder($meter,$v[0],$v[1],$v[2],$maySync)
        $owned.Add($handle)
        if($maySync){$syncPins[$e.Key]=$handle}
        $folderSeal[$e.Key]=@{id=$v[1];sd=$v[2]}
    }
    $imageFileId=''
    $owned.Add([CC02SyntheticRunner.Native]::PinFile($meter,$image,495616,$imageSha,$true,[ref]$imageFileId))
    Require ($imageFileId -ceq 'b15eeaec8deaec5e325c2200000001000000000000000000') 'INTERPRETER_FILE_ID_SCOPE'
    $protectedSourceId=''
    $owned.Add([CC02SyntheticRunner.Native]::PinFile($meter,(SlotPath 'tool'),$ProbeLength,$ProbeSha256,$false,$ProbeFileId,[ref]$protectedSourceId))
    foreach ($name in @('stage','published','claim','fresh','initial','before','writer','restart')) {
        [CC02SyntheticRunner.Native]::RequireMissing($meter,(SlotPath $name))
    }
    # The actual launcher must already hold the CREATE_NEW master.
    # This method acknowledges the same object once and keeps only append access.
    $journal=$evidence.AcceptSharedJournal($meter)
    $script:journalBytes=[long][CC02SyntheticRunner.Native]::SharedJournalStart
    $run=[Guid]::NewGuid().ToString('N')
    $boot=[Guid]::NewGuid().ToString('N')
    # This is a continuity ID for this live supervisor, not a claim about a
    # Windows reboot. The approved outer watchdog retains the same instance.
    Journal ([ordered]@{kind='cc02-admission-1';run=$run;bootId=$boot;approvalSha=$ExecutionApprovalSha256;sourceSha=$ProbeSha256})
    $password = [CC02SyntheticRunner.Native]::ReadAdmissionCredential($meter,'G2/CC02/Descriptor/G2CC02SlotV1')
    Assert-CredentialBuffer $password
    $initialSha = Write-Seal 'initial' (JsonBytes ([ordered]@{
        schema='cc02-slot-initial-2';run=$run;sourceSha=$ProbeSha256;ownerSid=$ownerSid
        bootId=$boot;fresh=$true;priorSuites=0;folders=$folderSeal
        sourceFileId=$protectedSourceId;sourceLength=$ProbeLength
        imageFileId=$imageFileId;imageSha256=$imageSha;imageLength=495616
        stagingSd=$StagingSd;publishedSd=$PublishedSd;claimSd=$ClaimSd
    }))
    $folderSeal=$null

    $frame=[CC02SyntheticRunner.Native+Frame]::new()
    $before = Invoke-Phase 'ObserverBefore' ''
    Require ($before.Child.facts.aAbsent -eq $true -and $before.Child.facts.bAbsent -eq $true -and
        $before.Child.facts.directoryRightsDenied -eq $true) 'FRESHNESS_NOT_CONFIRMED'
    $beforeSha = Write-Seal 'before' $frame.Stdout $frame.StdoutLength
    $frame.Release($before.Native)
    $before=$null
    $writer = Invoke-Phase 'Writer' $beforeSha
    $found = $writer.Child.facts
    $fixtureSha = HashBytes $fixture
    $claimSha = HashBytes ([Text.Encoding]::ASCII.GetBytes("CC02-SLOT-V1 CLAIM $run"+[char]10))
    $codes = @($found.raceCodes)
    Require ($found.publishedId -cmatch '\A[0-9a-f]{48}\z' -and $found.claimId -cmatch '\A[0-9a-f]{48}\z' -and
        $found.stageId -ceq $found.publishedId -and $found.pendingPublishSd -ceq $StagingSd -and
        $found.fixtureSha -ceq $fixtureSha -and $found.claimSha -ceq $claimSha -and $found.moveWin32 -eq 0 -and
        $found.stageFlush -eq $true -and $found.stageWriteHandleClosed -eq $true -and $found.claimFlush -eq $true -and
        $codes.Count -eq 2 -and @($codes|Where-Object {$_ -eq 0}).Count -eq 1 -and
        @($codes|Where-Object {$_ -in @(80,183)}).Count -eq 1) 'WRITER_WITNESS_INCOMPLETE'
    $writerSha = Write-Seal 'writer' $frame.Stdout $frame.StdoutLength
    $meter.Deadline = [Math]::Min($SupervisorWorkDeadline,
        [Math]::Min($start+120*$frequency,[Diagnostics.Stopwatch]::GetTimestamp()+60*$frequency))
    $acl = [CC02SyntheticRunner.Native]::PublishAcl($meter,$writer.Native,$ordinaryToken,$writer.Native.WriterToken,
        $found.publishedId,$fixtureSha,$StagingSd,$PublishedSd)
    Require ($acl.Confirmed -and $acl.Id -ceq $found.publishedId -and $acl.StageSd -ceq $StagingSd -and
        $acl.PublishedSd -ceq $PublishedSd) 'PUBLICATION_ACL_UNKNOWN'
    [CC02SyntheticRunner.Native]::Close($meter,$writer.Native.WriterToken)
    [void]$owned.Remove($writer.Native.WriterToken)
    [CC02SyntheticRunner.Native]::Close($meter,$ordinaryToken)
    [void]$owned.Remove($ordinaryToken)
    foreach ($name in @('staging','published','authority')) {
        $v=$folders[$name]
        [CC02SyntheticRunner.Native]::SyncFolder($meter,$syncPins[$name],$v[1],$v[2])
    }
    $restartSha = Write-Seal 'restart' (JsonBytes ([ordered]@{
        schema='cc02-slot-restart-2';run=$run;sourceSha=$ProbeSha256;initialSha=$initialSha;bootId=$boot
        beforeSha=$beforeSha;writerSha=$writerSha;oldPid=$writer.Native.Pid
        oldCreated=[string]$writer.Native.Created;oldExited=[string]$writer.Native.Exited;oldExitCode=$writer.Native.ExitCode
        originalTerminalObserved=$true;originalStdoutEof=$true;originalStderrEof=$true;suiteContinuity=$true
        stageSync=$true;publishedSync=$true;authoritySync=$true
        claimId=$found.claimId;claimSha=$claimSha;publishedId=$acl.Id;fixtureSha=$fixtureSha
        stagingSd=$acl.StageSd;publishedSd=$acl.PublishedSd;publishedAclConfirmed=$true
    }))
    [CC02SyntheticRunner.Native]::Close($meter,$writer.Native.OriginalProcess)
    [void]$owned.Remove($writer.Native.OriginalProcess)
    $frame.Release($writer.Native)
    $found=$writer=$codes=$beforeSha=$writerSha=$fixtureSha=$claimSha=$acl=$null
    foreach ($phase in @('Recovery','ObserverAfter')) {
        $after=Invoke-Phase $phase $restartSha
        $a=$after.Child.facts
        Require ($a.a -ceq 'CONSUMED' -and $a.b -ceq 'NOT_CONSUMED' -and $a.simulatedU -ceq 'UNKNOWN') 'CONSUMPTION_NOT_CONFIRMED'
        $frame.Release($after.Native)
        $after=$a=$null
        if ($phase -ceq 'Recovery') {
            Clear-CompletedRecoveryCredential $meter ([ref]$password)
        }
    }
    $verdict='PASS'
} catch {
    if ($null -ne $meter) { $meter.AbortWork() }
    $issue = Small-Issue ($_.Exception.GetType().Name)
    if ($_.Exception.Message -cmatch '\A[A-Z][A-Z0-9_]{0,95}\z') { $issue=$_.Exception.Message }
} finally {
    $handles=$owned.ToArray()
    [Array]::Reverse($handles)
    foreach ($h in $handles) {
        try { [CC02SyntheticRunner.Native]::Close($meter,$h,$true) }
        catch { $verdict='UNKNOWN'; $issue='OWNERSHIP_OR_TAIL_UNCONFIRMED' }
    }
    if ($null -ne $password) {
        try { $meter.Charge(1,0,0,$true); $password.Dispose() }
        catch { $verdict='UNKNOWN'; $issue='CREDENTIAL_CLOSE_UNCONFIRMED' }
        $password=$null
    }
    if ($null -ne $journal) {
        try {
            if ($null -ne $script:pending) {
                # An already issued append can have an unknown effect. Never
                # replay its body. Preserve the prefix to the independent host.
                $verdict='UNKNOWN'
            }
            $final=[ordered]@{kind='cc02-final-1';verdict=$verdict;issue=$issue
                starts=$meter.Starts;daclCalls=$meter.DaclCalls;normalReads=$meter.Reads;normalCalls=$meter.Calls
                tailReads=$meter.TailReads;tailCalls=$meter.TailCalls;preResumeFailure=$script:birthFailure
                scope='PROCESS_RECREATION_ONLY'}
            if ($null -ne $script:pending -and $null -ne $frame -and $frame.StderrLength -gt 0) {
                # A stderr-bearing phase cannot have issued the normal phase append.
                $header=JsonBytes $final 320
                $offset=$script:journalBytes
                if ($frame.OriginalTerminal) {
                    $count=$frame.Render($script:pending,$header)
                    [CC02SyntheticRunner.Native]::WriteRecordPrefix($meter,$journal,$frame.Wire,$count,$true)
                    $digest=[Convert]::FromHexString([CC02SyntheticRunner.Native]::ShaPrefix($frame.Wire,$count))
                } else {
                    # Once an append is issued, only the independent bounded
                    # outcome may follow an unknown effect. Never replay bytes.
                    $rawPrefix=$script:pending
                    $script:pending=$null
                    $rawRecord=$frame.StoreUnknown($meter,$journal,$offset,$rawPrefix,$header)
                    $count=$rawRecord.Length
                    $digest=$rawRecord.Digest
                }
                $script:journalBytes += $count
                $locator=@{ offset=$offset; length=$count; digest=$digest }
                $script:pending=$null
            } else {
                Journal $final -Tail
            }
        } catch { $verdict='UNKNOWN'; $issue='JOURNAL_TAIL_UNKNOWN' }
        try { [CC02SyntheticRunner.Native]::Close($meter,$journal,$true) }
        catch {$verdict='UNKNOWN';$issue='JOURNAL_CLOSE_UNKNOWN'}
    }
}
if ($null -ne $meter -and $null -ne $evidence) {
    try {
        if ($null -ne $locator) {
            $evidence.FinishLocator($meter,$locator.offset,$locator.length,$locator.digest)
        } elseif ($null -ne $script:pending) {
            $header=JsonBytes ([ordered]@{Verdict=$verdict;Issue=$issue}) 256
            $count=$frame.Render($script:pending,$header)
            $evidence.Finish($meter,$frame.Wire,$count)
        } else {
            $report=JsonBytes ([ordered]@{Verdict=$verdict;Issue=$issue;UnsealedPrefix=$null}) 256
            $evidence.Finish($meter,$report,$report.Length)
        }
    } catch { $verdict='UNKNOWN' }
}
if($null -eq $meter){
    foreach($pipe in $pipes){$pipe.Dispose()}
} elseif(-not (Close-Evidence $meter $pipes)){$verdict='UNKNOWN'}
if ($verdict -ne 'PASS') { exit 2 }
