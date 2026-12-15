#requires -Version 7.0
[CmdletBinding()]param()
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$file=Join-Path $PSScriptRoot 'CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1'
if((Get-FileHash -LiteralPath $file).Hash.ToLowerInvariant() -cne '5c0594d00ca0459b6089fe0477f456939710101715b6c0118a47050a9c55c83b'){throw 'RUNNER_PIN'}
$t=$null;$e=$null
$a=[Management.Automation.Language.Parser]::ParseFile($file,[ref]$t,[ref]$e)
if($e.Count){throw 'RUNNER_AST'}
function Get-Initializer([string]$Name) {
    $r=@($a.FindAll({param($x)$x -is [Management.Automation.Language.AssignmentStatementAst] -and $x.Left.Extent.Text -ceq ('$'+$Name)},$true))
    if($r.Count -ne 1){throw "INITIALIZER_$Name"}
    return $r[0].Right.Extent.Text
}
# Evaluate just the pinned declarations. No script entrypoint or credential gate.
$DescribeAdmission=$true
$root=& ([ScriptBlock]::Create((Get-Initializer 'root')))
$names=& ([ScriptBlock]::Create((Get-Initializer 'names')))
$folders=& ([ScriptBlock]::Create((Get-Initializer 'folders')))
if($root -cne 'C:\ProgramData\G2-CC02-SlotQualification-V1' -or $folders.Count -ne 8 -or
   $names.tool -cne 'tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V3.ps1'){throw 'FROZEN_INITIALIZER'}
$wanted=[ordered]@{volume='C:\';parent='C:\ProgramData';root=$root;tool="$root\tool";staging="$root\staging";published="$root\published";authority="$root\authority";verifier="$root\verifier"}
$n=$a.Find({param($x) $x -is [Management.Automation.Language.StringConstantExpressionAst] -and $x.Value.StartsWith('using System;')},$true)
if($null -eq $n){throw 'RUNNER_NATIVE'}
Add-Type -TypeDefinition $n.Value
$b=[CC02SyntheticRunner.Budget]::new(43764,$true)
$b.StartWork([Diagnostics.Stopwatch]::GetTimestamp())
$pins=[Collections.Generic.List[IDisposable]]::new()
try {
    foreach($item in $folders.GetEnumerator()){
        $values=$item.Value
        if($values -isnot [array] -or $values.Count -ne 3 -or
           -not $wanted.Contains($item.Key) -or $values[0] -cne $wanted[$item.Key] -or
           $values[1] -cnotmatch '\A[a-f0-9]{48}\z' -or $values[2] -cnotmatch '\A[a-f0-9]{64}\z'){
            throw "FOLDER_TUPLE_$($item.Key)"
        }
        $pins.Add([CC02SyntheticRunner.Native]::PinFolder($b,$values[0],$values[1],$values[2],$false))
    }
    $pins.Add([CC02SyntheticRunner.Native]::PinFile($b,[IO.Path]::Combine($root,$names.tool),43764,
        '0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968',$false))
} finally {
    $opened=$pins.ToArray()
    [Array]::Reverse($opened)
    foreach($h in $opened){[CC02SyntheticRunner.Native]::Close($b,$h,$true)}
}
[ordered]@{state='PASS';sourceDeclarationsEvaluated=$true;allFolderArity=3;folderPins=8;probePin='PASS';workCalls=$b.Calls;readRequested=$b.Reads;tailCalls=$b.TailCalls;loginCalls=0;credentialReads=0;cc02TargetStarts=0}|ConvertTo-Json -Compress
