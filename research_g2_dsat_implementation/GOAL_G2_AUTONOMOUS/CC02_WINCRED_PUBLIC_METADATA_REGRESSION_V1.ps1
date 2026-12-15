#requires -Version 7.0
[CmdletBinding()]param()
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$f=Join-Path $PSScriptRoot 'CC02_SYNTHETIC_SLOT_RUNNER_V8.ps1'
if((Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant() -cne 'fc84de6919a81dcf81bc16d549c8f422d4259101b19d1d5206b1868c1f95910f'){throw 'RUNNER_PIN'}
$t=$null;$e=$null
$a=[Management.Automation.Language.Parser]::ParseFile($f,[ref]$t,[ref]$e)
if($e.Count){throw 'RUNNER_AST'}
$n=$a.Find({param($x) $x -is [Management.Automation.Language.StringConstantExpressionAst] -and $x.Value.StartsWith('using System;')},$true)
if($null -eq $n){throw 'RUNNER_NATIVE'}
$public=@'
public static class CC02PublicWinCredMetadata {
    static void Scenario(uint persist,uint type,uint attrs,string target,string user,string expected) {
        var b=new CC02SyntheticRunner.Budget(43764,true);
        var flags=System.Reflection.BindingFlags.NonPublic;
        var native=typeof(CC02SyntheticRunner.Native);
        var shape=native.GetNestedType("CredentialW",flags);
        var call=native.GetMethod("ValidateCredentialMetadata",flags|System.Reflection.BindingFlags.Static);
        if(Marshal.SizeOf(shape)!=80) throw new InvalidOperationException("FIXTURE_CREDENTIALW_ABI");
        object x=Activator.CreateInstance(shape);
        IntPtr t=IntPtr.Zero, u=IntPtr.Zero;
        try {
            t=Marshal.StringToHGlobalUni(target);
            u=Marshal.StringToHGlobalUni(user);
            shape.GetField("Type").SetValue(x,type);
            shape.GetField("Persist").SetValue(x,persist);
            shape.GetField("Target").SetValue(x,t);
            shape.GetField("UserName").SetValue(x,u);
            shape.GetField("AttributeCount").SetValue(x,attrs);
            string reason=null;
            try {call.Invoke(null,new object[]{b,x});}
            catch(System.Reflection.TargetInvocationException e){reason=e.InnerException?.Message;}
            if(expected!=reason || b.CredentialObservedPersistence!=persist)
                throw new InvalidOperationException("FIXTURE_RESULT");
        } finally {
            if(t!=IntPtr.Zero)Marshal.ZeroFreeGlobalAllocUnicode(t);
            if(u!=IntPtr.Zero)Marshal.ZeroFreeGlobalAllocUnicode(u);
        }
    }
    public static void Verify() {
        const string target="G2/CC02/Descriptor/G2CC02SlotV1";
        string user=Environment.MachineName+@"\G2CC02SlotV1";
        Scenario(1,1,0,target,user,null);
        Scenario(2,1,0,target,user,null);
        Scenario(3,1,0,target,user,"CREDENTIAL_PERSISTENCE_UNSUPPORTED");
        Scenario(0,1,0,target,user,"CREDENTIAL_PERSISTENCE_UNSUPPORTED");
        Scenario(2,2,0,target,user,"CREDENTIAL_GENERIC_REQUIRED");
        Scenario(2,1,1,target,user,"CREDENTIAL_EXTRA_METADATA");
        Scenario(2,1,0,target+"-fixture-mismatch",user,"CREDENTIAL_TARGET_MISMATCH");
        Scenario(2,1,0,target,user+"-fixture-mismatch","CREDENTIAL_USER_MISMATCH");
    }
}
'@
Add-Type -TypeDefinition ($n.Value+[char]10+$public)
[CC02PublicWinCredMetadata]::Verify()
[ordered]@{metadataCases=8;sessionAccepted=$true;localMachineAccepted=$true;enterpriseRejected=$true;check='PASS';actualCredentialReads=0;logonCalls=0;cc02TargetStarts=0}|ConvertTo-Json -Compress
