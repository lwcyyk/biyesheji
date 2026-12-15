#requires -Version 7.0
# One diagnostic of the distinct, explicit SECURITY_ATTRIBUTES birth API. No CC02 role is launched.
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
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using System.Threading;
using Microsoft.Win32.SafeHandles;

public static class CC02AsUserBirth {
    const string Sid="S-1-5-21-3999791725-3004789629-844009965-1001";
    const string BootImage=@"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe";
    const string Image=@"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe";
    const string ImageSha="d8f182560210d43baaf767d482ad1dc1207372522e91413b9d5e515a875e552d";
    const string Tool=@"C:\ProgramData\G2-CC02-SlotQualification-V1\tool";
    [StructLayout(LayoutKind.Sequential)] struct Attr {public int Size;public IntPtr Sd;public int Inherit;}
    [StructLayout(LayoutKind.Sequential)] struct Mapping {public uint Read,Write,Execute,All;}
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
    [DllImport("kernel32.dll",SetLastError=true)] static extern SafeFileHandle OpenThread(uint access,bool inherit,int tid);
    [DllImport("kernel32.dll",SetLastError=true)] static extern uint GetProcessIdOfThread(SafeFileHandle h);
    [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetProcessTimes(SafeFileHandle h,out long created,out long exited,out long kernel,out long user);
    [DllImport("kernel32.dll",SetLastError=true,CharSet=CharSet.Unicode,ExactSpelling=true)]
    static extern bool QueryFullProcessImageNameW(SafeFileHandle h,uint flags,StringBuilder path,ref int size);
    [DllImport("kernel32.dll",SetLastError=true)] static extern uint ResumeThread(SafeFileHandle h);
    [DllImport("kernel32.dll",SetLastError=true)] static extern uint WaitForSingleObject(SafeFileHandle h,uint delay);
    [DllImport("kernel32.dll",SetLastError=true)] static extern bool TerminateProcess(SafeFileHandle h,uint code);
    [DllImport("kernel32.dll",SetLastError=true)] static extern bool GetExitCodeProcess(SafeFileHandle h,out uint code);
    [DllImport("advapi32.dll",SetLastError=true)] static extern bool OpenProcessToken(SafeFileHandle p,uint rights,out SafeFileHandle token);
    [DllImport("advapi32.dll",SetLastError=true)]
    static extern bool DuplicateTokenEx(SafeFileHandle token,uint rights,ref Attr sa,int level,int kind,out SafeFileHandle copy);
    [DllImport("advapi32.dll",SetLastError=true)] static extern bool DuplicateToken(SafeFileHandle token,int level,out SafeFileHandle proxy);
    [DllImport("advapi32.dll",SetLastError=true)] static extern bool GetTokenInformation(SafeFileHandle token,int kind,IntPtr data,int cap,out int used);
    [DllImport("advapi32.dll",SetLastError=true)] static extern bool SetTokenInformation(SafeFileHandle token,int kind,ref IntPtr data,int cap);
    [DllImport("advapi32.dll",SetLastError=true)]
    static extern bool GetKernelObjectSecurity(SafeFileHandle h,uint section,[Out] byte[] bytes,int cap,out int used);
    [DllImport("advapi32.dll",SetLastError=true)]
    static extern bool AccessCheck(byte[] sd,SafeFileHandle subject,uint mask,ref Mapping mapping,[Out] byte[] privileges,ref uint count,out uint granted,out int allowed);
    [DllImport("advapi32.dll",SetLastError=true,CharSet=CharSet.Unicode,ExactSpelling=true)]
    static extern bool CreateProcessAsUserW(SafeFileHandle token,string image,StringBuilder argv,ref Attr process,ref Attr thread,bool inherit,uint flags,IntPtr env,string cwd,ref Startup startup,out Birth birth);

    public sealed class Result {
        public string state="UNKNOWN",stage="VERIFY_DONOR",error;
        public int win32,created,createDispatches,resumeDispatches,stopDispatches,lateThreads;
        public uint pid,thread,exitCode,resumePrevious=UInt32.MaxValue;
        public string birthFiletime,exitFiletime;
        public bool terminal,ordinaryChild,defaultDaclMatch;
        public uint mayProcess,mayThread,mayToken,mayCloneToken;
        public List<uint> threadAccess=new List<uint>();
    }

    static void Win(bool ok){if(!ok)throw new Win32Exception(Marshal.GetLastWin32Error());}
    static void Need(bool ok,string label){if(!ok)throw new InvalidOperationException(label);}
    static string ImageOf(SafeFileHandle h) {
        var b=new StringBuilder(512);int n=512;
        Win(QueryFullProcessImageNameW(h,0,b,ref n));return b.ToString();
    }
    static byte[] Bytes(RawSecurityDescriptor d) {
        var b=new byte[d.BinaryLength];d.GetBinaryForm(b,0);return b;
    }
    static uint Allowed(SafeFileHandle h,SafeFileHandle subject,uint all) {
        var sd=new byte[4096];Win(GetKernelObjectSecurity(h,7,sd,sd.Length,out int used));
        Need(used>=20&&used<=sd.Length,"OBJECT_SD_LENGTH");
        var map=new Mapping{Read=0x20000,Write=0x40000,Execute=0x100000,All=all};
        var priv=new byte[2048];uint n=(uint)priv.Length;
        Win(AccessCheck(sd,subject,0x02000000,ref map,priv,ref n,out uint granted,out int allowed));
        return allowed==0?0:granted;
    }
    static bool TokenOrdinary(SafeFileHandle token) {
        using var identity=new WindowsIdentity(token.DangerousGetHandle());
        if(identity.User.Value!=Sid || new WindowsPrincipal(identity).IsInRole(WindowsBuiltInRole.Administrator))return false;
        var p=Marshal.AllocHGlobal(4);
        try {
            Win(GetTokenInformation(token,20,p,4,out int used));
            if(used!=4||Marshal.ReadInt32(p)!=0)return false;
            Win(GetTokenInformation(token,8,p,4,out used));
            return used==4&&Marshal.ReadInt32(p)==1;
        } finally {Marshal.FreeHGlobal(p);}
    }
    static bool DefaultMatches(SafeFileHandle token,byte[] expected) {
        var p=Marshal.AllocHGlobal(1024);
        try {
            Win(GetTokenInformation(token,6,p,1024,out int used));
            var acl=Marshal.ReadIntPtr(p);long offset=acl.ToInt64()-p.ToInt64();
            if(used>1024||offset<IntPtr.Size||offset+expected.Length>used)return false;
            int size=(ushort)Marshal.ReadInt16(acl,2);
            if(size!=expected.Length)return false;
            var actual=new byte[size];Marshal.Copy(acl,actual,0,size);
            return actual.AsSpan().SequenceEqual(expected);
        } finally {Marshal.FreeHGlobal(p);}
    }
    static bool ProcessProtected(uint bits)=>(bits&0x000D2BFB)==0&&(bits&0x120000)==0x120000;
    static bool ThreadProtected(uint bits)=>(bits&0x000D17BB)==0&&(bits&0x120000)==0x120000;
    static bool TokenProtected(uint bits)=>(bits&0x000D01E7)==0&&(bits&0x20008)==0x20008;

    public static Result Check(int parentPid,long parentBirth) {
        var row=new Result();
        SafeFileHandle child=null, primaryThread=null;
        try {
            using var parent=OpenProcess(0x101000,false,parentPid);
            Win(!parent.IsInvalid);
            Win(GetProcessTimes(parent,out long born,out long gone,out _,out _));
            Need(born==parentBirth&&gone==0&&ImageOf(parent)==BootImage,"DONOR_IDENTITY");
            Win(OpenProcessToken(parent,0x0002000A,out var donor));
            using(donor) {
                Need(TokenOrdinary(donor),"DONOR_ROLE");
                Win(DuplicateToken(donor,2,out var proxy));
                using(proxy) {
                    row.stage="PRIVATE_TOKEN";
                    var objectSd=Bytes(new RawSecurityDescriptor("D:P(A;;0xf01ff;;;SY)(A;;0xf01ff;;;BA)(A;;RC;;;OW)(A;;0x20008;;;"+Sid+")"));
                    var birthSecurity=new RawSecurityDescriptor("D:P(A;;0x1fffff;;;SY)(A;;0x1fffff;;;BA)(A;;RC;;;OW)(A;;0x120000;;;"+Sid+")");
                    var defaults=birthSecurity.DiscretionaryAcl;
                    var acl=new byte[defaults.BinaryLength];defaults.GetBinaryForm(acl,0);
                    var pin=GCHandle.Alloc(objectSd,GCHandleType.Pinned);
                    SafeFileHandle copy=null;
                    try {
                        var attrs=new Attr{Size=Marshal.SizeOf<Attr>(),Sd=pin.AddrOfPinnedObject()};
                        Win(DuplicateTokenEx(donor,0x0002008B,ref attrs,2,1,out copy));
                    } finally {pin.Free();}
                    using(copy) {
                        row.mayCloneToken=Allowed(copy,proxy,0xf01ff);
                        Need(TokenOrdinary(copy)&&TokenProtected(row.mayCloneToken),"CLONE_OBJECT_DACL");
                        var a=GCHandle.Alloc(acl,GCHandleType.Pinned);
                        try {var p=a.AddrOfPinnedObject();Win(SetTokenInformation(copy,6,ref p,IntPtr.Size));}
                        finally {a.Free();}
                        Need(DefaultMatches(copy,acl),"CLONE_DEFAULT_DACL");
                        row.stage="PIN_DIAGNOSTIC_IMAGE";
                        using var image=new FileStream(Image,FileMode.Open,FileAccess.Read,FileShare.Read,1);
                        Need(image.Length==495616&&Convert.ToHexString(SHA256.HashData(image)).ToLowerInvariant()==ImageSha,"IMAGE_PIN");
                        var argv=new StringBuilder("\""+Image+"\" -NoLogo -NoProfile -NonInteractive -Command \"[Threading.Thread]::Sleep(5500)\"");
                        var si=new Startup{Size=Marshal.SizeOf<Startup>()};
                        row.stage="CREATE_SUSPENDED";
                        row.createDispatches++;
                        Birth pi;
                        var security=GCHandle.Alloc(Bytes(birthSecurity),GCHandleType.Pinned);
                        try {
                            var processAttrs=new Attr{Size=Marshal.SizeOf<Attr>(),Sd=security.AddrOfPinnedObject()};
                            var threadAttrs=processAttrs;
                            Win(CreateProcessAsUserW(copy,Image,argv,ref processAttrs,ref threadAttrs,false,
                                0x08000004,IntPtr.Zero,Tool,ref si,out pi));
                        } finally {security.Free();}
                        row.created=1;
                        child=new SafeFileHandle(pi.Process,true);
                        primaryThread=new SafeFileHandle(pi.Thread,true);
                        row.pid=pi.Pid;row.thread=pi.Tid;
                        Need(!child.IsInvalid&&!primaryThread.IsInvalid&&GetProcessIdOfThread(primaryThread)==pi.Pid,"CHILD_ORIGINAL_HANDLES");
                        Win(GetProcessTimes(child,out long birth,out long ended,out _,out _));
                        Need(ended==0&&ImageOf(child)==Image,"CHILD_BIRTH_IDENTITY");
                        row.birthFiletime=birth.ToString(System.Globalization.CultureInfo.InvariantCulture);
                        row.stage="BIRTH_DESCRIPTORS";
                        row.mayProcess=Allowed(child,proxy,0x1fffff);
                        row.mayThread=Allowed(primaryThread,proxy,0x1fffff);
                        Win(OpenProcessToken(child,0x20008,out var token));
                        using(token) {
                            row.mayToken=Allowed(token,proxy,0xf01ff);
                            row.ordinaryChild=TokenOrdinary(token);
                            row.defaultDaclMatch=DefaultMatches(token,acl);
                        }
                        Need(row.ordinaryChild&&row.defaultDaclMatch&&ProcessProtected(row.mayProcess)&&
                            ThreadProtected(row.mayThread)&&TokenProtected(row.mayToken),"BIRTH_DESCRIPTOR_GATE");
                        row.stage="PASSIVE_LATER_THREADS";
                        row.resumeDispatches++;
                        row.resumePrevious=ResumeThread(primaryThread);
                        Need(row.resumePrevious==1,"RESUME_COUNT");
                        Thread.Sleep(1500);
                        using var view=Process.GetProcessById((int)row.pid);
                        int count=view.Threads.Count;
                        Need(count>=2&&count<=64,"LATER_THREAD_SAMPLE_BOUND");
                        foreach(ProcessThread thread in view.Threads) {
                            int id=thread.Id;
                            if(id==(int)row.thread)continue;
                            using var probe=OpenThread(0x20800,false,id);
                            Win(!probe.IsInvalid);
                            Need(GetProcessIdOfThread(probe)==row.pid&&WaitForSingleObject(child,0)==258,"LATER_THREAD_IDENTITY");
                            uint bits=Allowed(probe,proxy,0x1fffff);
                            row.lateThreads++;
                            row.threadAccess.Add(bits);
                            Need(ThreadProtected(bits),"LATER_THREAD_DESCRIPTOR_GATE");
                        }
                        Need(row.lateThreads>0,"MISSING_LATER_THREADS");
                        row.stage="WAIT_ACTUAL_EXIT";
                        Need(WaitForSingleObject(child,8000)==0,"CHILD_WAIT");
                        row.state="PASS";
                    }
                }
            }
        } catch(Exception failure) {
            row.error=failure is InvalidOperationException?failure.Message:failure.GetType().Name;
            if(failure is Win32Exception w)row.win32=w.NativeErrorCode;
        } finally {
            if(child!=null&&!child.IsInvalid) {
                try {
                    uint present=WaitForSingleObject(child,0);
                    if(present==258) {
                        row.stopDispatches++;
                        Win(TerminateProcess(child,254));
                        Need(WaitForSingleObject(child,5000)==0,"CLEANUP_WAIT");
                    } else {Need(present==0,"CLEANUP_OBJECT_STATE");}
                    Win(GetProcessTimes(child,out long created,out long exited,out _,out _));
                    Win(GetExitCodeProcess(child,out row.exitCode));
                    Need(exited>=created&&exited>0,"CLEANUP_TIME_IDENTITY");
                    row.terminal=true;
                    row.exitFiletime=exited.ToString(System.Globalization.CultureInfo.InvariantCulture);
                    if(row.state=="PASS"&&(row.exitCode!=0||row.stopDispatches!=0))row.state="UNKNOWN";
                } catch(Exception failure) {row.state="UNKNOWN";row.error="CLEANUP_"+failure.GetType().Name;}
            }
            primaryThread?.Dispose(); child?.Dispose();
        }
        return row;
    }
}
'@
Add-Type -TypeDefinition $code
$r=[CC02AsUserBirth]::Check($ParentPid,$ParentBirth)
$body=[Text.UTF8Encoding]::new($false,$true).GetBytes(($r|ConvertTo-Json -Depth 5 -Compress)+[char]10)
if($body.Length -gt 4096){throw 'FIXTURE_RECEIPT_LIMIT'}
$output='C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_EXPLICIT_ATTRIBUTES_BIRTH_DIAGNOSTIC_ACTUAL_V1.json'
$acl=[Security.AccessControl.FileSecurity]::new()
$acl.SetSecurityDescriptorSddlForm('O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;FR;;;S-1-5-21-3999791725-3004789629-844009965-1001)')
$file=[IO.FileSystemAclExtensions]::Create([IO.FileInfo]::new($output),[IO.FileMode]::CreateNew,
    [Security.AccessControl.FileSystemRights]::FullControl,[IO.FileShare]::Read,1,[IO.FileOptions]::WriteThrough,$acl)
try{$file.Write($body,0,$body.Length);$file.Flush($true)}finally{$file.Dispose()}
if($r.state -cne 'PASS'){exit 2}
