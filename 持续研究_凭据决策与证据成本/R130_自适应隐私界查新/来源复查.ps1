param([string]$Source)
$ErrorActionPreference='Stop'
$d=(Get-ChildItem '持续研究_凭据决策与证据成本/R130_*' -Directory).FullName
$terms=@(
'"communication complexity" AND "approximate privacy"',
'"set intersection" AND "privacy approximation"',
'"two-party computation" AND "insecure functions"',
'"randomness complexity" AND "private computation"',
'"private coins" AND "communication complexity"',
'"randomness" AND "secure computation"',
'"communication complexity" AND "rigidity"',
'"information complexity" AND "optimal protocol"',
'"private computation" AND "forbidden"',
'"private computation" OR "information complexity" OR "privacy approximation" OR "private coins"',
'"two-party computation" OR "secure function evaluation" OR "communication complexity"'
)
$dest=Join-Path $d "$Source-retry.jsonl"
if(Test-Path $dest){throw 'New output required'}
for($i=0;$i -lt $terms.Count;$i++){
 $q=$terms[$i]
 if($Source -eq 'cross'){
  if($i -ge 9){break}
  $q=$q.Replace('"','').Replace(' AND ',' ')
  $u='https://api.crossref.org/works?query.title='+[uri]::EscapeDataString($q)+'&rows=12'
 }else{
  $q=($q -replace '"([^"]+)"','all:"$1"')
  if($i -ge 9){$q='('+$q+') AND submittedDate:[202606180000 TO 202612182359]'}
  $u='https://export.arxiv.org/api/query?search_query='+[uri]::EscapeDataString($q)+'&max_results='+$(if($i -ge 9){'150'}else{'15'})
 }
 $z=[ordered]@{i=$i;q=$q;url=$u}
 try{
  $w=Invoke-WebRequest $u -TimeoutSec 15
  $z.status=$w.StatusCode
  if($Source -eq 'cross'){
   $z.hits=@(($w.Content|ConvertFrom-Json).message.items|ForEach-Object {[ordered]@{title=$_.title -join ' ';doi=$_.DOI;venue=$_.'container-title' -join ' ';year=$_.published.'date-parts'[0][0]}})
  }else{
   $xml=[xml]$w.Content
   $z.hits=@($xml.feed.entry|Where-Object {$_.id}|ForEach-Object {[ordered]@{title=$_.title;id=$_.id;published=$_.published;summary=$_.summary}})
  }
 }catch{$z.error=$_.Exception.Message.Substring(0,[Math]::Min(100,$_.Exception.Message.Length))}
 $z|ConvertTo-Json -Depth 6 -Compress|Add-Content $dest -Encoding UTF8
 Write-Output "$i $($z.status) $($z.hits.Count) $($z.error)"
 if($z.error -match '429|403'){break}
 if($Source -ne 'cross'){Start-Sleep -Milliseconds 3100}
}
