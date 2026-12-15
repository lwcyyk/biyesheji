param([Parameter(Mandatory=$true)][string]$ExpectedPlanSha,[Parameter(Mandatory=$true)][long]$AuthoritativeEpochQpc)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if($PID -ne 14132){throw 'FROZEN_AUTHORITY_PROCESS_REQUIRED'}
$g2Root='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_ORIGIN_COMPONENT_V10_ROOT'
$g2PlanPath=Join-Path $g2Root 'execution_plan.json'
$g2Pins=New-Object 'System.Collections.Generic.List[System.IDisposable]'
function Read-G2Pinned([string]$Path,[int]$Maximum,[string]$ExpectedSha) {
 $f=[IO.FileStream]::new($Path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
 $g2Pins.Add($f)
 if($f.Length -lt 1 -or $f.Length -gt $Maximum){throw 'PINNED_INPUT_LENGTH'}
 $bytes=[byte[]]::new([int]$f.Length)
 $offset=0
 while($offset -lt $bytes.Length){$got=$f.Read($bytes,$offset,$bytes.Length-$offset);if($got -le 0){throw 'PINNED_INPUT_SHORT'};$offset+=$got}
 $sha=[Security.Cryptography.SHA256]::Create()
 try {$actual=([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
 if($actual -cne $ExpectedSha){throw 'PINNED_INPUT_SHA'}
 return ,$bytes
}
try {
 $g2PlanBytes=Read-G2Pinned $g2PlanPath 32768 $ExpectedPlanSha
 $g2Plan=[Text.UTF8Encoding]::new($false,$true).GetString($g2PlanBytes)|ConvertFrom-Json
 if($g2Plan.schema -cne 'g2-root-birth-component-execution-plan/1' -or $g2Plan.formal_Native_starts -ne 0 -or $g2Plan.P_starts -ne 0){throw 'COMPONENT_PLAN_SCOPE'}
 if($g2Plan.entry_authority.pid -ne $PID -or $g2Plan.entry_authority.created -cne '134401493420937842'){throw 'COMPONENT_PLAN_AUTHORITY'}
 $g2Dll=Read-G2Pinned $g2Plan.authority.path 131072 $g2Plan.authority.sha256
 $g2Assembly=[Reflection.Assembly]::Load($g2Dll)
 $g2Type=$g2Assembly.GetType('G2OriginAuthorityV13',$true)
 if($g2Type.GetField('BuildId').GetRawConstantValue() -cne 'G2-ORIGIN-AUTHORITY-V13-20261128'){throw 'EXACT_AUTHORITY_BUILD'}
 $g2Arguments=[object[]]::new(5)
 $g2Arguments[0]=[string]$g2Plan.manifest.sha256
 $g2Arguments[1]=[string]$g2Plan.Root.identity
 $g2Arguments[2]=[UInt64]$g2Plan.Root.bytes
 $g2Arguments[3]=[string]$g2Plan.authority_source_sha256
 $g2Arguments[4]=$AuthoritativeEpochQpc
 $g2Prefix=$g2Type.GetMethod('Run').Invoke($null,$g2Arguments)
 if($g2Prefix.OriginalTerminal -and $g2Prefix.YActive -eq 0){
  $g2PrefixBytes=[Text.UTF8Encoding]::new($false).GetBytes(($g2Prefix|ConvertTo-Json -Depth 8 -Compress))
  if($g2PrefixBytes.Length -gt [int]$g2Type.GetMethod('ReadPrefixCap').Invoke($null,@())){throw 'AUTHORITY_PREFIX_CAP'}
  $g2SealArgs=[object[]]::new(1);$g2SealArgs[0]=$g2PrefixBytes
  $g2Final=$g2Type.GetMethod('SealRecord').Invoke($null,$g2SealArgs)
 }else{$g2Final=$g2Type.GetMethod('ReadLastResult').Invoke($null,@())}
 $g2Text=[string]$g2Type.GetMethod('ReadFinalPacketJson').Invoke($null,@())
 if([Text.Encoding]::UTF8.GetByteCount($g2Text) -gt [int]$g2Type.GetMethod('ReadReplyCap').Invoke($null,@())){throw 'AUTHORITY_FINAL_SUFFIX_CAP'}
 $g2Text
} finally {
 for($g2Index=$g2Pins.Count-1;$g2Index -ge 0;$g2Index--){$g2Pins[$g2Index].Dispose()}
}
