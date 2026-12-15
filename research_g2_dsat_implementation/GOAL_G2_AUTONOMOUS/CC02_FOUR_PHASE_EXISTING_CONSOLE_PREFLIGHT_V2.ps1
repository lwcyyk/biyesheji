#requires -Version 5.1
param(
    [Parameter(Mandatory=$true)][ValidateRange(1,2147483647)][int]$ExpectedHostPid,
    [Parameter(Mandatory=$true)][ValidateRange(1,9223372036854775807)][long]$ExpectedHostCreated
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if($PSVersionTable.PSEdition -ne 'Desktop' -or ![Environment]::Is64BitProcess -or $PSCommandPath){
    throw 'VERIFIED_DESKTOP_CONSOLE_LOADER_REQUIRED'
}
if($PID -ne $ExpectedHostPid){throw 'EXISTING_HOST_PID'}

$source=@'
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.Principal;
using System.Text;
using System.Threading.Tasks;
using Microsoft.Win32.SafeHandles;

public static class CC02ExistingConsolePreflightV1
{
    const string OwnerSid="S-1-5-21-3999791725-3004789629-844009965-1001";
    const string ConsoleImage=@"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe";
    const string DotnetImage=@"C:\Program Files\dotnet\dotnet.exe";
    const int MaxLane=4096, MaxReads=16;

    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern uint WaitForSingleObject(SafeProcessHandle p,uint ms);
    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool GetProcessTimes(SafeProcessHandle p,out long born,out long end,out long kernel,out long user);
    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool GetExitCodeProcess(SafeProcessHandle p,out uint code);
    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool IsProcessInJob(SafeProcessHandle p,IntPtr job,out bool member);
    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true,CharSet=CharSet.Unicode)]
    static extern bool QueryFullProcessImageNameW(SafeProcessHandle p,uint flags,StringBuilder name,ref int length);
    [DllImport("advapi32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool OpenProcessToken(SafeProcessHandle p,uint rights,out SafeFileHandle token);
    [DllImport("advapi32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool GetTokenInformation(SafeFileHandle token,int kind,out int value,int capacity,out int used);

    public sealed class LaneProof {
        public int Bytes,ReadRequests;
        public bool Eof;
        public string BytesBase64,Issue;
    }
    sealed class Lane {
        readonly byte[] buffer=new byte[MaxLane+1];
        readonly object gate=new object();
        int used,requests;
        bool eof;
        string issue;
        internal async Task Read(Stream stream,long deadline) {
            while(true) {
                int start;
                lock(gate){
                    if(Stopwatch.GetTimestamp()>=deadline){issue="LANE_DEADLINE";return;}
                    if(requests>=MaxReads||used>=buffer.Length){issue="LANE_LIMIT";return;}
                    start=used;requests++;
                }
                int n;
                try{n=await stream.ReadAsync(buffer,start,buffer.Length-start).ConfigureAwait(false);}
                catch(IOException){lock(gate){issue="LANE_READ_FAILED";}return;}
                catch(InvalidOperationException){lock(gate){issue="LANE_READ_FAILED";}return;}
                lock(gate){
                    if(n==0){eof=true;return;}
                    used+=n;
                    if(used>MaxLane){issue="LANE_LIMIT";return;}
                }
            }
        }
        internal LaneProof Snapshot(){
            lock(gate){
                int length=Math.Min(used,MaxLane);
                return new LaneProof{Bytes=length,ReadRequests=requests,Eof=eof,
                    BytesBase64=Convert.ToBase64String(buffer,0,length),Issue=issue};
            }
        }
    }

    public sealed class Result {
        public int HostPid,ChildPid,TokenType,TokenElevation;
        public long HostCreated,ChildCreated,ChildExited;
        public uint? Exit;
        public bool HostJob,JobRead,ChildJob,IdentityRead,LiveThroughoutIdentity,OriginalTerminal,Retained;
        public string ChildImage,State,Issue;
        public LaneProof Stdout,Stderr;
    }
    sealed class Custody {
        internal Process Process;
        internal Task Collection;
        internal IList<FileStream> Pins;
    }
    static Custody pending;

    static bool Image(SafeProcessHandle h,out string image){
        var name=new StringBuilder(512);int n=512;
        bool ok=QueryFullProcessImageNameW(h,0,name,ref n);
        image=ok?name.ToString():null;
        return ok;
    }
    static bool Primary(SafeProcessHandle h,out int kind,out int elevated){
        kind=0;elevated=0;
        SafeFileHandle token;
        if(!OpenProcessToken(h,8,out token))return false;
        using(token){
            int a,b;
            return GetTokenInformation(token,8,out kind,4,out a)&&a==4&&GetTokenInformation(token,20,out elevated,4,out b)&&b==4;
        }
    }

    public static Result Host(int expectedPid,long expectedCreated){
        var result=new Result{State="HOST_UNKNOWN"};
        using(var self=Process.GetCurrentProcess()){
            result.HostPid=self.Id;
            if(self.Id!=expectedPid){result.Issue="EXISTING_HOST_PID";return result;}
            var original=self.SafeHandle;
            string name;
            if(!Image(original,out name)||!String.Equals(name,ConsoleImage,StringComparison.OrdinalIgnoreCase)){
                result.Issue="EXISTING_HOST_IMAGE";return result;
            }
            long born,gone,k,u;
            if(!GetProcessTimes(original,out born,out gone,out k,out u)||born!=expectedCreated||gone!=0){
                result.Issue="EXISTING_HOST_CREATION";return result;
            }
            result.HostCreated=born;
            if(!IsProcessInJob(original,IntPtr.Zero,out result.HostJob)||result.HostJob){result.Issue="EXISTING_HOST_JOB";return result;}
            if(!Primary(original,out result.TokenType,out result.TokenElevation)||result.TokenType!=1||result.TokenElevation!=1){
                result.Issue="EXISTING_HOST_PRIMARY";return result;
            }
            using(var who=WindowsIdentity.GetCurrent()){
                if(who.User.Value!=OwnerSid||!new WindowsPrincipal(who).IsInRole(WindowsBuiltInRole.Administrator)){
                    result.Issue="EXISTING_HOST_OWNER";return result;
                }
            }
        }
        result.State="HOST_READY";
        return result;
    }

    // The caller pins its image/config/assembly/scope sources through actual terminal observation.
    public static Result Observe(ProcessStartInfo start,IList<FileStream> pins,long deadline){
        var result=new Result{State="UNKNOWN"};
        if(pending!=null||Stopwatch.GetTimestamp()>=deadline){result.Issue="PREFLIGHT_ALLOCATION_UNAVAILABLE";return result;}
        var rawOut=new Lane();var rawError=new Lane();
        Process process=null;
        Task collection=null;
        try {
            process=Process.Start(start);
            if(process==null){result.Issue="START_UNKNOWN";return result;}
            result.ChildPid=process.Id;
            var original=process.SafeHandle;
            collection=Task.WhenAll(rawOut.Read(process.StandardOutput.BaseStream,deadline),rawError.Read(process.StandardError.BaseStream,deadline));
            long born,gone,k,u;
            bool created=GetProcessTimes(original,out born,out gone,out k,out u)&&born>0&&gone==0;
            result.ChildCreated=born;
            result.JobRead=IsProcessInJob(original,IntPtr.Zero,out result.ChildJob);
            result.IdentityRead=Image(original,out result.ChildImage)&&Primary(original,out result.TokenType,out result.TokenElevation);
            long again,end;
            result.LiveThroughoutIdentity=created&&GetProcessTimes(original,out again,out end,out k,out u)&&again==born&&end==0;
            long remaining=deadline-Stopwatch.GetTimestamp();
            if(remaining>0&&!collection.IsCompleted)collection.Wait((int)(remaining*1000/Stopwatch.Frequency));
            result.Stdout=rawOut.Snapshot();result.Stderr=rawError.Snapshot();
            remaining=deadline-Stopwatch.GetTimestamp();
            if(remaining<=0){result.Issue="PREFLIGHT_DEADLINE";return result;}
            uint wait=(result.Stdout.Eof&&result.Stderr.Eof)?(uint)(remaining*1000/Stopwatch.Frequency):0;
            if(WaitForSingleObject(original,wait)!=0){result.Issue="ORIGINAL_TERMINAL_PENDING";return result;}
            if(Stopwatch.GetTimestamp()>=deadline){result.Issue="PREFLIGHT_TERMINAL_AFTER_DEADLINE";return result;}
            uint exit;
            if(!GetProcessTimes(original,out again,out end,out k,out u)||again!=born||end<born||!GetExitCodeProcess(original,out exit)){
                result.Issue="ORIGINAL_TERMINAL_IDENTITY";return result;
            }
            result.OriginalTerminal=true;result.ChildExited=end;result.Exit=exit;
            if(result.Stdout.Eof&&result.Stderr.Eof&&result.Stdout.Issue==null&&result.Stderr.Issue==null&&result.LiveThroughoutIdentity&&
               result.IdentityRead&&result.JobRead&&!result.ChildJob&&result.TokenType==1&&result.TokenElevation==1&&
               String.Equals(result.ChildImage,DotnetImage,StringComparison.OrdinalIgnoreCase)&&exit==0){result.State="PREFLIGHT_EVIDENCE_READY";}
            else{result.Issue="PREFLIGHT_CONDITIONS_UNMET";}
        } catch(Exception ex) {
            if(!(ex is IOException||ex is InvalidOperationException||ex is AggregateException||ex is System.ComponentModel.Win32Exception))throw;
            result.Issue=ex.GetType().Name;
        } finally {
            if(result.Stdout==null)result.Stdout=rawOut.Snapshot();
            if(result.Stderr==null)result.Stderr=rawError.Snapshot();
            if(process!=null){
                if(!result.OriginalTerminal||collection==null||!collection.IsCompleted){
                    pending=new Custody{Process=process,Collection=collection,Pins=pins};result.Retained=true;
                }else{process.Dispose();}
            }
        }
        return result;
    }
}
'@
Add-Type -TypeDefinition $source
$hostState=[CC02ExistingConsolePreflightV1]::Host($ExpectedHostPid,$ExpectedHostCreated)
if($hostState.State -cne 'HOST_READY'){
    $hostState|ConvertTo-Json -Depth 5 -Compress
    throw $hostState.Issue
}

$work='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$tool='C:\ProgramData\G2-CC02-SlotQualification-V1\tool'
$paths=@('C:\Program Files\dotnet\dotnet.exe',(Join-Path $tool 'CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V2.dll'),
    (Join-Path $tool 'CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V2.runtimeconfig.json'),(Join-Path $tool 'CC02_FOUR_PHASE_BOOT_SCOPE_V1.json'))
$lengths=@(162104,39936,124,412)
$hashes=@('0755ae28d1e27351014a3531a80fb13ff03adc312a6fd294e14d07193dd132d2',
    '53740ce749b1d9be0580c4fec704e06811363a58b2bff91a4bf9915811c47d14',
    'abd4d8c25d11ba9bb1b7eb4f4a38183db6171c9928579291485cd94eab3ad543',
    '7d3f9f3e65acba7388e1feca0abf41298bb9e87a26418abd0e0f8861303a882f')
$pins=[Collections.Generic.List[IO.FileStream]]::new()
$result=$null
function Save-New([string]$name,$data){
    $file=[IO.FileStream]::new((Join-Path $work $name),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{
        $bytes=[Text.UTF8Encoding]::new($false,$true).GetBytes(($data|ConvertTo-Json -Depth 8 -Compress)+[char]10)
        $file.Write($bytes,0,$bytes.Length);$file.Flush($true)
    }finally{$file.Dispose()}
}
try{
    for($i=0;$i -lt $paths.Length;$i++){
        $file=[IO.FileStream]::new($paths[$i],[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
        $pins.Add($file)
        $sha=[Security.Cryptography.SHA256]::Create()
        try{
            $seen=([BitConverter]::ToString($sha.ComputeHash($file))).Replace('-','').ToLowerInvariant()
            if($file.Length -ne $lengths[$i] -or $seen -cne $hashes[$i]){throw 'PREFLIGHT_PROTECTED_SOURCE_DRIFT'}
        }finally{$sha.Dispose()}
    }
    $argsText='exec --runtimeconfig "'+$paths[2]+'" "'+$paths[1]+'" preflight '+$hashes[3]+' '+$lengths[3]
    $start=[Diagnostics.ProcessStartInfo]::new($paths[0],$argsText)
    $start.WorkingDirectory=$tool;$start.UseShellExecute=$false;$start.CreateNoWindow=$true
    $start.RedirectStandardOutput=$true;$start.RedirectStandardError=$true
    $start.EnvironmentVariables.Clear()
    $start.EnvironmentVariables['SystemRoot']='C:\Windows'
    $start.EnvironmentVariables['WINDIR']='C:\Windows'
    $start.EnvironmentVariables['SystemDrive']='C:'
    $start.EnvironmentVariables['PATH']='C:\Windows\System32;C:\Windows'
    $start.EnvironmentVariables['DOTNET_ROOT']='C:\Program Files\dotnet'
    $start.EnvironmentVariables['DOTNET_CLI_TELEMETRY_OPTOUT']='1'
    foreach($prior in @('CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_DISPATCH_V1.json','CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_ACTUAL_V1.json',
                        'CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_ACTUAL_V2.json')){
        if(Test-Path -LiteralPath (Join-Path $work $prior)){throw 'PREFLIGHT_PREVIOUS_ATTEMPT_PRESENT'}
    }
    Save-New 'CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_DISPATCH_V2.json' ([ordered]@{
        schema='cc02-existing-console-preflight-dispatch-v2';parentPid=$hostState.HostPid;parentCreated=[string]$hostState.HostCreated;
        oldProtectedScopeSha=$hashes[3];maxPreflights=1;fourPhaseStarts=0;credentialReads=0;protectedWrites=0})
    $clock=[Diagnostics.Stopwatch]::GetTimestamp()+20*[Diagnostics.Stopwatch]::Frequency
    $result=[CC02ExistingConsolePreflightV1]::Observe($start,$pins,$clock)
    $note=[ordered]@{schema='cc02-existing-console-preflight-v2';actualHost=$hostState;child=$result;
        roleRuntimeCertified=$false;fourPhaseStarts=0;credentialReads=0;protectedWrites=0}
    Save-New 'CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_ACTUAL_V2.json' $note
    $note|ConvertTo-Json -Depth 8 -Compress
}finally{
    if($null -eq $result -or !$result.Retained){foreach($item in $pins){$item.Dispose()}}
}
