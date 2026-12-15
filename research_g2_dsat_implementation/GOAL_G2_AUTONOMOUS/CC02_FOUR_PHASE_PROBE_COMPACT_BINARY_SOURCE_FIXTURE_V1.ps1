#requires -Version 5.1
$ErrorActionPreference='Stop'
if($PSVersionTable.PSEdition -ne 'Desktop'){throw 'Windows PowerShell 5.1 is required'}
$root=$PWD.ProviderPath
$utf=[Text.UTF8Encoding]::new($false,$true)
function Check([bool]$yes,[string]$message){if(!$yes){throw $message}}
function Sha([byte[]]$bytes){
    $h=[Security.Cryptography.SHA256]::Create()
    try {[BitConverter]::ToString($h.ComputeHash($bytes)).Replace('-','').ToLowerInvariant()}
    finally {$h.Dispose()}
}
function Parse([string]$leaf){
    $p=Join-Path $root $leaf
    $text=$utf.GetString([IO.File]::ReadAllBytes($p))
    $tokens=$null;$errors=$null
    $ast=[Management.Automation.Language.Parser]::ParseFile($p,[ref]$tokens,[ref]$errors)
    Check (!$errors.Count) ('Parser: '+$leaf)
    $map=@{}
    foreach($s in $ast.EndBlock.Statements){
        if($s -is [Management.Automation.Language.FunctionDefinitionAst]){$map.Add($s.Name,$s.Extent.Text)}
    }
    @{text=$text;map=$map;tokens=$tokens;ast=$ast}
}
$v13=Parse 'CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V13.ps1'
$v14=Parse 'CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V14.ps1'
$v15=Parse 'CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V15.ps1'
$changed=@($v15.map.Keys|Where-Object {$v15.map[$_] -cne $v14.map[$_]}|Sort-Object)
Check (($changed -join ',') -ceq 'Load-ScopedNative,New-NativeMethods,Race-ClaimOpen,Read-Object' -and
    $v14.map.Count -eq $v15.map.Count) 'Function edit scope'
$plain=[regex]::Matches($v14.text,"Load-ScopedNative '([A-Za-z0-9+/=]+)' '([0-9a-f]{64})' '([^']+)'")
$packed=[regex]::Matches($v15.text,"Load-ScopedNative '([A-Za-z0-9+/=]+)' ([0-9]+) ([0-9]+) '([0-9a-f]{64})' '([^']+)'")
Check ($plain.Count -eq 2 -and $packed.Count -eq 2) 'Physical payload count'
$left=$v14.text.Substring($v14.text.IndexOf('[CmdletBinding()]'))
$right=$v15.text.Substring($v15.text.IndexOf('[CmdletBinding()]'))
$right=$right.Replace($v15.map['Load-ScopedNative'],$v14.map['Load-ScopedNative']).Replace(
    'tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V15.ps1','tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V14.ps1').Replace(
    '$chunk = if ($sourceOnly) { 26KB } else { 64KB }','$chunk = if ($sourceOnly) { 32KB } else { 64KB }')
for($i=0;$i -lt $plain.Count;$i++){$right=$right.Replace($packed[$i].Value,$plain[$i].Value)}
Check ($left -ceq $right) 'Production must only change explicit anchors'
foreach($parsed in @($v14,$v15)){
    Check ($parsed.tokens[0].Text -ceq '#requires -Version 5.1') 'Publication interpreter requirement'
}
$cmdAst=$v15.ast.Find({param($x) $x -is [Management.Automation.Language.FunctionDefinitionAst] -and $x.Name -ceq 'Read-Object'},$true)
$full=$v15.ast.Extent.StartScriptPosition.GetFullScript()
Check ([object]::ReferenceEquals($full,$cmdAst.Body.Extent.StartScriptPosition.GetFullScript())) 'Probe AST source ownership'

# Replace assembly loading only to independently extract and compare the bytes.
$onlyDecode=$v15.map['Load-ScopedNative'].Replace(
    'return ([Reflection.Assembly]::Load($bytes)).GetType($TypeName,$true,$false)','return ,$bytes').Replace(
    'function Load-ScopedNative','function Decode-ForComparison')
. ([ScriptBlock]::Create((@('Require','New-ProbeFailure','Hash-Bytes','Hex','Load-ScopedNative')|ForEach-Object {$v15.map[$_]}) -join [char]10))
. ([ScriptBlock]::Create($onlyDecode))
$native=@(for($i=0;$i -lt $packed.Count;$i++){
    $m=$packed[$i].Groups;$o=$plain[$i].Groups
    $b64=$m[1].Value;$pl=[int]$m[2].Value;$el=[int]$m[3].Value;$hash=$m[4].Value;$type=$m[5].Value
    $oldBody=[Convert]::FromBase64String($o[1].Value)
    $b=[byte[]](Decode-ForComparison $b64 $pl $el $hash $type)
    Check ($hash -ceq $o[2].Value -and $type -ceq $o[3].Value -and $el -eq $oldBody.Length -and
        [Convert]::ToBase64String($oldBody) -ceq [Convert]::ToBase64String($b)) 'Bitwise native recovery'
    $loaded=Load-ScopedNative $b64 $pl $el $hash $type
    Check ($loaded.FullName -ceq $type) 'Exact production loader type'
    [ordered]@{type=$type;rawBytes=$el;packedBytes=$pl;sha256=$hash;originalBase64Units=$o[1].Length;
        candidateBase64Units=$m[1].Length;actualMvid=$loaded.Module.ModuleVersionId.ToString();exact=$true}
})

function Compress([byte[]]$body){
    $mem=[IO.MemoryStream]::new()
    try {
        $zip=[IO.Compression.DeflateStream]::new($mem,[IO.Compression.CompressionLevel]::Optimal,$true)
        try{$zip.Write($body,0,$body.Length)}finally{$zip.Dispose()}
        return ,$mem.ToArray()
    }finally{$mem.Dispose()}
}
$baseline=[Convert]::FromBase64String($plain[0].Groups[1].Value)
$baseHash=$plain[0].Groups[2].Value
$name=$plain[0].Groups[3].Value
$changedBody=[byte[]]$baseline.Clone(); $changedBody[0]=42
$expanded=[byte[]]::new($baseline.Length+1); [Array]::Copy($baseline,$expanded,$baseline.Length)
$negative=[ordered]@{
    EMBEDDED_NATIVE_SHORT=[byte[]]($baseline[0..($baseline.Length-2)])
    EMBEDDED_NATIVE_LONG=$expanded
    EMBEDDED_NATIVE_SOURCE_SHA=$changedBody
}
$rejections=[ordered]@{}
foreach($key in $negative.Keys){
    $x=[byte[]](Compress $negative[$key])
    $stop=$null
    try {Load-ScopedNative ([Convert]::ToBase64String($x)) $x.Length $baseline.Length $baseHash $name|Out-Null}
    catch {$stop=$_.Exception.Data['CC02Issue'];if(!$stop){throw}}
    Check ($stop -ceq $key) ('Did not reject '+$key)
    $rejections[$key]=$stop
}

# Invoke the published-source reader's local functions on one owned NTFS copy.
$td=[IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\')
$fixtureRoot=[IO.Path]::GetFullPath((Join-Path $td ('cc02-compact-source-'+[Guid]::NewGuid().ToString('N'))))
Check ([IO.Path]::GetDirectoryName($fixtureRoot) -ceq $td -and
    $td.StartsWith('C:\',[StringComparison]::OrdinalIgnoreCase) -and
    [IO.DriveInfo]::new('C').DriveFormat -ceq 'NTFS' -and ![IO.Directory]::Exists($fixtureRoot)) 'Fixture scope'
$sourceBytes=$utf.GetBytes($v15.text)
$sourceHash=Sha $sourceBytes
function Measure-Source($map,[string]$version){
    $wanted=@('Require','New-ProbeFailure','Hex','Hash-Bytes','Load-ScopedNative','New-NativeMethods',
        'Use-Budget','Use-Tail','Use-CloseBudget','Hold-Handle','Close-Owned','Handle-Facts','Try-Open','Require-Open','Read-Object')
    $body=@(foreach($n in $wanted){
        if($n -ceq 'Use-Budget'){
            $map[$n].Insert($map[$n].LastIndexOf('}'),
                '    if ($Operation -ceq ''READ_FILE'') { $script:Widths.Add($Read) }'+[char]10)
        }else{$map[$n]}
    })
    . ([ScriptBlock]::Create($body -join [char]10))
    $Native=New-NativeMethods
    $Root=$fixtureRoot;$Image='C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
    $Folders=@{volume='C:\'};$Names=@{tool='owned-probe.raw'}
    $file=Join-Path $Root $Names.tool
    $PhaseCallLimit=32;$PhaseTailLimit=12;$WorkCloseLimit=5
    $script:Widths=[Collections.Generic.List[int]]::new()
    $script:Counts=[ordered]@{calls=0;reads=0;writes=0;closeCalls=0;tailCalls=0;live=0;peak=0;last='initial'}
    $script:Held=[Collections.Generic.List[IntPtr]]::new()
    $script:ClosingIssues=[Collections.Generic.List[string]]::new()
    $script:movedWorkCloses=0
    $script:WorkDeadlineTicks=[Diagnostics.Stopwatch]::GetTimestamp()+10*[Diagnostics.Stopwatch]::Frequency
    $script:CleanupDeadlineTicks=$script:WorkDeadlineTicks+5*[Diagnostics.Stopwatch]::Frequency
    $script:Dirs=@{}
    try{
        $anchor=Require-Open (Try-Open 'C:\' 0x80 3 3 $true)
        $facts=Handle-Facts $anchor 'C:\' $true
        $script:Dirs.volume=@{handle=$anchor;id=$facts.id}
        $script:Dirs.tool=@{id=$facts.id}
        $origin=Require-Open (Try-Open $file 0x20081 1 3 $false)
        try{$obj=Handle-Facts $origin $file $false}finally{Close-Owned $origin -InWork}
        $calls=$script:Counts.calls;$reads=$script:Counts.reads
        $final=Read-Object $file 64KB $sourceBytes.Length -PinnedSourceId $obj.id -CloseInWork
        Check ($final.sha -ceq $sourceHash -and $final.id -ceq $obj.id -and $script:Held.Count -eq 1) 'Same pinned source and ownership'
        $item=[ordered]@{variant=$version;sourceIdentity=$final.id;sourceSha=$final.sha;readWidths=$script:Widths.ToArray();
            workCalls=$script:Counts.calls-$calls;readRequests=$script:Counts.reads-$reads}
        Close-Owned $anchor
        Check ($script:Held.Count -eq 0 -and $script:Counts.live -eq 0 -and !$script:ClosingIssues.Count) 'All owned handles released'
        $item
    }finally{foreach($h in $script:Held.ToArray()){[void]$Native::CloseHandle($h)}}
}
$null=[IO.Directory]::CreateDirectory($fixtureRoot)
$fixturePath=Join-Path $fixtureRoot 'owned-probe.raw'
try {
    $file=[IO.FileStream]::new($fixturePath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$file.Write($sourceBytes,0,$sourceBytes.Length);$file.Flush($true)}finally{$file.Dispose()}
    $a=Measure-Source $v13.map 'V13'
    $b=Measure-Source $v15.map 'V15'
    Check ($a.readWidths.Count -eq 4 -and $b.readWidths.Count -eq 2 -and
        $b.readWidths[0] -eq 26624 -and $a.readRequests -eq $b.readRequests -and
        $a.sourceIdentity -ceq $b.sourceIdentity -and $a.workCalls-$b.workCalls -eq 2) 'Two-read actual delta'
}finally{[IO.File]::Delete($fixturePath);[IO.Directory]::Delete($fixtureRoot,$false)}
$out=[ordered]@{schema='cc02-compact-binary-probe-source-v1';recordedAt=(Get-Date).ToString('o')
    parser=$PSVersionTable.PSVersion.ToString();sourceSha=$sourceHash;sourceBytes=$sourceBytes.Length;sourceUtf16Units=$full.Length
    changedFunctions=$changed;nativeMembers=$native;rejectBeforeLoad=$rejections;previousRead=$a;candidateRead=$b
    fixtureRemoved=![IO.Directory]::Exists($fixtureRoot);formalStarts=0;credentialReads=0;protectedWrites=0}
$json=($out|ConvertTo-Json -Depth 10 -Compress)+[char]10
$rec=[IO.FileStream]::new((Join-Path $root 'CC02_FOUR_PHASE_PROBE_COMPACT_BINARY_SOURCE_ACTUAL_V1.json'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$bts=$utf.GetBytes($json);$rec.Write($bts,0,$bts.Length);$rec.Flush($true)}finally{$rec.Dispose()}
$json
