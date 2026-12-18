$d=(Get-ChildItem '持续研究_凭据决策与证据成本/R130_*' -Directory).FullName
$dest=Join-Path $d 'venues.jsonl'
if(Test-Path $dest){throw 'New output required'}
foreach($k in @('iclr-2025','iclr-2026','neurips-2025','icml-2025','icml-2026','neurips-2026')){
 $site=$k.Split('-')[0]
 $u="https://$site.cc/static/virtual/data/$k-orals-posters.json"
 $z=[ordered]@{venue=$k;url=$u}
 try{
  $resp=Invoke-WebRequest $u -TimeoutSec 35 -ErrorAction Stop
  $obj=$resp.Content|ConvertFrom-Json -AsHashtable
  $z.sha256=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($resp.RawContentStream.ToArray()))
  $z.count=$obj.count
  $z.checked=$obj.results.Count
  $z.hits=@($obj.results|Where-Object {($_.name+' '+$_.title) -match 'private coin|randomness complexity|communication complexity|private computation|secure.*computation|set intersection|privacy approximation|information complexity|private randomness|public coin|privacy.*communication|coin.*privacy'}|ForEach-Object {[ordered]@{id=$_.id;title=$_.name+' '+$_.title;abstract=$_.abstract}})
  $z.keys=$obj.results[0].Keys -join ','
 }catch{$z.error=$_.Exception.Message.Substring(0,[math]::Min(90,$_.Exception.Message.Length))}
 $z|ConvertTo-Json -Depth 6 -Compress|Add-Content $dest -Encoding UTF8
 Write-Output "$k $($z.count) $($z.checked) $($z.hits.Count) $($z.error)"
}
