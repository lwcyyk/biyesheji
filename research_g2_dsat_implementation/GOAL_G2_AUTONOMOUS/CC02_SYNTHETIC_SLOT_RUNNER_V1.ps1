#requires -Version 7.0
<#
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
Static execution blockers:
  normal: 706 probe calls + at least 234 outer calls > 896.
  outer close/seal tail: at least 62 calls > the reserved outer 32.
  Even with pooled reservations, probe success closes 12+17+19+19=67
  plus outer tail floor 62 exceed 128 before reporting to the console.
Normal lower bound: token 11, directory pins 40, image 13, probe 6,
name absence 9, initial admission 6; four phase/receipt pairs 88;
remaining seals 9, single-leaf conversion 34, directory sync 18.
Tail lower bound: donor closes 2, owned handles 12, phase closes 35,
four seals 4, leaf closes 3, sync closes 3, journal close and final flush 3.
These bounds exclude further native/managed accounting required by the
actual host. The fixed envelope stays unchanged. The runner refuses
admission before reading a password or starting a process.
after.json is one write-once opened framed JSON Lines journal (including on
failure). Each line is flushed before any subsequent phase is admitted.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][switch]$ExecuteApprovedRun,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{64}\z')][string]$ExecutionApprovalSha256,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{64}\z')][string]$ProbeSha256,
    [Parameter(Mandatory)][ValidateRange(40427,49152)][int]$ProbeLength,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{64}\z')][string]$StagingSd,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{64}\z')][string]$PublishedSd,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{64}\z')][string]$ClaimSd,
    [Parameter(Mandatory)][ValidateRange(1,2147483647)][int]$OrdinaryHostPid,
    [Parameter(Mandatory)][ValidateRange(1,[long]::MaxValue)][long]$OrdinaryHostCreated,
    [Parameter(Mandatory)][string]$OrdinaryHostImage
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = 'C:\ProgramData\G2-CC02-SlotQualification-V1'
$image = 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
$imageSha = 'd8f182560210d43baaf767d482ad1dc1207372522e91413b9d5e515a875e552d'
$ordinarySid = 'S-1-5-21-3999791725-3004789629-844009965-1001'
$ownerSid = 'S-1-5-21-3999791725-3004789629-844009965-1008'
$names = @{
    tool = 'tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V2.ps1'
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
    tool = @($root+'\tool','b15eeaec8deaec5eb5792100000088000000000000000000','c84a705b33a658fb95e8db5aa7105c9725fbc4dcb3ac71e52c578a8d7235da23')
    staging = @($root+'\staging','b15eeaec8deaec5e0483210000001b000000000000000000','3b480f9e1890d942ab98452f40f84b87cdc51e8a730003be05481d67751d7a87')
    published = @($root+'\published','b15eeaec8deaec5e5d0322000000d3000000000000000000','97949a1bdbecf66ed389f55ded337f67a33d280b357361b94086b4443aa78a95')
    authority = @($root+'\authority','b15eeaec8deaec5e5f5a22000000bb010000000000000000','cb8548511dd94ab06c915ae0fd3630982bc311c3b657040a21dec78d9df15834')
    verifier = @($root+'\verifier','b15eeaec8deaec5e587422000000a3010000000000000000','c84a705b33a658fb95e8db5aa7105c9725fbc4dcb3ac71e52c578a8d7235da23')
}
$utf8 = [Text.UTF8Encoding]::new($false,$true)
$fixture = [byte[]] @(83,89,78,45,65,33,10)
$recordSddl = 'O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;FR;;;'+$ordinarySid+')(A;;FR;;;'+$ownerSid+')'

$nativeSource = @'
using System;
using System.Collections.Generic;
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
using System.Threading.Tasks;
using Microsoft.Win32.SafeHandles;

namespace CC02SyntheticRunner {
    public sealed class Budget {
        readonly object gate = new object();
        readonly int readCap;
        public long Deadline;
        public readonly long TailDeadline;
        public int Calls, Reads, Writes, TailCalls, TailReads, TailWrites;
        public int Starts, DaclCalls;
        public Budget(int probeLength, long start) {
            // Probe V1 proof: 2,698,313 B and 706 calls. V2 adds
            // descriptor- and receipt-comparisons, no APIs, and at most
            // (probeLength-40427) further bytes per phase.
            readCap = 3670016 - 2698313 - 4 * (probeLength - 40427);
            Deadline = start + 60 * Stopwatch.Frequency;
            TailDeadline = start + 150 * Stopwatch.Frequency;
        }
        public void Charge(int calls=1, int read=0, int write=0, bool tail=false) {
            lock (gate) {
                if (Stopwatch.GetTimestamp() >= (tail ? TailDeadline : Deadline))
                    throw new TimeoutException("ADMISSION_DEADLINE");
                if (tail) {
                    if (TailCalls+calls>32 || TailReads+read>131072 || TailWrites+write>131072)
                        throw new InvalidOperationException("OUTER_TAIL_BUDGET");
                    TailCalls+=calls; TailReads+=read; TailWrites+=write;
                } else {
                    // Explicit run-wide normal cap; reserve 64 KiB for probe
                    // writers outside this supervisor's 320 KiB write cap.
                    if (Calls+calls>190 || Reads+read>readCap || Writes+write>327680)
                        throw new InvalidOperationException("OUTER_WORK_BUDGET");
                    Calls+=calls; Reads+=read; Writes+=write;
                }
            }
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
        struct ProcessInfo { public IntPtr Process,Thread; public int Pid,Tid; }
        [StructLayout(LayoutKind.Sequential)]
        struct Mapping { public uint Read,Write,Execute,All; }

        [DllImport("kernel32.dll", CharSet=CharSet.Unicode, ExactSpelling=true, SetLastError=true)]
        static extern SafeFileHandle CreateFileW(string path,uint access,uint share,IntPtr security,uint mode,uint flags,IntPtr template);
        [DllImport("kernel32.dll",SetLastError=true)] static extern SafeFileHandle OpenProcess(uint access,bool inherit,int pid);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetProcessTimes(SafeFileHandle h,out long created,out long exited,out long kernel,out long user);
        [DllImport("kernel32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)]
        static extern bool QueryFullProcessImageNameW(SafeFileHandle h,uint flags,StringBuilder name,ref int size);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool GetFileInformationByHandleEx(SafeFileHandle h,int kind,[Out]byte[] info,uint size);
        [DllImport("kernel32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)]
        static extern uint GetFinalPathNameByHandleW(SafeFileHandle h,[Out]StringBuilder name,uint size,uint flags);
        [DllImport("kernel32.dll",SetLastError=true)] static extern uint ResumeThread(SafeFileHandle thread);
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
        [DllImport("advapi32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)]
        static extern bool CreateProcessAsUserW(SafeFileHandle token,string image,StringBuilder cmd,IntPtr processSa,IntPtr threadSa,
            bool inherit,uint flags,IntPtr environment,string directory,ref Startup si,out ProcessInfo pi);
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
        public static void Close(Budget b,IDisposable value) {
            if (value==null) return;
            b.Charge(tail:true);
            value.Dispose();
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
            byte[] sd=new byte[4096]; uint used;
            b.Charge(read:4096);
            Win(GetKernelObjectSecurity(h,7,sd,4096,out used));
            Need(used>0 && used<=4096,"DESCRIPTOR_BOUND");
            Array.Resize(ref sd,(int)used);
            return sd;
        }
        public static ObjectFacts Facts(Budget b,SafeFileHandle h,string path,bool directory,bool security=true,bool singleLink=true) {
            Need((Attr(b,h)&0x410)==(directory?0x10u:0u),"OBJECT_KIND_OR_REPARSE");
            CheckName(b,h,path);
            var id=new byte[24];
            b.Charge(read:id.Length);
            Win(GetFileInformationByHandleEx(h,18,id,24));
            var f=new ObjectFacts {Id=Convert.ToHexString(id).ToLowerInvariant()};
            if (!directory) {
                var st=new byte[24]; b.Charge(read:st.Length);
                Win(GetFileInformationByHandleEx(h,1,st,24));
                Need(st[20]==0 && (!singleLink || BitConverter.ToUInt32(st,16)==1),"FILE_LINK_OR_DELETE_PENDING");
                f.Length=BitConverter.ToInt64(st,8);
            }
            if (security) {f.Descriptor=Descriptor(b,h); f.Sd=Sha(f.Descriptor);}
            return f;
        }
        public static SafeFileHandle PinFolder(Budget b,string path,string id,string sd) {
            var h=Open(b,path,ReadControl|FileReadAttributes,3,true);
            try {
                var f=Facts(b,h,path,true);
                Need(f.Id==id && f.Sd==sd,"FOLDER_ID_OR_DACL");
                return h;
            } catch {Close(b,h);throw;}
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
        public static FileStream PinFile(Budget b,string path,int length,string sha,bool image) {
            var h=Open(b,path,ReadControl|FileReadAttributes|1,1,false);
            FileStream stream=null;
            try {
                Need(Facts(b,h,path,false,false,!image).Length==length,"PINNED_LENGTH");
                stream=OpenAsStream(h,FileAccess.Read);
                Need(HashBody(b,stream,length)==sha,"PINNED_DIGEST");
                return stream;
            } catch {if(stream!=null) Close(b,stream); else Close(b,h);throw;}
        }
        public static void RequireMissing(Budget b,string path) {
            b.Charge();
            var h=CreateFileW(path,0,7,IntPtr.Zero,3,NoReparse|BackupSemantics,IntPtr.Zero);
            int e=Marshal.GetLastWin32Error();
            if (!h.IsInvalid) {Close(b,h);throw new InvalidOperationException("PREPARED_NAME_IN_USE");}
            h.Dispose();
            if (e!=2) throw new Win32Exception(e);
        }
        static byte[] Sddl(string text) {
            var sd=new RawSecurityDescriptor(text);
            byte[] actual=new byte[sd.BinaryLength]; sd.GetBinaryForm(actual,0); return actual;
        }
        public static FileStream NewRecord(Budget b,string path,string sddl) {
            return OpenAsStream(Open(b,path,GenericWrite|ReadControl|FileReadAttributes,0,false,1,Sddl(sddl)),FileAccess.Write);
        }
        public static void WriteRecord(Budget b,FileStream stream,byte[] bytes,bool tail=false) {
            b.Charge(write:bytes.Length,tail:tail); stream.Write(bytes,0,bytes.Length);
            b.Charge(tail:tail); stream.Flush(true);
            if (Stopwatch.GetTimestamp()>=(tail?b.TailDeadline:b.Deadline))
                throw new TimeoutException("RECORD_FLUSH_LATE");
        }
        static int TokenInt(Budget b,SafeFileHandle h,int kind) {
            int x,used; b.Charge(read:4); Win(GetTokenInformation(h,kind,out x,4,out used)); return x;
        }
        static void CheckPrimary(Budget b,SafeFileHandle token,string expectedSid) {
            b.Charge(read:512);
            using var who=new WindowsIdentity(token.DangerousGetHandle());
            var principal=new WindowsPrincipal(who);
            Need(who.User.Value==expectedSid && !principal.IsInRole(WindowsBuiltInRole.Administrator) &&
                TokenInt(b,token,8)==1 && TokenInt(b,token,20)==0,"PRIMARY_TOKEN_SCOPE");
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
            try {
                long created,exited,kernel,user; b.Charge(read:32);
                Win(GetProcessTimes(process,out created,out exited,out kernel,out user));
                Need(created==expectedCreated && exited==0 &&
                    String.Equals(ImageName(b,process),expectedImage,StringComparison.OrdinalIgnoreCase),"APPROVED_ORDINARY_PROCESS");
                b.Charge(); Win(OpenProcessToken(process,0xA,out token));
                CheckPrimary(b,token,OrdinarySid);
                SafeFileHandle primary;
                b.Charge(); Win(DuplicateTokenEx(token,0xB,IntPtr.Zero,0,1,out primary));
                try { CheckPrimary(b,primary,OrdinarySid); return primary; }
                catch {Close(b,primary); throw;}
            } finally {Close(b,token);Close(b,process);}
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
            Need(Allowed(b,sd,token,1),"PUBLISHED_READ_REQUIRED");
            foreach(uint right in new uint[]{2,4,0x10,0x100,0x10000,0x40000,0x80000})
                Need(!Allowed(b,sd,token,right),"PUBLISHED_MUTATION_GRANTED");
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
                } finally {pin.Free();}
                var after=Facts(b,h,Published,false);
                var sd=new RawSecurityDescriptor(after.Descriptor,0);
                Need(after.Id==before.Id && after.Length==7 && after.Sd==publishedSd && after.Sd!=before.Sd &&
                    (sd.ControlFlags&ControlFlags.DiscretionaryAclProtected)!=0,"POSTSEAL_ID_OR_DACL");
                b.Charge();stream.Position=0;
                Need(HashBody(b,stream,7)==fixtureSha,"POSTSEAL_FIXTURE");
                ReleasedRights(b,after.Descriptor,ordinaryCheck);
                ReleasedRights(b,after.Descriptor,custodianCheck);
                return new AclReceipt {Confirmed=true,Id=after.Id,StageSd=before.Sd,PublishedSd=after.Sd};
            } finally {
                Close(b,custodianCheck);Close(b,ordinaryCheck);
                if(stream!=null) Close(b,stream); else Close(b,h);
            }
        }
        public static void SyncFolder(Budget b,string path,string id,string sd) {
            Need(path==Root+@"\staging" || path==Root+@"\published" || path==Root+@"\authority","SYNC_SCOPE");
            var h=Open(b,path,GenericWrite|ReadControl|FileReadAttributes,3,true);
            try {
                var f=Facts(b,h,path,true);
                Need(f.Id==id && f.Sd==sd,"SYNC_FOLDER_PIN");
                b.Charge(); Win(FlushFileBuffers(h));
            } finally {Close(b,h);}
        }

        sealed class Capture {
            public readonly byte[] Buffer;
            public int Count;
            public bool Eof;
            public Capture(int cap) {Buffer=new byte[cap+1];}
            public void Read(Budget b,Stream input) {
                while(Count<Buffer.Length) {
                    int ask=Math.Min(4096,Buffer.Length-Count);
                    b.Charge(read:ask);
                    int n=input.Read(Buffer,Count,ask);
                    if(n==0){Eof=true;return;}
                    System.Threading.Volatile.Write(ref Count,Count+n);
                }
                throw new InvalidOperationException("CHANNEL_OVERFLOW");
            }
            public byte[] Snapshot() {
                int n=Math.Min(System.Threading.Volatile.Read(ref Count),Buffer.Length-1);
                byte[] result=new byte[n]; Array.Copy(Buffer,result,n);return result;
            }
        }
        public sealed class PhaseReceipt {
            public int Pid;
            public uint ExitCode;
            public long Created, Exited;
            public bool Writer,Terminal,OutEof,ErrEof,TimedOut;
            public string Error;
            public byte[] Stdout,Stderr;
            public SafeFileHandle WriterToken, OriginalProcess;
        }
        const uint CREATE_SUSPENDED=4, CREATE_UNICODE_ENVIRONMENT=0x400, CREATE_NO_WINDOW=0x08000000;
        static AnonymousPipeServerStream Pipe(Budget b,PipeDirection direction) {
            // A CreatePipe and clear-inheritance operation are charged together.
            b.Charge(2);
            return new AnonymousPipeServerStream(direction,HandleInheritability.Inheritable);
        }
        static void CloseParentClient(Budget b,AnonymousPipeServerStream pipe) {
            b.Charge(tail:true); pipe.DisposeLocalCopyOfClientHandle();
        }
        public static PhaseReceipt Launch(Budget b,string phase,string image,string argv,SafeFileHandle ordinary,SecureString password) {
            bool ordinaryPhase=phase=="ObserverBefore" || phase=="ObserverAfter";
            Need(ordinaryPhase || phase=="Writer" || phase=="Recovery","PHASE_SCOPE");
            Need(image==@"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe" &&
                argv.Length<1024 && b.Starts<4,"EXACT_LAUNCH_SCOPE");
            var r=new PhaseReceipt {Writer=phase=="Writer"};
            var outData=new Capture(8192); var errData=new Capture(65536);
            AnonymousPipeServerStream output=null,error=null,input=null;
            SafeFileHandle process=null,thread=null,token=null;
            Task a=null,z=null;
            try {
                output=Pipe(b,PipeDirection.In);
                error=Pipe(b,PipeDirection.In);
                input=Pipe(b,PipeDirection.Out);
                var si=new Startup {
                    Size=Marshal.SizeOf<Startup>(), Flags=0x100,
                    StdIn=input.ClientSafePipeHandle.DangerousGetHandle(),
                    StdOut=output.ClientSafePipeHandle.DangerousGetHandle(),
                    StdErr=error.ClientSafePipeHandle.DangerousGetHandle()
                };
                ProcessInfo pi;
                const string env="PATH=C:\\Windows\\System32;C:\\Windows\0PSModulePath=C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\Modules\0SystemDrive=C:\0SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0";
                // Supply an explicit double-NUL Unicode environment.
                var envPtr=Marshal.StringToHGlobalUni(env);
                try {
                    uint flags=CREATE_SUSPENDED|CREATE_UNICODE_ENVIRONMENT|CREATE_NO_WINDOW;
                    b.Charge();
                    b.Starts++;
                    if(ordinaryPhase) {
                        // The execution approval must bind a dedicated host
                        // with only these three inheritable client handles.
                        Win(CreateProcessAsUserW(ordinary,image,new StringBuilder(argv),IntPtr.Zero,
                            IntPtr.Zero,true,flags,envPtr,Root,ref si,out pi));
                    } else {
                        var secret=Marshal.SecureStringToGlobalAllocUnicode(password);
                        try {
                            Win(CreateProcessWithLogonW("G2CC02SlotV1",Environment.MachineName,secret,0,
                                image,new StringBuilder(argv),flags,envPtr,Root,ref si,out pi));
                        } finally {Marshal.ZeroFreeGlobalAllocUnicode(secret);}
                    }
                } finally {Marshal.FreeHGlobal(envPtr);}
                process=new SafeFileHandle(pi.Process,true);
                thread=new SafeFileHandle(pi.Thread,true);
                r.Pid=pi.Pid;
                CloseParentClient(b,output);CloseParentClient(b,error);CloseParentClient(b,input);
                Close(b,input);input=null;
                long ignored;
                b.Charge(read:32);
                Win(GetProcessTimes(process,out r.Created,out r.Exited,out ignored,out ignored));
                Need(r.Created>0 && r.Exited==0 &&
                    String.Equals(ImageName(b,process),image,StringComparison.OrdinalIgnoreCase),"BIRTH_SCOPE");
                b.Charge();Win(OpenProcessToken(process,0xA,out token));
                CheckPrimary(b,token,ordinaryPhase?OrdinarySid:CustodianSid);
                a=Task.Run(()=>outData.Read(b,output));
                z=Task.Run(()=>errData.Read(b,error));
                b.Charge(); Need(ResumeThread(thread)==1,"SUSPEND_STATE");
                Close(b,thread);thread=null;
                b.Charge(); uint wait=WaitForSingleObject(process,b.Remaining());
                if(wait==258) throw new TimeoutException("PROCESS_WAIT_TIMEOUT");
                Need(wait==0,"PROCESS_WAIT_NOT_CONFIRMED");
                long sameCreated;
                b.Charge(read:32); Win(GetProcessTimes(process,out sameCreated,out r.Exited,out ignored,out ignored));
                b.Charge(read:4); Win(GetExitCodeProcess(process,out r.ExitCode));
                Need(sameCreated==r.Created && r.Exited>=r.Created,"TERMINAL_IDENTITY");
                r.Terminal=true;
                if(!Task.WaitAll(new[]{a,z},(int)b.Remaining()))
                    throw new TimeoutException("PIPE_EOF_TIMEOUT");
                Need(outData.Eof && errData.Eof,"BOTH_EOF_REQUIRED");
                if (r.Writer) {r.WriterToken=token;token=null;}
            } catch (Exception e) {
                r.Error=e is Win32Exception w ? "WIN32_"+w.NativeErrorCode : e.GetType().Name;
                r.TimedOut=e is TimeoutException;
            } finally {
                r.OutEof=outData.Eof;r.ErrEof=errData.Eof;
                // Copy the observed raw prefixes before relinquishing pipe
                // ownership. If a reader still runs, this is UNKNOWN.
                r.Stdout=outData.Snapshot();r.Stderr=errData.Snapshot();
                r.OriginalProcess=process;
                foreach(var resource in new IDisposable[]{token,thread,input,output,error}) {
                    try {Close(b,resource);}
                    catch {r.Error="CLEANUP_UNCONFIRMED";}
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
function Write-Seal([string]$Name,[byte[]]$Bytes) {
    Require ($Name -in @('initial','before','writer','restart') -and $Bytes.Length -le 8192) 'SEAL_SCOPE'
    $file = [CC02SyntheticRunner.Native]::NewRecord($meter,(SlotPath $Name),$recordSddl)
    try { [CC02SyntheticRunner.Native]::WriteRecord($meter,$file,$Bytes) }
    finally { [CC02SyntheticRunner.Native]::Close($meter,$file) }
    return (HashBytes $Bytes)
}
function Journal($Object,[switch]$Tail) {
    $line = JsonBytes $Object 110592
    [CC02SyntheticRunner.Native]::WriteRecord($meter,$journal,$line,[bool]$Tail)
}
function Invoke-Phase([string]$Phase,[string]$EvidenceSha) {
    $argv = '"'+$image+'" -NoLogo -NoProfile -NonInteractive -File "'+(SlotPath 'tool') +
        '" -Phase '+$Phase+' -InitialSha256 '+$initialSha+' -SourceSha256 '+$ProbeSha256+' -BootId '+$boot+
        ' -WorkDeadlineTicks '+$meter.Deadline+' -CleanupDeadlineTicks '+$meter.TailDeadline
    if ($EvidenceSha) { $argv += ' -PhaseEvidenceSha256 '+$EvidenceSha }
    $result = [CC02SyntheticRunner.Native]::Launch($meter,$Phase,$image,$argv,$ordinaryToken,$password)
    if ($null -ne $result.WriterToken) { $owned.Add($result.WriterToken) }
    if ($null -ne $result.OriginalProcess) { $owned.Add($result.OriginalProcess) }
    $prefix = [ordered]@{
        phase=$Phase; pid=$result.Pid; created=[string]$result.Created; exited=[string]$result.Exited
        terminal=$result.Terminal; stdoutEof=$result.OutEof; stderrEof=$result.ErrEof
        exitCode=$result.ExitCode; timeout=$result.TimedOut; issue=$result.Error
        stdoutBase64=[Convert]::ToBase64String($result.Stdout)
        stderrBase64=[Convert]::ToBase64String($result.Stderr)
    }
    $script:pending = $prefix
    Journal $prefix
    $script:pending = $null
    if ($Phase -ne 'Writer' -and $null -ne $result.OriginalProcess -and $result.Terminal) {
        [CC02SyntheticRunner.Native]::Close($meter,$result.OriginalProcess)
        [void]$owned.Remove($result.OriginalProcess)
    }
    Require ($null -eq $result.Error -and $result.Terminal -and $result.OutEof -and $result.ErrEof -and
        -not $result.TimedOut -and $result.ExitCode -eq 0 -and $result.Stderr.Length -eq 0) 'PHASE_NOT_CONFIRMED'
    $observed = ConvertFrom-Json -InputObject ($utf8.GetString($result.Stdout)) -AsHashtable -ErrorAction Stop
    $roleSid = if ($Phase -in @('ObserverBefore','ObserverAfter')) {$ordinarySid} else {$ownerSid}
    Require ($observed.schema -ceq 'cc02-slot-phase-2' -and $observed.phase -ceq $Phase -and
        $observed.verdict -ceq 'PASS' -and $observed.tokenSid -ceq $roleSid -and $observed.initialSha -ceq $initialSha -and
        $observed.sourceSha -ceq $ProbeSha256 -and $observed.bootId -ceq $boot -and $observed.run -ceq $run -and
        $observed.pid -eq $result.Pid -and $observed.created -ceq [string]$result.Created -and
        $observed.bCreateCalls -eq 0 -and $observed.allowsLaunch -is [bool] -and -not $observed.allowsLaunch) 'PHASE_RECEIPT_SCOPE'
    return @{ Native=$result; Child=$observed }
}

$owned = [Collections.Generic.List[IDisposable]]::new()
$journal = $null
$password = $null
$meter = $null
$script:pending = $null
$verdict = 'UNKNOWN'
$issue = $null
try {
    Require ($ExecuteApprovedRun -and $IsWindows -and [Environment]::Is64BitProcess) 'APPROVED_WINDOWS_RUN_REQUIRED'
    Require ($StagingSd -cne $PublishedSd) 'DISTINCT_DESCRIPTOR_PINS'
    $outerNormalFloor = 234
    $probeNormal = 706
    Require ($outerNormalFloor + $probeNormal -le (1024-128)) 'R2_NORMAL_CALL_FLOOR_EXCEEDS_ENVELOPE'
    Require (62 -le (128-4*24)) 'R2_OUTER_TAIL_FLOOR_EXCEEDS_RESERVE'
    $id=[Security.Principal.WindowsIdentity]::GetCurrent()
    try {
        $admin=[Security.Principal.WindowsPrincipal]::new($id)
        Require ($id.User.Value -ceq $ordinarySid -and $admin.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) 'TRUSTED_ADMIN_SCOPE'
    } finally {$id.Dispose()}
    Require ((Get-Service -Name seclogon -ErrorAction Stop).Status.ToString() -eq 'Running') 'SECONDARY_LOGON_REQUIRED'
    Require (-not ('CC02SyntheticRunner.Native' -as [type])) 'FRESH_RUNNER_HOST_REQUIRED'
    Add-Type -TypeDefinition $nativeSource -ErrorAction Stop
    $password = Read-Host 'Synthetic G2CC02SlotV1 password (local only)' -AsSecureString
    # An interactive delay does not reset an already admitted suite. No
    # on-disk admission or process action precedes this first start timestamp.
    $start = [Diagnostics.Stopwatch]::GetTimestamp()
    $meter = [CC02SyntheticRunner.Budget]::new($ProbeLength,$start)
    $ordinaryToken = [CC02SyntheticRunner.Native]::OrdinaryToken($meter,$OrdinaryHostPid,$OrdinaryHostCreated,$OrdinaryHostImage)
    $owned.Add($ordinaryToken)
    $folderSeal=[ordered]@{}
    foreach ($e in $folders.GetEnumerator()) {
        $v=$e.Value
        $owned.Add([CC02SyntheticRunner.Native]::PinFolder($meter,$v[0],$v[1],$v[2]))
        $folderSeal[$e.Key]=@{id=$v[1];sd=$v[2]}
    }
    $owned.Add([CC02SyntheticRunner.Native]::PinFile($meter,$image,495616,$imageSha,$true))
    $owned.Add([CC02SyntheticRunner.Native]::PinFile($meter,(SlotPath 'tool'),$ProbeLength,$ProbeSha256,$false))
    foreach ($name in @('stage','published','claim','fresh','initial','before','writer','restart','after')) {
        [CC02SyntheticRunner.Native]::RequireMissing($meter,(SlotPath $name))
    }
    # CREATE_NEW is the durable first-use gate. If this operation or its flush
    # is ambiguous, preserve the entry and the existing files.
    $journal=[CC02SyntheticRunner.Native]::NewRecord($meter,(SlotPath 'after'),$recordSddl)
    $run=[Guid]::NewGuid().ToString('N')
    $boot=[Guid]::NewGuid().ToString('N')
    # This is a continuity ID for this live supervisor, not a claim about a
    # Windows reboot. The approved outer watchdog retains the same instance.
    Journal ([ordered]@{kind='cc02-admission-1';run=$run;bootId=$boot;approvalSha=$ExecutionApprovalSha256;sourceSha=$ProbeSha256})
    $initialSha = Write-Seal 'initial' (JsonBytes ([ordered]@{
        schema='cc02-slot-initial-2';run=$run;sourceSha=$ProbeSha256;ownerSid=$ownerSid
        bootId=$boot;fresh=$true;priorSuites=0;folders=$folderSeal
        stagingSd=$StagingSd;publishedSd=$PublishedSd;claimSd=$ClaimSd
    }))

    $before = Invoke-Phase 'ObserverBefore' ''
    Require ($before.Child.facts.aAbsent -eq $true -and $before.Child.facts.bAbsent -eq $true -and
        $before.Child.facts.directoryRightsDenied -eq $true) 'FRESHNESS_NOT_CONFIRMED'
    $beforeSha = Write-Seal 'before' $before.Native.Stdout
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
    $writerSha = Write-Seal 'writer' $writer.Native.Stdout
    $meter.Deadline = $start + 120 * [Diagnostics.Stopwatch]::Frequency
    $acl = [CC02SyntheticRunner.Native]::PublishAcl($meter,$writer.Native,$ordinaryToken,$writer.Native.WriterToken,
        $found.publishedId,$fixtureSha,$StagingSd,$PublishedSd)
    Require ($acl.Confirmed -and $acl.Id -ceq $found.publishedId -and $acl.StageSd -ceq $StagingSd -and
        $acl.PublishedSd -ceq $PublishedSd) 'PUBLICATION_ACL_UNKNOWN'
    foreach ($name in @('staging','published','authority')) {
        $v=$folders[$name]
        [CC02SyntheticRunner.Native]::SyncFolder($meter,$v[0],$v[1],$v[2])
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
    foreach ($phase in @('Recovery','ObserverAfter')) {
        $after=Invoke-Phase $phase $restartSha
        $a=$after.Child.facts
        Require ($a.a -ceq 'CONSUMED' -and $a.b -ceq 'NOT_CONSUMED' -and $a.simulatedU -ceq 'UNKNOWN') 'CONSUMPTION_NOT_CONFIRMED'
    }
    $verdict='PASS'
} catch {
    $issue = $_.Exception.GetType().Name
    if ($_.Exception.Message -cmatch '\A[A-Z][A-Z0-9_]{0,95}\z') { $issue=$_.Exception.Message }
} finally {
    $handles=$owned.ToArray()
    [Array]::Reverse($handles)
    foreach ($h in $handles) {
        try { [CC02SyntheticRunner.Native]::Close($meter,$h) }
        catch { $verdict='UNKNOWN'; $issue='OWNERSHIP_OR_TAIL_UNCONFIRMED' }
    }
    if ($null -ne $password) {$password.Dispose()}
    if ($null -ne $journal) {
        try {
            if ($null -ne $script:pending) {
                # An already issued append can have an unknown effect. Never
                # replay its body. Preserve the prefix to the independent host.
                $verdict='UNKNOWN'
            }
            Journal ([ordered]@{kind='cc02-final-1';verdict=$verdict;issue=$issue
                starts=$meter.Starts;daclCalls=$meter.DaclCalls;normalReads=$meter.Reads;normalCalls=$meter.Calls
                tailReads=$meter.TailReads;tailCalls=$meter.TailCalls;scope='PROCESS_RECREATION_ONLY'}) -Tail
        } catch { $verdict='UNKNOWN'; $issue='JOURNAL_TAIL_UNKNOWN' }
        try { [CC02SyntheticRunner.Native]::Close($meter,$journal) }
        catch {$verdict='UNKNOWN';$issue='JOURNAL_CLOSE_UNKNOWN'}
    }
}
if ($null -eq $meter) {
    [pscustomobject]@{Verdict=$verdict;Issue=$issue} | ConvertTo-Json -Compress
} else {
    try {
        $report = JsonBytes ([ordered]@{Verdict=$verdict;Issue=$issue;UnsealedPrefix=$script:pending}) 110592
        $meter.Charge(3,0,$report.Length,$true)
        $console = [Console]::OpenStandardOutput()
        $console.Write($report,0,$report.Length)
        $console.Flush()
    } catch { $verdict='UNKNOWN' }
}
if ($verdict -ne 'PASS') { exit 2 }
