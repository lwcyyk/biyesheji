#requires -Version 5.1
# Tool-owned TLS and64-byte LocalAlloc component; no Run authorization or Root.
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Out=Join-Path $g2Base 'G2_FORMAL_AUTHORITY_COUNTER_REPAIR_ACTUAL_V1.json'
if(Test-Path -LiteralPath $g2Out){throw 'AUXILIARY_ALREADY_RECORDED'}
$g2Record=Get-Content -LiteralPath (Join-Path $g2Base 'G2_FORMAL_AUTHORITY_COUNTER_REPAIR_SOURCE_ACTUAL_V1.json') -Encoding UTF8 -Raw|ConvertFrom-Json
$g2Bytes=[IO.File]::ReadAllBytes([string]$g2Record.binary.path);$g2Sha=[Security.Cryptography.SHA256]::Create()
try{$g2Digest=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()}finally{$g2Sha.Dispose()}
if($g2Digest -cne $g2Record.binary.sha256 -or $g2Bytes.Length -ne $g2Record.binary.bytes){throw 'EXACT_REPAIR_DLL'}
$g2Assembly=[Reflection.Assembly]::Load($g2Bytes);$g2Type=$g2Assembly.GetType('G2FormalNativeAuthorityV3',$true)
$g2Private=[Reflection.BindingFlags]'NonPublic,Static'
$g2Checks=New-Object 'System.Collections.Generic.List[object]'
function Assert-G2([string]$Name,[bool]$Value){$g2Checks.Add([ordered]@{name=$Name;state=if($Value){'PASS'}else{'FAIL'}});if(-not $Value){throw $Name}}
$g2Admission=[Activator]::CreateInstance($g2Type.GetNestedType('Admission'));$g2Args=[object[]]::new(1);$g2Args[0]=$g2Admission;$g2Issue=$null
try{$null=$g2Type.GetMethod('Run').Invoke($null,$g2Args)}catch{$g2Issue=$_.Exception.GetBaseException().Message}
Assert-G2 'Unapproved_Run_rejected_before_once_or_native' ($g2Issue -ceq 'FORMAL_QUALIFICATION_OR_AUTHORITY_PENDING' -and -not [bool]$g2Type.GetMethod('ReadAttempted').Invoke($null,@()) -and [int]$g2Type.GetMethod('ReadExplicitCallCount').Invoke($null,@()) -eq 0)
$g2Type.GetField('Epoch',$g2Private).SetValue($null,[long][Diagnostics.Stopwatch]::GetTimestamp())
$g2Type.GetField('Tail',$g2Private).SetValue($null,$false)
$g2Clear=$g2Type.GetMethod('ClearLastErrorRecorded',$g2Private)
$null=$g2Clear.Invoke($null,@());$null=$g2Clear.Invoke($null,@())
$g2Calls=$g2Type.GetField('Calls',$g2Private).GetValue($null)
Assert-G2 'Both_TLS_calls_recorded_once' ($g2Calls.Count -eq 2 -and $g2Calls[0].Api -ceq 'SetLastError_clear_quota_status' -and $g2Calls[1].Api -ceq 'SetLastError_clear_quota_status' -and $g2Calls[0].Returned -eq 0 -and $g2Calls[1].Returned -eq 0)
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class G2AuthorityAuxOwnedMemory {
 [DllImport("kernel32.dll",SetLastError=true)]public static extern IntPtr LocalAlloc(uint flags,UIntPtr bytes);
 [DllImport("kernel32.dll",SetLastError=true)]public static extern IntPtr LocalFree(IntPtr memory);
}
'@
$g2Type.GetField('Tail',$g2Private).SetValue($null,$true)
$g2Descriptor=$g2Type.GetField('Descriptor',$g2Private);$g2Release=$g2Type.GetMethod('ReleaseDescriptorRecorded',$g2Private)
$g2Own=[IntPtr]::Zero;$g2Allocations=0;$g2IndependentFrees=0;$g2RejectedPointerRetained=$false;$g2SyntheticRows=0
try {
 $g2Own=[G2AuthorityAuxOwnedMemory]::LocalAlloc(0x40,[UIntPtr]64);$g2Allocations++
 Assert-G2 'First_owned_LocalAlloc64_returned' ($g2Own -ne [IntPtr]::Zero)
 $g2Descriptor.SetValue($null,$g2Own);$null=$g2Release.Invoke($null,@())
 if($g2Descriptor.GetValue($null) -eq [IntPtr]::Zero){$g2Own=[IntPtr]::Zero}
 Assert-G2 'Successful_release_cleared_pointer_after_recorded_zero' ($g2Descriptor.GetValue($null) -eq [IntPtr]::Zero -and $g2Calls.Count -eq 3 -and $g2Calls[2].Api -ceq 'LocalFree_descriptor' -and $g2Calls[2].Returned -eq 0)
 $g2Own=[IntPtr]::Zero
 $g2Own=[G2AuthorityAuxOwnedMemory]::LocalAlloc(0x40,[UIntPtr]64);$g2Allocations++
 Assert-G2 'Second_owned_LocalAlloc64_returned' ($g2Own -ne [IntPtr]::Zero)
 $g2Descriptor.SetValue($null,$g2Own)
 $g2CallType=$g2Type.GetNestedType('Call')
 for($i=0;$i -lt 255;$i++){$c=[Activator]::CreateInstance($g2CallType);$c.Api='SYNTHETIC_TAIL_RESERVATION';$c.Tail=$true;$null=$g2Calls.Add($c);$g2SyntheticRows++}
 $g2Before=$g2Calls.Count;$g2Issue=$null
 try{$null=$g2Release.Invoke($null,@())}catch{$g2Issue=$_.Exception.GetBaseException().Message}
 $g2RejectedPointerRetained=($g2Descriptor.GetValue($null) -eq $g2Own)
 Assert-G2 'Tail_quota_rejected_before_free_and_retained_same_pointer' ($g2Issue -ceq 'AUTHORITY_PHASE_CALL_VECTOR' -and $g2Calls.Count -eq $g2Before -and $g2RejectedPointerRetained)
} finally {
 if($g2Own -ne [IntPtr]::Zero -and $g2Descriptor.GetValue($null) -eq [IntPtr]::Zero){$g2Own=[IntPtr]::Zero}
 if($g2Own -ne [IntPtr]::Zero){if($g2Descriptor.GetValue($null) -ne $g2Own){throw 'AUXILIARY_POINTER_IDENTITY_UNKNOWN'};$g2Freed=[G2AuthorityAuxOwnedMemory]::LocalFree($g2Own);$g2IndependentFrees++;if($g2Freed -ne [IntPtr]::Zero){throw 'AUXILIARY_POINTER_CLEANUP_UNKNOWN'};$g2Own=[IntPtr]::Zero;$g2Descriptor.SetValue($null,[IntPtr]::Zero)}
}
$g2Source=[IO.File]::ReadAllText([string]$g2Record.source.path,[Text.UTF8Encoding]::new($false,$true))
Assert-G2 'Both_release_flags_include_descriptor_custody' ([regex]::Matches($g2Source,'r\.OriginalsReleased=r\.KnownHandles==0&&Descriptor==IntPtr\.Zero;').Count -eq 2)
Assert-G2 'Auxiliary_objects_all_released' ($g2Own -eq [IntPtr]::Zero -and $g2Descriptor.GetValue($null) -eq [IntPtr]::Zero -and $g2Allocations -eq 2 -and $g2IndependentFrees -eq 1)
Assert-G2 'Once_flag_unconsumed_and_no_Root_PI' (-not [bool]$g2Type.GetMethod('ReadAttempted').Invoke($null,@()) -and $g2Type.GetProperty('LastResult').GetValue($null) -eq $null)
$g2LoaderText=[IO.File]::ReadAllText([string]$g2Record.loader.path,[Text.UTF8Encoding]::new($false,$true));$g2Tokens=$null;$g2Errors=$null
$null=[Management.Automation.Language.Parser]::ParseInput($g2LoaderText,[string]$g2Record.loader.path,[ref]$g2Tokens,[ref]$g2Errors)
Assert-G2 'Loader_V3_syntax' ($g2Errors.Count -eq 0)
$g2Result=[ordered]@{schema='g2-existing-authority-accounting-owned-memory-component/1';state='PASS_AUXILIARY_ONLY';checks=$g2Checks;source_sha256=$g2Record.source.sha256;binary_sha256=$g2Record.binary.sha256;loader_sha256=$g2Record.loader.sha256;auxiliary_class_effect_calls=3;auxiliary_TLS_calls=2;auxiliary_LocalFree_calls=1;owned_LocalAlloc_calls=$g2Allocations;independent_cleanup_LocalFree_calls=$g2IndependentFrees;synthetic_counter_rows=$g2SyntheticRows;counter_rows_not_actual_calls=$true;rejected_pointer_retained=$g2RejectedPointerRetained;final_owned_pointer_zero=$true;negative_unapproved_Run_calls=1;approved_Run_calls=0;Root_starts=0;Jobs_created=0;formal_Native_starts=0;formal_quota_consumed=0;protected_writes=0;full_R1_R8=$false;G2_GOAL_COMPLETED=$false}
$g2Output=[Text.UTF8Encoding]::new($false).GetBytes(($g2Result|ConvertTo-Json -Depth 8));$g2File=[IO.FileStream]::new($g2Out,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$g2File.Write($g2Output,0,$g2Output.Length);$g2File.Flush($true)}finally{$g2File.Dispose()}
$g2Result|ConvertTo-Json -Depth 8
