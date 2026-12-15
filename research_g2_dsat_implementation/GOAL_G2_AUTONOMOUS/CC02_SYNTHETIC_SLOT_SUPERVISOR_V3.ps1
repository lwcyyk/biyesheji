#requires -Version 7.0
<#
CC02_SYNTHETIC_SLOT_EVIDENCE_R3_SOURCE_SCOPE=APPROVE
Scope SHA-256 003e2defdce7a8400c7164b78a93d9758c619da8be736c8224cef9f97b6f9a0f
V3 fixes the primary-token access for membership checks. V2 releases independently observed previous roles before accepting the next.
The receipt is emitted directly to the inherited stdout. An independently
approved launcher must bind both live
hosts, pin both sources, and own all transport and receipt custody. This script
attaches once to that exact worker. It does not launch, terminate or reopen it.
The supervisor's stdout is a binary receipt followed by unmodified Runner bytes.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('Admission','Run')][string]$Mode,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{32}\z')][string]$EvidenceId,
    [Parameter(Mandatory)][ValidateRange(1,2147483647)][int]$WorkerPid,
    [Parameter(Mandatory)][ValidateRange(1,[long]::MaxValue)][long]$WorkerCreated,
    [Parameter(Mandatory)][ValidateLength(1,511)][string]$WorkerImage
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if (-not $IsWindows -or -not [Environment]::Is64BitProcess -or
    ('CC02SlotSupervisor.Host' -as [type])) { exit 2 }

$nativeSource=@'
using System;
using System.Buffers.Binary;
using System.Diagnostics;
using System.IO;
using System.IO.Pipes;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Principal;
using System.Threading;
using Microsoft.Win32.SafeHandles;

namespace CC02SlotSupervisor {
    public static class Host {
        const int Magic=0x43325234, Width=48, Frames=10, Head=112, Terminal=56;
        const int ReceiptSize=Head+Frames*Width+4*Terminal;
        // Header: magic, version, result, frame count, raw byte count,
        // stop location, EOF/return bits, tail calls, worker terminal row,
        // work calls/reads/writes, tail reads/writes, observed phase count.
        // Followed by ten fixed event slots, four terminal rows and raw bytes.
        const int Unknown=2, Pass=0;
        const uint QueryWait=0x101000, Pending=258;
        const string OrdinarySid="S-1-5-21-3999791725-3004789629-844009965-1001";

        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool CloseHandle(IntPtr handle);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern IntPtr GetStdHandle(int id);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool WriteFile(IntPtr handle,byte[] body,int count,out int sent,IntPtr overlapped);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern SafeFileHandle OpenProcess(uint access,bool inherit,int pid);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern uint GetProcessId(SafeFileHandle process);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern uint GetProcessId(IntPtr process);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool GetProcessTimes(SafeFileHandle process,out long created,out long exited,out long kernel,out long user);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool GetProcessTimes(IntPtr process,out long created,out long exited,out long kernel,out long user);
        [DllImport("kernel32.dll",SetLastError=true,CharSet=CharSet.Unicode,ExactSpelling=true)]
        static extern bool QueryFullProcessImageNameW(SafeFileHandle process,uint flags,[Out] char[] image,ref uint length);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern uint WaitForSingleObject(SafeFileHandle process,uint ms);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool GetExitCodeProcess(SafeFileHandle process,out uint exitCode);
        [DllImport("kernel32.dll",SetLastError=true)]
        static extern bool GetNamedPipeClientProcessId(SafePipeHandle pipe,out uint pid);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern bool OpenProcessToken(SafeFileHandle process,uint access,out SafeFileHandle token);
        // Membership checks on a primary token require TOKEN_DUPLICATE as well as TOKEN_QUERY.
        const uint QueryForRole = 0x0008 | 0x0002;
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern bool GetTokenInformation(IntPtr token,int kind,out int value,int cap,out int used);
        [StructLayout(LayoutKind.Sequential,Size=56)]
        struct ObjectBasic { public uint Attributes, GrantedAccess, HandleCount, PointerCount; }
        [DllImport("ntdll.dll")]
        static extern int NtQueryObject(IntPtr handle,int kind,out ObjectBasic info,int cap,out int used);

        static void Need(bool ok) { if(!ok) throw new InvalidOperationException(); }
        static int I(ReadOnlySpan<byte> b,int at) => BinaryPrimitives.ReadInt32LittleEndian(b.Slice(at));
        static long L(ReadOnlySpan<byte> b,int at) => BinaryPrimitives.ReadInt64LittleEndian(b.Slice(at));
        static void I(Span<byte> b,int at,int value) => BinaryPrimitives.WriteInt32LittleEndian(b.Slice(at),value);
        static void L(Span<byte> b,int at,long value) => BinaryPrimitives.WriteInt64LittleEndian(b.Slice(at),value);

        // Explicit source operations. Separate phase reserves keep charges for
        // failed reads, EOF, final receipt output and disposal visible.
        sealed class Meter {
            readonly bool admission;
            public Meter(bool admission) { this.admission=admission; }
            public int Work, Tail, Read, TailRead, Written, TailWritten;
            public bool Closing;
            public void Charge(int calls=1,int read=0,int write=0) {
                if(Closing) {
                    Need(Tail+calls<=20 && TailRead+read<=100000 && TailWritten+write<=100032);
                    Tail+=calls;TailRead+=read;TailWritten+=write;
                } else {
                    Need(Work+calls<=(admission?82:60) && Read+read<=4096 && Written+write<=1024);
                    Work+=calls;Read+=read;Written+=write;
                }
            }
        }

        static void TokenFacts(Meter m,WindowsIdentity identity,int expectElevated) {
            m.Charge(read:512);
            Need(identity.User.Value==OrdinarySid &&
                new WindowsPrincipal(identity).IsInRole(WindowsBuiltInRole.Administrator)==(expectElevated==1));
            m.Charge(read:4);
            Need(GetTokenInformation(identity.Token,8,out int type,4,out int used) && used==4 && type==1);
            m.Charge(read:4);
            Need(GetTokenInformation(identity.Token,20,out int elevated,4,out used) && used==4 && elevated==expectElevated);
        }

        static NamedPipeServerStream Pipe(Meter m,string name,PipeDirection direction,PipeSecurity acl) {
            m.Charge();
            return NamedPipeServerStreamAcl.Create(name,direction,1,PipeTransmissionMode.Byte,
                PipeOptions.Asynchronous,48,direction==PipeDirection.InOut?48:0,acl);
        }

        static int Millis(long end) {
            long ticks=end-Stopwatch.GetTimestamp();
            if(ticks<=0) throw new TimeoutException();
            return (int)Math.Min(150000, Math.Max(1,ticks*1000/Stopwatch.Frequency));
        }
        static int ReadOnce(Meter m,Stream pipe,byte[] b,int index,int length,long end) {
            m.Charge(read:length);
            using var timeout=new CancellationTokenSource(Millis(end));
            return pipe.ReadAsync(b,index,length,timeout.Token).GetAwaiter().GetResult();
        }
        static void Reply(Meter m,NamedPipeServerStream control,byte[] frame,int kind,int seq,bool allow,long end) {
            Array.Clear(frame,0,Width);
            I(frame,0,Magic);I(frame,4,-kind);I(frame,8,seq);I(frame,12,allow?1:0);
            m.Charge(write:Width);
            using var timeout=new CancellationTokenSource(Millis(end));
            control.WriteAsync(frame,0,Width,timeout.Token).GetAwaiter().GetResult();
        }

        static void CloseProcess(Meter m,SafeFileHandle process) {
            if(process==null || process.IsInvalid || process.IsClosed) return;
            m.Charge();
            var value=process.DangerousGetHandle();
            process.SetHandleAsInvalid();
            Need(CloseHandle(value));
        }

        static void Release(Meter m,IDisposable item,ref int result) {
            if(item==null) return;
            try {
                if(item is SafeFileHandle process) CloseProcess(m,process);
                else { m.Charge(); item.Dispose(); }
            } catch { result=Unknown; }
        }

        static SafeFileHandle AcceptHandle(Meter m,ReadOnlySpan<byte> frame,SafeFileHandle worker) {
            long value=L(frame,16), pid=L(frame,24), created=L(frame,32);
            Need(value>0 && pid>0 && pid<=int.MaxValue && created>0 && L(frame,40)==0);
            // Only the live authenticated worker may send a DuplicateHandle
            // result. Verify the exact received capability before taking it.
            var ptr=new IntPtr(value);
            m.Charge(read:56);Need(NtQueryObject(ptr,0,out var info,56,out int used)==0 &&
                used==56 && info.GrantedAccess==QueryWait);
            m.Charge(read:4);Need(GetProcessId(ptr)==pid && pid!=Environment.ProcessId);
            m.Charge(read:4);Need(GetProcessId(worker)!=pid);
            m.Charge(read:32);Need(GetProcessTimes(ptr,out long actual,out long exited,out _,out _) &&
                actual==created && exited==0);
            return new SafeFileHandle(ptr,true);
        }

        static bool ObserveEnd(Meter m,SafeFileHandle handle,ReadOnlySpan<byte> offer,Span<byte> row) {
            if(handle==null) return false;
            m.Charge();
            uint state=WaitForSingleObject(handle,0);
            if(state==Pending) return false;
            Need(state==0);
            m.Charge(read:32);
            Need(GetProcessTimes(handle,out long creation,out long end,out _,out _) &&
                creation==L(offer,32) && end>=creation);
            m.Charge(read:4);Need(GetExitCodeProcess(handle,out uint exit));
            StoreTerminal(row,creation,end,unchecked((int)exit));
            return true;
        }
        static void StoreTerminal(Span<byte> row,long created,long exited,int exit) {
            // Invariant decimal FILETIME fields, padded with NUL, preserve all digits.
            Need(System.Buffers.Text.Utf8Formatter.TryFormat(created,row.Slice(8,20),out _) &&
                System.Buffers.Text.Utf8Formatter.TryFormat(exited,row.Slice(28,20),out _));
            I(row,0,1);I(row,4,exit);
        }

        public static int Run(bool admission,string id,int workerPid,long workerCreated,string workerImage) {
            var m=new Meter(admission);
            var receipt=new byte[ReceiptSize];
            var frame=new byte[Width];
            // Until process termination has been proved, this is the only
            // raw-lane user-space buffer.
            var eof=new byte[1];
            SafeFileHandle worker=null;
            var phases=new SafeFileHandle[4];
            var offers=new int[4];
            NamedPipeServerStream control=null,raw=null;
            int result=Unknown, count=0, stage=0, offered=0, closed=0, seq=0;
            int payloadLength=0,declaredLength=0;
            bool controlEof=false,rawEof=false,allowed=false,loginReturned=false,loginSucceeded=false;
            byte[] payload=null;
            long end=Stopwatch.GetTimestamp()+150*Stopwatch.Frequency;
            long work=end-30*Stopwatch.Frequency;
            try {
                Need(!workerImage.Contains('\0') && workerPid!=Environment.ProcessId);
                m.Charge();var current=WindowsIdentity.GetCurrent();
                try { TokenFacts(m,current,0); }
                finally { m.Charge();current.Dispose(); }
                m.Charge();worker=OpenProcess(QueryWait,false,workerPid);
                Need(worker!=null && !worker.IsInvalid);
                m.Charge(read:32);Need(GetProcessTimes(worker,out long birth,out long gone,out _,out _) &&
                    birth==workerCreated && gone==0);
                var image=new char[512];uint chars=512;
                m.Charge(read:1024);
                Need(QueryFullProcessImageNameW(worker,0,image,ref chars) &&
                    image.AsSpan(0,(int)chars).Equals(workerImage.AsSpan(),StringComparison.OrdinalIgnoreCase));
                m.Charge();Need(OpenProcessToken(worker,QueryForRole,out var primary));
                try {
                    m.Charge();var who=new WindowsIdentity(primary.DangerousGetHandle());
                    try {TokenFacts(m,who,1);}
                    finally {m.Charge();who.Dispose();}
                } finally {m.Charge();primary.Dispose();}
                var acl=new PipeSecurity();
                acl.SetAccessRuleProtection(true,false);
                acl.AddAccessRule(new PipeAccessRule(new SecurityIdentifier(OrdinarySid),
                    PipeAccessRights.ReadWrite | PipeAccessRights.Synchronize,AccessControlType.Allow));
                control=Pipe(m,"cc02-slot-"+id+"-ctl",PipeDirection.InOut,acl);
                raw=Pipe(m,"cc02-slot-"+id+"-raw",PipeDirection.In,acl);
                using(var timer=new CancellationTokenSource(Millis(work))) {
                    m.Charge();control.WaitForConnectionAsync(timer.Token).GetAwaiter().GetResult();
                    m.Charge();raw.WaitForConnectionAsync(timer.Token).GetAwaiter().GetResult();
                }
                m.Charge(read:4);Need(GetNamedPipeClientProcessId(control.SafePipeHandle,out uint a) && a==workerPid);
                m.Charge(read:4);Need(GetNamedPipeClientProcessId(raw.SafePipeHandle,out uint b) && b==a);
                stage=1;
                while(true) {
                    // One call per frame. A short or malformed frame is an
                    // unresolved prefix. No reconstruction and no replay.
                    int n=ReadOnce(m,control,frame,0,Width,work);
                    if(n==0) {
                        controlEof=true;
                        m.Closing=true;
                        // No final grant preceded this EOF, so no raw payload
                        // was authorized. A single sentinel observes its EOF.
                        rawEof=ReadOnce(m,raw,eof,0,1,end)==0;
                        break;
                    }
                    Need(n==Width && I(frame,0)==Magic && I(frame,8)==++seq && count<Frames);
                    int kind=I(frame,4),code=I(frame,12);
                    int at=Head+count*Width;
                    frame.AsSpan().CopyTo(receipt.AsSpan(at,Width));
                    count++;
                    int s=stage;
                    stage=10+kind;
                    if(kind==1) {
                        Need(seq==1 && code==(admission?1:0));
                        Reply(m,control,frame,kind,seq,true,work);
                    } else if(admission && (kind==10 || kind==11 || kind==12 || kind==13 || kind==14 || kind==15)) {
                        if(kind==10) {Need(s==11);Reply(m,control,frame,kind,seq,true,work);}
                        if(kind==11 || kind==12) Need(s==20);
                        if(kind==13) {Need(s==21);Reply(m,control,frame,kind,seq,true,work);}
                        if(kind==14) {
                            Need(s==23 && (code==0 || code==1) && L(frame,16)>=int.MinValue &&
                                L(frame,16)<=int.MaxValue && (code==0 || L(frame,16)==0));
                            loginReturned=true;
                            loginSucceeded=code==1;
                        }
                        if(kind==15) Need(s>=11 && s<=24 && code>=1 && code<=6);
                    } else if(!admission && kind==30) {
                        // Omit the numeric handle value from the external receipt.
                        L(receipt,at+16,0);
                        Need(code==offered+1 && code<=4 && (s==11 || s==40));
                        if(offered>0) {
                            int old=offered-1;
                            Need(ObserveEnd(m,phases[old],receipt.AsSpan(offers[old],Width),
                                receipt.AsSpan(Head+Frames*Width+old*Terminal,Terminal)));
                            CloseProcess(m,phases[old]);
                            phases[old]=null;
                            closed++;
                        }
                        phases[offered]=AcceptHandle(m,frame,worker);
                        offers[offered]=at;
                        offered++;
                        Reply(m,control,frame,kind,seq,true,work);
                    } else if(kind==40) {
                        Need(seq>1);
                        m.Closing=true;
                        long length=L(frame,16), starts=L(frame,24);
                        Need(length>0 && length<=(admission?16384:99168) && starts>=0 && starts<=4);
                        bool terminal=starts==offered;
                        if(terminal && offered>0 && closed<offered) {
                            int last=offered-1;
                            terminal=ObserveEnd(m,phases[last],receipt.AsSpan(offers[last],Width),
                                receipt.AsSpan(Head+Frames*Width+last*Terminal,Terminal));
                            if(terminal)closed++;
                        }
                        allowed=terminal && (!admission || starts==0);
                        declaredLength=allowed?(int)length:0;
                        Reply(m,control,frame,kind,seq,allowed,end);
                        // Runner sends only after permission. Read before any
                        // blocking worker wait, so its output can drain and its
                        // stream disposals can deliver both outer EOFs.
                        if(allowed) {
                            payload=new byte[declaredLength];
                            for(int tries=0;tries<4 && payloadLength<declaredLength;tries++) {
                                int got=ReadOnce(m,raw,payload,payloadLength,declaredLength-payloadLength,end);
                                if(got==0) {rawEof=true;break;}
                                payloadLength+=got;
                            }
                            Need(payloadLength==declaredLength);
                        }
                        if(!rawEof) rawEof=ReadOnce(m,raw,eof,0,1,end)==0;
                        controlEof=ReadOnce(m,control,eof,0,1,end)==0;
                        break;
                    } else throw new InvalidOperationException();
                }
                m.Closing=true;
                // On every exit, wait at most once on the original worker
                // object. A missing EOF cannot become PASS.
                if(controlEof && rawEof) {
                    m.Charge();
                    if(WaitForSingleObject(worker,(uint)Millis(end))==0) {
                        m.Charge(read:32);
                        Need(GetProcessTimes(worker,out long c,out long x,out _,out _) && c==workerCreated && x>=c);
                        m.Charge(read:4);Need(GetExitCodeProcess(worker,out uint exit));
                        StoreTerminal(receipt.AsSpan(32,Terminal),c,x,unchecked((int)exit));
                        if(allowed && payloadLength==declaredLength && exit==0 &&
                            (admission?loginSucceeded:offered==4 && closed==4)) result=Pass;
                    }
                }
            } catch (Exception) {
                result=Unknown;
            } finally {
                m.Closing=true;
                // Closing our references never terminates the known or
                // uncertain process. No reacquisition by PID or second attempt.
                foreach(var h in phases) Release(m,h,ref result);
                Release(m,raw,ref result);
                Release(m,control,ref result);
                Release(m,worker,ref result);
            }
            try {
                // One bounded independent report, even when Runner sent zero raw
                // bytes. Any missing/partial external receipt remains UNKNOWN.
                int writes=payloadLength>0?2:1;
                m.Charge(1+writes,write:ReceiptSize+payloadLength);
                I(receipt,0,Magic);I(receipt,4,1);I(receipt,8,result);
                I(receipt,12,count);I(receipt,16,payloadLength);I(receipt,20,stage);
                I(receipt,24,(controlEof?1:0)|(rawEof?2:0)|(loginReturned?4:0));
                I(receipt,28,m.Tail);
                I(receipt,88,m.Work);I(receipt,92,m.Read);I(receipt,96,m.Written);
                I(receipt,100,m.TailRead);I(receipt,104,m.TailWritten);I(receipt,108,offered);
                IntPtr output=GetStdHandle(-11);
                Need(output!=IntPtr.Zero && output!=new IntPtr(-1));
                Need(WriteFile(output,receipt,ReceiptSize,out int headerSent,IntPtr.Zero) && headerSent==ReceiptSize);
                if(payloadLength>0)
                    Need(WriteFile(output,payload,payloadLength,out int bodySent,IntPtr.Zero) && bodySent==payloadLength);
            } catch (Exception) { result=Unknown; }
            return result;
        }
    }
}
'@
Add-Type -TypeDefinition $nativeSource -ErrorAction Stop
$nativeSource=$null
exit [CC02SlotSupervisor.Host]::Run($Mode -ceq 'Admission',$EvidenceId,$WorkerPid,$WorkerCreated,$WorkerImage)
