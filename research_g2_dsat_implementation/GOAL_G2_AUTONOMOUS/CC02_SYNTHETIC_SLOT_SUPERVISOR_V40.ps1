#requires -Version 7.0
# Run protocol 6 receiver. The elevated caller owns the actual returned Runner handle and shared master.
# This file consumes a precreated protected receipt stream and does not dispatch the suite.
param(
    [Parameter(Mandatory)][Microsoft.Win32.SafeHandles.SafeFileHandle]$OriginalWorker,
    [Parameter(Mandatory)][Microsoft.Win32.SafeHandles.SafeFileHandle]$OriginalWorkerThread,
    [Parameter(Mandatory)][IO.FileStream]$Receipt,
    [Parameter(Mandatory)][byte[]]$Binder,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{32}\z')][string]$EvidenceId,
    [Parameter(Mandatory)][ValidateRange(1,2147483647)][int]$WorkerPid,
    [Parameter(Mandatory)][ValidateRange(1,[long]::MaxValue)][long]$WorkerCreated,
    [Parameter(Mandatory)][ValidateLength(1,511)][string]$WorkerImage,
    [Parameter(Mandatory)][long]$WorkDeadline,
    [Parameter(Mandatory)][long]$TailDeadline
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if (-not $IsWindows -or -not [Environment]::Is64BitProcess -or ('CC02RunReceiverV18' -as [type])) {throw 'FRESH_RECEIPT_HOST'}

$code=@'
using System;
using System.Buffers.Binary;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.IO.Pipes;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using Microsoft.Win32.SafeHandles;

internal sealed class CC02SealIoCustodyV1
{
    internal sealed class Observation
    {
        internal readonly bool Completed,Confirmed;
        internal readonly int Progress;
        internal readonly string Issue;
        internal Observation(bool completed,bool confirmed,int progress,string issue){
            Completed=completed;Confirmed=confirmed;Progress=progress;Issue=issue;
        }
    }

    readonly long deadline;
    readonly Task<Observation> task;
    int progress;
    int observed;

    CC02SealIoCustodyV1(SafeFileHandle owner,long deadline,Action<SafeFileHandle> write,Action<SafeFileHandle> sync){
        this.deadline=deadline;
        RequireTime();
        bool held=false;
        try{
            owner.DangerousAddRef(ref held);
            var lease=new SafeFileHandle(owner.DangerousGetHandle(),false);
            try{task=Task.Run(()=>RunSteps(owner,lease,write,sync));}
            catch{lease.Dispose();throw;}
        }catch{
            if(held)owner.DangerousRelease();
            throw;
        }
    }

    internal static CC02SealIoCustodyV1 Begin(SafeFileHandle file,byte[] data,int length,long deadline) =>
        BeginSteps(file,deadline,h=>RandomAccess.Write(h,data.AsSpan(0,length),0),h=>RandomAccess.FlushToDisk(h));

    // The caller supplies operations with the same lease and the same absolute deadline.
    internal static CC02SealIoCustodyV1 BeginSteps(SafeFileHandle handle,long deadline,Action<SafeFileHandle> write,
        Action<SafeFileHandle> sync) => new CC02SealIoCustodyV1(handle,deadline,write,sync);

    void RequireTime(){
        if(Stopwatch.GetTimestamp()>=deadline)throw new TimeoutException("RECEIPT_IO_DEADLINE");
    }

    Observation RunSteps(SafeFileHandle owner,SafeFileHandle lease,Action<SafeFileHandle> write,Action<SafeFileHandle> sync){
        try{
            RequireTime();Volatile.Write(ref progress,1);write(lease);Volatile.Write(ref progress,3);
            RequireTime();Volatile.Write(ref progress,7);sync(lease);Volatile.Write(ref progress,15);
            bool onTime=Stopwatch.GetTimestamp()<deadline;
            return new Observation(true,onTime,15,onTime?null:"RECEIPT_IO_COMPLETED_LATE");
        }catch(Exception failure) when(failure is IOException||failure is TimeoutException||
             failure is UnauthorizedAccessException||failure is InvalidOperationException){
            return new Observation(true,false,Volatile.Read(ref progress),failure.GetType().Name);
        }finally{lease.Dispose();owner.DangerousRelease();}
    }

    internal Observation ObserveOnce(){
        if(Interlocked.CompareExchange(ref observed,1,0)!=0)
            return new Observation(false,false,Volatile.Read(ref progress),"RECEIPT_IO_ALREADY_OBSERVED");
        long ticks=deadline-Stopwatch.GetTimestamp();
        int millis=ticks<=0?0:(int)Math.Min(150000,ticks*1000/Stopwatch.Frequency);
        try{
            if(task.IsCompleted||millis>0&&task.Wait(millis))return task.GetAwaiter().GetResult();
        }catch(AggregateException){
            return new Observation(true,false,Volatile.Read(ref progress),"RECEIPT_IO_ASYNC_ERROR");
        }
        return new Observation(false,false,Volatile.Read(ref progress),"RECEIPT_IO_PENDING");
    }

    // Read-only reconciliation of the real completion. It cannot update the original observation.
    internal Observation CompletedObservation(){
        if(!task.IsCompleted)return null;
        if(task.IsFaulted)return new Observation(true,false,Volatile.Read(ref progress),"RECEIPT_IO_ASYNC_ERROR");
        return task.GetAwaiter().GetResult();
    }
}

public static class CC02RunReceiverV18 {
    const int Magic=0x43325234, Width=48, Frames=10, Head=160, Terminal=56;
    const int PeakWidth=24, PeakTable=Head+Frames*Width+4*Terminal, Record=PeakTable+5*PeakWidth;
    const int ReceiptCellBytes=15360,JournalStart=131072,BinderBytes=9728,BootBytes=BinderBytes+8;
    const string BinderSha="a6dd833b17b882eebd401cbc507c56179c96a323413b2cc77d36165c0bbb5cbb";
    const ulong WorkingSetLimit=402653184,PrivateCommitLimit=268435456;
    const uint QueryWait=0x101000;
    const string Sid="S-1-5-21-3999791725-3004789629-844009965-1001";
    const string Custodian="S-1-5-21-3999791725-3004789629-844009965-1008";
    internal const string JournalDirectory=@"C:\ProgramData\G2-CC02-SlotQualification-V1\verifier";
    internal const string JournalLeaf="after.attempt10.json";
    internal const string Journal=JournalDirectory+@"\"+JournalLeaf;
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    struct Startup
    {
        public int Size;
        public string Reserved, Desktop, Title;
        public uint X, Y, XC, YC, XCount, YCount, Fill, Flags;
        public ushort Show, ReservedSize;
        public IntPtr ReservedBytes, In, Out, Err;
    }
    [StructLayout(LayoutKind.Sequential)]
    struct ProcessInfo { public IntPtr Process, Thread; public uint Pid, Tid; }

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, ExactSpelling = true, SetLastError = true)]
    static extern bool CreateProcessW(string app, StringBuilder argv, IntPtr process, IntPtr thread,
        bool inherit, uint flags, IntPtr environment, string directory, ref Startup startup, out ProcessInfo pi);
    internal sealed class CreatedWorker {
        internal readonly SafeFileHandle Process,Thread;
        internal readonly uint Pid,Tid;
        int consumed;
        private CreatedWorker(ProcessInfo actual){
            Process=new SafeFileHandle(actual.Process,true);Thread=new SafeFileHandle(actual.Thread,true);
            Pid=actual.Pid;Tid=actual.Tid;
        }
        internal static CreatedWorker Create(string image,StringBuilder command,string workingDirectory){
            var si=new Startup{Size=Marshal.SizeOf<Startup>()};
            Win(CreateProcessW(image,command,IntPtr.Zero,IntPtr.Zero,false,0x08000004,IntPtr.Zero,workingDirectory,ref si,out var actual));
            return new CreatedWorker(actual);
        }
        internal bool Take()=>Interlocked.CompareExchange(ref consumed,1,0)==0;
    }

    [DllImport("kernel32.dll",SetLastError=true)]
    static extern uint GetProcessId(SafeFileHandle p);
    [DllImport("kernel32.dll",SetLastError=true,EntryPoint="GetProcessId")]
    static extern uint GetProcessIdRaw(IntPtr p);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool GetProcessTimes(SafeFileHandle p,out long c,out long e,out long k,out long u);
    [DllImport("kernel32.dll",SetLastError=true,EntryPoint="GetProcessTimes")]
    static extern bool GetProcessTimesRaw(IntPtr p,out long c,out long e,out long k,out long u);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern uint WaitForSingleObject(SafeFileHandle p,uint ms);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool GetExitCodeProcess(SafeFileHandle p,out uint exit);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern uint GetProcessIdOfThread(SafeFileHandle thread);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern uint ResumeThread(SafeFileHandle thread);
    [DllImport("kernel32.dll",SetLastError=true,CharSet=CharSet.Unicode,ExactSpelling=true)]
    static extern bool QueryFullProcessImageNameW(SafeFileHandle p,uint flags,StringBuilder image,ref int size);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool GetNamedPipeClientProcessId(SafePipeHandle h,out uint pid);
    [StructLayout(LayoutKind.Sequential)]
    struct PipeAttributes {public int Size;public IntPtr Descriptor;public int Inherit;}
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)]
    static extern SafePipeHandle CreateNamedPipeW(string name,uint access,uint mode,uint instances,
        uint outputBytes,uint inputBytes,uint timeout,ref PipeAttributes security);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool DuplicateHandle(IntPtr source,SafeFileHandle master,SafeFileHandle target,
        out IntPtr result,uint rights,bool inherit,uint options);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool GetFileInformationByHandleEx(SafeFileHandle h,int kind,[Out]byte[] value,int size);
    [DllImport("kernel32.dll",SetLastError=true,CharSet=CharSet.Unicode,ExactSpelling=true)]
    static extern uint GetFinalPathNameByHandleW(SafeFileHandle h,StringBuilder path,int size,int flags);
    [DllImport("advapi32.dll",SetLastError=true)]
    static extern bool GetKernelObjectSecurity(SafeFileHandle h,uint fields,[Out]byte[] sd,int size,out int used);
    [DllImport("advapi32.dll",SetLastError=true)]
    static extern bool OpenProcessToken(SafeFileHandle p,uint rights,out SafeFileHandle token);
    [DllImport("advapi32.dll",SetLastError=true)]
    static extern bool GetTokenInformation(IntPtr token,int kind,out int value,int size,out int used);
    [StructLayout(LayoutKind.Sequential,Size=56)]
    struct ObjectBasic {public uint Attributes,GrantedAccess,HandleCount,PointerCount;}
    [DllImport("ntdll.dll")]
    static extern int NtQueryObject(IntPtr h,int kind,out ObjectBasic info,int size,out int used);

    [StructLayout(LayoutKind.Sequential)]
    struct MemoryCounters {
        public uint Size, Faults;
        public UIntPtr PeakWorkingSet, WorkingSet, QuotaPeakPaged, QuotaPaged, QuotaPeakNonPaged,
            QuotaNonPaged, Commit, PeakCommit, PrivateUsage;
    }
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool K32GetProcessMemoryInfo(SafeFileHandle process,ref MemoryCounters counts,uint size);

    internal interface IVerifiedMaster {
        bool MatchesAdopted(FileStream stream,byte[] expectedId);
    }

    public sealed class Outcome {
        public int result=2,stage,workCalls,workReads,workWrites,tailCalls,tailReads,tailWrites,phasesObserved;
        public bool workerTerminal,workerReleaseIssued,controlEof,rawEof,receiptFlushed,journalChecked,unadoptedHandoff;
        // The caller must retain the original Worker and these unresolved handles.
        // The receiver never terminates a child or treats closing a reference as a wait.
        public SafeFileHandle pendingPhase;
        public NamedPipeServerStream pendingControl,pendingRaw;
        internal SafePipeHandle pendingRawNative;
        public bool receiptWriteIssued,receiptSyncIssued;
        internal CC02SealIoCustodyV1 pendingReceipt;
        public bool internalPeaksAccepted,locatorObserved,journalGrantAttempted,journalHandleIssued;
        public string issue;
    }
    internal sealed class Meter {
        readonly long work,tail;
        public int Work,Read,Written,Tail,TailRead,TailWritten;
        public bool Closing;
        public Meter(long work,long tail){this.work=work;this.tail=tail;}
        public void RequireSealSpace(int length) {
            Need(Closing&&Tail+3<=19&&TailWritten+length<=13056,"RECEIVER_TAIL_BOUND");
        }
        public void Charge(int calls=1,int read=0,int write=0) {
            Need(Stopwatch.GetTimestamp()<(Closing?tail:work),"RECEIVER_DEADLINE");
            if(Closing) {
                Need(Tail+calls<=19&&TailRead+read<=102400&&TailWritten+write<=13056,"RECEIVER_TAIL_BOUND");
                Tail+=calls;TailRead+=read;TailWritten+=write;
            } else {
                Need(Work+calls<=78&&Read+read<=16384&&Written+write<=1024+BootBytes,"RECEIVER_WORK_BOUND");
                Work+=calls;Read+=read;Written+=write;
            }
        }
    }
    static void Need(bool ok,string message){if(!ok)throw new InvalidOperationException(message);}
    static void Win(bool ok){if(!ok)throw new Win32Exception(Marshal.GetLastWin32Error());}
    static int I(ReadOnlySpan<byte> b,int at)=>BinaryPrimitives.ReadInt32LittleEndian(b.Slice(at));
    static long L(ReadOnlySpan<byte> b,int at)=>BinaryPrimitives.ReadInt64LittleEndian(b.Slice(at));
    static void I(Span<byte> b,int at,int v)=>BinaryPrimitives.WriteInt32LittleEndian(b.Slice(at),v);
    static void L(Span<byte> b,int at,long v)=>BinaryPrimitives.WriteInt64LittleEndian(b.Slice(at),v);
    static int Millis(long time) {
        long ticks=time-Stopwatch.GetTimestamp();
        Need(ticks>0,"RECEIVER_DEADLINE");
        return (int)Math.Min(150000,Math.Max(1,ticks*1000/Stopwatch.Frequency));
    }
    static void Release(Meter m,IDisposable value) {
        if(value==null)return;
        m.Charge();
        value.Dispose();
    }
    static void Token(Meter m,WindowsIdentity who) {
        m.Charge(read:512);
        Need(who.User.Value==Sid&&new WindowsPrincipal(who).IsInRole(WindowsBuiltInRole.Administrator),"ELEVATED_OWNER_REQUIRED");
        m.Charge(read:4);Win(GetTokenInformation(who.Token,8,out int type,4,out int used));
        Need(type==1&&used==4,"PRIMARY_TOKEN_REQUIRED");
        m.Charge(read:4);Win(GetTokenInformation(who.Token,20,out int elevation,4,out used));
        Need(elevation==1&&used==4,"ELEVATED_TOKEN_REQUIRED");
    }
    static void PathAndDacl(Meter m,SafeFileHandle handle,string expected,bool journal) {
        var name=new StringBuilder(512);
        m.Charge(read:1024);
        uint n=GetFinalPathNameByHandleW(handle,name,512,0);
        Need(n>0&&n<512&&String.Equals(name.ToString(),@"\\?\"+expected,StringComparison.OrdinalIgnoreCase),"PROTECTED_FILE_PATH");
        var attributes=new byte[8];
        m.Charge(read:8);Win(GetFileInformationByHandleEx(handle,9,attributes,attributes.Length));
        Need((BitConverter.ToUInt32(attributes)&0x410)==0,"PROTECTED_FILE_KIND");
        CheckProtectedDescriptor(m,handle,journal);
    }

    static void CheckProtectedDescriptor(Meter m,SafeFileHandle handle,bool journal) {
        var sd=new byte[4096];
        m.Charge(read:4096);Win(GetKernelObjectSecurity(handle,7,sd,sd.Length,out int used));
        Need(used>=20&&used<=sd.Length,"PROTECTED_SD_LENGTH");
        var d=new RawSecurityDescriptor(sd,0);
        Need(d.Owner.Value=="S-1-5-32-544"&&d.Group.Value=="S-1-5-32-544"&&
            (d.ControlFlags&ControlFlags.DiscretionaryAclProtected)!=0,"PROTECTED_SD_OWNER");
        var acl=d.DiscretionaryAcl;
        Need(acl!=null&&acl.Count==(journal?4:3),"PROTECTED_SD_COUNT");
        int seen=0;
        foreach(var entry in acl) {
            var ace=entry as CommonAce;
            Need(ace!=null&&!ace.IsCallback&&ace.AceFlags==0&&ace.AceQualifier==AceQualifier.AccessAllowed,"PROTECTED_SD_ACE");
            int bit=ace.SecurityIdentifier.Value switch {
                "S-1-5-18"=>1, "S-1-5-32-544"=>2, Sid=>4, Custodian when journal=>8, _=>0
            };
            Need(bit!=0&&(seen&bit)==0&&ace.AccessMask==(bit<=2?0x1f01ff:0x120089),"PROTECTED_SD_SCOPE");
            seen|=bit;
        }
        Need(seen==(journal?15:7),"PROTECTED_SD_MISSING");
    }
    static readonly byte[] AuthorityVolume=Convert.FromHexString("b15eeaec8deaec5e");

    [StructLayout(LayoutKind.Sequential)]
    struct AuthorityIoStatus { internal IntPtr Status; internal UIntPtr Information; }

    [DllImport("ntdll.dll",ExactSpelling=true)]
    static extern int NtQueryInformationFile(SafeFileHandle handle,out AuthorityIoStatus status,[Out]byte[] info,uint bytes,int kind);

    internal static void VerifyAuthorityFileFacts(Meter meter,SafeFileHandle handle,byte[] actualFileId,string volumePath) {
        Need(actualFileId?.Length==24&&actualFileId.AsSpan(0,8).SequenceEqual(AuthorityVolume),"PROTECTED_FILE_VOLUME");
        var info=new byte[384];
        meter.Charge(read:info.Length+16);
        int native=NtQueryInformationFile(handle,out var io,info,(uint)info.Length,18);
        ulong used=io.Information.ToUInt64();
        Need(native==0&&used>=100&&used<=(ulong)info.Length,"PROTECTED_FILE_ALL_INFORMATION");
        uint n=BinaryPrimitives.ReadUInt32LittleEndian(info.AsSpan(96));
        uint attrs=BinaryPrimitives.ReadUInt32LittleEndian(info.AsSpan(32));
        Need(n>0&&(n&1)==0&&n<=used-100&&
            String.Equals(System.Text.Encoding.Unicode.GetString(info,100,(int)n),volumePath,
                StringComparison.OrdinalIgnoreCase),"PROTECTED_FILE_PATH");
        Need((attrs&0x410)==0&&info[60]==0&&info[61]==0,"PROTECTED_FILE_KIND");
    }

    internal static void VerifyAuthorityMaster(Meter meter,SafeFileHandle inherited,byte[] actualFileId) {
        VerifyAuthorityFileFacts(meter,inherited,actualFileId,Journal.Substring(2));
        CheckProtectedDescriptor(meter,inherited,true);
    }
    static byte[] ReadReservedJournalId(Meter m,SafeFileHandle master) {
        m.Charge(read:8);Need(RandomAccess.GetLength(master)==JournalStart,"SHARED_JOURNAL_RESERVATION");
        var actual=new byte[24];
        m.Charge(read:actual.Length);Win(GetFileInformationByHandleEx(master,18,actual,actual.Length));
        return actual;
    }

    internal static byte[] ConfirmedJournalId(Meter meter,FileStream stream,SafeFileHandle handle,byte[] expectedId,IVerifiedMaster verified) {
        if(verified==null)return ReadReservedJournalId(meter,handle);
        Need(stream!=null&&ReferenceEquals(stream.SafeFileHandle,handle)&&
            expectedId?.Length==24&&verified.MatchesAdopted(stream,expectedId),"SOURCE_BOOT_MASTER_ID");
        return expectedId;
    }

    internal sealed class PreparedReceipt {
        readonly Outcome owner;
        readonly FileStream original;
        readonly SafeFileHandle handle;
        readonly byte[] id;
        internal readonly Meter Accounting;
        int taken;

        PreparedReceipt(Outcome owner,FileStream original,SafeFileHandle handle,byte[] id,Meter accounting){
            this.owner=owner;this.original=original;this.handle=handle;this.id=(byte[])id.Clone();Accounting=accounting;
        }

        internal static PreparedReceipt Verify(Outcome owner,FileStream original,byte[] expectedId,
            IVerifiedMaster approved,long work,long tail,CC02ProtectedSupervisorProgramV2.Authority authority=null) {
            Need(owner!=null&&original!=null&&original.CanWrite&&approved!=null&&expectedId?.Length==24,
                "SOURCE_BOOT_MASTER_BIND");
            var meter=new Meter(work,tail);
            try {
                var same=original.SafeFileHandle;
                byte[] id=ConfirmedJournalId(meter,original,same,expectedId,approved);
                if(authority==null){
                    PathAndDacl(meter,same,Journal,true);
                    Need(meter.Work==3,"SOURCE_BOOT_PROTECTED_MASTER_COST");
                } else{
                    Need(approved is CC02OuterMasterTransferV4.Adoption adoption&&
                        adoption.CanReuseProtectedProof(original,authority),"SOURCE_BOOT_PROTECTED_AUTHORITY");
                }
                return new PreparedReceipt(owner,original,same,id,meter);
            } finally {
                owner.workCalls=meter.Work;owner.workReads=meter.Read;owner.workWrites=meter.Written;
            }
        }

        internal byte[] Take(Outcome outcome,FileStream stream,SafeFileHandle obtained){
            Need(ReferenceEquals(outcome,owner)&&ReferenceEquals(stream,original)&&ReferenceEquals(obtained,handle)&&
                !handle.IsInvalid&&!handle.IsClosed,"SOURCE_BOOT_PROTECTED_MASTER");
            Need(Interlocked.CompareExchange(ref taken,1,0)==0,"SOURCE_BOOT_PROTECTED_MASTER_REUSED");
            return (byte[])id.Clone();
        }
    }

    static long DuplicateJournal(Meter m,SafeFileHandle master,SafeFileHandle originalWorker,long stop) {
        Millis(stop);
        m.Charge();Win(DuplicateHandle(new IntPtr(-1),master,originalWorker,out var remote,0x00100084,false,0));
        long value=remote.ToInt64();
        Need(value>0,"SHARED_JOURNAL_DUPLICATE");
        return value;
    }

    static void ValidateBinder(byte[] binder) {
        Need(binder?.Length==BinderBytes&&Convert.ToHexString(SHA256.HashData(binder)).ToLowerInvariant()==BinderSha,
            "SOURCE_BOOT_BINDER_SHA");
    }

    static void SendBootstrap(Meter m,NamedPipeServerStream control,SafeFileHandle master,SafeFileHandle originalWorker,
        ref byte[] binder,long stop) {
        Need(binder?.Length==BinderBytes,"SOURCE_BOOT_BINDER_STATE");
        using var timer=new CancellationTokenSource(Millis(stop));
        var packet=new byte[BootBytes];
        binder.AsSpan().CopyTo(packet);
        m.Charge();Win(DuplicateHandle(new IntPtr(-1),master,originalWorker,out var remote,0x00100081,false,0));
        Need(remote.ToInt64()>0,"SOURCE_BOOT_HANDLE_DELIVERY");
        L(packet,BinderBytes,remote.ToInt64());
        m.Charge(write:packet.Length);
        control.WriteAsync(packet,0,packet.Length,timer.Token).GetAwaiter().GetResult();
        binder=null;
    }

    static PipeSecurity ReceiverPipeSecurity() {
        var acl=new PipeSecurity();
        acl.SetAccessRuleProtection(true,false);
        acl.AddAccessRule(new PipeAccessRule(new SecurityIdentifier("S-1-5-32-544"),PipeAccessRights.FullControl,AccessControlType.Allow));
        return acl;
    }

    static NamedPipeServerStream Pipe(Meter m,string name,PipeDirection direction) {
        var acl=ReceiverPipeSecurity();
        m.Charge();
        return NamedPipeServerStreamAcl.Create(name,direction,1,PipeTransmissionMode.Message,PipeOptions.Asynchronous,48,48,acl);
    }

    internal static SafePipeHandle CreateRawPipe(Meter m,string name,PipeSecurity acl) {
        var descriptor=acl.GetSecurityDescriptorBinaryForm();
        var pin=GCHandle.Alloc(descriptor,GCHandleType.Pinned);
        try {
            var attributes=new PipeAttributes{Size=Marshal.SizeOf<PipeAttributes>(),Descriptor=pin.AddrOfPinnedObject()};
            m.Charge();
            var read=CreateNamedPipeW(@"\\.\pipe\"+name,0x40080001,6,1,48,48,5000,ref attributes);
            if(read.IsInvalid){int error=Marshal.GetLastWin32Error();read.Dispose();throw new Win32Exception(error);}
            return read;
        } finally {pin.Free();}
    }

    internal static NamedPipeServerStream ConnectWorkerChannels(Meter m,NamedPipeServerStream control,SafePipeHandle raw,
        int workerPid,long work) {
        using(var window=new CancellationTokenSource(Millis(work))) {
            m.Charge();control.WaitForConnectionAsync(window.Token).GetAwaiter().GetResult();
        }
        m.Charge(read:4);Win(GetNamedPipeClientProcessId(control.SafePipeHandle,out uint ctlPid));
        Need(ctlPid==(uint)workerPid,"WORKER_CONTROL_PIPE_PEER");
        m.Charge(read:4);
        if(!GetNamedPipeClientProcessId(raw,out uint rawPid))throw new Win32Exception(Marshal.GetLastWin32Error(),"WORKER_RAW_PIPE_QUERY");
        Need(rawPid==(uint)workerPid,"WORKER_RAW_PIPE_PEER");
        // The sealed Worker bootstrap opens raw before ctl and keeps both open.
        return new NamedPipeServerStream(PipeDirection.In,true,true,raw);
    }

    static int Read(Meter m,NamedPipeServerStream pipe,byte[] target,int offset,int count,long stop) {
        using var timer=new CancellationTokenSource(Millis(stop));
        m.Charge(read:count);
        return pipe.ReadAsync(target,offset,count,timer.Token).GetAwaiter().GetResult();
    }
    static void Reply(Meter m,NamedPipeServerStream control,byte[] frame,int kind,int seq,bool allow,long stop,
        byte[] commitment=null,long journalHandle=0) {
        Array.Clear(frame);I(frame,0,Magic);I(frame,4,-kind);I(frame,8,seq);I(frame,12,allow?1:0);
        if(commitment!=null) {
            Need(allow&&commitment.Length==24&&kind==20&&journalHandle>0,"SHARED_JOURNAL_REPLY");
            L(frame,16,journalHandle);
            commitment.AsSpan().CopyTo(frame.AsSpan(24,24));
        }
        using var timer=new CancellationTokenSource(Millis(stop));
        m.Charge(write:Width);
        control.WriteAsync(frame,0,Width,timer.Token).GetAwaiter().GetResult();
    }
    internal static void ValidateInitialJournal(byte[] frame,int seq,int mode,byte[] master) {
        Need(frame.Length==Width&&seq==1&&mode==6&&I(frame,4)==20&&L(frame,40)==0&&
            frame.AsSpan(16,24).SequenceEqual(master),"SHARED_JOURNAL_REQUEST");
    }

    static SafeFileHandle Adopt(Meter m,ReadOnlySpan<byte> frame,int worker,int supervisor) {
        long value=L(frame,16),pid=L(frame,24),born=L(frame,32);
        Need(value>0&&pid>0&&pid<=int.MaxValue&&pid!=worker&&pid!=supervisor&&born>0&&L(frame,40)==0,"PHASE_HANDLE_FORMAT");
        var ptr=new IntPtr(value);
        m.Charge(read:56);Need(NtQueryObject(ptr,0,out var info,56,out int used)==0&&used==56&&info.GrantedAccess==QueryWait,"PHASE_HANDLE_RIGHTS");
        m.Charge(read:4);Need(GetProcessIdRaw(ptr)==pid,"PHASE_HANDLE_PID");
        m.Charge(read:32);Win(GetProcessTimesRaw(ptr,out long current,out long exited,out _,out _));
        Need(born==current&&exited==0,"PHASE_HANDLE_BIRTH");
        return new SafeFileHandle(ptr,true);
    }
    static bool End(Meter m,SafeFileHandle handle,long birth,int wait,Span<byte> output) {
        m.Charge();
        uint signaled=WaitForSingleObject(handle,(uint)wait);
        if(signaled==258)return false;
        Need(signaled==0,"WAIT_STATUS");
        m.Charge(read:32);Win(GetProcessTimes(handle,out long c,out long x,out _,out _));
        m.Charge(read:4);Win(GetExitCodeProcess(handle,out uint exit));
        Need(c==birth&&x>=c,"ACTUAL_EXIT_IDENTITY");
        Need(System.Buffers.Text.Utf8Formatter.TryFormat(c,output.Slice(8,20),out _)&&
             System.Buffers.Text.Utf8Formatter.TryFormat(x,output.Slice(28,20),out _),"ACTUAL_EXIT_WIDTH");
        I(output,0,1);I(output,4,unchecked((int)exit));
        return true;
    }

    static bool CapturePeak(Meter meter,SafeFileHandle process,Span<byte> row,long deadline) {
        Need(I(row,0)==0,"PEAK_ALREADY_OBSERVED");
        if(Stopwatch.GetTimestamp()>=deadline)return false;
        var counts=new MemoryCounters {Size=(uint)Marshal.SizeOf<MemoryCounters>()};
        Need(counts.Size==80,"PEAK_COUNTER_ABI");
        meter.Charge(read:80);
        if(!K32GetProcessMemoryInfo(process,ref counts,counts.Size)) {
            int error=Marshal.GetLastWin32Error();
            I(row,0,2);I(row,4,error);
            return false;
        }
        ulong working=counts.PeakWorkingSet.ToUInt64(),commit=counts.PeakCommit.ToUInt64();
        if(working==0||commit==0||working<counts.WorkingSet.ToUInt64()||commit<counts.PrivateUsage.ToUInt64()) {
            I(row,0,3);
            return false;
        }
        I(row,0,1);
        BinaryPrimitives.WriteUInt64LittleEndian(row.Slice(8),working);
        BinaryPrimitives.WriteUInt64LittleEndian(row.Slice(16),commit);
        return working<=WorkingSetLimit&&commit<=PrivateCommitLimit;
    }
    static int ReadFinalPayload(Meter meter,NamedPipeServerStream raw,ref byte[] receipt,byte[] digest,
        bool locator,bool phaseChainBound,int requested,long deadline) {
        if(locator)return Read(meter,raw,digest,0,digest.Length,deadline);
        Need(receipt.Length==Record&&requested>0&&requested<=11784&&
            (phaseChainBound||requested<=512),"FINAL_INLINE_STORAGE_BOUND");
        var expanded=new byte[Record+requested];
        receipt.AsSpan().CopyTo(expanded);
        receipt=expanded;
        return Read(meter,raw,receipt,Record,requested,deadline);
    }

    static void PreserveLocator(Outcome o,byte[] receipt,long position,int count,byte[] digest) {
        L(receipt,112,position);
        digest.AsSpan().CopyTo(receipt.AsSpan(120,32));
        I(receipt,152,count);
        o.locatorObserved=true;
    }
    static void CheckStoredLocator(Meter m,SafeFileHandle journal,Outcome o,bool phaseChainBound,byte[] receipt) {
        // A small offered reference can survive incomplete terminal evidence.
        // Materializing the body still requires the full original proof.
        if(!o.locatorObserved||!phaseChainBound||!o.workerTerminal||!o.rawEof||!o.controlEof)return;
        int requested=I(receipt,152);
        long position=L(receipt,112);
        var bytes=new byte[requested+1];
        m.Charge(read:bytes.Length);
        int got=RandomAccess.Read(journal,bytes,position);
        Need(got==requested&&SHA256.HashData(bytes.AsSpan(0,got)).AsSpan().SequenceEqual(receipt.AsSpan(120,32)),"JOURNAL_RANGE_DIGEST");
        o.journalChecked=true;
    }

    internal static void SealReceipt(Meter meter,Outcome outcome,SafeFileHandle output,byte[] payload,int length,long deadline) {
        Need(length>=Record&&length<=Record+11784&&length<=ReceiptCellBytes&&length<=payload.Length,
            "INDEPENDENT_RECEIPT_WIDTH");
        meter.RequireSealSpace(length);
        // Reserve one bounded observation and each allowed physical operation before the thread can issue it.
        meter.Charge(3,write:length);
        var attempt=CC02SealIoCustodyV1.Begin(output,payload,length,deadline);
        outcome.pendingReceipt=attempt;
        var observed=attempt.ObserveOnce();
        outcome.receiptWriteIssued=(observed.Progress&1)!=0;
        outcome.receiptSyncIssued=(observed.Progress&4)!=0;
        if(observed.Completed)outcome.pendingReceipt=null;
        outcome.receiptFlushed=observed.Confirmed;
        if(!observed.Confirmed){outcome.result=2;outcome.issue=observed.Issue??"RECEIPT_IO_UNKNOWN";}
    }

    static bool InternalPeaksPass(byte[] receipt) {
        ulong runnerWorking=0,runnerCommit=0,maxPhaseWorking=0,maxPhaseCommit=0;
        for(int i=0;i<5;i++) {
            var row=receipt.AsSpan(PeakTable+i*PeakWidth,PeakWidth);
            if(I(row,0)!=1||I(row,4)!=0)return false;
            ulong working=BinaryPrimitives.ReadUInt64LittleEndian(row.Slice(8));
            ulong commit=BinaryPrimitives.ReadUInt64LittleEndian(row.Slice(16));
            if(working==0||commit==0||working>WorkingSetLimit||commit>PrivateCommitLimit)return false;
            if(i==0){runnerWorking=working;runnerCommit=commit;}
            else {maxPhaseWorking=Math.Max(maxPhaseWorking,working);maxPhaseCommit=Math.Max(maxPhaseCommit,commit);}
        }
        return maxPhaseWorking<=WorkingSetLimit-runnerWorking&&maxPhaseCommit<=PrivateCommitLimit-runnerCommit;
    }

    public static Outcome Run(SafeFileHandle worker,SafeFileHandle thread,FileStream output,byte[] binder,string id,int workerPid,long workerBirth,string workerImage,
        long work,long tail) {
        Need(workerBirth>0,"PUBLIC_WORKER_BIRTH_REQUIRED");
        return Receive(new Outcome(),worker,thread,output,ref binder,id,workerPid,workerBirth,workerImage,work,tail,null,null);
    }

    // Called by this assembly's synchronous creator with the actual CreateProcess
    // references, the original reserved shared master, and a validated primary owner token.
    internal static Outcome RunCreated(Outcome observed,CreatedWorker creation,FileStream output,ref byte[] binder,
        PreparedReceipt prepared,string id,string workerImage,long work,long tail) {
        Need(observed!=null&&creation!=null&&prepared!=null,"SOURCE_BOOT_MASTER_BIND");
        Need(creation.Take(),"WORKER_CREATION_REUSED");
        return Receive(observed,creation.Process,creation.Thread,output,ref binder,id,checked((int)creation.Pid),
            0,workerImage,work,tail,creation,prepared);
    }

    internal static void VerifyWorkerPair(Meter meter,SafeFileHandle worker,SafeFileHandle thread,int pid,CreatedWorker creation) {
        Need(pid>0&&pid!=Environment.ProcessId,"WORKER_ORIGINAL_PID");
        if(creation!=null) {
            Need(ReferenceEquals(worker,creation.Process)&&ReferenceEquals(thread,creation.Thread)&&creation.Pid==(uint)pid&&
                creation.Tid>0,"WORKER_CREATION_PAIR");
        } else {
            meter.Charge(read:4);Need(GetProcessId(worker)==(uint)pid,"WORKER_ORIGINAL_PID");
            meter.Charge(read:4);Need(GetProcessIdOfThread(thread)==(uint)pid,"WORKER_ORIGINAL_THREAD");
        }
    }

    static Outcome Receive(Outcome o,SafeFileHandle worker,SafeFileHandle thread,FileStream output,ref byte[] binder,
        string id,int workerPid,long workerBirth,string workerImage,long work,long tail,CreatedWorker creation,PreparedReceipt prepared) {
        bool createdHere=creation!=null;
        var m=prepared?.Accounting??new Meter(work,tail);
        var receipt=new byte[Record];
        var controlFrame=new byte[Width];
        var sentinel=new byte[1];
        SafeFileHandle journal=null,phase=null,receiptHandle=null;

        int count=0,seq=0,offered=0,closed=0,requested=0,rawLen=0;
        bool locator=false,grant=false,receiptBound=false,workerBound=false,workerWaitIssued=false;
        bool phaseDenied=false,phaseChainBound=false;
        long position=0,phaseBirth=0;
        var digest=new byte[32];
        byte[] journalId=null;
        try {
            long now=Stopwatch.GetTimestamp();
            Need(tail>work&&work>now&&tail-now<=150*Stopwatch.Frequency,"WATCHDOG_WINDOW");
            Need(!worker.IsInvalid&&!worker.IsClosed&&!thread.IsInvalid&&!thread.IsClosed&&output.CanWrite,"ORIGINAL_RECEIVER_HANDLES");
            receiptHandle=output.SafeFileHandle;
            if(createdHere){
                journalId=prepared.Take(o,output,receiptHandle);
            } else {
                PathAndDacl(m,receiptHandle,Journal,true);
                journalId=ReadReservedJournalId(m,receiptHandle);
            }
            receiptBound=true;
            ValidateBinder(binder);
            if(!createdHere) {
                m.Charge();var identity=WindowsIdentity.GetCurrent();
                try {Token(m,identity);} finally {Release(m,identity);}
            }
            VerifyWorkerPair(m,worker,thread,workerPid,creation);
            m.Charge(read:32);Win(GetProcessTimes(worker,out long born,out long gone,out _,out _));
            Need(born>0&&gone==0&&(createdHere||born==workerBirth),"WORKER_ORIGINAL_BIRTH");
            workerBirth=born;
            var name=new StringBuilder(512);int n=512;
            m.Charge(read:1024);Win(QueryFullProcessImageNameW(worker,0,name,ref n));
            Need(String.Equals(name.ToString(),workerImage,StringComparison.OrdinalIgnoreCase),"WORKER_IMAGE");
            m.Charge();Win(OpenProcessToken(worker,0xA,out var wt));
            try {
                m.Charge();var who=new WindowsIdentity(wt.DangerousGetHandle());
                try {Token(m,who);} finally {Release(m,who);}
            } finally {Release(m,wt);}
            workerBound=true;
            var control=Pipe(m,"cc02-slot-"+id+"-ctl",PipeDirection.InOut);
            o.pendingControl=control;
            o.pendingRawNative=CreateRawPipe(m,"cc02-slot-"+id+"-raw",ReceiverPipeSecurity());
            Millis(work);
            m.Charge();o.workerReleaseIssued=true;
            Need(ResumeThread(thread)==1,"WORKER_SUSPEND_STATE");
            Release(m,thread);
            var raw=ConnectWorkerChannels(m,control,o.pendingRawNative,workerPid,work);
            o.pendingRaw=raw;
            o.pendingRawNative=null;
            m.Charge(read:4);
            Need(raw.ReadMode==PipeTransmissionMode.Message,"WORKER_RAW_READ_MODE");
            SendBootstrap(m,control,receiptHandle,worker,ref binder,work);
            while(true) {
                int got=Read(m,control,controlFrame,0,Width,work);
                if(got==0) {
                    o.controlEof=true;m.Closing=true;
                    o.rawEof=Read(m,raw,sentinel,0,1,tail)==0;
                    break;
                }
                Need(got==Width&&control.IsMessageComplete&&I(controlFrame,0)==Magic&&I(controlFrame,8)==++seq&&count<Frames,"CONTROL_FRAME");
                int kind=I(controlFrame,4),mode=I(controlFrame,12),at=Head+count*Width;
                controlFrame.AsSpan().CopyTo(receipt.AsSpan(at,Width));count++;
                o.stage=kind;
                if(kind==20) {
                    Need(!o.journalGrantAttempted&&journal==null&&offered==0,"SHARED_JOURNAL_REQUEST");
                    ValidateInitialJournal(controlFrame,seq,mode,journalId);
                    o.journalGrantAttempted=true;
                    long alias=DuplicateJournal(m,receiptHandle,worker,work);
                    o.journalHandleIssued=true;
                    Reply(m,control,controlFrame,kind,seq,true,work,journalId,alias);
                    journal=receiptHandle;
                } else if(kind==30) {
                    L(receipt,at+16,0);
                    o.unadoptedHandoff=true;
                    Need(!phaseDenied&&journal!=null&&mode==offered+1&&mode<=4,"PHASE_OFFER_SEQUENCE");
                    if(phase!=null) {
                        Need(End(m,phase,phaseBirth,0,receipt.AsSpan(Head+Frames*Width+(offered-1)*Terminal,Terminal)),"PREVIOUS_PHASE_UNRESOLVED");
                        try {phaseDenied=!CapturePeak(m,phase,receipt.AsSpan(PeakTable+offered*PeakWidth,PeakWidth),work);}
                        finally {Release(m,phase);phase=null;o.pendingPhase=null;closed++;}
                    }
                    phase=Adopt(m,controlFrame,workerPid,Environment.ProcessId);
                    o.pendingPhase=phase;
                    phaseBirth=L(controlFrame,32);
                    o.unadoptedHandoff=false;offered++;
                    Reply(m,control,controlFrame,kind,seq,!phaseDenied,work);
                } else if(kind==40) {
                    Need((mode==0||mode==1)&&L(controlFrame,40)==0&&
                        (seq>1||mode==0&&L(controlFrame,24)==0&&L(controlFrame,16)<=512),"FINAL_FRAME_KIND");
                    m.Closing=true;
                    locator=mode==1;
                    long length=L(controlFrame,16),starts=L(controlFrame,24);
                    position=L(controlFrame,32);
                    Need(length>0&&length<=(locator?99168:11784)&&starts>=offered&&starts<=4,"FINAL_FRAME_BOUNDS");
                    Need(locator?journal!=null&&position>=JournalStart&&position<=262144-length:position==0,"FINAL_FRAME_LOCATION");
                    requested=(int)length;
                    if(phase!=null) {
                        bool ended=End(m,phase,phaseBirth,0,receipt.AsSpan(Head+Frames*Width+(offered-1)*Terminal,Terminal));
                        if(ended) {
                            try {CapturePeak(m,phase,receipt.AsSpan(PeakTable+offered*PeakWidth,PeakWidth),tail);}
                            finally {Release(m,phase);phase=null;o.pendingPhase=null;closed++;}
                        }
                    }
                    phaseChainBound=starts==offered&&closed==offered&&!o.unadoptedHandoff;
                    // The locator wire payload is a fixed digest; the journal and range were validated above.
                    grant=locator||phaseChainBound||requested<=512;
                    Reply(m,control,controlFrame,kind,seq,grant,tail);
                    if(grant) {
                        int wire=locator?digest.Length:requested;
                        int bytes=ReadFinalPayload(m,raw,ref receipt,digest,locator,phaseChainBound,requested,tail);
                        rawLen=bytes;
                        Need(bytes==wire&&raw.IsMessageComplete,"FINAL_PAYLOAD_WIDTH");
                        if(locator)PreserveLocator(o,receipt,position,requested,digest);
                    }
                    o.rawEof=Read(m,raw,sentinel,0,1,tail)==0;
                    o.controlEof=Read(m,control,sentinel,0,1,tail)==0;
                    break;
                } else throw new InvalidOperationException("CONTROL_OPERATION");
            }
            m.Closing=true;
            workerWaitIssued=true;
            o.workerTerminal=End(m,worker,workerBirth,o.rawEof&&o.controlEof?Millis(tail):0,receipt.AsSpan(32,Terminal));
            if(o.workerTerminal)CapturePeak(m,worker,receipt.AsSpan(PeakTable,PeakWidth),tail);
            if(locator)CheckStoredLocator(m,journal,o,phaseChainBound,receipt);
            if(!locator&&grant&&rawLen==requested&&o.workerTerminal&&o.rawEof&&o.controlEof&&
                I(receipt,36)==0&&offered==4&&closed==4&&!o.unadoptedHandoff) {
                for(int i=0;i<4;i++)
                    Need(I(receipt,Head+Frames*Width+i*Terminal+4)==0,"PHASE_EXIT_NONZERO");
                o.internalPeaksAccepted=InternalPeaksPass(receipt);
                Need(!phaseDenied&&o.internalPeaksAccepted,"R5_INTERNAL_PEAK_EVIDENCE");
                o.result=0;
            }
        } catch(Exception e) {
            o.issue=e is InvalidOperationException?e.Message:e.GetType().Name;
        } finally {
            m.Closing=true;
            if(workerBound&&!workerWaitIssued&&Stopwatch.GetTimestamp()<tail) {
                try {
                    o.workerTerminal=End(m,worker,workerBirth,0,receipt.AsSpan(32,Terminal));
                    if(o.workerTerminal)CapturePeak(m,worker,receipt.AsSpan(PeakTable,PeakWidth),tail);
                }
                catch {o.issue=o.workerTerminal?"WORKER_PEAK_UNKNOWN":"WORKER_TERMINAL_UNKNOWN";}
            }
            o.pendingPhase=phase;
            try {
                if(o.pendingRaw!=null){Release(m,o.pendingRaw);o.pendingRaw=null;}
                else {Release(m,o.pendingRawNative);o.pendingRawNative=null;}
            } catch {o.result=2;o.issue="RECEIVER_CLOSE_UNKNOWN";}
            try {Release(m,o.pendingControl);o.pendingControl=null;}
            catch {o.result=2;o.issue="RECEIVER_CLOSE_UNKNOWN";}
        }
        try {
            Need(receiptBound,"RECEIPT_CAPABILITY_UNKNOWN");
            int length=Record+(locator?0:rawLen);
            I(receipt,0,Magic);I(receipt,4,10);I(receipt,8,o.result);
            I(receipt,156,workerPid);
            I(receipt,12,count);I(receipt,16,locator&&o.journalChecked?requested:locator?0:rawLen);
            I(receipt,20,o.stage);I(receipt,24,(o.controlEof?1:0)|(o.rawEof?2:0)|(o.journalChecked?4:0)|
                (o.pendingPhase!=null?8:0)|(o.unadoptedHandoff?16:0)|(o.workerReleaseIssued?32:0)|(o.internalPeaksAccepted?64:0)|(o.locatorObserved?128:0)|(o.journalGrantAttempted?256:0)|(o.journalHandleIssued?512:0)|(o.pendingControl!=null?1024:0)|(o.pendingRaw!=null||o.pendingRawNative!=null?2048:0));
            I(receipt,28,m.Tail+3);I(receipt,88,m.Work);I(receipt,92,m.Read);I(receipt,96,m.Written);
            I(receipt,100,m.TailRead);I(receipt,104,m.TailWritten+length);I(receipt,108,offered);
            SealReceipt(m,o,receiptHandle,receipt,length,tail);
        } catch {o.result=2;o.issue="INDEPENDENT_RECEIPT_EFFECT_UNKNOWN";}
        o.workCalls=m.Work;o.workReads=m.Read;o.workWrites=m.Written;
        o.tailCalls=m.Tail;o.tailReads=m.TailRead;o.tailWrites=m.TailWritten;o.phasesObserved=offered;
        return o;
    }
}
'@
Add-Type -TypeDefinition $code -ErrorAction Stop
[CC02RunReceiverV18]::Run($OriginalWorker,$OriginalWorkerThread,$Receipt,$Binder,$EvidenceId,$WorkerPid,$WorkerCreated,$WorkerImage,$WorkDeadline,$TailDeadline)
