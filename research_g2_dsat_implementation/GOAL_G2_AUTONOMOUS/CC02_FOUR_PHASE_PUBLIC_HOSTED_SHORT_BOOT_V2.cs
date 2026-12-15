
using System;
using System.Globalization;
using System.IO;
using System.Management.Automation;
using System.Management.Automation.Host;
using System.Management.Automation.Runspaces;
using System.Text;

internal static class CC02HostedShortBootFixtureV1
{
    const string EngineRoot=@"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell";
    const string Prefix="# CC02_LOCAL_BOOTSTRAP_FIXTURE_V1\n";

    sealed class FixtureHost : PSHost
    {
        readonly Guid id=Guid.NewGuid();
        internal int? RequestedExit;
        public override Guid InstanceId=>id;
        public override string Name=>"CC02HostedShortBootFixture";
        public override Version Version=>new Version(1,0);
        public override PSHostUserInterface UI=>null;
        public override CultureInfo CurrentCulture=>CultureInfo.CurrentCulture;
        public override CultureInfo CurrentUICulture=>CultureInfo.CurrentUICulture;
        public override void SetShouldExit(int exitCode){RequestedExit=exitCode;}
        public override void EnterNestedPrompt(){throw new NotSupportedException("PUBLIC_HOST_NO_PROMPT");}
        public override void ExitNestedPrompt(){throw new NotSupportedException("PUBLIC_HOST_NO_PROMPT");}
        public override void NotifyBeginApplication(){}
        public override void NotifyEndApplication(){}
    }

    static void Need(bool ok,string issue){if(!ok)throw new InvalidOperationException(issue);}
    public static int Main(string[] args)
    {
        Console.OutputEncoding=new UTF8Encoding(false,true);
        try{
            Need(args.Length==1&&args[0].Length<=15900&&Environment.Version.ToString()=="10.0.14",
                "PUBLIC_HOSTED_BOOT_ARGUMENTS");
            var engine=typeof(PowerShell).Assembly;
            Need(String.Equals(engine.Location,Path.Combine(EngineRoot,"System.Management.Automation.dll"),StringComparison.OrdinalIgnoreCase)&&
                engine.ManifestModule.ModuleVersionId.ToString("D")=="3cdcbc79-3cd6-4f39-a354-e3f5c63accfe",
                "PUBLIC_HOSTED_ENGINE_ID");
            string script=new UnicodeEncoding(false,false,true).GetString(Convert.FromBase64String(args[0]));
            Need(script.StartsWith(Prefix,StringComparison.Ordinal)&&script.Length<=6100,"PUBLIC_HOSTED_SCRIPT_DOMAIN");
            var host=new FixtureHost();
            using var rs=RunspaceFactory.CreateRunspace(host,InitialSessionState.CreateDefault2());
            rs.Open();
            using var shell=PowerShell.Create();
            shell.Runspace=rs;
            shell.AddScript(script,false);
            try{
                var extra=shell.Invoke();
                if(host.RequestedExit.HasValue)return host.RequestedExit.Value;
                if(shell.HadErrors&&shell.Streams.Error.Count>0)throw shell.Streams.Error[0].Exception;
                Need(extra.Count==0,"PUBLIC_HOSTED_UNEXPECTED_PIPELINE");
            }catch(PipelineStoppedException) when(host.RequestedExit.HasValue){return host.RequestedExit.Value;}
            return 0;
        }catch(Exception error){
            string note=error.GetBaseException().Message;
            Console.Error.WriteLine(note.Length<=320?note:"PUBLIC_HOSTED_BOOT_UNKNOWN");
            return 24;
        }
    }
}
