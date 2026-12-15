#requires -Version 7.0
[CmdletBinding()]
param()
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$p=Join-Path $PSScriptRoot 'CC02_SYNTHETIC_SLOT_RUNNER_V7.ps1'
if((Get-FileHash -LiteralPath $p).Hash.ToLowerInvariant() -cne 'a4627e3414fd865398450a452dfc31e0c05fb5b44f265f207c102928421288be'){throw 'RUNNER_PIN'}
$t=$null;$e=$null
$a=[Management.Automation.Language.Parser]::ParseFile($p,[ref]$t,[ref]$e)
if($e.Count){throw 'RUNNER_AST'}
$n=$a.Find({param($x) $x -is [Management.Automation.Language.StringConstantExpressionAst] -and $x.Value.StartsWith('using System;')},$true)
if($null -eq $n){throw 'RUNNER_NATIVE'}
$fixture=@'
public static class CC02PublicPipeRegression {
    static void Need(bool ok,string msg) { if(!ok) throw new InvalidOperationException(msg); }
    static int I(byte[] f,int offset)=>BinaryPrimitives.ReadInt32LittleEndian(f.AsSpan(offset,4));
    static void W(byte[] f,int offset,int value)=>BinaryPrimitives.WriteInt32LittleEndian(f.AsSpan(offset,4),value);
    static void ExpectBudget(Action action) {
        try {action();}
        catch(InvalidOperationException e) when(e.Message=="OUTER_WORK_BUDGET"){return;}
        throw new InvalidOperationException("WORK_WRITE_GUARD_NOT_ENFORCED");
    }
    public static void CheckBudget() {
        var b=new CC02SyntheticRunner.Budget(43764,true);
        b.StartWork(Stopwatch.GetTimestamp());
        ExpectBudget(()=>b.Charge(1,0,1,false));
        for(int i=0;i<5;i++) b.ChargeControlFrame(false);
        b.Charge(1,12,0,false);
        ExpectBudget(()=>b.ChargeControlFrame(false));
        ExpectBudget(()=>b.Charge(1,0,1,false));
        Need(b.Writes==240 && b.Reads==12,"EXACT_WORK_CONTROL_CAP");
        b.ChargeControlFrame(true);
        b.ChargeControlFrame(true);
        b.Charge(1,0,16384,true);
        Need(b.TailWrites==16480,"TAIL_REPORT_CAP");
        var oldMode=new CC02SyntheticRunner.Budget(43764,false);
        oldMode.StartWork(Stopwatch.GetTimestamp());
        oldMode.Charge(1,0,32,false);
        oldMode.ChargeControlFrame(false);
        Need(oldMode.Writes==80,"RUN_MODE_COUNTER");
    }
    public static void CheckWire(bool happy) {
        var id="cc02-public-regression-"+Guid.NewGuid().ToString("N");
        using var ctl=new NamedPipeServerStream(id+"-ctl",PipeDirection.InOut,1,PipeTransmissionMode.Byte,PipeOptions.Asynchronous);
        using var raw=new NamedPipeServerStream(id+"-raw",PipeDirection.In,1,PipeTransmissionMode.Byte,PipeOptions.Asynchronous);
        using var c=new NamedPipeClientStream(".",id+"-ctl",PipeDirection.InOut,PipeOptions.Asynchronous);
        using var r=new NamedPipeClientStream(".",id+"-raw",PipeDirection.Out,PipeOptions.Asynchronous);
        using var limit=new System.Threading.CancellationTokenSource(5000);
        var publicBody=Encoding.ASCII.GetBytes("PUBLIC_FIXTURE_ONLY");
        var kinds=happy?new[]{1,10,11,13,14,40}:new[]{1,10,12,15,40};
        var peer=Task.Run(async ()=>{
            await ctl.WaitForConnectionAsync(limit.Token);
            await raw.WaitForConnectionAsync(limit.Token);
            for(int i=0;i<kinds.Length;i++){
                var f=new byte[48];
                await ctl.ReadExactlyAsync(f.AsMemory(),limit.Token);
                int kind=I(f,4);
                Need(I(f,0)==0x43325234&&kind==kinds[i]&&I(f,8)==i+1,"PUBLIC_FRAME_ORDER");
                if(kind is 1 or 10 or 13 or 40){
                    W(f,4,-kind);W(f,12,1);
                    await ctl.WriteAsync(f.AsMemory(),limit.Token);
                }
            }
            var body=new byte[publicBody.Length];
            await raw.ReadExactlyAsync(body.AsMemory(),limit.Token);
            Need(body.AsSpan().SequenceEqual(publicBody),"PUBLIC_FINAL_REPORT");
        });
        c.Connect(1200);r.Connect(1200);
        var b=new CC02SyntheticRunner.Budget(43764,true);
        b.StartWork(Stopwatch.GetTimestamp());
        var ev=new CC02SyntheticRunner.Native.Evidence(b,c,r,Environment.ProcessId);
        Need(ev.Note(b,1,1,0,0,0,0,true),"PUBLIC_HELLO_ACK");
        ev.CredentialStage(b,10);
        if(happy){
            ev.CredentialStage(b,11);
            Need(ev.Note(b,13,ack:true),"PUBLIC_COMMIT_FRAME_ACK");
            ev.Note(b,14,1);
        } else {
            ev.CredentialStage(b,12);
            ev.Fault(b,2,new InvalidOperationException("PUBLIC_FIXTURE_FAILURE"));
        }
        ev.Finish(b,publicBody,publicBody.Length);
        peer.GetAwaiter().GetResult();
        Need(b.Writes==(happy?240:144),"PUBLIC_WORK_BYTES");
        Need(b.TailWrites==(happy?48:96)+publicBody.Length,"PUBLIC_TAIL_BYTES");
    }
}
'@
Add-Type -TypeDefinition ($n.Value+[char]10+$fixture)
[CC02PublicPipeRegression]::CheckBudget()
[CC02PublicPipeRegression]::CheckWire($true)
[CC02PublicPipeRegression]::CheckWire($false)
[ordered]@{runnerCompile='PASS';workWriteGuard='PASS';wireSuccess='PASS';wireFailure='PASS';transport='SAME_PROCESS_PUBLIC_NAMED_PIPES';credentialReads=0;logonCalls=0;cc02TargetStarts=0}|ConvertTo-Json -Compress
