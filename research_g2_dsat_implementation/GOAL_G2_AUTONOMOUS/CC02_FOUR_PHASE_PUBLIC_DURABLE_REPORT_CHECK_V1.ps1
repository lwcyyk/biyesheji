#requires -Version 7.0
[CmdletBinding()]param()
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if(-not $IsWindows -or $PWD.Path -cne 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS' -or $PSScriptRoot -cne $PWD.Path){
    throw 'PUBLIC_FIXTURE_SCOPE'
}
$code=@'
using System;
using System.Buffers.Binary;
using System.IO;
using System.Security.Cryptography;
public static class CC02PublicReportCheck {
    public sealed class Result {
        public int headerBytes,bodyBytes,bodyBufferBytes,reportBytes,writeCalls,flushCalls,seekCalls,readCalls,closeCalls,workReadRequest;
        public bool createNewRejectedOccupied,exactReadback,sameHandle,ownedTemporaryGone;
    }
    public static Result Check(string directory) {
        const int Header=816,Body=99168;
        int length=Header+Body;
        string path=Path.Combine(directory,"CC02_PUBLIC_REPORT_"+Guid.NewGuid().ToString("N")+".tmp");
        var r=new Result { headerBytes=Header,bodyBytes=Body,bodyBufferBytes=length+1,reportBytes=length };
        var envelope=new byte[length+1];
        BinaryPrimitives.WriteInt32LittleEndian(envelope.AsSpan(),0x43325234);
        BinaryPrimitives.WriteInt32LittleEndian(envelope.AsSpan(4),1);
        BinaryPrimitives.WriteInt32LittleEndian(envelope.AsSpan(16),Body);
        for(int i=0;i<Body;i++)envelope[Header+i]=(byte)(i%251);
        byte[] expected=SHA256.HashData(envelope.AsSpan(0,length));
        var file=new FileStream(path,FileMode.CreateNew,FileAccess.ReadWrite,FileShare.None,1,
            FileOptions.WriteThrough|FileOptions.DeleteOnClose);
        try {
            var handle=file.SafeFileHandle;
            file.Write(envelope,0,length);r.writeCalls++;
            file.Flush(true);r.flushCalls++;
            if(file.Seek(0,SeekOrigin.Begin)!=0)throw new IOException("PUBLIC_SEEK");
            r.seekCalls++;
            r.workReadRequest=envelope.Length;
            int read=file.Read(envelope,0,envelope.Length);r.readCalls++;
            r.sameHandle=Object.ReferenceEquals(handle,file.SafeFileHandle)&&!handle.IsClosed;
            r.exactReadback=read==length&&CryptographicOperations.FixedTimeEquals(expected,SHA256.HashData(envelope.AsSpan(0,length)));
            if(!r.sameHandle||!r.exactReadback)throw new IOException("PUBLIC_SAME_HANDLE_OR_BYTES");
            // Separate negative control, not charged to the positive report path.
            try {using var forbidden=new FileStream(path,FileMode.CreateNew,FileAccess.Write,FileShare.None);}
            catch(IOException){r.createNewRejectedOccupied=true;}
            if(!r.createNewRejectedOccupied)throw new IOException("PUBLIC_OCCUPIED_PATH");
        } finally {file.Dispose();r.closeCalls++;}
        r.ownedTemporaryGone=!File.Exists(path);
        if(!r.ownedTemporaryGone)throw new IOException("PUBLIC_TEMPORARY_NOT_CLOSED");
        return r;
    }
}
'@
Add-Type -TypeDefinition $code -ErrorAction Stop
$out=[CC02PublicReportCheck]::Check($PWD.Path)
[ordered]@{publicOnly=$true;report=$out;workerStarts=0;credentialReads=0;logonCalls=0;protectedWrites=0}|ConvertTo-Json -Depth 4
