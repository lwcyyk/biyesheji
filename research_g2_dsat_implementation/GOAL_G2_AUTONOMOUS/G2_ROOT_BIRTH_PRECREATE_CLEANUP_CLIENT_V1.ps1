#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Output='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_ROOT_BIRTH_PRECREATE_CLEANUP_ACTUAL_V1.json'
if(Test-Path -LiteralPath $g2Output){throw 'ONE_METADATA_ENTRY_ALREADY_USED'}
$g2Result=[ordered]@{schema='g2-existing-authority-local-PSRP-metadata/1';state='UNKNOWN';targetPid=14132;targetCreated='134401493420937842';Root_starts=0;S_starts=0;P_starts=0;Job_creates=0;credentialReads=0;automaticRetries=0;transientRunspaceAllowed=$true;userInteractiveRunspaceDebugOrStopRequested=$false;full_G4=$false;full_R1_R8=$false}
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
 $g2Connection.OperationTimeout=10000
 $g2Runspace=[System.Management.Automation.Runspaces.RunspaceFactory]::CreateRunspace($g2Connection)
 $g2Runspace.Open()
 $g2Result['temporaryIndependentRunspaceOpened']=$true
 $g2Command=[System.Management.Automation.PowerShell]::Create()
 $g2Command.Runspace=$g2Runspace
 $g2Remote=@'
$g2Flags=[Reflection.BindingFlags]'NonPublic,Static'
$g2Types=@([AppDomain]::CurrentDomain.GetAssemblies()|ForEach-Object {$_.GetType('G2RootBirthAuthorityV1',$false)}|Where-Object {$null -ne $_})
if($g2Types.Count -ne 1){throw 'ONE_STOPPED_G2_AUTHORITY_TYPE_REQUIRED'}
$g2Type=$g2Types[0];$g2Last=$g2Type.GetMethod('ReadLastResult').Invoke($null,@())
if($g2Last.CreateIssued -or $g2Last.RootPid -ne 0 -or $g2Last.EntrySourceSha -cne 'b5f7d895e8fe3d10ce2571c6e19f094699a2b5edcd06cb518cd44d280d71ac51'){throw 'PRECREATE_ONLY_CLEANUP_SCOPE'}
$g2Y=$g2Type.GetField('Y',$g2Flags).GetValue($null)
if($g2Y -ne [IntPtr]::Zero){throw 'NO_JOB_MAY_EXIST'}
$g2DirectoryField=$g2Type.GetField('Directory',$g2Flags)
$g2Directory=$g2DirectoryField.GetValue($null)
$g2Slots=$g2Type.GetField('Handles',$g2Flags).GetValue($null)
$g2Live=@($g2Slots|Where-Object {-not $_.Closed})
if($g2Live.Count -ne 1 -or $g2Live[0].Kind -cne 'control_directory_pin' -or $g2Live[0].Value -ne $g2Directory -or $g2Live[0].Issued){throw 'ONE_KNOWN_UNISSUED_DIRECTORY_CLOSE_REQUIRED'}
$g2Failure=$g2Type.GetField('OriginalFailure',$g2Flags).GetValue($null)
$g2FailureCode=$g2Failure.Message
if($g2FailureCode.Length -gt 256){throw 'BOUNDED_FAILURE_LABEL_REQUIRED'}
$g2Live[0].Issued=$true
$g2CloseArgs=[object[]]::new(1);$g2CloseArgs[0]=$g2Directory
$g2CloseReturned=[bool]$g2Type.GetMethod('CloseHandle',$g2Flags).Invoke($null,$g2CloseArgs)
if(-not $g2CloseReturned){throw 'DIRECTORY_CLOSE_UNKNOWN_NO_RETRY'}
$g2Live[0].Closed=$true;$g2DirectoryField.SetValue($null,[IntPtr]::Zero)
$g2Last.KnownHandles=0;$g2Last.OriginalsReleased=$true;$g2Last.Retained=$false
$g2Self=[Diagnostics.Process]::GetCurrentProcess();$g2Id=[Security.Principal.WindowsIdentity]::GetCurrent()
try{[ordered]@{pid=$PID;created=$g2Self.StartTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture);image=$g2Self.MainModule.FileName;administrator=([Security.Principal.WindowsPrincipal]::new($g2Id)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator);failureCode=$g2FailureCode;closedOwnedDirectoryHandle=$g2Directory.ToInt64().ToString([Globalization.CultureInfo]::InvariantCulture);nativeCloseReturned=$g2CloseReturned;remainingKnownHandles=0;CreateIssued=$false;Root_starts=0;Job_creates=0;oldOneUseFlagReset=$false} |ConvertTo-Json -Compress}finally{$g2Self.Dispose();$g2Id.Dispose()}
'@
 $null=$g2Command.AddScript($g2Remote)
 $g2Rows=@($g2Command.Invoke())
 if($g2Command.HadErrors -or $g2Rows.Count -ne 1){throw 'ONE_READONLY_REPLY_REQUIRED'}
 $g2ReplyText=[string]$g2Rows[0]
 if([Text.Encoding]::UTF8.GetByteCount($g2ReplyText) -gt 8192){throw 'READONLY_REPLY_BYTE_CAP'}
 $g2Reply=$g2ReplyText|ConvertFrom-Json
 if($g2Reply.pid -ne 14132 -or $g2Reply.created -cne $g2Result.targetCreated -or -not $g2Reply.administrator -or $g2Reply.image -ine 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'){throw 'RPC_ACTUAL_AUTHORITY_IDENTITY_MISMATCH'}
 if($g2Target.HasExited -or $g2Target.StartTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture) -cne $g2Born){throw 'ORIGINAL_AUTHORITY_NO_LONGER_LIVE'}
 $g2Result['reply']=$g2Reply
 $g2Result['state']='PASS_METADATA_RPC_IN_EXISTING_AUTHORITY'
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
if($g2Result.state -cne 'PASS_METADATA_RPC_IN_EXISTING_AUTHORITY'){exit 2}
