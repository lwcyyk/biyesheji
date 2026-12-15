using System;
using System.Buffers.Binary;
using System.ComponentModel;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text.Json;
using System.Threading;
using Microsoft.Win32.SafeHandles;

internal static class CC02ProtectedSupervisorProgramV2
{
    const string Dotnet=@"C:\Program Files\dotnet\dotnet.exe";
    const uint ExpectedReadAccess=0x00120089;

    [StructLayout(LayoutKind.Sequential,Size=56)]
    struct ObjectBasic { internal uint Attributes,Access,Handles,References; }

    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern IntPtr GetStdHandle(int kind);

    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool WriteFile(IntPtr file,[In]byte[] data,int length,out int written,IntPtr overlapped);

    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool GetProcessTimes(IntPtr process,out long birth,out long exit,out long kernel,out long user);

    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool GetFileInformationByHandleEx(SafeFileHandle file,int kind,[Out]byte[] data,int length);

    [DllImport("ntdll.dll",ExactSpelling=true)]
    static extern int NtQueryObject(SafeFileHandle file,int kind,out ObjectBasic data,int length,out int count);

    static void Need(bool yes,string issue){if(!yes)throw new InvalidOperationException(issue);}
    static void Win(bool yes){if(!yes)throw new Win32Exception(Marshal.GetLastWin32Error());}
    static string Hex(ReadOnlySpan<byte> bytes)=>Convert.ToHexString(bytes).ToLowerInvariant();

    [DllImport("kernelbase.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool CompareObjectHandles(SafeFileHandle left,SafeFileHandle right);

    internal sealed class Authority : IDisposable
    {
        readonly SafeFileHandle original;
        internal readonly byte[] FileId,Catalog;
        internal readonly string Scope,Proof;
        internal readonly long Birth;

        Authority(byte[] id,byte[] catalog,string scope,string proof,long birth,SafeFileHandle original){
            FileId=id;Catalog=catalog;Scope=scope;Proof=proof;Birth=birth;this.original=original;
        }

        internal bool SameWritableObject(CC02ArmedSourceEnvelopeV4.Meter meter,SafeFileHandle proposed){
            Need(original!=null&&!original.IsInvalid&&!original.IsClosed&&proposed!=null&&
                !proposed.IsInvalid&&!proposed.IsClosed,"AUTHORITY_ORIGINAL_HANDLE");
            meter.Operation();
            return CompareObjectHandles(original,proposed);
        }

        public void Dispose()=>original.Dispose();

        internal static Authority Read(CC02RunReceiverV18.Meter meter){
            meter.Charge();
            var inherited=new SafeFileHandle(GetStdHandle(-10),false);
            try{
                return ReadVerified(meter,inherited);
            }catch{
                inherited.Dispose();
                throw;
            }
        }

        static Authority ReadVerified(CC02RunReceiverV18.Meter meter,SafeFileHandle inherited){
            Need(!inherited.IsInvalid,"AUTHORITY_STDIN_REQUIRED");
            meter.Charge(read:56);
            Need(NtQueryObject(inherited,0,out var native,56,out int used)==0&&used==56&&
                native.Access==ExpectedReadAccess,"AUTHORITY_READ_ONLY_CAPABILITY");
            var fileId=new byte[24];
            meter.Charge(read:fileId.Length);
            Win(GetFileInformationByHandleEx(inherited,18,fileId,fileId.Length));
            CC02RunReceiverV18.VerifyAuthorityMaster(meter,inherited,fileId);
            meter.Charge(read:32);
            Win(GetProcessTimes(new IntPtr(-1),out long birth,out long gone,out _,out _));
            Need(birth>0&&gone==0,"AUTHORITY_PROCESS_EPOCH");
            var record=new byte[CC02ArmedSourceEnvelopeV4.ArmBytes];
            meter.Charge(read:record.Length);
            Need(RandomAccess.Read(inherited,record,CC02ArmedSourceEnvelopeV4.ArmStart)==record.Length,
                "AUTHORITY_INCOMPLETE_RECORD");
            return Decode(record,fileId,Environment.ProcessId,birth,inherited);
        }

        // The caller has already pinned the protected path and checked the actual file identity.
        static Authority Decode(ReadOnlySpan<byte> bytes,byte[] id,int pid,long born,SafeFileHandle original){
            Need(bytes.Length==CC02ArmedSourceEnvelopeV4.ArmBytes&&id?.Length==24&&pid>0&&born>0,
                "AUTHORITY_RECORD_WIDTH");
            var scope=bytes.Slice(40,32);var catalog=bytes.Slice(72,32);var proof=bytes.Slice(104,32);
            Need(scope.IndexOfAnyExcept((byte)0)>=0&&catalog.IndexOfAnyExcept((byte)0)>=0&&
                proof.IndexOfAnyExcept((byte)0)>=0,"AUTHORITY_COMMITMENTS_REQUIRED");
            Need(CC02ArmedSourceEnvelopeV4.ValidateRecord(bytes,id,scope.ToArray(),catalog.ToArray(),proof.ToArray(),
                pid,born),"AUTHORITY_RECORD_BINDING");
            return new Authority((byte[])id.Clone(),catalog.ToArray(),Hex(scope),Hex(proof),born,original);
        }
    }

    sealed class Receiver : CC02OuterAdmissionWireV4.IReceiver
    {
        readonly Authority authority;
        readonly CC02OuterAdmissionWireV4.InheritedReceiver original;
        internal IntPtr VerifiedOutput=>original.VerifiedOutput;
        internal Receiver(int outer,Authority authority){
            original=new CC02OuterAdmissionWireV4.InheritedReceiver(outer);
            this.authority=authority;
        }

        public CC02OuterAdmissionWireV4.Material Receive(CC02OuterAdmissionWireV4.Meter meter,long deadline){
            var material=original.Receive(meter,deadline);
            Need(material.Adoption.CopyId().AsSpan().SequenceEqual(authority.FileId)&&
                CryptographicOperations.FixedTimeEquals(material.Adoption.CopyCatalog(),authority.Catalog),
                "AUTHORITY_WIRE_MASTER_BINDING");
            return material;
        }
    }

    static bool Arguments(string[] args,out int outer,out long deadline){
        outer=0;deadline=0;
        long now=Stopwatch.GetTimestamp();
        return args.Length==3&&args[0]=="run-bound"&&
            int.TryParse(args[1],NumberStyles.None,CultureInfo.InvariantCulture,out outer)&&
            outer>0&&outer!=Environment.ProcessId&&
            long.TryParse(args[2],NumberStyles.None,CultureInfo.InvariantCulture,out deadline)&&
            deadline>now&&deadline-now<=30*Stopwatch.Frequency;
    }

    static string Bounded(string issue){
        if(issue==null||issue.Length>160)return "SUPERVISOR_ISSUE_UNKNOWN";
        foreach(char c in issue){
            if(!(c>='A'&&c<='Z'||c>='0'&&c<='9'||c=='_'||c==':'||c=='-'))return "SUPERVISOR_ISSUE_UNKNOWN";
        }
        return issue;
    }


    internal const int MaximumReportBytes=468;

    internal readonly struct ReportDispatch
    {
        internal readonly int Calls,WriteRequests;
        internal readonly bool Accepted;
        internal ReportDispatch(int calls,int written,bool accepted){
            Calls=calls;WriteRequests=written;Accepted=accepted;
        }
    }

    internal static byte[] BuildReport(int status,string issue,int authorityCalls,int authorityReads,
        CC02FourPhaseEntryV32.Preparation work,CC02RunReceiverV18.Outcome receiver,bool held)
    {
        string json=JsonSerializer.Serialize(new {schema="cc02-supervisor-executable-ingress-v1",status,issue=Bounded(issue),
            authorityCalls,authorityReads,entryCalls=work?.Calls,entryReads=work?.ReadRequests,
            entryWrites=work?.WriteRequests,receiverWorkCalls=receiver?.workCalls,receiverTailCalls=receiver?.tailCalls,
            unresolvedCustody=held});
        return System.Text.Encoding.UTF8.GetBytes(json+"\r\n");
    }

    // verifiedOutput is borrowed from the successful original server-PID check.
    // For a short startup rejection, get the inherited standard output once.
    internal static ReportDispatch SendReport(IntPtr verifiedOutput,long deadline,byte[] bytes)
    {
        if(bytes==null||bytes.Length==0||bytes.Length>MaximumReportBytes||Stopwatch.GetTimestamp()>=deadline)
            return new ReportDispatch(0,0,false);
        IntPtr output=verifiedOutput;
        int calls=0;
        if(output==IntPtr.Zero){
            output=GetStdHandle(-11);
            calls++;
        }
        if(output==IntPtr.Zero||output==new IntPtr(-1)||Stopwatch.GetTimestamp()>=deadline)
            return new ReportDispatch(calls,0,false);
        bool ok=WriteFile(output,bytes,bytes.Length,out int actual,IntPtr.Zero);
        return new ReportDispatch(calls+1,bytes.Length,ok&&actual==bytes.Length&&Stopwatch.GetTimestamp()<deadline);
    }

    static bool Report(long deadline,IntPtr output,int status,string issue,int authorityCalls,int authorityReads,
        CC02FourPhaseEntryV32.Preparation work,CC02RunReceiverV18.Outcome receiver,bool held)
    {
        if(Stopwatch.GetTimestamp()>=deadline)return false;
        return SendReport(output,deadline,BuildReport(status,issue,authorityCalls,authorityReads,work,receiver,held)).Accepted;
    }

    static void Hold(CC02FourPhaseEntryV32.PendingCustody custody)
    {
        // Do not discard unknown original handles by returning from Main.
        Thread.Sleep(Timeout.Infinite);
        GC.KeepAlive(custody);
    }


    public static int Main(string[] args){
        if(!Arguments(args,out int outer,out long deadline))return 2;
        if(!OperatingSystem.IsWindows()||!Environment.Is64BitProcess||
            !String.Equals(Environment.ProcessPath,Dotnet,StringComparison.OrdinalIgnoreCase))return 2;

        var meter=new CC02RunReceiverV18.Meter(deadline,deadline);
        Authority authority;
        try {authority=Authority.Read(meter);}
        catch(Exception error) when(error is IOException||error is InvalidOperationException||error is Win32Exception||
            error is UnauthorizedAccessException||error is ArgumentException||error is NotSupportedException){
            Report(deadline,IntPtr.Zero,2,error is Win32Exception?"BOUND_AUTHORITY_WIN32":error.Message,
                meter.Work,meter.Read,null,null,false);
            return 2;
        }
        using var sourceCustody=authority;
        var wire=new Receiver(outer,authority);
        int result=CC02FourPhaseEntryV32.RunFromWire(wire,authority.Scope,authority.Proof,deadline,authority,out string issue,
            out var costs,out var ownedCopy,out var observed,out var unresolved);
        long reportDeadline=costs.ReportDeadline>0?costs.ReportDeadline:deadline;
        if(unresolved!=null){
            try {Report(reportDeadline,wire.VerifiedOutput,2,issue,meter.Work,meter.Read,costs,observed,true);}
            finally {Hold(unresolved);}
            return 2;
        }
        if(ownedCopy!=null){
            costs.Count();
            ownedCopy.Dispose();
        }
        bool sent=Report(reportDeadline,wire.VerifiedOutput,result,issue,meter.Work,meter.Read,costs,observed,false);
        return !sent&&result==0?2:result;
    }
}
