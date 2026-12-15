#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Output='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_OUTER_PROVIDER_INVENTORY_ACTUAL_V1.json'
if(Test-Path -LiteralPath $g2Output){throw 'ONE_METADATA_ENTRY_ALREADY_USED'}
$g2Result=[ordered]@{schema='g2-existing-host-provider-metadata-inventory/1';state='UNKNOWN';targetPid=14132;targetCreated='134401493420937842';Root_starts=0;S_starts=0;P_starts=0;Job_creates=0;credentialReads=0;automaticRetries=0;transientRunspaceAllowed=$true;userInteractiveRunspaceDebugOrStopRequested=$false;full_G4=$false;full_R1_R8=$false}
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
$g2Self=[Diagnostics.Process]::GetCurrentProcess()
$g2Identity=[Security.Principal.WindowsIdentity]::GetCurrent()
try {
 if($PID -ne 14132 -or $g2Self.StartTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture) -cne '134401493420937842'){throw 'EXACT_EXISTING_HOST_REQUIRED'}
 if(-not ([Security.Principal.WindowsPrincipal]::new($g2Identity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'EXACT_ADMINISTRATOR_REQUIRED'}
 $g2Self.Refresh()
 $g2MemoryBefore=[ordered]@{working=$g2Self.WorkingSet64;private=$g2Self.PrivateMemorySize64;peakWorking=$g2Self.PeakWorkingSet64;handles=$g2Self.HandleCount}
 $g2Modules=@($g2Self.Modules)
 $g2Assemblies=@([AppDomain]::CurrentDomain.GetAssemblies())
 if($g2Modules.Count -gt 256 -or $g2Assemblies.Count -gt 256){throw 'INVENTORY_COUNT_BOUND'}
 $g2Native=@()
 foreach($g2Module in $g2Modules){
  $g2Path=[string]$g2Module.FileName
  if($g2Path.Length -gt 512 -or $g2Path -cnotmatch '^[A-Za-z]:\\'){throw 'LOCAL_MODULE_PATH_BOUND'}
  $g2File=[IO.FileInfo]::new($g2Path)
  $g2Native+=,[ordered]@{name=[string]$g2Module.ModuleName;path=$g2Path;fileBytes=$g2File.Length;imageBytes=$g2Module.ModuleMemorySize}
 }
 $g2Managed=@()
 foreach($g2Assembly in $g2Assemblies){
  $g2Location=$null;$g2Mvid=$null;$g2FileBytes=$null;$g2Issue=$null
  try {
   $g2Location=[string]$g2Assembly.Location
   if($g2Location.Length -gt 512){throw 'MANAGED_PATH_BOUND'}
   $g2Mvid=$g2Assembly.ManifestModule.ModuleVersionId.ToString('D')
   if($g2Location){$g2FileBytes=([IO.FileInfo]::new($g2Location)).Length}
  } catch {$g2Issue=$_.Exception.GetType().FullName}
  $g2Name=[string]$g2Assembly.GetName().Name
  if($g2Name.Length -gt 256){throw 'MANAGED_NAME_BOUND'}
  $g2Managed+=,[ordered]@{name=$g2Name;location=$g2Location;fileBytes=$g2FileBytes;MVID=$g2Mvid;dynamic=$g2Assembly.IsDynamic;reflectionOnly=$g2Assembly.ReflectionOnly;issue=$g2Issue}
 }
 $g2Self.Refresh()
 $g2AfterPaths=@($g2Self.Modules | ForEach-Object {[string]$_.FileName})
 $g2MemoryAfter=[ordered]@{working=$g2Self.WorkingSet64;private=$g2Self.PrivateMemorySize64;peakWorking=$g2Self.PeakWorkingSet64;handles=$g2Self.HandleCount}
 [ordered]@{pid=$PID;created=$g2Self.StartTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture);image=$g2Self.MainModule.FileName;account=$g2Identity.Name;administrator=$true;edition=$PSVersionTable.PSEdition;version=$PSVersionTable.PSVersion.ToString();operation='EXISTING_HOST_PROVIDER_METADATA_ONLY';native=$g2Native;managed=$g2Managed;nativeBefore=$g2Modules.Count;nativeAfter=$g2AfterPaths.Count;newNativePaths=@($g2AfterPaths|Where-Object {$_ -notin @($g2Native|ForEach-Object {$_.path})});memoryBefore=$g2MemoryBefore;memoryAfter=$g2MemoryAfter;AssemblyLoadCalls=0;RunCalls=0;SealRecordCalls=0;RootStarts=0;SStarts=0;PStarts=0;JobCreates=0;credentialReads=0;bodyHashReads=0} | ConvertTo-Json -Depth 7 -Compress
} finally {$g2Identity.Dispose();$g2Self.Dispose()}
'@
 $null=$g2Command.AddScript($g2Remote)
 $g2Rows=@($g2Command.Invoke())
 if($g2Command.HadErrors -or $g2Rows.Count -ne 1){throw 'ONE_READONLY_REPLY_REQUIRED'}
 $g2ReplyText=[string]$g2Rows[0]
 if([Text.Encoding]::UTF8.GetByteCount($g2ReplyText) -gt 131072){throw 'READONLY_REPLY_BYTE_CAP'}
 $g2Reply=$g2ReplyText|ConvertFrom-Json
 if($g2Reply.pid -ne 14132 -or $g2Reply.created -cne $g2Result.targetCreated -or -not $g2Reply.administrator -or $g2Reply.image -ine 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'){throw 'RPC_ACTUAL_AUTHORITY_IDENTITY_MISMATCH'}
 if($g2Target.HasExited -or $g2Target.StartTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture) -cne $g2Born){throw 'ORIGINAL_AUTHORITY_NO_LONGER_LIVE'}
 $g2Result['reply']=$g2Reply
 $g2Result['state']='PASS_EXISTING_HOST_PROVIDER_METADATA_INVENTORY'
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
 if($g2Bytes.Length -gt 262144){throw 'METADATA_RECORD_CAP'}
 $g2Stream=[IO.File]::Open($g2Output,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
 try {$g2Stream.Write($g2Bytes,0,$g2Bytes.Length);$g2Stream.Flush($true)} finally {$g2Stream.Dispose()}
}
if($g2Result.state -cne 'PASS_EXISTING_HOST_PROVIDER_METADATA_INVENTORY'){exit 2}
