#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Scripts='D:\毕业设计\auth-lifecycle\scripts'
$g2Out=Join-Path $g2Base 'G2_FORMAL_LOADER_ENCODING_ACCEPTANCE_ACTUAL_V1.json'
if(Test-Path -LiteralPath $g2Out){throw 'ENCODING_CHECK_ALREADY_RECORDED'}
if($PSVersionTable.PSEdition -cne 'Desktop' -or $PSVersionTable.PSVersion.Major -ne 5){throw 'PS51_REQUIRED'}
$g2Plan=Join-Path $g2Base 'G2_FORMAL_EXECUTION_PLAN_TEMPLATE_V1.json'
$g2Sha=[Security.Cryptography.SHA256]::Create()
try{$g2PlanSha=([BitConverter]::ToString($g2Sha.ComputeHash([IO.File]::ReadAllBytes($g2Plan)))).Replace('-','').ToLowerInvariant()}finally{$g2Sha.Dispose()}
$g2Rows=New-Object 'System.Collections.Generic.List[object]'
foreach($g2Version in @(1,2)){
 $g2Path=Join-Path $g2Scripts ('invoke_g2_native_formal_authority_v'+$g2Version+'.ps1')
 $g2Text=[IO.File]::ReadAllText($g2Path,[Text.UTF8Encoding]::new($false,$true))
 $g2Tokens=$null;$g2Errors=$null;$null=[Management.Automation.Language.Parser]::ParseInput($g2Text,$g2Path,[ref]$g2Tokens,[ref]$g2Errors)
 if($g2Errors.Count -ne 0){throw 'LOADER_SYNTAX'}
 $g2Issue=$null
 try{& $g2Path -PlanPath $g2Plan -ExpectedPlanSha256 $g2PlanSha -ExecuteQualifiedPlan;throw 'PENDING_PLAN_UNEXPECTEDLY_ACCEPTED'}catch{$g2Issue=$_.Exception.GetBaseException().Message}
 $g2Expected=if($g2Version -eq 1){'PINNED_SCOPE'}else{'FORMAL_EXECUTION_PLAN_NOT_QUALIFIED'}
 if($g2Issue -cne $g2Expected){throw ('UNEXPECTED_ENCODING_BOUNDARY_'+$g2Version+'_'+$g2Issue)}
 $g2Rows.Add([ordered]@{version=$g2Version;source_path=$g2Path;syntax_errors=$g2Errors.Count;actual_issue=$g2Issue;expected_issue=$g2Expected;state='PASS_EXPECTED_BOUNDARY'})
}
$g2Loaded=@([AppDomain]::CurrentDomain.GetAssemblies()|ForEach-Object {$_.GetType('G2FormalNativeAuthorityV2',$false)}|Where-Object {$null -ne $_}).Count
if($g2Loaded -ne 0){throw 'PENDING_PLAN_LOADED_AUTHORITY'}
$g2Result=[ordered]@{schema='g2-formal-loader-actual-PS51-encoding-acceptance/1';state='PASS_BOM_ONLY_FIX_AND_PENDING_PLAN_REJECTION';PSVersion=$PSVersionTable.PSVersion.ToString();Edition=$PSVersionTable.PSEdition;default_code_page=[Text.Encoding]::Default.CodePage;rows=$g2Rows;authority_assembly_types_loaded=$g2Loaded;Run_calls=0;formal_Native_starts=0;formal_quota_consumed=0;qualified_plan=$false;G2_GOAL_COMPLETED=$false}
$g2Output=[Text.UTF8Encoding]::new($false).GetBytes(($g2Result|ConvertTo-Json -Depth 8))
$g2File=[IO.FileStream]::new($g2Out,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$g2File.Write($g2Output,0,$g2Output.Length);$g2File.Flush($true)}finally{$g2File.Dispose()}
$g2Result|ConvertTo-Json -Depth 8
