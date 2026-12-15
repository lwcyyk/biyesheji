#requires -Version 7.0
[CmdletBinding()]param()
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$src=@'
using System;
using System.IO.Pipes;
using System.Threading;
using System.Threading.Tasks;
public static class CC02FourPhasePublicPipeCheck {
  public sealed class Result {
    public string mode,caseName;
    public int declared,actual,readOps;
    public bool messageComplete,exactBytes,eof,accepted;
  }
  public static Result Observe(bool message,int capacity,int sent,bool split) {
    var r=new Result{mode=message?"MESSAGE":"BYTE",caseName=split?"SPLIT_WRITES":(sent>capacity?"OVERSIZE":"ONE_WRITE"),declared=capacity};
    var kind=message?PipeTransmissionMode.Message:PipeTransmissionMode.Byte;
    string name="cc02-public-pipe-contract-"+Guid.NewGuid().ToString("N");
    using var server=new NamedPipeServerStream(name,PipeDirection.In,1,kind,PipeOptions.Asynchronous,48,0);
    using var client=new NamedPipeClientStream(".",name,PipeDirection.Out,PipeOptions.Asynchronous);
    using var ttl=new CancellationTokenSource(5000);
    var input=new byte[sent];
    for(int i=0;i<input.Length;i++)input[i]=(byte)(i%251);
    var target=new byte[capacity];
    var firstRead=new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
    var reader=Task.Run(async()=>{
      await server.WaitForConnectionAsync(ttl.Token);
      if(message) {
        r.actual=await server.ReadAsync(target,ttl.Token);
        r.readOps=1;
        r.messageComplete=server.IsMessageComplete;
        firstRead.TrySetResult(true);
        r.exactBytes=r.actual==capacity&&target.AsSpan().SequenceEqual(input.AsSpan(0,capacity));
        if(r.actual==capacity&&r.messageComplete) r.eof=await server.ReadAsync(new byte[1],ttl.Token)==0;
        r.accepted=r.actual==capacity&&r.messageComplete&&r.eof&&r.exactBytes;
      } else {
        for(int i=0;i<4&&r.actual<capacity;i++){
          int k=await server.ReadAsync(target.AsMemory(r.actual,capacity-r.actual),ttl.Token);
          r.readOps++;r.actual+=k;firstRead.TrySetResult(true);
          if(k==0){r.eof=true;break;}
        }
        r.exactBytes=r.actual==capacity&&target.AsSpan().SequenceEqual(input.AsSpan(0,capacity));
        if(r.actual==capacity) r.eof=await server.ReadAsync(new byte[1],ttl.Token)==0;
        r.accepted=r.actual==capacity&&r.eof&&r.exactBytes;
      }
    });
    client.Connect(1000);
    if(split){
      // Keep the second public fragment within the existing 48-byte quota.
      if(sent>48)throw new ArgumentOutOfRangeException(nameof(sent));
      client.WriteAsync(input.AsMemory(0,1),ttl.Token).AsTask().GetAwaiter().GetResult();
      firstRead.Task.WaitAsync(ttl.Token).GetAwaiter().GetResult();
      client.WriteAsync(input.AsMemory(1),ttl.Token).AsTask().GetAwaiter().GetResult();
    }else{
      client.WriteAsync(input.AsMemory(),ttl.Token).AsTask().GetAwaiter().GetResult();
    }
    client.Dispose();
    reader.GetAwaiter().GetResult();
    return r;
  }
}
'@
Add-Type -TypeDefinition $src
$rows=@(
 [CC02FourPhasePublicPipeCheck]::Observe($false,99168,99168,$false)
 [CC02FourPhasePublicPipeCheck]::Observe($true,99168,99168,$false)
 [CC02FourPhasePublicPipeCheck]::Observe($false,32,32,$true)
 [CC02FourPhasePublicPipeCheck]::Observe($true,32,32,$true)
 [CC02FourPhasePublicPipeCheck]::Observe($true,96,97,$false)
)
if(-not $rows[0].accepted -or -not $rows[1].accepted -or $rows[1].readOps -ne 1 -or
   -not $rows[2].accepted -or $rows[2].readOps -lt 2 -or $rows[3].accepted -or $rows[4].accepted){
    throw 'PIPE_TRANSPORT_OBSERVATION'
}
[ordered]@{rows=$rows;cc02TargetStarts=0;credentialReads=0;logonCalls=0;publicOnly=$true}|ConvertTo-Json -Depth 5
