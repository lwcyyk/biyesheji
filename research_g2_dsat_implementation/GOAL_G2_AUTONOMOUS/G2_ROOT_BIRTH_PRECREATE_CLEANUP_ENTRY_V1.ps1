#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Record=Join-Path $g2Base 'G2_ROOT_BIRTH_PRECREATE_CLEANUP_ENTRY_ACTUAL_V1.json'
if(Test-Path -LiteralPath $g2Record){throw 'ONE_READONLY_CLIENT_ALREADY_USED'}
$g2Source=Join-Path $g2Base 'G2_ROOT_BIRTH_PRECREATE_CLEANUP_CLIENT_V1.ps1'
$g2Quoted=$g2Source.Replace("'","''")
$g2Loader=@"
`$g2Path='$g2Quoted';`$g2F=[IO.FileStream]::new(`$g2Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read);try {`$g2B=[byte[]]::new(6487);if(`$g2F.Length -ne 6487 -or `$g2F.Read(`$g2B,0,6487) -ne 6487){throw 'READONLY_SOURCE_LENGTH'};`$g2H=[Security.Cryptography.SHA256]::Create();try{`$g2Digest=([BitConverter]::ToString(`$g2H.ComputeHash(`$g2B))).Replace('-','').ToLowerInvariant()}finally{`$g2H.Dispose()};if(`$g2Digest -cne 'ab98ab67e9d310d1f71ee88d2fd8a2fab23a46530f33beef228eda75060e095e'){throw 'READONLY_SOURCE_SHA'};& ([ScriptBlock]::Create([Text.UTF8Encoding]::new(`$false,`$true).GetString(`$g2B)))}finally{`$g2F.Dispose()}
"@
$g2Encoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($g2Loader))
if(-not ('G2BirthPrecreateCleanupOriginalV1' -as [type])){
 Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;
public static class G2BirthPrecreateCleanupOriginalV1 {
 [DllImport("kernel32.dll",SetLastError=true)] private static extern uint GetProcessId(SafeProcessHandle h);
 [DllImport("kernel32.dll",SetLastError=true)] private static extern bool GetProcessTimes(SafeProcessHandle h,out ulong a,out ulong b,out ulong c,out ulong d);
 [DllImport("kernel32.dll",SetLastError=true)] private static extern bool GetExitCodeProcess(SafeProcessHandle h,out uint code);
 public static string[] Read(SafeProcessHandle h){ulong a,b,c,d;uint code;uint pid=GetProcessId(h);if(pid==0||!GetProcessTimes(h,out a,out b,out c,out d)||!GetExitCodeProcess(h,out code))throw new InvalidOperationException("ORIGINAL_METADATA_CLIENT_QUERY");return new string[]{pid.ToString(),a.ToString(),b.ToString(),code.ToString()};}
}
'@
}
$g2Result=[ordered]@{schema='g2-authority-local-PSRP-readonly-original-client/1';state='UNKNOWN';clientStartAttempts=0;Root_starts=0;S_starts=0;P_starts=0;Job_creates=0;credentialReads=0;automaticRetries=0;ordinaryMetadataStop='Get-PSHostProcessInfo returned access denied; no RPC or Root/S start';sourceBytes=6487;sourceSHA256='ab98ab67e9d310d1f71ee88d2fd8a2fab23a46530f33beef228eda75060e095e'}
$g2Process=$null
try {
 $g2Result.clientStartAttempts=1
 $g2Process=Start-Process -FilePath 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -ArgumentList ('-NoProfile -NonInteractive -EncodedCommand '+$g2Encoded) -Verb RunAs -WindowStyle Hidden -PassThru
 $g2Handle=$g2Process.SafeHandle
 $g2Result['before']=[G2BirthPrecreateCleanupOriginalV1]::Read($g2Handle)
 $g2Done=$g2Process.WaitForExit(30000)
 $g2Result['terminal']=$g2Done
 if($g2Done){
  $g2Result['after']=[G2BirthPrecreateCleanupOriginalV1]::Read($g2Handle)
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
