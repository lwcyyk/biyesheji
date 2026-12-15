#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$g2Base='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$g2Source=Join-Path $g2Base 'G2_PROTECTED_ENTRY8_LOAD_CENSUS_CAPTURE_V1.py.txt'
if((Get-FileHash -LiteralPath $g2Source -Algorithm SHA256).Hash.ToLowerInvariant() -cne '25a6fe933183d2a5a4eea81dbcffa78ced044865bc48b9d8743317bb506ce0b8'){throw 'SOURCE_HASH'}
if(Test-Path -LiteralPath (Join-Path $g2Base 'G2_PROTECTED_ENTRY8_LOAD_CENSUS_BUILD_V1\capture.jsonl')){throw 'CENSUS_ALREADY_ATTEMPTED'}
$g2Arguments=@'
-I -S -B -X utf8 -c "from _sha2 import sha256;p='D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_PROTECTED_ENTRY8_LOAD_CENSUS_CAPTURE_V1.py.txt';f=open(p,'rb');b=f.read(5672);f.close();assert len(b)==5671 and sha256(b).hexdigest()=='25a6fe933183d2a5a4eea81dbcffa78ced044865bc48b9d8743317bb506ce0b8';exec(compile(b,p,'exec'),{'__name__':'__main__','__file__':p})"
'@
$g2Child=Start-Process -FilePath 'C:\Program Files\Python314\python.exe' -ArgumentList $g2Arguments -Verb RunAs -WindowStyle Hidden -PassThru
try {$g2Child.WaitForExit();$g2Child.Refresh();if($g2Child.ExitCode -ne 0){throw ('CENSUS_PROCESS_EXIT_'+$g2Child.ExitCode)}} finally {$g2Child.Dispose()}
