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
    $path=Join-Path $PSScriptRoot 'CC02_FOUR_PHASE_ADMIN_OBSERVER_V13.dll'
    $file=[IO.FileStream]::new($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
    try{
        $raw=[byte[]]::new(26625)
        if($file.Read($raw,0,$raw.Length) -ne 26624){throw 'OBSERVER_IMAGE_LENGTH'}
        $sha=[Security.Cryptography.SHA256]::Create()
        try{$seen=([BitConverter]::ToString($sha.ComputeHash($raw,0,26624))).Replace('-','').ToLowerInvariant()}
        finally{$sha.Dispose()}
        if($seen -cne '44ebec93e2faa0c35d375b1867721a56b74f2a6ac197d3ffaf8a2b7fe09528ea'){throw 'OBSERVER_IMAGE_SHA'}
        $image=[byte[]]::new(26624)
        [Buffer]::BlockCopy($raw,0,$image,0,$image.Length)
        $assembly=[Reflection.Assembly]::Load($image)
        if($assembly.ManifestModule.ModuleVersionId.ToString('D') -cne '49045592-366d-4e8d-b2f2-fc4385a0115f'){throw 'OBSERVER_IMAGE_MVID'}
        return $assembly.GetType('CC02FourPhaseAdminObserverV13',$true)
    }finally{$file.Dispose()}
}

$observerType=Read-VerifiedObserver
$entry=$observerType.GetMethod('RunApproved')
$null=$entry.Invoke($null,[object[]]@(
    $ExpectedHostPid,$ExpectedHostCreated,
    '310941663a4166eaae841b00000002000000000000000000',
    '310941663a4166eaa4581b00000002000000000000000000',
    $ApprovedPackageSha256
))
# The fixed binary receipt is the runtime report. LastResult remains available
# for a separate read-only acceptance inspection in this same console.
