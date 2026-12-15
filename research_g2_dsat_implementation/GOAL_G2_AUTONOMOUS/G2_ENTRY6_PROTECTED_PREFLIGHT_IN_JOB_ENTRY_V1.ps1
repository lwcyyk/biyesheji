#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Source=Join-Path $g2Base 'G2_ENTRY6_PROTECTED_PREFLIGHT_IN_JOB_V1.py.txt'
if((Get-FileHash -LiteralPath $g2Source -Algorithm SHA256).Hash.ToLowerInvariant() -cne '5c77925d22e324d1ce22c496ebbec1925405ce61851348b79ea8ccdf99f7e286'){throw 'SOURCE_HASH'}
if(Test-Path -LiteralPath (Join-Path $g2Base 'G2_ENTRY6_PROTECTED_PREFLIGHT_IN_JOB_JOURNAL_V1.jsonl')){throw 'PREFLIGHT_ALREADY_ATTEMPTED'}
$g2Arguments=@'
-I -S -B -X utf8 -c "from _sha2 import sha256;p='D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_ENTRY6_PROTECTED_PREFLIGHT_IN_JOB_V1.py.txt';f=open(p,'rb');b=f.read(5935);f.close();assert len(b)==5934 and sha256(b).hexdigest()=='5c77925d22e324d1ce22c496ebbec1925405ce61851348b79ea8ccdf99f7e286';exec(compile(b,p,'exec'),{'__name__':'__main__','__file__':p})"
'@
$g2Child=Start-Process -FilePath 'C:\Program Files\Python314\python.exe' -ArgumentList $g2Arguments -Verb RunAs -WindowStyle Hidden -PassThru
try {$g2Child.WaitForExit();$g2Child.Refresh();if($g2Child.ExitCode -ne 0){throw ('PREFLIGHT_PROCESS_EXIT_'+$g2Child.ExitCode)}} finally {$g2Child.Dispose()}
