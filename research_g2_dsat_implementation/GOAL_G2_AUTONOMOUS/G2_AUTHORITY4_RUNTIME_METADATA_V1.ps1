#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Output='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_AUTHORITY4_RUNTIME_METADATA_ACTUAL_V1.json'
if(Test-Path -LiteralPath $g2Output){throw 'ONE_METADATA_ENTRY_ALREADY_USED'}
$g2Result=[ordered]@{schema='g2-existing-Authority4-runtime-metadata-closed-admission/1';state='UNKNOWN';targetPid=14132;targetCreated='134401493420937842';Root_starts=0;S_starts=0;P_starts=0;Job_creates=0;credentialReads=0;automaticRetries=0;transientRunspaceAllowed=$true;userInteractiveRunspaceDebugOrStopRequested=$false;full_G4=$false;full_R1_R8=$false}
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
$g2SelfProcess=[Diagnostics.Process]::GetCurrentProcess()
$g2SelfIdentity=[Security.Principal.WindowsIdentity]::GetCurrent()
$g2SourceStream=$null
try {
 $g2BeforeImages=@($g2SelfProcess.Modules | ForEach-Object {[string]$_.FileName})
 $g2BeforeMemory=[ordered]@{working=$g2SelfProcess.WorkingSet64;private=$g2SelfProcess.PrivateMemorySize64;peakWorking=$g2SelfProcess.PeakWorkingSet64;handles=$g2SelfProcess.HandleCount}
 $g2Present=@([AppDomain]::CurrentDomain.GetAssemblies() | Where-Object {-not $_.ReflectionOnly} | ForEach-Object { $_.GetType('G2FormalNativeAuthorityV4',$false) } | Where-Object {$null -ne $_})
 if($g2Present.Count -ne 0){throw 'AUTHORITY4_ALREADY_PRESENT_RECONCILE_WITHOUT_RELOAD'}
 $g2SourceStream=[IO.FileStream]::new('D:\G2-CC02-FormalHostCode-V1\g2_native_formal_authority_v4.dll',[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
 $g2Body=[byte[]]::new(63488)
 if($g2SourceStream.Length -ne 63488 -or $g2SourceStream.Read($g2Body,0,63488) -ne 63488){throw 'EXACT_V4_SOURCE_LENGTH'}
 $g2Hash=[Security.Cryptography.SHA256]::Create()
 try{$g2Actual=([BitConverter]::ToString($g2Hash.ComputeHash($g2Body))).Replace('-','').ToLowerInvariant()}finally{$g2Hash.Dispose()}
 if($g2Actual -cne '1d84f1ac9ff3ffa25feffb0fa7732914cc482e41fef928b392ddaa4cde85b586'){throw 'EXACT_V4_SOURCE_SHA'}
 $g2Assembly=[Reflection.Assembly]::Load($g2Body)
 $g2Type=$g2Assembly.GetType('G2FormalNativeAuthorityV4',$true)
 if($g2Type.GetField('BuildId').GetRawConstantValue() -cne 'G2-FORMAL-NATIVE-AUTHORITY-V4-20261129'){throw 'EXACT_BUILD_ID'}
 $g2BeforeCalls=[int]$g2Type.GetMethod('ReadExplicitCallCount').Invoke($null,@())
 $g2BeforeAttempt=[bool]$g2Type.GetMethod('ReadAttempted').Invoke($null,@())
 if($g2BeforeCalls -ne 0 -or $g2BeforeAttempt){throw 'UNCONSUMED_METADATA_INSTANCE_REQUIRED'}
 $g2Marshal=[Runtime.InteropServices.Marshal].GetMethod('SizeOf',[type[]]@([System.Type]))
 $g2Layouts=[ordered]@{}
 foreach($g2Name in @('Limits','SIX','PI','Memory','TP','OV')){
  $g2Nested=$g2Type.GetNestedType($g2Name,[Reflection.BindingFlags]'NonPublic')
  $g2Arg=[object[]]::new(1);$g2Arg[0]=$g2Nested
  $g2Layouts[$g2Name]=[int]$g2Marshal.Invoke($null,$g2Arg)
 }
 if($g2Layouts.Limits -ne 144 -or $g2Layouts.SIX -ne 112 -or $g2Layouts.PI -ne 24 -or $g2Layouts.Memory -ne 80 -or $g2Layouts.TP -ne 16 -or $g2Layouts.OV -ne 32){throw 'EXACT_LAYOUTS'}
 $g2Admission=[Activator]::CreateInstance($g2Type.GetNestedType('Admission'))
 $g2Args=[object[]]::new(1);$g2Args[0]=$g2Admission
 $g2Rejected=$false;$g2Rejection=$null
 try{$null=$g2Type.GetMethod('ValidateAdmission').Invoke($null,$g2Args)}
 catch{$g2Rejection=$_.Exception.GetBaseException().Message;$g2Rejected=($g2Rejection -ceq 'FORMAL_QUALIFICATION_OR_AUTHORITY_PENDING')}
 if(-not $g2Rejected){throw 'EXPECTED_CLOSED_QUALIFICATION_GUARD'}
 $g2AfterCalls=[int]$g2Type.GetMethod('ReadExplicitCallCount').Invoke($null,@())
 $g2AfterAttempt=[bool]$g2Type.GetMethod('ReadAttempted').Invoke($null,@())
 if($g2AfterCalls -ne 0 -or $g2AfterAttempt){throw 'METADATA_CONSUMED_NATIVE_STATE'}
 $g2Flags=[Reflection.BindingFlags]'NonPublic,Static'
 $g2NativeState=[ordered]@{}
 foreach($g2Name in @('Attempted','SealAttempted','Y','RootFile','Directory','Descriptor')){
  $g2Value=$g2Type.GetField($g2Name,$g2Flags).GetValue($null)
  $g2NativeState[$g2Name]=[string]$g2Value
 }
 $g2SelfProcess.Refresh()
 $g2AfterImages=@($g2SelfProcess.Modules | ForEach-Object {[string]$_.FileName})
 $g2AfterMemory=[ordered]@{working=$g2SelfProcess.WorkingSet64;private=$g2SelfProcess.PrivateMemorySize64;peakWorking=$g2SelfProcess.PeakWorkingSet64;handles=$g2SelfProcess.HandleCount}
 [ordered]@{pid=$PID;created=$g2SelfProcess.StartTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture);image=$g2SelfProcess.MainModule.FileName;account=$g2SelfIdentity.Name;administrator=([Security.Principal.WindowsPrincipal]::new($g2SelfIdentity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator);edition=$PSVersionTable.PSEdition;version=$PSVersionTable.PSVersion.ToString();operation='SOURCE_VERIFIED_V4_METADATA_AND_FALSE_ADMISSION_ONLY';dllSha256=$g2Actual;buildId=$g2Type.GetField('BuildId').GetRawConstantValue();assemblyFullName=$g2Assembly.FullName;moduleVersionId=$g2Assembly.ManifestModule.ModuleVersionId.ToString('D');layouts=$g2Layouts;rejected=$g2Rejected;rejection=$g2Rejection;callsBefore=$g2BeforeCalls;callsAfter=$g2AfterCalls;attemptBefore=$g2BeforeAttempt;attemptAfter=$g2AfterAttempt;nativeState=$g2NativeState;memoryBefore=$g2BeforeMemory;memoryAfter=$g2AfterMemory;nativeImagesBefore=$g2BeforeImages.Count;nativeImagesAfter=$g2AfterImages.Count;newNativeImages=@($g2AfterImages|Where-Object {$_ -notin $g2BeforeImages});RunCalls=0;SealRecordCalls=0;RootStarts=0;JobCreates=0;credentialReads=0} | ConvertTo-Json -Depth 7 -Compress
} finally {if($null -ne $g2SourceStream){$g2SourceStream.Dispose()};$g2SelfIdentity.Dispose();$g2SelfProcess.Dispose()}
'@
 $null=$g2Command.AddScript($g2Remote)
 $g2Rows=@($g2Command.Invoke())
 if($g2Command.HadErrors -or $g2Rows.Count -ne 1){throw 'ONE_READONLY_REPLY_REQUIRED'}
 $g2ReplyText=[string]$g2Rows[0]
 if([Text.Encoding]::UTF8.GetByteCount($g2ReplyText) -gt 32768){throw 'READONLY_REPLY_BYTE_CAP'}
 $g2Reply=$g2ReplyText|ConvertFrom-Json
 if($g2Reply.pid -ne 14132 -or $g2Reply.created -cne $g2Result.targetCreated -or -not $g2Reply.administrator -or $g2Reply.image -ine 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'){throw 'RPC_ACTUAL_AUTHORITY_IDENTITY_MISMATCH'}
 if($g2Target.HasExited -or $g2Target.StartTime.ToFileTimeUtc().ToString([Globalization.CultureInfo]::InvariantCulture) -cne $g2Born){throw 'ORIGINAL_AUTHORITY_NO_LONGER_LIVE'}
 $g2Result['reply']=$g2Reply
 $g2Result['state']='PASS_AUTHORITY4_METADATA_AND_CLOSED_ADMISSION_IN_EXISTING_HOST'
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
if($g2Result.state -cne 'PASS_AUTHORITY4_METADATA_AND_CLOSED_ADMISSION_IN_EXISTING_HOST'){exit 2}
