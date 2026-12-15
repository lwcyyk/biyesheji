using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using System.Text.Json;
using System.Threading;
using Microsoft.Win32.SafeHandles;

internal static class CC02FourPhaseEntryV32
{
    const string Root = @"C:\ProgramData\G2-CC02-SlotQualification-V1";
    const string RunnerImage = @"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V24.exe";
    const string Dotnet = @"C:\Program Files\dotnet\dotnet.exe";
    const string Desktop = @"C:\Windows\explorer.exe";
    const string Sid = "S-1-5-21-3999791725-3004789629-844009965-1001";
    const string RunnerImageSha = "10332cc4740d7fdf7a4b7b9503717c0a3fe107aaefc9b1af1788b2b6bdfa84ca";
    const int RunnerScriptBytes = 24275;
    const string RunnerScriptSha = "6c8523b1b933db326643e1e79bfda0fa13f72f019f7936505cd95a4136f3af25";
    const int ProbeScriptBytes = 50539;
    const string ProbeScriptSha = "19de7ebdeb66b6c7e8c4c2bb17b2aa5a61c2ac1185da6b7a9f744aa5163d810f";
    const string ProbeFileId = "b15eeaec8deaec5ef865110000003d000000000000000000";
    const string ProbePublicationSd = "1bb4931a8c75733b4ac5bf2c1de6a2c62710e494bbe250af7443aa05356ec571";
    const string AssemblySha = "670936bc7e99c5100c3ba713ffbacf4ce6c5bec9e6d00820cffa7be2d65ae9cc";
    const string BinderSha = "a1bf158e4ef4ef55af1752b46364c021017efdb2acdfd4b907cc56b86df66a73";
    const string BootstrapSha = "bf7bdb4e476004458b29dd633f1d2aa0612a3f82316f0656146f9e66ac819f83";
    internal const int BootstrapBytes = 2695;
    internal const int BinderBytes = 9728;
    const string StageSd = "1d6bc051150ff21de4b28f7c70b50627ba8286a9a5321537dd6a0c5c42d651d1";
    const string PublishedSd = "8a4b3bfa29bf051f0d2926f5d439ac15f5710d1981f7f6b942727a1df541c691";
    const string ClaimSd = "596132da433eee06b638403cebba9afa9fa2b03603eed60521f215394fd24441";
    static readonly UTF8Encoding Utf8 = new UTF8Encoding(false, true);

    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool IsProcessInJob(SafeFileHandle process, IntPtr job, out bool member);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool GetProcessTimes(SafeFileHandle process, out long birth, out long exit, out long kernel, out long user);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern uint GetProcessIdOfThread(SafeFileHandle thread);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern uint ResumeThread(SafeFileHandle thread);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern uint WaitForSingleObject(SafeFileHandle process, uint wait);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool GetExitCodeProcess(SafeFileHandle process, out uint code);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool TerminateProcess(SafeFileHandle process, uint code);
    [DllImport("kernel32.dll")]
    static extern IntPtr GetCurrentProcess();

    [DllImport("advapi32.dll",SetLastError=true)]
    static extern bool GetTokenInformation(IntPtr token,int kind,out int value,int size,out int used);

    internal sealed class Preparation
    {
        public int Calls, ReadRequests, WriteRequests;
        internal long ReportDeadline;
        public void Count(int calls=1,int bytes=0,int write=0){Calls+=calls;ReadRequests+=bytes;WriteRequests+=write;}
    }

    static void Win(bool ok) { if(!ok)throw new Win32Exception(Marshal.GetLastWin32Error()); }
    static void Need(bool ok,string cause) { if(!ok)throw new InvalidOperationException(cause); }
    static string Hex(byte[] bytes)=>Convert.ToHexString(SHA256.HashData(bytes)).ToLowerInvariant();
    static string Ft(long n)=>n.ToString(CultureInfo.InvariantCulture);
    static bool Digest(string s) {
        if(s==null||s.Length!=64)return false;
        foreach(char c in s)if(!(c>='0'&&c<='9'||c>='a'&&c<='f'))return false;
        return true;
    }
    const int RuntimePinBufferBytes=150681;
    const int LegacyPinBufferBytes=65536;
    const int MaximumNamedBytes=262144;
    static int RuntimePinReadLimit(JsonElement scope,int retainedInputBytes) {
        var budget=scope.GetProperty("budget");
        int total=Int(budget,"namedBufferBytes");
        Need(total>0&&total<=NamedBufferLimit(scope)&&retainedInputBytes>0&&
            budget.TryGetProperty("runtimePinOtherNamedBytes",out var other)&&
            other.ValueKind==JsonValueKind.Number&&other.TryGetInt32(out int count)&&
            count>=retainedInputBytes&&count<=total-RuntimePinBufferBytes,"RUNTIME_PIN_R3_WINDOW");
        return RuntimePinBufferBytes;
    }

    static void Pin(Preparation m,string path,int expected,int max,string sha,int blockBytes,long deadline,out FileStream opened) {
        opened=null;
        Need(Digest(sha),"SOURCE_SHA_WIDTH");
        Need(blockBytes==LegacyPinBufferBytes||blockBytes==RuntimePinBufferBytes,"RUNTIME_PIN_BUFFER");
        Need(expected>0&&expected<=max,"EXACT_FILE_LENGTH");
        Before(deadline);
        m.Count();
        opened=new FileStream(path,FileMode.Open,FileAccess.Read,FileShare.Read,1);
        var chunk=new byte[Math.Min(blockBytes,checked(expected+1))];
        using var digest=IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        int remaining=expected;
        while(remaining>0) {
            int take=Math.Min(chunk.Length,remaining);
            if(remaining==chunk.Length)take--;
            bool final=take==remaining;
            int ask=final?take+1:take;
            Before(deadline);
            m.Count(bytes:ask);
            int got=RandomAccess.Read(opened.SafeFileHandle,chunk.AsSpan(0,ask),expected-remaining);
            Need(got==take,final?"EXACT_FILE_LENGTH":"EXACT_FILE_READ");
            digest.AppendData(chunk,0,take);
            remaining-=take;
        }
        Before(deadline);
        var actual=Convert.ToHexString(digest.GetHashAndReset()).ToLowerInvariant();
        Need(actual==sha,"SAME_HANDLE_SOURCE_SHA");
        // The caller retains opened even if a request throws. Its existing tail owns cleanup.
    }
    static string Text(JsonElement j,string key) => j.GetProperty(key).GetString();
    static int Int(JsonElement j,string key) => j.GetProperty(key).GetInt32();
    static void CheckScopeSources(JsonElement scope) {
        int length=Int(scope,"runnerBytes");
        int probeLength=Int(scope,"probeBytes");
        string runnerSha=Text(scope,"runnerSha");
        string probeSha=Text(scope,"probeSha");
        int desktopPid=Int(scope,"desktopPid");
        string desktopBorn=Text(scope,"desktopCreated");
        string id=Text(scope,"evidenceId");
        Need(runnerSha==RunnerScriptSha&&length==RunnerScriptBytes&&probeSha==ProbeScriptSha&&probeLength==ProbeScriptBytes&&
            Text(scope,"probeFileId")==ProbeFileId&&Text(scope,"probePublicationDaclSha256")==ProbePublicationSd&&
            desktopPid>0&&long.TryParse(desktopBorn,NumberStyles.None,CultureInfo.InvariantCulture,out long stamp)&&stamp>0,"SCOPE_SOURCE_FIELDS");
        Need(id!=null&&id.Length==32&&Digest(id+id),"SCOPE_PIPE_ID");
    }

    static string RunnerCommand(JsonElement scope,string scopeSha,int supervisorPid,long supervisorBirth,long work,long tail,
        byte[] masterId,byte[] catalogSha) {
        var launch=new {
            schema="cc02-hosted-runner-launch-v1",evidenceId=Text(scope,"evidenceId"),
            supervisorPid,supervisorCreated=Ft(supervisorBirth),
            ordinaryPid=Int(scope,"desktopPid"),ordinaryCreated=Text(scope,"desktopCreated"),
            workDeadline=Ft(work),tailDeadline=Ft(tail),masterFileId=Convert.ToHexString(masterId).ToLowerInvariant(),
            sourceScopeSha=scopeSha,catalogSha=Convert.ToHexString(catalogSha).ToLowerInvariant()};
        string capsule=Convert.ToBase64String(JsonSerializer.SerializeToUtf8Bytes(launch));
        Need(capsule.Length>0&&capsule.Length<=4096,"HOSTED_RUNNER_CAPSULE_WIDTH");
        return capsule;
    }
    const string SyntheticR3DecisionSha = "fcd983e37c749a3bd59d3ddd0d4814fa2ec5063549b8b3cbe1044de93c66a84b";
    const string SyntheticR3EvidenceId = "7cf047890964437e998077f1ad6237a9";

    internal static void CheckStartupMembers(byte[] bootstrap,byte[] binder) {
        Need(bootstrap?.Length==BootstrapBytes&&Hex(bootstrap)==BootstrapSha,"BOUND_BOOTSTRAP_INPUTS");
        Need(binder?.Length==BinderBytes&&Hex(binder)==BinderSha,"BOUND_BINDER_SHA");
    }

    internal static bool RevisedResources(JsonElement scope)
    {
        if(!scope.TryGetProperty("mode",out var mode)||mode.GetString()!="run"||
            !scope.TryGetProperty("evidenceId",out var id)||id.GetString()!=SyntheticR3EvidenceId)return false;
        var budget=scope.GetProperty("budget");
        return budget.TryGetProperty("r3ConcurrencyDecisionSha256",out var decision)&&
            decision.ValueKind==JsonValueKind.String&&
            decision.GetString()=="f9da6bbf113e081b8e58d87821c0c710cf318f7ad8dd94537e6df9619a89faf0";
    }

    internal static int NamedBufferLimit(JsonElement scope)=>RevisedResources(scope)?393216:MaximumNamedBytes;

    static void CheckGuard(JsonElement scope) {
        var b=scope.GetProperty("budget");
        bool approvedFour=scope.TryGetProperty("mode",out var mode)&&
            mode.ValueKind==JsonValueKind.String&&mode.GetString()=="run"&&
            scope.TryGetProperty("evidenceId",out var id)&&id.ValueKind==JsonValueKind.String&&
            id.GetString()==SyntheticR3EvidenceId&&
            b.TryGetProperty("r3ConcurrencyDecisionSha256",out var decision)&&
            decision.ValueKind==JsonValueKind.String&&decision.GetString()==SyntheticR3DecisionSha;
        bool revised=RevisedResources(scope);
        int processLimit=approvedFour||revised?4:3;
        bool Within(string field,int limit,int minimum=1) {int n=Int(b,field);return n>=minimum&&n<=limit;}
        Need(Within("workCalls",revised?929:896,882)&&Within("workRead",3670016)&&Within("tailCalls",revised?144:128,118)&&Within("tailRead",524288)&&
             Within("peakProcesses",processLimit)&&Within("peakHandles",48)&&Within("namedBufferBytes",NamedBufferLimit(scope))&&
             Within("workWrite",393216)&&Within("tailWrite",131072)&&Within("persistBytes",revised?1289606:524288)&&
             Within("peakWorkingSet",revised?402653184:268435456)&&Within("peakPrivateCommit",268435456)&&
             Digest(Text(scope,"jointAdmissionSha256"))&&b.GetProperty("combinedProofComplete").GetBoolean(),
             "COMBINED_EXECUTION_GATE");
    }
    static void Before(long deadline) {
        Need(Stopwatch.GetTimestamp()<deadline,"ENTRY_DEADLINE");
    }

    static bool StopUnreleased(Preparation meter,SafeFileHandle original,long deadline,out bool stopIssued) {
        stopIssued=false;
        Before(deadline);meter.Count();
        uint wait=WaitForSingleObject(original,0);
        if(wait==258) {
            Before(deadline);meter.Count();stopIssued=true;Win(TerminateProcess(original,254));
            long remaining=deadline-Stopwatch.GetTimestamp();
            if(remaining<=0)return false;
            int millis=(int)Math.Min(3500,remaining*1000/Stopwatch.Frequency);
            Before(deadline);meter.Count();wait=WaitForSingleObject(original,(uint)millis);
        }
        if(wait==258)return false;
        Need(wait==0,"WORKER_WAIT_STATUS");
        Before(deadline);meter.Count(bytes:4);Win(GetExitCodeProcess(original,out _));
        Before(deadline);meter.Count(bytes:32);Win(GetProcessTimes(original,out long birth,out long ended,out _,out _));
        Need(birth>0&&ended>=birth,"WORKER_EXIT_TIME");
        return true;
    }

    internal sealed class PendingCustody {
        internal readonly FileStream Master,RuntimeImage;
        internal readonly SafeFileHandle Worker,Thread,UncertainMaster;
        internal readonly CC02RunReceiverV18.Outcome Receiver;
        internal readonly bool StopIssued;
        internal readonly long Deadline;
        internal PendingCustody(FileStream master,FileStream image,SafeFileHandle worker,SafeFileHandle thread,
            CC02RunReceiverV18.Outcome receiver,bool stopIssued,long deadline,SafeFileHandle uncertainMaster) {
            Master=master;RuntimeImage=image;Worker=worker;Thread=thread;Receiver=receiver;
            StopIssued=stopIssued;Deadline=deadline;UncertainMaster=uncertainMaster;
        }
    }

    static PendingCustody retained;
    static int dispatching;
    internal static PendingCustody Retained => Volatile.Read(ref retained);

    static PendingCustody HoldPending(FileStream master,FileStream image,SafeFileHandle worker,SafeFileHandle thread,
        CC02RunReceiverV18.Outcome outcome,bool stopIssued,long deadline,SafeFileHandle uncertainMaster) {
        var custody=new PendingCustody(master,image,worker,thread,outcome,stopIssued,deadline,uncertainMaster);
        Need(Interlocked.CompareExchange(ref retained,custody,null)==null,"ENTRY_CUSTODY_SLOT_OCCUPIED");
        return custody;
    }

    static bool ReceiverHasUnresolved(CC02RunReceiverV18.Outcome outcome) =>
        outcome!=null&&(outcome.pendingPhase!=null||outcome.pendingControl!=null||outcome.pendingRaw!=null||outcome.pendingRawNative!=null||outcome.pendingReceipt!=null||outcome.unadoptedHandoff);

    // A verified host must supply authoritative commitments outside the offered frame.
    // The digest fields in that frame establish consistency, not admission authority.
    internal static int RunFromWire(CC02OuterAdmissionWireV4.IReceiver receiver,
        string independentScopeSha,string independentProofSha,long ingressDeadline,
        CC02ProtectedSupervisorProgramV2.Authority authority,
        out string issue,out Preparation costs,out FileStream originalMaster,
        out CC02RunReceiverV18.Outcome outcome,out PendingCustody custody) {
        costs=new Preparation();originalMaster=null;outcome=null;custody=null;
        var transport=new CC02OuterAdmissionWireV4.Meter();
        try {
            const string emptyDigest="0000000000000000000000000000000000000000000000000000000000000000";
            Need(Digest(independentScopeSha)&&Digest(independentProofSha)&&
                independentScopeSha!=emptyDigest&&independentProofSha!=emptyDigest,
                "OUTER_INDEPENDENT_COMMITMENTS_REQUIRED");
            Need(receiver!=null,"OUTER_WIRE_REQUIRED");
            var input=receiver.Receive(transport,ingressDeadline);
            Need(input.ScopeSha==independentScopeSha&&input.ProofSha==independentProofSha,
                "OUTER_INDEPENDENT_COMMITMENTS_MISMATCH");
            return RunFromOuter(input.Adoption,input.MasterFrame,input.Scope,independentScopeSha,input.Proof,independentProofSha,
                input.Bootstrap,input.Binder,out issue,out costs,out originalMaster,out outcome,out custody,authority,ingressDeadline,input);
        } catch(Exception failure) when(failure is IOException||failure is InvalidOperationException||
            failure is TimeoutException||failure is OperationCanceledException||failure is Win32Exception) {
            issue="OUTER_INGRESS:"+failure.Message;
            return 2;
        } finally {
            costs.Count(transport.Calls,transport.ReadRequests,transport.WriteRequests);
        }
    }

    // The actual outer provider retains its CREATE_NEW master. Only the verified duplicate enters the Supervisor.
    internal static int RunFromOuter(CC02OuterMasterTransferV4.Adoption adoption,byte[] preparedMasterFrame,
        byte[] scopeBytes,string independentScopeSha,byte[] jointProofBytes,string independentProofSha,byte[] bootstrap,byte[] binder,
        out string issue,out Preparation costs,
        out FileStream originalMaster,out CC02RunReceiverV18.Outcome outcome,out PendingCustody custody,
        CC02ProtectedSupervisorProgramV2.Authority authority=null,long ingressDeadline=long.MaxValue,
        CC02OuterAdmissionWireV4.Material wireInput=null) {
        var m=new Preparation();
        costs=m;
        originalMaster=null;
        SafeFileHandle uncertainMaster=null;
        SafeFileHandle worker=null,thread=null;
        FileStream image=null;
        JsonDocument plan=null;
        outcome=null;custody=null;
        bool terminal=false,stopIssued=false;
        long tail=long.MaxValue;
        int status=2;
        issue="PREPARED_SCOPE";
        if(Interlocked.CompareExchange(ref dispatching,1,0)!=0){issue="ENTRY_DISPATCH_BUSY";return 2;}
        try {
            Need(Retained==null,"ENTRY_CUSTODY_PENDING");
            wireInput?.RelinquishPayload();
            Need(scopeBytes?.Length>0&&scopeBytes.Length<=8192&&Digest(independentScopeSha)&&
                Hex(scopeBytes)==independentScopeSha,"EXECUTION_SCOPE_SHA");
            plan=JsonDocument.Parse(scopeBytes,new JsonDocumentOptions{MaxDepth=12});
            var scope=plan.RootElement;
            Need(Text(scope,"mode")=="run","SCOPE_MODE");
            CheckGuard(scope);
            CheckScopeSources(scope);
            int retainedProofBytes=jointProofBytes?.Length??0;
            var proof=CC02FourPhaseJointAdmissionV1.Require(scope,jointProofBytes,independentProofSha,
                typeof(CC02FourPhaseEntryV32).Module.ModuleVersionId);
            jointProofBytes=null;
            Need(proof.SupervisorPid==Environment.ProcessId,"JOINT_HOST_PID");
            Need(adoption!=null&&preparedMasterFrame?.Length==CC02OuterMasterTransferV4.FrameBytes&&
                adoption.Matches(Convert.FromHexString(independentScopeSha),Convert.FromHexString(independentProofSha)),
                "INDEPENDENT_OUTER_MASTER_REQUIRED");
            CheckStartupMembers(bootstrap,binder);
            int pinnedBlock=authority==null?LegacyPinBufferBytes:
                RuntimePinReadLimit(scope,checked(scopeBytes.Length+retainedProofBytes+bootstrap.Length+binder.Length+
                    preparedMasterFrame.Length));
            issue="R8_ABSOLUTE_WINDOW";
            var window=authority==null?CC02FourPhaseRunWindowV1.Capture():
                CC02FourPhaseRunWindowV1.Require(scope,Stopwatch.GetTimestamp(),Stopwatch.Frequency);
            Need(authority==null||window.CoversIngress(ingressDeadline),"R8_INGRESS_OUTSIDE_WINDOW");
            if(authority!=null)Before(ingressDeadline);
            long work=window.Work;
            tail=m.ReportDeadline=window.Tail;
            issue="HOST_IMAGE";
            Need(String.Equals(Environment.ProcessPath,Dotnet,StringComparison.OrdinalIgnoreCase),"EXACT_DOTNET_HOST");
            issue="HOST_OWNER";
            Before(work);m.Count();
            var who=WindowsIdentity.GetCurrent();
            try {
                Before(work);m.Count(bytes:512);
                Need(who.User.Value==Sid&&new WindowsPrincipal(who).IsInRole(WindowsBuiltInRole.Administrator),"SUPERVISOR_OWNER");
                Before(work);m.Count(bytes:4);Win(GetTokenInformation(who.Token,8,out int type,4,out int used));
                Need(type==1&&used==4,"SUPERVISOR_PRIMARY_TOKEN");
                Before(work);m.Count(bytes:4);Win(GetTokenInformation(who.Token,20,out int elevated,4,out used));
                Need(elevated==1&&used==4,"SUPERVISOR_ELEVATED_TOKEN");
            } finally {m.Count();who.Dispose();}
            issue="HOST_JOB_AND_TIME";
            using var self=new SafeFileHandle(GetCurrentProcess(),false);
            Before(work);m.Count(bytes:4);Win(IsProcessInJob(self,IntPtr.Zero,out bool inJob));
            Need(!inJob,"SUPERVISOR_JOB");
            long supervisorBirth;
            if(authority==null){
                Before(work);m.Count(bytes:32);
                Win(GetProcessTimes(self,out supervisorBirth,out _,out _,out _));
            }else{
                supervisorBirth=authority.Birth;
            }
            Need(supervisorBirth==proof.SupervisorCreated,"JOINT_HOST_CREATION_TIME");
            issue="RUNNER_RUNTIME_PIN";
            Pin(m,RunnerImage,730856,730856,RunnerImageSha,pinnedBlock,work,out image);
            issue="RUNNER_ARGUMENTS";
            issue="ADOPT_OUTER_MASTER";
            var transferMeter=new CC02ArmedSourceEnvelopeV4.Meter(work);
            try{originalMaster=adoption.Accept(transferMeter,preparedMasterFrame,supervisorBirth,out uncertainMaster,authority);}
            finally{m.Count(transferMeter.Operations,transferMeter.ReadRequests);}
            byte[] expectedMasterId=adoption.CopyId(),catalogSha=adoption.CopyCatalog();
            issue="VERIFY_PROTECTED_MASTER_BEFORE_WORKER";
            outcome=new CC02RunReceiverV18.Outcome();
            var prepared=CC02RunReceiverV18.PreparedReceipt.Verify(outcome,originalMaster,expectedMasterId,adoption,work,tail,authority);
            issue="RUNNER_ARGUMENTS";
            string capsule=RunnerCommand(scope,independentScopeSha,Environment.ProcessId,supervisorBirth,work,tail,
                expectedMasterId,catalogSha);
            var argv=new StringBuilder().Append('"').Append(RunnerImage).Append('"').Append(' ').Append(capsule);
            Need(argv.Length<=16000,"RUNNER_ARGV_WIDTH");
            string evidenceId=Text(scope,"evidenceId");
            // The approved command and evidence identifier are now fixed.
            scope=default;
            plan.Dispose();plan=null;
            scopeBytes=bootstrap=preparedMasterFrame=null;
            issue="CREATE_RUNNER_SUSPENDED";
            Before(work);
            m.Count();
            var creation=CC02RunReceiverV18.CreatedWorker.Create(RunnerImage,argv,Root);
            argv=null;capsule=null;
            worker=creation.Process;thread=creation.Thread;
            Need(!worker.IsInvalid&&!thread.IsInvalid&&creation.Pid>0&&creation.Pid<=int.MaxValue&&creation.Tid>0,
                "WORKER_ORIGINAL_HANDLES");
            Before(work);m.Count(bytes:4);Win(IsProcessInJob(worker,IntPtr.Zero,out inJob));
            Need(!inJob,"WORKER_JOB");
            issue="RUN_RECEIVER";
            CC02RunReceiverV18.RunCreated(outcome,creation,originalMaster,ref binder,prepared,evidenceId,
                RunnerImage,work,tail);
            terminal=outcome.workerTerminal;status=outcome.result;
            issue=outcome.issue??"RECEIVER_TERMINAL";
        } catch(Exception failure) {
            issue+=":"+(failure is Win32Exception e?e.NativeErrorCode.ToString(CultureInfo.InvariantCulture):failure.Message);
            status=2;
        } finally {
            try {
                terminal|=outcome?.workerTerminal==true;
                bool originalWorker=worker!=null&&!worker.IsInvalid&&!worker.IsClosed;
                if(originalWorker&&!terminal&&outcome?.workerReleaseIssued!=true&&Stopwatch.GetTimestamp()<tail) {
                    try {terminal=StopUnreleased(m,worker,tail,out stopIssued);}
                    catch {issue+=":CLEANUP_UNKNOWN";}
                }
                bool unresolved=(originalWorker&&!terminal)||ReceiverHasUnresolved(outcome)||uncertainMaster!=null;
                if(!unresolved) {
                    try {
                        if(thread!=null&&!thread.IsClosed&&!thread.IsInvalid){Before(tail);m.Count();thread.Dispose();thread=null;}
                        if(originalWorker){Before(tail);m.Count();worker.Dispose();worker=null;}
                        if(image!=null){Before(tail);m.Count();image.Dispose();image=null;}
                    } catch {unresolved=true;issue+=":ENTRY_CLOSE_UNKNOWN";}
                }
                if(unresolved) {
                    custody=HoldPending(originalMaster,image,worker,thread,outcome,stopIssued,tail,uncertainMaster);
                    issue+=":ENTRY_CUSTODY_PENDING";
                    status=2;
                }
                if(status==0&&outcome?.receiptFlushed!=true){status=2;issue+=":RECEIPT_NOT_CONFIRMED";}
            } finally {
                try {plan?.Dispose();}
                finally {Volatile.Write(ref dispatching,0);}
            }
        }
        return status;
    }
}
