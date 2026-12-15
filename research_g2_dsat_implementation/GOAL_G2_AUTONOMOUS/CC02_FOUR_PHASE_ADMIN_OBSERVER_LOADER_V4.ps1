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
    $path=Join-Path $PSScriptRoot 'CC02_FOUR_PHASE_ADMIN_OBSERVER_V5.dll'
    $file=[IO.FileStream]::new($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
    try{
        $raw=[byte[]]::new(25601)
        if($file.Read($raw,0,$raw.Length) -ne 25600){throw 'OBSERVER_IMAGE_LENGTH'}
        $sha=[Security.Cryptography.SHA256]::Create()
        try{$seen=([BitConverter]::ToString($sha.ComputeHash($raw,0,25600))).Replace('-','').ToLowerInvariant()}
        finally{$sha.Dispose()}
        if($seen -cne 'f2037a97b0108fa2d19b712dcac195ffd72140a0b67cbadefef058ec30a1797b'){throw 'OBSERVER_IMAGE_SHA'}
        $image=[byte[]]::new(25600)
        [Buffer]::BlockCopy($raw,0,$image,0,$image.Length)
        $assembly=[Reflection.Assembly]::Load($image)
        if($assembly.ManifestModule.ModuleVersionId.ToString('D') -cne 'd777e396-506c-46af-b827-ccf5cba03e28'){throw 'OBSERVER_IMAGE_MVID'}
        return $assembly.GetType('CC02FourPhaseAdminObserverV5',$true)
    }finally{$file.Dispose()}
}

$observerType=Read-VerifiedObserver
$entry=$observerType.GetMethod('RunApproved')
$null=$entry.Invoke($null,[object[]]@(
    $ExpectedHostPid,$ExpectedHostCreated,
    '310941663a4166ea167c1b00000002000000000000000000',
    '310941663a4166eaa4581b00000002000000000000000000',
    $ApprovedPackageSha256
))
# The fixed binary receipt is the runtime report. LastResult remains available
# for a separate read-only acceptance inspection in this same console.
