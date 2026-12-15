#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Source=Join-Path $g2Base 'G2_ENTRY6_PROTECTED_DISPATCH_JOB_GATE_V1.py.txt'
if((Get-FileHash -LiteralPath $g2Source -Algorithm SHA256).Hash.ToLowerInvariant() -cne '0d15b43c717776c54e5e0be5024327dd8e4dc60293e8b2eb42409ab264839cb3'){throw 'SOURCE_HASH'}
if(Test-Path -LiteralPath (Join-Path $g2Base 'G2_ENTRY6_PROTECTED_DISPATCH_JOB_GATE_JOURNAL_V1.jsonl')){throw 'PREFLIGHT_ALREADY_ATTEMPTED'}
$g2Arguments=@'
-I -S -B -X utf8 -c "from _sha2 import sha256;p='D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_ENTRY6_PROTECTED_DISPATCH_JOB_GATE_V1.py.txt';f=open(p,'rb');b=f.read(6167);f.close();assert len(b)==6166 and sha256(b).hexdigest()=='0d15b43c717776c54e5e0be5024327dd8e4dc60293e8b2eb42409ab264839cb3';exec(compile(b,p,'exec'),{'__name__':'__main__','__file__':p})"
'@
$g2Child=Start-Process -FilePath 'C:\Program Files\Python314\python.exe' -ArgumentList $g2Arguments -Verb RunAs -WindowStyle Hidden -PassThru
try {$g2Child.WaitForExit();$g2Child.Refresh();if($g2Child.ExitCode -ne 0){throw ('PREFLIGHT_PROCESS_EXIT_'+$g2Child.ExitCode)}} finally {$g2Child.Dispose()}
