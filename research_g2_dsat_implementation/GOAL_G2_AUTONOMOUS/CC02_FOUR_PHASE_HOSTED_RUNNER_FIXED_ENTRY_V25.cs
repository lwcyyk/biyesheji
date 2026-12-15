using System.Reflection;

using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.IO.Pipes;
using System.Management.Automation;
using System.Management.Automation.Host;
using System.Management.Automation.Language;
using System.Management.Automation.Runspaces;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using System.Text.Json;
using System.Threading;
using Microsoft.Win32.SafeHandles;

internal static class CC02HostedRunnerFixedEntryV1
{
    internal const string Image=@"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V25.exe";
    const string EngineRoot=@"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\native\powershell";
    const string Desktop=@"C:\Windows\explorer.exe";
    const string Supervisor=@"C:\Program Files\dotnet\dotnet.exe";
    const string Owner="S-1-5-21-3999791725-3004789629-844009965-1001";
    const string EvidenceId="7cf047890964437e998077f1ad6237a9";
    const string RunnerSha="381094b5fe46ba9c12e73d2b6dc6dc04d85577767e183075d64a8f6ebfbe4fcd";
    const string NativeSha="e0d479e6db05bc13cd97de6c478dba56c0e1a171c1d6ea4e68f61ac7b87b3a44";
    const int ProbeLength=50557;
    const string ProbeSha="23ce73940be3b5d600353a40b4345c141c400a1e7c1eaa54ecb3a311700e785d";
    const string ProbeId="b15eeaec8deaec5e31ad0300000050000000000000000000";
    const string StageSd="58b50323c41453df246a129335e60b3e76139218dec384c89aeb3b15e3413394";
    const string PublishedSd="8a4b3bfa29bf051f0d2926f5d439ac15f5710d1981f7f6b942727a1df541c691";
    const string ClaimSd="ec1737665db836ecda1d672e7e5b016443e66dda6b96ed176e771bb7e4b46d09";
    const string BootstrapSha="2b9d50fbe9d623a074f79af0dfe6be37f8a90e9f1c2e99c577eb5ef9b49671f1";
    const string Template="JEVycm9yQWN0aW9uUHJlZmVyZW5jZT0nU3RvcCcKU2V0LVN0cmljdE1vZGUgLVZlcnNpb24gTGF0ZXN0CiR3b3JrPVtsb25nXSdAQFdPUktfREVBRExJTkVAQCcKJGV4cGVjdGVkU3VwZXJ2aXNvcj1baW50XSdAQFNVUEVSVklTT1JfUElEQEAnCmlmIChbRW52aXJvbm1lbnRdOjpQcm9jZXNzUGF0aCAtY25lICdAQFdPUktFUl9JTUFHRUBAJyAtb3IgW0RpYWdub3N0aWNzLlN0b3B3YXRjaF06OkdldFRpbWVzdGFtcCgpIC1nZSAkd29yaykgewogICAgdGhyb3cgJ1NPVVJDRV9CT09UX0hPU1RfT1JfREVBRExJTkUnCn0KJGJvb3RQaXBlcz1bQ29sbGVjdGlvbnMuR2VuZXJpYy5MaXN0W0lPLlBpcGVzLk5hbWVkUGlwZUNsaWVudFN0cmVhbV1dOjpuZXcoKQp0cnkgewogICAgZm9yZWFjaCAoJGVudHJ5IGluIEAoQCgncmF3JyxbSU8uUGlwZXMuUGlwZURpcmVjdGlvbl06Ok91dCksQCgnY3RsJyxbSU8uUGlwZXMuUGlwZURpcmVjdGlvbl06OkluT3V0KSkpIHsKICAgICAgICAkbGVmdD0kd29yay1bRGlhZ25vc3RpY3MuU3RvcHdhdGNoXTo6R2V0VGltZXN0YW1wKCkKICAgICAgICBpZiAoJGxlZnQgLWxlIDApIHt0aHJvdyAnU09VUkNFX0JPT1RfQ09OTkVDVF9MQVRFJ30KICAgICAgICAkcGlwZT1bSU8uUGlwZXMuTmFtZWRQaXBlQ2xpZW50U3RyZWFtXTo6bmV3KCcuJywnY2MwMi1zbG90LUBARVZJREVOQ0VfSURAQC0nKyRlbnRyeVswXSwkZW50cnlbMV0sCiAgICAgICAgICAgIFtJTy5QaXBlcy5QaXBlT3B0aW9uc106OkFzeW5jaHJvbm91cyxbU2VjdXJpdHkuUHJpbmNpcGFsLlRva2VuSW1wZXJzb25hdGlvbkxldmVsXTo6SWRlbnRpZmljYXRpb24pCiAgICAgICAgJGJvb3RQaXBlcy5BZGQoJHBpcGUpCiAgICAgICAgJHBpcGUuQ29ubmVjdChbaW50XVtNYXRoXTo6TWluKDIwMDAsW01hdGhdOjpNYXgoMSxbTWF0aF06OkZsb29yKDEwMDAuMCokbGVmdC9bRGlhZ25vc3RpY3MuU3RvcHdhdGNoXTo6RnJlcXVlbmN5KSkpKQogICAgfQogICAgJGZpcnN0PSRib290UGlwZXNbMF0KICAgICRib290UGlwZXNbMF09JGJvb3RQaXBlc1sxXQogICAgJGJvb3RQaXBlc1sxXT0kZmlyc3QKICAgICRmaXJzdD0kbnVsbAogICAgJGNvbnRyb2w9JGJvb3RQaXBlc1swXQogICAgJGNvbnRyb2wuUmVhZE1vZGU9W0lPLlBpcGVzLlBpcGVUcmFuc21pc3Npb25Nb2RlXTo6TWVzc2FnZQogICAgJGxlbmd0aD05NzI4CiAgICAkcGFja2V0PVtieXRlW11dOjpuZXcoJGxlbmd0aCs4KQogICAgJGxlZnQ9JHdvcmstW0RpYWdub3N0aWNzLlN0b3B3YXRjaF06OkdldFRpbWVzdGFtcCgpCiAgICBpZiAoJGxlZnQgLWxlIDApIHt0aHJvdyAnU09VUkNFX0JPT1RfUkVBRF9MQVRFJ30KICAgICRzdG9wPVtUaHJlYWRpbmcuQ2FuY2VsbGF0aW9uVG9rZW5Tb3VyY2VdOjpuZXcoW2ludF1bTWF0aF06Ok1pbigyMDAwLFtNYXRoXTo6TWF4KDEsW01hdGhdOjpGbG9vcigxMDAwLjAqJGxlZnQvW0RpYWdub3N0aWNzLlN0b3B3YXRjaF06OkZyZXF1ZW5jeSkpKSkKICAgIHRyeSB7CiAgICAgICAgJGdvdD0kY29udHJvbC5SZWFkQXN5bmMoJHBhY2tldCwwLCRwYWNrZXQuTGVuZ3RoLCRzdG9wLlRva2VuKS5HZXRBd2FpdGVyKCkuR2V0UmVzdWx0KCkKICAgICAgICBpZiAoJGdvdCAtbmUgJHBhY2tldC5MZW5ndGggLW9yICEkY29udHJvbC5Jc01lc3NhZ2VDb21wbGV0ZSkge3Rocm93ICdTT1VSQ0VfQk9PVF9NRVNTQUdFX0JPVU5EQVJZJ30KICAgIH0gZmluYWxseSB7JHN0b3AuRGlzcG9zZSgpfQogICAgaWYgKFtEaWFnbm9zdGljcy5TdG9wd2F0Y2hdOjpHZXRUaW1lc3RhbXAoKSAtZ2UgJHdvcmspIHt0aHJvdyAnU09VUkNFX0JPT1RfRlJBTUVfTEFURSd9CiAgICAkYmluZGVyPVtieXRlW11dOjpuZXcoJGxlbmd0aCkKICAgIFtCdWZmZXJdOjpCbG9ja0NvcHkoJHBhY2tldCwwLCRiaW5kZXIsMCwkbGVuZ3RoKQogICAgaWYgKFtDb252ZXJ0XTo6VG9IZXhTdHJpbmcoW1NlY3VyaXR5LkNyeXB0b2dyYXBoeS5TSEEyNTZdOjpIYXNoRGF0YSgkYmluZGVyKSkuVG9Mb3dlckludmFyaWFudCgpIC1jbmUKICAgICAgICAnYmZmYzIxZjNjYjI3ZmEzZTlmMGNiZTgxMjExMWJjNTc3MjZjMjE2NmUwZTI2MTQ2N2QzYjdmY2UxYzM3ZGVkNScpIHt0aHJvdyAnU09VUkNFX0JPT1RfQklOREVSX1NIQSd9CiAgICAkbnVsbD1bUmVmbGVjdGlvbi5Bc3NlbWJseV06OkxvYWQoJGJpbmRlcikKICAgICRiaW5kZXI9JG51bGwKICAgICRvZmZlcj1bSU8uTWVtb3J5U3RyZWFtXTo6bmV3KCRwYWNrZXQsJGxlbmd0aCw4LCRmYWxzZSkKICAgIHRyeSB7CiAgICAgICAgJHBpY2tlZD1bQ0MwMlNob3J0U291cmNlQmluZGVyVjE4XTo6UmVhZCgkY29udHJvbCwkZXhwZWN0ZWRTdXBlcnZpc29yLCRvZmZlciwnQEBGSUxFX0lEQEAnLCdAQENBVEFMT0dfU0hBQEAnLAogICAgICAgICAgICAnQEBTQ09QRV9TSEFAQCcsJ0BAUlVOTkVSX1NIQUBAJywnQEBOQVRJVkVfU0hBQEAnKQogICAgfSBmaW5hbGx5IHskb2ZmZXIuRGlzcG9zZSgpOyRvZmZlcj0kbnVsbDskcGFja2V0PSRudWxsfQogICAgaWYgKFtEaWFnbm9zdGljcy5TdG9wd2F0Y2hdOjpHZXRUaW1lc3RhbXAoKSAtZ2UgJHdvcmspIHt0aHJvdyAnU09VUkNFX0JPT1RfTUVNQkVSU19MQVRFJ30KfSBjYXRjaCB7CiAgICBmb3JlYWNoICgkcGlwZSBpbiAkYm9vdFBpcGVzKSB7JHBpcGUuRGlzcG9zZSgpfQogICAgJGJvb3RQaXBlcy5DbGVhcigpCiAgICB0aHJvdwp9Cg==";
    const string TicketSchema="cc02-hosted-runner-launch-v1";
    static readonly UTF8Encoding Utf8=new(false,true);
    static readonly string[] Keys={"schema","evidenceId","supervisorPid","supervisorCreated","ordinaryPid","ordinaryCreated",
        "workDeadline","tailDeadline","masterFileId","sourceScopeSha","catalogSha"};

    [DllImport("kernel32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool IsProcessInJob(IntPtr process,IntPtr job,out bool inJob);
    [DllImport("advapi32.dll",ExactSpelling=true,SetLastError=true)]
    static extern bool GetTokenInformation(SafeAccessTokenHandle handle,int kind,out int number,int bytes,out int used);

    internal sealed record Launch(int SupervisorPid,long SupervisorCreated,int OrdinaryPid,long OrdinaryCreated,
        long Work,long Tail,string MasterId,string ScopeSha,string CatalogSha);

    internal sealed class FixedHost : PSHost
    {
        readonly Guid instance=Guid.NewGuid();
        internal int? RequestedExit;
        public override Guid InstanceId=>instance;
        public override string Name=>"CC02HostedRunnerFixed";
        public override Version Version=>new(1,0);
        public override PSHostUserInterface UI=>null;
        public override CultureInfo CurrentCulture=>CultureInfo.CurrentCulture;
        public override CultureInfo CurrentUICulture=>CultureInfo.CurrentUICulture;
        public override void SetShouldExit(int exitCode){RequestedExit=exitCode;}
        public override void EnterNestedPrompt(){throw new NotSupportedException("CC02_HOST_NO_PROMPT");}
        public override void ExitNestedPrompt(){throw new NotSupportedException("CC02_HOST_NO_PROMPT");}
        public override void NotifyBeginApplication(){}
        public override void NotifyEndApplication(){}
    }

    static void Need(bool ok,string issue){if(!ok)throw new InvalidOperationException(issue);}
    static string Text(JsonElement e,string key)=>e.GetProperty(key).GetString();
    static string Ft(long v)=>v.ToString(CultureInfo.InvariantCulture);

    static string Hex(JsonElement e,string key,int width)
    {
        string text=Text(e,key);
        Need(text?.Length==width,"HOSTED_LAUNCH_HEX");
        bool nonzero=false;
        foreach(char c in text){
            Need(c>='0'&&c<='9'||c>='a'&&c<='f',"HOSTED_LAUNCH_HEX");
            nonzero|=c!='0';
        }
        Need(nonzero,"HOSTED_LAUNCH_HEX");
        return text;
    }

    static long Positive(JsonElement e,string key)
    {
        string s=Text(e,key);
        Need(long.TryParse(s,NumberStyles.None,CultureInfo.InvariantCulture,out long value)&&value>0&&Ft(value)==s,
            "HOSTED_LAUNCH_DECIMAL");
        return value;
    }

    internal static Launch Parse(string encoded,long now,long frequency,int self)
    {
        Need(encoded?.Length>0&&encoded.Length<=4096,"HOSTED_LAUNCH_ENCODED_WIDTH");
        byte[] bytes=Convert.FromBase64String(encoded);
        Need(bytes.Length<=3072&&Convert.ToBase64String(bytes)==encoded,"HOSTED_LAUNCH_BASE64");
        using var d=JsonDocument.Parse(bytes,new JsonDocumentOptions{MaxDepth=3});
        var root=d.RootElement;
        Need(root.ValueKind==JsonValueKind.Object,"HOSTED_LAUNCH_OBJECT");
        var fields=new HashSet<string>(Keys,StringComparer.Ordinal);
        foreach(var p in root.EnumerateObject())Need(fields.Remove(p.Name),"HOSTED_LAUNCH_FIELDS");
        Need(fields.Count==0,"HOSTED_LAUNCH_FIELDS");
        Need(Text(root,"schema")==TicketSchema&&Text(root,"evidenceId")==EvidenceId,"HOSTED_LAUNCH_SCOPE_ID");
        int parent=root.GetProperty("supervisorPid").GetInt32(),desktop=root.GetProperty("ordinaryPid").GetInt32();
        Need(parent>0&&desktop>0&&parent!=self&&desktop!=self&&desktop!=parent,"HOSTED_LAUNCH_PROCESS_SCOPE");
        long supervisorBorn=Positive(root,"supervisorCreated"),desktopBorn=Positive(root,"ordinaryCreated");
        long work=Positive(root,"workDeadline"),tail=Positive(root,"tailDeadline");
        Need(now>0&&frequency>0&&frequency<=long.MaxValue/150&&work>now&&work-now<=120*frequency&&
            tail>work&&tail-work<=30*frequency,"HOSTED_LAUNCH_TIME_SCOPE");
        return new Launch(parent,supervisorBorn,desktop,desktopBorn,work,tail,
            Hex(root,"masterFileId",48),Hex(root,"sourceScopeSha",64),Hex(root,"catalogSha",64));
    }

    internal static string Render(Launch p)
    {
        byte[] bytes=Convert.FromBase64String(Template);
        Need(bytes.Length==2695&&Convert.ToHexString(SHA256.HashData(bytes)).ToLowerInvariant()==BootstrapSha,
            "HOSTED_BOOT_STORED_TEMPLATE");
        string prefix=Utf8.GetString(bytes)
            .Replace("@@WORK_DEADLINE@@",Ft(p.Work)).Replace("@@SUPERVISOR_PID@@",Ft(p.SupervisorPid))
            .Replace("@@WORKER_IMAGE@@",Image).Replace("@@EVIDENCE_ID@@",EvidenceId)
            .Replace("@@FILE_ID@@",p.MasterId).Replace("@@CATALOG_SHA@@",p.CatalogSha)
            .Replace("@@SCOPE_SHA@@",p.ScopeSha).Replace("@@RUNNER_SHA@@",RunnerSha).Replace("@@NATIVE_SHA@@",NativeSha);
        Need(!prefix.Contains("@@",StringComparison.Ordinal),"HOSTED_BOOT_UNEXPANDED");
        int end=prefix.LastIndexOf("\n} catch {",StringComparison.Ordinal);
        Need(end>=0,"HOSTED_BOOT_OUTPUT_BOUNDARY");
        const string handoff="\n    @{ Runner=$picked.Runner; Native=$picked.Native; Pipes=$bootPipes; Control=$picked.VerifyControl }";
        string body=prefix.Insert(end,handoff);
        Need(body.Length<=6100,"HOSTED_BOOT_SCRIPT_WIDTH");
        return body;
    }

    internal sealed class Prepared : IDisposable
    {
        byte[] runner;
        internal readonly Queue<byte[]> Native=new();
        internal readonly List<NamedPipeClientStream> Pipes;
        internal readonly Func<NamedPipeClientStream,int,bool> Control;

        internal Prepared(byte[] runner,byte[] native,List<NamedPipeClientStream> pipes,
            Func<NamedPipeClientStream,int,bool> control){
            this.runner=runner;Native.Enqueue(native);Pipes=pipes;Control=control;
        }
        internal string TakeRunnerText(){
            byte[] bytes=Interlocked.Exchange(ref runner,null);
            Need(bytes!=null,"HOSTED_BOOT_HANDOFF_USED");
            return Utf8.GetString(bytes);
        }
        public void Dispose(){
            runner=null;
            Native.Clear();
            ClosePipes(Pipes);
        }
    }

    static void ClosePipes(List<NamedPipeClientStream> pipes){
        if(pipes==null)return;
        Exception first=null;
        foreach(var pipe in pipes){
            try {pipe?.Dispose();}
            catch(Exception failure){first??=failure;}
        }
        pipes.Clear();
        if(first!=null)throw new InvalidOperationException("HOSTED_BOOT_PIPE_CLOSE_UNKNOWN",first);
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    internal static Prepared Prepare(Runspace runspace,string fixedBootstrap,long workDeadline){
        var ast=Parser.ParseInput(fixedBootstrap,out _,out var errors);
        Need(errors.Length==0&&Stopwatch.GetTimestamp()<workDeadline,"HOSTED_BOOT_PREPARE");
        using var shell=PowerShell.Create();
        shell.Runspace=runspace;
        // The SDK command is fixed. The parsed bootstrap has its own scope
        // and never becomes this reusable command's stored source text.
        shell.AddScript("param([scriptblock]$bootstrap) & $bootstrap",true).AddArgument(ast.GetScriptBlock());
        var values=shell.Invoke();
        var table=values.Count==1?values[0].BaseObject as Hashtable:null;
        var pipes=table?["Pipes"] as List<NamedPipeClientStream>;
        try {
            Need(!shell.HadErrors&&table?.Count==4&&Stopwatch.GetTimestamp()<workDeadline,
                "HOSTED_BOOT_PREPARED_RESULT");
            var runner=table["Runner"] as byte[];
            var native=table["Native"] as byte[];
            var control=table["Control"] as Func<NamedPipeClientStream,int,bool>;
            Need(runner?.Length==24293&&native?.Length==54784&&pipes?.Count==2&&
                pipes[0]?.IsConnected==true&&pipes[1]?.IsConnected==true&&
                !ReferenceEquals(pipes[0],pipes[1])&&control!=null,"HOSTED_BOOT_HANDOFF_FIELDS");
            return new Prepared(runner,native,pipes,control);
        } catch {
            ClosePipes(pipes);
            throw;
        }
    }

    internal static int RunPrepared(Runspace runspace,FixedHost host,Launch p,Prepared prepared){
        Need(Stopwatch.GetTimestamp()<p.Work,"HOSTED_RUNNER_OPEN_LATE");
        using var shell=PowerShell.Create();
        shell.Runspace=runspace;
        shell.AddScript(prepared.TakeRunnerText(),true)
            .AddParameter("ExecuteApprovedRun",new SwitchParameter(true))
            .AddParameter("NativeSource",prepared.Native)
            .AddParameter("BootPipes",prepared.Pipes)
            .AddParameter("VerifiedControl",prepared.Control)
            .AddParameter("ExpectedMasterId",p.MasterId)
            .AddParameter("ExecutionApprovalSha256",p.ScopeSha)
            .AddParameter("ProbeSha256",ProbeSha)
            .AddParameter("ProbeLength",ProbeLength)
            .AddParameter("ProbeFileId",ProbeId)
            .AddParameter("StagingSd",StageSd)
            .AddParameter("PublishedSd",PublishedSd)
            .AddParameter("ClaimSd",ClaimSd)
            .AddParameter("OrdinaryHostPid",p.OrdinaryPid)
            .AddParameter("OrdinaryHostCreated",p.OrdinaryCreated)
            .AddParameter("OrdinaryHostImage",Desktop)
            .AddParameter("SupervisorPid",p.SupervisorPid)
            .AddParameter("SupervisorCreated",p.SupervisorCreated)
            .AddParameter("SupervisorImage",Supervisor)
            .AddParameter("EvidenceId",EvidenceId)
            .AddParameter("SupervisorWorkDeadline",p.Work)
            .AddParameter("SupervisorTailDeadline",p.Tail);
        try{
            var output=shell.Invoke();
            if(host.RequestedExit.HasValue&&host.RequestedExit.Value!=0)return host.RequestedExit.Value;
            Need(!shell.HadErrors&&output.Count==0,"HOSTED_RUNNER_UNEXPECTED_PIPELINE");
        }catch(PipelineStoppedException) when(host.RequestedExit.HasValue&&host.RequestedExit.Value!=0){return host.RequestedExit.Value;}
        return Stopwatch.GetTimestamp()<p.Tail?0:2;
    }

    static void VerifyHost()
    {
        Need(OperatingSystem.IsWindows()&&Environment.Is64BitProcess&&Environment.Version.ToString()=="10.0.14"&&
            String.Equals(Environment.ProcessPath,Image,StringComparison.Ordinal)&&
            IsProcessInJob(new IntPtr(-1),IntPtr.Zero,out bool job)&&!job,"HOSTED_RUNNER_JOB_OR_IMAGE");
        using var identity=WindowsIdentity.GetCurrent(TokenAccessLevels.Query|TokenAccessLevels.Duplicate);
        var token=identity.AccessToken;
        Need(identity.User?.Value==Owner&&identity.ImpersonationLevel==TokenImpersonationLevel.None&&
            new WindowsPrincipal(identity).IsInRole(WindowsBuiltInRole.Administrator)&&
            GetTokenInformation(token,8,out int kind,4,out int kindWidth)&&kind==1&&kindWidth==4&&
            GetTokenInformation(token,20,out int elevated,4,out int elevWidth)&&elevated==1&&elevWidth==4,
            "HOSTED_RUNNER_PRIMARY_TOKEN");
        var engine=typeof(PowerShell).Assembly;
        Need(String.Equals(engine.Location,Path.Combine(EngineRoot,"System.Management.Automation.dll"),StringComparison.Ordinal)&&
            engine.ManifestModule.ModuleVersionId.ToString("D")=="3cdcbc79-3cd6-4f39-a354-e3f5c63accfe",
            "HOSTED_RUNNER_ENGINE_ID");
    }

    static InitialSessionState CreateCommandState()
    {
        var state=InitialSessionState.Create();
        state.LanguageMode=PSLanguageMode.FullLanguage;
        state.Variables.Add(new SessionStateVariableEntry("IsWindows",OperatingSystem.IsWindows(),"Runtime platform"));
        state.Variables.Add(new SessionStateVariableEntry("PSModuleAutoLoadingPreference","None","Fixed source commands"));
        var core=typeof(PowerShell).Assembly;
        var utility=Assembly.Load(new AssemblyName("Microsoft.PowerShell.Commands.Utility"));
        var management=Assembly.Load(new AssemblyName("Microsoft.PowerShell.Commands.Management"));
        void Add(string name,Assembly source,string type) =>
            state.Commands.Add(new SessionStateCmdletEntry(name,source.GetType("Microsoft.PowerShell.Commands."+type,true),null));
        Add("Set-StrictMode",core,"SetStrictModeCommand");
        Add("Where-Object",core,"WhereObjectCommand");
        Add("ConvertTo-Json",utility,"ConvertToJsonCommand");
        Add("ConvertFrom-Json",utility,"ConvertFromJsonCommand");
        Add("Get-Service",management,"GetServiceCommand");
        return state;
    }

    public static int Main(string[] args)
    {
        Console.OutputEncoding=Utf8;
        Launch state=null;
        int failureStage=20;
        try{
            Need(args.Length==1,"HOSTED_LAUNCH_ARGUMENTS");
            state=Parse(args[0],Stopwatch.GetTimestamp(),Stopwatch.Frequency,Environment.ProcessId);
            failureStage=21;
            VerifyHost();
            failureStage=22;
            Environment.SetEnvironmentVariable("PSModulePath",Path.Combine(EngineRoot,"Modules"),EnvironmentVariableTarget.Process);
            var host=new FixedHost();
            using var rs=RunspaceFactory.CreateRunspace(host,CreateCommandState());
            rs.Open();
            failureStage=23;
            using var prepared=Prepare(rs,Render(state),state.Work);
            failureStage=24;
            return RunPrepared(rs,host,state,prepared);
        }catch(Exception error){
            if(state==null||Stopwatch.GetTimestamp()<state.Tail){
                string reason=error.GetBaseException().Message;
                if(reason.Length>160||reason.IndexOfAny(new[]{'\r','\n'})>=0)reason="HOSTED_RUNNER_UNKNOWN";
                Console.Error.WriteLine(reason);
            }
            return failureStage;
        }
    }
}
