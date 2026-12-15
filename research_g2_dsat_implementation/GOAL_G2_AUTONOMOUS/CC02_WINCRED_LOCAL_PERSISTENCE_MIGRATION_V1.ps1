#requires -Version 7.0
[CmdletBinding(DefaultParameterSetName='Execution')]
param(
    [Parameter(Mandatory,ParameterSetName='Execution')]
    [ValidatePattern('\A[0-9a-f]{32}\z')][string]$EvidenceId,
    [Parameter(Mandatory,ParameterSetName='Execution')]
    [ValidatePattern('\A[0-9a-f]{64}\z')][string]$ScopeSha256,
    [Parameter(Mandatory,ParameterSetName='Fixture')][switch]$Fixture
)

Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
if($PWD.Path -cne $root -or $PSScriptRoot -cne $root -or -not $IsWindows -or -not [Environment]::Is64BitProcess){
    throw 'ROOT_OR_PLATFORM_SCOPE'
}
$code=@'
using System;
using System.Runtime.InteropServices;

public static class CC02LocalPersistence {
    const string Target = "G2/CC02/Descriptor/G2CC02SlotV1";
    const uint Generic = 1, LocalMachine = 2, Enterprise = 3;
    const uint PreserveCredentialBlob = 1;

    [StructLayout(LayoutKind.Sequential)]
    struct CredentialW {
        public uint Flags, Type;
        public IntPtr Target, Comment;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastWritten;
        public uint BlobSize;
        public IntPtr Blob;
        public uint Persist, AttributeCount;
        public IntPtr Attributes, Alias, UserName;
    }

    [DllImport("advapi32.dll", CharSet=CharSet.Unicode, ExactSpelling=true, SetLastError=true)]
    static extern bool CredReadW(string target,uint type,uint flags,out IntPtr record);
    [DllImport("advapi32.dll", CharSet=CharSet.Unicode, ExactSpelling=true, SetLastError=true)]
    static extern bool CredWriteW(ref CredentialW credential,uint flags);
    [DllImport("advapi32.dll", ExactSpelling=true)]
    static extern void CredFree(IntPtr record);

    public sealed class Receipt {
        public string state="PENDING";
        public long beforePersistence=-1, afterPersistence=-1;
        public int metadataReadCalls, writeCalls, freeCalls;
        public int? nativeStatus;
        public bool targetAndUserVerified, preserveBlobRequested;
        public bool secretBodyRead;
        public int logonCalls;
    }

    static bool Match(IntPtr p,string wanted,bool ignoreCase) {
        if(p==IntPtr.Zero) return false;
        for(int i=0;i<wanted.Length;i++) {
            char c=(char)(ushort)Marshal.ReadInt16(p,i*2);
            if(c=='\0') return false;
            char v=wanted[i];
            if(ignoreCase){c=char.ToUpperInvariant(c);v=char.ToUpperInvariant(v);}
            if(c!=v)return false;
        }
        return Marshal.ReadInt16(p,wanted.Length*2)==0;
    }
    static bool Empty(IntPtr p) => p==IntPtr.Zero || Marshal.ReadInt16(p,0)==0;
    static string BindingFailure(CredentialW w,string user) {
        if(w.Flags!=0 || w.Type!=Generic) return "CREDENTIAL_TYPE_OR_FLAGS_MISMATCH";
        if(!Match(w.Target,Target,false)) return "TARGET_MISMATCH";
        if(!Match(w.UserName,user,true)) return "USER_MISMATCH";
        if(w.AttributeCount!=0 || !Empty(w.Comment) || !Empty(w.Alias)) return "EXTRA_METADATA_MISMATCH";
        // Do not dereference Blob. Only validate its container against Runner V8.
        if(w.Blob==IntPtr.Zero || w.BlobSize==0 || w.BlobSize>1024 || (w.BlobSize&1)!=0)
            return "CREDENTIAL_CONTAINER_MISMATCH";
        return null;
    }
    static CredentialW LocalForm(CredentialW prior) {
        prior.Persist=LocalMachine;
        prior.BlobSize=0;
        prior.Blob=IntPtr.Zero;
        return prior;
    }
    public static void CheckFixture() {
        if(Marshal.SizeOf<CredentialW>()!=80 || Marshal.OffsetOf<CredentialW>("Blob").ToInt32()!=40 ||
            Marshal.OffsetOf<CredentialW>("Persist").ToInt32()!=48)
            throw new InvalidOperationException("CREDENTIAL_LAYOUT");
        // Sentinel pointers are values only. This fixture calls no OS storage APIs.
        var original=new CredentialW {
            Target=new IntPtr(11),UserName=new IntPtr(12),Type=Generic,
            Persist=Enterprise,Blob=new IntPtr(13),BlobSize=24
        };
        var updated=LocalForm(original);
        if(updated.Persist!=LocalMachine||updated.BlobSize!=0||updated.Blob!=IntPtr.Zero||
           updated.Target!=original.Target||updated.UserName!=original.UserName||updated.Type!=original.Type||
           original.Persist!=Enterprise||original.BlobSize!=24)
            throw new InvalidOperationException("LOCAL_FORM_DIFF");
    }
    static void Free(Receipt r,IntPtr p) {
        if(p==IntPtr.Zero)return;
        r.freeCalls++;
        CredFree(p);
    }

    public static Receipt Migrate() {
        CheckFixture();
        var r=new Receipt();
        string user=Environment.MachineName+@"\G2CC02SlotV1";
        IntPtr first=IntPtr.Zero,second=IntPtr.Zero;
        try {
            r.metadataReadCalls++;
            bool ok=CredReadW(Target,Generic,0,out first);
            if(!ok){r.nativeStatus=Marshal.GetLastWin32Error();r.state="INITIAL_READ_REJECTED";return r;}
            if(first==IntPtr.Zero){r.state="INITIAL_RECORD_MISSING";return r;}
            var before=Marshal.PtrToStructure<CredentialW>(first);
            r.beforePersistence=before.Persist;
            string mismatch=BindingFailure(before,user);
            if(mismatch!=null){r.state=mismatch;return r;}
            r.targetAndUserVerified=true;
            if(before.Persist==LocalMachine){
                r.afterPersistence=LocalMachine;
                r.state="ALREADY_LOCAL";
                return r;
            }
            if(before.Persist!=Enterprise){r.state="UNEXPECTED_PRIOR_PERSISTENCE";return r;}

            var request=LocalForm(before);
            r.preserveBlobRequested=true;
            r.writeCalls++;
            ok=CredWriteW(ref request,PreserveCredentialBlob);
            if(!ok){r.nativeStatus=Marshal.GetLastWin32Error();r.state="PERSISTENCE_WRITE_REJECTED";return r;}

            r.metadataReadCalls++;
            ok=CredReadW(Target,Generic,0,out second);
            if(!ok){r.nativeStatus=Marshal.GetLastWin32Error();r.state="POST_WRITE_READ_UNKNOWN";return r;}
            if(second==IntPtr.Zero){r.state="POST_WRITE_RECORD_UNKNOWN";return r;}
            var after=Marshal.PtrToStructure<CredentialW>(second);
            r.afterPersistence=after.Persist;
            mismatch=BindingFailure(after,user);
            if(mismatch!=null||after.Persist!=LocalMachine){r.state="POST_WRITE_BINDING_UNVERIFIED";return r;}
            r.state="LOCAL_PERSISTENCE_VERIFIED";
            return r;
        } finally {
            Free(r,second);
            Free(r,first);
        }
    }
}
'@
Add-Type -TypeDefinition $code -ErrorAction Stop
if($Fixture){
    [CC02LocalPersistence]::CheckFixture()
    [ordered]@{state='FIXTURE_PASS';win64Layout=80;targetPreserved=$true;userPreserved=$true;blobPointerNullInWrite=$true;actualReads=0;actualWrites=0;logonCalls=0}|ConvertTo-Json -Compress
    exit 0
}

$me=[Security.Principal.WindowsIdentity]::GetCurrent()
try {
    if($me.User.Value -cne 'S-1-5-21-3999791725-3004789629-844009965-1001' -or
       ([Security.Principal.WindowsPrincipal]::new($me)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){
        throw 'MIGRATION_ORDINARY_OWNER'
    }
} finally { $me.Dispose() }

$approvalPath=Join-Path $root "CC02_WINCRED_V5_$EvidenceId.approval.json"
$policyPath=Join-Path $root 'CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V5.md'
if((Get-Item -LiteralPath $approvalPath).Length -gt 4096 -or
   (Get-FileHash -LiteralPath $policyPath).Hash.ToLowerInvariant() -cne $ScopeSha256){throw 'MIGRATION_SCOPE'}
$a=Get-Content -LiteralPath $approvalPath -Raw|ConvertFrom-Json -AsHashtable
if($a.schema -cne 'cc02-wincred-v5-approval-v1' -or $a.field -cne 'CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_RUN_V5' -or
   $a.decision -cne 'APPROVE' -or $a.id -cne $EvidenceId -or $a.scopeSha -cne $ScopeSha256 -or
   $a.logonLimit -ne 1 -or $a.credentialPersistenceWriteLimit -ne 1){throw 'MIGRATION_APPROVAL'}

$outPath=Join-Path $root "CC02_WINCRED_V5_$EvidenceId.migration.json"
$receipt=[IO.FileStream]::new($outPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read,1,[IO.FileOptions]::WriteThrough)
try {
    $r=[CC02LocalPersistence]::Migrate()
    $final=[ordered]@{schema='cc02-wincred-v5-local-persistence-v1';id=$EvidenceId;scopeSha=$ScopeSha256
        target='G2/CC02/Descriptor/G2CC02SlotV1';state=$r.state
        beforePersistence=$r.beforePersistence;afterPersistence=$r.afterPersistence
        metadataReadCalls=$r.metadataReadCalls;writeCalls=$r.writeCalls;freeCalls=$r.freeCalls
        nativeStatus=$r.nativeStatus;targetAndUserVerified=$r.targetAndUserVerified
        preserveBlobRequested=$r.preserveBlobRequested;secretBodyRead=$r.secretBodyRead;logonCalls=$r.logonCalls}
    $j=$final|ConvertTo-Json -Depth 4 -Compress
    $wire=[Text.UTF8Encoding]::new($false,$true).GetBytes($j+[char]10)
    if($wire.Length -gt 4096){throw 'MIGRATION_RECEIPT_SIZE'}
    $receipt.Write($wire,0,$wire.Length)
    $receipt.Flush($true)
    [Console]::WriteLine($j)
} finally { $receipt.Dispose() }
if($r.state -notin @('ALREADY_LOCAL','LOCAL_PERSISTENCE_VERIFIED')){exit 2}
