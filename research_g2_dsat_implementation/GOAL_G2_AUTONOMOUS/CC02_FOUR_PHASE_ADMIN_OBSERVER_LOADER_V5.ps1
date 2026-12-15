#requires -Version 5.1
param(
    [Parameter(Mandatory=$true)][switch]$ExecuteFrozenRun,
    [Parameter(Mandatory=$true)][ValidateRange(1,2147483647)][int]$ExpectedHostPid,
    [Parameter(Mandatory=$true)][ValidateRange(1,9223372036854775807)][long]$ExpectedHostCreated,
    [Parameter(Mandatory=$true)][ValidatePattern('\A[0-9a-f]{64}\z')][string]$ApprovedPackageSha256
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if(-not $ExecuteFrozenRun -or $PSVersionTable.PSEdition -cne 'Desktop' -or
   -not [Environment]::Is64BitProcess -or $PID -ne $ExpectedHostPid){throw 'EXISTING_FRAMEWORK_CONSOLE_REQUIRED'}

function Read-VerifiedObserver {
    $path=Join-Path $PSScriptRoot 'CC02_FOUR_PHASE_ADMIN_OBSERVER_V6.dll'
    $file=[IO.FileStream]::new($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
    try{
        $raw=[byte[]]::new(25601)
        if($file.Read($raw,0,$raw.Length) -ne 25600){throw 'OBSERVER_IMAGE_LENGTH'}
        $sha=[Security.Cryptography.SHA256]::Create()
        try{$seen=([BitConverter]::ToString($sha.ComputeHash($raw,0,25600))).Replace('-','').ToLowerInvariant()}
        finally{$sha.Dispose()}
        if($seen -cne '86eb287caef68c8ed062ae31edcd0aac0f0cf4a54cb7397fc0965d271e7f0b17'){throw 'OBSERVER_IMAGE_SHA'}
        $image=[byte[]]::new(25600)
        [Buffer]::BlockCopy($raw,0,$image,0,$image.Length)
        $assembly=[Reflection.Assembly]::Load($image)
        if($assembly.ManifestModule.ModuleVersionId.ToString('D') -cne '412400f0-fdf9-46fd-b905-6fcb0e5cd4d8'){throw 'OBSERVER_IMAGE_MVID'}
        return $assembly.GetType('CC02FourPhaseAdminObserverV6',$true)
    }finally{$file.Dispose()}
}

$observerType=Read-VerifiedObserver
$entry=$observerType.GetMethod('RunApproved')
$null=$entry.Invoke($null,[object[]]@(
    $ExpectedHostPid,$ExpectedHostCreated,
    '310941663a4166ea947c1b00000002000000000000000000',
    '310941663a4166eaa4581b00000002000000000000000000',
    $ApprovedPackageSha256
))
# The fixed binary receipt is the runtime report. LastResult remains available
# for a separate read-only acceptance inspection in this same console.
