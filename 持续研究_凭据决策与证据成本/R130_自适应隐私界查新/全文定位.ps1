$d=(Get-ChildItem '持续研究_凭据决策与证据成本/R130_*' -Directory).FullName
$cache=Join-Path (Split-Path $d) '.aris/R130papers'
New-Item -ItemType Directory -Path $cache -Force|Out-Null
foreach($id in '1512.07735','1001.3388','1601.06562','2611.11488','2608.04141','2610.15377','1705.07081','2607.25430'){
 $url="https://arxiv.org/pdf/$id";$file=Join-Path $cache "$id.pdf"
 $z=[ordered]@{id=$id;url=$url}
 try{
  Invoke-WebRequest $url -OutFile $file -TimeoutSec 18 -ErrorAction Stop
  $z.sha=(Get-FileHash $file).Hash
  pdftotext -layout $file "$cache/$id.txt" 2>$null
  $z.extracted=$LASTEXITCODE -eq 0
 }catch{$z.error=$_.Exception.Message.Substring(0,[math]::Min(100,$_.Exception.Message.Length))}
 $z|ConvertTo-Json -Compress|Add-Content "$d/全文索引.jsonl" -Encoding utf8
 Write-Output "$id $($z.extracted) $($z.error)"
}
