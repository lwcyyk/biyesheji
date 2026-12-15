#requires -Version 5.1
# Pure reflection and existing serializers; no Run/SealRecord/Win32 dispatch.
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Source='D:\毕业设计\auth-lifecycle\native\g2_native_formal_authority_v2.cs'
$g2Dll=Join-Path $g2Base 'G2_NATIVE_FORMAL_AUTHORITY_BUILD_V2\G2FormalNativeAuthorityV2.dll'
$g2Out=Join-Path $g2Base 'G2_FORMAL_AUTHORITY_SERIALIZER_BOX_ACTUAL_V1.json'
if(Test-Path -LiteralPath $g2Out){throw 'SERIALIZER_BOX_ALREADY_RECORDED'}
if($PSVersionTable.PSEdition -cne 'Desktop'){throw 'ACTUAL_PS51_ENCODER_REQUIRED'}
function Get-G2Digest([byte[]]$Bytes){$h=[Security.Cryptography.SHA256]::Create();try{return ([BitConverter]::ToString($h.ComputeHash($Bytes))).Replace('-','').ToLowerInvariant()}finally{$h.Dispose()}}
$g2SourceBytes=[IO.File]::ReadAllBytes($g2Source);$g2DllBytes=[IO.File]::ReadAllBytes($g2Dll)
if((Get-G2Digest $g2SourceBytes) -cne '7d87222d8880a0ab2599de5b96d36398039ebcafa96b442be5f7526771734400'){throw 'EXACT_SOURCE'}
if((Get-G2Digest $g2DllBytes) -cne '855c8b26f5f8f77e928c46f1828e7fa6da1d65c5d92aa3ca3c6a9ba899e0568f'){throw 'EXACT_DLL'}
$g2Text=[Text.UTF8Encoding]::new($false,$true).GetString($g2SourceBytes)
if(-not $g2Text.Contains('tail<256:work<351') -or -not $g2Text.Contains('Calls.Count<768')){throw 'CURRENT_PHASE_GUARDS'}
$g2Assembly=[Reflection.Assembly]::Load($g2DllBytes);$g2Type=$g2Assembly.GetType('G2FormalNativeAuthorityV2',$true)
$g2ResultType=$g2Type.GetNestedType('Result');$g2CallType=$g2Type.GetNestedType('Call');$g2LeaseType=$g2Type.GetNestedType('Lease')
$g2Public=[Reflection.BindingFlags]'Public,Instance';$g2Private=[Reflection.BindingFlags]'NonPublic,Static'
$g2Result=[Activator]::CreateInstance($g2ResultType)
$g2Default=[Activator]::CreateInstance($g2ResultType)
$g2Ctrl=[string][char]31
$g2Image=[string]$g2Type.GetField('Image',$g2Private).GetRawConstantValue()
$g2Owner=[string]$g2Type.GetField('Owner',$g2Private).GetRawConstantValue()
$g2States=@([regex]::Matches($g2Text,'\bState\s*=\s*"([^"\r\n]*)"')|ForEach-Object {$_.Groups[1].Value})
$g2StateWidth=($g2States|ForEach-Object {$_.Length}|Measure-Object -Maximum).Maximum
$g2StringBounds=@{
 RawProcessSlot=('-'+('9'*19));RawThreadSlot=('-'+('9'*19));State=($g2Ctrl*[int]$g2StateWidth);
 Issue=($g2Ctrl*256);IssueCode=($g2Ctrl*256);RootCreated=('9'*20);RootExited=('9'*20);RootImage=($g2Ctrl*$g2Image.Length);
 ManifestSha=('f'*64);RootFileId=('f'*48);EntrySourceSha=('f'*64);HostCreated=('9'*20);
 AuthoritativeEpochQpc=('9'*20);QpcFrequency=('9'*20);RootUserSid=($g2Ctrl*$g2Owner.Length);
 YSubmitted=('f'*288);YObservedBeforeRoot=('f'*288);YObservedBeforeResume=('f'*288);YFinalAccounting=('f'*96);
 CountersScope=$g2Default.CountersScope;PrefixReceiptSha=('f'*64);PrefixReceiptId=('f'*48);
 FormalNativeStartEvidence='UNKNOWN_0_TO_1_UNTIL_INDEPENDENT_S_P_RECEIPTS';SourceLeaseScope=$g2Default.SourceLeaseScope
}
$g2Seen=New-Object 'System.Collections.Generic.List[string]'
foreach($g2Field in $g2ResultType.GetFields($g2Public)){
 $n=$g2Field.Name;$t=$g2Field.FieldType
 if($t -eq [string]){if(-not $g2StringBounds.ContainsKey($n)){throw ('UNBOUNDED_STRING_'+$n)};$g2Field.SetValue($g2Result,[string]$g2StringBounds[$n]);$g2Seen.Add($n)}
 elseif($t -eq [bool]){$g2Field.SetValue($g2Result,$false)}
 elseif($t -eq [uint32]){$g2Field.SetValue($g2Result,[uint32]::MaxValue)}
 elseif($t -eq [uint64]){$g2Field.SetValue($g2Result,[uint64]::MaxValue)}
 elseif($t -eq [int32]){$g2Field.SetValue($g2Result,[int32]::MinValue)}
 elseif(-not $t.IsArray){throw ('UNBOUNDED_TYPE_'+$n)}
}
if($g2Seen.Count -ne $g2StringBounds.Count){throw 'STRING_FIELD_COVERAGE'}
$g2Apis=@([regex]::Matches($g2Text,'(?:Begin|B|U)\("([^"\r\n]+)"')|ForEach-Object {$_.Groups[1].Value}|Sort-Object -Unique)
foreach($g2Api in $g2Apis){if($g2Api -cnotmatch '^[A-Za-z0-9_]+$'){throw 'API_LABEL_ESCAPING'}}
$g2WidestApi=[string]($g2Apis|Sort-Object Length -Descending|Select-Object -First 1)
$g2Calls=[Array]::CreateInstance($g2CallType,607)
for($i=0;$i -lt $g2Calls.Length;$i++){
 $c=[Activator]::CreateInstance($g2CallType);$c.Api=$g2WidestApi;$c.Tail=$false;$c.Read=131073;$c.Write=8192;$c.Returned=[uint64]::MaxValue;$c.Error=[int32]::MinValue;$g2Calls[$i]=$c
}
$g2Result.NativeCalls=$g2Calls
$g2Manifest=Get-Content -LiteralPath (Join-Path $g2Base 'G2_NATIVE_INPUT_DRAFT_V8\manifest.json') -Encoding UTF8 -Raw|ConvertFrom-Json
$g2Input=[string]$g2Manifest.control_root;$g2Control=[string]$g2Manifest.root_control_root
$g2Paths=New-Object 'System.Collections.Generic.List[string]'
foreach($g2Name in @('FixedFiles','FixedDirectories')){
 foreach($g2Spec in $g2Type.GetField($g2Name,$g2Private).GetValue($null)){
  $g2Path=[string]$g2Spec.GetType().GetField('Path',[Reflection.BindingFlags]'NonPublic,Instance').GetValue($g2Spec);$g2Paths.Add($g2Path)
 }
}
$g2Paths.Add($g2Input)
foreach($leaf in @('joint_proof.json','runtime_certificate.json','capacity_certificate.json','manifest.json')){$g2Paths.Add([IO.Path]::Combine($g2Input,$leaf))}
if($g2Paths.Count -ne 37){throw 'EXACT_LEASE_VECTOR'}
$g2Leases=[Array]::CreateInstance($g2LeaseType,37)
for($i=0;$i -lt 37;$i++){
 $l=[Activator]::CreateInstance($g2LeaseType);$l.Path=$g2Paths[$i];$l.Identity='f'*48;$l.ExpectedSha='f'*64;$l.Bytes=[uint64]::MaxValue
 $l.Directory=$false;$l.FinalIdentityMatched=$false;$l.CloseReturned=$false;$l.OpenCallIndex=[int32]::MinValue;$l.FinalCallIndex=[int32]::MinValue;$l.WriteProbeError=[int32]::MinValue;$g2Leases[$i]=$l
}
$g2Result.PreloadLeases=$g2Leases
$g2Result.RawPaths=[string[]]@([IO.Path]::Combine($g2Control,'ENTRY_ROOT_STDOUT.raw'),[IO.Path]::Combine($g2Control,'ENTRY_ROOT_STDERR.raw'))
$g2Result.RawIds=[string[]]@(('f'*48),('f'*48));$g2Result.RawSha=[string[]]@(('f'*64),('f'*64));$g2Result.RawBytes=[int[]]@(8192,8192);$g2Result.RawEof=[bool[]]@($false,$false)
$g2Prefix=[string]($g2Result|ConvertTo-Json -Depth 8 -Compress)
$g2Decoded=$g2Prefix|ConvertFrom-Json
if(@($g2Decoded.NativeCalls).Count -ne 607 -or @($g2Decoded.PreloadLeases).Count -ne 37){throw 'ENCODER_ARRAY_TRUNCATION'}
if(@($g2Decoded.NativeCalls[0].PSObject.Properties).Count -ne 6 -or @($g2Decoded.PreloadLeases[0].PSObject.Properties).Count -ne 10){throw 'ENCODER_FIELD_COVERAGE'}
$g2PrefixBytes=[Text.UTF8Encoding]::new($false).GetByteCount($g2Prefix)
$g2AsciiUpper=[long]0
foreach($ch in $g2Prefix.ToCharArray()){if([int]$ch -lt 128){$g2AsciiUpper++}else{$g2AsciiUpper+=6}}
# All phase guards and all scalar corners are included. This box upper-prices
# inconsistent combinations deliberately; it makes no scheduling claim.
$g2PrefixFits=($g2AsciiUpper -le 131072)
# Exercise the exact bounded final packet encoder with its largest30-row suffix.
$g2Result.ReceiptReadback=$true;$g2Result.ReceiptCloseReturned=$true;$g2Result.SourceLeaseClosesReturned=$true
$g2SuffixArgs=[object[]]::new(4);$g2SuffixArgs[0]=$g2Result;$g2SuffixArgs[1]=577;$g2SuffixArgs[2]=[IO.Path]::Combine($g2Control,'ENTRY_RECEIPT.json');$g2SuffixArgs[3]=$false
$g2Suffix=$null;$g2SuffixIssue=$null
try{$g2Suffix=[string]$g2Type.GetMethod('FinalPacketCore',$g2Private).Invoke($null,$g2SuffixArgs)}catch{$g2SuffixIssue=$_.Exception.GetBaseException().Message}
$g2SuffixBytes=if($null -ne $g2Suffix){[Text.UTF8Encoding]::new($false).GetByteCount($g2Suffix)}else{$null}
# Predicate correspondence only, using two explicitly synthetic shapes.
$g2Branch=[Activator]::CreateInstance($g2ResultType)
$g2Branch.CreateReturned=$true;$g2Branch.ResumeIssued=$true;$g2Branch.OriginalTerminal=$true;$g2Branch.Exit=2;$g2Branch.YActive=0;$g2Branch.PreloadCompleted=$true;$g2Branch.SourceLeaseClosesReturned=$true;$g2Branch.IssueCode='FORMAL_SIX_PROCESS_TERMINAL_REQUIRED'
$g2BranchArgs=[object[]]::new(1);$g2BranchArgs[0]=$g2Branch
$g2LegacyAccepted=[bool]$g2Type.GetMethod('CompleteNonzeroRootBranch',$g2Private).Invoke($null,$g2BranchArgs)
$g2Branch.PreloadRecheckedAfterTerminal=$true;$g2Branch.RawPaths=$g2Result.RawPaths
$g2CurrentAccepted=[bool]$g2Type.GetMethod('CompleteNonzeroRootBranch',$g2Private).Invoke($null,$g2BranchArgs)
$g2NativeCalls=[int]$g2Type.GetMethod('ReadExplicitCallCount').Invoke($null,@())
$g2Attempted=[bool]$g2Type.GetMethod('ReadAttempted').Invoke($null,@())
if($g2NativeCalls -ne 0 -or $g2Attempted){throw 'PURE_ENCODER_TOUCHED_RUN'}
$g2Record=[ordered]@{
 schema='g2-current-authority-whole-type-box-serialization/1';state=if($g2PrefixFits -and $null -eq $g2SuffixIssue){'PASS_TYPE_BOX_ENCODERS; PATH_AND_FULL_RESOURCE_PREREQUISITES_PENDING'}else{'CAPACITY_PROOF_GAP'}
 source_sha256=(Get-G2Digest $g2SourceBytes);dll_sha256=(Get-G2Digest $g2DllBytes);PSVersion=$PSVersionTable.PSVersion.ToString()
 vector=[ordered]@{work_guard=351;tail_guard=256;call_rows=607;lease_rows=37;raw_lanes=2;longest_api=$g2WidestApi;api_label_count=$g2Apis.Count;string_fields=$g2Seen.Count;Read_corner=131073;Write_corner=8192}
 prefix=[ordered]@{actual_UTF8_bytes=$g2PrefixBytes;ASCII_escape_upper=$g2AsciiUpper;cap=131072;margin=131072-$g2AsciiUpper;fits=$g2PrefixFits;bytes_sha256=(Get-G2Digest ([Text.UTF8Encoding]::new($false).GetBytes($g2Prefix)))}
 suffix=[ordered]@{appended_calls=30;UTF8_bytes=$g2SuffixBytes;cap=16384;issue=$g2SuffixIssue;all_ASCII=if($null -ne $g2Suffix){-not ($g2Suffix.ToCharArray()|Where-Object {[int]$_ -gt 127})}else{$false}}
 old_narrow_branch=[ordered]@{synthetic_legacy_shape_accepted=$g2LegacyAccepted;synthetic_current_post_recheck_shape_accepted=$g2CurrentAccepted;cap65536_not_credited=$true;proof_scope='At the actual FORMAL_SIX_PROCESS_TERMINAL_REQUIRED gate RecheckPreload and FinishRaw have already returned; current gate shape contradicts the old predicate'}
 native_dispatches=$g2NativeCalls;Run_calls=0;attempted=$g2Attempted;formal_Native_starts=0;qualified_ticket=$false;complete_R6_owner_allocation=$false;full_R1_R8=$false;G2_GOAL_COMPLETED=$false
 prerequisites=@('Exact V2 library and V8 paths; scalar sources/array bounds as audited','Call names originate at source literal B/U/Begin sites; issue strings bounded256 UTF16 units','Successful Root image equality fixes its string length; fixed-source and source namespace prerequisites held','No claim about PSRP/CLR hidden I/O, prefix allocation failure, readback/close or whole failure reachability')
}
$g2Output=[Text.UTF8Encoding]::new($false).GetBytes(($g2Record|ConvertTo-Json -Depth 8))
$g2File=[IO.FileStream]::new($g2Out,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$g2File.Write($g2Output,0,$g2Output.Length);$g2File.Flush($true)}finally{$g2File.Dispose()}
$g2Record|ConvertTo-Json -Depth 8
