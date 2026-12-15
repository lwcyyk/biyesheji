#requires -Version 7.0
# V5 pins Runner V8 and the same-worker session-or-local credential policy.
<#
CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_SOURCE=APPROVE
Source approval SHA-256 a8590f686767567fc6032f4cc3833d9a797be019a0eb8b831acab4ba82272b87
Only the coordinator owns dispatch. A standalone digest is a binding value.
V2 adds the access needed by primary-token membership checks and bounded
coordinator diagnostics before durable evidence creation.
#>
[CmdletBinding(DefaultParameterSetName='Coordinator')]
param(
    [Parameter(Mandatory,ParameterSetName='Coordinator')][switch]$Coordinator,
    [Parameter(Mandatory,ParameterSetName='Child')][ValidateSet('Worker','Supervisor')][string]$Child,
    [Parameter(Mandatory)][ValidatePattern('\A[0-9a-f]{32}\z')][string]$EvidenceId,
    [Parameter(Mandatory,ParameterSetName='Coordinator')][ValidatePattern('\A[0-9a-f]{64}\z')][string]$EntrySha256,
    [Parameter(Mandatory,ParameterSetName='Coordinator')][ValidatePattern('\A[0-9a-f]{64}\z')][string]$LaunchScopeSha256,
    [Parameter(Mandatory,ParameterSetName='Child')][ValidateRange(1,2147483647)][int]$OwnerPid,
    [Parameter(Mandatory,ParameterSetName='Child')][ValidatePattern('\A[1-9][0-9]{0,17}\z')][string]$OwnerCreated,
    [Parameter(ParameterSetName='Coordinator')][switch]$BindOnly
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$self=Join-Path $root 'CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V5.ps1'
$image='C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe'
$runner=Join-Path $root 'CC02_SYNTHETIC_SLOT_RUNNER_V8.ps1'
$credentialTarget='G2/CC02/Descriptor/G2CC02SlotV1'
$supervisor=Join-Path $root 'CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1'
$probe='C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V3.ps1'
$probeSha='0a9793fb51d2c548135be7313abf4ed20ccd75f2ff569378dbc452bd107c4968'
$sid='S-1-5-21-3999791725-3004789629-844009965-1001'
$invariant=[Globalization.CultureInfo]::InvariantCulture
if(-not $IsWindows -or -not [Environment]::Is64BitProcess -or
    -not [string]::Equals($PSCommandPath,$self,[StringComparison]::OrdinalIgnoreCase) -or
    ('CC02EntryV5.Native' -as [type])){exit 2}

$source=@'
using System;
using System.Buffers.Binary;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.IO.Pipes;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using Microsoft.Win32.SafeHandles;

namespace CC02EntryV5 {
    public sealed class Meter {
        readonly int wc,tc,wr,tr;
        readonly object gate=new object();
        public int Work,Tail,WorkRead,TailRead,WorkWrite,TailWrite;
        public Meter(int work,int tail,int workRead,int tailRead){wc=work;tc=tail;wr=workRead;tr=tailRead;}
        public void Take(int count=1,int read=0,int write=0,bool tail=false){
            lock(gate) {
                if(tail){
                    Native.Need(Tail+count<=tc && TailRead+read<=tr && TailWrite+write<=65536,"TAIL_BUDGET");
                    Tail+=count;TailRead+=read;TailWrite+=write;
                } else {
                    Native.Need(Work+count<=wc && WorkRead+read<=wr && WorkWrite+write<=16384,"WORK_BUDGET");
                    Work+=count;WorkRead+=read;WorkWrite+=write;
                }
            }
        }
    }
    public static class Native {
        const string Sid="S-1-5-21-3999791725-3004789629-844009965-1001";
        [DllImport("kernel32.dll",SetLastError=true)] static extern SafeProcessHandle OpenProcess(uint a,bool i,int pid);
        [DllImport("kernel32.dll",SetLastError=true)] static extern uint GetProcessId(SafeProcessHandle p);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetProcessTimes(SafeProcessHandle p,out long c,out long e,out long k,out long u);
        [DllImport("kernel32.dll",SetLastError=true)] static extern uint WaitForSingleObject(SafeProcessHandle p,uint ms);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetExitCodeProcess(SafeProcessHandle p,out uint code);
        [DllImport("kernel32.dll",ExactSpelling=true,CharSet=CharSet.Unicode,SetLastError=true)]
        static extern bool QueryFullProcessImageNameW(SafeProcessHandle p,uint flags,[Out]char[] b,ref uint len);
        [DllImport("kernel32.dll",ExactSpelling=true,CharSet=CharSet.Unicode,SetLastError=true)]
        static extern SafeFileHandle CreateFileW(string path,uint access,uint share,IntPtr s,uint disposition,uint flags,IntPtr template);
        [DllImport("kernel32.dll",ExactSpelling=true,CharSet=CharSet.Unicode,SetLastError=true)]
        static extern uint GetFinalPathNameByHandleW(SafeFileHandle p,[Out]StringBuilder b,uint len,uint flags);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetFileInformationByHandleEx(SafeFileHandle p,int kind,[Out]byte[] b,int len);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetNamedPipeClientProcessId(SafePipeHandle p,out uint pid);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetNamedPipeServerProcessId(SafePipeHandle p,out uint pid);
        [DllImport("kernel32.dll",ExactSpelling=true,CharSet=CharSet.Unicode,SetLastError=true)]
        static extern bool WaitNamedPipeW(string path,uint delay);
        [DllImport("advapi32.dll",SetLastError=true)] static extern bool OpenProcessToken(SafeProcessHandle p,uint a,out SafeAccessTokenHandle t);
        [DllImport("advapi32.dll",SetLastError=true)] static extern bool GetTokenInformation(SafeAccessTokenHandle t,int k,out int v,int s,out int n);
        [DllImport("advapi32.dll",SetLastError=true)]
        static extern bool GetKernelObjectSecurity(SafeFileHandle file,uint kind,[Out]byte[] sd,int cap,out int used);
        [StructLayout(LayoutKind.Sequential)] struct Luid {public uint Low;public int High;}
        [StructLayout(LayoutKind.Sequential)] struct Privileges {public uint Count,Control;public Luid Id;public uint Attributes;}
        [DllImport("advapi32.dll",ExactSpelling=true,CharSet=CharSet.Unicode,SetLastError=true)]
        static extern bool LookupPrivilegeValueW(string system,string name,out Luid id);
        [DllImport("advapi32.dll",SetLastError=true)] static extern bool PrivilegeCheck(SafeAccessTokenHandle t,ref Privileges p,out int enabled);
        [DllImport("kernel32.dll",SetLastError=true)] static extern IntPtr GetStdHandle(int k);
        [DllImport("kernel32.dll",SetLastError=true)] static extern uint GetFileType(IntPtr handle);
        [StructLayout(LayoutKind.Sequential)] struct IoStatus {public IntPtr Status,Information;}
        [DllImport("ntdll.dll")] static extern int NtQueryInformationFile(IntPtr h,out IoStatus s,out uint mode,uint len,int kind);

        public sealed class Identity {
            public uint Pid;public string Created,Image,UserSid;public int TokenType;
            public bool Elevated,Admin,ImpersonateEnabled;
        }
        public sealed class End {public bool Signaled;public string Created,Exited;public uint Exit;}
        public static void Need(bool ok,string issue){if(!ok)throw new InvalidOperationException(issue);}
        static string Dec(long n)=>n.ToString(CultureInfo.InvariantCulture);
        public static string Sha(byte[] b,int count)=>Convert.ToHexString(SHA256.HashData(b.AsSpan(0,count))).ToLowerInvariant();
        public static void Close(Meter m,IDisposable value,bool tail=true){if(value!=null){m.Take(tail:tail);value.Dispose();}}

        public static Identity Bind(Meter m,SafeProcessHandle p,string expected,bool elevated){
            Need(p!=null&&!p.IsInvalid&&!p.IsClosed,"PROCESS_HANDLE");
            m.Take(read:4);uint pid=GetProcessId(p);Need(pid!=0,"PID");
            m.Take(read:32);Need(GetProcessTimes(p,out long birth,out long end,out _,out _)&&birth>0&&end==0,"PROCESS_TIME");
            m.Take();Need(WaitForSingleObject(p,0)==258,"PROCESS_NOT_LIVE");
            var image=new char[512];uint used=512;m.Take(read:1024);
            Need(QueryFullProcessImageNameW(p,0,image,ref used)&&used>0&&
                 image.AsSpan(0,(int)used).Equals(expected.AsSpan(),StringComparison.OrdinalIgnoreCase),"IMAGE");
            // WindowsPrincipal.IsInRole duplicates primary tokens internally.
            const uint queryForRole = 0x0008 | 0x0002;
            m.Take();Need(OpenProcessToken(p,queryForRole,out var token),"TOKEN_OPEN");
            try {
                m.Take(read:512);var identity=new WindowsIdentity(token.DangerousGetHandle());
                try {
                    m.Take(read:4);Need(GetTokenInformation(token,8,out int type,4,out int n)&&n==4&&type==1,"TOKEN_TYPE");
                    m.Take(read:4);Need(GetTokenInformation(token,20,out int high,4,out n)&&n==4&&(high!=0)==elevated,"TOKEN_ELEVATION");
                    bool admin=new WindowsPrincipal(identity).IsInRole(WindowsBuiltInRole.Administrator);
                    Need(identity.User.Value==Sid && admin==elevated,"TOKEN_USER");
                    bool enabled=false;
                    if(elevated) {
                        m.Take(read:8);Need(LookupPrivilegeValueW(null,"SeImpersonatePrivilege",out var id),"PRIVILEGE_ID");
                        var pset=new Privileges{Count=1,Control=1,Id=id,Attributes=2};
                        m.Take(read:20);Need(PrivilegeCheck(token,ref pset,out int value)&&value!=0,"IMPERSONATE_DISABLED");
                        enabled=true;
                    }
                    return new Identity{Pid=pid,Created=Dec(birth),Image=expected,UserSid=Sid,TokenType=type,
                                        Elevated=elevated,Admin=admin,ImpersonateEnabled=enabled};
                } finally {Close(m,identity,false);}
            } finally {Close(m,token,false);}
        }
        public static Identity BindPid(Meter m,int pid,string image,bool elevated){
            m.Take();var p=OpenProcess(0x101000,false,pid);
            try{return Bind(m,p,image,elevated);}
            finally{Close(m,p,false);}
        }
        public static End Terminal(Meter m,SafeProcessHandle p,string birth,uint delay){
            m.Take(tail:true);uint status=WaitForSingleObject(p,delay);
            if(status==258)return new End();
            Need(status==0,"WAIT_UNCONFIRMED");
            m.Take(read:32,tail:true);Need(GetProcessTimes(p,out long c,out long e,out _,out _)&&c>0&&e>=c&&Dec(c)==birth,"TERMINAL_ID");
            m.Take(read:4,tail:true);Need(GetExitCodeProcess(p,out uint code),"EXIT_UNCONFIRMED");
            return new End{Signaled=true,Created=birth,Exited=Dec(e),Exit=code};
        }
        public static void Peer(Meter m,PipeStream pipe,int expected,bool server){
            m.Take(read:4);uint pid;
            bool ok=server?GetNamedPipeClientProcessId(pipe.SafePipeHandle,out pid):GetNamedPipeServerProcessId(pipe.SafePipeHandle,out pid);
            Need(ok&&pid==expected,"PIPE_PEER");
        }
        public static void SyncStandard(Meter m,int slot){
            m.Take();IntPtr h=GetStdHandle(slot);Need(h!=IntPtr.Zero&&h!=new IntPtr(-1),"STD_HANDLE");
            m.Take();Need(GetFileType(h)==3,"STANDARD_NOT_PIPE");
            m.Take(read:20);Need(NtQueryInformationFile(h,out _,out uint mode,4,16)==0&&(mode&0x30)!=0,"STD_NOT_SYNC");
        }
        public static async Task Ready(Meter m,string id){
            for(int i=0;i<40;i++) {
                m.Take();bool a=WaitNamedPipeW(@"\\.\pipe\cc02-slot-"+id+"-ctl",1);
                m.Take();bool b=WaitNamedPipeW(@"\\.\pipe\cc02-slot-"+id+"-raw",1);
                if(a&&b)return;
                m.Take();await Task.Delay(100).ConfigureAwait(false);
            }
            throw new TimeoutException("PIPES_NOT_READY");
        }
        public sealed class Message {public int Kind,Pid;public long Creation;public string Digest;}
        public static Message Receive(Meter m,PipeStream pipe,int millis){
            var b=new byte[48];m.Take(read:48);using var timer=new CancellationTokenSource(millis);
            int n=pipe.ReadAsync(b,0,48,timer.Token).GetAwaiter().GetResult();
            Need(n==48&&pipe.IsMessageComplete,"FRAME_INCOMPLETE");
            return new Message{Kind=BinaryPrimitives.ReadInt32LittleEndian(b),Pid=BinaryPrimitives.ReadInt32LittleEndian(b.AsSpan(4)),
                Creation=BinaryPrimitives.ReadInt64LittleEndian(b.AsSpan(8)),Digest=Convert.ToHexString(b.AsSpan(16)).ToLowerInvariant()};
        }
        public static void Send(Meter m,PipeStream pipe,int kind,int pid,long birth,byte[] digest){
            var b=new byte[48];
            BinaryPrimitives.WriteInt32LittleEndian(b,kind);
            BinaryPrimitives.WriteInt32LittleEndian(b.AsSpan(4),pid);
            BinaryPrimitives.WriteInt64LittleEndian(b.AsSpan(8),birth);
            if(digest!=null){Need(digest.Length==32,"FRAME_DIGEST");digest.CopyTo(b,16);}
            m.Take(write:48);using var timer=new CancellationTokenSource(2500);
            pipe.WriteAsync(b,0,48,timer.Token).GetAwaiter().GetResult();
        }
        static void PathAndKind(Meter m,SafeFileHandle file,string path,bool directory) {
            var name=new StringBuilder(512);m.Take(read:1024);
            uint len=GetFinalPathNameByHandleW(file,name,512,0);
            Need(len>0&&len<512&&String.Equals(name.ToString(),@"\\?\"+path,StringComparison.OrdinalIgnoreCase),"SOURCE_PATH");
            var tag=new byte[8];m.Take(read:8);
            Need(GetFileInformationByHandleEx(file,9,tag,8)&&
                (BitConverter.ToUInt32(tag)&0x410)==(directory?0x10:0),"SOURCE_KIND");
        }
        public static SafeFileHandle PinDirectory(Meter m,string path){
            m.Take();var handle=CreateFileW(path,0x80,3,IntPtr.Zero,3,0x02200000,IntPtr.Zero);
            try{Need(!handle.IsInvalid,"EVIDENCE_PARENT");PathAndKind(m,handle,path,true);return handle;}
            catch{Close(m,handle);throw;}
        }
        public static FileStream Pin(Meter m,string path,long length,string digest,bool protectedProbe){
            Need((length>0&&length<=131072) || length==301360,"SOURCE_BOUND");
            m.Take();var file=new FileStream(path,FileMode.Open,FileAccess.Read,FileShare.Read,1);
            try{
                PathAndKind(m,file.SafeFileHandle,path,false);
                m.Take();Need(file.Length==length,"SOURCE_LENGTH");
                if(protectedProbe){
                    var id=new byte[24];m.Take(read:24);
                    Need(GetFileInformationByHandleEx(file.SafeFileHandle,18,id,24) &&
                        Convert.ToHexString(id).Equals("b15eeaec8deaec5ee28d0500000053030000000000000000",
                            StringComparison.OrdinalIgnoreCase),"PROBE_FILE_ID");
                    var sd=new byte[4096];m.Take(read:4096);
                    Need(GetKernelObjectSecurity(file.SafeFileHandle,7,sd,sd.Length,out int used) && used>0 &&
                        used<=sd.Length && Sha(sd,used)=="1bb4931a8c75733b4ac5bf2c1de6a2c62710e494bbe250af7443aa05356ec571",
                        "PROBE_DACL");
                }
                var buffer=new byte[16384];using var sha=IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
                for(long left=length;left>0;){
                    int ask=(int)Math.Min(left,buffer.Length);m.Take(read:ask);
                    int n=file.Read(buffer,0,ask);Need(n==ask,"SOURCE_SHORT");
                    sha.AppendData(buffer,0,n);left-=n;
                }
                Need(Convert.ToHexString(sha.GetHashAndReset()).Equals(digest,StringComparison.OrdinalIgnoreCase),"SOURCE_DIGEST");
                return file;
            }catch{Close(m,file);throw;}
        }
        public static void Seal(Meter m,FileStream file,byte[] b,int n,bool tail){
            m.Take(write:n,tail:tail);file.Write(b,0,n);
            m.Take(tail:tail);file.Flush(true);
        }
        public static Task<Process> StartWorker(Meter m,ProcessStartInfo info) {
            m.Take();
            return Task.Run(()=>Process.Start(info));
        }

        public static Task<bool> LocalApproval(Meter m,string expected){
            return Task.Run(() => {
                if(Console.IsInputRedirected)return false;
                var b=new byte[96];m.Take(2);using var input=Console.OpenStandardInput();
                m.Take(read:96);int n=input.Read(b,0,96);
                if(n==96||n<2||b[n-1]!=10)return false;
                int length=n-(b[n-2]==13?2:1);
                return length==expected.Length&&Encoding.ASCII.GetString(b,0,length)==expected;
            });
        }
        public sealed class Lane {
            readonly int limit;int committed;
            public readonly byte[] Bytes;
            public bool Eof,Overflow,Fault;
            public int Length=>Math.Min(limit,Volatile.Read(ref committed));
            public Lane(int cap){limit=cap;Bytes=new byte[cap+1];}
            public async Task Collect(Meter m,Stream source,CancellationToken token){
                try{
                    for(int i=0;i<16;i++){
                        int start=committed,ask=Bytes.Length-start;m.Take(read:ask,tail:true);
                        int n=await source.ReadAsync(Bytes,start,ask,token).ConfigureAwait(false);
                        if(n==0){Eof=true;return;}
                        Volatile.Write(ref committed,start+n);
                        if(start+n>limit){Overflow=true;return;}
                    }
                    Fault=true;
                }catch{Fault=true;}
            }
        }
        public static bool Candidate(Lane lane,string digest,uint pid,string created,End worker,string probeDigest){
            if(!lane.Eof||lane.Overflow||lane.Fault||lane.Length<816)return false;
            var b=lane.Bytes;
            int Read(int pos)=>BinaryPrimitives.ReadInt32LittleEndian(b.AsSpan(pos,4));
            int n=Read(16);
            if(Read(0)!=0x43325234||Read(4)!=1||Read(8)!=0||Read(24)!=7||Read(32)!=1||Read(36)!=0||
               Read(108)!=0||Read(12)<1||Read(12)>10||n<=0||n>16384||lane.Length!=816+n)return false;
            string FileTime(int at)=>Encoding.ASCII.GetString(b,at,20).TrimEnd('\0');
            if(FileTime(40)!=worker.Created||FileTime(60)!=worker.Exited)return false;
            int returns=0;
            for(int frame=0;frame<Read(12);frame++){
                int at=112+48*frame;
                if(Read(at)!=0x43325234 || Read(at+8)!=frame+1)return false;
                if(Read(at+4)==14){
                    if(Read(at+12)!=1 || BinaryPrimitives.ReadInt64LittleEndian(b.AsSpan(at+16,8))!=0)return false;
                    returns++;
                }
            }
            if(returns!=1)return false;
            try {
                using var json=System.Text.Json.JsonDocument.Parse(b.AsMemory(816,n),
                    new System.Text.Json.JsonDocumentOptions{MaxDepth=12});
                var o=json.RootElement;
                return o.GetProperty("schema").GetString()=="cc02-slot-admission-candidates-1"&&
                    o.GetProperty("status").GetString()=="CANDIDATE_ONLY"&&o.GetProperty("approvalSha").GetString()==digest&&
                    o.GetProperty("probeSha").GetString()==probeDigest&&o.GetProperty("probeLength").GetInt32()==43764&&
                    o.GetProperty("ordinaryHostPid").GetUInt32()==pid&&o.GetProperty("ordinaryHostCreated").GetString()==created&&
                    o.GetProperty("credentialMode").GetString()=="WINCRED_GENERIC"&&
                    o.GetProperty("credentialTarget").GetString()=="G2/CC02/Descriptor/G2CC02SlotV1"&&
                    o.GetProperty("credentialState").GetString()=="READY"&&
                    o.GetProperty("credentialPersistencePolicy").GetString()=="SESSION_OR_LOCAL_MACHINE_SAME_WORKER"&&
                    (o.GetProperty("credentialObservedPersistence").GetInt64() is 1 or 2)&&
                    o.GetProperty("phaseLaunches").GetInt32()==0&&!o.GetProperty("actualLeafDescriptorVerified").GetBoolean();
            }catch{return false;}
        }
    }
}
'@
Add-Type -TypeDefinition $source
$source=$null

function Need([bool]$Ok,[string]$Why) {[CC02EntryV5.Native]::Need($Ok,$Why)}
function Dec([long]$Value) {return $Value.ToString($invariant)}
function As-Time([string]$Value) {return [long]::Parse($Value,[Globalization.NumberStyles]::None,$invariant)}
function Pipe-Name([string]$Who) {return "cc02-entry-$EvidenceId-$Who"}
function Receive($Pipe,[int]$Millis) {return [CC02EntryV5.Native]::Receive($meter,$Pipe,$Millis)}
function Send($Pipe,[int]$Kind,$Peer,[byte[]]$Digest=$null) {
    [CC02EntryV5.Native]::Send($meter,$Pipe,$Kind,$Peer.Pid,(As-Time $Peer.Created),$Digest)
}
function New-Server([string]$Who) {
    $acl=[IO.Pipes.PipeSecurity]::new()
    $acl.SetAccessRuleProtection($true,$false)
    $acl.AddAccessRule([IO.Pipes.PipeAccessRule]::new([Security.Principal.SecurityIdentifier]::new($sid),
        [IO.Pipes.PipeAccessRights]::FullControl,[Security.AccessControl.AccessControlType]::Allow))
    $meter.Take()
    return [IO.Pipes.NamedPipeServerStreamAcl]::Create((Pipe-Name $Who),[IO.Pipes.PipeDirection]::InOut,1,
        [IO.Pipes.PipeTransmissionMode]::Message,[IO.Pipes.PipeOptions]::Asynchronous,48,48,$acl)
}
function Connect-Child($Pipe,$Fact,[Threading.CancellationToken]$Token) {
    $meter.Take()
    [void]$Pipe.WaitForConnectionAsync($Token).GetAwaiter().GetResult()
    [CC02EntryV5.Native]::Peer($meter,$Pipe,$Fact.Pid,$true)
}
function Child-StartInfo([string]$Who,$Owner) {
    $info=[Diagnostics.ProcessStartInfo]::new($image)
    foreach($a in @('-NoLogo','-NoProfile')){$info.ArgumentList.Add($a)}
    if($Who -eq 'Supervisor'){
        $info.ArgumentList.Add('-NonInteractive')
        $info.RedirectStandardOutput=$true
        $info.RedirectStandardError=$true
        $info.StandardOutputEncoding=[Text.UTF8Encoding]::new($false)
        $info.StandardErrorEncoding=[Text.UTF8Encoding]::new($false)
    } else {
        $info.UseShellExecute=$true
        $info.Verb='runas'
    }
    foreach($a in @('-File',$self,'-Child',$Who,'-EvidenceId',$EvidenceId,
            '-OwnerPid',[string]$Owner.Pid,'-OwnerCreated',$Owner.Created)){$info.ArgumentList.Add($a)}
    $info.WorkingDirectory=$root
    return $info
}

if($PSCmdlet.ParameterSetName -eq 'Child'){
    $worker=$Child -ceq 'Worker'
    $meter=if($worker){[CC02EntryV5.Meter]::new(200,6,8192,0)}else{[CC02EntryV5.Meter]::new(60,6,8192,0)}
    $pipe=$null
    try {
        $selfFact=[CC02EntryV5.Native]::BindPid($meter,$PID,$image,$worker)
        $meter.Take()
        $pipe=[IO.Pipes.NamedPipeClientStream]::new('.',(Pipe-Name $Child),[IO.Pipes.PipeDirection]::InOut,
            [IO.Pipes.PipeOptions]::Asynchronous,[Security.Principal.TokenImpersonationLevel]::Identification)
        $meter.Take();$pipe.Connect(3000)
        $meter.Take();$pipe.ReadMode=[IO.Pipes.PipeTransmissionMode]::Message
        [CC02EntryV5.Native]::Peer($meter,$pipe,$OwnerPid,$false)
        $actual=[CC02EntryV5.Native]::BindPid($meter,$OwnerPid,$image,$false)
        Need ($actual.Created -ceq $OwnerCreated) 'OWNER_BIRTH'
        if(-not $worker){
            [CC02EntryV5.Native]::SyncStandard($meter,-11)
            [CC02EntryV5.Native]::SyncStandard($meter,-12)
        }
        Send $pipe 8 $selfFact
        $gate=Receive $pipe 120000
        if($gate.Kind -eq 9){exit 0}
        Need ($gate.Kind -eq 1 -and $gate.Pid -gt 0 -and $gate.Creation -gt 0) 'PAIR_FRAME'
        $peer=[CC02EntryV5.Native]::BindPid($meter,$gate.Pid,$image,(-not $worker))
        Need ($peer.Created -ceq (Dec $gate.Creation)) 'PAIR_BIRTH'
        if(-not $worker){
            $closingPipe=$pipe;$pipe=$null
            [CC02EntryV5.Native]::Close($meter,$closingPipe)
            $global:LASTEXITCODE=0
            & $supervisor -Mode Admission -EvidenceId $EvidenceId -WorkerPid $gate.Pid -WorkerCreated $gate.Creation -WorkerImage $image
            exit $LASTEXITCODE
        }
        [void][CC02EntryV5.Native]::Ready($meter,$EvidenceId).GetAwaiter().GetResult()
        Send $pipe 2 $peer
        $release=Receive $pipe 4000
        Need ($release.Kind -eq 3 -and $release.Pid -eq $gate.Pid -and $release.Creation -eq $gate.Creation -and
            $release.Digest -cne ('0'*64)) 'EXECUTION_GATE_CLOSED'
        $closingPipe=$pipe;$pipe=$null
        [CC02EntryV5.Native]::Close($meter,$closingPipe)
        $argsForRunner=@{DescribeAdmission=$true;AdmissionApprovalSha256=$release.Digest;ProbeSha256=$probeSha
            AdmissionCredentialTarget=$credentialTarget
            ProbeLength=43764;OrdinaryHostPid=$gate.Pid;OrdinaryHostCreated=$gate.Creation;OrdinaryHostImage=$image;EvidenceId=$EvidenceId}
        $global:LASTEXITCODE=0
        & $runner @argsForRunner
        exit $LASTEXITCODE
    } catch {exit 2}
    finally {if($null -ne $pipe){try{[CC02EntryV5.Native]::Close($meter,$pipe)}catch{exit 2}}}
}

function New-Receipt([string]$Suffix) {
    $path=Join-Path $root "CC02_DESCRIPTOR_ADMISSION_V2_$EvidenceId.$Suffix"
    $meter.Take()
    return [IO.FileStream]::new($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read,
        1,[IO.FileOptions]::WriteThrough)
}
function Encode-Record($Record) {
    $wire=[Text.UTF8Encoding]::new($false,$true).GetBytes((ConvertTo-Json -InputObject $Record -Depth 8 -Compress)+[char]10)
    Need ($wire.Length -le 8192) 'RECORD_LIMIT'
    return ,$wire
}
function Snapshot($Fact) {
    return [ordered]@{pid=$Fact.Pid;createdFiletime=$Fact.Created;image=$Fact.Image;sid=$Fact.UserSid
        type=$Fact.TokenType;elevated=$Fact.Elevated;admin=$Fact.Admin;impersonate=$Fact.ImpersonateEnabled}
}
function End-Snapshot($End) {
    if($null -eq $End){return $null}
    return [ordered]@{signaled=$End.Signaled;createdFiletime=$End.Created;exitFiletime=$End.Exited
        exitCode=if($End.Signaled){$End.Exit}else{$null}}
}
function Confirm-Ready($Pipe,$Fact) {
    $ready=Receive $Pipe 2500
    Need ($ready.Kind -eq 8 -and $ready.Pid -eq $Fact.Pid -and (Dec $ready.Creation) -ceq $Fact.Created) 'BOOTSTRAP_READY'
}

$meter=[CC02EntryV5.Meter]::new(160,64,1048576,420000)
$pins=[Collections.Generic.List[IDisposable]]::new()
$files=@{}
$owner=$workerFact=$supervisorFact=$workerProcess=$supervisorProcess=$workerPipe=$supervisorPipe=$workerHandle=$supervisorHandle=$null
$endW=$endS=$outTask=$errTask=$collectorCancel=$null
$stdout=[CC02EntryV5.Native+Lane]::new(17200)
$stderr=[CC02EntryV5.Native+Lane]::new(8192)
$bindingSha=$null
$state='UNKNOWN'
$stage='PREPARE'
$releaseAttempted=$false
$dispatchComplete=$false
$drained=$false
$cleanupOK=$true
try {
    Need ($BindOnly -or -not [Console]::IsInputRedirected) 'LOCAL_CONSOLE_REQUIRED'
    $stage='COORDINATOR_TOKEN'
    $owner=[CC02EntryV5.Native]::BindPid($meter,$PID,$image,$false)
    $stage='PIN_SOURCES'
    $pins.Add([CC02EntryV5.Native]::PinDirectory($meter,$root))
    foreach($pin in @(
        @($self,0,$EntrySha256),
        @($image,301360,'2a6769a3330dc1084d0154bfde7d164ab750ca7f700f313f9d417c1be78b2233'),
        @($runner,87195,'fc84de6919a81dcf81bc16d549c8f422d4259101b19d1d5206b1868c1f95910f'),
        @($supervisor,21847,'335f3ea203b591069a9c7c94a6fe0f78e25c81dd148477be6a04cbc7114926a6'),
        @($probe,43764,$probeSha))) {
        $n=[long]$pin[1]
        if($n -eq 0){$meter.Take();$n=[IO.FileInfo]::new($self).Length}
        $pins.Add([CC02EntryV5.Native]::Pin($meter,$pin[0],$n,$pin[2],($pin[0] -ceq $probe)))
    }
    foreach($name in @('binding.json','stdout.bin','stderr.bin','final.json')){$files.Add($name,(New-Receipt $name))}
    $workerPipe=New-Server 'Worker'
    $supervisorPipe=New-Server 'Supervisor'
    $stage='WORKER_START'
    $start=[CC02EntryV5.Native]::StartWorker($meter,(Child-StartInfo 'Worker' $owner))
    $meter.Take();Need ($start.Wait(30000)) 'UAC_EFFECT_UNKNOWN'
    $workerProcess=$start.GetAwaiter().GetResult()
    Need ($null -ne $workerProcess) 'WORKER_START_UNKNOWN'
    $meter.Take();$workerHandle=$workerProcess.SafeHandle
    $workerFact=[CC02EntryV5.Native]::Bind($meter,$workerHandle,$image,$true)
    $stage='SUPERVISOR_START'
    $meter.Take();$supervisorProcess=[Diagnostics.Process]::Start((Child-StartInfo 'Supervisor' $owner))
    Need ($null -ne $supervisorProcess) 'SUPERVISOR_START_UNKNOWN'
    $meter.Take();$supervisorHandle=$supervisorProcess.SafeHandle
    $collectorCancel=[Threading.CancellationTokenSource]::new()
    $meter.Take(4)
    $outTask=$stdout.Collect($meter,$supervisorProcess.StandardOutput.BaseStream,$collectorCancel.Token)
    $errTask=$stderr.Collect($meter,$supervisorProcess.StandardError.BaseStream,$collectorCancel.Token)
    $supervisorFact=[CC02EntryV5.Native]::Bind($meter,$supervisorHandle,$image,$false)
    $stage='BIND_BOTH'
    $startup=[Threading.CancellationTokenSource]::new(12000)
    try {
        Connect-Child $workerPipe $workerFact $startup.Token
        Connect-Child $supervisorPipe $supervisorFact $startup.Token
        Confirm-Ready $workerPipe $workerFact
        Confirm-Ready $supervisorPipe $supervisorFact
    } finally {$startup.Dispose()}

    $record=[ordered]@{schema='cc02-entry-binding-v1';evidenceId=$EvidenceId;bindOnly=$BindOnly.IsPresent
        launchScopeSha=$LaunchScopeSha256;entrySha=$EntrySha256;controller=Snapshot $owner
        worker=Snapshot $workerFact;supervisor=Snapshot $supervisorFact;probeSha=$probeSha
        stdoutCap=17200;stderrCap=8192;loginLimit=1
        credentialMode='WINCRED_GENERIC';credentialTarget=$credentialTarget
        credentialPersistencePolicy='SESSION_OR_LOCAL_MACHINE_SAME_WORKER'
        supervisorArgv=@('-Mode','Admission','-EvidenceId',$EvidenceId,'-WorkerPid',[string]$workerFact.Pid,
            '-WorkerCreated',$workerFact.Created,'-WorkerImage',$image)
        runnerArgv=@('-DescribeAdmission','-ProbeSha256',$probeSha,'-ProbeLength','43764',
            '-OrdinaryHostPid',[string]$supervisorFact.Pid,'-OrdinaryHostCreated',$supervisorFact.Created,
            '-OrdinaryHostImage',$image,'-EvidenceId',$EvidenceId,'-AdmissionApprovalSha256','<binding-sha256>',
            '-AdmissionCredentialTarget',$credentialTarget)}
    if($BindOnly){$record.loginLimit=0}
    $body=Encode-Record $record
    $bindingSha=[CC02EntryV5.Native]::Sha($body,$body.Length)
    [CC02EntryV5.Native]::Seal($meter,$files['binding.json'],$body,$body.Length,$false)
    $meter.Take();[Console]::WriteLine("CC02 BOUND $EvidenceId $bindingSha")
    if($BindOnly){
        Send $workerPipe 9 $supervisorFact
        Send $supervisorPipe 9 $workerFact
        $state='BOUND_ONLY'
        $stage='NO_LOGIN_GATE'
    } else {
        $stage='INDEPENDENT_DECISION_PENDING'
        $meter.Take();[Console]::WriteLine('After independent execution approval, enter APPROVE then a space and the binding SHA-256.')
        $consent=[CC02EntryV5.Native]::LocalApproval($meter,"APPROVE $bindingSha")
        $meter.Take();Need ($consent.Wait(90000) -and $consent.GetAwaiter().GetResult()) 'INDEPENDENT_DECISION_ABSENT'
        $w=[CC02EntryV5.Native]::Bind($meter,$workerHandle,$image,$true)
        $s=[CC02EntryV5.Native]::Bind($meter,$supervisorHandle,$image,$false)
        Need ($w.Created -ceq $workerFact.Created -and $s.Created -ceq $supervisorFact.Created) 'LIVE_PAIR_CHANGED'
        $stage='SUPERVISOR_DISPATCH'
        Send $supervisorPipe 1 $w
        Send $workerPipe 1 $s
        $ready=Receive $workerPipe 12000
        Need ($ready.Kind -eq 2 -and $ready.Pid -eq $s.Pid -and (Dec $ready.Creation) -ceq $s.Created) 'INNER_PIPES_NOT_READY'
        [CC02EntryV5.Native]::Peer($meter,$workerPipe,$w.Pid,$true)
        $current=[CC02EntryV5.Native]::Bind($meter,$supervisorHandle,$image,$false)
        Need ($current.Created -ceq $s.Created -and $current.Pid -eq $s.Pid) 'SUPERVISOR_CHANGED'
        $stage='APPROVED_RELEASE'
        $releaseAttempted=$true
        Send $workerPipe 3 $s ([Convert]::FromHexString($bindingSha))
        $dispatchComplete=$true
    }
} catch {
    $state='UNKNOWN'
    # A source or identity failure can precede every evidence file.
    # Report its stage and HRESULT on the coordinator's independent stderr.
    $fault=$_.Exception
    if ($null -ne $fault.InnerException) {$fault=$fault.InnerException}
    try {
        $meter.Take(1,0,0,$true)
        [Console]::Error.WriteLine(('CC02 ENTRY UNKNOWN {0} 0x{1:X8}' -f $stage,$fault.HResult))
    } catch {}
}
finally {
    foreach($pipe in @($workerPipe,$supervisorPipe)){
        try{[CC02EntryV5.Native]::Close($meter,$pipe)}catch{$state='UNKNOWN';$cleanupOK=$false}
    }
    if($null -ne $outTask -and $null -ne $errTask){
        try {
            $meter.Take(1,0,0,$true)
            $drained=[Threading.Tasks.Task]::WaitAll([Threading.Tasks.Task[]]@($outTask,$errTask),150000)
            if(-not $drained){$meter.Take(1,0,0,$true);$collectorCancel.Cancel();$state='UNKNOWN'}
        } catch {$state='UNKNOWN'}
    }
    try {
        $waitMillis=if($drained -and $stdout.Eof -and $stderr.Eof){2000}else{0}
        if($null -ne $workerFact){$endW=[CC02EntryV5.Native]::Terminal($meter,$workerHandle,$workerFact.Created,$waitMillis)}
        if($null -ne $supervisorFact){$endS=[CC02EntryV5.Native]::Terminal($meter,$supervisorHandle,$supervisorFact.Created,$waitMillis)}
    }catch{$state='UNKNOWN'}
    $bothEnded=$null -ne $endW -and $null -ne $endS -and $endW.Signaled -and $endS.Signaled
    if($state -eq 'BOUND_ONLY' -and
        (-not $bothEnded -or $endW.Exit -ne 0 -or $endS.Exit -ne 0 -or -not $drained -or
         -not $stdout.Eof -or -not $stderr.Eof -or $stdout.Length -ne 0 -or $stderr.Length -ne 0)){$state='UNKNOWN'}
    if($cleanupOK -and $dispatchComplete -and $bothEnded -and $endW.Exit -eq 0 -and $endS.Exit -eq 0 -and $drained -and
        $stderr.Eof -and -not $stderr.Overflow -and -not $stderr.Fault -and $stderr.Length -eq 0 -and
        [CC02EntryV5.Native]::Candidate($stdout,$bindingSha,$supervisorFact.Pid,$supervisorFact.Created,$endW,$probeSha)){
        $state='CANDIDATE_ONLY'
    }

    $stdoutLength=$stdout.Length
    $stderrLength=$stderr.Length
    foreach($entry in @(@('stdout.bin',$stdout.Bytes,$stdoutLength),@('stderr.bin',$stderr.Bytes,$stderrLength))){
        if($files.ContainsKey($entry[0])){
            try{[CC02EntryV5.Native]::Seal($meter,$files[$entry[0]],$entry[1],$entry[2],$true)}
            catch{$state='UNKNOWN'}
        }
    }
    if($null -ne $collectorCancel -and ($null -eq $outTask -or $outTask.IsCompleted) -and
        ($null -eq $errTask -or $errTask.IsCompleted)){
        try{$meter.Take(1,0,0,$true);$collectorCancel.Dispose()}catch{$state='UNKNOWN'}
    }
    $ownedAfter=@($workerProcess)+$pins.ToArray()
    if($drained -or ($null -eq $outTask -and $null -eq $errTask)){$ownedAfter+=@($supervisorProcess)}
    foreach($item in $ownedAfter){try{[CC02EntryV5.Native]::Close($meter,$item)}catch{$state='UNKNOWN'}}
    foreach($name in @('binding.json','stdout.bin','stderr.bin')){
        if($files.ContainsKey($name)){try{[CC02EntryV5.Native]::Close($meter,$files[$name])}catch{$state='UNKNOWN'}}
    }
    if($files.ContainsKey('final.json')){
        try {
            $final=Encode-Record ([ordered]@{schema='cc02-entry-terminal-v1';evidenceId=$EvidenceId
                status=$state;stage=$stage;bindingSha=$bindingSha;releaseAttempted=$releaseAttempted;drained=$drained
                logonCount=if($state -eq 'CANDIDATE_ONLY'){1}elseif($releaseAttempted){'UNKNOWN_0_TO_1'}else{0}
                worker=End-Snapshot $endW;supervisor=End-Snapshot $endS
                stdout=[ordered]@{bytes=$stdoutLength;eof=if($drained){$stdout.Eof}else{$null};overflow=$stdout.Overflow;fault=$stdout.Fault;
                    sha=[CC02EntryV5.Native]::Sha($stdout.Bytes,$stdoutLength)}
                stderr=[ordered]@{bytes=$stderrLength;eof=if($drained){$stderr.Eof}else{$null};overflow=$stderr.Overflow;fault=$stderr.Fault;
                    sha=[CC02EntryV5.Native]::Sha($stderr.Bytes,$stderrLength)}
                workCalls=$meter.Work;workRead=$meter.WorkRead;tailCallsBeforeFinal=$meter.Tail;tailRead=$meter.TailRead})
            [CC02EntryV5.Native]::Seal($meter,$files['final.json'],$final,$final.Length,$true)
        } catch {$state='UNKNOWN'}
        finally {try{[CC02EntryV5.Native]::Close($meter,$files['final.json'])}catch{$state='UNKNOWN'}}
    }
}
if($state -notin @('CANDIDATE_ONLY','BOUND_ONLY')){exit 2}
exit 0
