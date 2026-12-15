$ErrorActionPreference = 'Stop'
$fixture = 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_EXTERNAL_RAW_KEEPER_BUILD_V4'
$dir = Join-Path $fixture 'restricted'
$target = Join-Path $fixture 'thread-path-probe.json'
if (Test-Path -LiteralPath $target) { throw 'PROBE_OUTPUT_ALREADY_EXISTS' }
$files = @(0..5 | ForEach-Object { Join-Path $dir "lane-$_.raw" })
foreach ($file in $files) {
    $entry = Get-Item -LiteralPath $file
    if ($entry.Length -ne 0 -or $entry.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'UNEXPECTED_COMPONENT_FILE'
    }
}
$before = @(@($dir) + $files | ForEach-Object { (Get-Acl -LiteralPath $_).Sddl })
Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Security.Principal;
using Microsoft.Win32.SafeHandles;

public static class G2RawKeeperPathProbeV1
{
    [StructLayout(LayoutKind.Sequential)] struct SidAndAttributes { public IntPtr Sid; public uint Attributes; }

    [DllImport("advapi32", SetLastError=true)]
    static extern bool OpenProcessToken(IntPtr process, uint desired, out SafeAccessTokenHandle token);
    [DllImport("advapi32", SetLastError=true, CharSet=CharSet.Unicode)]
    static extern bool ConvertStringSidToSidW(string text, out IntPtr sid);
    [DllImport("advapi32", SetLastError=true)]
    static extern bool CreateRestrictedToken(SafeAccessTokenHandle old, uint flags, uint disabled,
        IntPtr disabledSids, uint deleted, IntPtr deletedPrivileges, uint count,
        ref SidAndAttributes restrictions, out SafeAccessTokenHandle token);
    [DllImport("advapi32", SetLastError=true)]
    static extern bool IsTokenRestricted(SafeAccessTokenHandle token);
    [DllImport("kernel32")] static extern IntPtr LocalFree(IntPtr value);
    [DllImport("kernel32", SetLastError=true, CharSet=CharSet.Unicode)]
    static extern SafeFileHandle CreateFileW(string path, uint access, uint share, IntPtr security,
        uint disposition, uint flags, IntPtr template);

    public sealed class Row {
        public string Path;
        public bool Directory;
        public uint Access;
        public int Win32;
    }

    static Row Check(string path, bool directory, uint mask)
    {
        using (SafeFileHandle handle = CreateFileW(path, mask, 7, IntPtr.Zero, 3,
                 0x00200000U | (directory ? 0x02000000U : 0), IntPtr.Zero)) {
            return new Row { Path = path, Directory = directory, Access = mask,
                Win32 = handle.IsInvalid ? Marshal.GetLastWin32Error() : 0 };
        }
    }

    public static Row[] Run(string directory, string[] paths, uint flags)
    {
        uint[] files = { 0x80000000, 2, 4, 16, 256, 0x10000, 0x40000, 0x80000 };
        uint[] parent = { 0x80000000, 2, 4, 64, 0x10000, 0x40000, 0x80000 };
        SafeAccessTokenHandle caller, derived;
        IntPtr sid;

        if (!OpenProcessToken(new IntPtr(-1), 0xA, out caller))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        using (caller) {
            if (!ConvertStringSidToSidW("S-1-5-12", out sid))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            try {
                var restrictions = new SidAndAttributes { Sid = sid };
                if (!CreateRestrictedToken(caller, flags, 0, IntPtr.Zero, 0, IntPtr.Zero, 1, ref restrictions, out derived))
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                using (derived) {
                    if (!IsTokenRestricted(derived))
                        throw new InvalidOperationException("RESTRICTING_SID_LIST_MISSING");
                    return WindowsIdentity.RunImpersonated(derived, () => {
                        var result = new Row[parent.Length + files.Length * paths.Length];
                        int index = 0;
                        foreach (uint access in parent)
                            result[index++] = Check(directory, true, access);
                        foreach (string path in paths)
                            foreach (uint access in files)
                                result[index++] = Check(path, false, access);
                        return result;
                    });
                }
            } finally { LocalFree(sid); }
        }
    }
}
'@

$runs = @(9,1 | ForEach-Object {
    $flag = [uint32]$_
    [ordered]@{flags=$flag;rows=@([G2RawKeeperPathProbeV1]::Run($dir,$files,$flag))}
})
$after = @(@($dir) + $files | ForEach-Object { (Get-Acl -LiteralPath $_).Sddl })
if ((Compare-Object -ReferenceObject $before -DifferenceObject $after) -or
    @($files | ForEach-Object { (Get-Item -LiteralPath $_).Length } | Where-Object { $_ -ne 0 }).Count) {
    throw 'COMPONENT_EVIDENCE_CHANGED'
}
[ordered]@{scope='existing synthetic empty files; OPEN_EXISTING access probes only';runs=$runs;
            security_descriptors_before=$before;security_descriptors_after=$after;formal_Native_starts=0} |
    ConvertTo-Json -Depth 7 | Set-Content -LiteralPath $target -Encoding utf8NoBOM
$runs | ForEach-Object {
    [ordered]@{flags=$_.flags;total=$_.rows.Count;counts=@($_.rows | Group-Object Win32 |
             Select-Object Name,Count);unexpected=@($_.rows | Where-Object {
        ($_.Access -eq 0x80000000L -and $_.Win32 -ne 0) -or ($_.Access -ne 0x80000000L -and $_.Win32 -ne 5)
    })} | ConvertTo-Json -Depth 4 -Compress
}
