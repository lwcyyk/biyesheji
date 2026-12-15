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

internal static class CC02FourPhaseEntryV12
{
    const string Root = @"C:\ProgramData\G2-CC02-SlotQualification-V1";
    const string Tool = Root + @"\tool\";
    const string PowerShell = @"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe";
    const string Dotnet = @"C:\Program Files\dotnet\dotnet.exe";
    const string Desktop = @"C:\Windows\explorer.exe";
    const string Sid = "S-1-5-21-3999791725-3004789629-844009965-1001";
    const string PowerShellSha = "2a6769a3330dc1084d0154bfde7d164ab750ca7f700f313f9d417c1be78b2233";
    const int RunnerScriptBytes = 23335;
    const string RunnerScriptSha = "39a83e7a36420e733a1396d8019e41fdf1877a478711adaed4c227d42c452dec";
    const int ProbeScriptBytes = 53713;
    const string ProbeScriptSha = "2a3199a013e83f106144ce08a10ae91ac3a47dce24e91de5c2b729d0100c23de";
    const string AssemblySha = "011b8295b4d41a09fbd8b40fc17cbc438e96a4e789210f93cf6dc7c811f4eeab";
    const string StageSd = "1d6bc051150ff21de4b28f7c70b50627ba8286a9a5321537dd6a0c5c42d651d1";
    const string PublishedSd = "8a4b3bfa29bf051f0d2926f5d439ac15f5710d1981f7f6b942727a1df541c691";
    const string ClaimSd = "596132da433eee06b638403cebba9afa9fa2b03603eed60521f215394fd24441";
    static readonly UTF8Encoding Utf8 = new UTF8Encoding(false, true);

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

    sealed class Preparation
    {
        public int Calls, Bytes;
        public void Count(int calls=1,int bytes=0){Calls+=calls;Bytes+=bytes;}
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
    static byte[] Bytes(Preparation m,FileStream f,int expected,int max) {
        m.Count();long length=f.Length;
        Need(expected>0&&length==expected&&length<=max,"EXACT_FILE_LENGTH");
        var data=new byte[expected];
        m.Count(bytes:expected);
        Need(f.Read(data,0,expected)==expected,"EXACT_FILE_READ");
        return data;
    }
    static FileStream Pin(Preparation m,string path,int expected,int max,string sha) {
        Need(Digest(sha),"SOURCE_SHA_WIDTH");
        Need(expected>0&&expected<=max,"EXACT_FILE_LENGTH");
        m.Count();
        var f=new FileStream(path,FileMode.Open,FileAccess.Read,FileShare.Read,1);
        try {
            m.Count();
            Need(f.Length==expected,"EXACT_FILE_LENGTH");
            var chunk=new byte[Math.Min(65536,expected)];
            using var digest=IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
            int remaining=expected;
            while(remaining>0) {
                int ask=Math.Min(chunk.Length,remaining);
                m.Count(bytes:ask);
                Need(f.Read(chunk,0,ask)==ask,"EXACT_FILE_READ");
                digest.AppendData(chunk,0,ask);
                remaining-=ask;
            }
            var actual=Convert.ToHexString(digest.GetHashAndReset()).ToLowerInvariant();
            Need(actual==sha,"SAME_HANDLE_SOURCE_SHA");
            return f;
        } catch {m.Count();f.Dispose();throw;}
    }
    static FileStream Receipt(Preparation m,string leaf) {
        var acl=new FileSecurity();
        acl.SetSecurityDescriptorSddlForm("O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;FR;;;"+Sid+")");
        m.Count();
        return FileSystemAclExtensions.Create(new FileInfo(leaf),FileMode.CreateNew,FileSystemRights.FullControl,
            FileShare.Read,1,FileOptions.WriteThrough,acl);
    }
    static string Text(JsonElement j,string key) => j.GetProperty(key).GetString();
    static int Int(JsonElement j,string key) => j.GetProperty(key).GetInt32();
    static string Quote(string value) => "'"+value.Replace("'","''")+"'";
    static string RunnerCommand(JsonElement scope,string scopeSha,int supervisorPid,long supervisorBirth,long work,long tail,bool boot) {
        int length=Int(scope,"runnerBytes");
        int probeLength=Int(scope,"probeBytes");
        string runnerSha=Text(scope,"runnerSha");
        string probeSha=Text(scope,"probeSha");
        int desktopPid=Int(scope,"desktopPid");
        string desktopBorn=Text(scope,"desktopCreated");
        string id=Text(scope,"evidenceId");
        Need(runnerSha==RunnerScriptSha&&length==RunnerScriptBytes&&probeSha==ProbeScriptSha&&probeLength==ProbeScriptBytes&&
            desktopPid>0&&long.TryParse(desktopBorn,NumberStyles.None,CultureInfo.InvariantCulture,out long stamp)&&stamp>0,"SCOPE_SOURCE_FIELDS");
        Need(id!=null&&id.Length==32&&Digest(id+id),"SCOPE_PIPE_ID");
        string Check(string path,int checkLength,string digest)=>@"
$f=[IO.FileStream]::new("+Quote(path)+@",[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
try {
    if($f.Length -ne "+checkLength.ToString(CultureInfo.InvariantCulture)+@"){throw 'BOUND_BYTE_LENGTH'}
    $b=[byte[]]::new("+checkLength.ToString(CultureInfo.InvariantCulture)+@")
    if($f.Read($b,0,$b.Length) -ne $b.Length){throw 'BOUND_BYTE_READ'}
    if([Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($b)).ToLowerInvariant() -cne "+Quote(digest)+@"){throw 'BOUND_BYTE_SHA'}
} finally {$f.Dispose()}
";
        string prefix="$ErrorActionPreference='Stop';Set-StrictMode -Version Latest;"+
            "if([Environment]::ProcessPath -cne "+Quote(PowerShell)+"){throw 'EXACT_RUNNER_IMAGE'}"+Environment.NewLine+
            Check(Tool+"CC02_SYNTHETIC_SLOT_RUNNER_V18.ps1",length,runnerSha)+
            "$runner=[Text.UTF8Encoding]::new($false,$true).GetString($b);$b=$null;"+
            "$script=[ScriptBlock]::Create($runner);$runner=$null;";
        if(boot) return prefix+Check(Tool+"CC02_RUNNER_V18_NATIVE.dll",44032,AssemblySha)+@"
$lib=[Reflection.Assembly]::Load($b);$b=$null
if($null -eq $lib.GetType('CC02SyntheticRunner.Native',$false,$false)){throw 'BOUND_NATIVE_TYPE'}
exit 0
";
        return prefix+"& $script -ExecuteApprovedRun"+
            " -ExecutionApprovalSha256 "+" "+Quote(scopeSha)+" -ProbeSha256 "+Quote(probeSha)+" -ProbeLength "+probeLength+
            " -StagingSd "+Quote(StageSd)+" -PublishedSd "+Quote(PublishedSd)+" -ClaimSd "+Quote(ClaimSd)+
            " -OrdinaryHostPid "+desktopPid+" -OrdinaryHostCreated "+desktopBorn+" -OrdinaryHostImage "+Quote(Desktop)+
            " -SupervisorPid "+supervisorPid+" -SupervisorCreated "+Ft(supervisorBirth)+" -SupervisorImage "+Quote(Dotnet)+
            " -EvidenceId "+Quote(id)+" -SupervisorWorkDeadline "+Ft(work)+" -SupervisorTailDeadline "+Ft(tail);
    }
    static void CheckGuard(JsonElement scope) {
        var b=scope.GetProperty("budget");
        bool Within(string field,int limit,int minimum=1) {int n=Int(b,field);return n>=minimum&&n<=limit;}
        Need(Within("workCalls",896,882)&&Within("workRead",3670016)&&Within("tailCalls",128,118)&&Within("tailRead",524288)&&
             Within("peakProcesses",3)&&Within("peakHandles",48)&&Within("namedBufferBytes",262144)&&
             Within("workWrite",393216)&&Within("tailWrite",131072)&&Within("persistBytes",524288)&&
             Within("peakWorkingSet",268435456)&&Within("peakPrivateCommit",268435456)&&
             Digest(Text(scope,"jointAdmissionSha256"))&&b.GetProperty("combinedProofComplete").GetBoolean(),
             "COMBINED_EXECUTION_GATE");
    }
    static bool Terminal(Preparation m,SafeFileHandle h,int millis,out uint exit,out long ended) {
        exit=0;ended=0;
        m.Count();uint status=WaitForSingleObject(h,(uint)millis);
        if(status==258)return false;
        Need(status==0,"WORKER_WAIT_STATUS");
        m.Count(2,36);Win(GetExitCodeProcess(h,out exit));
        Win(GetProcessTimes(h,out _,out ended,out _,out _));
        Need(ended>0,"WORKER_EXIT_TIME");
        return true;
    }
    static void Retain(SafeFileHandle worker,SafeFileHandle thread,object unresolved) {
        // Keep authority and its cleanup obligation in the trusted supervisor.
        Thread.Sleep(Timeout.Infinite);
        GC.KeepAlive(worker);GC.KeepAlive(thread);GC.KeepAlive(unresolved);
    }

    public static int Main(string[] args) {
        var m=new Preparation();
        SafeFileHandle worker=null,thread=null;
        FileStream receipt=null,image=null;
        CC02RunReceiverV7.Outcome outcome=null;
        bool released=false,terminal=false,boot=false,preflight=false;
        int status=2;
        uint workerExit=0;long workerBirth=0,workerEnd=0;
        uint pid=0;
        string issue="ENTRY_START";
        try {
            int scopeLength=0;
            Need(args.Length==3&&(args[0]=="boot-check"||args[0]=="run"||args[0]=="preflight")&&Digest(args[1])&&
                int.TryParse(args[2],NumberStyles.None,CultureInfo.InvariantCulture,out scopeLength),"ENTRY_ARGUMENTS");
            preflight=args[0]=="preflight";
            boot=preflight||args[0]=="boot-check";
            issue="HOST_IMAGE";
            Need(String.Equals(Environment.ProcessPath,Dotnet,StringComparison.OrdinalIgnoreCase),"EXACT_DOTNET_HOST");
            issue="HOST_OWNER";
            m.Count();
            var who=WindowsIdentity.GetCurrent();
            try {
                m.Count(bytes:512);
                Need(who.User.Value==Sid&&new WindowsPrincipal(who).IsInRole(WindowsBuiltInRole.Administrator),"SUPERVISOR_OWNER");
                m.Count(bytes:4);Win(GetTokenInformation(who.Token,8,out int type,4,out int used));
                Need(type==1&&used==4,"SUPERVISOR_PRIMARY_TOKEN");
                m.Count(bytes:4);Win(GetTokenInformation(who.Token,20,out int elevated,4,out used));
                Need(elevated==1&&used==4,"SUPERVISOR_ELEVATED_TOKEN");
            } finally {m.Count();who.Dispose();}
            issue="HOST_JOB_AND_TIME";
            using var self=new SafeFileHandle(GetCurrentProcess(),false);
            m.Count(2,36);Win(IsProcessInJob(self,IntPtr.Zero,out bool inJob));
            Win(GetProcessTimes(self,out long supervisorBirth,out _,out _,out _));
            Need(!inJob&&supervisorBirth>0,"SUPERVISOR_JOB_OR_CREATION_TIME");
            issue="SCOPE_BYTES";
            string file=Tool+(boot?"CC02_FOUR_PHASE_BOOT_SCOPE_V10.json":"CC02_FOUR_PHASE_RUN_SCOPE_V10.json");
            m.Count();var scopeStream=new FileStream(file,FileMode.Open,FileAccess.Read,FileShare.Read,1);
            byte[] raw;
            try {raw=Bytes(m,scopeStream,scopeLength,8192);Need(Hex(raw)==args[1],"EXECUTION_SCOPE_SHA");}
            finally {m.Count();scopeStream.Dispose();}
            using var plan=JsonDocument.Parse(raw,new JsonDocumentOptions{MaxDepth=12});
            var scope=plan.RootElement;
            Need(Text(scope,"mode")==(boot?"boot-check":args[0]),"SCOPE_MODE");
            if(!boot)CheckGuard(scope);
            issue="RUNNER_RUNTIME_PIN";
            image=Pin(m,PowerShell,301360,301360,PowerShellSha);
            issue="RUNNER_ARGUMENTS";
            long now=Stopwatch.GetTimestamp();
            long work=now+120*Stopwatch.Frequency,tail=now+150*Stopwatch.Frequency;
            // Only locally generated absolute monotonic ticks are passed to the worker.
            string body=RunnerCommand(scope,args[1],Environment.ProcessId,supervisorBirth,work,tail,boot);
            var argv=new StringBuilder("\""+PowerShell+"\" -NoLogo -NoProfile -NonInteractive -EncodedCommand "+
                Convert.ToBase64String(Encoding.Unicode.GetBytes(body)));
            Need(argv.Length<=16000,"RUNNER_ARGV_WIDTH");
            if(preflight){status=0;issue="BEFORE_CREATE_PASS";return 0;}
            issue="RECEIPT_RESERVATION";
            receipt=Receipt(m,boot?Tool+"CC02_FOUR_PHASE_BOOT_ACTUAL_V10.json":Root+@"\verifier\four-phase-supervisor.bin");
            issue="CREATE_RUNNER_SUSPENDED";
            var startup=new Startup{Size=Marshal.SizeOf<Startup>()};
            m.Count();
            Win(CreateProcessW(PowerShell,argv,IntPtr.Zero,IntPtr.Zero,false,0x08000004,IntPtr.Zero,Root,ref startup,out var pi));
            worker=new SafeFileHandle(pi.Process,true);thread=new SafeFileHandle(pi.Thread,true);pid=pi.Pid;
            Need(!worker.IsInvalid&&!thread.IsInvalid&&pid>0&&pid<=int.MaxValue,"WORKER_ORIGINAL_HANDLES");
            m.Count(bytes:4);Win(IsProcessInJob(worker,IntPtr.Zero,out inJob));
            Need(!inJob,"WORKER_JOB");
            if(boot) {
                m.Count(bytes:32);Win(GetProcessTimes(worker,out workerBirth,out long gone,out _,out _));
                m.Count(bytes:4);Need(GetProcessIdOfThread(thread)==pid&&gone==0&&workerBirth>0,"WORKER_BIRTH");
                issue="RESUME_BOOT_CHECK";
                m.Count();released=true;Need(ResumeThread(thread)==1,"BOOT_RESUME");
                terminal=Terminal(m,worker,12000,out workerExit,out workerEnd);
                Need(terminal&&workerExit==0,"BOOT_TERMINAL");
                status=0;issue="BOOT_CHECK_PASS";
            } else {
                issue="RUN_RECEIVER";
                outcome=CC02RunReceiverV7.RunCreated(worker,thread,receipt,Text(scope,"evidenceId"),(int)pid,PowerShell,work,tail);
                released=outcome.workerReleaseIssued;terminal=outcome.workerTerminal;status=outcome.result;
                if(released&&(!terminal||outcome.pendingPhase!=null||outcome.unadoptedHandoff))Retain(worker,thread,outcome);
            }
        } catch(Exception failure) {
            issue+=":"+(failure is Win32Exception e?e.NativeErrorCode.ToString(CultureInfo.InvariantCulture):failure.Message);
        } finally {
            if(worker!=null&&!worker.IsInvalid&&!terminal) {
                if(released&&!boot)Retain(worker,thread,outcome);
                try {
                    m.Count();uint wait=WaitForSingleObject(worker,0);
                    if(wait==258){m.Count();Win(TerminateProcess(worker,254));}
                    else Need(wait==0,"WORKER_CLEANUP_STATE");
                    terminal=Terminal(m,worker,3500,out workerExit,out workerEnd);
                } catch {issue+=":CLEANUP_UNKNOWN";}
                if(!terminal)Retain(worker,thread,outcome);
            }
            if(boot&&receipt!=null) {
                var payload=Utf8.GetBytes(JsonSerializer.Serialize(new {
                    schema="cc02-light-supervisor-boot-v1",status,issue,pid,workerBirth=Ft(workerBirth),workerEnd=Ft(workerEnd),
                    workerExit,released,terminal,preparationCalls=m.Calls,preparationReadBytes=m.Bytes,
                    credentialReads=0,fourPhaseStarts=0
                })+"\n");
                Need(payload.Length<=4096,"BOOT_RECEIPT_WIDTH");
                receipt.Write(payload,0,payload.Length);receipt.Flush(true);
            }
            thread?.Dispose();worker?.Dispose();image?.Dispose();receipt?.Dispose();
            if(preflight)Console.WriteLine(JsonSerializer.Serialize(new {
                schema="cc02-light-supervisor-pre-dispatch-v2",status,issue,preparationCalls=m.Calls,
                preparationReadBytes=m.Bytes,workerCreated=pid!=0,credentialReads=0,fourPhaseStarts=0
            }));
        }
        return status;
    }
}
