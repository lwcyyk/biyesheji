#requires -Version 5.1
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$enc=[Text.UTF8Encoding]::new($false,$true)
$workspace=$PWD.ProviderPath
function Check([bool]$ok,[string]$label){if(!$ok){throw $label}}
function Sha([byte[]]$b){
    $h=[Security.Cryptography.SHA256]::Create()
    try{[BitConverter]::ToString($h.ComputeHash($b)).Replace('-','').ToLowerInvariant()}
    finally{$h.Dispose()}
}
function Source([string]$leaf){
    $path=Join-Path $workspace $leaf
    $t=$null;$e=$null
    $ast=[Management.Automation.Language.Parser]::ParseFile($path,[ref]$t,[ref]$e)
    Check (!$e.Count) ('Parse failure '+$leaf)
    $bytes=[IO.File]::ReadAllBytes($path)
    $text=$enc.GetString($bytes)
    $map=@{}
    foreach($s in $ast.EndBlock.Statements){
        if($s -is [Management.Automation.Language.FunctionDefinitionAst]){$map.Add($s.Name,$s.Extent.Text)}
    }
    $payloads=@($ast.FindAll({param($node)
        $node -is [Management.Automation.Language.StringConstantExpressionAst] -and
            $node.Value.Length -gt 2000 -and $node.Value -cmatch '^[A-Za-z0-9+/=]+$'
    },$true))
    @{ast=$ast;map=$map;payloads=$payloads;bytes=$bytes;text=$text}
}

$old=Source 'CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V15.ps1'
$new=Source 'CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V16.ps1'
Check ($old.payloads.Count -eq 2 -and $new.payloads.Count -eq 0 -and
    (($old.payloads|ForEach-Object {$_.Value.Length}) -join ',') -ceq '2296,3732') 'Persistent AST data strings'
$markerPattern='(?m)^# CC02 PE (ABI|RACE) ([A-Za-z0-9+/=]+)\r?$'
$nativeCalls=[regex]::Matches($new.text,"Load-ScopedNative '(ABI|RACE)' ([0-9]+) ([0-9]+) '([0-9a-f]{64})' '([^']+)'")
$rows=[regex]::Matches($new.text,$markerPattern)
Check ($nativeCalls.Count -eq 2 -and $rows.Count -eq 2) 'Bound source rows'
$release="foreach ("+'$checked in $script:Dirs.Values) { $checked.sd.bytes = $null }'
$releaseNode=$new.ast.Find({param($node)
    $node -is [Management.Automation.Language.ForEachStatementAst] -and $node.Extent.Text -ceq $release
},$true)
Check ($null -ne $releaseNode) 'Exact descriptor release'
$after=$new.text.Substring($releaseNode.Extent.EndOffset)
Check ($after -notmatch 'Dirs[^\r\n]*\.sd\b' -and
    $after.TrimStart().StartsWith('Require ($Plan.sourceFileId -cmatch',[StringComparison]::Ordinal)) 'Unused descriptor arrays'
$restore=$new.text.Replace($new.map['Load-ScopedNative'],$old.map['Load-ScopedNative'])
foreach($i in 0..1){
    $a=$nativeCalls[$i].Groups;$b=$rows[$i].Groups
    Check ($a[1].Value -ceq $b[1].Value -and $b[2].Value -ceq $old.payloads[$i].Value) 'Original base64 data exact'
    $restore=$restore.Replace($nativeCalls[$i].Value,$nativeCalls[$i].Value.Replace("'"+$a[1].Value+"'","'"+$b[2].Value+"'"))
}
$restore=[regex]::Replace($restore,'(?m)^# CC02 PE (ABI|RACE) [A-Za-z0-9+/=]+\r?\n','')
$restore=[regex]::Replace($restore,('(?m)^    '+[regex]::Escape($release)+'\r?\n'),'').
    Replace('tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V16.ps1','tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V15.ps1')
Check ($restore -ceq $old.text) 'Exact production byte delta'
$prefix=$new.text.Substring(0,$new.text.IndexOf('[CmdletBinding()]'))
$loader=@('Require','New-ProbeFailure','Hex','Hash-Bytes','Load-ScopedNative')|ForEach-Object {$new.map[$_]}
$loader=$loader -join [char]10
function Try-Member([string]$samePrefix,[string]$remaining,[string]$tag,[int]$packed,[int]$len,[string]$sha,[string]$type){
    . ([ScriptBlock]::Create($samePrefix+$remaining))
    try{
        $loaded=Load-ScopedNative $tag $packed $len $sha $type
        [ordered]@{loaded=$loaded.FullName;mvid=$loaded.Module.ModuleVersionId.ToString();denied=$null}
    }catch{
        $code=$_.Exception.Data['CC02Issue']
        if(!$code){throw}
        [ordered]@{loaded=$null;mvid=$null;denied=$code}
    }
}
$components=@(for($i=0;$i -lt $nativeCalls.Count;$i++){
    $m=$nativeCalls[$i].Groups
    $data=Try-Member $prefix $loader $m[1].Value ([int]$m[2].Value) ([int]$m[3].Value) $m[4].Value $m[5].Value
    Check ($data.loaded -ceq $m[5].Value) 'Actual scoped native type'
    $data
})
$m=$nativeCalls[0].Groups
$tag=$m[1].Value;$packed=[int]$m[2].Value;$len=[int]$m[3].Value;$hash=$m[4].Value;$type=$m[5].Value
$badWidth=$prefix.Replace($rows[0].Groups[2].Value,$rows[0].Groups[2].Value.Substring(0,$rows[0].Groups[2].Value.Length-1))
$duplicate=$prefix+$rows[0].Value+[char]10
$denials=[ordered]@{
    duplicate=Try-Member $duplicate $loader $tag $packed $len $hash $type
    width=Try-Member $badWidth $loader $tag $packed $len $hash $type
    sha=Try-Member $prefix $loader $tag $packed $len ('0'*64) $type
}
Check ($denials.duplicate.denied -ceq 'EMBEDDED_NATIVE_DATA_MARKER' -and
    $denials.width.denied -ceq 'EMBEDDED_NATIVE_DATA_BOUNDARY' -and
    $denials.sha.denied -ceq 'EMBEDDED_NATIVE_SOURCE_SHA') 'Exact rejection boundary'

$functions=@('Require','New-ProbeFailure','Hex','Hash-Bytes','Load-ScopedNative','New-NativeMethods',
    'Use-Budget','Use-WorkClose','Use-Tail','Use-CloseBudget','Hold-Handle','Close-Owned','Handle-Facts','Try-Open',
    'Require-Open','Get-Descriptor','Read-Object')|Where-Object {$new.map.ContainsKey($_)}
$block=@(foreach($name in $functions){
    if($name -ceq 'Use-Budget'){
        $new.map[$name].Insert($new.map[$name].LastIndexOf('}'),
            '    if ($Operation -ceq ''READ_FILE'') { $script:ReadWidths.Add($Read) }'+[char]10)
    }else{$new.map[$name]}
})
. ([ScriptBlock]::Create($prefix+($block -join [char]10)))
$Native=New-NativeMethods
$parent=[IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\')
$Root=[IO.Path]::GetFullPath((Join-Path $parent ('cc02-probe-lifetime-'+[Guid]::NewGuid().ToString('N'))))
Check ([IO.Path]::GetDirectoryName($Root) -ceq $parent -and
    $parent.StartsWith('C:\',[StringComparison]::OrdinalIgnoreCase) -and ![IO.Directory]::Exists($Root)) 'Owned fixture root'
$Image='C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
$Folders=@{volume='C:\'};$Names=@{tool='owned-script.raw'}
$childPaths=[Collections.Generic.List[string]]::new()
$PhaseCallLimit=120;$PhaseTailLimit=20;$WorkCloseLimit=5
$script:Counts=[ordered]@{calls=0;reads=0;writes=0;closeCalls=0;tailCalls=0;live=0;peak=0;last='initial'}
$script:ReadWidths=[Collections.Generic.List[int]]::new()
$script:Held=[Collections.Generic.List[IntPtr]]::new()
$script:ClosingIssues=[Collections.Generic.List[string]]::new()
$script:movedWorkCloses=0
$script:WorkDeadlineTicks=[Diagnostics.Stopwatch]::GetTimestamp()+20*[Diagnostics.Stopwatch]::Frequency
$script:CleanupDeadlineTicks=$script:WorkDeadlineTicks+5*[Diagnostics.Stopwatch]::Frequency
$script:Dirs=@{}
$beforeIdentities=@{}
$null=[IO.Directory]::CreateDirectory($Root)
$probePath=Join-Path $Root $Names.tool
try{
    $rootHandle=Require-Open (Try-Open 'C:\' 0x80 3 3 $true)
    $rootFacts=Handle-Facts $rootHandle 'C:\' $true
    $directoryNames=@('volume','parent','root','tool','staging','published','authority','verifier')
    foreach($leaf in $directoryNames){
        $p=Join-Path $Root $leaf
        $null=[IO.Directory]::CreateDirectory($p)
        $childPaths.Add($p)
        $h=Require-Open (Try-Open $p 0x20080 3 3 $true)
        $obj=Handle-Facts $h $p $true
        $sd=Get-Descriptor $h 4096
        Check ($sd.bytes.Length -eq 4096) 'Original descriptor width'
        $script:Dirs[$leaf]=@{handle=$h;id=$obj.id;sd=$sd}
        $beforeIdentities[$leaf]=@{id=$obj.id;digest=$sd.sha;owner=$sd.owner;protected=$sd.protected;handle=$h;path=$p}
    }
    $n=$script:Counts.calls
    & ([ScriptBlock]::Create($release))
    Check ($script:Counts.calls -eq $n -and $script:Held.Count -eq 9) 'No new calls or lost handles'
    foreach($leaf in $directoryNames){
        $pinned=$script:Dirs[$leaf]
        $expected=$beforeIdentities[$leaf]
        $actual=Handle-Facts $pinned.handle $expected.path $true
        Check ($null -eq $pinned.sd.bytes -and $pinned.sd.sha -ceq $expected.digest -and $pinned.sd.owner -ceq $expected.owner -and
            $pinned.sd.protected -eq $expected.protected -and $actual.id -ceq $expected.id -and $script:Held.Contains($expected.handle)) 'Descriptor postcondition'
    }
    # The synthetic direct file below uses the real C: volume anchor for its relative name.
    $script:Dirs.volume=@{handle=$rootHandle;id=$rootFacts.id}
    $f=[IO.FileStream]::new($probePath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$f.Write($new.bytes,0,$new.bytes.Length);$f.Flush($true)}finally{$f.Dispose()}
    $h=Require-Open (Try-Open $probePath 0x20081 1 3 $false)
    try{$obj=Handle-Facts $h $probePath $false}finally{Close-Owned $h -InWork}
    $start=$script:Counts.calls
    $received=Read-Object $probePath 64KB $new.bytes.Length -PinnedSourceId $obj.id -CloseInWork
    $count=$script:Counts.calls-$start
    $sourceHash=Sha $new.bytes
    Check ($received.id -ceq $obj.id -and $received.sha -ceq $sourceHash -and $count -eq 7 -and
        ($script:ReadWidths.ToArray() -join ',') -ceq '26624,24093') 'Current compact source two reads'
    foreach($itemHandle in $script:Held.ToArray()){Close-Owned $itemHandle}
    Check ($script:Held.Count -eq 0 -and $script:Counts.live -eq 0 -and !$script:ClosingIssues.Count) 'No outstanding resources'
}finally{
    foreach($itemHandle in $script:Held.ToArray()){[void]$Native::CloseHandle($itemHandle)}
    [IO.File]::Delete($probePath)
    foreach($path in $childPaths){[IO.Directory]::Delete($path,$false)}
    [IO.Directory]::Delete($Root,$false)
}
$result=[ordered]@{schema='cc02-probe-v16-data-lifetime-v1';recordedAt=(Get-Date).ToString('o')
    parser=$PSVersionTable.PSVersion.ToString();bytes=$new.bytes.Length;sha256=$sourceHash
    previousLargeExecutableStrings=2;candidateLargeExecutableStrings=0;previousConstantUtf16Bytes=12056
    exactPayloadMarkers=2;components=$components;denials=$denials;realDirectoryDescriptorsCleared=8
    fixtureDescriptorBytesEach=4096;realDirectoryHandlesPreserved=8;readWidths=$script:ReadWidths.ToArray();sourceReadScopeCalls=$count
    cleanupConfirmed=![IO.Directory]::Exists($Root);formalStarts=0;protectedWrites=0;credentialReads=0}
$json=($result|ConvertTo-Json -Depth 12 -Compress)+[char]10
$receipt=Join-Path $workspace 'CC02_FOUR_PHASE_PROBE_DATA_LIFETIME_ACTUAL_V1.json'
$out=[IO.FileStream]::new($receipt,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$b=$enc.GetBytes($json);$out.Write($b,0,$b.Length);$out.Flush($true)}finally{$out.Dispose()}
$json
