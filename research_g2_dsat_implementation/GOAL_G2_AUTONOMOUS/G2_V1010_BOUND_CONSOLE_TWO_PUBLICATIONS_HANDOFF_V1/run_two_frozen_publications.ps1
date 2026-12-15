$ErrorActionPreference='Stop'
Set-StrictMode -Version 3

if($PID -ne 14520 -or $PSVersionTable.PSEdition -cne 'Desktop' -or -not [Environment]::Is64BitProcess){
    throw 'V1010_BOUND_CONSOLE_REQUIRED'
}
$instance=[Diagnostics.Process]::GetCurrentProcess()
try {
    if($instance.StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617'){
        throw 'V1010_CONSOLE_INSTANCE_CHANGED'
    }
} finally { $instance.Dispose() }

function Read-V1010Pinned([string]$Path,[int]$Length,[string]$Digest) {
    $stream=[IO.File]::OpenRead($Path)
    try {
        if($Length -le 0 -or $Length -gt 32768 -or $stream.Length -ne $Length){throw 'V1010_PIN_LENGTH'}
        $bytes=[byte[]]::new($Length)
        $at=0
        while($at -lt $bytes.Length){
            $n=$stream.Read($bytes,$at,$bytes.Length-$at)
            if($n -le 0){throw 'V1010_PIN_SHORT_READ'}
            $at+=$n
        }
        $sha=[Security.Cryptography.SHA256]::Create()
        try {$actual=([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-','').ToLowerInvariant()}
        finally {$sha.Dispose()}
        if($actual -cne $Digest){throw 'V1010_PIN_SHA'}
        return [Text.UTF8Encoding]::new($false,$true).GetString($bytes)
    } finally {$stream.Dispose()}
}

$g2Root='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$releases=@(
    [pscustomobject]@{id='V973';directory='G2_V973_NATIVE_V971_SEVEN_OBJECT_PUBLICATION_V1';length=3081;sha256='5715007f8023e326cc32c3650362f66615a202c9ca75089f951a4ea7807c7968'},
    [pscustomobject]@{id='V998';directory='G2_V998_R47_R997_ONE_SOURCE_PROTECTED_PUBLICATION_V1';length=3015;sha256='050643df96c16f93e17d1b81646b3c36e585117a44dd1f6365f50be9de21a9da'}
)
$plans=foreach($release in $releases){
    $dir=Join-Path $g2Root $release.directory
    $package=Read-V1010Pinned (Join-Path $dir 'package.frozen.json') $release.length $release.sha256 | ConvertFrom-Json
    if($package.host.pid -ne $PID -or $package.host.created -cne '134413599898703617' -or
       $package.publication_attempts_remaining -ne 1 -or $package.maximum_publication_attempts -ne 1 -or
       $package.formal_native_starts -ne 0 -or $package.formal_dispatch_allowed){
        throw ($release.id + '_FROZEN_SCOPE')
    }
    $targets=if($release.id -eq 'V973'){@($package.protected_targets)}else{@($package.protected_target)}
    foreach($path in @($package.protected_exit)+@($targets)+@((Join-Path $dir 'publisher.outer.intent.json'),(Join-Path $dir 'publication.journal.jsonl'),(Join-Path $dir 'publication.actual.json'),(Join-Path $dir 'independent_readback.actual.json'))){
        if(Test-Path -LiteralPath $path){throw ($release.id + '_EXISTING_ATTEMPT_PRESERVED')}
    }
    if($package.wrapper.path -cne (Join-Path $dir 'publish_from_existing_console.ps1') -or
       $package.expected_site_success_marker -cne ($release.id + '_PUBLICATION_TERMINAL_EVIDENCE_READY')){
        throw ($release.id + '_FROZEN_ENTRY')
    }
    $source=Read-V1010Pinned $package.wrapper.path $package.wrapper.bytes $package.wrapper.sha256
    [pscustomobject]@{id=$release.id;sha=$package.wrapper.sha256;script=[ScriptBlock]::Create($source);
                      expected=$package.expected_site_success_marker}
}
foreach($plan in $plans){
    $results=@(& $plan.script -ExpectedWrapperSha256 $plan.sha)
    $results | Write-Output
    if($results -cnotcontains $plan.expected){throw ($plan.id + '_TERMINAL_EVIDENCE_PENDING')}
}
