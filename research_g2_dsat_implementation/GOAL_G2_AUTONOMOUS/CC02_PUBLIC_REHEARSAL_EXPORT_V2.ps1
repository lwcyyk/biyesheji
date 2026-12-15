#requires -Version 5.1
param([Parameter(Mandatory=$true)][ValidateRange(1,99)][int]$Version)
$ErrorActionPreference='Stop'
$base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$outer=Get-Content -LiteralPath (Join-Path $base ('CC02_FORMAL_PUBLIC_RECOVERY_EXECUTION_ACTUAL_V'+$Version+'.json')) -Raw|ConvertFrom-Json
$summary=$outer.stdout|ConvertFrom-Json
$observer=Get-Content -LiteralPath $summary.evidence.path -Raw|ConvertFrom-Json
$dir=Split-Path -Parent $summary.evidence.path
$stdout=[IO.File]::ReadAllText((Join-Path $dir 'manager.stdout.raw'),[Text.Encoding]::UTF8)
$stderr=[IO.File]::ReadAllText((Join-Path $dir 'manager.stderr.raw'),[Text.Encoding]::UTF8)
$result=[ordered]@{observer=$observer;managerStdout=$stdout;managerStderr=$stderr;formalStarts=0;failureDetails=@()}
if($stdout.Length){
    $m=$stdout|ConvertFrom-Json
    if($null -ne $m.evidence){
        $result.managerEvidence=Get-Content -LiteralPath $m.evidence.path -Raw|ConvertFrom-Json
        foreach($failed in $result.managerEvidence.failed_services){
            $hex=$failed.service.stdout_hex
            if($hex.Length){
                $b=[byte[]]::new($hex.Length/2)
                for($i=0;$i -lt $b.Length;$i++){$b[$i]=[Convert]::ToByte($hex.Substring($i*2,2),16)}
                $s=[Text.Encoding]::UTF8.GetString($b)|ConvertFrom-Json
                foreach($artifact in $s.artifacts){
                    $result.failureDetails+=([ordered]@{path=$artifact.path;body=[IO.File]::ReadAllText($artifact.path,[Text.Encoding]::UTF8)})
                }
            }
        }
    }
}
$result.caseArtifacts=@()
foreach($row in $result.managerEvidence.cases){foreach($artifact in $row.result.artifacts){
    $raw=[IO.File]::ReadAllBytes($artifact.path)
    if($raw.Length -gt 16384){throw 'EXPORT_ARTIFACT_BOUND'}
    $sha=[Security.Cryptography.SHA256]::Create()
    try{$hash=([BitConverter]::ToString($sha.ComputeHash($raw))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
    if($raw.Length -ne $artifact.bytes -or $hash -cne $artifact.sha256){throw 'EXPORT_ARTIFACT_BINDING'}
    $result.caseArtifacts+=([ordered]@{case=$row.case;path=$artifact.path;bytes=$raw.Length;sha256=$hash;base64=[Convert]::ToBase64String($raw)})
}}
$path=Join-Path $base ('CC02_FORMAL_PUBLIC_RECOVERY_ARTIFACT_EXPORT_V'+$Version+'.json')
$raw=[Text.UTF8Encoding]::new($false).GetBytes(($result|ConvertTo-Json -Depth 60 -Compress)+[char]10)
$f=[IO.FileStream]::new($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$f.Write($raw,0,$raw.Length);$f.Flush($true)}finally{$f.Dispose()}
