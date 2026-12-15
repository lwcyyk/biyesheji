#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Record=Join-Path $g2Base 'G2_ORIGIN_RPC_ENTRY_ACTUAL_V13.json'
if(Test-Path -LiteralPath $g2Record){throw 'ONE_READONLY_CLIENT_ALREADY_USED'}
$g2Source=Join-Path $g2Base 'G2_ORIGIN_RPC_CLIENT_V13.ps1'
$g2Quoted=$g2Source.Replace("'","''")
$g2Loader=@"
`$ErrorActionPreference='Stop';`$g2Stage='SOURCE_READ';`$g2Path='$g2Quoted';`$g2F=[IO.FileStream]::new(`$g2Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read);try {`$g2B=[byte[]]::new(6392);if(`$g2F.Length -ne 6392 -or `$g2F.Read(`$g2B,0,6392) -ne 6392){throw 'READONLY_SOURCE_LENGTH'};`$g2Stage='SOURCE_HASH';`$g2H=[Security.Cryptography.SHA256]::Create();try{`$g2Digest=([BitConverter]::ToString(`$g2H.ComputeHash(`$g2B))).Replace('-','').ToLowerInvariant()}finally{`$g2H.Dispose()};if(`$g2Digest -cne '332430a9defa480b967505b3d000b36876e3a89027ea7547191b72a4ffa4e9e6'){throw 'READONLY_SOURCE_SHA'};`$g2Stage='SOURCE_BODY';& ([ScriptBlock]::Create([Text.UTF8Encoding]::new(`$false,`$true).GetString(`$g2B).TrimStart([char]0xfeff)))}catch{`$g2Fail=[ordered]@{schema='g2-runtime-census-loader-fault/3';state='UNKNOWN';stage=`$g2Stage;issue=`$_.Exception.GetType().FullName;message=if(`$_.Exception.Message.Length -le 512){`$_.Exception.Message}else{'MESSAGE_WIDTH_UNKNOWN'};Root_starts='READ_AUTHORITY_RECORD_OR_UNKNOWN0_TO1';formal_Native_starts=0;credentials_read=0};`$g2FaultBytes=[Text.UTF8Encoding]::new(`$false).GetBytes((`$g2Fail|ConvertTo-Json -Compress));`$g2FaultPath=[IO.Path]::Combine([IO.Path]::GetDirectoryName(`$g2Path),'G2_ORIGIN_RPC_LOADER_FAILURE_V13.json');`$g2FaultFile=[IO.File]::Open(`$g2FaultPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read);try{`$g2FaultFile.Write(`$g2FaultBytes,0,`$g2FaultBytes.Length);`$g2FaultFile.Flush(`$true)}finally{`$g2FaultFile.Dispose()};exit 2}finally{`$g2F.Dispose()}
"@
$g2Encoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($g2Loader))
if(-not ('G2OriginRpcOriginalV13' -as [type])){
 Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;
public static class G2OriginRpcOriginalV13 {
 [DllImport("kernel32.dll",SetLastError=true)] private static extern uint GetProcessId(SafeProcessHandle h);
 [DllImport("kernel32.dll",SetLastError=true)] private static extern bool GetProcessTimes(SafeProcessHandle h,out ulong a,out ulong b,out ulong c,out ulong d);
 [DllImport("kernel32.dll",SetLastError=true)] private static extern bool GetExitCodeProcess(SafeProcessHandle h,out uint code);
 public static string[] Read(SafeProcessHandle h){ulong a,b,c,d;uint code;uint pid=GetProcessId(h);if(pid==0||!GetProcessTimes(h,out a,out b,out c,out d)||!GetExitCodeProcess(h,out code))throw new InvalidOperationException("ORIGINAL_METADATA_CLIENT_QUERY");return new string[]{pid.ToString(),a.ToString(),b.ToString(),code.ToString()};}
}
'@
}
$g2Result=[ordered]@{schema='g2-authority-local-PSRP-runtime-census-original-client/3';state='UNKNOWN';clientStartAttempts=0;Root_starts='READ_AUTHORITY_RECORD';S_starts='READ_ROOT_RECORD';P_starts=0;Job_creates='READ_AUTHORITY_RECORD';credentialReads=0;automaticRetries=0;ordinaryMetadataStop='Get-PSHostProcessInfo returned access denied; no RPC or Root/S start';sourceBytes=6392;sourceSHA256='332430a9defa480b967505b3d000b36876e3a89027ea7547191b72a4ffa4e9e6'}
$g2Process=$null
try {
 $g2Result.clientStartAttempts=1
 $g2Process=Start-Process -FilePath 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -ArgumentList ('-NoProfile -NonInteractive -EncodedCommand '+$g2Encoded) -Verb RunAs -WindowStyle Hidden -PassThru
 $g2Handle=$g2Process.SafeHandle
 $g2Result['before']=[G2OriginRpcOriginalV13]::Read($g2Handle)
 $g2Done=$g2Process.WaitForExit(30000)
 if(-not $g2Done){
  $g2Result['initialObservationTimeout']=$true
  $g2Result['originalHandleRetainedDuringWait']=$true
  Write-Host 'METADATA_CLIENT_LIVE_ORIGINAL_HANDLE_RETAINED'
  while(-not $g2Done){$g2Done=$g2Process.WaitForExit(1000)}
 }
 $g2Result['terminal']=$g2Done
 if($g2Done){
  $g2Result['after']=[G2OriginRpcOriginalV13]::Read($g2Handle)
  if($g2Result.before[0] -cne $g2Result.after[0] -or $g2Result.before[1] -cne $g2Result.after[1] -or $g2Result.after[2] -ceq '0'){throw 'ORIGINAL_CLIENT_TERMINAL_MISMATCH'}
  $g2Result['sameOriginalHandle']=$true
  if($g2Result.after[3] -ceq '0'){$g2Result.state='TERMINAL_ZERO_PENDING_RPC_RECORD'}else{$g2Result.state='TERMINAL_NONZERO_PENDING_RPC_RECORD'}
 } else {$g2Result['issue']='CLIENT_TERMINAL_UNKNOWN_NO_RETRY'}
} catch {$g2Result['issue']=$_.Exception.GetType().FullName+':'+$_.Exception.Message}
finally {
 if($null -ne $g2Process -and $g2Result.Contains('terminal') -and $g2Result.terminal){$g2Process.Dispose();$g2Result['managedDisposeReturned']=$true}
 $g2Bytes=[Text.UTF8Encoding]::new($false).GetBytes(($g2Result|ConvertTo-Json -Depth 5))
 if($g2Bytes.Length -gt 16384){throw 'CLIENT_RECORD_CAP'}
 $g2Stream=[IO.File]::Open($g2Record,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
 try {$g2Stream.Write($g2Bytes,0,$g2Bytes.Length);$g2Stream.Flush($true)}finally{$g2Stream.Dispose()}
}
$g2Result|ConvertTo-Json -Depth 5
