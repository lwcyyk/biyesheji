#requires -Version 7.0
# V12 separates the genuine ordinary desktop source from the elevated evidence supervisor.
# Run requires protocol HELLO 3 before credential access, process creation or slot effects.
# V11 integrates the exact existing WinCred provider and known pre-resume cleanup.
# Run HELLO code 2 requires the qualified successor supervisor. Admission keeps code 1.
# CC02_FOUR_PHASE_R2_SOURCE_REVISION=APPROVE (source and static checks)
# Scope SHA-256: 70efde109d4c42b4e978403e8a563dfd9fa98f11b7adf4d85b22d64dd1ebdd1d
# V9 preserves each evaluated folder pin as a three-element tuple.
# V7 preserves the WinCred target and admits the five 48-byte work
# control frames without authorizing ordinary writes in descriptor admission.
# V8 reports non-secret credential precondition failures and binds a one-run
# session-or-local credential persistence policy.
<#
CC02_SYNTHETIC_SLOT_EVIDENCE_R3_SOURCE_SCOPE=APPROVE
Scope SHA-256 003e2defdce7a8400c7164b78a93d9758c619da8be736c8224cef9f97b6f9a0f
V5 source-only revision for the first-failure R2 bound and pinned source digest.
A future execution decision must bind these exact sources and the live entry.
OrdinaryHost is the authenticated supervisor. Descriptor admission requires a separate actual approval.
Inherited baseline calculations below describe Runner V3.
Runner V3 source-only approval SHA-256 ab2c4159ff9ee776f0003838255355da86b4c8d63e979de35e003e2cb84d0440
CC02_SYNTHETIC_SLOT_LAUNCH_ENTRY_SOURCE=APPROVE
User message 01a1fcb8-31d6-7073-89d5-0188d8fe5cd8; turn 01a1fcb8-2f61-76f0-bb88-c683822e06ea. Scheduler blocked; this manual scope is static only.
CC02_SYNTHETIC_RUN_SOURCE_SCOPE=APPROVE (authoring and static checks only)
Scope SHA-256: 1b2adab979da0d755e141a04a87f184be70b5e1a7b34920c5f5398b9cc44a2bf
User message: 01a1fc5c-0968-7b90-92cc-20a88e8f1e44; turn: 01a1fc5c-071e-7473-9299-f8f863c30840
Preparation receipt: c480c6a8c095af9c4fcbd54bb42deb9d4955786af70b21c07ac21443b4b27a59
Scheduler: paused. Run and protected source publication are NOT AUTHORIZED by this record.

Future admission must independently authenticate the exact execution decision,
argument and source pins, approved ordinary host, credential interaction, and
external 60+60+30-second watchdog. A SHA argument is a binding, not authority.
Only run in a dedicated approved elevated PowerShell 7 host. The preselected
ordinary host supplies an actual same-user non-elevated primary token; an
Identification linked token does not qualify for a launch. Do not add privileges.
No profile, elevation, service changes, copy, OS restart, or second attempt.
If a synchronous native call is still pending at cutoff, the external
watchdog records UNKNOWN and owns the outstanding process/IO evidence.
Runner V3 preserves Runner V2 and the published probe. Normal explicit upper:
    Probe V3: 82+133+126+150 = 491.
    Outer: 84 startup + 124 phase/receipt + 9 remaining seals
    + 18 leaf conversion + 9 directory sync + 43 normal closes
    + 2 live privilege checks = 289.
    Total 780 <= 896. Fragmented reads stop with an explicit prefix.
    Outer normal read bound = 768930 + probeLength. A successful
    phase has empty stderr (one EOF read). At most the first failed
    phase can use all five stderr reads; stdout uses at most four
    reads in every phase. Requests are charged even for zero/short returns.
Tail explicit upper:
    Probe V3: 19+28+25+25 = 97.
    Outer: <=14 retained objects + journal + <=9 current operation
    closes + final journal write/flush + final console open/write/flush/
    dispose = 30. Budget reserves 31, keeping the suite <= 128.
    Any failed work prefix incurs only its charged operations and
    one failure/cleanup route. Already issued writes are never replayed.
Implicit OS/CLR operations remain the distinct V2 accounting scope.
Admission mode has no child launch and no filesystem writes. Its separate
static upper is 75 work calls, 103032 requested read bytes at the pinned
43764-byte probe, and at most 24 cleanup/console calls. Hard guards are
110 work calls, 131072 read bytes, 31 tail calls and 16384 console bytes.
R3: the frame owns 123749 bytes including the two-channel carry. Actual
ordinary and failed-stage overlaps still require qualification; local
allocation bounds are not a live measurement of the complete suite.
after.json is one write-once opened framed JSON Lines journal (including on
failure). Each line is flushed before any subsequent phase is admitted.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory,ParameterSetName='Run')][switch]$ExecuteApprovedRun,
    [Parameter(Mandatory,ParameterSetName='Admission')][switch]$DescribeAdmission,
    [Parameter(Mandatory,ParameterSetName='Admission')][ValidatePattern('\A[0-9a-f]{64}\z')][string]$AdmissionApprovalSha256,
    [Parameter(Mandatory,ParameterSetName='Admission')]
    [ValidateScript({ $_ -ceq 'G2/CC02/Descriptor/G2CC02SlotV1' })][string]$AdmissionCredentialTarget,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidatePattern('\A[0-9a-f]{64}\z')][string]$ExecutionApprovalSha256,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{64}\z')][string]$ProbeSha256,
    [Parameter(Mandatory)][ValidateRange(40427,65536)][int]$ProbeLength,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidatePattern('\A[0-9a-f]{64}\z')][string]$StagingSd,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidatePattern('\A[0-9a-f]{64}\z')][string]$PublishedSd,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidatePattern('\A[0-9a-f]{64}\z')][string]$ClaimSd,
    [Parameter(Mandatory)][ValidateRange(1,2147483647)][int]$OrdinaryHostPid,
    [Parameter(Mandatory)][ValidateRange(1,[long]::MaxValue)][long]$OrdinaryHostCreated,
    [Parameter(Mandatory)][ValidateLength(1,511)][string]$OrdinaryHostImage,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidateRange(1,2147483647)][int]$SupervisorPid,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidateRange(1,[long]::MaxValue)][long]$SupervisorCreated,
    [Parameter(Mandatory,ParameterSetName='Run')][ValidateLength(1,511)][string]$SupervisorImage,
    [Parameter(Mandatory,ParameterSetName='Run')][long]$SupervisorWorkDeadline,
    [Parameter(Mandatory,ParameterSetName='Run')][long]$SupervisorTailDeadline,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{32}\z')][string]$EvidenceId
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = 'C:\ProgramData\G2-CC02-SlotQualification-V1'
$image = 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
$imageSha = 'd8f182560210d43baaf767d482ad1dc1207372522e91413b9d5e515a875e552d'
$ordinarySid = 'S-1-5-21-3999791725-3004789629-844009965-1001'
$ownerSid = 'S-1-5-21-3999791725-3004789629-844009965-1008'
$names = @{
    tool = if ($DescribeAdmission) { 'tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V3.ps1' }
           else { 'tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V8.ps1' }
    stage = 'staging\SYN_A.raw'
    published = 'published\SYN_A.raw'
    claim = 'authority\SYN_A.claim'
    fresh = 'authority\SYN_B.claim'
    initial = 'verifier\initial.json'
    before = 'verifier\ordinary-before.json'
    writer = 'verifier\writer.json'
    restart = 'verifier\restart.json'
    after = 'verifier\after.json'
}
$folders = [ordered]@{
    volume = @('C:\','b15eeaec8deaec5e05000000000005000000000000000000','9883229953ef0673df9d964decd6f2363795c46090c20a397a006c4ff7a8c6ea')
    parent = @('C:\ProgramData','b15eeaec8deaec5eda010000000001000000000000000000','c0811643edc9703aa06642dfe053b7a0c3062cbaba03b6b169bde6962248f6a6')
    root = @($root,'b15eeaec8deaec5e69361a000000fc000000000000000000','786af9a43d981408c18dfbc7558f2ae01f3732016d4f6fa577f899f95ab66bf6')
    tool = @(($root+'\tool'),'b15eeaec8deaec5eb5792100000088000000000000000000','c84a705b33a658fb95e8db5aa7105c9725fbc4dcb3ac71e52c578a8d7235da23')
    staging = @(($root+'\staging'),'b15eeaec8deaec5e0483210000001b000000000000000000','3b480f9e1890d942ab98452f40f84b87cdc51e8a730003be05481d67751d7a87')
    published = @(($root+'\published'),'b15eeaec8deaec5e5d0322000000d3000000000000000000','97949a1bdbecf66ed389f55ded337f67a33d280b357361b94086b4443aa78a95')
    authority = @(($root+'\authority'),'b15eeaec8deaec5e5f5a22000000bb010000000000000000','cb8548511dd94ab06c915ae0fd3630982bc311c3b657040a21dec78d9df15834')
    verifier = @(($root+'\verifier'),'b15eeaec8deaec5e587422000000a3010000000000000000','c84a705b33a658fb95e8db5aa7105c9725fbc4dcb3ac71e52c578a8d7235da23')
}
$utf8 = [Text.UTF8Encoding]::new($false,$true)
$fixture = [byte[]] @(83,89,78,45,65,33,10)
$recordSddl = 'O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;FR;;;'+$ordinarySid+')(A;;FR;;;'+$ownerSid+')'

$nativeSource = @'
using System;
using System.Collections.Generic;
using System.Buffers.Binary;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.IO.Pipes;
using System.Runtime.InteropServices;
using System.Security;
using System.Security.AccessControl;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using Microsoft.Win32.SafeHandles;

namespace CC02SyntheticRunner {
    public sealed class Budget {
        readonly object gate = new object();
        readonly int readCap;
        readonly bool admission;
        internal bool AdmissionOnly => admission;
        bool workAborted;
        bool preResumeCleanup;
        public long Deadline;
        public long TailDeadline;
        public int Calls, Reads, Writes, TailCalls, TailReads, TailWrites;
        public int Starts, DaclCalls;
        public long CredentialObservedPersistence { get; internal set; } = -1;
        public const string CredentialPersistencePolicy = "SESSION_OR_LOCAL_MACHINE_SAME_WORKER";
        public Budget(int probeLength,bool admissionOnly=false) {
            // V2 byte ceiling 2,698,313 at 40,427 source bytes; V3 keeps
            // every file byte, avoids 134 x 1024 AccessCheck buffers and
            // charges four 512-byte current identity queries.
            admission=admissionOnly;
            // Four-phase probes use 43 narrow descriptor requests and 37 combined file queries.
            int probeReads=2563145 + 4 * (probeLength - 40427) + 4 * 1080 - 43 * (4096 - 320) + 37 * (400 - 32) - 23 * 896 - 14 * 632 + 16 - 4 * 495616;
            readCap = admission?131072:3670016 - probeReads - 4096;
            Deadline = TailDeadline = long.MaxValue;
        }
        public void StartWork(long start) {
            if (Deadline!=long.MaxValue) throw new InvalidOperationException("CLOCK_ALREADY_ADMITTED");
            Deadline=start+(admission?30:60)*Stopwatch.Frequency;
            TailDeadline=start+(admission?45:150)*Stopwatch.Frequency;
        }
        internal const int ControlFrameBytes = 48;
        const int AdmissionWorkControlBytes = 5 * ControlFrameBytes;

        public void Charge(int calls=1, int read=0, int write=0, bool tail=false) =>
            ChargeCore(calls,read,write,tail,false);

        // Evidence.Note is the sole caller with access to the reserved
        // fixed-size control-frame writer. Ordinary admission writes stay zero.
        internal void ChargeControlFrame(bool tail) =>
            ChargeCore(1,0,ControlFrameBytes,tail,true);

        void ChargeCore(int calls,int read,int write,bool tail,bool controlFrame) {
            lock (gate) {
                if (!tail && workAborted) throw new InvalidOperationException("WORK_PREFIX_STOPPED");
                if (Stopwatch.GetTimestamp() >= (tail ? TailDeadline : Deadline))
                    throw new TimeoutException("ADMISSION_DEADLINE");
                if (tail) {
                    // Admission has one final 48-byte ACK and at most two
                    // independent control writes, in addition to its report.
                    if (TailCalls+calls>(admission?32:preResumeCleanup?34:29) || TailReads+read>(admission?48:131072) ||
                        TailWrites+write>(admission?16480:131072))
                        throw new InvalidOperationException("OUTER_TAIL_BUDGET");
                    TailCalls+=calls; TailReads+=read; TailWrites+=write;
                } else {
                    // Explicit run-wide normal cap; reserve 64 KiB for probe
                    // writers outside this supervisor's 320 KiB write cap.
                    int workWriteCap=admission?(controlFrame?AdmissionWorkControlBytes:0):327680;
                    if (Calls+calls>(admission?111:310) || Reads+read>readCap ||
                        (write>0 && Writes+write>workWriteCap))
                        throw new InvalidOperationException("OUTER_WORK_BUDGET");
                    Calls+=calls; Reads+=read; Writes+=write;
                }
            }
        }
        public void AbortWork() { lock(gate) {workAborted=true;} }
        internal void EnterPreResumeCleanup() {
            lock(gate) {
                if(admission || !workAborted) throw new InvalidOperationException("PRE_RESUME_CLEANUP_SCOPE");
                preResumeCleanup=true;
            }
        }
        internal uint PreResumeWait() {
            long ticks=TailDeadline-Stopwatch.GetTimestamp();
            if(ticks<=0) throw new TimeoutException("PRE_RESUME_CLEANUP_LATE");
            return (uint)Math.Min(3000,Math.Max(1,ticks*1000/Stopwatch.Frequency));
        }
        public uint Remaining() {
            long ticks=Deadline-Stopwatch.GetTimestamp();
            if (ticks<=0) throw new TimeoutException("WORK_TIMEOUT");
            return (uint)Math.Min(120000,Math.Max(1,ticks*1000/Stopwatch.Frequency));
        }
    }

    public static class Native {
        public const string Root = @"C:\ProgramData\G2-CC02-SlotQualification-V1";
        public const string Published = Root + @"\published\SYN_A.raw";
        const string DesktopImage=@"C:\Windows\explorer.exe";
        const string OrdinarySid="S-1-5-21-3999791725-3004789629-844009965-1001";
        const string CustodianSid="S-1-5-21-3999791725-3004789629-844009965-1008";
        const uint FileReadAttributes=0x80, ReadControl=0x20000;
        const uint NoReparse=0x00200000, BackupSemantics=0x02000000;
        const uint GenericWrite=0x40000000;
        [StructLayout(LayoutKind.Sequential)]
        struct SA { public int Length; public IntPtr Descriptor; public int Inherit; }
        [StructLayout(LayoutKind.Sequential,CharSet=CharSet.Unicode)]
        struct Startup {
            public int Size;
            public string Reserved, Desktop, Title;
            public uint X,Y,XSize,YSize,XChars,YChars,Fill,Flags;
            public ushort Show,Reserved2Size;
            public IntPtr Reserved2,StdIn,StdOut,StdErr;
        }
        [StructLayout(LayoutKind.Sequential)]
        struct StartupEx { public Startup Base; public IntPtr Attributes; }
        [StructLayout(LayoutKind.Sequential)]
        struct ProcessInfo { public IntPtr Process,Thread; public int Pid,Tid; }
        [StructLayout(LayoutKind.Sequential)]
        struct Mapping { public uint Read,Write,Execute,All; }

        [DllImport("kernel32.dll", CharSet=CharSet.Unicode, ExactSpelling=true, SetLastError=true)]
        static extern SafeFileHandle CreateFileW(string path,uint access,uint share,IntPtr security,uint mode,uint flags,IntPtr template);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool CloseHandle(IntPtr handle);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool CreatePipe(out SafeFileHandle read,out SafeFileHandle write,IntPtr sa,uint size);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool SetHandleInformation(SafeFileHandle h,uint mask,uint value);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool ReadFile(SafeFileHandle h,IntPtr buffer,uint count,out int received,IntPtr overlapped);
        [DllImport("kernel32.dll",SetLastError=true)] static extern SafeFileHandle OpenProcess(uint access,bool inherit,int pid);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetProcessTimes(SafeFileHandle h,out long created,out long exited,out long kernel,out long user);
        [DllImport("kernel32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)]
        static extern bool QueryFullProcessImageNameW(SafeFileHandle h,uint flags,StringBuilder name,ref int size);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool GetFileInformationByHandleEx(SafeFileHandle h,int kind,[Out]byte[] info,uint size);
        [StructLayout(LayoutKind.Sequential)]
        struct IoStatusBlock { public IntPtr StatusOrPointer; public UIntPtr Information; }
        [DllImport("ntdll.dll",ExactSpelling=true)]
        static extern int NtQueryInformationFile(SafeFileHandle h,out IoStatusBlock io,[Out]byte[] info,uint size,int kind);
        [DllImport("kernel32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)]
        static extern uint GetFinalPathNameByHandleW(SafeFileHandle h,[Out]StringBuilder name,uint size,uint flags);
        [DllImport("kernel32.dll",SetLastError=true)] static extern uint ResumeThread(SafeFileHandle thread);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool TerminateProcess(SafeFileHandle process,uint code);
        [DllImport("kernel32.dll",SetLastError=true)] static extern uint WaitForSingleObject(SafeFileHandle h,uint ms);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetExitCodeProcess(SafeFileHandle h,out uint code);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool FlushFileBuffers(SafeFileHandle file);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern bool OpenProcessToken(SafeFileHandle process,uint access,out SafeFileHandle token);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern bool DuplicateTokenEx(SafeFileHandle token,uint access,IntPtr sa,int level,int type,out SafeFileHandle duplicate);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern bool GetTokenInformation(SafeFileHandle token,int kind,out int value,int size,out int used);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern bool GetKernelObjectSecurity(SafeFileHandle file,uint requested,[Out]byte[] info,uint size,out uint used);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern uint SetSecurityInfo(SafeFileHandle handle,int objectType,uint info,IntPtr owner,IntPtr group,IntPtr dacl,IntPtr sacl);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern bool AccessCheck(byte[] descriptor,SafeFileHandle token,uint rights,ref Mapping mapping,
            [Out]byte[] privileges,ref uint size,out uint granted,out int allowed);
        [DllImport("advapi32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)]
        static extern bool CreateProcessWithLogonW(string user,string domain,IntPtr password,uint logonFlags,
            string image,StringBuilder cmd,uint flags,IntPtr environment,string directory,ref Startup si,out ProcessInfo pi);
        [DllImport("kernel32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)]
        static extern bool CreateProcessW(string image,StringBuilder cmd,IntPtr processAttributes,IntPtr threadAttributes,
            bool inherit,uint flags,IntPtr environment,string directory,ref StartupEx si,out ProcessInfo pi);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool InitializeProcThreadAttributeList(IntPtr list,int count,int flags,ref UIntPtr size);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool UpdateProcThreadAttribute(IntPtr list,int flags,UIntPtr key,IntPtr value,UIntPtr size,IntPtr previous,IntPtr returned);
        [DllImport("kernel32.dll")]
        static extern void DeleteProcThreadAttributeList(IntPtr list);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool IsProcessInJob(SafeFileHandle process,IntPtr job,out bool member);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool GetNamedPipeClientProcessId(SafePipeHandle pipe,out uint pid);
        [StructLayout(LayoutKind.Sequential)] struct Luid {public uint Low;public int High;}
        [StructLayout(LayoutKind.Sequential)] struct PrivSet {public uint Count,Control;public Luid Privilege;public uint Attributes;}
        [DllImport("advapi32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)]
        static extern bool LookupPrivilegeValueW(string system,string name,out Luid value);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern bool PrivilegeCheck(IntPtr token,ref PrivSet requested,out int result);
        public static void RequireImpersonate(Budget b,IntPtr token) {
            Luid value;b.Charge(read:8);
            Win(LookupPrivilegeValueW(null,"SeImpersonatePrivilege",out value));
            int result;var set=new PrivSet {Count=1,Control=1,Privilege=value,Attributes=2};
            b.Charge(read:20);
            Win(PrivilegeCheck(token,ref set,out result));
            Need(result!=0,"IMPERSONATE_PRIVILEGE_DISABLED");
        }
        static void Need(bool value,string reason) { if (!value) throw new InvalidOperationException(reason); }
        static void Win(bool ok) { if (!ok) throw new Win32Exception(Marshal.GetLastWin32Error()); }
        public static string Sha(byte[] b) { return Convert.ToHexString(SHA256.HashData(b)).ToLowerInvariant(); }

        public sealed class ObjectFacts {
            public string Id, Sd;
            public byte[] Descriptor;
            public long Length;
        }
        static SafeFileHandle Open(Budget b,string path,uint access,uint share,bool directory,
                                  uint mode=3,byte[] descriptor=null) {
            IntPtr ps=IntPtr.Zero;
            GCHandle pin=default(GCHandle);
            try {
                if (descriptor!=null) {
                    pin=GCHandle.Alloc(descriptor,GCHandleType.Pinned);
                    var sa=new SA {Length=Marshal.SizeOf<SA>(),Descriptor=pin.AddrOfPinnedObject()};
                    ps=Marshal.AllocHGlobal(sa.Length);
                    Marshal.StructureToPtr(sa,ps,false);
                }
                b.Charge();
                var h=CreateFileW(path,access,share,ps,mode,NoReparse|(directory?BackupSemantics:0),IntPtr.Zero);
                int e=Marshal.GetLastWin32Error();
                if (h.IsInvalid) { h.Dispose(); throw new Win32Exception(e); }
                return h;
            } finally {
                if (ps!=IntPtr.Zero) Marshal.FreeHGlobal(ps);
                if (pin.IsAllocated) pin.Free();
            }
        }
        public static void Close(Budget b,IDisposable value,bool tail=false) {
            if (value==null) return;
            if (value is SafeFileHandle h) {
                if (h.IsInvalid || h.IsClosed) { h.Dispose(); return; }
                b.Charge(tail:tail);
                var raw=h.DangerousGetHandle();
                // Mark ownership transferred to the single explicit native
                // close attempt before dispatch. Never retry a failed close.
                h.SetHandleAsInvalid();
                Win(CloseHandle(raw));
            } else {
                b.Charge(tail:tail);
                value.Dispose();
            }
        }
        static uint Attr(Budget b,SafeFileHandle h) {
            var tag=new byte[8];
            b.Charge(read:tag.Length);
            Win(GetFileInformationByHandleEx(h,9,tag,8));
            return BitConverter.ToUInt32(tag,0);
        }
        static void CheckName(Budget b,SafeFileHandle h,string path) {
            var resolved=new StringBuilder(512);
            b.Charge(read:1024);
            uint count=GetFinalPathNameByHandleW(h,resolved,512,0);
            Need(count>0 && count<512 && String.Equals(resolved.ToString(),@"\\?\"+path,StringComparison.OrdinalIgnoreCase),"HANDLE_PATH");
        }
        static byte[] Descriptor(Budget b,SafeFileHandle h) {
            byte[] sd=new byte[b.AdmissionOnly?4096:320]; uint used;
            b.Charge(read:sd.Length);
            Win(GetKernelObjectSecurity(h,7,sd,(uint)sd.Length,out used));
            Need(used>0 && used<=sd.Length,"DESCRIPTOR_BOUND");
            Array.Resize(ref sd,(int)used);
            return sd;
        }
        static string FileId(Budget b,SafeFileHandle h) {
            var id=new byte[24];
            b.Charge(read:id.Length);
            Win(GetFileInformationByHandleEx(h,18,id,24));
            return Convert.ToHexString(id).ToLowerInvariant();
        }
        static byte[] FileAll(Budget b,SafeFileHandle h,bool directory=false) {
            var data=new byte[384];
            b.Charge(read:data.Length + 16); // Includes the 64-bit IO_STATUS_BLOCK.
            int status=NtQueryInformationFile(h,out var io,data,(uint)data.Length,18);
            ulong used=io.Information.ToUInt64();
            Need(status==0 && used>=100 && used<=(ulong)data.Length,"FILE_ALL_INFORMATION_UNKNOWN");
            uint nameBytes=BitConverter.ToUInt32(data,96);
            Need(nameBytes>0 && (nameBytes&1)==0 && nameBytes<=used-100 && data[61]==(directory?1:0),
                "FILE_ALL_INFORMATION_UNUSABLE");
            return data;
        }
        public static ObjectFacts Facts(Budget b,SafeFileHandle h,string path,bool directory,bool security=true,
                                        bool singleLink=true,bool verifyNameAndType=true) {
            byte[] standard=null;
            int standardOffset=0;
            if (verifyNameAndType) {
                uint attributes;
                if (directory || b.AdmissionOnly) {
                    attributes=Attr(b,h);
                } else {
                    standard=FileAll(b,h);
                    standardOffset=40;
                    attributes=BitConverter.ToUInt32(standard,32);
                }
                Need((attributes&0x410)==(directory?0x10u:0u),"OBJECT_KIND_OR_REPARSE");
                CheckName(b,h,path);
            }
            var f=new ObjectFacts {Id=FileId(b,h)};
            if (!directory) {
                if (standard==null) {
                    standard=new byte[24]; b.Charge(read:standard.Length);
                    Win(GetFileInformationByHandleEx(h,1,standard,24));
                }
                Need(standard[standardOffset+20]==0 &&
                    (!singleLink || BitConverter.ToUInt32(standard,standardOffset+16)==1),"FILE_LINK_OR_DELETE_PENDING");
                f.Length=BitConverter.ToInt64(standard,standardOffset+8);
            }
            if (security) {f.Descriptor=Descriptor(b,h); f.Sd=Sha(f.Descriptor);}
            return f;
        }
        public static SafeFileHandle PinFolder(Budget b,string path,string id,string sd,bool maySync) {
            var h=Open(b,path,ReadControl|FileReadAttributes|(maySync?GenericWrite:0),3,true);
            try {
                if(b.AdmissionOnly||path==@"C:\") {
                    var f=Facts(b,h,path,true);
                    Need(f.Id==id&&f.Sd==sd,"FOLDER_ID_OR_DACL");
                } else {
                    var all=FileAll(b,h,true);
                    Need((BitConverter.ToUInt32(all,32)&0x410)==0x10&&all[60]==0&&
                        path.StartsWith(@"C:\",StringComparison.OrdinalIgnoreCase),"DIRECTORY_VOLUME_NAME_SCOPE");
                    int count=(int)BitConverter.ToUInt32(all,96);
                    string name=Encoding.Unicode.GetString(all,100,count);
                    Need(String.Equals(name,path.Substring(2),StringComparison.OrdinalIgnoreCase)&&
                        FileId(b,h)==id&&Sha(Descriptor(b,h))==sd,"FOLDER_VOLUME_NAME_ID_OR_DACL");
                }
                return h;
            } catch {Close(b,h,tail:true);throw;}
        }
        static FileStream OpenAsStream(SafeFileHandle h,FileAccess mode) {
            return new FileStream(h,mode,1,false);
        }
        static string HashBody(Budget b,FileStream stream,int length) {
            var data=new byte[Math.Min(65536,Math.Max(1,length))];
            using var sha=IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
            int total=0;
            while(total<length) {
                int ask=Math.Min(data.Length,length-total);
                b.Charge(read:ask);
                int got=stream.Read(data,0,ask);
                Need(got==ask,"SHORT_READ");
                sha.AppendData(data,0,got); total+=got;
            }
            return Convert.ToHexString(sha.GetHashAndReset()).ToLowerInvariant();
        }
        public static FileStream PinFile(Budget b,string path,int length,string sha,bool image) =>
            PinFile(b,path,length,sha,image,out _);
        public static FileStream PinFile(Budget b,string path,int length,string sha,bool image,out string id) {
            var h=Open(b,path,ReadControl|FileReadAttributes|1,1,false);
            FileStream stream=null;
            try {
                var facts=Facts(b,h,path,false,false,!image);
                Need(facts.Length==length,"PINNED_LENGTH");
                id=facts.Id;
                stream=OpenAsStream(h,FileAccess.Read);
                Need(HashBody(b,stream,length)==sha,"PINNED_DIGEST");
                return stream;
            } catch {if(stream!=null) Close(b,stream,tail:true); else Close(b,h,tail:true);throw;}
        }
        public static void RequireMissing(Budget b,string path) {
            b.Charge();
            var h=CreateFileW(path,0,7,IntPtr.Zero,3,NoReparse|BackupSemantics,IntPtr.Zero);
            int e=Marshal.GetLastWin32Error();
            if (!h.IsInvalid) {Close(b,h,tail:true);throw new InvalidOperationException("PREPARED_NAME_IN_USE");}
            h.Dispose();
            if (e!=2) throw new Win32Exception(e);
        }
        static byte[] Sddl(string text) {
            var sd=new RawSecurityDescriptor(text);
            byte[] actual=new byte[sd.BinaryLength]; sd.GetBinaryForm(actual,0); return actual;
        }
        public static FileStream NewRecord(Budget b,string path,string sddl,bool supervisorRead=false) {
            uint share=supervisorRead?1u:0u;
            var h=Open(b,path,GenericWrite|ReadControl|FileReadAttributes,share,false,1,Sddl(sddl));
            try { return OpenAsStream(h,FileAccess.Write); }
            catch { Close(b,h,tail:true); throw; }
        }
        public static void WriteRecordPrefix(Budget b,FileStream stream,byte[] bytes,int count,bool tail=false) {
            Need(count>=0 && count<=bytes.Length,"RECORD_PREFIX_LENGTH");
            b.Charge(write:count,tail:tail); stream.Write(bytes,0,count);
            b.Charge(tail:tail); stream.Flush(true);
            if (Stopwatch.GetTimestamp()>=(tail?b.TailDeadline:b.Deadline))
                throw new TimeoutException("RECORD_FLUSH_LATE");
        }
        public static void WriteRecord(Budget b,FileStream stream,byte[] bytes,bool tail=false) {
            WriteRecordPrefix(b,stream,bytes,bytes.Length,tail);
        }
        public static string ShaPrefix(byte[] bytes,int count) {
            return Convert.ToHexString(SHA256.HashData(bytes.AsSpan(0,count))).ToLowerInvariant();
        }
        static int TokenInt(Budget b,SafeFileHandle h,int kind) {
            int x,used; b.Charge(read:4); Win(GetTokenInformation(h,kind,out x,4,out used)); return x;
        }
        static void CheckPrimary(Budget b,SafeFileHandle token,string expectedSid,bool elevated=false) {
            b.Charge(read:512);
            using var who=new WindowsIdentity(token.DangerousGetHandle());
            var principal=new WindowsPrincipal(who);
            Need(who.User.Value==expectedSid && principal.IsInRole(WindowsBuiltInRole.Administrator)==elevated &&
                TokenInt(b,token,8)==1 && TokenInt(b,token,20)==(elevated?1:0),"PRIMARY_TOKEN_SCOPE");
        }
        static string ImageName(Budget b,SafeFileHandle process) {
            var name=new StringBuilder(512); int limit=512;
            b.Charge(read:1024);
            Win(QueryFullProcessImageNameW(process,0,name,ref limit)); return name.ToString();
        }
        public static SafeFileHandle OrdinaryToken(Budget b,int approvedPid,long expectedCreated,string expectedImage) {
            b.Charge();
            var process=OpenProcess(0x1000,false,approvedPid);
            Win(!process.IsInvalid);
            SafeFileHandle token=null;
            bool passed=false;
            try {
                long created,exited,kernel,user; b.Charge(read:32);
                Win(GetProcessTimes(process,out created,out exited,out kernel,out user));
                Need(created==expectedCreated && exited==0 &&
                    String.Equals(ImageName(b,process),expectedImage,StringComparison.OrdinalIgnoreCase),"APPROVED_ORDINARY_PROCESS");
                // CreateProcessWithToken requires QUERY, DUPLICATE and ASSIGN_PRIMARY.
                // Keep this verified primary token; no clone and no second check.
                b.Charge(); Win(OpenProcessToken(process,0xB,out token));
                CheckPrimary(b,token,OrdinarySid);
                Close(b,process);
                passed=true;
                var owned=token;token=null;return owned;
            } finally {
                try { Close(b,token,tail:true); }
                finally { if (!passed) Close(b,process,tail:true); }
            }
        }
        public static SafeFileHandle BindOrdinaryDesktop(Budget b,int pid,long expectedCreated,string expectedImage,out SafeFileHandle token) {
            token=null;
            Need(String.Equals(expectedImage,DesktopImage,StringComparison.OrdinalIgnoreCase),"ORDINARY_DESKTOP_IMAGE");
            b.Charge();
            var process=OpenProcess(0x101080,false,pid);
            try {
                Win(!process.IsInvalid);
                b.Charge(read:32);Win(GetProcessTimes(process,out long born,out long gone,out _,out _));
                Need(born==expectedCreated&&gone==0&&String.Equals(ImageName(b,process),DesktopImage,StringComparison.OrdinalIgnoreCase),"ORDINARY_DESKTOP_IDENTITY");
                b.Charge(read:4);Win(IsProcessInJob(process,IntPtr.Zero,out bool member));
                Need(!member,"ORDINARY_DESKTOP_JOB");
                b.Charge();Win(OpenProcessToken(process,0xA,out token));
                CheckPrimary(b,token,OrdinarySid);
                return process;
            } catch {
                try {Close(b,token,tail:true);token=null;}
                finally {Close(b,process,tail:true);}
                throw;
            }
        }
        static SafeFileHandle IdentificationToken(Budget b,SafeFileHandle source) {
            SafeFileHandle result;
            b.Charge(); Win(DuplicateTokenEx(source,8,IntPtr.Zero,1,2,out result));
            return result;
        }
        static bool Allowed(Budget b,byte[] d,SafeFileHandle token,uint rights) {
            var m=new Mapping {Read=0x120089,Write=0x120116,Execute=0x1200A0,All=0x1F01FF};
            var p=new byte[1024]; uint len=(uint)p.Length, granted; int allowed;
            b.Charge(read:p.Length);
            Win(AccessCheck(d,token,rights,ref m,p,ref len,out granted,out allowed));return allowed!=0;
        }
        static void ReleasedRights(Budget b,byte[] sd,SafeFileHandle token) {
            var dacl=new RawSecurityDescriptor(sd,0).DiscretionaryAcl;
            Need(dacl!=null && dacl.Count>0,"PUBLISHED_DACL_DOMAIN");
            foreach(GenericAce entry in dacl) {
                var ace=entry as CommonAce;
                Need(ace!=null && !ace.IsCallback && ace.AceQualifier==AceQualifier.AccessAllowed,"PUBLISHED_DACL_DOMAIN");
            }
            var m=new Mapping {Read=0x120089,Write=0x120116,Execute=0x1200A0,All=0x1F01FF};
            var p=new byte[1024]; uint len=(uint)p.Length,granted;int allowed;
            b.Charge(read:p.Length);
            Win(AccessCheck(sd,token,0x02000000,ref m,p,ref len,out granted,out allowed));
            Need(allowed!=0 && (granted&1)!=0,"PUBLISHED_READ_REQUIRED");
            Need((granted&0xD0116)==0,"PUBLISHED_MUTATION_GRANTED");
        }
        public sealed class AclReceipt {
            public bool Confirmed;
            public string Id, StageSd, PublishedSd;
        }
        // Only this method contains a DACL mutator. The path is a compile-time
        // constant, and the caller cannot supply a different descriptor string.
        public static AclReceipt PublishAcl(Budget b,PhaseReceipt writer,SafeFileHandle ordinary,SafeFileHandle custodian,
                string expectedId,string fixtureSha,string stageSd,string publishedSd) {
            Need(writer!=null && writer.Writer && writer.Terminal && writer.OutEof && writer.ErrEof &&
                writer.ExitCode==0 && !writer.TimedOut,"WRITER_EXIT_AND_BOTH_EOF_REQUIRED");
            Need(b.DaclCalls==0,"DACL_ALREADY_DISPATCHED");
            var h=Open(b,Published,1|FileReadAttributes|ReadControl|0x40000,1,false);
            FileStream stream=null; SafeFileHandle ordinaryCheck=null,custodianCheck=null;
            bool confirmed=false;
            try {
                var before=Facts(b,h,Published,false);
                Need(before.Id==expectedId && before.Length==7 && before.Sd==stageSd,"PRESEAL_OBJECT");
                stream=OpenAsStream(h,FileAccess.Read);
                Need(HashBody(b,stream,7)==fixtureSha,"PRESEAL_FIXTURE");
                ordinaryCheck=IdentificationToken(b,ordinary);
                custodianCheck=IdentificationToken(b,custodian);
                Need(!Allowed(b,before.Descriptor,ordinaryCheck,1),"STAGING_EXPOSED");
                string sddl="D:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FR;;;"+OrdinarySid+")(A;;FR;;;"+CustodianSid+")";
                var raw=new RawSecurityDescriptor(sddl).DiscretionaryAcl;
                var acl=new byte[raw.BinaryLength];raw.GetBinaryForm(acl,0);
                var pin=GCHandle.Alloc(acl,GCHandleType.Pinned);
                try {
                    b.Charge(write:acl.Length);
                    b.DaclCalls++;
                    uint err=SetSecurityInfo(h,1,0x80000004,IntPtr.Zero,IntPtr.Zero,pin.AddrOfPinnedObject(),IntPtr.Zero);
                    if(err!=0) throw new Win32Exception((int)err);
                } catch {b.AbortWork();throw;}
                finally {pin.Free();}
                // Same pinned handle; DACL setting cannot rename it or make it a reparse object.
                var after=Facts(b,h,Published,false,verifyNameAndType:false);
                var sd=new RawSecurityDescriptor(after.Descriptor,0);
                Need(after.Id==before.Id && after.Length==7 && after.Sd==publishedSd && after.Sd!=before.Sd &&
                    (sd.ControlFlags&ControlFlags.DiscretionaryAclProtected)!=0,"POSTSEAL_ID_OR_DACL");
                b.Charge();stream.Position=0;
                Need(HashBody(b,stream,7)==fixtureSha,"POSTSEAL_FIXTURE");
                ReleasedRights(b,after.Descriptor,ordinaryCheck);
                ReleasedRights(b,after.Descriptor,custodianCheck);
                confirmed=true;
                return new AclReceipt {Confirmed=true,Id=after.Id,StageSd=before.Sd,PublishedSd=after.Sd};
            } finally {
                try { Close(b,custodianCheck,tail:!confirmed); }
                finally {
                    try { Close(b,ordinaryCheck,tail:!confirmed); }
                    finally { if(stream!=null) Close(b,stream,tail:!confirmed); else Close(b,h,tail:!confirmed); }
                }
            }
        }
        public static void SyncFolder(Budget b,SafeFileHandle pinned,string id,string sd) {
            // Caller supplies only the three live sync-capable prepared pins.
            // Recheck ID and DACL across phases on the same handle; no reopen.
            Need(FileId(b,pinned)==id && Sha(Descriptor(b,pinned))==sd,"SYNC_FOLDER_PIN");
            b.Charge(); Win(FlushFileBuffers(pinned));
        }
        const string CredentialTarget = "G2/CC02/Descriptor/G2CC02SlotV1";
        const uint CredentialTypeGeneric = 1;
        const uint CredentialPersistSession = 1;
        const uint CredentialPersistLocalMachine = 2;
        const int MaxProviderBlob = 2560, MaxPasswordChars = 511;

        [StructLayout(LayoutKind.Sequential)]
        struct CredentialW {
            public uint Flags, Type;
            public IntPtr Target, Comment;
            public System.Runtime.InteropServices.ComTypes.FILETIME LastWritten;
            public uint BlobSize;
            public IntPtr Blob;
            public uint Persist, AttributeCount;
            public IntPtr Attributes, Alias, UserName;
        }
        [DllImport("advapi32.dll", CharSet=CharSet.Unicode, ExactSpelling=true, SetLastError=true)]
        static extern bool CredReadW(string target,uint type,uint flags,out IntPtr credential);
        [DllImport("advapi32.dll", ExactSpelling=true)]
        static extern void CredFree(IntPtr credential);

        static bool MatchMetadata(IntPtr ptr,string expected,bool ignoreCase) {
            if (ptr==IntPtr.Zero) return false;
            for(int i=0;i<expected.Length;i++) {
                char actual=(char)(ushort)Marshal.ReadInt16(ptr,2*i);
                if (actual=='\0') return false;
                char want=expected[i];
                if (ignoreCase) {actual=char.ToUpperInvariant(actual);want=char.ToUpperInvariant(want);}
                if (actual!=want) return false;
            }
            return Marshal.ReadInt16(ptr,2*expected.Length)==0;
        }
        static bool EmptyMetadata(IntPtr ptr) =>
            ptr==IntPtr.Zero || Marshal.ReadInt16(ptr)==0;

        static SecureString CopyCredential(IntPtr input,int chars) {
            var secret=new SecureString();
            try {
                bool needLowSurrogate=false;
                for(int i=0;i<chars;i++) {
                    char value=(char)(ushort)Marshal.ReadInt16(input,2*i);
                    if(value=='\0' && i==chars-1) break;
                    Need(value!='\0' && secret.Length<MaxPasswordChars &&
                        char.IsLowSurrogate(value)==needLowSurrogate,"CREDENTIAL_ENCODING");
                    needLowSurrogate=char.IsHighSurrogate(value);
                    secret.AppendChar(value);
                }
                Need(secret.Length>0 && !needLowSurrogate,"CREDENTIAL_ENCODING");
                secret.MakeReadOnly();
                return secret;
            } catch {secret.Dispose();throw;}
        }

        static void ValidateCredentialMetadata(Budget b,CredentialW c) {
            b.CredentialObservedPersistence=c.Persist;
            Need(c.Type==CredentialTypeGeneric,"CREDENTIAL_GENERIC_REQUIRED");
            Need(c.Persist==CredentialPersistSession || c.Persist==CredentialPersistLocalMachine,
                "CREDENTIAL_PERSISTENCE_UNSUPPORTED");
            Need(c.AttributeCount==0 && EmptyMetadata(c.Comment) && EmptyMetadata(c.Alias),
                "CREDENTIAL_EXTRA_METADATA");
            Need(MatchMetadata(c.Target,CredentialTarget,false),"CREDENTIAL_TARGET_MISMATCH");
            Need(MatchMetadata(c.UserName,Environment.MachineName+@"\G2CC02SlotV1",true),
                "CREDENTIAL_USER_MISMATCH");
        }

        public static SecureString ReadAdmissionCredential(Budget b,string target) {
            Need(IntPtr.Size==8 && Marshal.SizeOf<CredentialW>()==80 &&
                String.Equals(target,CredentialTarget,StringComparison.Ordinal),"CREDENTIAL_TARGET_SCOPE");
            // Reserve cleanup before issue. WinCred-owned allocation and
            // profile costs remain in the OS qualification under R5.
            b.Charge(read:4096);
            b.Charge(tail:true);
            IntPtr result=IntPtr.Zero;
            CredentialW c=default;
            SecureString answer=null;
            try {
                bool got=CredReadW(CredentialTarget,CredentialTypeGeneric,0,out result);
                int error=got?0:Marshal.GetLastWin32Error();
                if(!got) throw new Win32Exception(error);
                Need(result!=IntPtr.Zero,"CREDENTIAL_ITEM_MISSING");
                c=Marshal.PtrToStructure<CredentialW>(result);
                ValidateCredentialMetadata(b,c);
                Need(c.Blob!=IntPtr.Zero && c.BlobSize>0 && c.BlobSize<=1024 &&
                    (c.BlobSize&1)==0,"CREDENTIAL_ENCODING");
                answer=CopyCredential(c.Blob,(int)c.BlobSize/2);
                return answer;
            } finally {
                try {
                    if(result!=IntPtr.Zero) {
                        try {
                            if(c.Blob!=IntPtr.Zero && c.BlobSize<=MaxProviderBlob) {
                                for(int i=0;i<c.BlobSize;i++) Marshal.WriteByte(c.Blob,i,0);
                            }
                        } finally {CredFree(result);}
                    }
                } catch {
                    if(answer!=null) answer.Dispose();
                    throw;
                }
            }
        }

        [DllImport("advapi32.dll", CharSet=CharSet.Unicode, ExactSpelling=true, SetLastError=true)]
        static extern bool LogonUserW(string user,string domain,IntPtr password,int logonType,int provider,out SafeFileHandle token);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern bool CreatePrivateObjectSecurityEx(IntPtr parent,IntPtr creator,out IntPtr result,
            IntPtr objectType,bool directory,uint inherit,SafeFileHandle token,ref Mapping mapping);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern bool DestroyPrivateObjectSecurity(ref IntPtr descriptor);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern uint GetSecurityDescriptorLength(IntPtr descriptor);

        public sealed class DescriptorCandidate {
            public string Hash, Sddl, Owner, Group;
            public int Length;
        }
        public sealed class AdmissionReport {
            public DescriptorCandidate Staging, Published, Claim;
        }
        static Mapping FileMapping() {
            return new Mapping {Read=0x120089,Write=0x120116,Execute=0x1200A0,All=0x1F01FF};
        }
        static byte[] ChildDescriptor(Budget b,SafeFileHandle parent,SafeFileHandle custodian) {
            byte[] from=Descriptor(b,parent);
            var pin=GCHandle.Alloc(from,GCHandleType.Pinned);
            IntPtr result=IntPtr.Zero;
            try {
                var map=FileMapping();
                b.Charge();
                // Normal inherited file descriptor; no privilege or owner bypass flags.
                Win(CreatePrivateObjectSecurityEx(pin.AddrOfPinnedObject(),IntPtr.Zero,
                    out result,IntPtr.Zero,false,1,custodian,ref map));
                b.Charge();
                uint n=GetSecurityDescriptorLength(result);
                Need(n>0 && n<=4096,"CANDIDATE_DESCRIPTOR_LENGTH");
                byte[] raw=new byte[n];
                Marshal.Copy(result,raw,0,(int)n);
                return raw;
            } finally {
                try { if(result!=IntPtr.Zero){b.Charge(tail:true);Win(DestroyPrivateObjectSecurity(ref result));} }
                finally {pin.Free();}
            }
        }
        static DescriptorCandidate Candidate(byte[] raw) {
            var sd=new RawSecurityDescriptor(raw,0);
            Need(sd.Owner!=null && sd.Group!=null && sd.DiscretionaryAcl!=null,"INVALID_CANDIDATE");
            var text=sd.GetSddlForm(AccessControlSections.Owner|AccessControlSections.Group|AccessControlSections.Access);
            Need(text.Length<=2048,"CANDIDATE_SDDL_CAP");
            return new DescriptorCandidate {Hash=Sha(raw),Length=raw.Length,Sddl=text,Owner=sd.Owner.Value,Group=sd.Group.Value};
        }
        public static AdmissionReport Describe(Budget b,Evidence evidence,SecureString password,SafeFileHandle ordinary,SafeFileHandle staging,SafeFileHandle authority) {
            SafeFileHandle custodian=null, ordinaryCheck=null, custodianCheck=null;
            try {
                IntPtr secret=Marshal.SecureStringToGlobalAllocUnicode(password);
                try {
                    Need(evidence.Note(b,13,ack:true),"LOGON_COMMIT_ACK_UNKNOWN");
                    b.Charge();
                    bool ok=LogonUserW("G2CC02SlotV1",Environment.MachineName,secret,2,0,out custodian);
                    int error=ok?0:Marshal.GetLastWin32Error();
                    evidence.Note(b,14,ok?1:0,error);
                    if(!ok) throw new Win32Exception(error);
                } finally {Marshal.ZeroFreeGlobalAllocUnicode(secret);}
                CheckPrimary(b,custodian,CustodianSid);
                ordinaryCheck=IdentificationToken(b,ordinary);
                custodianCheck=IdentificationToken(b,custodian);
                byte[] stage=ChildDescriptor(b,staging,custodian);
                byte[] claim=ChildDescriptor(b,authority,custodian);
                var original=new RawSecurityDescriptor(stage,0);
                var released=new RawSecurityDescriptor("D:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FR;;;"+OrdinarySid+")(A;;FR;;;"+CustodianSid+")");
                released.Owner=original.Owner;
                released.Group=original.Group;
                byte[] published=new byte[released.BinaryLength];
                released.GetBinaryForm(published,0);
                Need(!Allowed(b,stage,ordinaryCheck,1) && Allowed(b,stage,custodianCheck,3),"STAGING_CANDIDATE_ACCESS");
                ReleasedRights(b,claim,ordinaryCheck);
                Need(Allowed(b,claim,custodianCheck,3),"CLAIM_CANDIDATE_ACCESS");
                ReleasedRights(b,published,ordinaryCheck);
                ReleasedRights(b,published,custodianCheck);
                var result=new AdmissionReport {Staging=Candidate(stage),Published=Candidate(published),Claim=Candidate(claim)};
                Need(result.Staging.Hash!=result.Published.Hash,"CANDIDATE_PINS_NOT_DISTINCT");
                return result;
            } finally {
                try {Close(b,custodianCheck,tail:true);}
                finally {
                    try {Close(b,ordinaryCheck,tail:true);}
                    finally {Close(b,custodian,tail:true);}
                }
            }
        }

        [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetNamedPipeServerProcessId(SafePipeHandle pipe,out uint pid);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool DuplicateHandle(
            IntPtr sourceProcess,SafeFileHandle sourceHandle,SafeFileHandle targetProcess,out IntPtr targetHandle,
            uint access,bool inherit,uint options);
        public sealed class Evidence {
            const int Magic=0x43325234;
            readonly NamedPipeClientStream control,payload;
            readonly byte[] frame=new byte[Budget.ControlFrameBytes];
            int sequence;
            SafeFileHandle supervisor;
            public Evidence(Budget b,NamedPipeClientStream control,NamedPipeClientStream payload,int supervisorPid) {
                this.control=control;this.payload=payload;
                uint pc,pp;
                b.Charge(read:4);Win(GetNamedPipeServerProcessId(control.SafePipeHandle,out pc));
                b.Charge(read:4);Win(GetNamedPipeServerProcessId(payload.SafePipeHandle,out pp));
                Need(pc==supervisorPid && pp==pc,"EVIDENCE_SERVER_IDENTITY");
            }
            public SafeFileHandle SelectRecipient(Budget b,int pid,long created,string image) {
                b.Charge();
                var p=OpenProcess(0x1040,false,pid);
                Win(!p.IsInvalid);
                try {
                    long actual,exit,k,u;
                    b.Charge(read:32);Win(GetProcessTimes(p,out actual,out exit,out k,out u));
                    Need(actual==created && exit==0 &&
                        String.Equals(ImageName(b,p),image,StringComparison.OrdinalIgnoreCase),"RECIPIENT_ORIGIN");
                    supervisor=p;return p;
                } catch {Close(b,p,tail:true);throw;}
            }
            public void VerifyRunSupervisor(Budget b) {
                Need(supervisor!=null&&!supervisor.IsClosed,"RECIPIENT_NOT_BOUND");
                b.Charge();Win(OpenProcessToken(supervisor,0xA,out var token));
                try {CheckPrimary(b,token,OrdinarySid,true);}
                catch {Close(b,token,tail:true);throw;}
                Close(b,token);
            }
            public bool Note(Budget b,int kind,int code=0,long a=0,long z=0,long c=0,long d=0,bool ack=false,bool tail=false) {
                var f=frame.AsSpan();
                BinaryPrimitives.WriteInt32LittleEndian(f,Magic);
                BinaryPrimitives.WriteInt32LittleEndian(f.Slice(4),kind);
                int id=++sequence;
                BinaryPrimitives.WriteInt32LittleEndian(f.Slice(8),id);
                BinaryPrimitives.WriteInt32LittleEndian(f.Slice(12),code);
                BinaryPrimitives.WriteInt64LittleEndian(f.Slice(16),a);
                BinaryPrimitives.WriteInt64LittleEndian(f.Slice(24),z);
                BinaryPrimitives.WriteInt64LittleEndian(f.Slice(32),c);
                BinaryPrimitives.WriteInt64LittleEndian(f.Slice(40),d);
                int ms=ControlMillis(b,tail);
                b.ChargeControlFrame(tail);
                using(var timer=new System.Threading.CancellationTokenSource(ms))
                    control.WriteAsync(frame,0,frame.Length,timer.Token).GetAwaiter().GetResult();
                if(!ack)return true;
                ms=ControlMillis(b,tail);
                b.Charge(read:frame.Length,tail:tail);
                int n;using(var timer=new System.Threading.CancellationTokenSource(ms))
                    n=control.ReadAsync(frame,0,frame.Length,timer.Token).GetAwaiter().GetResult();
                Need(n==frame.Length && BinaryPrimitives.ReadInt32LittleEndian(f)==Magic &&
                    BinaryPrimitives.ReadInt32LittleEndian(f.Slice(4))==-kind &&
                    BinaryPrimitives.ReadInt32LittleEndian(f.Slice(8))==id,"EVIDENCE_ACK_UNKNOWN");
                return BinaryPrimitives.ReadInt32LittleEndian(f.Slice(12))==1;
            }
            static int ControlMillis(Budget b,bool tail) {
                long end=tail?b.TailDeadline:b.Deadline, now=Stopwatch.GetTimestamp();
                Need(end>now,"EVIDENCE_DEADLINE");
                return (int)Math.Min(2000,Math.Max(1,(end-now)/Math.Max(1,Stopwatch.Frequency/1000)));
            }
            public void Offer(Budget b,int phase,SafeFileHandle process,int pid,long created) {
                Need(supervisor!=null && !supervisor.IsClosed,"NO_RECIPIENT");
                IntPtr transferred;
                b.Charge();
                Win(DuplicateHandle(new IntPtr(-1),process,supervisor,out transferred,0x101000,false,0));
                Need(transferred!=IntPtr.Zero && transferred.ToInt64()!=-1,"TRANSFER_HANDLE");
                // Once duplicated, the recipient owns the only new capability;
                // an unknown send/ack is never repeated.
                Need(Note(b,30,phase,transferred.ToInt64(),pid,created,0,ack:true),"RECIPIENT_REFUSED_HANDLE");
            }
            public void CredentialStage(Budget b,int kind) {
                Need(kind==10 || kind==11 || kind==12,"CREDENTIAL_STAGE");
                // Protocol 10/11/12: acquire request, acquired, acquisition failed.
                // Code 1 distinguishes WinCred from the historical prompt (code 0).
                Need(Note(b,kind,1,ack:kind==10),"CREDENTIAL_ACK_UNKNOWN");
            }
            public void Fault(Budget b,int location,Exception exception) {
                var e=exception;
                if (e is not Win32Exception && e is not IOException &&
                    e is not TimeoutException && e.InnerException!=null) e=e.InnerException;
                int tag=e is Win32Exception?1:e is IOException?2:e is TimeoutException?3:
                    e is OperationCanceledException?4:e is InvalidOperationException?5:6;
                try { Note(b,15,tag,location,e.HResult,tail:true); }
                catch { /* An absent independent receipt leaves the prefix UNKNOWN. */ }
            }
            public void BindJournal(Budget b,FileStream journal) {
                byte[] id=Convert.FromHexString(FileId(b,journal.SafeFileHandle));
                var span=id.AsSpan();
                Need(Note(b,20,0,BinaryPrimitives.ReadInt64LittleEndian(span),
                    BinaryPrimitives.ReadInt64LittleEndian(span.Slice(8)),
                    BinaryPrimitives.ReadInt64LittleEndian(span.Slice(16)),0,ack:true),"JOURNAL_ANCHOR_UNKNOWN");
            }
            public void Finish(Budget b,byte[] bytes,int count) {
                Need(count>0 && count<=bytes.Length && count<=11784,"INLINE_REPORT_BOUND");
                Need(Note(b,40,0,count,b.Starts,0,0,ack:true,tail:true),"RECEIVER_ROOM_UNKNOWN");
                SendTail(b,bytes,count);
            }
            public void FinishLocator(Budget b,long offset,int count,byte[] digest) {
                Need(offset>=0&&count>0&&count<=99168&&digest.Length==32,"JOURNAL_LOCATOR_BOUND");
                Need(Note(b,40,1,count,b.Starts,offset,0,ack:true,tail:true),"JOURNAL_LOCATOR_REJECTED");
                SendTail(b,digest,digest.Length);
            }
            void SendTail(Budget b,byte[] bytes,int count) {
                b.Charge(write:count,tail:true);
                using(var timer=new CancellationTokenSource(ControlMillis(b,true)))
                    payload.WriteAsync(bytes,0,count,timer.Token).GetAwaiter().GetResult();
            }
        }

        // Fixed R3 storage. Pending reads can write only to the stdout
        // uncommitted suffix or stderr scratch, never to the UTF-8 workspace.
        public sealed class Frame {
            const int Header=824, OutWidth=10924, ErrWidth=87384, Separator=32;
            const int OutLane=Header, ErrLane=Header+OutWidth+Separator;
            const string Alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
            readonly object ownership=new object();
            public readonly byte[] Wire=new byte[Header+OutWidth+Separator+ErrWidth+4];
            public readonly byte[] Stdout=new byte[8193];
            readonly byte[] errScratch=new byte[16384];
            sealed class Channel {
                public int Count,Encoded,Carry;
                public byte First,Second;
                public bool Eof,Borrowed;
                public void Reset() {Count=Encoded=Carry=0;First=Second=0;Eof=Borrowed=false;}
            }
            readonly Channel stdout=new Channel(),stderr=new Channel();
            bool frozen,reusable=true,started;
            int outAt=OutLane,errAt=ErrLane;
            public int StdoutLength => stdout.Count;
            public int StderrLength => stderr.Count;
            public bool OutEof => stdout.Eof;
            public bool ErrEof => stderr.Eof;

            public void Begin() {
                lock(ownership) {
                    Need(reusable && !stdout.Borrowed && !stderr.Borrowed,"FRAME_OWNERSHIP");
                    stdout.Reset();stderr.Reset();frozen=false;reusable=false;started=true;
                    outAt=OutLane;errAt=ErrLane;
                }
            }
            public void Release(PhaseReceipt receipt) {
                lock(ownership) {
                    Need(started && ReferenceEquals(this,receipt.Capture) && !reusable && frozen &&
                        receipt.Terminal && receipt.OutEof && receipt.ErrEof && receipt.Error==null &&
                        !stdout.Borrowed && !stderr.Borrowed,"FRAME_REUSE_UNCONFIRMED");
                    reusable=true;
                }
            }
            void Block(Channel c,int lane,byte a,byte b,byte d,int count) {
                int at=lane+c.Encoded;
                Need(c.Encoded+4<=(lane==OutLane?OutWidth:ErrWidth),"ENCODING_CAP");
                Wire[at]=(byte)Alphabet[a>>2];
                Wire[at+1]=(byte)Alphabet[((a&3)<<4)|(b>>4)];
                Wire[at+2]=count>1?(byte)Alphabet[((b&15)<<2)|(d>>6)]:(byte)'=';
                Wire[at+3]=count>2?(byte)Alphabet[d&63]:(byte)'=';
                c.Encoded+=4;
            }
            void Commit(Channel c,int lane,byte[] bytes,int offset,int count) {
                for(int j=0;j<count;j++){
                    byte next=bytes[offset+j];
                    if(c.Carry==0){c.First=next;c.Carry=1;}
                    else if(c.Carry==1){c.Second=next;c.Carry=2;}
                    else{Block(c,lane,c.First,c.Second,next,3);c.Carry=0;}
                }
                c.Count+=count;
            }
            public void Freeze() {
                lock(ownership) {
                    if(frozen)return;
                    frozen=true;
                    if(stdout.Carry!=0)Block(stdout,OutLane,stdout.First,stdout.Carry==2?stdout.Second:(byte)0,0,stdout.Carry);
                    if(stderr.Carry!=0)Block(stderr,ErrLane,stderr.First,stderr.Carry==2?stderr.Second:(byte)0,0,stderr.Carry);
                }
            }
            public void ReadNamed(Budget b,NamedPipeServerStream source,int expectedPid,bool isStdout,int limit,int chunk) {
                try {
                    using var window=new CancellationTokenSource((int)b.Remaining());
                    b.Charge();source.WaitForConnectionAsync(window.Token).GetAwaiter().GetResult();
                    b.Charge(read:4);
                    Win(GetNamedPipeClientProcessId(source.SafePipeHandle,out uint pid));
                    Need(pid==expectedPid,"CAPTURE_PEER_BIRTH");
                    ReadCore(b,null,source,isStdout,limit,chunk,window.Token);
                } catch {b.AbortWork();throw;}
            }
            public void Read(Budget b,SafeFileHandle input,bool isStdout,int limit,int chunk) =>
                ReadCore(b,input,null,isStdout,limit,chunk,CancellationToken.None);

            void ReadCore(Budget b,SafeFileHandle input,NamedPipeServerStream named,bool isStdout,int limit,int chunk,
                CancellationToken stop) {
                Channel c=isStdout?stdout:stderr;
                int cap=isStdout?8192:65536, lane=isStdout?OutLane:ErrLane;
                byte[] buffer=isStdout?Stdout:errScratch;
                var pin=GCHandle.Alloc(buffer,GCHandleType.Pinned);
                try {
                    for(int slot=0;slot<limit;slot++) {
                        int ask,offset;
                        lock(ownership) {
                            if(frozen)return;
                            ask=Math.Min(chunk,cap+1-c.Count);
                            offset=isStdout?c.Count:0;
                            Need(ask>0 && offset+ask<=buffer.Length,"PIPE_BORROW_RANGE");
                            b.Charge(read:ask);
                            c.Borrowed=true;
                        }
                        int got,code;
                        bool ok;
                        try {
                            if(named==null) {
                                ok=ReadFile(input,IntPtr.Add(pin.AddrOfPinnedObject(),offset),(uint)ask,out got,IntPtr.Zero);
                                code=Marshal.GetLastWin32Error();
                            } else {
                                got=named.ReadAsync(buffer.AsMemory(offset,ask),stop).AsTask().GetAwaiter().GetResult();
                                ok=true;code=0;
                            }
                            lock(ownership) {
                                if(frozen)return;
                                Need(got>=0 && got<=ask,"PIPE_RECEIPT_LENGTH");
                                int room=cap-c.Count;
                                Commit(c,lane,buffer,offset,Math.Min(got,room));
                                if(got==0&&(named!=null||!ok&&code==109)){c.Eof=true;return;}
                                if(!ok)throw new Win32Exception(code);
                                Need(got>0,"ZERO_BYTE_SUCCESS_IS_NOT_EOF");
                                if(got>room)throw new InvalidOperationException("CHANNEL_PREFIX_LIMIT");
                            }
                        } finally {lock(ownership){c.Borrowed=false;}}
                    }
                    throw new InvalidOperationException("CHANNEL_PREFIX_LIMIT");
                } catch {b.AbortWork();throw;}
                finally {pin.Free();}
            }
            static int ObjectBody(byte[] bytes,int max) {
                Need(bytes!=null && bytes.Length>=4 && bytes.Length<=max && bytes[0]=='{' &&
                    bytes[bytes.Length-2]=='}' && bytes[bytes.Length-1]==10,"ASCII_HEADER");
                for(int i=0;i<bytes.Length-1;i++)Need(bytes[i]>=32 && bytes[i]<=126,"ASCII_HEADER");
                return bytes.Length-2;
            }
            int Literal(int at,string text) {
                foreach(char c in text) Wire[at++]=(byte)c;
                return at;
            }
            public int Render(byte[] phase,byte[] final) {
                lock(ownership) {
                    Need(frozen && !reusable,"FRAME_FROZEN_REQUIRED");
                    // Restore the lanes in reverse order before rendering
                    // the same frozen prefix to a different, independent sink.
                    Buffer.BlockCopy(Wire,errAt,Wire,ErrLane,stderr.Encoded);
                    Buffer.BlockCopy(Wire,outAt,Wire,OutLane,stdout.Encoded);
                    outAt=OutLane;errAt=ErrLane;
                    const string outer=",\"UnsealedPrefix\":";
                    const string outKey=",\"stdoutBase64\":\"", errKey="\",\"stderrBase64\":\"";
                    int n=ObjectBody(phase,320), f=final==null?0:ObjectBody(final,320);
                    int newOut=n+outKey.Length+(final==null?0:f+outer.Length);
                    int newErr=newOut+stdout.Encoded+errKey.Length;
                    int end=newErr+stderr.Encoded;
                    Need(newOut<=OutLane && newErr<=ErrLane && end+4<=Wire.Length,"FRAME_METADATA_CAP");
                    Buffer.BlockCopy(Wire,OutLane,Wire,newOut,stdout.Encoded);
                    Buffer.BlockCopy(Wire,ErrLane,Wire,newErr,stderr.Encoded);
                    int at=0;
                    if(final!=null){Buffer.BlockCopy(final,0,Wire,at,f);at=Literal(f,outer);}
                    Buffer.BlockCopy(phase,0,Wire,at,n);Literal(at+n,outKey);
                    Literal(newOut+stdout.Encoded,errKey);
                    outAt=newOut;errAt=newErr;
                    return Literal(end,final==null?"\"}\n":"\"}}\n");
                }
            }
        }
        public sealed class PhaseReceipt {
            public int Pid;
            public uint ExitCode;
            public long Created, Exited;
            public bool Writer,Terminal,OutEof,ErrEof,TimedOut;
            public bool BirthConfirmed,ResumeIssued,StopIssued;
            public int StopWin32;
            public string Error;
            public Frame Capture;
            public SafeFileHandle WriterToken, OriginalProcess;
        }
        const uint CREATE_SUSPENDED=4, CREATE_UNICODE_ENVIRONMENT=0x400, CREATE_NO_WINDOW=0x08000000;
        sealed class Endpoints {
            public SafeFileHandle Parent,Client;
        }
        static Endpoints Pipe(Budget b,bool childReads) {
            SafeFileHandle read=null,write=null;
            try {
                b.Charge(); Win(CreatePipe(out read,out write,IntPtr.Zero,0));
                SafeFileHandle client=childReads?read:write;
                b.Charge(); Win(SetHandleInformation(client,1,1));
                return new Endpoints {Parent=childReads?write:read,Client=client};
            } catch {
                try { Close(b,write,tail:true); }
                finally { Close(b,read,tail:true); }
                throw;
            }
        }
        static void StopKnownUnresumed(Budget b,SafeFileHandle process,PhaseReceipt receipt) {
            Need(receipt.BirthConfirmed&&!receipt.ResumeIssued&&!receipt.StopIssued&&
                process!=null&&!process.IsInvalid&&!process.IsClosed,"STOP_OWNER_SCOPE");
            b.EnterPreResumeCleanup();
            b.Charge(tail:true);
            receipt.StopIssued=true;
            if(!TerminateProcess(process,254))receipt.StopWin32=Marshal.GetLastWin32Error();
            uint deadline=b.PreResumeWait();
            b.Charge(tail:true);
            Need(WaitForSingleObject(process,deadline)==0,"PRE_RESUME_STOP_UNKNOWN");
            b.Charge(read:32,tail:true);
            Win(GetProcessTimes(process,out long born,out receipt.Exited,out _,out _));
            b.Charge(read:4,tail:true);
            Win(GetExitCodeProcess(process,out receipt.ExitCode));
            Need(born==receipt.Created&&receipt.Exited>=born,"PRE_RESUME_TERMINAL_IDENTITY");
            receipt.Terminal=true;
        }
        static NamedPipeServerStream OrdinaryLane(Budget b,string name) {
            var acl=new PipeSecurity();
            acl.SetAccessRuleProtection(true,false);
            acl.AddAccessRule(new PipeAccessRule(new SecurityIdentifier(OrdinarySid),
                PipeAccessRights.ReadWrite|PipeAccessRights.Synchronize,AccessControlType.Allow));
            b.Charge();
            return NamedPipeServerStreamAcl.Create(name,PipeDirection.In,1,PipeTransmissionMode.Byte,PipeOptions.Asynchronous,48,0,acl);
        }

        static bool CreateOrdinary(Budget b,SafeFileHandle parent,string image,StringBuilder argv,uint flags,IntPtr environment,out ProcessInfo pi,out int error) {
            Need(parent!=null&&!parent.IsInvalid&&!parent.IsClosed,"ORDINARY_PARENT_REQUIRED");
            var si=new StartupEx{Base=new Startup{Size=Marshal.SizeOf<StartupEx>()}};
            UIntPtr size=UIntPtr.Zero;
            b.Charge(read:IntPtr.Size);
            Need(!InitializeProcThreadAttributeList(IntPtr.Zero,1,0,ref size)&&
                Marshal.GetLastWin32Error()==122&&size.ToUInt64()>0&&size.ToUInt64()<=4096,"ORDINARY_ATTRIBUTE_SIZE");
            var attributes=Marshal.AllocHGlobal((int)size.ToUInt64());
            IntPtr value=IntPtr.Zero;
            bool initialized=false;
            try {
                value=Marshal.AllocHGlobal(IntPtr.Size);
                // Pre-book initialization and release before there is any native list to close.
                b.Charge(2,read:IntPtr.Size);Win(InitializeProcThreadAttributeList(attributes,1,0,ref size));
                initialized=true;
                Marshal.WriteIntPtr(value,parent.DangerousGetHandle());
                b.Charge();Win(UpdateProcThreadAttribute(attributes,0,new UIntPtr(0x00020000),value,
                    new UIntPtr((uint)IntPtr.Size),IntPtr.Zero,IntPtr.Zero));
                si.Attributes=attributes;
                b.Charge();b.Starts++;
                bool ok=CreateProcessW(image,argv,IntPtr.Zero,IntPtr.Zero,false,flags|0x00080000,environment,Root,ref si,out pi);
                error=Marshal.GetLastWin32Error();
                return ok;
            } finally {
                if(initialized)DeleteProcThreadAttributeList(attributes);
                if(value!=IntPtr.Zero)Marshal.FreeHGlobal(value);
                Marshal.FreeHGlobal(attributes);
            }
        }

        public static PhaseReceipt Launch(Budget b,Evidence evidence,Frame frame,string phase,string image,string argv,
            SafeFileHandle ordinaryParent,SecureString password,string evidenceId) {
            bool ordinaryPhase=phase=="ObserverBefore" || phase=="ObserverAfter";
            Need(ordinaryPhase || phase=="Writer" || phase=="Recovery","PHASE_SCOPE");
            Need(image==@"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe" &&
                argv.Length<1024 && b.Starts<4,"EXACT_LAUNCH_SCOPE");
            var r=new PhaseReceipt {Writer=phase=="Writer",Capture=frame};
            Endpoints output=null,error=null,input=null;
            NamedPipeServerStream namedOutput=null,namedError=null;
            SafeFileHandle process=null,thread=null,token=null;
            Task a=null,z=null;
            try {
                Startup si=default;
                if(ordinaryPhase) {
                    Need(evidenceId.Length==32,"ORDINARY_CAPTURE_ID");
                    foreach(char ch in evidenceId) Need(ch>='0'&&ch<='9'||ch>='a'&&ch<='f',"ORDINARY_CAPTURE_ID");
                    string stem="cc02-slot-"+evidenceId+"-"+phase;
                    namedOutput=OrdinaryLane(b,stem+"-1");
                    namedError=OrdinaryLane(b,stem+"-2");
                } else {
                    output=Pipe(b,false);
                    error=Pipe(b,false);
                    input=Pipe(b,true);
                    si=new Startup {
                        Size=Marshal.SizeOf<Startup>(), Flags=0x100,
                        StdIn=input.Client.DangerousGetHandle(),StdOut=output.Client.DangerousGetHandle(),
                        StdErr=error.Client.DangerousGetHandle()
                    };
                }
                ProcessInfo pi=default(ProcessInfo);
                bool launched;
                int launchError;
                const string env="PATH=C:\\Windows\\System32;C:\\Windows\0PSModulePath=C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\Modules\0SystemDrive=C:\0SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0";
                // Supply an explicit double-NUL Unicode environment.
                var envPtr=Marshal.StringToHGlobalUni(env);
                try {
                    uint flags=CREATE_SUSPENDED|CREATE_UNICODE_ENVIRONMENT|CREATE_NO_WINDOW;
                    if(ordinaryPhase) {
                        launched=CreateOrdinary(b,ordinaryParent,image,new StringBuilder(argv),flags,envPtr,out pi,out launchError);
                    } else {
                        var secret=Marshal.SecureStringToGlobalAllocUnicode(password);
                        try {
                            b.Charge();b.Starts++;
                            launched=CreateProcessWithLogonW("G2CC02SlotV1",Environment.MachineName,secret,0,
                                image,new StringBuilder(argv),flags,envPtr,Root,ref si,out pi);
                            launchError=Marshal.GetLastWin32Error();
                        } finally {Marshal.ZeroFreeGlobalAllocUnicode(secret);}
                    }
                } finally {Marshal.FreeHGlobal(envPtr);}
                if (pi.Process!=IntPtr.Zero) process=new SafeFileHandle(pi.Process,true);
                if (pi.Thread!=IntPtr.Zero) thread=new SafeFileHandle(pi.Thread,true);
                r.Pid=pi.Pid;
                if(!launched) throw new Win32Exception(launchError);
                Need(process!=null && thread!=null && !process.IsInvalid && !thread.IsInvalid,"BIRTH_HANDLES");
                long ignored;
                b.Charge(read:32);
                Win(GetProcessTimes(process,out r.Created,out r.Exited,out ignored,out ignored));
                Need(r.Created>0 && r.Exited==0 &&
                    String.Equals(ImageName(b,process),image,StringComparison.OrdinalIgnoreCase),"BIRTH_SCOPE");
                r.BirthConfirmed=true;
                if(!ordinaryPhase) {
                    Close(b,output.Client);Close(b,error.Client);Close(b,input.Client);Close(b,input.Parent);
                } else {
                    b.Charge(read:4);Win(IsProcessInJob(process,IntPtr.Zero,out bool member));
                    Need(!member,"ORDINARY_PHASE_JOB");
                }
                b.Charge();Win(OpenProcessToken(process,0xA,out token));
                CheckPrimary(b,token,ordinaryPhase?OrdinarySid:CustodianSid);
                int phaseNumber=phase=="ObserverBefore"?1:phase=="Writer"?2:phase=="Recovery"?3:4;
                evidence.Offer(b,phaseNumber,process,pi.Pid,r.Created);
                b.Charge(2);
                if(ordinaryPhase) {
                    a=Task.Run(()=>frame.ReadNamed(b,namedOutput,pi.Pid,true,4,4096));
                    z=Task.Run(()=>frame.ReadNamed(b,namedError,pi.Pid,false,5,16384));
                } else {
                    a=Task.Run(()=>frame.Read(b,output.Parent,true,4,4096));
                    z=Task.Run(()=>frame.Read(b,error.Parent,false,5,16384));
                }
                b.Charge();
                r.ResumeIssued=true;
                Need(ResumeThread(thread)==1,"SUSPEND_STATE");
                Close(b,thread);thread=null;
                b.Charge(); uint wait=WaitForSingleObject(process,b.Remaining());
                if(wait==258) throw new TimeoutException("PROCESS_WAIT_TIMEOUT");
                Need(wait==0,"PROCESS_WAIT_NOT_CONFIRMED");
                long sameCreated;
                b.Charge(read:32); Win(GetProcessTimes(process,out sameCreated,out r.Exited,out ignored,out ignored));
                b.Charge(read:4); Win(GetExitCodeProcess(process,out r.ExitCode));
                Need(sameCreated==r.Created && r.Exited>=r.Created,"TERMINAL_IDENTITY");
                r.Terminal=true;
                b.Charge();
                if(!Task.WaitAll(new[]{a,z},(int)b.Remaining()))
                    throw new TimeoutException("PIPE_EOF_TIMEOUT");
                Need(frame.OutEof && frame.ErrEof,"BOTH_EOF_REQUIRED");
                if (r.Writer) {r.WriterToken=token;token=null;}
            } catch (Exception e) {
                r.Error=e is Win32Exception w ? "WIN32_"+w.NativeErrorCode : e.GetType().Name;
                r.TimedOut=e is TimeoutException;
                b.AbortWork();
                if(r.BirthConfirmed&&!r.ResumeIssued) {
                    try {StopKnownUnresumed(b,process,r);}
                    catch {r.Error="PRE_RESUME_CUSTODY_UNCONFIRMED";}
                }
            } finally {
                frame.Freeze();
                r.OutEof=frame.OutEof;r.ErrEof=frame.ErrEof;
                // Still-borrowed output stores remain owned by their readers.
                // The frozen encoder is independent and takes no full copies.
                r.OriginalProcess=process;
                var unreadOut = a!=null && !a.IsCompleted;
                var unreadErr = z!=null && !z.IsCompleted;
                if (unreadOut || unreadErr) r.Error="PIPE_OWNERSHIP_UNKNOWN";
                foreach(var resource in new IDisposable[]{token,thread,input?.Parent,input?.Client,
                        output?.Client,error?.Client,unreadOut?null:output?.Parent,unreadErr?null:error?.Parent,
                        unreadOut?null:namedOutput,unreadErr?null:namedError}) {
                    try {Close(b,resource,tail:r.Error!=null);}
                    catch {r.Error="CLEANUP_UNCONFIRMED";b.AbortWork();}
                }
            }
            return r;
        }
    }
}
'@

function Require([bool]$Value,[string]$Code) {
    if (-not $Value) { throw [InvalidOperationException]::new($Code) }
}
function SlotPath([string]$Name) { return [IO.Path]::Combine($root,$names[$Name]) }
function HashBytes([byte[]]$Bytes) {
    return [CC02SyntheticRunner.Native]::Sha($Bytes)
}
function JsonBytes($Value,[int]$Cap=8192) {
    $bytes = $utf8.GetBytes((ConvertTo-Json -InputObject $Value -Depth 10 -Compress) + [char]10)
    Require ($bytes.Length -le $Cap) 'RECORD_LENGTH'
    return ,$bytes
}
function Write-Seal([string]$Name,[byte[]]$Bytes,[int]$Count=-1) {
    if($Count -lt 0){$Count=$Bytes.Length}
    Require ($Name -in @('initial','before','writer','restart') -and $Count -le $Bytes.Length -and $Count -le 8192) 'SEAL_SCOPE'
    $file = [CC02SyntheticRunner.Native]::NewRecord($meter,(SlotPath $Name),$recordSddl)
    $sealed = $false
    try { [CC02SyntheticRunner.Native]::WriteRecordPrefix($meter,$file,$Bytes,$Count); $sealed=$true }
    finally { [CC02SyntheticRunner.Native]::Close($meter,$file,(-not $sealed)) }
    return [CC02SyntheticRunner.Native]::ShaPrefix($Bytes,$Count)
}
function Journal($Object,[switch]$Tail) {
    $line = JsonBytes $Object 8192
    [CC02SyntheticRunner.Native]::WriteRecord($meter,$journal,$line,[bool]$Tail)
    $script:journalBytes += $line.Length
}
function Small-Issue($Value) {
    if ($null -eq $Value) { return $null }
    if ($Value -cmatch '\A[A-Za-z0-9_]{1,96}\z') { return $Value }
    return 'UNRECOGNIZED_FAILURE_CODE'
}
function Invoke-Phase([string]$Phase,[string]$EvidenceSha) {
    $argv = '"'+$image+'" -NoLogo -NoProfile -NonInteractive -File "'+(SlotPath 'tool') +
        '" -Phase '+$Phase+' -InitialSha256 '+$initialSha+' -SourceSha256 '+$ProbeSha256+' -BootId '+$boot+
        ' -WorkDeadlineTicks '+$meter.Deadline+' -CleanupDeadlineTicks '+
        [Math]::Min($meter.TailDeadline,$meter.Deadline+30*[Diagnostics.Stopwatch]::Frequency)
    if ($EvidenceSha) { $argv += ' -PhaseEvidenceSha256 '+$EvidenceSha }
    if ($Phase -in @('ObserverBefore','ObserverAfter')) {
        $argv += ' -CaptureId '+$EvidenceId+' -CaptureServerPid '+$PID
    }
    Require ($argv.Length -le 700) 'PINNED_ARGUMENT_WIDTH'
    $frame.Begin()
    $result = [CC02SyntheticRunner.Native]::Launch($meter,$evidence,$frame,$Phase,$image,$argv,$ordinaryParent,$password,$EvidenceId)
    $argv=$null
    if ($null -ne $result.WriterToken) { $owned.Add($result.WriterToken) }
    if ($null -ne $result.OriginalProcess) { $owned.Add($result.OriginalProcess) }
    if ($null -ne $result.Error -and -not $result.ResumeIssued) {
        $script:birthFailure=[ordered]@{
            phase=$Phase; pid=$result.Pid; birthConfirmed=$result.BirthConfirmed
            created=[string]$result.Created; exited=[string]$result.Exited
            stopIssued=$result.StopIssued; stopWin32=$result.StopWin32
            terminal=$result.Terminal; exitCode=$result.ExitCode; issue=(Small-Issue $result.Error)
        }
    }
    $complete=$null -eq $result.Error -and $result.Terminal -and $result.OutEof -and $result.ErrEof -and
        -not $result.TimedOut -and $result.ExitCode -eq 0 -and $frame.StderrLength -eq 0
    $script:pending = JsonBytes ([ordered]@{
        phase=$Phase; pid=$result.Pid; created=[string]$result.Created; exited=[string]$result.Exited
        terminal=$result.Terminal; stdoutEof=$result.OutEof; stderrEof=$result.ErrEof
        exitCode=$result.ExitCode; timeout=$result.TimedOut; issue=(Small-Issue $result.Error)
    }) 320
    Require $complete 'PHASE_NOT_CONFIRMED'
    $count=$frame.Render($script:pending,$null)
    [CC02SyntheticRunner.Native]::WriteRecordPrefix($meter,$journal,$frame.Wire,$count)
    $script:journalBytes += $count
    $script:pending = $null
    if ($Phase -ne 'Writer') {
        [CC02SyntheticRunner.Native]::Close($meter,$result.OriginalProcess)
        [void]$owned.Remove($result.OriginalProcess)
    }
    $observed = ConvertFrom-Json -InputObject ($utf8.GetString($frame.Stdout,0,$frame.StdoutLength)) -AsHashtable -ErrorAction Stop
    $roleSid = if ($Phase -in @('ObserverBefore','ObserverAfter')) {$ordinarySid} else {$ownerSid}
    Require ($observed.schema -ceq 'cc02-slot-phase-2' -and $observed.phase -ceq $Phase -and
        $observed.verdict -ceq 'PASS' -and $observed.tokenSid -ceq $roleSid -and $observed.initialSha -ceq $initialSha -and
        $observed.sourceSha -ceq $ProbeSha256 -and $observed.bootId -ceq $boot -and $observed.run -ceq $run -and
        $observed.pid -eq $result.Pid -and $observed.created -ceq [string]$result.Created -and
        $observed.bCreateCalls -eq 0 -and $observed.allowsLaunch -is [bool] -and -not $observed.allowsLaunch) 'PHASE_RECEIPT_SCOPE'
    return @{ Native=$result; Child=$observed }
}
function Assert-CredentialBuffer($Password) {
    # Bound the named credential store and its temporary UTF-16 copy.
    # The operating system and CLR resident cost still belongs to R5.
    Require ((2L*($Password.Length+1)) -le 1024) 'CREDENTIAL_NAMED_BUFFER_LIMIT'
}
function Open-Evidence($Budget,$Pipes) {
    foreach($entry in @(@('ctl',[IO.Pipes.PipeDirection]::InOut),@('raw',[IO.Pipes.PipeDirection]::Out))) {
        $Budget.Charge()
        $pipe=[IO.Pipes.NamedPipeClientStream]::new('.',"cc02-slot-$EvidenceId-$($entry[0])",$entry[1],
            [IO.Pipes.PipeOptions]::Asynchronous,[Security.Principal.TokenImpersonationLevel]::Identification)
        $Pipes.Add($pipe)
        $Budget.Charge()
        $pipe.Connect(2000)
    }
    $recipient = if($DescribeAdmission){$OrdinaryHostPid}else{$SupervisorPid}
    $channel=[CC02SyntheticRunner.Native+Evidence]::new($Budget,$Pipes[0],$Pipes[1],$recipient)
    if($DescribeAdmission){Require ($channel.Note($Budget,1,1,0,0,0,0,$true)) 'ENTRY_ACK_UNKNOWN'}
    return $channel
}

function Close-Evidence($Budget,$Pipes) {
    $complete=$true
    foreach($pipe in $Pipes) {
        try { [CC02SyntheticRunner.Native]::Close($Budget,$pipe,$true) }
        catch { $complete=$false }
    }
    return $complete
}

function Invoke-DescriptorAdmission {
    Require ($DescribeAdmission -and $IsWindows -and [Environment]::Is64BitProcess) 'APPROVED_ADMISSION_REQUIRED'
    Require (-not ('CC02SyntheticRunner.Native' -as [type])) 'FRESH_RUNNER_HOST_REQUIRED'
    Add-Type -TypeDefinition $nativeSource -ErrorAction Stop
    $script:nativeSource=$null
    $b = [CC02SyntheticRunner.Budget]::new($ProbeLength,$true)
    $pins=[Collections.Generic.List[IDisposable]]::new()
    $pass=$null
    $state='UNKNOWN'
    $issue=$null
    $candidate=$null
    $credentialState='NOT_ATTEMPTED'
    $credentialFailure=$null
    $credentialWin32=$null
    $pipes=[Collections.Generic.List[IO.Pipes.NamedPipeClientStream]]::new()
    $channel=$null
    $stage=1
    try {
        $b.StartWork([Diagnostics.Stopwatch]::GetTimestamp())
        $channel=Open-Evidence $b $pipes
        $b.Charge(1,512)
        $who=[Security.Principal.WindowsIdentity]::GetCurrent()
        try {
            $admin=[Security.Principal.WindowsPrincipal]::new($who)
            Require ($who.User.Value -ceq $ordinarySid -and $admin.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) 'TRUSTED_ADMIN_SCOPE'
            [CC02SyntheticRunner.Native]::RequireImpersonate($b,$who.Token)
        } finally {$b.Charge(1,0,0,$true);$who.Dispose()}
        $ordinary=[CC02SyntheticRunner.Native]::OrdinaryToken($b,$OrdinaryHostPid,$OrdinaryHostCreated,$OrdinaryHostImage)
        $pins.Add($ordinary)
        $stage=2
        $channel.CredentialStage($b,10)
        try {
            $pass=[CC02SyntheticRunner.Native]::ReadAdmissionCredential($b,$AdmissionCredentialTarget)
            $credentialState='READY'
        } catch {
            $credentialState='UNAVAILABLE_OR_MISMATCH'
            $why=$_.Exception
            while($null -ne $why.InnerException){$why=$why.InnerException}
            $credentialFailure='CREDENTIAL_UNCLASSIFIED'
            if($why -is [ComponentModel.Win32Exception]){
                $credentialFailure='CREDENTIAL_READ_WIN32'
                $credentialWin32=$why.NativeErrorCode
            } elseif($why.Message -cin @(
                'CREDENTIAL_TARGET_SCOPE','CREDENTIAL_ITEM_MISSING','CREDENTIAL_GENERIC_REQUIRED',
                'CREDENTIAL_PERSISTENCE_UNSUPPORTED','CREDENTIAL_EXTRA_METADATA','CREDENTIAL_TARGET_MISMATCH',
                'CREDENTIAL_USER_MISMATCH','CREDENTIAL_ENCODING','OUTER_WORK_BUDGET','OUTER_TAIL_BUDGET',
                'ADMISSION_DEADLINE','WORK_PREFIX_STOPPED')){
                $credentialFailure=$why.Message
            }
            $channel.CredentialStage($b,12)
            throw
        }
        $channel.CredentialStage($b,11)
        $stage=3
        Assert-CredentialBuffer $pass
        $stage=4
        $pinned=@{}
        foreach($e in $folders.GetEnumerator()){
            $v=$e.Value
            $h=[CC02SyntheticRunner.Native]::PinFolder($b,$v[0],$v[1],$v[2],$false)
            $pins.Add($h);$pinned[$e.Key]=$h
        }
        $pins.Add([CC02SyntheticRunner.Native]::PinFile($b,(SlotPath 'tool'),$ProbeLength,$ProbeSha256,$false))
        $stage=5
        $candidate=[CC02SyntheticRunner.Native]::Describe($b,$channel,$pass,$ordinary,$pinned.staging,$pinned.authority)
        Require ([Diagnostics.Stopwatch]::GetTimestamp() -lt $b.Deadline) 'ADMISSION_WORK_LATE'
        $state='CANDIDATE_ONLY'
    } catch {
        $b.AbortWork()
        if($null -ne $channel){$channel.Fault($b,$stage,$_.Exception)}
        $issue='ADMISSION_PREFIX_UNCONFIRMED'
    } finally {
        $reverse=$pins.ToArray()
        [Array]::Reverse($reverse)
        foreach($h in $reverse){
            try { [CC02SyntheticRunner.Native]::Close($b,$h,$true) }
            catch { $state='UNKNOWN';$issue='ADMISSION_CLOSE_UNCONFIRMED' }
        }
        if($null -ne $pass){$pass.Dispose()}
    }
    $report = JsonBytes ([ordered]@{
        schema='cc02-slot-admission-candidates-1';status=$state;issue=$issue
        approvalSha=$AdmissionApprovalSha256;probeSha=$ProbeSha256;probeLength=$ProbeLength
        ordinaryHostPid=$OrdinaryHostPid;ordinaryHostCreated=[string]$OrdinaryHostCreated
        actualLeafDescriptorVerified=$false;phaseLaunches=0
        credentialMode='WINCRED_GENERIC';credentialTarget=$AdmissionCredentialTarget;credentialState=$credentialState
        credentialPersistencePolicy=[CC02SyntheticRunner.Budget]::CredentialPersistencePolicy
        credentialObservedPersistence=$b.CredentialObservedPersistence
        credentialFailure=$credentialFailure;credentialWin32Status=$credentialWin32
        candidates=if ($state -eq 'CANDIDATE_ONLY'){$candidate}else{$null}
        workCalls=$b.Calls;readRequested=$b.Reads;tailCallsBeforeReport=$b.TailCalls
    }) 16384
    try {
        if($null -eq $channel){$state='UNKNOWN'}
        else {$channel.Finish($b,$report,$report.Length)}
    } catch {$state='UNKNOWN'}
    finally {if(-not (Close-Evidence $b $pipes)){$state='UNKNOWN'}}
    if($state -ne 'CANDIDATE_ONLY'){ exit 2 }
}

if ($DescribeAdmission) {
    Invoke-DescriptorAdmission
    return
}

$owned = [Collections.Generic.List[IDisposable]]::new()
$journal = $null
$script:journalBytes = 0L
$locator = $null
$password = $null
$meter = $null
$script:pending = $null
$script:birthFailure = $null
$frame = $null
$verdict = 'UNKNOWN'
$issue = $null
$pipes=[Collections.Generic.List[IO.Pipes.NamedPipeClientStream]]::new()
$evidence=$null
try {
    Require ($ExecuteApprovedRun -and $IsWindows -and [Environment]::Is64BitProcess) 'APPROVED_WINDOWS_RUN_REQUIRED'
    Require ($StagingSd -cne $PublishedSd) 'DISTINCT_DESCRIPTOR_PINS'
    # Late failure can share the fourth Probe with only the post-resume
    # closing set. Pre-resume failures can carry more handles, but at most
    # three earlier successful Probes have produced tails.
    $normalProbePlan=491+4*([int][Math]::Ceiling($ProbeLength/16KB)+4)-37+6-32
    $probeReadPlan=2563145+4*($ProbeLength-40427)+4*1080-43*(4096-320)+37*(400-32)-23*896-14*632+16-4*495616
    $runnerReadPlan=768930+$ProbeLength+1304-13*(4096-320)+3*(400-32)-7*632
    # Run HELLO 3 requires the successor supervisor's 19-call tail.
    $earlyTail=60+34+19
    $lateTail=82+27+19
    Require (($normalProbePlan+310+78) -le 896 -and [Math]::Max($earlyTail,$lateTail) -le 128) 'R2_PLAN_EXCEEDS_ENVELOPE'
    Require (($probeReadPlan+$runnerReadPlan+16384+43008+4096) -le (4MB-512KB)) 'R2_READ_PLAN_EXCEEDS_ENVELOPE'
    Require (-not ('CC02SyntheticRunner.Native' -as [type])) 'FRESH_RUNNER_HOST_REQUIRED'
    # Offline compilation is required by the three-process residency allowance.
    # The launcher charges this fixed artifact read before entering the local work meter.
    $nativeSource=$null
    $nativePath=Join-Path $root 'tool\CC02_RUNNER_V12_NATIVE.dll'
    $nativeStream=[IO.FileStream]::new($nativePath,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
    try {
        Require ($nativeStream.Length -eq 43008) 'RUN_NATIVE_LENGTH'
        $nativeBytes=[byte[]]::new(43008)
        Require ($nativeStream.Read($nativeBytes,0,$nativeBytes.Length) -eq $nativeBytes.Length) 'RUN_NATIVE_SHORT_READ'
        $nativeDigest=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($nativeBytes)).ToLowerInvariant()
        Require ($nativeDigest -ceq '981fbb824e0320c2238e3fca0d8692ac5ac3d0da05b8c68f6b93500ee3844aed') 'RUN_NATIVE_SHA'
        $nativeAssembly=[Reflection.Assembly]::Load($nativeBytes)
        Require ($null -ne $nativeAssembly.GetType('CC02SyntheticRunner.Native',$false,$false)) 'RUN_NATIVE_TYPE'
    } finally {$nativeStream.Dispose();$nativeBytes=$null}
    $meter = [CC02SyntheticRunner.Budget]::new($ProbeLength)
    $start = [Diagnostics.Stopwatch]::GetTimestamp()
    $frequency=[Diagnostics.Stopwatch]::Frequency
    Require ($SupervisorWorkDeadline -gt $start -and $SupervisorTailDeadline -gt $SupervisorWorkDeadline -and
        $SupervisorWorkDeadline - $start -le 120*$frequency -and
        $SupervisorTailDeadline - $SupervisorWorkDeadline -le 30*$frequency) 'GLOBAL_SUPERVISOR_WINDOW'
    $meter.StartWork($start)
    $meter.Deadline=[Math]::Min($meter.Deadline,$SupervisorWorkDeadline)
    $meter.TailDeadline=[Math]::Min($meter.TailDeadline,$SupervisorTailDeadline)
    Require ($SupervisorPid -ne $PID -and $SupervisorPid -ne $OrdinaryHostPid) 'EXCLUSIVE_SUPERVISOR_ROLE'
    $evidence=Open-Evidence $meter $pipes
    $owned.Add($evidence.SelectRecipient($meter,$SupervisorPid,$SupervisorCreated,$SupervisorImage))
    $evidence.VerifyRunSupervisor($meter)
    Require ($evidence.Note($meter,1,3,0,0,0,0,$true)) 'RUN_SUPERVISOR_PROTOCOL_3_REQUIRED'
    $meter.Charge(1,512)
    $id=[Security.Principal.WindowsIdentity]::GetCurrent()
    try {
        $admin=[Security.Principal.WindowsPrincipal]::new($id)
        Require ($id.User.Value -ceq $ordinarySid -and $admin.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) 'TRUSTED_ADMIN_SCOPE'
        [CC02SyntheticRunner.Native]::RequireImpersonate($meter,$id.Token)
    } finally { $meter.Charge(); $id.Dispose() }
    $meter.Charge()
    Require ((Get-Service -Name seclogon -ErrorAction Stop).Status.ToString() -eq 'Running') 'SECONDARY_LOGON_REQUIRED'
    $ordinaryToken = $null
    $ordinaryParent = [CC02SyntheticRunner.Native]::BindOrdinaryDesktop($meter,$OrdinaryHostPid,$OrdinaryHostCreated,$OrdinaryHostImage,[ref]$ordinaryToken)
    $owned.Add($ordinaryParent)
    $owned.Add($ordinaryToken)
    $folderSeal=[ordered]@{}
    $syncPins=@{}
    foreach ($e in $folders.GetEnumerator()) {
        $v=$e.Value
        $maySync=$e.Key -in @('staging','published','authority')
        $handle=[CC02SyntheticRunner.Native]::PinFolder($meter,$v[0],$v[1],$v[2],$maySync)
        $owned.Add($handle)
        if($maySync){$syncPins[$e.Key]=$handle}
        $folderSeal[$e.Key]=@{id=$v[1];sd=$v[2]}
    }
    $imageFileId=''
    $owned.Add([CC02SyntheticRunner.Native]::PinFile($meter,$image,495616,$imageSha,$true,[ref]$imageFileId))
    Require ($imageFileId -ceq 'b15eeaec8deaec5e325c2200000001000000000000000000') 'INTERPRETER_FILE_ID_SCOPE'
    $protectedSourceId=''
    $owned.Add([CC02SyntheticRunner.Native]::PinFile($meter,(SlotPath 'tool'),$ProbeLength,$ProbeSha256,$false,[ref]$protectedSourceId))
    foreach ($name in @('stage','published','claim','fresh','initial','before','writer','restart','after')) {
        [CC02SyntheticRunner.Native]::RequireMissing($meter,(SlotPath $name))
    }
    $password = [CC02SyntheticRunner.Native]::ReadAdmissionCredential($meter,'G2/CC02/Descriptor/G2CC02SlotV1')
    Assert-CredentialBuffer $password
    # CREATE_NEW is the durable first-use gate. If this operation or its flush
    # is ambiguous, preserve the entry and the existing files.
    $journal=[CC02SyntheticRunner.Native]::NewRecord($meter,(SlotPath 'after'),$recordSddl,$true)
    $evidence.BindJournal($meter,$journal)
    $run=[Guid]::NewGuid().ToString('N')
    $boot=[Guid]::NewGuid().ToString('N')
    # This is a continuity ID for this live supervisor, not a claim about a
    # Windows reboot. The approved outer watchdog retains the same instance.
    Journal ([ordered]@{kind='cc02-admission-1';run=$run;bootId=$boot;approvalSha=$ExecutionApprovalSha256;sourceSha=$ProbeSha256})
    $initialSha = Write-Seal 'initial' (JsonBytes ([ordered]@{
        schema='cc02-slot-initial-2';run=$run;sourceSha=$ProbeSha256;ownerSid=$ownerSid
        bootId=$boot;fresh=$true;priorSuites=0;folders=$folderSeal
        sourceFileId=$protectedSourceId;sourceLength=$ProbeLength
        imageFileId=$imageFileId;imageSha256=$imageSha;imageLength=495616
        stagingSd=$StagingSd;publishedSd=$PublishedSd;claimSd=$ClaimSd
    }))
    $folderSeal=$null

    $frame=[CC02SyntheticRunner.Native+Frame]::new()
    $before = Invoke-Phase 'ObserverBefore' ''
    Require ($before.Child.facts.aAbsent -eq $true -and $before.Child.facts.bAbsent -eq $true -and
        $before.Child.facts.directoryRightsDenied -eq $true) 'FRESHNESS_NOT_CONFIRMED'
    $beforeSha = Write-Seal 'before' $frame.Stdout $frame.StdoutLength
    $frame.Release($before.Native)
    $before=$null
    $writer = Invoke-Phase 'Writer' $beforeSha
    $found = $writer.Child.facts
    $fixtureSha = HashBytes $fixture
    $claimSha = HashBytes ([Text.Encoding]::ASCII.GetBytes("CC02-SLOT-V1 CLAIM $run"+[char]10))
    $codes = @($found.raceCodes)
    Require ($found.publishedId -cmatch '\A[0-9a-f]{48}\z' -and $found.claimId -cmatch '\A[0-9a-f]{48}\z' -and
        $found.stageId -ceq $found.publishedId -and $found.pendingPublishSd -ceq $StagingSd -and
        $found.fixtureSha -ceq $fixtureSha -and $found.claimSha -ceq $claimSha -and $found.moveWin32 -eq 0 -and
        $found.stageFlush -eq $true -and $found.stageWriteHandleClosed -eq $true -and $found.claimFlush -eq $true -and
        $codes.Count -eq 2 -and @($codes|Where-Object {$_ -eq 0}).Count -eq 1 -and
        @($codes|Where-Object {$_ -in @(80,183)}).Count -eq 1) 'WRITER_WITNESS_INCOMPLETE'
    $writerSha = Write-Seal 'writer' $frame.Stdout $frame.StdoutLength
    $meter.Deadline = [Math]::Min($SupervisorWorkDeadline,
        [Math]::Min($start+120*$frequency,[Diagnostics.Stopwatch]::GetTimestamp()+60*$frequency))
    $acl = [CC02SyntheticRunner.Native]::PublishAcl($meter,$writer.Native,$ordinaryToken,$writer.Native.WriterToken,
        $found.publishedId,$fixtureSha,$StagingSd,$PublishedSd)
    Require ($acl.Confirmed -and $acl.Id -ceq $found.publishedId -and $acl.StageSd -ceq $StagingSd -and
        $acl.PublishedSd -ceq $PublishedSd) 'PUBLICATION_ACL_UNKNOWN'
    [CC02SyntheticRunner.Native]::Close($meter,$writer.Native.WriterToken)
    [void]$owned.Remove($writer.Native.WriterToken)
    [CC02SyntheticRunner.Native]::Close($meter,$ordinaryToken)
    [void]$owned.Remove($ordinaryToken)
    foreach ($name in @('staging','published','authority')) {
        $v=$folders[$name]
        [CC02SyntheticRunner.Native]::SyncFolder($meter,$syncPins[$name],$v[1],$v[2])
    }
    $restartSha = Write-Seal 'restart' (JsonBytes ([ordered]@{
        schema='cc02-slot-restart-2';run=$run;sourceSha=$ProbeSha256;initialSha=$initialSha;bootId=$boot
        beforeSha=$beforeSha;writerSha=$writerSha;oldPid=$writer.Native.Pid
        oldCreated=[string]$writer.Native.Created;oldExited=[string]$writer.Native.Exited;oldExitCode=$writer.Native.ExitCode
        originalTerminalObserved=$true;originalStdoutEof=$true;originalStderrEof=$true;suiteContinuity=$true
        stageSync=$true;publishedSync=$true;authoritySync=$true
        claimId=$found.claimId;claimSha=$claimSha;publishedId=$acl.Id;fixtureSha=$fixtureSha
        stagingSd=$acl.StageSd;publishedSd=$acl.PublishedSd;publishedAclConfirmed=$true
    }))
    [CC02SyntheticRunner.Native]::Close($meter,$writer.Native.OriginalProcess)
    [void]$owned.Remove($writer.Native.OriginalProcess)
    $frame.Release($writer.Native)
    $found=$writer=$codes=$beforeSha=$writerSha=$fixtureSha=$claimSha=$acl=$null
    foreach ($phase in @('Recovery','ObserverAfter')) {
        $after=Invoke-Phase $phase $restartSha
        $a=$after.Child.facts
        Require ($a.a -ceq 'CONSUMED' -and $a.b -ceq 'NOT_CONSUMED' -and $a.simulatedU -ceq 'UNKNOWN') 'CONSUMPTION_NOT_CONFIRMED'
        $frame.Release($after.Native)
        $after=$a=$null
    }
    $verdict='PASS'
} catch {
    if ($null -ne $meter) { $meter.AbortWork() }
    $issue = Small-Issue ($_.Exception.GetType().Name)
    if ($_.Exception.Message -cmatch '\A[A-Z][A-Z0-9_]{0,95}\z') { $issue=$_.Exception.Message }
} finally {
    $handles=$owned.ToArray()
    [Array]::Reverse($handles)
    foreach ($h in $handles) {
        try { [CC02SyntheticRunner.Native]::Close($meter,$h,$true) }
        catch { $verdict='UNKNOWN'; $issue='OWNERSHIP_OR_TAIL_UNCONFIRMED' }
    }
    if ($null -ne $password) {
        try { $meter.Charge(1,0,0,$true); $password.Dispose() }
        catch { $verdict='UNKNOWN'; $issue='CREDENTIAL_CLOSE_UNCONFIRMED' }
        $password=$null
    }
    if ($null -ne $journal) {
        try {
            if ($null -ne $script:pending) {
                # An already issued append can have an unknown effect. Never
                # replay its body. Preserve the prefix to the independent host.
                $verdict='UNKNOWN'
            }
            $final=[ordered]@{kind='cc02-final-1';verdict=$verdict;issue=$issue
                starts=$meter.Starts;daclCalls=$meter.DaclCalls;normalReads=$meter.Reads;normalCalls=$meter.Calls
                tailReads=$meter.TailReads;tailCalls=$meter.TailCalls;preResumeFailure=$script:birthFailure
                scope='PROCESS_RECREATION_ONLY'}
            if ($null -ne $script:pending -and $null -ne $frame -and $frame.StderrLength -gt 0) {
                # A stderr-bearing phase cannot have issued the normal phase append.
                $header=JsonBytes $final 320
                $count=$frame.Render($script:pending,$header)
                $offset=$script:journalBytes
                [CC02SyntheticRunner.Native]::WriteRecordPrefix($meter,$journal,$frame.Wire,$count,$true)
                $script:journalBytes += $count
                $digest=[Convert]::FromHexString([CC02SyntheticRunner.Native]::ShaPrefix($frame.Wire,$count))
                $locator=@{ offset=$offset; length=$count; digest=$digest }
                $script:pending=$null
            } else {
                Journal $final -Tail
            }
        } catch { $verdict='UNKNOWN'; $issue='JOURNAL_TAIL_UNKNOWN' }
        try { [CC02SyntheticRunner.Native]::Close($meter,$journal,$true) }
        catch {$verdict='UNKNOWN';$issue='JOURNAL_CLOSE_UNKNOWN'}
    }
}
if ($null -ne $meter -and $null -ne $evidence) {
    try {
        if ($null -ne $locator) {
            $evidence.FinishLocator($meter,$locator.offset,$locator.length,$locator.digest)
        } elseif ($null -ne $script:pending) {
            $header=JsonBytes ([ordered]@{Verdict=$verdict;Issue=$issue}) 256
            $count=$frame.Render($script:pending,$header)
            $evidence.Finish($meter,$frame.Wire,$count)
        } else {
            $report=JsonBytes ([ordered]@{Verdict=$verdict;Issue=$issue;UnsealedPrefix=$null}) 256
            $evidence.Finish($meter,$report,$report.Length)
        }
    } catch { $verdict='UNKNOWN' }
}
if($null -ne $meter -and -not (Close-Evidence $meter $pipes)){$verdict='UNKNOWN'}
if ($verdict -ne 'PASS') { exit 2 }
