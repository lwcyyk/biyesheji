#requires -Version 7.0
<#
Local administrator handoff. Prepare provisions only the named synthetic account
and six empty protected directories, then handles the approved seclogon start.
Readback is read-only. No probe, copy, logon, profile load, reboot, or cleanup.
V2 preparation scope 9bf340bd918b94e316280e1cc7f1b2af5a6c2c613d45120b728c1222ed9c7d6e
Service approval   ce672dc9d74c68d2944cd545b9a81aebc77d3f2d5d72568d84ca1e344fa684e9
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('Prepare','Readback')]
    [string] $Mode
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ordinarySid = 'S-1-5-21-3999791725-3004789629-844009965-1001'
$accountName = 'G2CC02SlotV1'
$parentPath = 'C:\ProgramData'
$rootPath = 'C:\ProgramData\G2-CC02-SlotQualification-V1'
$children = @('tool','staging','published','authority','verifier')
$parentPins = [ordered]@{
    'C:\' = 'b15eeaec8deaec5e05000000000005000000000000000000'
    'C:\ProgramData' = 'b15eeaec8deaec5eda010000000001000000000000000000'
}
$parentDescriptors = @{
    'C:\' = '9883229953ef0673df9d964decd6f2363795c46090c20a397a006c4ff7a8c6ea'
    'C:\ProgramData' = 'c0811643edc9703aa06642dfe053b7a0c3062cbaba03b6b169bde6962248f6a6'
}

$nativeSource = @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Cryptography;
using Microsoft.Win32.SafeHandles;
namespace CC02AdminV1 {
    public static class Native {
        [StructLayout(LayoutKind.Sequential)]
        struct SecurityAttributes {
            public int Length;
            public IntPtr Descriptor;
            public int Inherit;
        }
        [StructLayout(LayoutKind.Sequential)]
        struct Mapping { public uint Read, Write, Execute, All; }

        [DllImport("kernel32.dll", CharSet=CharSet.Unicode, ExactSpelling=true, SetLastError=true)]
        static extern SafeFileHandle CreateFileW(string name, uint access, uint share,
            IntPtr sa, uint disposition, uint flags, IntPtr template);
        [DllImport("kernel32.dll", CharSet=CharSet.Unicode, ExactSpelling=true, SetLastError=true)]
        static extern bool CreateDirectoryW(string name, ref SecurityAttributes sa);
        [DllImport("kernel32.dll", SetLastError=true)]
        static extern bool GetFileInformationByHandleEx(SafeFileHandle file, int kind,
            [Out] byte[] data, uint size);
        [DllImport("kernel32.dll", CharSet=CharSet.Unicode, ExactSpelling=true, SetLastError=true)]
        static extern uint GetFinalPathNameByHandleW(SafeFileHandle file,
            [Out] System.Text.StringBuilder name, uint size, uint flags);
        [DllImport("advapi32.dll", SetLastError=true)]
        static extern bool GetKernelObjectSecurity(SafeFileHandle file, uint requested,
            [Out] byte[] buffer, uint size, out uint used);
        [DllImport("advapi32.dll", SetLastError=true, EntryPoint="GetTokenInformation")]
        static extern bool GetTokenInt(IntPtr token, int kind, out int value, int size, out int used);
        [DllImport("advapi32.dll", SetLastError=true, EntryPoint="GetTokenInformation")]
        static extern bool GetTokenPointer(IntPtr token, int kind, out IntPtr value, int size, out int used);
        [DllImport("advapi32.dll", SetLastError=true)]
        static extern bool DuplicateToken(IntPtr token, int level, out SafeFileHandle duplicate);
        [DllImport("advapi32.dll", SetLastError=true)]
        static extern bool AccessCheck(byte[] descriptor, SafeFileHandle token, uint rights,
            ref Mapping mapping, [Out] byte[] privileges, ref uint size, out uint granted, out int allowed);
        [DllImport("netapi32.dll", CharSet=CharSet.Unicode, ExactSpelling=true)]
        static extern int NetUserGetLocalGroups(string server, string name, int level, int flags,
            out IntPtr buffer, int preferred, out int read, out int available);
        [DllImport("netapi32.dll")]
        static extern int NetApiBufferFree(IntPtr buffer);

        static string Hex(byte[] data, int start, int count) {
            return BitConverter.ToString(data, start, count).Replace("-", "").ToLowerInvariant();
        }
        public static SafeFileHandle PinDirectory(string path) {
            // No delete sharing. Pin the literal directory and reject reparse points in Read.
            var h = CreateFileW(path, 0x20080, 3, IntPtr.Zero, 3, 0x02200000, IntPtr.Zero);
            int error = Marshal.GetLastWin32Error();
            if (h.IsInvalid) { h.Dispose(); throw new Win32Exception(error); }
            return h;
        }
        public static void ExpectMissing(string path) {
            using (var h = CreateFileW(path, 0, 7, IntPtr.Zero, 3, 0x02200000, IntPtr.Zero)) {
                int error = Marshal.GetLastWin32Error();
                if (!h.IsInvalid) throw new Win32Exception(183);
                if (error != 2) throw new Win32Exception(error);
            }
        }
        public static void CreateDirectory(string path, byte[] descriptor) {
            var pin = GCHandle.Alloc(descriptor, GCHandleType.Pinned);
            try {
                var sa = new SecurityAttributes {
                    Length = Marshal.SizeOf(typeof(SecurityAttributes)),
                    Descriptor = pin.AddrOfPinnedObject(), Inherit = 0
                };
                if (!CreateDirectoryW(path, ref sa)) throw new Win32Exception(Marshal.GetLastWin32Error());
            } finally { pin.Free(); }
        }
        public sealed class DirectoryInfo {
            public string Path, VolumeHex, FileIdHex, DescriptorSha, Sddl, OwnerSid;
            public bool ProtectedDacl;
            public byte[] Descriptor;
        }
        public static DirectoryInfo Read(SafeFileHandle h, string expected) {
            byte[] id = new byte[24], tag = new byte[8];
            if (!GetFileInformationByHandleEx(h, 18, id, 24) || !GetFileInformationByHandleEx(h, 9, tag, 8))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            if ((BitConverter.ToUInt32(tag, 0) & 0x410) != 0x10)
                throw new InvalidOperationException("NOT_A_PLAIN_DIRECTORY");
            var final = new System.Text.StringBuilder(512);
            uint length = GetFinalPathNameByHandleW(h, final, 512, 0);
            if (length == 0) throw new Win32Exception(Marshal.GetLastWin32Error());
            if (length >= 512 || !String.Equals(final.ToString(), @"\\?\" + expected, StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("FINAL_DIRECTORY_PATH_MISMATCH");
            byte[] sd = new byte[4096];
            uint used;
            if (!GetKernelObjectSecurity(h, 7, sd, (uint)sd.Length, out used))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            if (used == 0 || used > sd.Length) throw new InvalidOperationException("SECURITY_DESCRIPTOR_LENGTH");
            Array.Resize(ref sd, (int)used);
            var raw = new RawSecurityDescriptor(sd, 0);
            if (raw.Owner == null || raw.DiscretionaryAcl == null)
                throw new InvalidOperationException("UNEXPECTED_NULL_OWNER_OR_DACL");
            using (var sha = SHA256.Create()) {
                return new DirectoryInfo {
                    Path=expected, VolumeHex=Hex(id,0,8), FileIdHex=Hex(id,8,16),
                    DescriptorSha=Hex(sha.ComputeHash(sd),0,32), Descriptor=sd,
                    OwnerSid=raw.Owner.Value,
                    Sddl=raw.GetSddlForm(AccessControlSections.Owner|AccessControlSections.Group|AccessControlSections.Access),
                    ProtectedDacl=(raw.ControlFlags & ControlFlags.DiscretionaryAclProtected) != 0
                };
            }
        }
        public static int ElevationType(IntPtr token) {
            int value, length;
            if (!GetTokenInt(token, 18, out value, 4, out length))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            return value;
        }
        public static int TokenType(IntPtr token) {
            int value, length;
            if (!GetTokenInt(token, 8, out value, 4, out length))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            return value;
        }
        public static SafeFileHandle LinkedToken(IntPtr token) {
            IntPtr value;
            int length;
            if (!GetTokenPointer(token, 19, out value, IntPtr.Size, out length))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            if (value == IntPtr.Zero || value == new IntPtr(-1))
                throw new InvalidOperationException("NO_LINKED_TOKEN");
            return new SafeFileHandle(value, true);
        }
        public static SafeFileHandle QueryAs(IntPtr token) {
            SafeFileHandle newToken;
            if (!DuplicateToken(token, 2, out newToken))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            return newToken;
        }
        public static bool Allows(byte[] sd, SafeFileHandle token, uint mask) {
            var map = new Mapping {Read=0x120089, Write=0x120116, Execute=0x1200a0, All=0x1f01ff};
            byte[] privileges = new byte[4096];
            uint length=(uint)privileges.Length, granted;
            int allowed;
            if (!AccessCheck(sd, token, mask, ref map, privileges, ref length, out granted, out allowed))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            return allowed != 0 && (granted & mask) == mask;
        }
        public static string[] LocalGroups(string name) {
            IntPtr buffer;
            int read, available;
            int err = NetUserGetLocalGroups(null, name, 0, 1, out buffer, 4096, out read, out available);
            try {
                if (err != 0) throw new Win32Exception(err);
                if (available != read || read < 0 || read > 256)
                    throw new InvalidOperationException("LOCAL_GROUP_READBACK_INCOMPLETE");
                var groups = new string[read];
                for (int i=0; i<read; ++i)
                    groups[i] = Marshal.PtrToStringUni(Marshal.ReadIntPtr(buffer, i * IntPtr.Size));
                return groups;
            } finally { if (buffer != IntPtr.Zero) NetApiBufferFree(buffer); }
        }
    }
}
'@

function Assert-Preparation([bool] $Condition, [string] $Code) {
    if (-not $Condition) { throw [InvalidOperationException]::new($Code) }
}

function Get-Account {
    # Enumerate local principals once per check. Absence is established only
    # after the read succeeds, and account creation still has an atomic name check.
    $matches = @(Get-LocalUser -ErrorAction Stop | Where-Object { $_.Name -ieq $accountName })
    Assert-Preparation ($matches.Count -le 1) 'ACCOUNT_NAME_NOT_UNIQUE'
    if ($matches.Count) { return $matches[0] }
}

function Account-Receipt($LocalUser) {
    Assert-Preparation ($null -ne $LocalUser -and $LocalUser.PrincipalSource.ToString() -eq 'Local') 'LOCAL_ACCOUNT_REQUIRED'
    $memberships = @([CC02AdminV1.Native]::LocalGroups($LocalUser.Name))
    $standardGroup = (Get-LocalGroup -SID ([Security.Principal.SecurityIdentifier]::new('S-1-5-32-545'))).Name
    $unexpected = @($memberships | Where-Object { $_ -ine $standardGroup })
    $sid = $LocalUser.SID.Value
    Assert-Preparation ($sid -ne $ordinarySid -and $sid -match '\AS-1-5-21-(?:[0-9]+-){3}[0-9]+\z') 'LOCAL_SID_SCOPE'
    $profileRoot = 'Registry::HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList'
    $profiles = @(Get-ChildItem -LiteralPath $profileRoot -ErrorAction Stop |
        Where-Object { $_.PSChildName -in @($sid, ($sid + '.bak')) })
    return [ordered]@{
        Name=$LocalUser.Name; SID=$sid; Enabled=[bool]$LocalUser.Enabled
        DirectAndIndirectLocalGroups=$memberships
        StandardByMembership=($unexpected.Count -eq 0); ProfileEntries=$profiles.Count
        LoginPolicyAndPrimaryToken='NOT_TESTED'
    }
}

function Service-Receipt {
    $s = Get-Service -Name seclogon -ErrorAction Stop
    return [ordered]@{
        Status=$s.Status.ToString(); StartType=$s.StartType.ToString()
        Requires=@($s.ServicesDependedOn | ForEach-Object Name)
        Dependents=@($s.DependentServices | ForEach-Object Name)
    }
}

function New-Descriptor([string] $Child, [string] $CustodianSid) {
    # Explicit, protected directory DACL. Object-only inheritance expresses
    # the approved role boundary for future leaves without creating any here.
    # No ordinary file-data ACE is inherited from staging.
    $custodian = switch ($Child) {
        'staging' { '0x001200e2' }
        'published' { '0x001200a2' }
        'authority' { '0x001200a2' }
        default { '0x001200a0' }
    }
    $sddl = 'O:BAG:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)' +
        "(A;;0x001200a0;;;$ordinarySid)(A;;$custodian;;;$CustodianSid)"
    if ($Child -ne 'root') {
        $sddl += '(A;OIIO;RC;;;OW)'
    }
    if ($Child -in @('tool','published','authority','verifier')) {
        $sddl += "(A;OIIO;0x00120089;;;$ordinarySid)"
    }
    if ($Child -in @('tool','published','verifier')) {
        $sddl += "(A;OIIO;0x00120089;;;$CustodianSid)"
    } elseif ($Child -in @('staging','authority')) {
        $sddl += "(A;OIIO;0x0012019f;;;$CustodianSid)"
    }
    $sd = [Security.AccessControl.RawSecurityDescriptor]::new($sddl)
    $data = [byte[]]::new($sd.BinaryLength)
    $sd.GetBinaryForm($data,0)
    return ,$data
}

function Dacl-Entries([byte[]] $Bytes) {
    $sd = [Security.AccessControl.RawSecurityDescriptor]::new($Bytes,0)
    foreach ($ace in $sd.DiscretionaryAcl) {
        Assert-Preparation ($ace -is [Security.AccessControl.CommonAce] -and -not $ace.IsCallback) 'UNEXPECTED_ACE_TYPE'
        '{0}|{1}|{2}|{3}' -f $ace.AceType,$ace.AceFlags,$ace.AccessMask,$ace.SecurityIdentifier.Value
    }
}

function Read-Directory([string] $Path, [bool] $Prepared, [string] $Key, [byte[]] $Expected) {
    $h = [CC02AdminV1.Native]::PinDirectory($Path)
    $held.Add($h)
    $native = [CC02AdminV1.Native]::Read($h,$Path)
    $row = [ordered]@{
        Path=$native.Path; VolumeRawHex=$native.VolumeHex; FileIdRawHex=$native.FileIdHex
        OwnerSid=$native.OwnerSid; ProtectedDacl=$native.ProtectedDacl; Reparse=$false
        DescriptorSha256=$native.DescriptorSha; Sddl=$native.Sddl
        OrdinaryEffective=[ordered]@{}
    }
    $result.Paths.Add($row)
    if ($Prepared) {
        Assert-Preparation ($native.VolumeHex -ceq 'b15eeaec8deaec5e' -and
            $native.ProtectedDacl -and $native.OwnerSid -in @('S-1-5-18','S-1-5-32-544')) 'PREPARED_VOLUME_OR_DESCRIPTOR_SCOPE'
        $actualDacl = @(Dacl-Entries $native.Descriptor | Sort-Object)
        $expectedDacl = @(Dacl-Entries $Expected | Sort-Object)
        $row.DaclMatchesPlan = ($actualDacl.Count -eq $expectedDacl.Count -and
            ($actualDacl -join '/') -ceq ($expectedDacl -join '/'))
        Assert-Preparation $row.DaclMatchesPlan 'PREPARED_DACL_DIFFERS'
        $row.CustodianDirectoryPlan = switch ($Key) {
            'staging' { 'TRAVERSE_METADATA_ADD_FILE_DELETE_CHILD' }
            'published' { 'TRAVERSE_METADATA_ADD_FILE' }
            'authority' { 'TRAVERSE_METADATA_ADD_FILE' }
            default { 'TRAVERSE_METADATA_ONLY' }
        }
        $row.CustodianEvidence = 'EXPLICIT_SID_ACE_ONLY_ACTUAL_TOKEN_NOT_OBSERVED'
    } else {
        Assert-Preparation (($native.VolumeHex+$native.FileIdHex) -ceq $parentPins[$Path] -and
            $native.DescriptorSha -ceq $parentDescriptors[$Path]) 'PARENT_ID_OR_DESCRIPTOR_CHANGED'
    }
    foreach ($right in $rights.GetEnumerator()) {
        $row.OrdinaryEffective[$right.Key] = [CC02AdminV1.Native]::Allows(
            $native.Descriptor,$ordinaryToken,[uint32]$right.Value)
    }
    foreach ($required in @('Traverse','ReadAttributes','ReadControl')) {
        Assert-Preparation $row.OrdinaryEffective[$required] "ORDINARY_REQUIRED_ACCESS_$required"
    }
    $denied = @('Delete','DeleteChild','WriteDac','WriteOwner')
    if ($Prepared) { $denied += @('AddFile','AddSubdirectory','WriteAttributes','WriteEA') }
    foreach ($required in $denied) {
        Assert-Preparation (-not $row.OrdinaryEffective[$required]) "ORDINARY_UNEXPECTED_ACCESS_$required"
    }
    return $row
}

$result = [ordered]@{
    Mode=$Mode; Status='UNKNOWN'; Step='SESSION'; Administrator=$null; Host=[Environment]::MachineName
    StartedUtc=[DateTime]::UtcNow.ToString('o'); EndedUtc=$null
    Account=$null; OrdinaryTokenEvidence=$null
    CreatedAccountSid=$null; CreatedDirectories=[Collections.Generic.List[string]]::new()
    Paths=[Collections.Generic.List[object]]::new()
    ServiceBefore=$null; ServiceAfter=$null; ServiceStartCalls=0
    ProbeExecuted=$false; ProtectedCopyPublished=$false
    Failure=$null
}
$rights = [ordered]@{
    Traverse=0x20; ReadAttributes=0x80; ReadControl=0x20000; AddFile=0x2; AddSubdirectory=0x4
    WriteEA=0x10; WriteAttributes=0x100; DeleteChild=0x40; Delete=0x10000
    WriteDac=0x40000; WriteOwner=0x80000
}
$held = [Collections.Generic.List[Microsoft.Win32.SafeHandles.SafeFileHandle]]::new()
$identity = $linked = $linkedIdentity = $ordinaryToken = $null

try {
    Assert-Preparation ($IsWindows -and [Environment]::Is64BitProcess) 'REQUIRES_WINDOWS_64_BIT'
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    $elevated = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    $result.Administrator = [ordered]@{ Name=$identity.Name; SID=$identity.User.Value; Elevated=$elevated }
    Assert-Preparation ($identity.User.Value -ceq $ordinarySid -and
        $identity.ImpersonationLevel -eq [Security.Principal.TokenImpersonationLevel]::None) 'SESSION_IDENTITY_SCOPE'
    if ($Mode -eq 'Prepare') {
        Assert-Preparation $elevated 'ELEVATED_POWERSHELL_REQUIRED'
    }
    # Readback runs elevated for the empty-directory enumeration and obtains the
    # real ordinary counterpart through the linked token without signing in.
    Assert-Preparation $elevated 'ELEVATED_READBACK_REQUIRED'
    if (-not ('CC02AdminV1.Native' -as [type])) {
        Add-Type -TypeDefinition $nativeSource -ErrorAction Stop
    } else {
        throw [InvalidOperationException]::new('FRESH_POWERSHELL_SESSION_REQUIRED')
    }
    $result.Step = 'ORDINARY_LINKED_TOKEN'
    Assert-Preparation ([CC02AdminV1.Native]::ElevationType($identity.Token) -eq 2) 'FULL_UAC_TOKEN_REQUIRED'
    $linked = [CC02AdminV1.Native]::LinkedToken($identity.Token)
    $ptr = $linked.DangerousGetHandle()
    $linkedIdentity = [Security.Principal.WindowsIdentity]::new($ptr)
    $linkedPrincipal = [Security.Principal.WindowsPrincipal]::new($linkedIdentity)
    Assert-Preparation ($linkedIdentity.User.Value -ceq $ordinarySid -and
        [CC02AdminV1.Native]::ElevationType($ptr) -eq 3 -and
        [CC02AdminV1.Native]::TokenType($ptr) -eq 1 -and
        -not $linkedPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) 'LINKED_TOKEN_NOT_ORDINARY'
    $ordinaryToken = [CC02AdminV1.Native]::QueryAs($ptr)
    $result.OrdinaryTokenEvidence = [ordered]@{
        Kind='ACTUAL_UAC_LINKED_LIMITED_PRIMARY_TOKEN'; SID=$ordinarySid
        Admin=$false; CheckUsesQueryImpersonationDuplicate=$true
    }

    $result.Step = 'PARENT_SCOPE'
    foreach ($p in $parentPins.Keys) { $null = Read-Directory $p $false '' $null }
    $result.Step = 'SERVICE_BASELINE'
    $result.ServiceBefore = Service-Receipt
    $initialAccount = Get-Account

    if ($Mode -eq 'Prepare') {
        $result.Step = 'COLLISION_PRECHECK'
        Assert-Preparation ($null -eq $initialAccount) 'ACCOUNT_ALREADY_EXISTS'
        [CC02AdminV1.Native]::ExpectMissing($rootPath)
        Assert-Preparation ($result.ServiceBefore.Status -eq 'Running' -or
            ($result.ServiceBefore.Status -eq 'Stopped' -and $result.ServiceBefore.StartType -eq 'Manual' -and
            $result.ServiceBefore.Requires.Count -eq 0 -and $result.ServiceBefore.Dependents.Count -eq 0)) 'SERVICE_BASELINE_CHANGED'

        $result.Step = 'CREATE_STANDARD_ACCOUNT'
        $password = Read-Host 'Enter the synthetic account password locally' -AsSecureString
        try {
            $newAccount = New-LocalUser -Name $accountName -Password $password -ErrorAction Stop
            $result.CreatedAccountSid = $newAccount.SID.Value
        } finally {
            if ($null -ne $password) { $password.Dispose() }
            Remove-Variable password -ErrorAction SilentlyContinue
        }
        $initialAccount = Get-Account
    }

    $result.Step = 'ACCOUNT_READBACK'
    $result.Account = Account-Receipt $initialAccount
    Assert-Preparation ($result.Account.Enabled -and $result.Account.StandardByMembership -and
        $result.Account.ProfileEntries -eq 0) 'ACCOUNT_STANDARD_OR_PROFILE_CHECK_FAILED'
    if ($Mode -eq 'Prepare') {
        Assert-Preparation ($result.Account.SID -ceq $result.CreatedAccountSid) 'ACCOUNT_ID_CHANGED'
    }

    foreach ($key in @('root') + $children) {
        $path = if ($key -eq 'root') { $rootPath } else { [IO.Path]::Combine($rootPath,$key) }
        $sd = New-Descriptor $key $result.Account.SID
        if ($Mode -eq 'Prepare') {
            $result.Step = "CREATE_DIRECTORY_$key"
            [CC02AdminV1.Native]::CreateDirectory($path,$sd)
            $result.CreatedDirectories.Add($path)
        }
        $result.Step = "DIRECTORY_READBACK_$key"
        $null = Read-Directory $path $true $key $sd
    }

    $result.Step = 'EMPTY_TREE_READBACK'
    $entries = @([IO.Directory]::EnumerateFileSystemEntries($rootPath))
    $names = @($entries | ForEach-Object { [IO.Path]::GetFileName($_) } | Sort-Object)
    Assert-Preparation ($names.Count -eq 5 -and
        ($names -join '/') -ceq (($children | Sort-Object) -join '/')) 'ROOT_HAS_UNEXPECTED_ENTRIES'
    foreach ($row in $result.Paths) {
        if ($row.Path -eq $rootPath) {
            $row.EmptyExceptFiveApprovedSubdirectories = $true
        } elseif ($row.Path.StartsWith($rootPath+'\',[StringComparison]::OrdinalIgnoreCase)) {
            $e = [IO.Directory]::EnumerateFileSystemEntries($row.Path).GetEnumerator()
            try { $row.Empty = -not $e.MoveNext() } finally { $e.Dispose() }
            Assert-Preparation $row.Empty 'APPROVED_SUBDIRECTORY_NOT_EMPTY'
        }
    }
    $result.Step = 'SECONDARY_LOGON'
    $currentService = Service-Receipt
    if ($Mode -eq 'Prepare' -and $currentService.Status -eq 'Stopped') {
        Assert-Preparation ($result.ServiceBefore.Status -eq 'Stopped' -and
            $currentService.StartType -eq 'Manual' -and $currentService.Requires.Count -eq 0 -and
            $currentService.Dependents.Count -eq 0) 'SERVICE_BASELINE_CHANGED'
        $result.ServiceStartCalls++
        Start-Service -Name seclogon -ErrorAction Stop
    }
    $result.ServiceAfter = Service-Receipt
    Assert-Preparation ($result.ServiceAfter.StartType -ceq $result.ServiceBefore.StartType) 'SERVICE_START_TYPE_CHANGED'
    Assert-Preparation ($result.ServiceAfter.Status -eq 'Running') 'SERVICE_RUNNING_NOT_CONFIRMED'
    $result.Step = 'DONE'
    $result.Status = if ($Mode -eq 'Prepare') { 'PREPARED' } else { 'READBACK_MATCHES' }
} catch {
    $ex = $_.Exception
    while ($null -ne $ex.InnerException) { $ex = $ex.InnerException }
    $reason = if ($ex.Message -cmatch '\A[A-Z][A-Z0-9_]{0,95}\z') { $ex.Message } else { $ex.GetType().FullName }
    $result.Failure = [ordered]@{
        Step=$result.Step; Reason=$reason; ErrorId=$_.FullyQualifiedErrorId
        HResult=$ex.HResult; NativeCode=$null
    }
    if ($ex -is [ComponentModel.Win32Exception]) { $result.Failure.NativeCode = $ex.NativeErrorCode }
    # Preserve the completed prefix and the observed effect of a possibly
    # dispatched service action. This read does not retry any mutation.
    if ($result.Step -eq 'SECONDARY_LOGON' -and $null -eq $result.ServiceAfter) {
        try { $result.ServiceAfter = Service-Receipt } catch { $result.ServiceAfter = 'UNKNOWN' }
    }
    $result.Status = 'STOPPED_PRESERVE_PREFIX'
} finally {
    $handles = $held.ToArray()
    [Array]::Reverse($handles)
    foreach ($h in $handles) { $h.Dispose() }
    foreach ($obj in @($ordinaryToken,$linkedIdentity,$linked,$identity)) {
        if ($null -ne $obj) { $obj.Dispose() }
    }
    $result.EndedUtc = [DateTime]::UtcNow.ToString('o')
    $result | ConvertTo-Json -Depth 8
}
if ($result.Status -eq 'STOPPED_PRESERVE_PREFIX') { exit 1 }
