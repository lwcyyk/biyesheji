$ErrorActionPreference='Stop'
Set-StrictMode -Version 3

if($PID -ne 14520 -or $PSVersionTable.PSEdition -cne 'Desktop' -or -not [Environment]::Is64BitProcess){
    throw 'V1325_BOUND_CONSOLE_REQUIRED'
}
$instance=[Diagnostics.Process]::GetCurrentProcess()
try {
    if($instance.StartTime.ToFileTimeUtc().ToString() -cne '134413599898703617'){
        throw 'V1325_CONSOLE_INSTANCE_CHANGED'
    }
} finally { $instance.Dispose() }

function Read-V1325Pinned([string]$Path,[int]$Length,[string]$Digest) {
    $stream=[IO.File]::OpenRead($Path)
    try {
        if($Length -le 0 -or $Length -gt 32768 -or $stream.Length -ne $Length){throw 'V1325_PIN_LENGTH'}
        $bytes=[byte[]]::new($Length)
        $at=0
        while($at -lt $bytes.Length){
            $n=$stream.Read($bytes,$at,$bytes.Length-$at)
            if($n -le 0){throw 'V1325_PIN_SHORT_READ'}
            $at+=$n
        }
        $sha=[Security.Cryptography.SHA256]::Create()
        try {$actual=([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-','').ToLowerInvariant()}
        finally {$sha.Dispose()}
        if($actual -cne $Digest){throw 'V1325_PIN_SHA'}
        return [Text.UTF8Encoding]::new($false,$true).GetString($bytes)
    } finally {$stream.Dispose()}
}

$g2Root='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$releases=@(
    [pscustomobject]@{id='V1324';directory='G2_V1324_NATIVE_CHECKPOINT_AND_BINDER_PUBLICATION_V1';length=6762;sha256='1b62f95e5251b61519b42734a62e88320c4d79f83d984dbd7bb1fe80690603b9';files=4},
    [pscustomobject]@{id='V1274';directory='G2_V1274_R47_R1266_PROTECTED_PAIR_PUBLICATION_V1';length=4185;sha256='f9548ae27b5f927c90959ba84a1dfd04d9ee69d1b0b3904653f2216db0fa498c';files=2}
)
function Get-V1325FrozenInputs {
    foreach($release in $releases){
        $dir=Join-Path $g2Root $release.directory
        $package=Read-V1325Pinned (Join-Path $dir 'package.frozen.json') $release.length $release.sha256 | ConvertFrom-Json
        if($package.host.pid -ne 14520 -or $package.host.created -cne '134413599898703617' -or
           $package.publication_attempts_remaining -ne 1 -or $package.maximum_publication_attempts -ne 1 -or
           $package.independent_readback_remaining -ne 1 -or $package.publication_starts -ne 0 -or
           $package.ordinary_preflight_attempts_remaining -ne 0 -or $package.automatic_retries -ne 0 -or
           $package.formal_native_starts -ne 0 -or $package.formal_native_remaining -ne 1 -or
           $package.formal_dispatch_allowed -or $package.state -cne 'AWAITING_BOUND_ADMIN_CONSOLE' -or
           $package.maximum_code_creations -ne $release.files -or $package.maximum_independent_exit_creations -ne 1){
            throw ($release.id + '_FROZEN_SCOPE')
        }
        $targets=@($package.protected_targets)
        if($targets.Count -ne $release.files){throw ($release.id + '_TARGETS')}
        $evidence=@('publisher.outer.intent.json','publication.journal.jsonl','publication.actual.json',
                    'publisher.stdout.raw','publisher.stderr.raw','independent_readback.actual.json')
        $receipts=@(foreach($leaf in $evidence){Join-Path $dir $leaf})
        foreach($path in @($package.protected_exit)+$targets+$receipts){
            if(Test-Path -LiteralPath $path){throw ($release.id + '_EXISTING_ATTEMPT_PRESERVED')}
        }
        if($package.wrapper.path -cne (Join-Path $dir 'publish_from_existing_console.ps1') -or
           $package.publisher.path -cne (Join-Path $dir 'publish_frozen.py') -or
           $package.inputs.path -cne (Join-Path $dir 'inputs.json') -or
           $package.ordinary_preflight.path -cne (Join-Path $dir 'ordinary_preflight.actual.json') -or
           $package.expected_site_success_marker -cne ($release.id + '_PUBLICATION_TERMINAL_EVIDENCE_READY')){
            throw ($release.id + '_FROZEN_ENTRY')
        }
        $null=Read-V1325Pinned $package.publisher.path $package.publisher.bytes $package.publisher.sha256
        $check=Read-V1325Pinned $package.ordinary_preflight.path $package.ordinary_preflight.bytes $package.ordinary_preflight.sha256 | ConvertFrom-Json
        $set=Read-V1325Pinned $package.inputs.path $package.inputs.bytes $package.inputs.sha256 | ConvertFrom-Json
        if($check.state -cne 'PASS_ORDINARY_PREPUBLICATION_SOURCE_ONLY' -or $check.protected_writes -ne 0 -or
           $set.entries.Count -ne $release.files -or $set.create_new_per_leaf -ne 1 -or $set.automatic_retries -ne 0){
           throw ($release.id + '_PREPARATION_MISMATCH')
        }
        for($i=0;$i -lt $release.files;$i++){
            $row=$set.entries[$i]
            if($row.desired_disposition -cne 'CREATE_NEW_ONLY' -or $row.protected_target -cne $targets[$i]){throw ($release.id + '_NOT_NEW')}
            $file=$row.frozen_source
            $s=[IO.File]::OpenRead($file.path)
            try {
                if($s.Length -ne $file.bytes -or $s.Length -lt 1 -or $s.Length -gt 131072 -or
                   (Get-FileHash -InputStream $s -Algorithm SHA256).Hash -ine $file.sha256){throw ($release.id + '_CANDIDATE_BYTES')}
            } finally { $s.Dispose() }
        }
        $source=Read-V1325Pinned $package.wrapper.path $package.wrapper.bytes $package.wrapper.sha256
        if($source.Length -gt 0 -and $source[0] -eq [char]0xfeff){$source=$source.Substring(1)}
        $tok=$null
        $bad=$null
        $null=[System.Management.Automation.Language.Parser]::ParseInput($source,[ref]$tok,[ref]$bad)
        if($bad.Count -ne 0){throw ($release.id + '_WRAPPER_PARSE')}
        [pscustomobject]@{id=$release.id;sha=$package.wrapper.sha256;source=$source;expected=$package.expected_site_success_marker}
    }
}
$frozen=@(Get-V1325FrozenInputs)
if($frozen.Count -ne 2 -or $frozen[0].id -cne 'V1324' -or $frozen[1].id -cne 'V1274'){throw 'V1325_SEQUENCE'}
$plans=foreach($item in $frozen){
    [pscustomobject]@{id=$item.id;sha=$item.sha;script=[ScriptBlock]::Create($item.source);expected=$item.expected}
}
foreach($plan in $plans){
    $results=@(& $plan.script -ExpectedWrapperSha256 $plan.sha)
    $results | Write-Output
    if($results -cnotcontains $plan.expected){throw ($plan.id + '_TERMINAL_EVIDENCE_PENDING')}
}
