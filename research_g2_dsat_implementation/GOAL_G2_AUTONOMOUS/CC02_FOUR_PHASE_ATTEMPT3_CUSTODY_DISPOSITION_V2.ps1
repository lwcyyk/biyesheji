#requires -Version 5.1
[CmdletBinding()]
param([Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{64}\z')][string]$DecisionSha256)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$utf8=New-Object Text.UTF8Encoding($false,$true)
function Require([bool]$valid,[string]$code){if(-not $valid){throw [InvalidOperationException]::new($code)}}
function Local([string]$leaf){[IO.Path]::Combine($root,$leaf)}
function ReadJson([string]$leaf){[IO.File]::ReadAllText((Local $leaf),$utf8)|ConvertFrom-Json}
function Hash([string]$path){
    $stream=[IO.FileStream]::new($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::ReadWrite,1)
    $sha=[Security.Cryptography.SHA256]::Create()
    try{([BitConverter]::ToString($sha.ComputeHash($stream))).Replace('-','').ToLowerInvariant()}
    finally{$sha.Dispose();$stream.Dispose()}
}
function WriteNew([string]$leaf,$value){
    $file=[IO.FileStream]::new((Local $leaf),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$bytes=$utf8.GetBytes(($value|ConvertTo-Json -Depth 12 -Compress)+[char]10);$file.Write($bytes,0,$bytes.Length);$file.Flush($true)}
    finally{$file.Dispose()}
}
Require ($PSVersionTable.PSEdition -eq 'Desktop' -and [Environment]::Is64BitProcess -and $PID -eq 7764) 'ORIGINAL_ADMIN_CONSOLE_REQUIRED'
$self=[Diagnostics.Process]::GetCurrentProcess()
try{Require ([string]$self.StartTime.ToFileTimeUtc() -ceq '134401724923287145') 'CONSOLE_EPOCH_CHANGED'}finally{$self.Dispose()}
$id=[Security.Principal.WindowsIdentity]::GetCurrent()
try{
    $principal=[Security.Principal.WindowsPrincipal]::new($id)
    Require ($id.User.Value -ceq 'S-1-5-21-3999791725-3004789629-844009965-1001' -and
        $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) 'ORIGINAL_ADMIN_TOKEN_REQUIRED'
}finally{$id.Dispose()}
$aLeaf='CC02_FOUR_PHASE_ATTEMPT3_DISPOSITION_CONHOST_USER_APPROVAL_EVENT_V1.json'
Require ((Hash (Local $aLeaf)) -ceq $DecisionSha256) 'REAL_USER_DECISION_SHA_REQUIRED'
$approval=ReadJson $aLeaf
Require ($approval.decision -ceq 'APPROVE' -and $approval.custodyDispositionApproved -is [bool] -and
    $approval.custodyDispositionApproved -and $approval.requestSha256 -ceq (Hash (Local 'CC02_FOUR_PHASE_ATTEMPT3_DISPOSITION_CONHOST_REQUEST_V1.md')) -and
    $approval.dispositionScriptSha256 -ceq (Hash $PSCommandPath)) 'EXACT_DISPOSITION_DECISION_REQUIRED'
$prior=ReadJson 'CC02_FOUR_PHASE_ATTEMPT3_ACTUAL_UNKNOWN_ACCEPTANCE_V1.json'
Require ($prior.parentCommitValid -and $prior.formalSuiteAttempts -eq 3 -and $prior.receiver.offers -eq 0 -and
    $prior.actualVerdict -ceq 'UNKNOWN_LIVE_ORIGINAL_CUSTODY_BEFORE_FIRST_PHASE' -and
    $approval.originalOuterPid -eq 39780 -and $approval.originalSupervisorPid -eq 31092 -and
    [string]$approval.originalOuterCreated -ceq '134402135065611953' -and
    [string]$approval.originalSupervisorCreated -ceq '134402135067579084') 'WRONG_ORIGINAL_RUN'
foreach($e in @($prior.archives.parent,$prior.archives.master)){
    Require ((Hash $e.source) -ceq $e.snapshot.sha256 -and (Hash $e.snapshot.path) -ceq $e.snapshot.sha256) 'PRESERVED_ORIGINAL_OR_SNAPSHOT_CHANGED'
}
$v35=ReadJson 'CC02_FOUR_PHASE_ATTEMPT4_CHAIN_BUILD_ACTUAL_V1.json'
Require (-not [IO.File]::Exists((Local $v35.newFormalPackage)) -and -not [IO.File]::Exists((Local $v35.newParentReceipt))) 'NEW_ATTEMPT_ALREADY_PRESENT'
Require ($null -eq (Get-Process -Id 40064 -ErrorAction SilentlyContinue)) 'THIRD_WORKER_STATUS_CHANGED'
$baseDecision='CC02_FOUR_PHASE_ATTEMPT4_USER_APPROVAL_AND_CUSTODY_EVENT_V1.json'
Require ($approval.baseDecisionSha256 -ceq (Hash (Local $baseDecision)) -and
    (ReadJson $baseDecision).decision -ceq 'APPROVE') 'BASE_DECISION_REQUIRED'
$consoleImage='C:\Windows\System32\conhost.exe'
$signature=Get-AuthenticodeSignature -LiteralPath $consoleImage
Require ($signature.Status -eq 'Valid' -and $signature.SignerCertificate.Subject.StartsWith('CN=Microsoft Windows,',[StringComparison]::Ordinal) -and
    (Hash $consoleImage) -ceq 'dd5c3514132d92052004d302c66c756ffb6beef572de6538b4fc55f62579eb11') 'WINDOWS_CONSOLE_FILE_CHANGED'
$children=@(Get-CimInstance Win32_Process -Filter 'ParentProcessId=39780 OR ParentProcessId=31092')
$normal=@($children|Where-Object {$_.ProcessId -eq 31092 -and $_.ParentProcessId -eq 39780 -and $_.Name -eq 'dotnet.exe'})
$first=@($children|Where-Object {$_.ProcessId -eq 17532 -and $_.ParentProcessId -eq 39780 -and $_.Name -eq 'conhost.exe'})
$second=@($children|Where-Object {$_.ProcessId -eq 24448 -and $_.ParentProcessId -eq 31092 -and $_.Name -eq 'conhost.exe'})
Require ($children.Count -eq 3 -and $normal.Count -eq 1 -and $first.Count -eq 1 -and $second.Count -eq 1 -and
    @(Get-CimInstance Win32_Process -Filter 'ParentProcessId=17532 OR ParentProcessId=24448').Count -eq 0) 'UNEXPECTED_LIVE_CHILD'
Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

public static class CC02ThirdAttemptDispositionV2
{
    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern SafeProcessHandle OpenProcess(uint access,bool inherit,uint pid);
    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool GetProcessTimes(SafeProcessHandle process,out long born,out long ended,out long kernel,out long user);
    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true,CharSet=CharSet.Unicode)]
    static extern bool QueryFullProcessImageNameW(SafeProcessHandle process,uint flags,StringBuilder name,ref int capacity);
    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern uint WaitForSingleObject(SafeProcessHandle process,uint milliseconds);
    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool TerminateProcess(SafeProcessHandle process,uint exitCode);
    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool GetExitCodeProcess(SafeProcessHandle process,out uint exitCode);

    static void Win(bool ok){if(!ok)throw new Win32Exception(Marshal.GetLastWin32Error());}
    public static SafeProcessHandle Bind(uint pid,long expectedBirth)
    {
        if(!((pid==39780&&expectedBirth==134402135065611953L)||(pid==31092&&expectedBirth==134402135067579084L)))
            throw new InvalidOperationException("SCOPE_PID_BIRTH");
        var h=OpenProcess(0x101001,false,pid);
        try {
            Win(!h.IsInvalid);
            long born,ended,kernel,user; Win(GetProcessTimes(h,out born,out ended,out kernel,out user));
            int width=512; var name=new StringBuilder(width);
            Win(QueryFullProcessImageNameW(h,0,name,ref width));
            if(born!=expectedBirth||ended!=0||!String.Equals(name.ToString(),@"C:\Program Files\dotnet\dotnet.exe",StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("ORIGINAL_IDENTITY_OR_EXIT");
            return h;
        }catch {h.Dispose();throw;}
    }
    public static void CheckConsoleCompanion(uint pid,long expectedBirth)
    {
        if(!((pid==17532&&expectedBirth==134402135065776497L)||(pid==24448&&expectedBirth==134402135067920825L)))
            throw new InvalidOperationException("CONSOLE_SCOPE_PID_BIRTH");
        using(var h=OpenProcess(0x1000,false,pid)){
            Win(!h.IsInvalid);
            long born,ended,kernel,user; Win(GetProcessTimes(h,out born,out ended,out kernel,out user));
            int width=512; var name=new StringBuilder(width);
            Win(QueryFullProcessImageNameW(h,0,name,ref width));
            if(born!=expectedBirth||ended!=0||!String.Equals(name.ToString(),@"C:\Windows\System32\conhost.exe",StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("CONSOLE_COMPANION_IDENTITY");
        }
    }
    public static bool Terminated(SafeProcessHandle h,uint milliseconds)
    {
        uint observed=WaitForSingleObject(h,milliseconds);
        if(observed==0)return true;
        if(observed==258)return false;
        throw new Win32Exception(Marshal.GetLastWin32Error());
    }
    public static void RequestStop(SafeProcessHandle h){Win(TerminateProcess(h,0x43433034));}
    public static uint ExitCode(SafeProcessHandle h)
    {
        if(!Terminated(h,0))throw new InvalidOperationException("ORIGINAL_TERMINAL_UNCONFIRMED");
        uint code;Win(GetExitCodeProcess(h,out code));return code;
    }
}
'@
$supervisor=$null;$outer=$null
$rows=New-Object 'System.Collections.Generic.List[object]'
$fault=$null
try{
    [CC02ThirdAttemptDispositionV2]::CheckConsoleCompanion(17532,134402135065776497L)
    [CC02ThirdAttemptDispositionV2]::CheckConsoleCompanion(24448,134402135067920825L)
    $supervisor=[CC02ThirdAttemptDispositionV2]::Bind(31092,134402135067579084L)
    $outer=[CC02ThirdAttemptDispositionV2]::Bind(39780,134402135065611953L)
    WriteNew 'CC02_FOUR_PHASE_ATTEMPT3_DISPOSITION_STARTED_V2.json' ([ordered]@{
        at=[DateTimeOffset]::Now.ToString('o');decisionSha=$DecisionSha256;console=$PID
        originalSupervisor=31092;originalOuter=39780;worker=40064
    })
    foreach($step in @(@(31092,$supervisor),@(39780,$outer))){
        $row=[ordered]@{pid=$step[0];stopIssued=$false;terminal=$false;dispositionExitCode=$null}
        $rows.Add($row)
        if(-not [CC02ThirdAttemptDispositionV2]::Terminated($step[1],0)){
            $row.stopIssued=$true
            [CC02ThirdAttemptDispositionV2]::RequestStop($step[1])
        }
        $row.terminal=[CC02ThirdAttemptDispositionV2]::Terminated($step[1],5000)
        Require $row.terminal 'ORIGINAL_STOP_TIMEOUT'
        $row.dispositionExitCode=[CC02ThirdAttemptDispositionV2]::ExitCode($step[1])
    }
    foreach($evidence in @($prior.archives.parent,$prior.archives.master)){
        Require ((Hash $evidence.source) -ceq $evidence.snapshot.sha256) 'ORIGINAL_AFTER_DISPOSITION_CHANGED'
    }
} catch {
    $base=$_.Exception.GetBaseException()
    $fault=if($base -is [ComponentModel.Win32Exception]){'WIN32_'+$base.NativeErrorCode}else{$base.GetType().Name}
} finally{
    if($outer){$outer.Dispose()}
    if($supervisor){$supervisor.Dispose()}
}
$result=[ordered]@{
    schema='cc02-third-originals-disposition-v1';at=[DateTimeOffset]::Now.ToString('o');decisionSha=$DecisionSha256
    mutations=$rows;result=$(if($fault){'UNKNOWN'}else{'DISPOSITION_CONFIRMED'});issue=$fault
    historicalAttempt3='UNKNOWN';formalStarts=0;protectedWrites=0;credentialsRead=0
    verifiedConsoleCompanions=@(17532,24448);companionStopRequests=0
}
WriteNew 'CC02_FOUR_PHASE_ATTEMPT3_DISPOSITION_ACTUAL_V2.json' $result
$result|ConvertTo-Json -Depth 12 -Compress
