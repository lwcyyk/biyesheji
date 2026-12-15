#requires -Version 5.1
$ErrorActionPreference='Stop'
if($PSVersionTable.PSEdition -ne 'Desktop' -or ![Environment]::Is64BitProcess){throw 'Windows PowerShell 5.1 x64 required'}
$workspace=$PWD.ProviderPath
$utf=[Text.UTF8Encoding]::new($false,$true)
function Check([bool]$ok,[string]$issue){if(!$ok){throw $issue}}
function Digest([byte[]]$body){
    $sha=[Security.Cryptography.SHA256]::Create()
    try{[BitConverter]::ToString($sha.ComputeHash($body)).Replace('-','').ToLowerInvariant()}
    finally{$sha.Dispose()}
}
function Read-Functions([string]$path){
    $tokens=$null;$errors=$null
    $ast=[Management.Automation.Language.Parser]::ParseFile($path,[ref]$tokens,[ref]$errors)
    Check ($errors.Count -eq 0) ('Parser rejected '+$path)
    $map=@{}
    foreach($node in $ast.EndBlock.Statements){
        if($node -is [Management.Automation.Language.FunctionDefinitionAst]){$map.Add($node.Name,$node.Extent.Text)}
    }
    $map
}
$oldPath=Join-Path $workspace 'CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V13.ps1'
$newPath=Join-Path $workspace 'CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V14.ps1'
$old=Read-Functions $oldPath
$new=Read-Functions $newPath
$changed=@($new.Keys|Where-Object {$new[$_] -cne $old[$_]})
Check ($old.Count -eq $new.Count -and $changed.Count -eq 1 -and $changed[0] -ceq 'Read-Object') 'Function AST scope'
$base=[IO.File]::ReadAllBytes($oldPath)
$revised=[IO.File]::ReadAllBytes($newPath)
$expected=$utf.GetString($base).Replace('tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V13.ps1','tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V14.ps1').Replace(
    '$chunk = if ($sourceOnly) { 16KB } else { 64KB }','$chunk = if ($sourceOnly) { 32KB } else { 64KB }')
Check ($expected -ceq $utf.GetString($revised) -and $base.Length -eq $revised.Length) 'Exact approved diff scope'
$parent=[IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\')
Check ($parent.StartsWith('C:\',[StringComparison]::OrdinalIgnoreCase) -and [IO.DriveInfo]::new('C').DriveFormat -ceq 'NTFS') 'C NTFS fixture root'
$testRoot=[IO.Path]::GetFullPath((Join-Path $parent ('cc02-source32k-'+[Guid]::NewGuid().ToString('N'))))
Check ([IO.Path]::GetDirectoryName($testRoot) -ceq $parent -and ![IO.Directory]::Exists($testRoot)) 'Unique fixture root'
$width=63886
$sample=[byte[]]::new($width)
for($i=0;$i -lt $width;$i++){$sample[$i]=[byte]($i%251)}
$hash=Digest $sample
$altered=[byte[]]$sample.Clone()
$altered[$width-1]=[byte]($altered[$width-1] -bxor 1)
$long=[byte[]]::new($width+1)
[Array]::Copy($sample,$long,$width)
$data=[ordered]@{exact=$sample;short=[byte[]]($sample[0..($width-2)]);long=$long;altered=$altered}
$owned=[Collections.Generic.List[string]]::new()

function Measure-Source($defs,[string]$tag) {
    $wanted=@('Require','New-ProbeFailure','Hash-Bytes','Hex','Load-ScopedNative','New-NativeMethods',
        'Use-Budget','Use-Tail','Use-CloseBudget','Hold-Handle','Close-Owned','Handle-Facts','Try-Open','Require-Open','Read-Object')
    $body=@(foreach($name in $wanted){
        Check ($defs.ContainsKey($name)) ('Missing function '+$name)
        if($name -ceq 'Use-Budget'){
            $defs[$name].Insert($defs[$name].LastIndexOf('}'),
                '    if ($Operation -ceq ''READ_FILE'') { $script:ReadWidths.Add($Read) }'+[char]10)
        }else{$defs[$name]}
    })
    . ([ScriptBlock]::Create($body -join [char]10))
    $Native=New-NativeMethods
    $Root=$testRoot
    $Image='C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
    $Folders=@{volume='C:\'}
    $PhaseCallLimit=128;$PhaseTailLimit=22;$WorkCloseLimit=12
    $script:Counts=[ordered]@{calls=0;reads=0;writes=0;closeCalls=0;tailCalls=0;live=0;peak=0;last='initial'}
    $script:ReadWidths=[Collections.Generic.List[int]]::new()
    $script:Held=[Collections.Generic.List[IntPtr]]::new()
    $script:ClosingIssues=[Collections.Generic.List[string]]::new()
    $script:movedWorkCloses=0
    $script:WorkDeadlineTicks=[Diagnostics.Stopwatch]::GetTimestamp()+20*[Diagnostics.Stopwatch]::Frequency
    $script:CleanupDeadlineTicks=$script:WorkDeadlineTicks+3*[Diagnostics.Stopwatch]::Frequency
    $script:Dirs=@{}
    $observed=[ordered]@{}
    try{
        $rootHandle=Require-Open (Try-Open 'C:\' 0x80 3 3 $true)
        $rootFacts=Handle-Facts $rootHandle 'C:\' $true
        $script:Dirs.volume=@{handle=$rootHandle;id=$rootFacts.id}
        $script:Dirs.tool=@{id=$rootFacts.id}
        foreach($case in @('exact','short','long','altered','wrongId')){
            $name=if($case -ceq 'wrongId'){'exact'}else{$case}
            $Names=@{tool=$name+'.raw'}
            $path=Join-Path $Root $Names.tool
            $truthHandle=Require-Open (Try-Open $path 0x20081 1 3 $false)
            try{$truth=Handle-Facts $truthHandle $path $false}finally{Close-Owned $truthHandle -InWork}
            $expectedId=$truth.id
            if($case -ceq 'wrongId'){
                $last=if($expectedId.EndsWith('0')){'1'}else{'0'}
                $expectedId=$expectedId.Substring(0,47)+$last
            }
            $script:ReadWidths.Clear()
            $calls=$script:Counts.calls;$reads=$script:Counts.reads
            $closes=$script:Counts.closeCalls;$tail=$script:Counts.tailCalls
            $stop=$null;$result=$null
            try{
                $result=Read-Object $path 64KB $width -PinnedSourceId $expectedId -CloseInWork
                Require ($result.sha -ceq $hash) 'PROTECTED_SOURCE_DIGEST_MISMATCH'
            }catch{
                $stop=$_.Exception.Data['CC02Issue']
                if(!$stop){throw}
            }
            Check ($script:Held.Count -eq 1 -and $script:Counts.live -eq 1 -and
                $script:ClosingIssues.Count -eq 0 -and $script:Counts.closeCalls-$closes -eq 1) 'Read ownership'
            $observed[$case]=[ordered]@{
                stop=$stop;workCalls=$script:Counts.calls-$calls;tailCalls=$script:Counts.tailCalls-$tail
                requestedBytes=$script:Counts.reads-$reads;nativeReadWidths=$script:ReadWidths.ToArray()
                actualFileId=$truth.id;returnedFileId=$(if($result){$result.id}else{$null})
                returnedSha=$(if($result){$result.sha}else{$null});closeCalls=1
            }
        }
        Close-Owned $rootHandle
        Check ($script:Held.Count -eq 0 -and $script:Counts.live -eq 0) 'Fixture handle leak'
        [ordered]@{variant=$tag;cases=$observed;ownedHandlesClosed=$true}
    }finally{
        foreach($h in $script:Held.ToArray()){[void]$Native::CloseHandle($h)}
    }
}
$null=[IO.Directory]::CreateDirectory($testRoot)
try{
    foreach($name in $data.Keys){
        $path=Join-Path $testRoot ($name+'.raw')
        $f=[IO.FileStream]::new($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
        $owned.Add($path)
        try{$bytes=$data[$name];$f.Write($bytes,0,$bytes.Length);$f.Flush($true)}finally{$f.Dispose()}
    }
    $a=Measure-Source $old 'V13'
    $b=Measure-Source $new 'V14'
    Check (($a.cases.exact.nativeReadWidths -join ',') -ceq '16384,16384,16384,14734') 'V13 requests'
    Check (($b.cases.exact.nativeReadWidths -join ',') -ceq '32768,31118') 'V14 requests'
    Check ($null -eq $a.cases.exact.stop -and $null -eq $b.cases.exact.stop -and
        $a.cases.exact.returnedFileId -ceq $b.cases.exact.returnedFileId -and
        $b.cases.exact.returnedFileId -ceq $b.cases.exact.actualFileId -and
        $a.cases.exact.returnedSha -ceq $hash -and $b.cases.exact.returnedSha -ceq $hash -and
        $a.cases.exact.requestedBytes -eq $b.cases.exact.requestedBytes -and
        $a.cases.exact.workCalls-$b.cases.exact.workCalls -eq 2) 'Positive count, bytes, File ID and digest'
    foreach($variant in @($a,$b)){
        foreach($key in @('short','long','wrongId')){
            $label=if($key -ceq 'wrongId'){'PROTECTED_SOURCE_ID'}else{'CONTENT_LENGTH_OUT_OF_SCOPE'}
            Check ($variant.cases[$key].stop -ceq $label -and
                $variant.cases[$key].nativeReadWidths.Count -eq 0 -and
                $variant.cases[$key].tailCalls -eq 1) 'Reject before body, single tail close'
        }
        Check ($variant.cases.altered.stop -ceq 'PROTECTED_SOURCE_DIGEST_MISMATCH' -and
            $variant.cases.altered.returnedSha -ceq (Digest $altered)) 'Detect changed body of same length'
    }
}finally{
    foreach($path in $owned){[IO.File]::Delete($path)}
    [IO.Directory]::Delete($testRoot,$false)
}
$out=[ordered]@{
    schema='cc02-four-phase-probe-source-32k-v1';recordedAt=(Get-Date).ToString('o')
    parser=$PSVersionTable.PSVersion.ToString();inputBytes=$width;inputSha=$hash;previousSha256=(Digest $base)
    candidateBytes=$revised.Length;candidateSha256=(Digest $revised);changedFunctions=$changed;previous=$a;candidate=$b
    phaseReadCallsSaved=2;fourPhaseConditionalCallsSaved=8;additionalLiveHashBufferBytes=16384
    fixtureRemoved=![IO.Directory]::Exists($testRoot);formalStarts=0;protectedWrites=0;credentialReads=0
}
$json=($out|ConvertTo-Json -Depth 13 -Compress)+[char]10
$receipt=Join-Path $workspace 'CC02_FOUR_PHASE_PROBE_SOURCE_READ_32K_ACTUAL_V1.json'
$f=[IO.FileStream]::new($receipt,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$b=$utf.GetBytes($json);$f.Write($b,0,$b.Length);$f.Flush($true)}finally{$f.Dispose()}
$json
