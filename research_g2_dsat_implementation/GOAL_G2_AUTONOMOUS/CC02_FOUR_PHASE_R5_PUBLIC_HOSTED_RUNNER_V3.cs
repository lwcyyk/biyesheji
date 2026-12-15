
using System;
using System.Collections.Generic;
using System.IO;
using System.Management.Automation;
using System.Management.Automation.Runspaces;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;

internal static class PublicHostedRunner
{
    const string Root=@"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS";
    const string EngineRoot=@"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell";
    const string RunnerSha="5c0d7dec513dfa1dc1751b2e70c05ba5c9a94767264963fed9f56cf156607af4";
    const string NativeSha="d792513aace6f3429e30566e2189ad3ece8f6986cf1843b48dc89b4d189913c5";

    static void Need(bool ok,string issue){if(!ok)throw new InvalidOperationException(issue);}
    static byte[] Read(string leaf,int bytes,string sha){
        using var f=new FileStream(Path.Combine(Root,leaf),FileMode.Open,FileAccess.Read,FileShare.Read,1);
        Need(f.Length==bytes,"HOSTED_RESEARCH_WIDTH");
        var b=new byte[bytes];f.ReadExactly(b);
        Need(f.ReadByte()==-1&&Convert.ToHexString(SHA256.HashData(b)).ToLowerInvariant()==sha,"HOSTED_RESEARCH_DIGEST");
        return b;
    }

    public static int Main()
    {
        Need(Environment.Version.ToString()=="10.0.14","HOSTED_MANAGED_VERSION");
        var engine=typeof(PowerShell).Assembly;
        Need(String.Equals(engine.Location,Path.Combine(EngineRoot,"System.Management.Automation.dll"),StringComparison.OrdinalIgnoreCase),
            "HOSTED_SMA_SOURCE");
        var state=InitialSessionState.CreateDefault2();
        using var rs=RunspaceFactory.CreateRunspace(state);
        rs.Open();
        string text=new UTF8Encoding(false,true).GetString(Read("CC02_SYNTHETIC_SLOT_RUNNER_V27.ps1",23797,RunnerSha));
        var script=ScriptBlock.Create(text);
        var native=Assembly.Load(Read("CC02_RUNNER_V24_NATIVE.dll",46592,NativeSha));
        var frame=Activator.CreateInstance(native.GetType("CC02SyntheticRunner.Native+Frame",true));
        var budget=Activator.CreateInstance(native.GetType("CC02SyntheticRunner.Budget",true),54892,false);
        string result,serviceState;
        using(var shell=PowerShell.Create()){
            shell.Runspace=rs;
            shell.AddCommand("ConvertTo-Json").AddParameter("Compress",true).AddParameter("InputObject",
                new Dictionary<string,string>{{"scope","hosted-public-load"}});
            var json=shell.Invoke<string>();
            if(shell.HadErrors)throw new InvalidOperationException("HOSTED_JSON_CMDLET:"+shell.Streams.Error[0]);
            Need(json.Count==1&&json[0].Contains("hosted-public-load",StringComparison.Ordinal),"HOSTED_JSON_RESULT");
            shell.Commands.Clear();
            shell.AddCommand("Get-Command").AddParameter("Name","Get-Service").AddParameter("ErrorAction","Stop");
            var cmd=shell.Invoke();
            if(shell.HadErrors)throw new InvalidOperationException("HOSTED_SERVICE_CMDLET:"+shell.Streams.Error[0]);
            Need(cmd.Count==1,"HOSTED_SERVICE_COMMAND");
            result=cmd[0].Properties["Source"].Value.ToString();

            shell.Commands.Clear();
            shell.AddCommand("ConvertFrom-Json").AddParameter("InputObject",json[0]).AddParameter("ErrorAction","Stop");
            var decoded=shell.Invoke();
            if(shell.HadErrors)throw new InvalidOperationException("HOSTED_JSON_DECODE:"+shell.Streams.Error[0]);
            Need(decoded.Count==1&&decoded[0].Properties["scope"].Value as string=="hosted-public-load",
                "HOSTED_JSON_ROUND_TRIP");
            shell.Commands.Clear();
            shell.AddCommand("Get-Service").AddParameter("Name","seclogon").AddParameter("ErrorAction","Stop");
            var service=shell.Invoke();
            if(shell.HadErrors)throw new InvalidOperationException("HOSTED_SERVICE_READ:"+shell.Streams.Error[0]);
            Need(service.Count==1&&service[0].Properties["Name"].Value as string=="seclogon","HOSTED_SERVICE_IDENTITY");
            serviceState=service[0].Properties["Status"].Value.ToString();
        }
        var versions=(System.Collections.IDictionary)rs.SessionStateProxy.PSVariable.GetValue("PSVersionTable");
        Console.WriteLine(JsonSerializer.Serialize(new{state="READY",role="runner",pid=Environment.ProcessId,sha256=RunnerSha,
            nativeSha256=NativeSha,nativeMvid=native.ManifestModule.ModuleVersionId.ToString("D"),engineMvid=engine.ManifestModule.ModuleVersionId.ToString("D"),
            enginePath=engine.Location,engineVersion=versions["PSVersion"].ToString(),managed=Environment.Version.ToString(),serviceCommandSource=result,serviceState,jsonRoundTrip=true,
            publicOnly=true,runnerInvocations=0}));
        string release=Console.ReadLine();
        GC.KeepAlive(script);GC.KeepAlive(frame);GC.KeepAlive(budget);GC.KeepAlive(native);
        return release=="release"?0:2;
    }
}
