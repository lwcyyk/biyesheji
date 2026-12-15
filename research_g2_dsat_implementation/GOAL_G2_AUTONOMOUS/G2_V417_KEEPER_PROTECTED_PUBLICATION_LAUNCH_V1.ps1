#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSCommandPath
$package = Join-Path $root 'G2_V417_KEEPER_PREFLIGHT_V1'
$journalPath = Join-Path $package 'publication.launch.jsonl'
$source = Join-Path $root 'G2_V417_KEEPER_PROTECTED_PUBLISH_V1.py'
$sourceDigest = 'e0bf69d285f8575f5ca8d0038f54f3f419e95226218691ce82ba168e603f5c95'
$python = 'C:\Program Files\Python314\python.exe'
$pythonDigest = '467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec'
if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant() -cne $sourceDigest -or
    (Get-FileHash -LiteralPath $python -Algorithm SHA256).Hash.ToLowerInvariant() -cne $pythonDigest) {
    throw 'PUBLICATION_SOURCE_CHANGED'
}
foreach ($path in @($journalPath, (Join-Path $package 'publication.slot.jsonl'), (Join-Path $package 'publication.actual.json'))) {
    if (Test-Path -LiteralPath $path) { throw 'PUBLICATION_SLOT_ALREADY_USED' }
}

if (-not ('G2V417KeeperPublicationObserver' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;
public static class G2V417KeeperPublicationObserver {
    [DllImport("kernel32.dll", SetLastError=true)]
    private static extern bool GetProcessTimes(SafeProcessHandle handle,
        out long created, out long exited, out long kernel, out long user);

    public static string[] Read(SafeProcessHandle handle) {
        long created, exited, kernel, user;
        if (!GetProcessTimes(handle, out created, out exited, out kernel, out user))
            throw new System.ComponentModel.Win32Exception(Marshal.GetLastWin32Error());
        return new string[] { created.ToString(), exited.ToString() };
    }
}
'@
}

$sourceB64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($source))
$loader = "import base64;from _sha2 import sha256;p=base64.b64decode('$sourceB64').decode();f=open(p,'rb');b=f.read(8655);f.close();assert len(b)==8654 and sha256(b).hexdigest()=='$sourceDigest';exec(compile(b,p,'exec'),{'__name__':'__main__','__file__':p})"
$arguments = '-I -S -B -u -X utf8 -c "' + $loader + '" --publish'
$journal = [IO.FileStream]::new($journalPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
function Write-PublicationEvent([System.Collections.IDictionary] $Event) {
    $eventBytes = [Text.UTF8Encoding]::new($false).GetBytes(($Event | ConvertTo-Json -Depth 8 -Compress) + [char]10)
    if ($journal.Position + $eventBytes.Length -gt 8192) { throw 'LAUNCH_RECORD_CAP' }
    $journal.Write($eventBytes, 0, $eventBytes.Length)
    $journal.Flush($true)
}

$child = $null
$status = 2
try {
    Write-PublicationEvent ([ordered]@{State='STANDARD_RUNAS_REQUESTED';Source=$sourceDigest;At=[DateTimeOffset]::Now.ToString('o')})
    $child = Start-Process -FilePath $python -ArgumentList $arguments -Verb RunAs -WindowStyle Hidden -PassThru
    $original = $child.SafeHandle
    $initial = [G2V417KeeperPublicationObserver]::Read($original)
    Write-PublicationEvent ([ordered]@{State='ORIGINAL_BOUND';Pid=$child.Id;Created=$initial[0];ExitedAtObservation=$initial[1]})
    $waitEpoch = [Diagnostics.Stopwatch]::StartNew()
    $late = $false
    while (-not $child.WaitForExit(1000)) {
        if (-not $late -and $waitEpoch.Elapsed.TotalSeconds -ge 150) {
            $late = $true
            Write-PublicationEvent ([ordered]@{State='WAIT_EXPIRED_ORIGINAL_RETAINED';Pid=$child.Id;NoRetry=$true})
        }
    }
    $final = [G2V417KeeperPublicationObserver]::Read($original)
    if ($final[0] -cne $initial[0] -or [int64]$final[1] -le [int64]$final[0]) { throw 'ORIGINAL_TERMINAL_UNKNOWN' }
    $status = $child.ExitCode
    Write-PublicationEvent ([ordered]@{State='TERMINAL';Pid=$child.Id;Created=$final[0];Exited=$final[1];Exit=$status;Late=$late})
    if ($late) { $status = 2 }
} catch {
    Write-PublicationEvent ([ordered]@{State='UNKNOWN_NO_RETRY';Type=$_.Exception.GetType().FullName;Message=$_.Exception.Message})
    throw
} finally {
    if ($null -ne $child) {
        $child.Dispose()
        Write-PublicationEvent ([ordered]@{State='ORIGINAL_DISPOSE_RETURNED'})
    }
    $journal.Dispose()
}
exit $status
