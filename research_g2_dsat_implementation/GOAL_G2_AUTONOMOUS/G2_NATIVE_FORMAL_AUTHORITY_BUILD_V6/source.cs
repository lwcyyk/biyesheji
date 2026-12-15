using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using System.Threading;

// Standard Win32 birth-Job authority. Runs in the already verified host.
public static class G2FormalNativeAuthorityV6 {
 const string CodeRoot=@"D:\G2-CC02-FormalHostCode-V1";
 const string Image=CodeRoot+@"\g2_native_outer_entry_v18.exe";
 static string Control,ManifestPath,ExpectedManifestId;static ulong ExpectedManifestBytes;static Admission ActiveAdmission;
 const string HostImage=@"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe";
 const string Owner="S-1-5-21-3999791725-3004789629-844009965-1001";
 const uint QueryWait=0x101000,JobQueryWait=0x100004;
 const int RawCap=8192;
 const string PrivateSD="O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FR;;;"+Owner+")";
 static readonly object Gate=new object();
 static int Attempted,SealAttempted;
 static int PrefixCallsAtSeal=-1;static string PrefixPhysicalPath;static Exception ProjectionFailure;
 static bool Tail,CreatedKnown,CreateReturned,ResumeIssued,Stopped;
 static long Epoch;
 static PI Created;
 static IntPtr Y,RootFile,Directory,ParentGrant,JobGrant,InputRead,InputWrite,Descriptor;
 static bool AttributesReady;
 static IntPtr Attributes,Environment,InheritedBuffer,JobsBuffer;
 static readonly List<Slot> Handles=new List<Slot>(80);
 static readonly List<Call> Calls=new List<Call>(768);
 static Exception OriginalFailure;
 static readonly List<Lease> Leases=new List<Lease>(37);
 static int PeakKnown;
 static bool PreloadFinished;
 static readonly RawLane[] Lanes={new RawLane(),new RawLane()};
 public static Result LastResult {get;private set;}
 public const string BuildId="G2-FORMAL-NATIVE-AUTHORITY-V6-20261129";
 public sealed class Call {public string Api;public bool Tail;public int Read,Write;public ulong Returned;public int Error;}
 public sealed class Slot {public IntPtr Value;public string Kind;public bool Issued,Closed;}
 public sealed class Result {
  public string RawProcessSlot,RawThreadSlot;public uint RawPidSlot,RawTidSlot;
  public string State="UNKNOWN",Issue,IssueCode,RootCreated,RootExited,RootImage,ManifestSha,RootFileId,EntrySourceSha;
  public uint HostPid,RootPid,Exit;public string HostCreated;
  public string AuthoritativeEpochQpc,QpcFrequency;
  public uint RootPrimaryType,RootElevation;public string RootUserSid;
  public bool CreateIssued,CreateReturned,ResumeIssued,OriginalTerminal,OriginalsReleased,Retained,ReceiptCloseReturned;
  public bool BirthJobAttributeSubmitted,RootMemberBeforeResume,HostInJob,PrivilegeRestored;
  public string YSubmitted,YObservedBeforeRoot,YObservedBeforeResume,YFinalAccounting;
  public uint YTotal,YActive;public ulong PreResumePeakWorking,PreResumePeakCommit,LifecyclePeakWorking,LifecyclePeakCommit;
  public ulong MinimumWS,MaximumWS;public uint WSFlags;
  public int WorkCalls,TailCalls,ReadRequests,WriteRequests;
  public string[] RawPaths,RawIds,RawSha;public int[] RawBytes;public bool[] RawEof;
  public Call[] NativeCalls;public int KnownHandles;public string CountersScope="explicit authority calls; CLR/PSRP internals remain separate";
  public bool OriginalExceptionRetained,ReceiptReadback;public string PrefixReceiptSha,PrefixReceiptId;
  public int FormalNativeStarts=0,CredentialReads=0,AutomaticRetries=0;public bool EntryClaimWriteReturned,EntryClaimFlushReturned;public string FormalNativeStartEvidence="NO_ROOT_RESUME";
  public Lease[] PreloadLeases;public int PreloadCompleteCallIndex,RootCreateCallIndex,PeakKnownHandles;
  public bool PreloadCompleted,PreloadRecheckedAfterTerminal,SourceLeaseClosesReturned;
  public string SourceLeaseScope="FIXED_ROOT_S_PROVIDER_INTERVAL; authority/CLR/PSRP and P/H/L/W separate";
 }

 public sealed class Lease {public string Path,Identity,ExpectedSha;public ulong Bytes;public bool Directory,FinalIdentityMatched,CloseReturned;public int OpenCallIndex,FinalCallIndex,WriteProbeError=-1;internal IntPtr Handle;}

 public sealed class Binding {public string Path,Id,Sha;public ulong Bytes;}
 public sealed class Admission {
  public bool Approved,FullG4,FullBH,AllR1R8,RemainingOneAttempt,AllOwnersPriced;
  public string ControlRoot,ControlId,InputDirectoryId,ManifestSha,ManifestId,RootId,EntrySourceSha;
  public ulong ManifestBytes,RootBytes;public long AuthoritativeEpoch;public Binding[] FinalDocuments;
 }
 static bool ValidId(string value){if(value==null||value.Length!=48||value==new string('0',48))return false;foreach(char c in value)if(!((c>='0'&&c<='9')||(c>='a'&&c<='f')))return false;return true;}
 static string InputRoot(string control){return control.Substring(0,control.Length-5);}
 public static string ValidateAdmission(Admission a){
  Need(a!=null,"FORMAL_ADMISSION_REQUIRED");Need(a.Approved&&a.FullG4&&a.FullBH&&a.AllR1R8&&a.RemainingOneAttempt&&a.AllOwnersPriced,"FORMAL_QUALIFICATION_OR_AUTHORITY_PENDING");
  const string prefix=@"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_NATIVE_FORMAL_ATTEMPT_";
  Need(a.ControlRoot!=null&&a.ControlRoot.StartsWith(prefix,StringComparison.Ordinal)&&a.ControlRoot.EndsWith("_ROOT",StringComparison.Ordinal),"FORMAL_CONTROL_ROOT_SCOPE");
  string ordinal=a.ControlRoot.Substring(prefix.Length,a.ControlRoot.Length-prefix.Length-5);Need(ordinal.Length>0&&ordinal.Length<=6,"FORMAL_CONTROL_ORDINAL");foreach(char c in ordinal)Need(c>='0'&&c<='9',"FORMAL_CONTROL_ORDINAL");
  Need(System.IO.Path.GetFullPath(a.ControlRoot)==a.ControlRoot,"FORMAL_CONTROL_CANONICAL");
  Need(ValidId(a.ControlId)&&ValidId(a.InputDirectoryId)&&ValidId(a.ManifestId)&&ValidId(a.RootId)&&ValidSha(a.ManifestSha)&&ValidSha(a.EntrySourceSha),"FORMAL_SOURCE_BINDINGS_PENDING");
  Need(a.ManifestBytes>0&&a.ManifestBytes<=32768&&a.RootBytes==224768UL&&a.AuthoritativeEpoch>0,"FORMAL_INPUT_DIMENSIONS");
  Need(a.FinalDocuments!=null&&a.FinalDocuments.Length==3,"FINAL_DOCUMENT_VECTOR");string[] names={"joint_proof.json","runtime_certificate.json","capacity_certificate.json"};var ids=new HashSet<string>(StringComparer.Ordinal);
  for(int i=0;i<3;i++){Binding b=a.FinalDocuments[i];Need(b!=null&&b.Path==System.IO.Path.Combine(InputRoot(a.ControlRoot),names[i])&&ValidId(b.Id)&&ValidSha(b.Sha)&&b.Bytes>0&&b.Bytes<=65536,"FINAL_DOCUMENT_BINDING");Need(ids.Add(b.Id),"DUPLICATE_FINAL_DOCUMENT_ID");}
  Need(!ids.Contains(a.ManifestId),"DUPLICATE_MANIFEST_DOCUMENT_ID");return "SHAPES_AND_FLAGS_ONLY; PROTECTED_SOURCE_AND_RUNTIME_QUALIFICATION_STILL_REQUIRED";
 }
 static Admission FreezeAdmission(Admission a){
  Need(a!=null,"FORMAL_ADMISSION_REQUIRED");var b=new Admission();b.Approved=a.Approved;b.FullG4=a.FullG4;b.FullBH=a.FullBH;b.AllR1R8=a.AllR1R8;b.RemainingOneAttempt=a.RemainingOneAttempt;b.AllOwnersPriced=a.AllOwnersPriced;
  b.ControlRoot=a.ControlRoot;b.ControlId=a.ControlId;b.InputDirectoryId=a.InputDirectoryId;b.ManifestSha=a.ManifestSha;b.ManifestId=a.ManifestId;b.RootId=a.RootId;b.EntrySourceSha=a.EntrySourceSha;b.ManifestBytes=a.ManifestBytes;b.RootBytes=a.RootBytes;b.AuthoritativeEpoch=a.AuthoritativeEpoch;
  if(a.FinalDocuments!=null){Need(a.FinalDocuments.Length==3,"FINAL_DOCUMENT_VECTOR");b.FinalDocuments=new Binding[3];for(int i=0;i<3;i++){Binding x=a.FinalDocuments[i];if(x!=null)b.FinalDocuments[i]=new Binding{Path=x.Path,Id=x.Id,Sha=x.Sha,Bytes=x.Bytes};}}
  ValidateAdmission(b);return b;
 }
 public static int ReadExplicitCallCount(){lock(Gate){return Calls.Count;}}
 public static bool ReadAttempted(){return Attempted!=0;}
 sealed class LeaseSpec {internal string Path,Id,Sha;internal ulong Bytes;internal LeaseSpec(string path,string id,ulong bytes,string sha){Path=path;Id=id;Bytes=bytes;Sha=sha;}}

 static readonly LeaseSpec[] FixedFiles={
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\g2_native_supervisor_v21.exe",@"ea66413a664109316ab31b00000002000000000000000000",271360UL,@"79ded34145b7f83c726a85b5ffdf90217f50f58dc8ada8ee257e8f3e1b246d69"),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\python.exe",@"ea66413a664109314ca71b00000002000000000000000000",107312UL,@"50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\g2_native_job_zip_control_v12.py",@"ea66413a664109314cb01b00000002000000000000000000",98088UL,@"d8c82a1e4e9841e9a1087379ebd4c80bfdb8695d84cdf657a38e5e7e10fd23ea"),
 new LeaseSpec(@"C:\Windows\SYSTEM32\ntdll.dll",@"5eecea8decea5eb1e5592200000001000000000000000000",2575008UL,@"a0f81bf5c610c0ff0a550adc020a58446f214790c748057bb575042e972e6a34"),
 new LeaseSpec(@"C:\Windows\System32\KERNEL32.DLL",@"5eecea8decea5eb1cb532200000001000000000000000000",862016UL,@"970e5e15eed7d53c8b88e06ddc71884c31804f1cb5286abf01fbce39b7f0e29f"),
 new LeaseSpec(@"C:\Windows\System32\KERNELBASE.dll",@"5eecea8decea5eb1dd532200000001000000000000000000",4288152UL,@"9eb6768c3020992f8f616f7edfead6254dd6d4c6042d1468d790ec3004cb4bbc"),
 new LeaseSpec(@"C:\Windows\System32\ucrtbase.dll",@"5eecea8decea5eb1bb8f1b0000008f000000000000000000",1399656UL,@"dedb7611e1abc1ff3852dcac3d4c93a048d729e25b061973b9969f22698f14ca"),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\VCRUNTIME140.dll",@"ea66413a664109314fa71b00000002000000000000000000",124544UL,@"d5e4d9a3e835fa679450145d6a7d94e36573a509317111904d9b3712c30d9066"),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\python312.dll",@"ea66413a664109314ea71b00000002000000000000000000",6985520UL,@"2282a411081ddcb1a0ccac97b9bf9cdc1ab2b0d2976a7aeb5b3985096be92597"),
 new LeaseSpec(@"C:\Windows\System32\WS2_32.dll",@"5eecea8decea5eb17c6b2200000001000000000000000000",549392UL,@"d4dbce9799d1b6260b20c595f212496a0d3067428a0b5a1a9a33d325f6ca1a4b"),
 new LeaseSpec(@"C:\Windows\System32\RPCRT4.dll",@"5eecea8decea5eb1c75e2200000001000000000000000000",1182928UL,@"35fa5f92f985cba9b33bc5f17968211d84ebb910d639ba2db8f35596befca6a6"),
 new LeaseSpec(@"C:\Windows\System32\ADVAPI32.dll",@"5eecea8decea5eb11a422200000001000000000000000000",795272UL,@"85dcf04481d8362bc3b47b9a63db52d7ed9d5af90a28cf3532d9354e568d26a6"),
 new LeaseSpec(@"C:\Windows\System32\msvcrt.dll",@"5eecea8decea5eb1b36d1b00000045000000000000000000",716104UL,@"fc1447db4e4814cbcb002179a8003a41f383fc417879f628727043cab8c25093"),
 new LeaseSpec(@"C:\Windows\System32\sechost.dll",@"5eecea8decea5eb1bb5f2200000001000000000000000000",716136UL,@"bfba167e580dd8ceecc0ebf6087fc6dfac4e3a0d5fe53494ae26e7313df00878"),
 new LeaseSpec(@"C:\Windows\SYSTEM32\VERSION.dll",@"5eecea8decea5eb1a3da0000000001000000000000000000",55192UL,@"cea99f212af557a9613150c5509631403ed0f05f5d9a06ac42039bd59b40e39a"),
 new LeaseSpec(@"C:\Windows\SYSTEM32\bcrypt.dll",@"5eecea8decea5eb138442200000001000000000000000000",195128UL,@"fb658b74aea2fc655d86e6f567c69e251a527c413a750d3952a7830fc715b446"),
 new LeaseSpec(@"C:\Windows\System32\bcryptprimitives.dll",@"5eecea8decea5eb13c442200000001000000000000000000",732784UL,@"6876433316c874bc44e2bac7e344a598e3ea374c2aa060def153ed5a2f09364e"),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\python3.dll",@"ea66413a664109314da71b00000002000000000000000000",71984UL,@"bf0a2f67a2d314fe09b50c1e6e074ed207735552241546a7268f5986ab669206"),
 new LeaseSpec(@"C:\Windows\SYSTEM32\apphelp.dll",@"5eecea8decea5eb16e422200000001000000000000000000",678520UL,@"055a5f86aae369ab44d0deebac7cc2104b4ab328718f3c028625bd63984cba32"),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\stdlib.zip",@"ea66413a6641093150a71b00000002000000000000000000",410527UL,@"002cb3205697f247004dd442834b7686a78a989e2c561c8e764af4b914ef2e26"),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\g2_platform_abi_935353e17715ad15_rx.cp312-win_amd64.pyd",@"ea66413a66410931758e1b00000002000000000000000000",28160UL,@"935353e17715ad15c08f6335a5ce3a6beb36a5822aa5dd7335176e9e7f91a0ca"),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\python312._pth",@"ea66413a6641093152a71b00000002000000000000000000",18UL,@"cd36e5edce970f0f985033e9bc13504e3d012b04dbdf4602b4ad30a698fdbeb1"),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\DLLs\_queue.pyd",@"ea66413a6641093151a71b00000002000000000000000000",36144UL,@"3010ede3eb1ac41a10020589bd42e52af0de8e1c1f0127f497f3118e7c2787c2"),
 new LeaseSpec(@"D:\毕业设计\research_g2_dsat_implementation\2026-11-18_r61\R61_CC01_DECISION_RECORD.json",@"ea66413a66410931e5381b00000002000000000000000000",8792UL,@"073acf19fef7ea98ae655cb0ff191597bdeddb13fce8c3bafda92b22eefe9824"),
 new LeaseSpec(@"C:\Users\a1887\.codex\attachments\2ef5dfc9-9c38-4ebf-8dab-cc4d78d7f0eb\已粘贴的文本.txt",@"5eecea8decea5eb1d1610a00000044000000000000000000",24555UL,@"866c30950d8f97577c036d7a7911d94ed8b74d9e9694c0b75ff14b1e89abf607"),
};
static readonly LeaseSpec[] FixedDirectories={
 new LeaseSpec(@"D:\",@"ea66413a6641093105000000000005000000000000000000",0UL,null),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1",@"ea66413a66410931fc8a1b00000002000000000000000000",0UL,null),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1",@"ea66413a664109314aa71b00000002000000000000000000",0UL,null),
 new LeaseSpec(@"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\DLLs",@"ea66413a664109314ba71b00000002000000000000000000",0UL,null),
 new LeaseSpec(@"C:\",@"5eecea8decea5eb105000000000005000000000000000000",0UL,null),
 new LeaseSpec(@"C:\Windows",@"5eecea8decea5eb1db030000000001000000000000000000",0UL,null),
 new LeaseSpec(@"C:\Windows\System32",@"5eecea8decea5eb1100c0000000001000000000000000000",0UL,null)
};

 sealed class RawLane {internal IntPtr Guard,Writer;internal OV Lock;internal bool Locked;internal string Path,Id;}
 [StructLayout(LayoutKind.Sequential)] struct SA {internal int Size;internal IntPtr SD;[MarshalAs(UnmanagedType.Bool)]internal bool Inherit;}
 [StructLayout(LayoutKind.Sequential)] struct PI {internal IntPtr Process,Thread;internal uint Pid,Tid;}
 [StructLayout(LayoutKind.Sequential)] struct SI {
  internal int Size;internal IntPtr Reserved,Desktop,Title;internal uint X,Y,XS,YS,XC,YC,Fill,Flags;
  internal ushort Show,ReservedCount;internal IntPtr ReservedBytes,Input,Output,Error;
 }
 [StructLayout(LayoutKind.Sequential)] struct SIX {internal SI Base;internal IntPtr Attributes;}
 [StructLayout(LayoutKind.Sequential)] struct Basic {
  internal long ProcessTime,JobTime;internal uint Flags;internal UIntPtr Minimum,Maximum;internal uint Active;
  internal UIntPtr Affinity;internal uint Priority,Scheduling;
 }
 [StructLayout(LayoutKind.Sequential)] struct IOC {internal ulong RO,WO,OO,RB,WB,OB;}
 [StructLayout(LayoutKind.Sequential)] struct Limits {internal Basic Basic;internal IOC IO;internal UIntPtr Process,Job,PeakProcess,PeakJob;}
 [StructLayout(LayoutKind.Sequential)] struct Account {internal long U,K,PU,PK;internal uint Faults,Total,Active,Terminated;}
 [StructLayout(LayoutKind.Sequential)] struct Memory {internal uint Size,Faults;internal UIntPtr PeakWorking,Working,PeakPaged,Paged,PeakNonPaged,NonPaged,Commit,PeakCommit,Private;}
 [StructLayout(LayoutKind.Sequential,Pack=4)] struct Luid {internal uint Low;internal int High;}
 [StructLayout(LayoutKind.Sequential,Pack=4)] struct TP {internal uint Count;internal Luid Luid;internal uint Attributes;}
 [StructLayout(LayoutKind.Sequential)] struct OV {internal IntPtr Internal,InternalHigh;internal uint Low,High;internal IntPtr Event;}
 [DllImport("kernel32.dll",SetLastError=true)]static extern uint GetCurrentProcessId();
 [DllImport("kernel32.dll",SetLastError=true)]static extern uint GetProcessId(IntPtr h);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool GetProcessTimes(IntPtr h,out ulong a,out ulong b,out ulong c,out ulong d);
 [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)]static extern bool QueryFullProcessImageNameW(IntPtr h,uint f,StringBuilder s,ref uint n);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool IsProcessInJob(IntPtr h,IntPtr job,out bool member);
 [DllImport("advapi32.dll",SetLastError=true)]static extern bool OpenProcessToken(IntPtr h,uint access,out IntPtr token);
 [DllImport("advapi32.dll",SetLastError=true)]static extern bool GetTokenInformation(IntPtr h,int kind,out uint value,uint width,out uint used);
 [DllImport("advapi32.dll",CharSet=CharSet.Unicode,SetLastError=true)]static extern bool LookupPrivilegeValueW(string system,string name,out Luid luid);
 [DllImport("advapi32.dll",SetLastError=true)]static extern bool AdjustTokenPrivileges(IntPtr h,bool disable,ref TP next,uint size,out TP previous,out uint used);
 [DllImport("advapi32.dll",EntryPoint="AdjustTokenPrivileges",SetLastError=true)]static extern bool RestorePrivileges(IntPtr h,bool disable,ref TP previous,uint size,IntPtr a,IntPtr b);
 [DllImport("kernel32.dll")]static extern void SetLastError(uint error);
 [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)]static extern IntPtr CreateJobObjectW(IntPtr sa,string name);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool SetInformationJobObject(IntPtr h,int kind,ref Limits data,uint size);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool QueryInformationJobObject(IntPtr h,int kind,[Out]byte[] data,uint size,out uint used);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool TerminateJobObject(IntPtr h,uint exit);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool InitializeProcThreadAttributeList(IntPtr p,int count,uint flags,ref UIntPtr size);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool UpdateProcThreadAttribute(IntPtr p,uint flags,IntPtr key,IntPtr value,UIntPtr size,IntPtr previous,IntPtr returned);
 [DllImport("kernel32.dll")]static extern void DeleteProcThreadAttributeList(IntPtr p);
 [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)]static extern bool CreateProcessW(string image,StringBuilder command,IntPtr psa,IntPtr tsa,bool inherited,uint flags,IntPtr environment,string cwd,ref SIX si,ref PI result);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool DuplicateHandle(IntPtr sourceProcess,IntPtr source,IntPtr targetProcess,out IntPtr result,uint access,bool inherit,uint flags);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool CreatePipe(out IntPtr read,out IntPtr write,ref SA sa,uint size);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool SetHandleInformation(IntPtr h,uint mask,uint flags);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool SetProcessWorkingSetSizeEx(IntPtr h,UIntPtr min,UIntPtr max,uint flags);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool GetProcessWorkingSetSizeEx(IntPtr h,out UIntPtr min,out UIntPtr max,out uint flags);
 [DllImport("kernel32.dll",SetLastError=true)]static extern uint ResumeThread(IntPtr h);
 [DllImport("kernel32.dll",SetLastError=true)]static extern uint WaitForSingleObject(IntPtr h,uint millis);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool GetExitCodeProcess(IntPtr h,out uint code);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool K32GetProcessMemoryInfo(IntPtr h,ref Memory data,uint size);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool CloseHandle(IntPtr h);
 [DllImport("advapi32.dll",CharSet=CharSet.Unicode,SetLastError=true)]static extern bool ConvertStringSecurityDescriptorToSecurityDescriptorW(string text,uint revision,out IntPtr result,IntPtr used);
 [DllImport("kernel32.dll",SetLastError=true)]static extern IntPtr LocalFree(IntPtr p);
 [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)]static extern IntPtr CreateFileW(string path,uint access,uint share,ref SA sa,uint creation,uint flags,IntPtr template);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool GetFileInformationByHandleEx(IntPtr h,int kind,[Out]byte[] data,uint size);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool LockFileEx(IntPtr h,uint flags,uint zero,uint low,uint high,ref OV ov);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool UnlockFileEx(IntPtr h,uint zero,uint low,uint high,ref OV ov);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool FlushFileBuffers(IntPtr h);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool ReadFile(IntPtr h,[Out]byte[] data,uint count,out uint returned,IntPtr ov);
 [DllImport("kernel32.dll",SetLastError=true)]static extern bool WriteFile(IntPtr h,byte[] data,uint count,out uint returned,IntPtr ov);
 [DllImport("advapi32.dll",SetLastError=true)]static extern bool GetKernelObjectSecurity(IntPtr h,uint kind,[Out]byte[] data,uint size,out uint used);
 static IntPtr Self {get{return new IntPtr(-1);}}
 static void Need(bool ok,string code){if(!ok)throw new InvalidOperationException(code);}
 static string Dec(ulong n){return n.ToString(CultureInfo.InvariantCulture);}
 static string Hex(byte[] b){return BitConverter.ToString(b).Replace("-","").ToLowerInvariant();}
 static string FileIdText(byte[] b){Need(b.Length==24,"FILE_ID_RAW_WIDTH");var id=new byte[16];Buffer.BlockCopy(b,8,id,0,16);return BitConverter.ToUInt64(b,0).ToString("x16",CultureInfo.InvariantCulture)+Hex(id);}
 static string Digest(byte[] b){using(var h=SHA256.Create())return Hex(h.ComputeHash(b));}
 static bool ValidSha(string s){if(s==null||s.Length!=64)return false;foreach(char c in s)if(!((c>='0'&&c<='9')||(c>='a'&&c<='f')))return false;return true;}
 static int Begin(string api,int read,int write){
  Need(Calls.Count<768,"AUTHORITY_CALL_VECTOR");
  double age=(double)(Stopwatch.GetTimestamp()-Epoch)/Stopwatch.Frequency;
  Need(age<(Tail?120:90),"AUTHORITY_CHECKED_CUTOFF");
  int work=0,tail=0;foreach(Call c in Calls){if(c.Tail)tail++;else work++;}
  Need((Tail?tail<256:work<351),"AUTHORITY_PHASE_CALL_VECTOR");
  var row=new Call();row.Api=api;row.Tail=Tail;row.Read=read;row.Write=write;Calls.Add(row);return Calls.Count-1;
 }
 static bool B(string name,int read,int write,Func<bool> f){int i=Begin(name,read,write);bool ok=f();int error=Marshal.GetLastWin32Error();Calls[i].Returned=ok?1UL:0UL;Calls[i].Error=error;if(!ok)throw new Win32Exception(error,name);return true;}
 static uint U(string name,Func<uint> f){int i=Begin(name,0,0);uint n=f();int e=Marshal.GetLastWin32Error();Calls[i].Returned=n;Calls[i].Error=e;return n;}
 static void ClearLastErrorRecorded(){
  int n=Begin("SetLastError_clear_quota_status",0,0);SetLastError(0);Calls[n].Returned=0;Calls[n].Error=0;
 }
 static void ReleaseDescriptorRecorded(){
  if(Descriptor==IntPtr.Zero)return;
  int n=Begin("LocalFree_descriptor",0,0);IntPtr result=LocalFree(Descriptor);Calls[n].Returned=unchecked((ulong)result.ToInt64());Need(result==IntPtr.Zero,"DESCRIPTOR_FREE_RESULT");Descriptor=IntPtr.Zero;
 }
 static IntPtr Own(IntPtr h,string kind){Need(h!=IntPtr.Zero&&h!=new IntPtr(-1),"INVALID_RETURNED_"+kind);Need(Handles.Count<80,"AUTHORITY_HANDLE_VECTOR");var s=new Slot();s.Value=h;s.Kind=kind;Handles.Add(s);int live=0;foreach(Slot q in Handles)if(!q.Closed)live++;if(live>PeakKnown)PeakKnown=live;return h;}
 static void Close(IntPtr h){if(h==IntPtr.Zero)return;Slot found=null;for(int i=Handles.Count-1;i>=0;i--)if(Handles[i].Value==h&&!Handles[i].Closed){found=Handles[i];break;}Need(found!=null&&!found.Issued,"CLOSE_OWNERSHIP_OR_RESULT_UNKNOWN");found.Issued=true;B("CloseHandle",0,0,delegate{return CloseHandle(h);});found.Closed=true;foreach(Lease lease in Leases)if(lease.Handle==h&&!lease.CloseReturned)lease.CloseReturned=true;}
 static byte[] Job(int kind,int size){var b=new byte[size];uint used=0;B("QueryInformationJobObject",size,0,delegate{return QueryInformationJobObject(Y,kind,b,(uint)b.Length,out used);});Need(used==b.Length,"JOB_RETURN_WIDTH");return b;}
 static byte[] Info(IntPtr h,int kind,int size){var b=new byte[size];B("GetFileInformationByHandleEx",size,0,delegate{return GetFileInformationByHandleEx(h,kind,b,(uint)b.Length);});return b;}
 static byte[] Identity(IntPtr h,ulong size,bool directory){var id=Info(h,18,24);var standard=Info(h,1,24);var attributes=Info(h,9,8);Need(BitConverter.ToUInt64(standard,8)==size&&(standard[21]!=0)==directory&&(BitConverter.ToUInt32(attributes,0)&0x400)==0,"FILE_ID_SIZE_OR_REPARSE");return id;}
 static bool Sid(byte[] b,int offset,string wanted){if(offset<0||offset>b.Length-8||b[offset]!=1)return false;int count=b[offset+1];if(count>15||offset+8+4*count>b.Length)return false;ulong authority=0;for(int i=2;i<8;i++)authority=(authority<<8)|b[offset+i];string text="S-1-"+authority.ToString(CultureInfo.InvariantCulture);for(int i=0;i<count;i++)text+="-"+BitConverter.ToUInt32(b,offset+8+4*i).ToString(CultureInfo.InvariantCulture);return text==wanted;}
 static void PrivateObject(IntPtr h,bool code){
  var sd=new byte[4096];uint used=0;B("GetKernelObjectSecurity",4096,0,delegate{return GetKernelObjectSecurity(h,7,sd,(uint)sd.Length,out used);});
  Need(used>=20&&used<=sd.Length&&(BitConverter.ToUInt16(sd,2)&0x9004)==0x9004&&Sid(sd,(int)BitConverter.ToUInt32(sd,4),"S-1-5-32-544"),"PRIVATE_OWNER_CONTROL");
  int p=(int)BitConverter.ToUInt32(sd,16);Need(p>=20&&p+8<=used,"PRIVATE_ACL_OFFSET");int count=BitConverter.ToUInt16(sd,p+4);Need(count==4,"PRIVATE_ACE_COUNT");p+=8;
  var masks=new Dictionary<string,uint>();masks["S-1-5-18"]=0x1f01ff;masks["S-1-5-32-544"]=0x1f01ff;masks["S-1-3-4"]=0x20000;masks[Owner]=code?0x1200a9u:0x120089u;
  for(int i=0;i<count;i++){Need(p+8<=used&&sd[p]==0,"PRIVATE_ACE_TYPE");int n=BitConverter.ToUInt16(sd,p+2);Need(n>=16&&p+n<=used,"PRIVATE_ACE_WIDTH");string match=null;foreach(var pair in masks)if(Sid(sd,p+8,pair.Key)&&BitConverter.ToUInt32(sd,p+4)==pair.Value){match=pair.Key;break;}Need(match!=null,"PRIVATE_ACE_MASK");masks.Remove(match);p+=n;}
  Need(masks.Count==0,"PRIVATE_ACL_EXACT");
 }
 static IntPtr Open(string path,uint access,uint share,uint create,uint flags,bool inherit,string kind){var sa=new SA();sa.Size=Marshal.SizeOf(typeof(SA));sa.SD=create==1?Descriptor:IntPtr.Zero;sa.Inherit=inherit;int n=Begin("CreateFileW",0,0);IntPtr h=CreateFileW(path,access,share,ref sa,create,flags,IntPtr.Zero);int e=Marshal.GetLastWin32Error();Calls[n].Returned=unchecked((ulong)h.ToInt64());Calls[n].Error=e;return Own(h,kind);}
 static Memory Peak(IntPtr h){var p=new Memory();p.Size=(uint)Marshal.SizeOf(typeof(Memory));B("K32GetProcessMemoryInfo",80,0,delegate{return K32GetProcessMemoryInfo(h,ref p,p.Size);});return p;}
 static void VerifyHost(Result r){
  r.HostPid=U("GetCurrentProcessId",delegate{return GetCurrentProcessId();});Need(r.HostPid==14132,"FROZEN_AUTHORITY_PID");ulong born=0,ended=0,k=0,u=0;
  B("GetProcessTimes_host",32,0,delegate{return GetProcessTimes(Self,out born,out ended,out k,out u);});r.HostCreated=Dec(born);Need(r.HostCreated=="134401493420937842"&&ended==0,"FROZEN_AUTHORITY_CREATED");
  var image=new StringBuilder(512);uint count=512;B("QueryFullProcessImageNameW_host",1024,0,delegate{return QueryFullProcessImageNameW(Self,0,image,ref count);});Need(count<512&&String.Equals(image.ToString(),HostImage,StringComparison.OrdinalIgnoreCase),"FROZEN_AUTHORITY_IMAGE");
  bool member=false;B("IsProcessInJob_host",4,0,delegate{return IsProcessInJob(Self,IntPtr.Zero,out member);});r.HostInJob=member;Need(!member,"EXISTING_AUTHORITY_JOB_FREE");
  IntPtr token=IntPtr.Zero;B("OpenProcessToken_host",0,0,delegate{return OpenProcessToken(Self,8,out token);});Own(token,"host_primary_query");uint type=0,elevated=0,used=0;
  B("GetTokenInformation_type",4,0,delegate{return GetTokenInformation(token,8,out type,4,out used);});Need(type==1&&used==4,"AUTHORITY_PRIMARY");
  B("GetTokenInformation_elevation",4,0,delegate{return GetTokenInformation(token,20,out elevated,4,out used);});Need(elevated==1&&used==4,"AUTHORITY_ELEVATED");
  using(var id=new WindowsIdentity(token))Need(id.User.Value==Owner,"AUTHORITY_OWNER");Close(token);
 }
 static void MakeY(Result r){
  int n=Begin("CreateJobObjectW",0,0);Y=CreateJobObjectW(IntPtr.Zero,null);Calls[n].Returned=unchecked((ulong)Y.ToInt64());Calls[n].Error=Marshal.GetLastWin32Error();Own(Y,"full_Y_authority");
  IntPtr token=IntPtr.Zero;B("OpenProcessToken_quota",0,0,delegate{return OpenProcessToken(Self,0x28,out token);});Own(token,"quota_token");
  TP next=new TP(),previous=new TP();next.Count=1;next.Attributes=2;uint used=0;bool changed=false;
  try{
   B("LookupPrivilegeValueW",8,0,delegate{return LookupPrivilegeValueW(null,"SeIncreaseBasePriorityPrivilege",out next.Luid);});
   ClearLastErrorRecorded();B("AdjustTokenPrivileges_enable",16,0,delegate{return AdjustTokenPrivileges(token,false,ref next,16,out previous,out used);});Need(Marshal.GetLastWin32Error()==0,"QUOTA_PRIVILEGE_ASSIGNED");changed=true;
   var limits=new Limits();limits.Basic.Flags=0x309;limits.Basic.Active=6;limits.Basic.Minimum=(UIntPtr)204800;limits.Basic.Maximum=(UIntPtr)67108864;limits.Process=(UIntPtr)134217728;limits.Job=(UIntPtr)805306368;
   var bytes=new byte[144];IntPtr temporary=Marshal.AllocHGlobal(144);try{Marshal.StructureToPtr(limits,temporary,false);Marshal.Copy(temporary,bytes,0,144);}finally{Marshal.FreeHGlobal(temporary);}r.YSubmitted=Hex(bytes);
   B("SetInformationJobObject_Y",0,0,delegate{return SetInformationJobObject(Y,9,ref limits,144);});r.YObservedBeforeRoot=Hex(Job(9,144));CheckLimits(Job(9,144));
  }finally{if(changed){ClearLastErrorRecorded();B("AdjustTokenPrivileges_restore",0,0,delegate{return RestorePrivileges(token,false,ref previous,0,IntPtr.Zero,IntPtr.Zero);});Need(Marshal.GetLastWin32Error()==0,"QUOTA_PRIVILEGE_RESTORE_STATUS");r.PrivilegeRestored=true;}Close(token);}
 }
 static void CheckLimits(byte[] b){Need(BitConverter.ToUInt32(b,16)==0x309&&BitConverter.ToUInt64(b,24)==204800&&BitConverter.ToUInt64(b,32)==67108864&&BitConverter.ToUInt32(b,40)==6&&BitConverter.ToUInt64(b,112)==134217728&&BitConverter.ToUInt64(b,120)==805306368,"Y_ENABLED_FIELDS");}
 static void Grant(IntPtr source,uint access,ref IntPtr target,string kind){IntPtr value=IntPtr.Zero;B("DuplicateHandle_query_grant",0,0,delegate{return DuplicateHandle(Self,source,Self,out value,access,true,0);});target=Own(value,kind);}
 static void CreateRaw(RawLane lane,string leaf){
  lane.Path=Path.Combine(Control,leaf);lane.Guard=Open(lane.Path,0xc0020080,3,1,0x200000,false,"raw_guard");lane.Id=FileIdText(Identity(lane.Guard,0,false));PrivateObject(lane.Guard,false);
  lane.Lock.Low=RawCap;B("LockFileEx_raw_cap",0,0,delegate{return LockFileEx(lane.Guard,3,0,1,0,ref lane.Lock);});lane.Locked=true;
  lane.Writer=Open(lane.Path,0x100084,3,3,0x200000,true,"raw_append_writer");Need(FileIdText(Info(lane.Writer,18,24))==lane.Id,"RAW_APPEND_SAME_OBJECT");
 }

 static void AddLease(LeaseSpec spec,bool directory,bool probe){
  Need(Leases.Count<37,"FIXED_LEASE_VECTOR");var lease=new Lease();lease.Path=spec.Path;lease.Bytes=spec.Bytes;lease.Directory=directory;lease.ExpectedSha=spec.Sha;lease.OpenCallIndex=Calls.Count;
  IntPtr h=Open(spec.Path,directory?0x120081u:0x120089u,directory?3u:1u,3,directory?0x02200000u:0x00200000u,false,"preload_source_lease");lease.Handle=h;Leases.Add(lease);
  if(directory){byte[] standard=Info(h,1,24);lease.Bytes=BitConverter.ToUInt64(standard,8);}
  lease.Identity=FileIdText(Identity(h,lease.Bytes,directory));Need(lease.Identity==spec.Id,"PRELOAD_FROZEN_PHYSICAL_ID");
  if(probe){var sa=new SA();sa.Size=Marshal.SizeOf(typeof(SA));int index=Begin("CreateFileW_preload_write_probe",0,0);IntPtr attempted=CreateFileW(spec.Path,0x40000000,3,ref sa,3,0x200000,IntPtr.Zero);int error=Marshal.GetLastWin32Error();Calls[index].Returned=unchecked((ulong)attempted.ToInt64());Calls[index].Error=error;lease.WriteProbeError=error;if(attempted!=IntPtr.Zero&&attempted!=new IntPtr(-1)){Own(attempted,"unexpected_preload_write_open");Close(attempted);throw new InvalidOperationException("PRELOAD_WRITE_EXCLUSION_FAILED");}Need(error==32,"PRELOAD_WRITE_PROBE_UNKNOWN");}
 }
 static void PreloadSources(Result r,string manifestSha){
  foreach(LeaseSpec d in FixedDirectories)AddLease(d,true,false);
  foreach(LeaseSpec f in FixedFiles)AddLease(f,false,f.Path.EndsWith("R61_CC01_DECISION_RECORD.json",StringComparison.OrdinalIgnoreCase)||f.Path.EndsWith("已粘贴的文本.txt",StringComparison.OrdinalIgnoreCase)||f.Path.EndsWith("g2_native_supervisor_v21.exe",StringComparison.OrdinalIgnoreCase));
  AddLease(new LeaseSpec(InputRoot(Control),ActiveAdmission.InputDirectoryId,0UL,null),true,false);PrivateObject(Leases[Leases.Count-1].Handle,false);
  foreach(Binding b in ActiveAdmission.FinalDocuments){AddLease(new LeaseSpec(b.Path,b.Id,b.Bytes,b.Sha),false,false);PrivateObject(Leases[Leases.Count-1].Handle,false);}
  string path=ManifestPath;var lease=new Lease();lease.Path=path;lease.ExpectedSha=manifestSha;lease.OpenCallIndex=Calls.Count;
  lease.Handle=Open(path,0x120089,1,3,0x200000,false,"preload_manifest_lease");Leases.Add(lease);var standard=Info(lease.Handle,1,24);lease.Bytes=BitConverter.ToUInt64(standard,8);Need(lease.Bytes>0&&lease.Bytes<32768,"PRELOAD_MANIFEST_LENGTH");lease.Identity=FileIdText(Identity(lease.Handle,lease.Bytes,false));Need(lease.Identity==ExpectedManifestId&&lease.Bytes==ExpectedManifestBytes,"FINAL_MANIFEST_SAME_OBJECT");PrivateObject(lease.Handle,false);
  Need(Leases.Count==37,"EXACT_FIXED_LEASE_SET");PreloadFinished=true;r.PreloadCompleteCallIndex=Calls.Count;
 }
 static void RecheckPreload(Result r){
  Need(r.OriginalTerminal&&r.YActive==0&&PreloadFinished,"PRELOAD_TERMINAL_RECHECK_GATE");
  foreach(Lease lease in Leases){Need(!lease.CloseReturned,"PRELOAD_LEASE_GAP");lease.FinalCallIndex=Calls.Count;Need(FileIdText(Identity(lease.Handle,lease.Bytes,lease.Directory))==lease.Identity,"PRELOAD_SAME_ORIGINAL_FINAL");lease.FinalIdentityMatched=true;}
  r.PreloadRecheckedAfterTerminal=true;
 }

 static void MakeRoot(Result r,string manifestSha){
  var sa=new SA();sa.Size=Marshal.SizeOf(typeof(SA));sa.Inherit=true;
  B("CreatePipe_Root_stdin",0,0,delegate{return CreatePipe(out InputRead,out InputWrite,ref sa,4096);});Own(InputRead,"Root_stdin_reader");Own(InputWrite,"authority_stdin_writer");B("SetHandleInformation_stdin",0,0,delegate{return SetHandleInformation(InputWrite,1,0);});
  Grant(Self,QueryWait,ref ParentGrant,"host_query_grant");Grant(Y,JobQueryWait,ref JobGrant,"Y_query_grant");
  UIntPtr bytes=UIntPtr.Zero;int n=Begin("InitializeProcThreadAttributeList_size",8,0);bool sized=InitializeProcThreadAttributeList(IntPtr.Zero,2,0,ref bytes);int error=Marshal.GetLastWin32Error();Calls[n].Returned=sized?1UL:0UL;Calls[n].Error=error;Need(!sized&&error==122&&bytes.ToUInt64()>0&&bytes.ToUInt64()<=65536,"ATTRIBUTE_SIZE");
  Attributes=Marshal.AllocHGlobal((int)bytes.ToUInt64());B("InitializeProcThreadAttributeList",0,0,delegate{return InitializeProcThreadAttributeList(Attributes,2,0,ref bytes);});AttributesReady=true;
  IntPtr[] inherited={InputRead,Lanes[0].Writer,Lanes[1].Writer,ParentGrant,JobGrant};InheritedBuffer=Marshal.AllocHGlobal(40);Marshal.Copy(inherited,0,InheritedBuffer,5);
  JobsBuffer=Marshal.AllocHGlobal(8);Marshal.WriteIntPtr(JobsBuffer,Y);
  B("UpdateProcThreadAttribute_handles",0,0,delegate{return UpdateProcThreadAttribute(Attributes,0,new IntPtr(0x20002),InheritedBuffer,(UIntPtr)40,IntPtr.Zero,IntPtr.Zero);});
  B("UpdateProcThreadAttribute_birth_job",0,0,delegate{return UpdateProcThreadAttribute(Attributes,0,new IntPtr(0x2000d),JobsBuffer,(UIntPtr)8,IntPtr.Zero,IntPtr.Zero);});r.BirthJobAttributeSubmitted=true;
  Environment=Marshal.StringToHGlobalUni("SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0\0");
  var si=new SIX();si.Base.Size=112;si.Base.Flags=0x100;si.Base.Input=InputRead;si.Base.Output=Lanes[0].Writer;si.Base.Error=Lanes[1].Writer;si.Attributes=Attributes;
  string command="\""+Image+"\" --observe \""+ManifestPath+"\" "+manifestSha+" --root-parent "+ParentGrant.ToInt64().ToString(CultureInfo.InvariantCulture)+" --root-job "+JobGrant.ToInt64().ToString(CultureInfo.InvariantCulture)+" --root-pid "+r.HostPid.ToString(CultureInfo.InvariantCulture)+" --root-created "+r.HostCreated;
  Need(command.Length<4096,"FROZEN_COMMAND_CAP");Need(PreloadFinished&&Leases.Count==37,"PRELOAD_REQUIRED_BEFORE_CREATE");r.RootCreateCallIndex=Calls.Count;Created=new PI();r.CreateIssued=true;Begin("CreateProcessW_Root_suspended",0,0);
  // The static blittable PI is the native output slot, retained before BOOL use.
  CreateReturned=CreateProcessW(Image,new StringBuilder(command),IntPtr.Zero,IntPtr.Zero,true,0x00080000|0x400|0x4|0x8,Environment,CodeRoot,ref si,ref Created);
  int createError=Marshal.GetLastWin32Error();r.RawProcessSlot=Created.Process.ToInt64().ToString(CultureInfo.InvariantCulture);r.RawThreadSlot=Created.Thread.ToInt64().ToString(CultureInfo.InvariantCulture);r.RawPidSlot=Created.Pid;r.RawTidSlot=Created.Tid;CreatedKnown=true;r.CreateReturned=CreateReturned;Calls[Calls.Count-1].Returned=CreateReturned?1UL:0UL;Calls[Calls.Count-1].Error=createError;
  Need(CreateReturned&&Created.Process!=IntPtr.Zero&&Created.Thread!=IntPtr.Zero,"ROOT_CREATION_RESULT_UNKNOWN");Own(Created.Process,"original_Root");Own(Created.Thread,"original_Root_thread");
  r.RootPid=U("GetProcessId_Root",delegate{return GetProcessId(Created.Process);});Need(r.RootPid==Created.Pid,"ORIGINAL_ROOT_PID");ulong born=0,end=0,k=0,u=0;
  B("GetProcessTimes_Root_before_resume",32,0,delegate{return GetProcessTimes(Created.Process,out born,out end,out k,out u);});Need(born>0&&end==0,"ORIGINAL_ROOT_CREATED");r.RootCreated=Dec(born);
  var image=new StringBuilder(512);uint count=512;B("QueryFullProcessImageNameW_Root",1024,0,delegate{return QueryFullProcessImageNameW(Created.Process,0,image,ref count);});Need(count<512&&String.Equals(image.ToString(),Image,StringComparison.OrdinalIgnoreCase),"ORIGINAL_ROOT_IMAGE");r.RootImage=image.ToString();
  IntPtr primary=IntPtr.Zero;B("OpenProcessToken_Root_before_resume",0,0,delegate{return OpenProcessToken(Created.Process,8,out primary);});Own(primary,"Root_primary_before_resume");uint primaryType=0,elevation=0,tokenWidth=0;
  B("GetTokenInformation_Root_type",4,0,delegate{return GetTokenInformation(primary,8,out primaryType,4,out tokenWidth);});Need(tokenWidth==4&&primaryType==1,"ROOT_PRIMARY_BEFORE_RESUME");
  B("GetTokenInformation_Root_elevation",4,0,delegate{return GetTokenInformation(primary,20,out elevation,4,out tokenWidth);});Need(tokenWidth==4&&elevation==1,"ROOT_ELEVATION_BEFORE_RESUME");
  using(var identity=new WindowsIdentity(primary))r.RootUserSid=identity.User.Value;Need(r.RootUserSid==Owner,"ROOT_USER_BEFORE_RESUME");r.RootPrimaryType=primaryType;r.RootElevation=elevation;Close(primary);
  bool member=false;B("IsProcessInJob_Root_before_resume",4,0,delegate{return IsProcessInJob(Created.Process,Y,out member);});Need(member,"ROOT_BIRTH_JOB_MEMBER");r.RootMemberBeforeResume=member;
  B("SetProcessWorkingSetSizeEx_Root_before_resume",0,0,delegate{return SetProcessWorkingSetSizeEx(Created.Process,(UIntPtr)204800,(UIntPtr)67108864,4);});UIntPtr min=UIntPtr.Zero,max=UIntPtr.Zero;uint flags=0;
  B("GetProcessWorkingSetSizeEx_Root_before_resume",20,0,delegate{return GetProcessWorkingSetSizeEx(Created.Process,out min,out max,out flags);});Need(min.ToUInt64()==204800&&max.ToUInt64()==67108864&&(flags&4)!=0&&(flags&8)==0,"ROOT_HARD_WS_BEFORE_RESUME");r.MinimumWS=min.ToUInt64();r.MaximumWS=max.ToUInt64();r.WSFlags=flags;
  var memory=Peak(Created.Process);r.PreResumePeakWorking=memory.PeakWorking.ToUInt64();r.PreResumePeakCommit=memory.PeakCommit.ToUInt64();r.YObservedBeforeResume=Hex(Job(9,144));CheckLimits(Job(9,144));
  Close(ParentGrant);ParentGrant=IntPtr.Zero;Close(JobGrant);JobGrant=IntPtr.Zero;Close(InputRead);InputRead=IntPtr.Zero;Close(InputWrite);InputWrite=IntPtr.Zero;
  foreach(RawLane lane in Lanes){Close(lane.Writer);lane.Writer=IntPtr.Zero;}
  r.FormalNativeStarts=-1;r.FormalNativeStartEvidence="UNKNOWN_0_TO_1_UNTIL_INDEPENDENT_S_P_RECEIPTS";ResumeIssued=true;r.ResumeIssued=true;Need(U("ResumeThread_Root_once",delegate{return ResumeThread(Created.Thread);})==1,"ROOT_RESUME_COUNT");Close(Created.Thread);
 }
 static void AccountY(Result r){byte[] data=Job(1,48);r.YFinalAccounting=Hex(data);r.YTotal=BitConverter.ToUInt32(data,36);r.YActive=BitConverter.ToUInt32(data,40);}
 static bool PollRoot(Result r,uint wait){uint result=U("WaitForSingleObject_original_Root",delegate{return WaitForSingleObject(Created.Process,wait);});Need(result==0||result==258,"ORIGINAL_ROOT_WAIT_UNKNOWN");if(result!=0)return false;uint code=0;B("GetExitCodeProcess_original_Root",4,0,delegate{return GetExitCodeProcess(Created.Process,out code);});Need(code!=259,"ORIGINAL_ROOT_EXIT_STILL_ACTIVE");ulong born=0,end=0,k=0,u=0;B("GetProcessTimes_original_Root_terminal",32,0,delegate{return GetProcessTimes(Created.Process,out born,out end,out k,out u);});Need(Dec(born)==r.RootCreated&&end>0,"ORIGINAL_ROOT_TERMINAL_ID");r.Exit=code;r.RootExited=Dec(end);r.OriginalTerminal=true;var peak=Peak(Created.Process);r.LifecyclePeakWorking=peak.PeakWorking.ToUInt64();r.LifecyclePeakCommit=peak.PeakCommit.ToUInt64();return true;}
 static void FinishRaw(Result r){r.RawPaths=new string[2];r.RawIds=new string[2];r.RawSha=new string[2];r.RawBytes=new int[2];r.RawEof=new bool[2];
  for(int i=0;i<2;i++){RawLane lane=Lanes[i];if(lane.Writer!=IntPtr.Zero){Close(lane.Writer);lane.Writer=IntPtr.Zero;}byte[] standard=Info(lane.Guard,1,24);ulong size=BitConverter.ToUInt64(standard,8);Need(size<=RawCap&&FileIdText(Info(lane.Guard,18,24))==lane.Id,"RAW_TERMINAL_ID_AND_CAP");if(lane.Locked){B("UnlockFileEx_raw",0,0,delegate{return UnlockFileEx(lane.Guard,0,1,0,ref lane.Lock);});lane.Locked=false;}B("FlushFileBuffers_raw",0,0,delegate{return FlushFileBuffers(lane.Guard);});Close(lane.Guard);lane.Guard=IntPtr.Zero;
   IntPtr read=Open(lane.Path,0x120089,1,3,0x200000,false,"raw_reader");Need(FileIdText(Identity(read,size,false))==lane.Id,"RAW_REOPEN_SAME_OBJECT");var bytes=new byte[RawCap+1];uint done=0;B("ReadFile_raw_final",bytes.Length,0,delegate{return ReadFile(read,bytes,(uint)bytes.Length,out done,IntPtr.Zero);});Need(done==size,"RAW_EXACT_CONTENT");var content=new byte[done];Buffer.BlockCopy(bytes,0,content,0,(int)done);var eof=new byte[1];uint ended=0;B("ReadFile_raw_EOF",1,0,delegate{return ReadFile(read,eof,1,out ended,IntPtr.Zero);});Need(ended==0,"RAW_EOF");Close(read);r.RawPaths[i]=lane.Path;r.RawIds[i]=lane.Id;r.RawSha[i]=Digest(content);r.RawBytes[i]=(int)done;r.RawEof[i]=true;
  }
 }
 static void Snapshot(Result r){int work=0,tail=0,read=0,write=0,live=0;foreach(Call c in Calls){if(c.Tail)tail++;else work++;read+=c.Read;write+=c.Write;}foreach(Slot s in Handles)if(!s.Closed)live++;r.WorkCalls=work;r.TailCalls=tail;r.ReadRequests=read;r.WriteRequests=write;r.KnownHandles=live;r.NativeCalls=Calls.ToArray();r.PeakKnownHandles=PeakKnown;r.PreloadLeases=Leases.ToArray();r.PreloadCompleted=PreloadFinished;bool leaseClosed=PreloadFinished;foreach(Lease lease in Leases)leaseClosed=leaseClosed&&lease.CloseReturned;r.SourceLeaseClosesReturned=leaseClosed;r.OriginalExceptionRetained=OriginalFailure!=null;r.ResumeIssued=ResumeIssued;r.CreateReturned=CreateReturned;}
 public static Result Run(Admission admission){
  Admission frozen=FreezeAdmission(admission);
  string manifestSha=frozen.ManifestSha,expectedRootId=frozen.RootId,entrySourceSha=frozen.EntrySourceSha;ulong expectedRootBytes=frozen.RootBytes;long authoritativeEpoch=frozen.AuthoritativeEpoch;
  lock(Gate){Need(Interlocked.Exchange(ref Attempted,1)==0,"AUTHORITY_ONE_USE_ALREADY_CONSUMED");}
  Control=frozen.ControlRoot;ManifestPath=System.IO.Path.Combine(InputRoot(Control),"manifest.json");ExpectedManifestId=frozen.ManifestId;ExpectedManifestBytes=frozen.ManifestBytes;ActiveAdmission=frozen;
  var r=new Result();LastResult=r;Epoch=authoritativeEpoch;r.AuthoritativeEpochQpc=Epoch.ToString(CultureInfo.InvariantCulture);r.QpcFrequency=Stopwatch.Frequency.ToString(CultureInfo.InvariantCulture);r.ManifestSha=manifestSha;r.EntrySourceSha=entrySourceSha;
  bool safe=false;try{
   Need(Epoch>0&&Epoch<=Stopwatch.GetTimestamp(),"AUTHORITATIVE_QPC_EPOCH");Need(ValidSha(manifestSha)&&ValidSha(entrySourceSha)&&expectedRootId!=null&&expectedRootId.Length==48,"FROZEN_INPUT_SHAPES");
   Need(Marshal.SizeOf(typeof(Limits))==144&&Marshal.SizeOf(typeof(SIX))==112&&Marshal.SizeOf(typeof(PI))==24&&Marshal.SizeOf(typeof(Memory))==80&&Marshal.SizeOf(typeof(TP))==16&&Marshal.SizeOf(typeof(OV))==32,"WINDOWS_STRUCT_LAYOUTS");
   VerifyHost(r);Directory=Open(Control,0x120081,3,3,0x02200000,false,"control_directory_pin");PrivateObject(Directory,false);Need(FileIdText(Info(Directory,18,24))==frozen.ControlId&&(BitConverter.ToUInt32(Info(Directory,9,8),0)&0x400)==0,"FINAL_CONTROL_SAME_DIRECTORY");
   RootFile=Open(Image,0x120089,1,3,0x200000,false,"immutable_Root_image_pin");r.RootFileId=FileIdText(Identity(RootFile,expectedRootBytes,false));Need(r.RootFileId==expectedRootId,"ROOT_PUBLISHER_FILE_ID");PrivateObject(RootFile,true);
   B("ConvertStringSecurityDescriptorToSecurityDescriptorW",0,0,delegate{return ConvertStringSecurityDescriptorToSecurityDescriptorW(PrivateSD,1,out Descriptor,IntPtr.Zero);});
   // A durable per-directory consume marker is written before process creation.
   IntPtr claim=Open(Path.Combine(Control,"ENTRY_consumed.json"),0xc0020080,1,1,0x200000,false,"entry_consume_marker");var marker=Encoding.UTF8.GetBytes("{\"state\":\"ENTRY_CONSUMED_BEFORE_ROOT_CREATE\",\"automatic_reruns\":0}\n");uint wrote=0;B("WriteFile_entry_claim",0,marker.Length,delegate{return WriteFile(claim,marker,(uint)marker.Length,out wrote,IntPtr.Zero);});Need(wrote==marker.Length,"ENTRY_CLAIM_WRITE");r.EntryClaimWriteReturned=true;B("FlushFileBuffers_entry_claim",0,0,delegate{return FlushFileBuffers(claim);});r.EntryClaimFlushReturned=true;Close(claim);
   IntPtr barrier=Open(Control,0xc0020080,3,3,0x02200000,false,"consume_directory_barrier");B("FlushFileBuffers_consume_directory",0,0,delegate{return FlushFileBuffers(barrier);});Close(barrier);
   PreloadSources(r,manifestSha);MakeY(r);CreateRaw(Lanes[0],"ENTRY_ROOT_STDOUT.raw");CreateRaw(Lanes[1],"ENTRY_ROOT_STDERR.raw");MakeRoot(r,manifestSha);
   while((double)(Stopwatch.GetTimestamp()-Epoch)/Stopwatch.Frequency<90){if(PollRoot(r,1000))break;}
   Tail=true;if(!r.OriginalTerminal){Stopped=true;B("TerminateJobObject_Y_once",0,0,delegate{return TerminateJobObject(Y,1128476724);});PollRoot(r,5000);}
   AccountY(r);for(int i=0;r.YActive!=0&&i<20;i++){B("Sleep_Y_poll",0,0,delegate{Thread.Sleep(25);return true;});AccountY(r);}safe=r.OriginalTerminal&&r.YActive==0;Need(safe,"ROOT_OR_TREE_TERMINAL_UNKNOWN");RecheckPreload(r);FinishRaw(r);Need(r.YTotal==6&&r.Exit==0,"FORMAL_SIX_PROCESS_TERMINAL_REQUIRED");r.State="LOCAL_FORMAL_SIX_TERMINAL; INDEPENDENT_FULL_ACCEPTANCE_PENDING";
  }catch(Exception e){OriginalFailure=e;r.IssueCode=e.Message.Length<=256?e.Message:"UNKNOWN_MESSAGE_WIDTH";r.Issue=e.GetType().FullName;if(r.Issue.Length>256)r.Issue="UNKNOWN_EXCEPTION_TYPE_WIDTH";r.State="UNKNOWN";}
  finally{
   Tail=true;
   if(r.CreateIssued&&!safe){
    try{if(!Stopped&&Y!=IntPtr.Zero){Stopped=true;B("TerminateJobObject_Y_failure_once",0,0,delegate{return TerminateJobObject(Y,1128476724);});}if(CreateReturned&&CreatedKnown&&!r.OriginalTerminal)PollRoot(r,5000);if(Y!=IntPtr.Zero){AccountY(r);safe=r.OriginalTerminal&&r.YActive==0;}}
    catch(Exception e){OriginalFailure=e;}
   }
   if(!r.CreateIssued)safe=true;
   if(safe){
    if(AttributesReady){B("DeleteProcThreadAttributeList",0,0,delegate{DeleteProcThreadAttributeList(Attributes);return true;});AttributesReady=false;}
    if(Attributes!=IntPtr.Zero){Marshal.FreeHGlobal(Attributes);Attributes=IntPtr.Zero;}if(InheritedBuffer!=IntPtr.Zero){Marshal.FreeHGlobal(InheritedBuffer);InheritedBuffer=IntPtr.Zero;}if(JobsBuffer!=IntPtr.Zero){Marshal.FreeHGlobal(JobsBuffer);JobsBuffer=IntPtr.Zero;}if(Environment!=IntPtr.Zero){Marshal.FreeHGlobal(Environment);Environment=IntPtr.Zero;}
    for(int i=Handles.Count-1;i>=0;i--)if(!Handles[i].Closed&&!Handles[i].Issued&&Handles[i].Value!=Directory){try{Close(Handles[i].Value);}catch(Exception e){OriginalFailure=e;r.State="UNKNOWN";}}
    if(!r.OriginalTerminal){if(Directory!=IntPtr.Zero){try{Close(Directory);Directory=IntPtr.Zero;}catch(Exception e){OriginalFailure=e;}}if(Descriptor!=IntPtr.Zero){try{ReleaseDescriptorRecorded();}catch(Exception e){OriginalFailure=e;r.State="UNKNOWN";}}}
    Snapshot(r);r.OriginalsReleased=r.KnownHandles==0&&Descriptor==IntPtr.Zero;r.Retained=!r.OriginalsReleased;
   }else{r.Retained=true;r.State="UNKNOWN";Snapshot(r);}
   LastResult=r;
  }
  return r;
 }
 static bool CompleteNonzeroRootBranch(Result r){
  return !Stopped&&r!=null&&r.CreateReturned&&r.ResumeIssued&&r.OriginalTerminal&&r.Exit!=0&&r.YActive==0&&r.PreloadCompleted&&!r.PreloadRecheckedAfterTerminal&&r.RawPaths==null&&r.IssueCode=="FORMAL_SIX_PROCESS_TERMINAL_REQUIRED"&&r.SourceLeaseClosesReturned&&NoUnknownCloseSlots();
 }
 static int PrefixCap(Result r){return CompleteNonzeroRootBranch(r)?65536:131072;}
 static int ReplyCap(Result r){return CompleteNonzeroRootBranch(r)?8192:16384;}
 public static int ReadPrefixCap(){lock(Gate){return PrefixCap(LastResult);}}
 public static int ReadReplyCap(){lock(Gate){return ReplyCap(LastResult);}}
 public static Result SealRecord(byte[] prefix){
  Need(Interlocked.Exchange(ref SealAttempted,1)==0,"ONE_NATIVE_SEAL_ONLY");var r=LastResult;
  Need(r!=null&&r.OriginalTerminal&&r.YActive==0&&Directory!=IntPtr.Zero&&Descriptor!=IntPtr.Zero,"SAFE_SEAL_PRECONDITIONS");
  Need(prefix!=null&&prefix.Length>0&&prefix.Length<=PrefixCap(r),"PREFIX_RECORD_CAP");
  Need(NoUnknownCloseSlots()&&r.SourceLeaseClosesReturned,"KNOWN_CLOSES_REQUIRED_FOR_PREFIX_SEAL");
  PrefixCallsAtSeal=r.NativeCalls==null?-1:r.NativeCalls.Length;Need(PrefixCallsAtSeal==Calls.Count,"EXACT_PREFIX_CALL_INDEX");Tail=true;
  try{
   string path=Path.Combine(Control,"ENTRY_RECEIPT.json");PrefixPhysicalPath=path;IntPtr file=Open(path,0xc0020080,1,1,0x200000,false,"authority_prefix_record");string id=FileIdText(Identity(file,0,false));
   int offset=0;while(offset<prefix.Length){int width=Math.Min(8192,prefix.Length-offset);var chunk=new byte[width];Buffer.BlockCopy(prefix,offset,chunk,0,width);uint returned=0;B("WriteFile_authority_record",0,width,delegate{return WriteFile(file,chunk,(uint)chunk.Length,out returned,IntPtr.Zero);});Need(returned==width,"PREFIX_WRITE_EXACT");offset+=width;}
   B("FlushFileBuffers_authority_record",0,0,delegate{return FlushFileBuffers(file);});Close(file);r.ReceiptCloseReturned=true;
   IntPtr reader=Open(path,0x120089,1,3,0x200000,false,"authority_prefix_readback");Need(FileIdText(Identity(reader,(ulong)prefix.Length,false))==id,"PREFIX_SAME_OBJECT");var bytes=new byte[prefix.Length+1];uint got=0;B("ReadFile_authority_record",bytes.Length,0,delegate{return ReadFile(reader,bytes,(uint)bytes.Length,out got,IntPtr.Zero);});Need(got==prefix.Length,"PREFIX_READBACK_SIZE");var body=new byte[got];Buffer.BlockCopy(bytes,0,body,0,(int)got);Need(Digest(body)==Digest(prefix),"PREFIX_FULL_BYTES");Close(reader);r.ReceiptReadback=true;r.PrefixReceiptSha=Digest(body);r.PrefixReceiptId=id;
   Close(Directory);Directory=IntPtr.Zero;ReleaseDescriptorRecorded();
  }catch(Exception e){OriginalFailure=e;r.State="UNKNOWN";r.Issue=e.GetType().FullName;if(r.Issue==null||r.Issue.Length>256)r.Issue="UNKNOWN_EXCEPTION_TYPE_WIDTH";}
  Snapshot(r);r.OriginalsReleased=r.KnownHandles==0&&Descriptor==IntPtr.Zero;r.Retained=!r.OriginalsReleased;LastResult=r;return r;
 }
 public static Result ReadLastResult(){lock(Gate){return LastResult;}}

 static bool NoUnknownCloseSlots(){foreach(Slot slot in Handles)if(slot.Issued&&!slot.Closed)return false;return true;}
 const int FinalPacketCap=16384;
 static void PacketRoom(StringBuilder b,int n){Need(n>=0&&b.Length<=FinalPacketCap-n,"FINAL_SUFFIX_JSON_CAP");}
 static void PacketText(StringBuilder b,string text){PacketRoom(b,text.Length);b.Append(text);}
 static void PacketString(StringBuilder b,string value){
  if(value==null){PacketText(b,"null");return;}
  Need(value.Length<=FinalPacketCap,"FINAL_SUFFIX_STRING_UNITS");
  for(int i=0;i<value.Length;i++){char c=value[i];if(char.IsHighSurrogate(c)){Need(i+1<value.Length&&char.IsLowSurrogate(value[i+1]),"FINAL_SUFFIX_INVALID_UTF16");i++;}else Need(!char.IsLowSurrogate(c),"FINAL_SUFFIX_INVALID_UTF16");}
  PacketText(b,"\"");
  foreach(char c in value){if(c=='"'||c=='\\'){PacketRoom(b,2);b.Append('\\');b.Append(c);}else if(c<32||c>=127){PacketRoom(b,6);b.Append("\\u");b.Append(((int)c).ToString("x4",CultureInfo.InvariantCulture));}else{PacketRoom(b,1);b.Append(c);}}
  PacketText(b,"\"");
 }
 static void PacketScalar(StringBuilder b,object value){
  if(value==null){PacketText(b,"null");return;}
  if(value is string){PacketString(b,(string)value);return;}
  if(value is bool){PacketText(b,(bool)value?"true":"false");return;}
  if(value is int){PacketText(b,((int)value).ToString(CultureInfo.InvariantCulture));return;}
  if(value is uint){PacketText(b,((uint)value).ToString(CultureInfo.InvariantCulture));return;}
  if(value is ulong){PacketText(b,((ulong)value).ToString(CultureInfo.InvariantCulture));return;}
  throw new InvalidOperationException("FINAL_SUFFIX_SCALAR_TYPE");
 }
 static void PacketKey(StringBuilder b,string name){PacketString(b,name);PacketText(b,":");}
 static void PacketPair(StringBuilder b,string name,object value,bool comma){if(comma)PacketText(b,",");PacketKey(b,name);PacketScalar(b,value);}
 static void PacketCall(StringBuilder b,Call row){
  PacketText(b,"{");PacketPair(b,"Api",row.Api,false);PacketPair(b,"Tail",row.Tail,true);PacketPair(b,"Read",row.Read,true);PacketPair(b,"Write",row.Write,true);PacketPair(b,"Returned",row.Returned,true);PacketPair(b,"Error",row.Error,true);PacketText(b,"}");
 }
 static string FinalPacketCore(Result r,int prefixCount,string prefixPath,bool descriptorRetained){
  Need(r!=null,"FINAL_SUFFIX_RESULT_REQUIRED");Call[] cells=r.NativeCalls??new Call[0];
  bool prefix=r.ReceiptReadback&&r.ReceiptCloseReturned&&ValidSha(r.PrefixReceiptSha)&&r.PrefixReceiptId!=null&&r.PrefixReceiptId.Length==48&&prefixPath!=null;
  if(prefix){Need(prefixCount>=0&&prefixCount<=cells.Length,"FINAL_SUFFIX_CALL_INDEX");Need(cells.Length-prefixCount<=30,"FINAL_SUFFIX_CALL_BOUND");Need(r.SourceLeaseClosesReturned,"FINAL_SUFFIX_PREFIX_ARRAYS_UNCHANGED");}
  var b=new StringBuilder(FinalPacketCap,FinalPacketCap);PacketText(b,"{");PacketPair(b,"schema","g2-authority-prefix-final-suffix/1",false);PacketPair(b,"state",prefix?"COMPLETE_PREFIX_AND_SUFFIX":"UNKNOWN_PREFIX_UNAVAILABLE",true);
  PacketPair(b,"authority_build_id",BuildId,true);PacketPair(b,"custodian_pid",r.HostPid,true);PacketPair(b,"custodian_created",r.HostCreated,true);PacketPair(b,"full_state_retained_in_authority",true,true);PacketPair(b,"prefix_available",prefix,true);
  PacketPair(b,"prefix_path",prefix?prefixPath:null,true);PacketPair(b,"prefix_sha256",prefix?r.PrefixReceiptSha:null,true);PacketPair(b,"prefix_file_id",prefix?r.PrefixReceiptId:null,true);PacketPair(b,"prefix_call_count",prefix?prefixCount:0,true);PacketPair(b,"final_call_count",cells.Length,true);
  PacketPair(b,"prefix_arrays_unchanged",prefix,true);PacketPair(b,"descriptor_retained",descriptorRetained,true);PacketText(b,",");PacketKey(b,"final_fields");PacketText(b,"{");bool first=true;
  foreach(var field in typeof(Result).GetFields(System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.Instance)){if(field.FieldType.IsArray)continue;PacketPair(b,field.Name,field.GetValue(r),!first);first=false;}
  PacketText(b,"},");PacketKey(b,"appended_calls");PacketText(b,"[");if(prefix)for(int i=prefixCount;i<cells.Length;i++){if(i>prefixCount)PacketText(b,",");PacketCall(b,cells[i]);}PacketText(b,"]}");Need(b.Length<=ReplyCap(r),"BRANCH_FINAL_SUFFIX_CAP");return b.ToString();
 }
 public static string ReadFinalPacketJson(){lock(Gate){try{return FinalPacketCore(LastResult,PrefixCallsAtSeal,PrefixPhysicalPath,Descriptor!=IntPtr.Zero);}catch(Exception error){ProjectionFailure=error;return "{\"schema\":\"g2-authority-prefix-final-suffix/1\",\"state\":\"UNKNOWN_SUFFIX_ENCODING\",\"expected_custodian_pid\":14132,\"full_state_retained_in_authority\":"+(LastResult!=null?"true":"false")+",\"projection_error_retained\":"+(ProjectionFailure!=null?"true":"false")+"}";}}}

}
