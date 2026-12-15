#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ccBase='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$ccOutput=Join-Path $ccBase 'G2_AUTHORITY5_LOADER5_PROTECTED_PUBLICATION_ENTRY_ACTUAL_V1.json'
if(Test-Path -LiteralPath $ccOutput){throw 'ENTRY_ALREADY_USED'}
$ccInterpreter='C:\Program Files\Python314\python.exe'
$ccArguments=@'
-I -S -B -X utf8 -c "from _sha2 import sha256;p='D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_AUTHORITY5_LOADER5_PROTECTED_PUBLISH_V1.py.txt';f=open(p,'rb');b=f.read(4415);f.close();assert len(b)==4414 and sha256(b).hexdigest()=='2a4410c4bc28ec430b1ce4025f3502d37e6221affd5ebb53d649fcb4ff299f7a';exec(compile(b,p,'exec'),{'__name__':'__main__','__file__':p})"
'@
if(-not ('G2Authority5Loader5PublishOriginalV1' -as [type])){
 Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;
public static class G2Authority5Loader5PublishOriginalV1 {
 [DllImport("kernel32.dll",SetLastError=true)] private static extern uint GetProcessId(SafeProcessHandle h);
 [DllImport("kernel32.dll",SetLastError=true)] private static extern bool GetProcessTimes(SafeProcessHandle h,out ulong a,out ulong b,out ulong c,out ulong d);
 [DllImport("kernel32.dll",SetLastError=true)] private static extern bool GetExitCodeProcess(SafeProcessHandle h,out uint code);
 public static string[] Read(SafeProcessHandle h){
  ulong a,b,c,d;uint code;uint pid=GetProcessId(h);
  if(pid==0||!GetProcessTimes(h,out a,out b,out c,out d)||!GetExitCodeProcess(h,out code))throw new InvalidOperationException("ORIGINAL_IDENTITY_QUERY");
  return new string[]{pid.ToString(),a.ToString(),b.ToString(),code.ToString()};
 }
}
'@
}
$ccProcess=$null
$ccResult=[ordered]@{schema='g2-Authority5-Loader5-protected-publication-original-process-entry/1';state='UNKNOWN';startAttempts=0;actual_ROOT_runs=0;formal_Native_runs=0;credentialReads=0;automaticRetries=0;stdio='NOT_REDIRECTED_FOR_PREPARATION; protected-copy receipt is separate'}
try{
 $ccResult.startAttempts=1
 $ccProcess=Start-Process -FilePath $ccInterpreter -ArgumentList $ccArguments -Verb RunAs -WindowStyle Hidden -PassThru
 $ccSafe=$ccProcess.SafeHandle
 $ccResult['before']=[G2Authority5Loader5PublishOriginalV1]::Read($ccSafe)
 $ccDone=$ccProcess.WaitForExit(30000)
 if(-not $ccDone){
  $ccResult['initialObservationTimeout']=$true
  $ccResult['originalHandleRetainedDuringWait']=$true
  Write-Host 'PUBLICATION_CLIENT_LIVE_ORIGINAL_HANDLE_RETAINED'
  while(-not $ccDone){$ccDone=$ccProcess.WaitForExit(1000)}
 }
 $ccResult['terminal']=$ccDone
 if($ccDone){
  $ccResult['after']=[G2Authority5Loader5PublishOriginalV1]::Read($ccSafe)
  if($ccResult.before[0] -cne $ccResult.after[0] -or $ccResult.before[1] -cne $ccResult.after[1] -or $ccResult.after[2] -ceq '0'){throw 'ORIGINAL_TERMINAL_MISMATCH'}
  $ccResult['sameOriginalHandle']=$true
  if($ccResult.after[3] -ceq '0'){$ccResult.state='TERMINAL_ZERO_PENDING_COPY_READBACK'}else{$ccResult['issue']='PREPARER_NONZERO'}
 }else{$ccResult['issue']='PREPARER_TERMINAL_UNKNOWN_NO_RETRY'}
}catch{$ccResult['issue']=$_.Exception.GetType().FullName+':'+$_.Exception.Message}
finally{
 if($null -ne $ccProcess -and $ccResult.Contains('terminal') -and $ccResult['terminal']){$ccProcess.Dispose();$ccResult['managedDisposeReturned']=$true;$ccResult['nativeCloseResult']='NOT_EXPOSED_BY_PROCESS_DISPOSE'}
 $ccRaw=[Text.UTF8Encoding]::new($false).GetBytes(($ccResult|ConvertTo-Json -Depth 6))
 if($ccRaw.Length -gt 16384){throw 'ENTRY_RECEIPT_BOUND'}
 $ccStream=[IO.File]::Open($ccOutput,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
 try{$ccStream.Write($ccRaw,0,$ccRaw.Length);$ccStream.Flush($true)}finally{$ccStream.Dispose()}
}
$ccResult|ConvertTo-Json -Depth 6
