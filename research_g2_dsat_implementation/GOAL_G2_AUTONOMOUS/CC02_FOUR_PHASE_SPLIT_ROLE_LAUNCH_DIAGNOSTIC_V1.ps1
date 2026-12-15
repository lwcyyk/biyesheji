#requires -Version 7.0
# Two distinct passive start paths, one dispatch each, no credentials or CC02 stages.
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
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using Microsoft.Win32.SafeHandles;

public static class CC02SplitRoleBirth {
    const string Sid="S-1-5-21-3999791725-3004789629-844009965-1001";
    const string BootImage=@"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe";
    const string Image=@"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe";
    const string ImageSha="d8f182560210d43baaf767d482ad1dc1207372522e91413b9d5e515a875e552d";
    const string WorkRoot=@"C:\ProgramData\G2-CC02-SlotQualification-V1";
    [StructLayout(LayoutKind.Sequential)] struct Attr {public int Size;public IntPtr Sd;public int Inherit;}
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
    [DllImport("advapi32.dll",SetLastError=true,CharSet=CharSet.Unicode,ExactSpelling=true)]
    static extern bool CreateProcessWithTokenW(SafeFileHandle token,uint logon,string image,StringBuilder argv,uint flags,IntPtr env,string cwd,ref Startup startup,out Birth birth);


    [DllImport("kernel32.dll",SetLastError=true,CharSet=CharSet.Unicode,ExactSpelling=true)]
    static extern bool CreateProcessW(string app,StringBuilder argv,ref Attr process,ref Attr thread,
        bool inherit,uint flags,IntPtr env,string cwd,ref Startup startup,out Birth birth);

    public sealed class Result {
        public string state="UNKNOWN",method,stage="PREPARE",error,birthFiletime,exitFiletime;
        public int win32,createDispatches,resumeDispatches,stopDispatches;
        public uint pid,tid,exitCode;
        public bool created,terminal,elevated,identityBound;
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
    static Result Launch(SafeFileHandle token,bool elevated) {
        var r=new Result{method=elevated?"CreateProcessW":"CreateProcessWithTokenW"};
        SafeFileHandle process=null,thread=null;
        try {
            var si=new Startup{Size=Marshal.SizeOf<Startup>()};
            var argv=new StringBuilder("\""+Image+"\" -NoLogo -NoProfile -NonInteractive -Command \"[Threading.Thread]::Sleep(250)\"");
            // Same controlled environment as the planned role launch.
            const string environment="PATH=C:\\Windows\\System32;C:\\Windows\0PSModulePath=C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\Modules\0SystemDrive=C:\0SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0";
            var env=Marshal.StringToHGlobalUni(environment);
            Birth pi;
            r.stage="CREATE_SUSPENDED";
            try {
                const uint flags=0x08000404;
                if(elevated) {
                    var d=new RawSecurityDescriptor("D:P(A;;0x001fffff;;;SY)(A;;0x001fffff;;;BA)(A;;RC;;;OW)(A;;0x00120000;;;"+Sid+")");
                    var raw=new byte[d.BinaryLength];d.GetBinaryForm(raw,0);
                    var pin=GCHandle.Alloc(raw,GCHandleType.Pinned);
                    try {
                        var procSa=new Attr{Size=Marshal.SizeOf<Attr>(),Sd=pin.AddrOfPinnedObject()};
                        var threadSa=procSa;
                        r.createDispatches++;
                        Win(CreateProcessW(Image,argv,ref procSa,ref threadSa,false,flags,env,WorkRoot,ref si,out pi));
                    } finally {pin.Free();}
                } else {
                    r.createDispatches++;
                    Win(CreateProcessWithTokenW(token,0,Image,argv,flags,env,WorkRoot,ref si,out pi));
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
            using(actual){TokenRole(actual,elevated);}
            r.elevated=elevated;r.identityBound=true;
            r.stage="RESUME_AND_WAIT";
            r.resumeDispatches++;
            Need(ResumeThread(thread)==1,"RESUME_COUNT");
            Need(WaitForSingleObject(process,7500)==0,"PASSIVE_CHILD_WAIT");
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

    public static Result[] Check(int parentPid,long parentBirth) {
        using var parent=OpenProcess(0x101000,false,parentPid);
        Win(!parent.IsInvalid);
        Win(GetProcessTimes(parent,out long born,out long gone,out _,out _));
        Need(born==parentBirth&&gone==0&&ImageOf(parent)==BootImage,"DONOR_IDENTITY");
        Win(OpenProcessToken(parent,0xB,out var donor));
        using(donor)
        using(var image=new FileStream(Image,FileMode.Open,FileAccess.Read,FileShare.Read,1)) {
            Need(image.Length==495616&&Convert.ToHexString(SHA256.HashData(image)).ToLowerInvariant()==ImageSha,"IMAGE_PIN");
            TokenRole(donor,false);
            var worker=Launch(null,true);
            if(worker.created&&!worker.terminal)return new Result[]{worker};
            var observer=Launch(donor,false);
            return new Result[]{worker,observer};
        }
    }
}
'@
Add-Type -TypeDefinition $code
$rows=[CC02SplitRoleBirth]::Check($ParentPid,$ParentBirth)
$r=[ordered]@{schema='cc02-split-role-passive-route-v1';roles=$rows;credentialReads=0;fourPhaseStarts=0}
$body=[Text.UTF8Encoding]::new($false,$true).GetBytes(($r|ConvertTo-Json -Depth 6 -Compress)+[char]10)
if($body.Length -gt 4096){throw 'FIXTURE_RECEIPT_LIMIT'}
$output='C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_SPLIT_ROLE_LAUNCH_DIAGNOSTIC_ACTUAL_V1.json'
$acl=[Security.AccessControl.FileSecurity]::new()
$acl.SetSecurityDescriptorSddlForm('O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;FR;;;S-1-5-21-3999791725-3004789629-844009965-1001)')
$file=[IO.FileSystemAclExtensions]::Create([IO.FileInfo]::new($output),[IO.FileMode]::CreateNew,
    [Security.AccessControl.FileSystemRights]::FullControl,[IO.FileShare]::Read,1,[IO.FileOptions]::WriteThrough,$acl)
try{$file.Write($body,0,$body.Length);$file.Flush($true)}finally{$file.Dispose()}
if($rows.Count -ne 2 -or @($rows|Where-Object state -cne 'PASS').Count){exit 2}
