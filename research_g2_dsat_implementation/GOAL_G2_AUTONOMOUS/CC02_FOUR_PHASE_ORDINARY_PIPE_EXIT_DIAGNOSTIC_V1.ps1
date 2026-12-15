#requires -Version 7.0
# One passive child validates two native outputs and EOF, without inheriting or touching shell handles.
param([Parameter(Mandatory)][int]$ParentPid,[Parameter(Mandatory)][long]$ParentBirth)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
if ($PWD.Path -cne $root -or -not $IsWindows -or -not [Environment]::Is64BitProcess -or $PSCommandPath) {
    throw 'EXPECTED_VERIFIED_IN_MEMORY_LOADER'
}
$current=[Security.Principal.WindowsIdentity]::GetCurrent()
try {
    if ($current.User.Value -cne 'S-1-5-21-3999791725-3004789629-844009965-1001' -or
        -not ([Security.Principal.WindowsPrincipal]::new($current)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'EXPECTED_ACTUAL_ELEVATED_OWNER'
    }
} finally {$current.Dispose()}

$code=@'
using System;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.IO.Pipes;
using System.Threading;
using System.Threading.Tasks;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using Microsoft.Win32.SafeHandles;

public static class CC02OrdinaryPipeExitCustody {
    const string Sid="S-1-5-21-3999791725-3004789629-844009965-1001";
    const string BootImage=@"C:\Windows\explorer.exe";
    const string Image=@"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe";
    const string ImageSha="d8f182560210d43baaf767d482ad1dc1207372522e91413b9d5e515a875e552d";
    const string WorkRoot=@"C:\ProgramData\G2-CC02-SlotQualification-V1";
    [StructLayout(LayoutKind.Sequential,CharSet=CharSet.Unicode)]
    struct Startup {
        public int Size;
        public string Reserved,Desktop,Title;
        public uint X,Y,XSize,YSize,XChars,YChars,Fill,Flags;
        public ushort Show,ReservedSize;
        public IntPtr ReservedData,Stdin,Stdout,Stderr;
    }
    [StructLayout(LayoutKind.Sequential)] struct Birth {public IntPtr Process,Thread;public uint Pid,Tid;}
    [DllImport("kernel32.dll",SetLastError=true)] static extern SafeFileHandle OpenProcess(uint access,bool inherit,int pid);
    [DllImport("kernel32.dll",SetLastError=true)] static extern uint GetProcessIdOfThread(SafeFileHandle h);
    [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetProcessTimes(SafeFileHandle h,out long created,out long exited,out long kernel,out long user);
    [DllImport("kernel32.dll",SetLastError=true,CharSet=CharSet.Unicode,ExactSpelling=true)]
    static extern bool QueryFullProcessImageNameW(SafeFileHandle h,uint flags,StringBuilder path,ref int size);
    [DllImport("kernel32.dll",SetLastError=true)] static extern uint ResumeThread(SafeFileHandle h);
    [DllImport("kernel32.dll",SetLastError=true)] static extern uint WaitForSingleObject(SafeFileHandle h,uint delay);
    [DllImport("kernel32.dll",SetLastError=true)] static extern bool TerminateProcess(SafeFileHandle h,uint code);
    [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetExitCodeProcess(SafeFileHandle h,out uint code);
    [DllImport("advapi32.dll",SetLastError=true)] static extern bool OpenProcessToken(SafeFileHandle p,uint rights,out SafeFileHandle token);
    [DllImport("advapi32.dll",SetLastError=true)] static extern bool GetTokenInformation(SafeFileHandle token,int kind,IntPtr data,int cap,out int used);


    [StructLayout(LayoutKind.Sequential)]
    struct StartupEx {public Startup Base; public IntPtr Attributes;}
    [DllImport("kernel32.dll",SetLastError=true,CharSet=CharSet.Unicode,ExactSpelling=true)]
    static extern bool CreateProcessW(string app,StringBuilder argv,IntPtr process,IntPtr thread,
        bool inherit,uint flags,IntPtr env,string cwd,ref StartupEx startup,out Birth birth);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool InitializeProcThreadAttributeList(IntPtr list,int count,int flags,ref UIntPtr size);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool UpdateProcThreadAttribute(IntPtr list,int flags,UIntPtr key,IntPtr value,UIntPtr size,IntPtr reserved,IntPtr unused);
    [DllImport("kernel32.dll")]
    static extern void DeleteProcThreadAttributeList(IntPtr list);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool IsProcessInJob(SafeFileHandle process,IntPtr job,out bool member);

    const string ChildScript=@"$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$asm=[AppDomain]::CurrentDomain.DefineDynamicAssembly([Reflection.AssemblyName]::new('CC02OrdinaryRoutes'),[Reflection.Emit.AssemblyBuilderAccess]::Run)
$ty=$asm.DefineDynamicModule('Native').DefineType('CC02OrdinaryStreams',[Reflection.TypeAttributes]'Public,Abstract,Sealed')
$u=[uint32].MakeByRefType()
$i=[int].MakeByRefType()
$defs=@(
    @{name='GetNamedPipeServerProcessId';ret=[int];sig=@([Microsoft.Win32.SafeHandles.SafePipeHandle],$u)},
    @{name='SetStdHandle';ret=[int];sig=@([int],[IntPtr])},
    @{name='GetStdHandle';ret=[IntPtr];sig=@([int])},
    @{name='WriteFile';ret=[int];sig=@([IntPtr],[byte[]],[uint32],$i,[IntPtr])}
)
foreach($d in $defs){
    $fn=$ty.DefinePInvokeMethod($d.name,'kernel32.dll',$d.name,
        [Reflection.MethodAttributes]'Public,Static,PinvokeImpl',[Reflection.CallingConventions]::Standard,
        $d.ret,[type[]]$d.sig,[Runtime.InteropServices.CallingConvention]::Winapi,[Runtime.InteropServices.CharSet]::Unicode)
    $fn.SetImplementationFlags([Reflection.MethodImplAttributes]::PreserveSig)
}
$native=$ty.CreateType()
$lanes=[Collections.Generic.List[IDisposable]]::new()
try {
    for($index=1;$index -le 2;$index++){
        $pipe=[IO.Pipes.NamedPipeClientStream]::new('.',('__STEM__-'+$index),[IO.Pipes.PipeDirection]::Out)
        $lanes.Add($pipe)
        $pipe.Connect(4500)
        $peer=[uint32]0
        if($native::GetNamedPipeServerProcessId($pipe.SafePipeHandle,[ref]$peer) -eq 0 -or $peer -ne __SERVER_PID__){throw 'PIPE_SERVER_IDENTITY'}
        $handle=$pipe.SafePipeHandle.DangerousGetHandle()
        $id=-10-$index
        if($native::SetStdHandle($id,$handle) -eq 0 -or $native::GetStdHandle($id) -ne $handle){throw 'STD_HANDLE_BINDING'}
    }
    for($index=1;$index -le 2;$index++){
        $bytes=[Text.Encoding]::ASCII.GetBytes(('CC02-LANE-'+$index)+[char]10)
        $done=0
        if($native::WriteFile($native::GetStdHandle((-10-$index)),$bytes,$bytes.Length,[ref]$done,[IntPtr]::Zero) -eq 0 -or $done -ne $bytes.Length){throw 'STD_NATIVE_WRITE'}
    }
} finally {
    [GC]::KeepAlive($lanes)
}
exit 0";

    public sealed class Result {
        public string state="UNKNOWN",method,stage="PREPARE",error,birthFiletime,exitFiletime;
        public int win32,createDispatches,resumeDispatches,stopDispatches;
        public uint pid,tid,exitCode;
        public bool created,terminal,elevated,identityBound,stdoutEof,stderrEof;
        public string stdoutHex,stderrHex;
    }
    static void Win(bool ok) {if(!ok)throw new Win32Exception(Marshal.GetLastWin32Error());}
    static void Need(bool ok,string label) {if(!ok)throw new InvalidOperationException(label);}
    static string ImageOf(SafeFileHandle h) {
        var name=new StringBuilder(512);int n=512;
        Win(QueryFullProcessImageNameW(h,0,name,ref n));
        return name.ToString();
    }
    static void TokenRole(SafeFileHandle token,bool expectedElevated) {
        using var id=new WindowsIdentity(token.DangerousGetHandle());
        bool admin=new WindowsPrincipal(id).IsInRole(WindowsBuiltInRole.Administrator);
        Need(id.User.Value==Sid&&admin==expectedElevated,"ACTUAL_TOKEN_SID_OR_ADMIN");
        var b=Marshal.AllocHGlobal(4);
        try {
            Win(GetTokenInformation(token,8,b,4,out int used));
            Need(used==4&&Marshal.ReadInt32(b)==1,"PRIMARY_TOKEN_REQUIRED");
            Win(GetTokenInformation(token,20,b,4,out used));
            Need(used==4&&Marshal.ReadInt32(b)==(expectedElevated?1:0),"ACTUAL_TOKEN_ELEVATION");
        } finally {Marshal.FreeHGlobal(b);}
    }
    static string Ft(long stamp)=>stamp.ToString(System.Globalization.CultureInfo.InvariantCulture);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool GetNamedPipeClientProcessId(SafePipeHandle pipe,out uint pid);

    static NamedPipeServerStream Lane(string name) {
        var acl=new PipeSecurity();
        acl.SetAccessRuleProtection(true,false);
        acl.AddAccessRule(new PipeAccessRule(new SecurityIdentifier(Sid),PipeAccessRights.ReadWrite|PipeAccessRights.Synchronize,AccessControlType.Allow));
        return NamedPipeServerStreamAcl.Create(name,PipeDirection.In,1,PipeTransmissionMode.Byte,PipeOptions.Asynchronous,32,0,acl);
    }
    static async Task<(byte[] body,bool eof)> Capture(NamedPipeServerStream lane,uint expected,CancellationToken token) {
        await lane.WaitForConnectionAsync(token).ConfigureAwait(false);
        Win(GetNamedPipeClientProcessId(lane.SafePipeHandle,out uint pid));
        Need(pid==expected,"ACTUAL_LANE_PEER");
        var bytes=new byte[32];int at=0;
        while(at<bytes.Length) {
            int n=await lane.ReadAsync(bytes.AsMemory(at),token).ConfigureAwait(false);
            if(n==0)return (bytes.AsSpan(0,at).ToArray(),true);
            at+=n;
        }
        return (bytes,false);
    }
    static bool SetParent(IntPtr list,IntPtr value)=>UpdateProcThreadAttribute(list,0,new UIntPtr(0x00020000),value,new UIntPtr((uint)IntPtr.Size),IntPtr.Zero,IntPtr.Zero);
    static Result Launch(SafeFileHandle ordinaryParent) {
        var r=new Result{method="CreateProcessW verified ordinary parent"};
        SafeFileHandle process=null,thread=null;
        try {
            var si=new StartupEx{Base=new Startup{Size=Marshal.SizeOf<StartupEx>()}};
            string stem="CC02-ordinary-lanes-"+Guid.NewGuid().ToString("N");
            using var output=Lane(stem+"-1");
            using var error=Lane(stem+"-2");
            string code=ChildScript.Replace("__STEM__",stem).Replace("__SERVER_PID__",
                Environment.ProcessId.ToString(System.Globalization.CultureInfo.InvariantCulture));
            string encoded=Convert.ToBase64String(Encoding.Unicode.GetBytes(code));
            Need(encoded.Length<12000,"PASSIVE_ARGUMENT_BOUND");
            var argv=new StringBuilder("\""+Image+"\" -NoLogo -NoProfile -NonInteractive -EncodedCommand "+encoded);
            // Same controlled environment as the planned role launch.
            const string environment="PATH=C:\\Windows\\System32;C:\\Windows\0PSModulePath=C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\Modules\0SystemDrive=C:\0SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0";
            var env=Marshal.StringToHGlobalUni(environment);
            Birth pi;
            try {
                r.stage="PREPARE_BOUND_PARENT";
                UIntPtr size=UIntPtr.Zero;
                Need(!InitializeProcThreadAttributeList(IntPtr.Zero,1,0,ref size)&&size.ToUInt64()>0&&size.ToUInt64()<=4096,
                    "PROCESS_ATTRIBUTE_SIZE");
                var list=Marshal.AllocHGlobal((int)size.ToUInt64());
                // lpValue storage belongs to this activation through both CreateProcessW and DeleteProcThreadAttributeList.
                var value=Marshal.AllocHGlobal(IntPtr.Size);
                bool initialized=false;
                try {
                    Win(InitializeProcThreadAttributeList(list,1,0,ref size));
                    initialized=true;
                    Marshal.WriteIntPtr(value,ordinaryParent.DangerousGetHandle());
                    Win(SetParent(list,value));
                    si.Attributes=list;
                    r.stage="CREATE_SUSPENDED";
                    r.createDispatches++;
                    Win(CreateProcessW(Image,argv,IntPtr.Zero,IntPtr.Zero,false,0x08080404,env,WorkRoot,ref si,out pi));
                } finally {
                    if(initialized)DeleteProcThreadAttributeList(list);
                    Marshal.FreeHGlobal(value);
                    Marshal.FreeHGlobal(list);
                }
            } finally {Marshal.FreeHGlobal(env);}
            r.created=true;
            process=new SafeFileHandle(pi.Process,true);
            thread=new SafeFileHandle(pi.Thread,true);
            r.pid=pi.Pid;r.tid=pi.Tid;
            Need(!process.IsInvalid&&!thread.IsInvalid&&GetProcessIdOfThread(thread)==pi.Pid,"ORIGINAL_HANDLE_PAIR");
            r.stage="CHILD_IDENTITY";
            Win(GetProcessTimes(process,out long created,out long exited,out _,out _));
            Need(exited==0&&ImageOf(process)==Image,"CHILD_IMAGE");
            r.birthFiletime=Ft(created);
            Win(OpenProcessToken(process,0xA,out var actual));
            using(actual){TokenRole(actual,false);}
            Win(IsProcessInJob(process,IntPtr.Zero,out bool childInJob));
            Need(!childInJob,"CHILD_JOB_MEMBERSHIP");
            r.elevated=false;r.identityBound=true;
            r.stage="CAPTURE_NATIVE_LANES";
            using var timer=new CancellationTokenSource(8500);
            var stdout=Capture(output,pi.Pid,timer.Token);
            var stderr=Capture(error,pi.Pid,timer.Token);
            r.resumeDispatches++;
            Need(ResumeThread(thread)==1,"RESUME_COUNT");
            Task.WhenAll(stdout,stderr).GetAwaiter().GetResult();
            var a=stdout.Result;var z=stderr.Result;
            r.stdoutEof=a.eof;r.stderrEof=z.eof;
            r.stdoutHex=Convert.ToHexString(a.body).ToLowerInvariant();
            r.stderrHex=Convert.ToHexString(z.body).ToLowerInvariant();
            Need(a.eof&&z.eof&&Encoding.ASCII.GetString(a.body)=="CC02-LANE-1\n"&&
                Encoding.ASCII.GetString(z.body)=="CC02-LANE-2\n","NATIVE_OUTPUT_OR_EOF_MISMATCH");
            Need(WaitForSingleObject(process,3500)==0,"PASSIVE_CHILD_WAIT");
            r.state="PASS";
        } catch(Exception e) {
            r.error=e is InvalidOperationException?e.Message:e.GetType().Name;
            if(e is Win32Exception w)r.win32=w.NativeErrorCode;
        } finally {
            if(process!=null&&!process.IsInvalid) {
                try {
                    uint wait=WaitForSingleObject(process,0);
                    if(wait==258){
                        r.stopDispatches++;
                        Win(TerminateProcess(process,254));
                        wait=WaitForSingleObject(process,4000);
                    }
                    Need(wait==0,"PASSIVE_CHILD_CLEANUP_WAIT");
                    Win(GetProcessTimes(process,out long born,out long died,out _,out _));
                    Win(GetExitCodeProcess(process,out r.exitCode));
                    Need(died>=born&&died>0&&(r.birthFiletime==null||Ft(born)==r.birthFiletime),"PASSIVE_CHILD_END_ID");
                    r.terminal=true;r.birthFiletime=Ft(born);r.exitFiletime=Ft(died);
                    if(r.exitCode!=0||r.stopDispatches!=0)r.state="UNKNOWN";
                } catch(Exception e) {r.state="UNKNOWN";r.error="CLEANUP_"+e.GetType().Name;}
            }
            thread?.Dispose();process?.Dispose();
        }
        return r;
    }

    public static Result Check(int parentPid,long parentBirth) {
        using var parent=OpenProcess(0x101080,false,parentPid);
        Win(!parent.IsInvalid);
        Win(GetProcessTimes(parent,out long born,out long gone,out _,out _));
        Need(born==parentBirth&&gone==0&&ImageOf(parent)==BootImage,"DONOR_IDENTITY");
        Win(IsProcessInJob(parent,IntPtr.Zero,out bool parentInJob));
        if(parentInJob)return new Result{method="CreateProcessW verified ordinary parent",stage="PREPARE_BOUND_PARENT",error="DONOR_JOB_MEMBERSHIP"};
        Win(OpenProcessToken(parent,0xA,out var donor));
        using(donor)
        using(var image=new FileStream(Image,FileMode.Open,FileAccess.Read,FileShare.Read,1)) {
            Need(image.Length==495616&&Convert.ToHexString(SHA256.HashData(image)).ToLowerInvariant()==ImageSha,"IMAGE_PIN");
            TokenRole(donor,false);
            return Launch(parent);
        }
    }
}
'@
Add-Type -TypeDefinition $code
$role=[CC02OrdinaryPipeExitCustody]::Check($ParentPid,$ParentBirth)
$r=[ordered]@{schema='cc02-ordinary-process-owned-stream-exit-v1';role=$role;credentialReads=0;fourPhaseStarts=0}
$body=[Text.UTF8Encoding]::new($false,$true).GetBytes(($r|ConvertTo-Json -Depth 6 -Compress)+[char]10)
if($body.Length -gt 4096){throw 'FIXTURE_RECEIPT_LIMIT'}
$output='C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_ORDINARY_PIPE_EXIT_DIAGNOSTIC_ACTUAL_V1.json'
$acl=[Security.AccessControl.FileSecurity]::new()
$acl.SetSecurityDescriptorSddlForm('O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;FR;;;S-1-5-21-3999791725-3004789629-844009965-1001)')
$file=[IO.FileSystemAclExtensions]::Create([IO.FileInfo]::new($output),[IO.FileMode]::CreateNew,
    [Security.AccessControl.FileSystemRights]::FullControl,[IO.FileShare]::Read,1,[IO.FileOptions]::WriteThrough,$acl)
try{$file.Write($body,0,$body.Length);$file.Flush($true)}finally{$file.Dispose()}
if($role.state -cne 'PASS'){exit 2}
