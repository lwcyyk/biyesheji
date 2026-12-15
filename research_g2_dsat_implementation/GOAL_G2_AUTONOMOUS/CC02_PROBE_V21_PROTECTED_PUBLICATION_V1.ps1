#requires -Version 7.0
[CmdletBinding(DefaultParameterSetName='Preflight')]
param(
    [Parameter(Mandatory,ParameterSetName='Preflight')][switch]$Preflight,
    [Parameter(Mandatory,ParameterSetName='Publish')][switch]$Publish,
    [Parameter(Mandatory,ParameterSetName='Publish')][ValidatePattern('\A[a-f0-9]{64}\z')][string]$ScopeSha256,
    [Parameter(Mandatory,ParameterSetName='Inspect')][switch]$InspectPublished
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
if(-not $IsWindows -or -not [Environment]::Is64BitProcess -or $PWD.Path -cne $root){throw 'ROOT_OR_PLATFORM'}
if($Publish -and -not [string]::IsNullOrEmpty($PSCommandPath)){throw 'VERIFIED_BYTE_LOADER_REQUIRED'}
$who=[Security.Principal.WindowsIdentity]::GetCurrent()
try{
 $admin=([Security.Principal.WindowsPrincipal]::new($who)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
 if($who.User.Value -cne 'S-1-5-21-3999791725-3004789629-844009965-1001' -or $admin -ne $Publish.IsPresent){throw 'PUBLICATION_OWNER_ROLE'}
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

public static class CC02ProbeV21Publication {
    const string Input=@"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V21.ps1";
    const string Output=@"C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V21.ps1";
    const string Sha="23ce73940be3b5d600353a40b4345c141c400a1e7c1eaa54ecb3a311700e785d";
    const int Length=50557;
    const string SourceId="310941663a4166ea1d861b00000002000000000000000000";
    const string ReceiptPath=@"C:\ProgramData\G2-CC02-SlotQualification-V1\tool\CC02_PROBE_V21_PROTECTED_PUBLICATION_ACTUAL_V1.json";
    const string Ordinary="S-1-5-21-3999791725-3004789629-844009965-1001";
    const string Custodian="S-1-5-21-3999791725-3004789629-844009965-1008";
    const string Admins="S-1-5-32-544", SystemAccount="S-1-5-18";
    const string Sddl="O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;FR;;;"+Ordinary+")(A;;FR;;;"+Custodian+")";
    const uint NoReparse=0x00200000, Directory=0x02000000, ReadMetadata=0x20080, ReadData=1, GenericRead=0x80000000, GenericWrite=0x40000000;

    static readonly (string path,string id,string sd,int sdBytes)[] Heads={
        (@"C:\","b15eeaec8deaec5e05000000000005000000000000000000","9883229953ef0673df9d964decd6f2363795c46090c20a397a006c4ff7a8c6ea",256),
        (@"C:\ProgramData","b15eeaec8deaec5eda010000000001000000000000000000","c0811643edc9703aa06642dfe053b7a0c3062cbaba03b6b169bde6962248f6a6",164),
        (@"C:\ProgramData\G2-CC02-SlotQualification-V1","b15eeaec8deaec5e69361a000000fc000000000000000000","786af9a43d981408c18dfbc7558f2ae01f3732016d4f6fa577f899f95ab66bf6",176),
        (@"C:\ProgramData\G2-CC02-SlotQualification-V1\tool","b15eeaec8deaec5eb5792100000088000000000000000000","c84a705b33a658fb95e8db5aa7105c9725fbc4dcb3ac71e52c578a8d7235da23",268)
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
        public int workCalls, tailCalls, readBytes, writeBytes, createDispatches, headsVerified;
        public bool targetMissing, created, sameHandleReadback, daclVerified, actualOrdinaryReopen, flushed;
        internal Stopwatch watch=Stopwatch.StartNew();
        internal void Charge(int read=0,int write=0) {
            Need(watch.ElapsedMilliseconds<20000,"PUBLICATION_WORK_EXPIRED");
            Need(workCalls<64 && readBytes+read<=131072 && writeBytes+write<=Length,"PUBLICATION_WORK_CEILING");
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

        string expected=@"\\?\"+path;
        int capacity=expected.Length+1;
        Need(capacity<=512,"NORMALIZED_NAME_WIDTH");
        var name=new StringBuilder(capacity);
        e.Charge(read:checked(capacity*sizeof(char)));
        uint n=GetFinalPathNameByHandleW(h,name,(uint)capacity,0);
        Need(n==expected.Length&&String.Equals(name.ToString(),expected,StringComparison.OrdinalIgnoreCase),"FINAL_PATH");
        var id=new byte[24];e.Charge(read:id.Length);Win(GetFileInformationByHandleEx(h,18,id,id.Length));
        if(directory)return (Hex(id),0);
        var std=new byte[24];e.Charge(read:std.Length);Win(GetFileInformationByHandleEx(h,1,std,std.Length));
        Need(std[20]==0&&BitConverter.ToUInt32(std,16)==1,"LINK_OR_DELETE_PENDING");
        return (Hex(id),BitConverter.ToInt64(std,8));
    }
    static byte[] Sd(Evidence e,SafeFileHandle h,int capacity=320) {
        var buf=new byte[capacity];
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
    static string Body(Evidence e,FileStream file,byte[] bytes){
        e.Charge(read:bytes.Length);
        int n=file.Read(bytes,0,bytes.Length);
        Need(n==Length,"EXACT_BODY_LENGTH");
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
            Need(!submitted&&bytes.Length>0&&bytes.Length<=3520,"RECEIPT_BOUND_OR_REPEAT");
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

    static int NameBytes(string path)=>checked(2*(path.Length+5));
    static int FileFactsBytes(string path)=>56+NameBytes(path);
    public static int PlannedPublicationReadBytes() {
        int read=2*(Length+1)+2*FileFactsBytes(Input)+2*FileFactsBytes(Output)+320;
        foreach(var parent in Heads)read+=32+parent.sdBytes+NameBytes(parent.path);
        return read;
    }
    public static int PlannedReceiptReadBytes()=>FileFactsBytes(ReceiptPath)+320;

    public static Evidence Work(string mode,out ProtectedReceipt receipt) {
        receipt=null;
        Need(mode is "PREFLIGHT" or "PUBLISH" or "INSPECT","MODE");
        var e=new Evidence();
        var owners=new List<IDisposable>(6);
        try {
            Need(PlannedPublicationReadBytes()+PlannedReceiptReadBytes()<=131072,"PUBLICATION_TOTAL_READ_BOUND");
            e.stage="PIN_ANCESTORS";
            foreach(var x in Heads){
                var h=Open(e,x.path,ReadMetadata,3,true);
                owners.Add(h);
                var f=Identity(e,h,x.path,true);
                Need(f.id==x.id&&Hex(SHA256.HashData(Sd(e,h,x.sdBytes)))==x.sd,"ANCESTOR_ID_OR_DACL");
                e.headsVerified++;
            }
            var bytes=new byte[Length+1];
            if(mode!="INSPECT"){
                e.stage="TARGET_ABSENCE";
                Absent(e,Output);
                var witnessProbe=new Evidence();
                Absent(witnessProbe,ReceiptPath);
                e.stage="SOURCE_HASH";
                var file=Stream(e,Open(e,Input,ReadMetadata|ReadData,1,false),FileAccess.Read);
                owners.Add(file);
                var sf=Identity(e,file.SafeFileHandle,Input,false);
                Need(sf.size==Length&&sf.id==SourceId,"SOURCE_ID_OR_LENGTH");
                e.sourceSha=Body(e,file,bytes);
                Need(e.sourceSha==Sha,"SOURCE_HASH");
                Need(Identity(e,file.SafeFileHandle,Input,false)==sf,"SOURCE_CHANGED_DURING_READ");
                if(mode=="PREFLIGHT"){Need(e.watch.ElapsedMilliseconds<20000,"PREFLIGHT_LATE");e.state="PREFLIGHT_PASS";return e;}
            }
            e.stage=mode=="PUBLISH"?"CREATE_NEW_TARGET":"ORDINARY_REOPEN";
            FileStream output;
            if(mode=="PUBLISH"){
                var template=new RawSecurityDescriptor(Sddl);
                var desc=new byte[template.BinaryLength];template.GetBinaryForm(desc,0);
                receipt=ReserveReceipt(desc);
                e.stage="CREATE_NEW_TARGET";
                output=Stream(e,Open(e,Output,ReadMetadata|GenericRead|GenericWrite,1,false,1,desc),FileAccess.ReadWrite);
            } else {
                output=Stream(e,Open(e,Output,ReadMetadata|ReadData,1,false),FileAccess.Read);
                e.actualOrdinaryReopen=true;
            }
            owners.Add(output);
            var before=Identity(e,output.SafeFileHandle,Output,false);
            Need(before.id.Substring(0,16)==Heads[3].id.Substring(0,16),"TARGET_VOLUME");
            if(mode=="PUBLISH"){
                Need(before.size==0,"NEW_TARGET_NOT_EMPTY");
                e.stage="WRITE_AND_FLUSH";
                e.Charge(write:Length);output.Write(bytes,0,Length);
                e.Charge();output.Flush(true);e.flushed=true;
                e.Charge();output.Position=0;
            }
            e.stage="VERIFY_SAME_OBJECT";
            e.targetSha=Body(e,output,bytes);
            var after=Identity(e,output.SafeFileHandle,Output,false);
            Need(after.id==before.id&&after.size==Length&&e.targetSha==Sha,"TARGET_BYTES_OR_ID");
            var current=Sd(e,output.SafeFileHandle);
            VerifyDacl(current);
            e.targetObjectId=after.id;
            e.targetSdSha=Hex(SHA256.HashData(current));
            e.sameHandleReadback=true;
            e.daclVerified=true;
            Need(e.watch.ElapsedMilliseconds<20000,"PUBLICATION_PROOF_LATE");
            e.state=mode=="PUBLISH"?"PUBLISHED":"ORDINARY_READBACK_PASS";
            e.stage="DONE";
        } catch(Exception error) { RecordException(e,error); }
        finally {
            for(int i=owners.Count-1;i>=0;i--){
                try {e.Close(owners[i]);}catch(Exception error){RecordException(e,error);}
            }
            if(e.tailCalls>8){e.state="UNKNOWN";e.checkFailure="PUBLICATION_TAIL_CEILING";}
        }
        return e;
    }
}
'@
Add-Type -TypeDefinition $src -ErrorAction Stop

$receipt=$null
if($Publish){
    $spec=Join-Path $root 'CC02_PROBE_V21_PROTECTED_PUBLICATION_EXECUTION_SCOPE_V1.json'
    $scopeFile=[IO.FileStream]::new($spec,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read,1)
    try {
        $length=$scopeFile.Length
        if($length -le 0 -or $length -gt 4096){throw 'PUBLICATION_SCOPE_LENGTH'}
        $scopeBytes=[byte[]]::new([int]$length+1)
        $count=$scopeFile.Read($scopeBytes,0,$scopeBytes.Length)
        if($count -ne $length){throw 'PUBLICATION_SCOPE_SHORT_OR_LONG'}
        $sha=[Security.Cryptography.SHA256]::Create()
        try {$digest=[Convert]::ToHexString($sha.ComputeHash($scopeBytes,0,$count)).ToLowerInvariant()}
        finally {$sha.Dispose()}
        if($digest -cne $ScopeSha256){throw 'PUBLICATION_SCOPE_SHA'}
    } finally {$scopeFile.Dispose()}
    try{
        $data=[CC02ProbeV21Publication]::Work('PUBLISH',[ref]$receipt)
        if($null -eq $receipt){
            [Console]::WriteLine(($data|ConvertTo-Json -Depth 4 -Compress))
            exit 2
        }
        $result=[ordered]@{schema='cc02-probe-v21-publication-result-v1';scopeSha=$ScopeSha256
            publisher='ordinary-owner-elevated';result=$data;receiptObjectId=$receipt.objectId
            receiptPrepCalls=$receipt.prepCalls;receiptPrepReadBytes=$receipt.prepReadBytes}
        $value=$result|ConvertTo-Json -Depth 6 -Compress
        $raw=[Text.UTF8Encoding]::new($false,$true).GetBytes($value+[char]10)
        $receipt.Seal($raw)
        [Console]::WriteLine($value)
    }finally{if($null -ne $receipt){$receipt.Dispose()}}
    if($data.state -ne 'PUBLISHED'){exit 2}
} else {
    $mode=if($InspectPublished){'INSPECT'}else{'PREFLIGHT'}
    $data=[CC02ProbeV21Publication]::Work($mode,[ref]$receipt)
    $data|ConvertTo-Json -Depth 4 -Compress
    if($data.state -notin @('PREFLIGHT_PASS','ORDINARY_READBACK_PASS')){exit 2}
}
