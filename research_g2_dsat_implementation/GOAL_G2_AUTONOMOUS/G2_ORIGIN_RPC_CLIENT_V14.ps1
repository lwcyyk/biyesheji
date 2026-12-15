#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Output='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_ORIGIN_RPC_CLIENT_ACTUAL_V14.json'
if(Test-Path -LiteralPath $g2Output){throw 'ONE_METADATA_ENTRY_ALREADY_USED'}
$g2Result=[ordered]@{schema='g2-root-birth-component-local-PSRP/1';state='UNKNOWN';targetPid=14132;targetCreated='134401493420937842';Root_starts='READ_AUTHORITY_RESULT';S_starts='READ_ROOT_RECEIPT';P_starts=0;Job_creates='READ_AUTHORITY_RESULT';credentialReads=0;automaticRetries=0;transientRunspaceAllowed=$true;userInteractiveRunspaceDebugOrStopRequested=$false;full_G4=$false;full_R1_R8=$false}
$g2Runspace=$null
$g2Command=$null
$g2Target=$null
try {
 $g2Identity=[Security.Principal.WindowsIdentity]::GetCurrent()
 try {
  $g2Principal=[Security.Principal.WindowsPrincipal]::new($g2Identity)
  if(-not $g2Principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'ELEVATED_METADATA_CLIENT_REQUIRED'}
  $g2Result['client']=[ordered]@{pid=$PID;account=$g2Identity.Name;administrator=$true;edition=$PSVersionTable.PSEdition;version=$PSVersionTable.PSVersion.ToString()}
 } finally {$g2Identity.Dispose()}
 $g2Target=[Diagnostics.Process]::GetProcessById(14132)
 $g2Original=$g2Target.SafeHandle
 $g2Born=$g2Target.StartTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture)
 if($g2Born -cne $g2Result.targetCreated -or $g2Target.HasExited){throw 'EXISTING_AUTHORITY_ORIGINAL_MISMATCH'}
 $g2Hosts=@(Get-PSHostProcessInfo -Name powershell | Where-Object {$_.ProcessId -eq 14132})
 if($g2Hosts.Count -ne 1){throw 'ONE_EXISTING_HOST_REQUIRED'}
 $g2Result['hostInfo']=[ordered]@{pid=$g2Hosts[0].ProcessId;processName=$g2Hosts[0].ProcessName;appDomain=$g2Hosts[0].AppDomainName}
 $g2Connection=[System.Management.Automation.Runspaces.NamedPipeConnectionInfo]::new(14132)
 $g2Connection.OpenTimeout=10000
 $g2Connection.OperationTimeout=150000
 $g2Runspace=[System.Management.Automation.Runspaces.RunspaceFactory]::CreateRunspace($g2Connection)
 $g2Runspace.Open()
 $g2Result['temporaryIndependentRunspaceOpened']=$true
 $g2Command=[System.Management.Automation.PowerShell]::Create()
 $g2Command.Runspace=$g2Runspace
 $g2Remote=@'
$g2AuthoritativeEpoch=[Diagnostics.Stopwatch]::GetTimestamp()
$g2LoaderPath='D:\G2-CC02-FormalHostCode-V1\g2_origin_component_loader_v14.ps1'
$g2LoaderFile=[IO.FileStream]::new($g2LoaderPath,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
try {
 $g2LoaderBytes=[byte[]]::new(3101)
 if($g2LoaderFile.Length -ne 3101 -or $g2LoaderFile.Read($g2LoaderBytes,0,3101) -ne 3101){throw 'FROZEN_LOADER_LENGTH'}
 $g2Hash=[Security.Cryptography.SHA256]::Create()
 try {$g2Actual=([BitConverter]::ToString($g2Hash.ComputeHash($g2LoaderBytes))).Replace('-','').ToLowerInvariant()}finally{$g2Hash.Dispose()}
 if($g2Actual -cne '4bd8b7e4d2a464bd8bc921b17010c5caa45525ad3ada3bf53ada960f7480f4f9'){throw 'FROZEN_4bd8b7e4d2a464bd8bc921b17010c5caa45525ad3ada3bf53ada960f7480f4f9'}
 & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2LoaderBytes))) -ExpectedPlanSha 'bda24f2a5e1804fef01f894c65e507678b25e9b49300faa0f676d40f98e80cce' -AuthoritativeEpochQpc $g2AuthoritativeEpoch
} finally {$g2LoaderFile.Dispose()}
'@
 $null=$g2Command.AddScript($g2Remote)
 $g2Rows=@($g2Command.Invoke())
 if($g2Command.HadErrors -or $g2Rows.Count -ne 1){throw 'ONE_READONLY_REPLY_REQUIRED'}
 $g2ReplyText=[string]$g2Rows[0]
 if([Text.Encoding]::UTF8.GetByteCount($g2ReplyText) -gt 16384){throw 'READONLY_REPLY_BYTE_CAP'}
 $g2Reply=$g2ReplyText|ConvertFrom-Json
 $g2ReplyPath='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_ORIGIN_AUTHORITY_SUFFIX_ACTUAL_V14.json'
 $g2RawReply=[Text.UTF8Encoding]::new($false).GetBytes($g2ReplyText)
 $g2RawFile=[IO.File]::Open($g2ReplyPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
 try {$g2RawFile.Write($g2RawReply,0,$g2RawReply.Length);$g2RawFile.Flush($true)}finally{$g2RawFile.Dispose()}
 $g2Result['nativeResultPath']=$g2ReplyPath
 if($g2Reply.schema -cne 'g2-authority-prefix-final-suffix/1' -or $g2Reply.state -cne 'COMPLETE_PREFIX_AND_SUFFIX' -or -not $g2Reply.prefix_arrays_unchanged){throw 'AUTHORITY_PREFIX_SUFFIX_INCOMPLETE'}
 $g2Full=$g2Reply.final_fields
 if($g2Full.HostPid -ne 14132 -or $g2Full.HostCreated -cne $g2Result.targetCreated){throw 'ACTUAL_BIRTH_AUTHORITY_MISMATCH'}
 if($g2Full.State -cne 'PASS_ROOT_ORIGIN_PRELOAD_COMPONENT' -or -not $g2Full.OriginalTerminal -or $g2Full.Exit -ne 0 -or $g2Full.YActive -ne 0 -or $g2Full.YTotal -ne 2 -or -not $g2Full.OriginalsReleased -or -not $g2Full.ReceiptCloseReturned -or -not $g2Full.ReceiptReadback -or $g2Full.KnownHandles -ne 0 -or $g2Reply.descriptor_retained){throw 'BIRTH_COMPONENT_OR_FINALIZATION_INCOMPLETE'}
 if($g2Target.HasExited -or $g2Target.StartTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture) -cne $g2Born){throw 'ORIGINAL_AUTHORITY_NO_LONGER_LIVE'}
 $g2Result['summary']=[ordered]@{hostPid=$g2Full.HostPid;RootPid=$g2Full.RootPid;RootCreated=$g2Full.RootCreated;RootExit=$g2Full.Exit;YTotal=$g2Full.YTotal;YActive=$g2Full.YActive;OriginalsReleased=$g2Full.OriginalsReleased}
 $g2Result['state']='PASS_ORIGIN_COMPONENT_RPC_AND_CORE_FINALIZATION'
} catch {
 $g2Result['issue']=[ordered]@{type=$_.Exception.GetType().FullName;message=$_.Exception.Message}
} finally {
 if($null -ne $g2Command){$g2Command.Dispose();$g2Result['commandDisposeReturned']=$true}
 if($null -ne $g2Runspace){
  try {$g2Runspace.Close();$g2Result['temporaryRunspaceCloseReturned']=$true} catch {$g2Result['closeIssue']=$_.Exception.Message;$g2Result.state='UNKNOWN'}
  $g2Runspace.Dispose();$g2Result['temporaryRunspaceDisposeReturned']=$true
 }
 if($null -ne $g2Target){$g2Target.Dispose();$g2Result['originalQueryWrapperDisposeReturned']=$true}
 $g2Result['nativePerHandleCloseResults']='NOT_EXPOSED_BY_MANAGED_PSRP'
 $g2Bytes=[Text.UTF8Encoding]::new($false).GetBytes(($g2Result|ConvertTo-Json -Depth 8))
 if($g2Bytes.Length -gt 65536){throw 'METADATA_RECORD_CAP'}
 $g2Stream=[IO.File]::Open($g2Output,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
 try {$g2Stream.Write($g2Bytes,0,$g2Bytes.Length);$g2Stream.Flush($true)} finally {$g2Stream.Dispose()}
}
if($g2Result.state -cne 'PASS_ORIGIN_COMPONENT_RPC_AND_CORE_FINALIZATION'){exit 2}
