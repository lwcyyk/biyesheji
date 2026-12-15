#requires -Version 5.1
[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidateSet('Framework','Core')][string]$Label)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ccBase='D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
$ccOutput=Join-Path $ccBase ('G2_OUTER_RUNTIME_READONLY_'+$Label+'_ACTUAL_V3.json')
if(Test-Path -LiteralPath $ccOutput){throw 'ONE_READONLY_ENTRY_ALREADY_USED'}
$ccObserver='D:\毕业设计\auth-lifecycle\scripts\observe_g2_native_supervisor_v5.ps1'
$ccObserverBytes=[IO.File]::ReadAllBytes($ccObserver)
$ccVerifier=[Security.Cryptography.SHA256]::Create()
try{$ccObserverSha=([BitConverter]::ToString($ccVerifier.ComputeHash($ccObserverBytes))).Replace('-','').ToLowerInvariant()}finally{$ccVerifier.Dispose()}
if($ccObserverSha -cne '817a99585954d03aeacbd8acc5224dc960baca24b770e11f268b58a6da61a7d1'){throw 'C5_OBSERVER_RAW_BYTES_CHANGED'}
$ccObserverText=[Text.UTF8Encoding]::new($false,$true).GetString($ccObserverBytes)
$ccMatch=[regex]::Match($ccObserverText,"(?s)Add-Type -TypeDefinition @'\r?\n(.*?)\r?\n'@")
if(-not $ccMatch.Success){throw 'EXACT_C5_ADD_TYPE_NOT_FOUND'}
$ccCSharp=$ccMatch.Groups[1].Value.Replace('G2C5OriginalSnapshot','G2OuterPriceC5Snapshot').Replace('G2C5Snapshot','G2OuterPriceC5Data')
Add-Type -TypeDefinition $ccCSharp
Add-Type -TypeDefinition @'
using System;
using System.IO;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;
public static class G2OuterFileIdentity {
 [DllImport("kernel32.dll",SetLastError=true)] private static extern bool GetFileInformationByHandleEx(SafeFileHandle h,int type,byte[] data,uint size);
 public static string Read(string path) {
  using(var f=new FileStream(path,FileMode.Open,FileAccess.Read,FileShare.ReadWrite|FileShare.Delete,1)) {
   byte[] data=new byte[24];
   if(!GetFileInformationByHandleEx(f.SafeFileHandle,18,data,24))throw new System.ComponentModel.Win32Exception(Marshal.GetLastWin32Error());
   return BitConverter.ToString(data).Replace("-","").ToLowerInvariant();
  }
 }
}
'@
$ccSelf=[Diagnostics.Process]::GetCurrentProcess()
$ccNative=@($ccSelf.Modules | ForEach-Object {$_.FileName})
$ccManaged=@([AppDomain]::CurrentDomain.GetAssemblies() | ForEach-Object {try{if(-not $_.IsDynamic -and $_.Location){$_.Location}}catch{}})
$ccRows=[Collections.Generic.List[object]]::new()
foreach($ccPath in @($ccNative+$ccManaged | Sort-Object -Unique)){
 try{
  $ccInfo=[IO.FileInfo]::new($ccPath)
  $ccId=[G2OuterFileIdentity]::Read($ccPath)
  $ccRows.Add([ordered]@{path=$ccPath;bytes=$ccInfo.Length;physical_file_id_raw_hex=$ccId;nativeModule=($ccPath -in $ccNative);managedAssembly=($ccPath -in $ccManaged);bodyHashRead=$false;state='IDENTIFIED'})
 }catch{$ccRows.Add([ordered]@{path=$ccPath;state='UNKNOWN';issue=$_.Exception.GetType().FullName+':'+$_.Exception.Message;bodyHashRead=$false})}
}
$ccUnique=[ordered]@{}
foreach($ccRow in $ccRows){if($ccRow.state -ceq 'IDENTIFIED'){$ccUnique[$ccRow.physical_file_id_raw_hex]=$ccRow}}
[long]$ccBody=0
foreach($ccRow in $ccUnique.Values){$ccBody+=$ccRow.bytes}
$ccSnapshot=[G2OuterPriceC5Snapshot]::Read($ccSelf.SafeHandle)
$ccNativeSnapshot=[ordered]@{}
foreach($ccProperty in $ccSnapshot.PSObject.Properties){if($ccProperty.Name -in @('Created','Exited')){$ccNativeSnapshot[$ccProperty.Name]=$ccProperty.Value.ToString()}else{$ccNativeSnapshot[$ccProperty.Name]=$ccProperty.Value}}
$ccResult=[ordered]@{schema='g2-outer-runtime-existing-host-readonly-price/1';state='OBSERVED_IDENTIFIED_PROVIDER_SIZES';label=$Label;edition=$PSVersionTable.PSEdition;version=$PSVersionTable.PSVersion.ToString();self=$ccNativeSnapshot;
 observerSha256=$ccObserverSha;providerRows=$ccRows.ToArray();identifiedUniqueFiles=$ccUnique.Count;identifiedProviderFullBodyBytes=$ccBody;
 priceModel='conditional full-body pin of every identified currently loaded native/managed code provider once; dynamic in-memory C# derives from original script';
 actualProviderBodiesRead=$false;unknownProviderRows=@($ccRows | Where-Object {$_.state -ceq 'UNKNOWN'}).Count;
 formalNativeStarts=0;SStarts=0;credentialReads=0;JobCreates=0;ACLChanges=0;fullG4=$false;fullR1R8=$false}
$ccSelf.Dispose()
$ccRaw=[Text.UTF8Encoding]::new($false).GetBytes(($ccResult|ConvertTo-Json -Depth 8))
if($ccRaw.Length -gt 262144){throw 'BOUNDED_METADATA_RECEIPT'}
$ccStream=[IO.File]::Open($ccOutput,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$ccStream.Write($ccRaw,0,$ccRaw.Length);$ccStream.Flush($true)}finally{$ccStream.Dispose()}
[pscustomobject]@{State=$ccResult.state;Label=$Label;IdentifiedFiles=$ccUnique.Count;ProviderFullBodyPrice=$ccBody;UnknownRows=$ccResult.unknownProviderRows;FormalNativeStarts=0}|ConvertTo-Json -Compress
