
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Management.Automation;
using System.Management.Automation.Host;
using System.Management.Automation.Runspaces;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using System.Text.Json;
using Microsoft.Win32.SafeHandles;

internal static class CC02HostedRunnerFixedEntryV1
{
    internal const string Image=@"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V7.exe";
    const string EngineRoot=@"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\native\powershell";
    const string Desktop=@"C:\Windows\explorer.exe";
    const string Supervisor=@"C:\Program Files\dotnet\dotnet.exe";
    const string Owner="S-1-5-21-3999791725-3004789629-844009965-1001";
    const string EvidenceId="7cf047890964437e998077f1ad6237a9";
    const string RunnerSha="0dceab1071b31f5327b62d3340172f359288620e88c8c1b52f177c55762fdca9";
    const string NativeSha="7679122cd3ea897b99037125677383e22ce9cfd9b0184b784cc5d8735c283055";
    const int ProbeLength=63886;
    const string ProbeSha="4c07ceebf2ea0ecb7b3c0a44c67ad82e3b90a85198ed2eff88a63deab09898dd";
    const string ProbeId="b15eeaec8deaec5e35400100000099000000000000000000";
    const string StageSd="1d6bc051150ff21de4b28f7c70b50627ba8286a9a5321537dd6a0c5c42d651d1";
    const string PublishedSd="8a4b3bfa29bf051f0d2926f5d439ac15f5710d1981f7f6b942727a1df541c691";
    const string ClaimSd="596132da433eee06b638403cebba9afa9fa2b03603eed60521f215394fd24441";
    const string BootstrapSha="75998a0fd7ac420e9d657ad518d5007bb84f875f7b462133fa329ea600aeb3e6";
    const string Template="JEVycm9yQWN0aW9uUHJlZmVyZW5jZT0nU3RvcCcKU2V0LVN0cmljdE1vZGUgLVZlcnNpb24gTGF0ZXN0CiR3b3JrPVtsb25nXSdAQFdPUktfREVBRExJTkVAQCcKJGV4cGVjdGVkU3VwZXJ2aXNvcj1baW50XSdAQFNVUEVSVklTT1JfUElEQEAnCmlmIChbRW52aXJvbm1lbnRdOjpQcm9jZXNzUGF0aCAtY25lICdAQFdPUktFUl9JTUFHRUBAJyAtb3IgW0RpYWdub3N0aWNzLlN0b3B3YXRjaF06OkdldFRpbWVzdGFtcCgpIC1nZSAkd29yaykgewogICAgdGhyb3cgJ1NPVVJDRV9CT09UX0hPU1RfT1JfREVBRExJTkUnCn0KJGJvb3RQaXBlcz1bQ29sbGVjdGlvbnMuR2VuZXJpYy5MaXN0W0lPLlBpcGVzLk5hbWVkUGlwZUNsaWVudFN0cmVhbV1dOjpuZXcoKQp0cnkgewogICAgZm9yZWFjaCAoJGVudHJ5IGluIEAoQCgncmF3JyxbSU8uUGlwZXMuUGlwZURpcmVjdGlvbl06Ok91dCksQCgnY3RsJyxbSU8uUGlwZXMuUGlwZURpcmVjdGlvbl06OkluT3V0KSkpIHsKICAgICAgICAkbGVmdD0kd29yay1bRGlhZ25vc3RpY3MuU3RvcHdhdGNoXTo6R2V0VGltZXN0YW1wKCkKICAgICAgICBpZiAoJGxlZnQgLWxlIDApIHt0aHJvdyAnU09VUkNFX0JPT1RfQ09OTkVDVF9MQVRFJ30KICAgICAgICAkcGlwZT1bSU8uUGlwZXMuTmFtZWRQaXBlQ2xpZW50U3RyZWFtXTo6bmV3KCcuJywnY2MwMi1zbG90LUBARVZJREVOQ0VfSURAQC0nKyRlbnRyeVswXSwkZW50cnlbMV0sCiAgICAgICAgICAgIFtJTy5QaXBlcy5QaXBlT3B0aW9uc106OkFzeW5jaHJvbm91cyxbU2VjdXJpdHkuUHJpbmNpcGFsLlRva2VuSW1wZXJzb25hdGlvbkxldmVsXTo6SWRlbnRpZmljYXRpb24pCiAgICAgICAgJGJvb3RQaXBlcy5BZGQoJHBpcGUpCiAgICAgICAgJHBpcGUuQ29ubmVjdChbaW50XVtNYXRoXTo6TWluKDIwMDAsW01hdGhdOjpNYXgoMSxbTWF0aF06OkZsb29yKDEwMDAuMCokbGVmdC9bRGlhZ25vc3RpY3MuU3RvcHdhdGNoXTo6RnJlcXVlbmN5KSkpKQogICAgfQogICAgJGZpcnN0PSRib290UGlwZXNbMF0KICAgICRib290UGlwZXNbMF09JGJvb3RQaXBlc1sxXQogICAgJGJvb3RQaXBlc1sxXT0kZmlyc3QKICAgICRmaXJzdD0kbnVsbAogICAgJGNvbnRyb2w9JGJvb3RQaXBlc1swXQogICAgJGNvbnRyb2wuUmVhZE1vZGU9W0lPLlBpcGVzLlBpcGVUcmFuc21pc3Npb25Nb2RlXTo6TWVzc2FnZQogICAgJGxlbmd0aD0xMDc1MgogICAgJHBhY2tldD1bYnl0ZVtdXTo6bmV3KCRsZW5ndGgrOCkKICAgICRsZWZ0PSR3b3JrLVtEaWFnbm9zdGljcy5TdG9wd2F0Y2hdOjpHZXRUaW1lc3RhbXAoKQogICAgaWYgKCRsZWZ0IC1sZSAwKSB7dGhyb3cgJ1NPVVJDRV9CT09UX1JFQURfTEFURSd9CiAgICAkc3RvcD1bVGhyZWFkaW5nLkNhbmNlbGxhdGlvblRva2VuU291cmNlXTo6bmV3KFtpbnRdW01hdGhdOjpNaW4oMjAwMCxbTWF0aF06Ok1heCgxLFtNYXRoXTo6Rmxvb3IoMTAwMC4wKiRsZWZ0L1tEaWFnbm9zdGljcy5TdG9wd2F0Y2hdOjpGcmVxdWVuY3kpKSkpCiAgICB0cnkgewogICAgICAgICRnb3Q9JGNvbnRyb2wuUmVhZEFzeW5jKCRwYWNrZXQsMCwkcGFja2V0Lkxlbmd0aCwkc3RvcC5Ub2tlbikuR2V0QXdhaXRlcigpLkdldFJlc3VsdCgpCiAgICAgICAgaWYgKCRnb3QgLW5lICRwYWNrZXQuTGVuZ3RoIC1vciAhJGNvbnRyb2wuSXNNZXNzYWdlQ29tcGxldGUpIHt0aHJvdyAnU09VUkNFX0JPT1RfTUVTU0FHRV9CT1VOREFSWSd9CiAgICB9IGZpbmFsbHkgeyRzdG9wLkRpc3Bvc2UoKX0KICAgIGlmIChbRGlhZ25vc3RpY3MuU3RvcHdhdGNoXTo6R2V0VGltZXN0YW1wKCkgLWdlICR3b3JrKSB7dGhyb3cgJ1NPVVJDRV9CT09UX0ZSQU1FX0xBVEUnfQogICAgJGJpbmRlcj1bYnl0ZVtdXTo6bmV3KCRsZW5ndGgpCiAgICBbQnVmZmVyXTo6QmxvY2tDb3B5KCRwYWNrZXQsMCwkYmluZGVyLDAsJGxlbmd0aCkKICAgIGlmIChbQ29udmVydF06OlRvSGV4U3RyaW5nKFtTZWN1cml0eS5DcnlwdG9ncmFwaHkuU0hBMjU2XTo6SGFzaERhdGEoJGJpbmRlcikpLlRvTG93ZXJJbnZhcmlhbnQoKSAtY25lCiAgICAgICAgJzcwNjFjZGY2MjIxNWNlNmNiOWU0MTZkNmY4YjU4MTI3NGFlYTE5NDllZjI5Y2ZmNWQ4OWE5MmU0Mjk5ZDczMjAnKSB7dGhyb3cgJ1NPVVJDRV9CT09UX0JJTkRFUl9TSEEnfQogICAgJG51bGw9W1JlZmxlY3Rpb24uQXNzZW1ibHldOjpMb2FkKCRiaW5kZXIpCiAgICAkYmluZGVyPSRudWxsCiAgICAkb2ZmZXI9W0lPLk1lbW9yeVN0cmVhbV06Om5ldygkcGFja2V0LCRsZW5ndGgsOCwkZmFsc2UpCiAgICB0cnkgewogICAgICAgICRwaWNrZWQ9W0NDMDJTaG9ydFNvdXJjZUJpbmRlclY0XTo6UmVhZCgkY29udHJvbCwkZXhwZWN0ZWRTdXBlcnZpc29yLCRvZmZlciwnQEBGSUxFX0lEQEAnLCdAQENBVEFMT0dfU0hBQEAnLAogICAgICAgICAgICAnQEBTQ09QRV9TSEFAQCcsJ0BAUlVOTkVSX1NIQUBAJywnQEBOQVRJVkVfU0hBQEAnKQogICAgfSBmaW5hbGx5IHskb2ZmZXIuRGlzcG9zZSgpOyRvZmZlcj0kbnVsbDskcGFja2V0PSRudWxsfQogICAgaWYgKFtEaWFnbm9zdGljcy5TdG9wd2F0Y2hdOjpHZXRUaW1lc3RhbXAoKSAtZ2UgJHdvcmspIHt0aHJvdyAnU09VUkNFX0JPT1RfTUVNQkVSU19MQVRFJ30KfSBjYXRjaCB7CiAgICBmb3JlYWNoICgkcGlwZSBpbiAkYm9vdFBpcGVzKSB7JHBpcGUuRGlzcG9zZSgpfQogICAgJGJvb3RQaXBlcy5DbGVhcigpCiAgICB0aHJvdwp9Cg==";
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

    sealed class FixedHost : PSHost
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
        string setup=@"
try {
    $queue=[Collections.Generic.Queue[byte[]]]::new()
    $queue.Enqueue($picked.Native)
    $verifiedControl=$picked.VerifyControl
    $source=[Text.UTF8Encoding]::new($false,$true).GetString($picked.Runner)
    $picked=$null
    $script=[ScriptBlock]::Create($source)
    $source=$null
";
        string step="& $script -ExecuteApprovedRun -NativeSource $queue -BootPipes $bootPipes -VerifiedControl $verifiedControl"+
            " -ExpectedMasterId '"+p.MasterId+"' -ExecutionApprovalSha256 '"+p.ScopeSha+"' -ProbeSha256 '"+ProbeSha+"'"+
            " -ProbeLength "+Ft(ProbeLength)+" -ProbeFileId '"+ProbeId+"'"+
            " -StagingSd '"+StageSd+"' -PublishedSd '"+PublishedSd+"' -ClaimSd '"+ClaimSd+"'"+
            " -OrdinaryHostPid "+Ft(p.OrdinaryPid)+" -OrdinaryHostCreated "+Ft(p.OrdinaryCreated)+" -OrdinaryHostImage '"+Desktop+"'"+
            " -SupervisorPid "+Ft(p.SupervisorPid)+" -SupervisorCreated "+Ft(p.SupervisorCreated)+" -SupervisorImage '"+Supervisor+"'"+
            " -EvidenceId '"+EvidenceId+"' -SupervisorWorkDeadline "+Ft(p.Work)+" -SupervisorTailDeadline "+Ft(p.Tail);
        string body=prefix+setup+step+"\n} finally { foreach ($pipe in $bootPipes) { $pipe.Dispose() } }";
        Need(body.Length<=6100,"HOSTED_BOOT_SCRIPT_WIDTH");
        return body;
    }

    static void VerifyHost()
    {
        Need(OperatingSystem.IsWindows()&&Environment.Is64BitProcess&&Environment.Version.ToString()=="10.0.14"&&
            String.Equals(Environment.ProcessPath,Image,StringComparison.Ordinal)&&
            IsProcessInJob(new IntPtr(-1),IntPtr.Zero,out bool job)&&!job,"HOSTED_RUNNER_JOB_OR_IMAGE");
        using var identity=WindowsIdentity.GetCurrent(TokenAccessLevels.Query);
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

    public static int Main(string[] args)
    {
        Console.OutputEncoding=Utf8;
        Launch state=null;
        try{
            Need(args.Length==1,"HOSTED_LAUNCH_ARGUMENTS");
            state=Parse(args[0],Stopwatch.GetTimestamp(),Stopwatch.Frequency,Environment.ProcessId);
            VerifyHost();
            string body=Render(state);
            Environment.SetEnvironmentVariable("PSModulePath",Path.Combine(EngineRoot,"Modules"),EnvironmentVariableTarget.Process);
            var host=new FixedHost();
            using var rs=RunspaceFactory.CreateRunspace(host,InitialSessionState.CreateDefault2());
            rs.Open();
            Need(Stopwatch.GetTimestamp()<state.Work,"HOSTED_RUNNER_OPEN_LATE");
            using var shell=PowerShell.Create();
            shell.Runspace=rs;
            shell.AddScript(body,false);
            try{
                var extra=shell.Invoke();
                if(host.RequestedExit.HasValue&&host.RequestedExit.Value!=0)return host.RequestedExit.Value;
                Need(!shell.HadErrors&&extra.Count==0,"HOSTED_RUNNER_UNEXPECTED_PIPELINE");
            }catch(PipelineStoppedException) when(host.RequestedExit.HasValue&&host.RequestedExit.Value!=0){return host.RequestedExit.Value;}
            return Stopwatch.GetTimestamp()<state.Tail?0:2;
        }catch(Exception error){
            if(state==null||Stopwatch.GetTimestamp()<state.Tail){
                string reason=error.GetBaseException().Message;
                if(reason.Length>160||reason.IndexOfAny(new[]{'\r','\n'})>=0)reason="HOSTED_RUNNER_UNKNOWN";
                Console.Error.WriteLine(reason);
            }
            return 2;
        }
    }
}
