$ErrorActionPreference = 'Stop'
$root = 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$dir = Join-Path $root 'G2_RAW_KEEPER_LOCKED_EOF_PROBE_BUILD_V1'
if (Test-Path -LiteralPath $dir) { throw 'FRESH_TEST_REQUIRED' }
$null = New-Item -ItemType Directory -Path $dir

Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;

public static class G2LockedEofProbeV1 {
    [DllImport("kernel32.dll", SetLastError=true)]
    static extern bool ReadFile(SafeFileHandle file, byte[] buffer, uint count, out uint read, IntPtr overlapped);
    [DllImport("kernel32.dll", SetLastError=true)]
    static extern bool SetFilePointerEx(SafeFileHandle file, long move, out long position, uint origin);
    [DllImport("kernel32.dll", SetLastError=true)]
    static extern bool GetFileInformationByHandleEx(SafeFileHandle file, int type, byte[] bytes, uint length);
    public sealed class Result {
        public int Win32;
        public uint Returned;
        public bool ApiReturnedTrue;
    }
    public static Result Read(SafeFileHandle file, long offset, uint count) {
        long position;
        if (!SetFilePointerEx(file, offset, out position, 0) || position != offset)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        byte[] buffer = new byte[count];
        uint transferred;
        bool ok = ReadFile(file, buffer, count, out transferred, IntPtr.Zero);
        int error = ok ? 0 : Marshal.GetLastWin32Error();
        return new Result {Win32=error,Returned=transferred,ApiReturnedTrue=ok};
    }
    public static string Id(SafeFileHandle file) {
        byte[] raw = new byte[24];
        if (!GetFileInformationByHandleEx(file, 18, raw, 24))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        return BitConverter.ToUInt64(raw, 0).ToString("x16") +
               Convert.ToHexString(raw.AsSpan(8, 16)).ToLowerInvariant();
    }
}
'@

$cases = @(
    [ordered]@{leaf='empty-cap-0.raw';length=0;cap=0},
    [ordered]@{leaf='empty-cap-64.raw';length=0;cap=64},
    [ordered]@{leaf='short-cap-64.raw';length=7;cap=64},
    [ordered]@{leaf='exact-cap-64.raw';length=64;cap=64}
)
$observed = @(foreach ($case in $cases) {
    $file = Join-Path $dir $case.leaf
    $guard = [IO.FileStream]::new($file, [IO.FileMode]::CreateNew, [IO.FileAccess]::ReadWrite,
                                 [IO.FileShare]::ReadWrite, 1, $false)
    try {
        $body = [byte[]]::new($case.length)
        [Array]::Fill[byte]($body, [byte]0x41)
        $guard.Write($body, 0, $body.Length)
        $guard.Flush($true)
        $guard.Lock($case.cap, 1)
        $reader = [IO.FileStream]::new($file, [IO.FileMode]::Open, [IO.FileAccess]::Read,
                                      [IO.FileShare]::ReadWrite, 1, $false)
        try {
            $id = [G2LockedEofProbeV1]::Id($guard.SafeFileHandle)
            if ([G2LockedEofProbeV1]::Id($reader.SafeFileHandle) -cne $id) { throw 'FILE_ID_MISMATCH' }
            $span = if ($case.length) {
                [G2LockedEofProbeV1]::Read($reader.SafeFileHandle, 0, [uint32]$case.length)
            } else { $null }
            $heldEof = [G2LockedEofProbeV1]::Read($reader.SafeFileHandle, $case.length, 1)
            $guard.Unlock($case.cap, 1)
            $releasedEof = [G2LockedEofProbeV1]::Read($reader.SafeFileHandle, $case.length, 1)
            [ordered]@{leaf=$case.leaf;id=$id;bytes=$case.length;cap=$case.cap;body_with_lock=$span;
                       EOF_with_lock=$heldEof;EOF_after_unlock=$releasedEof}
        } finally { $reader.Dispose() }
    } finally { $guard.Dispose() }
})
$observed | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $dir 'observed.json') -Encoding utf8NoBOM
$observed | ForEach-Object { $_ | ConvertTo-Json -Depth 4 -Compress }
