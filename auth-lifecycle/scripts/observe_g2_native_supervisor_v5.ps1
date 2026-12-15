#requires -Version 5.1
[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$ManifestPath,
      [Parameter(Mandatory=$true)][string]$ManifestSha256,
      [Parameter(Mandatory=$true)][string]$BinarySha256,
      [Parameter(Mandatory=$true)][int]$BinaryBytes,
      [Parameter(Mandatory=$true)][string]$ScriptSha256)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ccBase='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$ccBinary='D:\G2-CC02-FormalHostCode-V1\g2_native_supervisor_v5.exe'
$ccOutput=Join-Path $ccBase 'G2_NATIVE_SUPERVISOR_COMPONENT_OUTER_ACTUAL_V5.json'
if($ManifestPath -cne (Join-Path $ccBase 'G2_NATIVE_SUPERVISOR_COMPONENT_MANIFEST_V5.json')){throw 'FIXED_COMPONENT_MANIFEST'}
foreach($ccHash in @($ManifestSha256,$BinarySha256,$ScriptSha256)){if($ccHash -cnotmatch '^[0-9a-f]{64}$'){throw 'EXACT_DIGEST_REQUIRED'}}
if(Test-Path -LiteralPath $ccOutput){throw 'OUTER_RECEIPT_ALREADY_EXISTS'}
if(-not ('G2C5OriginalSnapshot' -as [type])){
 Add-Type -TypeDefinition @'
using System;
using System.Text;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;
public sealed class G2C5Snapshot {
 public uint Pid; public ulong Created; public ulong Exited; public uint Exit;
 public string Image; public ulong PeakWorking; public ulong PeakCommit;
 public bool PidOk,TimesOk,ExitOk,ImageOk,MemoryOk;
 public int PidError,TimesError,ExitError,ImageError,MemoryError;
 public int Calls;
}
public static class G2C5OriginalSnapshot {
 [StructLayout(LayoutKind.Sequential)] private struct Memory {
  public uint Size,Faults;
  public UIntPtr PeakWorking,Working,PeakPaged,Paged,PeakNonPaged,NonPaged,Commit,PeakCommit,Private;
 }
 [DllImport("kernel32.dll",SetLastError=true)] private static extern uint GetProcessId(SafeProcessHandle h);
 [DllImport("kernel32.dll",SetLastError=true)] private static extern bool GetProcessTimes(SafeProcessHandle h,out ulong b,out ulong e,out ulong k,out ulong u);
 [DllImport("kernel32.dll",SetLastError=true)] private static extern bool GetExitCodeProcess(SafeProcessHandle h,out uint code);
 [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)] private static extern bool QueryFullProcessImageNameW(SafeProcessHandle h,uint flags,StringBuilder text,ref uint length);
 [DllImport("kernel32.dll",SetLastError=true)] private static extern bool K32GetProcessMemoryInfo(SafeProcessHandle h,ref Memory info,uint bytes);
 [DllImport("kernel32.dll")] public static extern bool QueryPerformanceCounter(out long tick);
 [DllImport("kernel32.dll")] public static extern bool QueryPerformanceFrequency(out long frequency);
 public static G2C5Snapshot Read(SafeProcessHandle h) {
  var x=new G2C5Snapshot();
  x.Calls++;x.Pid=GetProcessId(h);x.PidError=Marshal.GetLastWin32Error();x.PidOk=x.Pid!=0;
  ulong k,u;x.Calls++;x.TimesOk=GetProcessTimes(h,out x.Created,out x.Exited,out k,out u);x.TimesError=Marshal.GetLastWin32Error();
  x.Calls++;x.ExitOk=GetExitCodeProcess(h,out x.Exit);x.ExitError=Marshal.GetLastWin32Error();
  uint count=512;var text=new StringBuilder(512);x.Calls++;x.ImageOk=QueryFullProcessImageNameW(h,0,text,ref count);x.ImageError=Marshal.GetLastWin32Error();if(x.ImageOk)x.Image=text.ToString();
  var m=new Memory();m.Size=(uint)Marshal.SizeOf(typeof(Memory));x.Calls++;x.MemoryOk=K32GetProcessMemoryInfo(h,ref m,m.Size);x.MemoryError=Marshal.GetLastWin32Error();if(x.MemoryOk){x.PeakWorking=m.PeakWorking.ToUInt64();x.PeakCommit=m.PeakCommit.ToUInt64();}
  return x;
 }
}
'@
}
$ccPins=[Collections.Generic.List[IO.FileStream]]::new()
$ccInputs=[Collections.Generic.List[object]]::new()
$ccProcess=$null
$ccSafe=$null
$ccResult=[ordered]@{schema='g2-C5-outer-original-handle-observer/1';state='UNKNOWN';formalNativeRuns=0;automaticReruns=0;
 runtimeQualification='UNPROVED_EXISTING_TOOL_INFRASTRUCTURE';scope='fixed component only; original S handle, metadata, exit and lifecycle peaks';
 parentPid=$PID;source=$PSCommandPath;sourceSha256=$ScriptSha256;sourceWriteCalls=0;ownFinalReceiptClose='TO_BE_RETURNED_BY_MANAGED_SCOPE'}
function Read-CcExact([string]$path,[int]$bytes,[string]$digest){
 $f=[IO.FileStream]::new($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
 $ccPins.Add($f)
 if($f.Length -ne $bytes){throw 'EXACT_SOURCE_LENGTH'}
 $raw=[byte[]]::new($bytes);$at=0;$reads=0
 while($at -lt $bytes){$n=$f.Read($raw,$at,[Math]::Min(65536,$bytes-$at));$reads++;if($n -le 0){throw 'EXACT_SOURCE_SHORT_READ'};$at+=$n}
 $eof=$f.ReadByte();$reads++
 if($eof -ne -1){throw 'EXACT_SOURCE_EOF'}
 $sha=[Security.Cryptography.SHA256]::Create()
 try{$actual=([BitConverter]::ToString($sha.ComputeHash($raw))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
 if($actual -cne $digest){throw 'EXACT_SOURCE_SHA'}
 $ccInputs.Add([ordered]@{path=$path;bytes=$bytes;sha256=$actual;readCalls=$reads;readRequests=$bytes+1;pinHeld=$true})
}
[long]$ccFrequency=0;[long]$ccBegin=0;[long]$ccAfterWait=0;[long]$ccAfterObserve=0
$ccClockCalls=0
$ccMetadataCalls=0
$ccClockCalls++
if(-not [G2C5OriginalSnapshot]::QueryPerformanceFrequency([ref]$ccFrequency)){throw 'OUTER_FREQUENCY'}
$ccClockCalls++
if(-not [G2C5OriginalSnapshot]::QueryPerformanceCounter([ref]$ccBegin)){throw 'OUTER_BEGIN'}
try{
 $ccSelfBytes=[int]([IO.FileInfo]::new($PSCommandPath).Length)
 Read-CcExact $PSCommandPath $ccSelfBytes $ScriptSha256
 Read-CcExact $ccBinary $BinaryBytes $BinarySha256
 $ccManifestBytes=[int]([IO.FileInfo]::new($ManifestPath).Length)
 Read-CcExact $ManifestPath $ccManifestBytes $ManifestSha256
 $ccArguments='--component "'+$ManifestPath+'" '+$ManifestSha256
 $ccResult['command']=$ccArguments
 $ccProcess=Start-Process -FilePath $ccBinary -ArgumentList $ccArguments -Verb RunAs -WindowStyle Hidden -PassThru
 $ccSafe=$ccProcess.SafeHandle
 $ccResult['originalPidFromLauncher']=$ccProcess.Id
 $ccResult['before']= [G2C5OriginalSnapshot]::Read($ccSafe)
 $ccMetadataCalls+=$ccResult['before'].Calls
 $ccDone=$ccProcess.WaitForExit(20000)
 if(-not $ccDone){
  $ccResult['observation20s']='NOT_TERMINAL_YET'
  for($ccPoll=0;$ccPoll -lt 24 -and -not $ccDone;$ccPoll++){$ccDone=$ccProcess.WaitForExit(5000)}
 }
 $ccClockCalls++;$null=[G2C5OriginalSnapshot]::QueryPerformanceCounter([ref]$ccAfterWait)
 $ccResult['terminal']=$ccDone
 if($ccDone){
  $ccResult['after']=[G2C5OriginalSnapshot]::Read($ccSafe)
  $ccMetadataCalls+=$ccResult['after'].Calls
  $x=$ccResult['after'];$first=$ccResult['before']
  $ccResult['sameOriginalHandle']=($x.PidOk -and $x.TimesOk -and $first.PidOk -and $first.TimesOk -and $x.Pid -eq $first.Pid -and $x.Created -eq $first.Created)
  $ccResult['nativeExitConfirmed']=($x.ExitOk -and $x.Exit -ne 259 -and $x.Exited -gt 0)
  $ccResult['imageVerified']=(($first.ImageOk -and $first.Image -ieq $ccBinary) -or ($x.ImageOk -and $x.Image -ieq $ccBinary))
  if($ccResult['sameOriginalHandle'] -and $ccResult['nativeExitConfirmed'] -and $ccResult['imageVerified'] -and $x.Exit -eq 0 -and $x.MemoryOk){$ccResult['state']='PASS_ORIGINAL_S_TERMINAL_AND_LIFECYCLE_MEMORY'}
 }else{$ccResult['issue']='ORIGINAL_S_TERMINAL_UNKNOWN_NO_RESTART'}
}catch{$ccResult['issue']=$_.Exception.GetType().FullName+':'+$_.Exception.Message}
finally{
 $ccClockCalls++;$null=[G2C5OriginalSnapshot]::QueryPerformanceCounter([ref]$ccAfterObserve)
 $ccResult['clock']=[ordered]@{frequency=$ccFrequency.ToString();begin=$ccBegin.ToString();afterWait=$ccAfterWait.ToString();afterObserve=$ccAfterObserve.ToString();observedSeconds=($ccAfterObserve-$ccBegin)/[double]$ccFrequency;scope='source pins through S terminal metadata; runtime/Add-Type preparation precedes this epoch'}
 if($null -ne $ccProcess -and $ccResult.Contains('terminal') -and $ccResult['terminal']){
  $ccProcess.Dispose();$ccResult['managedProcessDisposeReturned']=$true;$ccResult['safeHandleIsClosed']=$ccSafe.IsClosed
  $ccResult['nativeCloseHandleResult']='NOT_EXPOSED_BY_PROCESS_DISPOSE'
 }
 foreach($ccPin in $ccPins){$ccPin.Dispose()}
 $ccResult['inputPinsDisposed']=$true;$ccResult['inputs']=$ccInputs.ToArray()
 $ccResult['nativePrimaryMetadataCalls']=$ccMetadataCalls
 $ccResult['nativeClockCalls']=$ccClockCalls
 $ccResult['managedAndInteropImplicitCosts']='SEPARATE_PENDING_COMPLETE_R1_R8_ACCOUNT'
 foreach($ccSide in @('before','after')){if($ccResult.Contains($ccSide)){$ccTyped=$ccResult[$ccSide];$ccNormalized=[ordered]@{};foreach($ccProperty in $ccTyped.PSObject.Properties){if($ccProperty.Name -in @('Created','Exited')){$ccNormalized[$ccProperty.Name]=$ccProperty.Value.ToString([Globalization.CultureInfo]::InvariantCulture)}else{$ccNormalized[$ccProperty.Name]=$ccProperty.Value}};$ccResult[$ccSide]=$ccNormalized}}
 $ccJson=$ccResult|ConvertTo-Json -Depth 10
 $ccRaw=[Text.UTF8Encoding]::new($false).GetBytes($ccJson)
 if($ccRaw.Length -gt 32768){throw 'OUTER_RECEIPT_CAPACITY'}
 $ccOut=[IO.File]::Open($ccOutput,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
 try{$ccOut.Write($ccRaw,0,$ccRaw.Length);$ccOut.Flush($true)}finally{$ccOut.Dispose()}
}
$ccResult|ConvertTo-Json -Depth 10
