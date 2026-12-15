$ErrorActionPreference='Stop'
Set-StrictMode -Version 3
$file=Join-Path (Get-Location).Path 'check_inputs.ps1'
if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ine 'b58055cd3c8335363667627f0cdea30ba28423abfb37a48a3b094b7c18cf76c5'){throw 'READONLY_SOURCE_CHANGED'}
$text=[IO.File]::ReadAllText($file)
if($text.Contains('[ScriptBlock]::Create') -or $text.Contains('& $') -or $text.Contains('--publish')){throw 'NO_PUBLISHER'}
$needle='if(Test-Path -LiteralPath $path)'
if($text.IndexOf($needle) -lt 0 -or $text.IndexOf($needle) -ne $text.LastIndexOf($needle)){throw 'SHAPE_CHANGED'}
$control=$text.Replace($needle,'$position+=1; if(($position -eq $which) -or (Test-Path -LiteralPath $path))').Replace('    foreach($release in $releases){','    $position=0; foreach($release in $releases){')
$inspect=[ScriptBlock]::Create($control)
$results=@()
foreach($which in 1..20){
   $expected=if($which -le 11){'V1324_EXISTING_ATTEMPT_PRESERVED'}else{'V1274_EXISTING_ATTEMPT_PRESERVED'}
   try{$null=& $inspect;throw 'PRIOR_ATTEMPT_ACCEPTED'}
   catch{ if($_.Exception.Message -cne $expected){throw}; $results+=@($_.Exception.Message) }
}
[pscustomobject]@{state='READ_ONLY_PRESENCE_MODEL';edition=$PSVersionTable.PSEdition;positions=$results.Count;first=@($results|Where-Object {$_ -like 'V1324*'}).Count;second=@($results|Where-Object {$_ -like 'V1274*'}).Count;publication_starts=0;role_starts=0} | ConvertTo-Json -Compress