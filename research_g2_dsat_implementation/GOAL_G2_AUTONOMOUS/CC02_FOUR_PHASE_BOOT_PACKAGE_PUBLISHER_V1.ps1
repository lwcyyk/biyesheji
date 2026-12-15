#requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if(-not $IsWindows -or -not [Environment]::Is64BitProcess -or $PSCommandPath -or
    $PWD.Path -cne 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'){throw 'VERIFIED_PACKAGE_LOADER'}
$who=[Security.Principal.WindowsIdentity]::GetCurrent()
try{
 if($who.User.Value -cne 'S-1-5-21-3999791725-3004789629-844009965-1001' -or
    -not ([Security.Principal.WindowsPrincipal]::new($who)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'PACKAGE_OWNER'}
}finally{$who.Dispose()}
$src=@'
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.AccessControl;
using System.Security.Cryptography;
using System.Text;
using Microsoft.Win32.SafeHandles;

public static class CC02BootPackagePublication {
    const string Source=@"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\";
    const string Target=@"C:\ProgramData\G2-CC02-SlotQualification-V1\tool\";
    const string ReceiptPath=Target+"CC02_FOUR_PHASE_BOOT_PACKAGE_PUBLISHED_V1.json";
    const int PackageBytes=240058;
    static readonly (string name,int size,string sha)[] Items={
        ("CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V1.dll",37376,"3ca5604893706d0b8438fc4fe689247673e6dbfc8970fc8a5a0918dbc34770ff"),
        ("CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V1.runtimeconfig.json",124,"abd4d8c25d11ba9bb1b7eb4f4a38183db6171c9928579291485cd94eab3ad543"),
        ("CC02_SYNTHETIC_SLOT_RUNNER_V12.ps1",105093,"cf8f75daf0e03b19b1644d2dc075b761c88bfa06d0bfc6026a3ed1368245c7a5"),
        ("CC02_RUNNER_V12_NATIVE.dll",43008,"981fbb824e0320c2238e3fca0d8692ac5ac3d0da05b8c68f6b93500ee3844aed"),
        ("CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V8.ps1",54045,"0c653dfc3bf1bca6bb4fd61e463393e8939f00b3fd797c0b2825331dda063a18"),
        ("CC02_FOUR_PHASE_BOOT_SCOPE_V1.json",412,"7d3f9f3e65acba7388e1feca0abf41298bb9e87a26418abd0e0f8861303a882f"),
    };
    const string Ordinary="S-1-5-21-3999791725-3004789629-844009965-1001";
    const string Custodian="S-1-5-21-3999791725-3004789629-844009965-1008";
    const string Admins="S-1-5-32-544", SystemAccount="S-1-5-18";
    const string Sddl="O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;FR;;;"+Ordinary+")(A;;FR;;;"+Custodian+")";
    const uint NoReparse=0x00200000, Directory=0x02000000, ReadMetadata=0x20080, ReadData=1, GenericRead=0x80000000, GenericWrite=0x40000000;

    static readonly (string path,string id,string sd)[] Heads={
        (@"C:\","b15eeaec8deaec5e05000000000005000000000000000000","9883229953ef0673df9d964decd6f2363795c46090c20a397a006c4ff7a8c6ea"),
        (@"C:\ProgramData","b15eeaec8deaec5eda010000000001000000000000000000","c0811643edc9703aa06642dfe053b7a0c3062cbaba03b6b169bde6962248f6a6"),
        (@"C:\ProgramData\G2-CC02-SlotQualification-V1","b15eeaec8deaec5e69361a000000fc000000000000000000","786af9a43d981408c18dfbc7558f2ae01f3732016d4f6fa577f899f95ab66bf6"),
        (@"C:\ProgramData\G2-CC02-SlotQualification-V1\tool","b15eeaec8deaec5eb5792100000088000000000000000000","c84a705b33a658fb95e8db5aa7105c9725fbc4dcb3ac71e52c578a8d7235da23")
    };

    [StructLayout(LayoutKind.Sequential)]
    struct Attributes {public int Size;public IntPtr Descriptor;public int Inherit;}
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)]
    static extern SafeFileHandle CreateFileW(string path,uint access,uint share,IntPtr sa,uint mode,uint flags,IntPtr template);
    [DllImport("kernel32.dll",SetLastError=true)]
    static extern bool GetFileInformationByHandleEx(SafeFileHandle file,int kind,[Out] byte[] data,int size);
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)]
    static extern uint GetFinalPathNameByHandleW(SafeFileHandle file,StringBuilder path,uint size,uint flags);
    [DllImport("advapi32.dll",SetLastError=true)]
    static extern bool GetKernelObjectSecurity(SafeFileHandle file,uint mask,[Out] byte[] sd,int capacity,out int used);

    public sealed class Evidence {
        public string state="UNKNOWN", stage="PREPARE", sourceSha, targetSha, targetObjectId, targetSdSha;
        public string failureType, checkFailure;
        public int? win32;
        public readonly List<Artifact> artifacts=new List<Artifact>();
        public int workCalls, tailCalls, readBytes, writeBytes, createDispatches, headsVerified;
        public bool targetMissing, created, sameHandleReadback, daclVerified, actualOrdinaryReopen, flushed;
        internal Stopwatch watch=Stopwatch.StartNew();
        internal void Charge(int read=0,int write=0) {
            Need(watch.ElapsedMilliseconds<20000,"PUBLICATION_WORK_EXPIRED");
            Need(workCalls<192 && readBytes+read<=1048576 && writeBytes+write<=PackageBytes,"PUBLICATION_WORK_CEILING");
            workCalls++;readBytes+=read;writeBytes+=write;
        }
        internal void Close(IDisposable value) {
            if(value==null)return;
            tailCalls++;
            value.Dispose();
        }
    }

    static void Need(bool ok,string reason){if(!ok)throw new InvalidOperationException(reason);}
    static void Win(bool ok){if(!ok)throw new Win32Exception(Marshal.GetLastWin32Error());}
    static string Hex(byte[] v)=>Convert.ToHexString(v).ToLowerInvariant();
    static SafeFileHandle Open(Evidence e,string path,uint access,uint share,bool directory,uint mode=3,byte[] sd=null) {
        GCHandle pin=default;IntPtr attrs=IntPtr.Zero;
        try {
            if(sd!=null){
                pin=GCHandle.Alloc(sd,GCHandleType.Pinned);
                var sa=new Attributes{Size=Marshal.SizeOf<Attributes>(),Descriptor=pin.AddrOfPinnedObject()};
                attrs=Marshal.AllocHGlobal(sa.Size);
                Marshal.StructureToPtr(sa,attrs,false);
            }
            e.Charge();
            if(mode==1)e.createDispatches++;
            var h=CreateFileW(path,access,share,attrs,mode,NoReparse|(directory?Directory:0),IntPtr.Zero);
            if(h.IsInvalid){int err=Marshal.GetLastWin32Error();h.Dispose();throw new Win32Exception(err);}
            if(mode==1)e.created=true;
            return h;
        } finally {
            if(attrs!=IntPtr.Zero)Marshal.FreeHGlobal(attrs);
            if(pin.IsAllocated)pin.Free();
        }
    }
    static FileStream Stream(Evidence e,SafeFileHandle h,FileAccess rights) {
        try{return new FileStream(h,rights,1,false);}
        catch {e.Close(h);throw;}
    }
    static (string id,long size) Identity(Evidence e,SafeFileHandle h,string path,bool directory) {
        var tag=new byte[8];e.Charge(read:tag.Length);Win(GetFileInformationByHandleEx(h,9,tag,tag.Length));
        Need((BitConverter.ToUInt32(tag)&0x410)==(directory?0x10u:0u),"OBJECT_KIND");
        var name=new StringBuilder(512);e.Charge(read:1024);uint n=GetFinalPathNameByHandleW(h,name,512,0);
        Need(n>0&&n<512&&String.Equals(name.ToString(),@"\\?\"+path,StringComparison.OrdinalIgnoreCase),"FINAL_PATH");
        var id=new byte[24];e.Charge(read:id.Length);Win(GetFileInformationByHandleEx(h,18,id,id.Length));
        if(directory)return (Hex(id),0);
        var std=new byte[24];e.Charge(read:std.Length);Win(GetFileInformationByHandleEx(h,1,std,std.Length));
        Need(std[20]==0&&BitConverter.ToUInt32(std,16)==1,"LINK_OR_DELETE_PENDING");
        return (Hex(id),BitConverter.ToInt64(std,8));
    }
    static byte[] Sd(Evidence e,SafeFileHandle h) {
        var buf=new byte[4096];
        e.Charge(read:buf.Length);Win(GetKernelObjectSecurity(h,7,buf,buf.Length,out int used));
        Need(used>0&&used<=buf.Length,"SD_LIMIT");
        Array.Resize(ref buf,used);
        return buf;
    }
    static void VerifyDacl(byte[] sd) {
        var desc=new RawSecurityDescriptor(sd,0);
        var d=desc.DiscretionaryAcl;
        Need(desc.Owner?.Value==Admins&&desc.Group?.Value==Admins&&
             (desc.ControlFlags&ControlFlags.DiscretionaryAclProtected)!=0&&d!=null&&d.Count==4,"PROTECTED_DACL");
        var expected=new Dictionary<string,int>{{Admins,0x1f01ff},{SystemAccount,0x1f01ff},{Ordinary,0x120089},{Custodian,0x120089}};
        foreach(GenericAce item in d) {
            if(item is not CommonAce ace || ace.AceQualifier!=AceQualifier.AccessAllowed || ace.AceFlags!=0 ||
               !expected.Remove(ace.SecurityIdentifier.Value,out int mask) || mask!=ace.AccessMask)
                throw new InvalidOperationException("DACL_ACE_MISMATCH");
        }
        Need(expected.Count==0,"DACL_ACE_MISSING");
    }
    static void Absent(Evidence e,string path){
        e.Charge();
        var h=CreateFileW(path,0,7,IntPtr.Zero,3,NoReparse|Directory,IntPtr.Zero);
        if(!h.IsInvalid){e.Close(h);throw new InvalidOperationException("OCCUPIED_PUBLICATION_PATH");}
        int err=Marshal.GetLastWin32Error();h.Dispose();
        if(err!=2)throw new Win32Exception(err);
        e.targetMissing=true;
    }
    static string Body(Evidence e,FileStream file,byte[] bytes,int size){
        e.Charge(read:bytes.Length);
        int n=file.Read(bytes,0,bytes.Length);
        Need(n==size,"EXACT_BODY_LENGTH");
        return Hex(SHA256.HashData(bytes.AsSpan(0,n)));
    }
    static void RecordException(Evidence e,Exception error){
        e.state="UNKNOWN";e.failureType=error.GetType().Name;
        if(error is Win32Exception w)e.win32=w.NativeErrorCode;
        if(error is InvalidOperationException)e.checkFailure=error.Message;
    }
    public sealed class ProtectedReceipt : IDisposable {
        readonly FileStream file;
        public string objectId {get;}
        public int prepCalls {get;}
        public int prepReadBytes {get;}
        bool submitted;
        internal ProtectedReceipt(Evidence witness,FileStream file,string id) {
            this.file=file;
            objectId=id;
            prepCalls=witness.workCalls;
            prepReadBytes=witness.readBytes;
        }
        public void Seal(byte[] bytes) {
            Need(!submitted&&bytes.Length>0&&bytes.Length<=4096,"RECEIPT_BOUND_OR_REPEAT");
            submitted=true;
            file.Write(bytes,0,bytes.Length);
            file.Flush(true);
        }
        public void Dispose() {file.Dispose();}
    }

    static ProtectedReceipt ReserveReceipt(byte[] descriptor) {
        var witness=new Evidence();
        var stream=Stream(witness,Open(witness,ReceiptPath,ReadMetadata|GenericRead|GenericWrite,
            1,false,1,descriptor),FileAccess.ReadWrite);
        try {
            var own=Identity(witness,stream.SafeFileHandle,ReceiptPath,false);
            Need(own.size==0&&own.id.Substring(0,16)==Heads[3].id.Substring(0,16),"RECEIPT_OBJECT");
            VerifyDacl(Sd(witness,stream.SafeFileHandle));
            return new ProtectedReceipt(witness,stream,own.id);
        } catch {
            witness.Close(stream);
            throw;
        }
    }

    public sealed class Artifact {
        public string name,objectId,targetSha,targetDacl;
        public int bytes;
    }
    public static Evidence Work(out ProtectedReceipt receipt) {
        receipt=null;
        var e=new Evidence();
        var heads=new List<SafeFileHandle>(4);
        try {
            e.stage="PIN_ANCESTORS";
            foreach(var x in Heads){
                var h=Open(e,x.path,ReadMetadata,3,true);
                heads.Add(h);
                var f=Identity(e,h,x.path,true);
                Need(f.id==x.id&&Hex(SHA256.HashData(Sd(e,h)))==x.sd,"ANCESTOR_ID_OR_DACL");
                e.headsVerified++;
            }
            e.stage="VERIFY_ABSENCES";
            foreach(var x in Items)Absent(e,Target+x.name);
            var provision=new Evidence();
            Absent(provision,ReceiptPath);
            var acl=new RawSecurityDescriptor(Sddl);
            var descriptor=new byte[acl.BinaryLength];acl.GetBinaryForm(descriptor,0);
            receipt=ReserveReceipt(descriptor);
            foreach(var x in Items){
                e.stage="SOURCE_HASH";
                var raw=new byte[x.size+1];
                var source=Stream(e,Open(e,Source+x.name,ReadMetadata|ReadData,1,false),FileAccess.Read);
                try {
                var before=Identity(e,source.SafeFileHandle,Source+x.name,false);
                Need(before.size==x.size&&Body(e,source,raw,x.size)==x.sha,"SOURCE_BYTES");
                e.stage="CREATE_ARTIFACT";
                var output=Stream(e,Open(e,Target+x.name,ReadMetadata|GenericRead|GenericWrite,1,false,1,descriptor),FileAccess.ReadWrite);
                try {
                    var id=Identity(e,output.SafeFileHandle,Target+x.name,false);
                    Need(id.size==0&&id.id.Substring(0,16)==Heads[3].id.Substring(0,16),"NEW_ARTIFACT");
                    e.stage="WRITE_FLUSH_VERIFY";
                    e.Charge(write:x.size);output.Write(raw,0,x.size);
                    e.Charge();output.Flush(true);
                    e.Charge();output.Position=0;
                    string digest=Body(e,output,raw,x.size);
                    var end=Identity(e,output.SafeFileHandle,Target+x.name,false);
                    var security=Sd(e,output.SafeFileHandle);VerifyDacl(security);
                    Need(digest==x.sha&&end.id==id.id&&end.size==x.size,"ARTIFACT_BYTES_OR_ID");
                    e.artifacts.Add(new Artifact{name=x.name,bytes=x.size,objectId=end.id,targetSha=digest,targetDacl=Hex(SHA256.HashData(security))});
                } finally {e.Close(output);}
                } finally {e.Close(source);}
            }
            Need(e.artifacts.Count==Items.Length&&e.writeBytes==PackageBytes&&e.watch.ElapsedMilliseconds<20000,"PACKAGE_COMPLETE");
            e.state="PUBLISHED";e.stage="DONE";
        } catch(Exception error){RecordException(e,error);}
        finally{
            for(int i=heads.Count-1;i>=0;i--)
                try{e.Close(heads[i]);}catch(Exception error){RecordException(e,error);}
            if(e.tailCalls>20){e.state="UNKNOWN";e.checkFailure="PACKAGE_CLOSE_CEILING";}
        }
        return e;
    }
}
'@
Add-Type -TypeDefinition $src
$receipt=$null
try{
 $r=[CC02BootPackagePublication]::Work([ref]$receipt)
 $json=([ordered]@{schema='cc02-four-phase-boot-package-v1';result=$r;credentialReads=0;fourPhaseStarts=0}|ConvertTo-Json -Depth 7 -Compress)+[char]10
 $body=[Text.UTF8Encoding]::new($false,$true).GetBytes($json)
 if($body.Length -gt 4096){throw 'PACKAGE_RECEIPT_BOUND'}
 if($null -ne $receipt){$receipt.Seal($body)}
 [Console]::WriteLine($json)
}finally{if($null -ne $receipt){$receipt.Dispose()}}
if($r.state -cne 'PUBLISHED'){exit 2}
