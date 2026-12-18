$d=(Get-ChildItem '持续研究_凭据决策与证据成本/R130_*' -Directory).FullName
foreach($id in @('10.1137/S089548019427634X','10.1007/s000370050025','10.1137/0405021','10.1007/978-3-031-15985-5_17','10.1007/978-3-031-92374-6_3','10.1109/TIFS.2024.3461475')){
 $z=[ordered]@{doi=$id}
 try{
 $j=Invoke-RestMethod "https://api.openalex.org/works/https://doi.org/$id" -TimeoutSec 8 -ErrorAction Stop
 $z.title=$j.display_name;$z.year=$j.publication_year;$z.venue=$j.primary_location.source.display_name;$z.oa=$j.open_access.oa_url;$z.authors=$j.authorships.author.display_name
 $words=@{}
 foreach($x in $j.abstract_inverted_index.psobject.Properties){foreach($n in $x.Value){$words[[int]$n]=$x.Name}}
 if($words.Count){$z.abstract=(0..($words.Count-1)|ForEach-Object {$words[[int]$_]}) -join ' '}
 }catch{$z.error=$_.Exception.Message.Substring(0,[math]::Min($_.Exception.Message.Length,110))}
 $z|ConvertTo-Json -Depth 3 -Compress|Add-Content "$d/重点题录.jsonl" -Encoding UTF8
 Write-Output "$id $($z.title) $($z.oa) $($z.abstract.Length) $($z.error)"
 if($z.error -match '429'){break}
}
