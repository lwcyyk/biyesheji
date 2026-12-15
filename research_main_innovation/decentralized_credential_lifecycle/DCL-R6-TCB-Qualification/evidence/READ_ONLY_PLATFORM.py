"""Bounded read-only host evidence collection; never boots or executes WSL Linux.

Writes only new research evidence. No allocation probe, file creation in target
storage, configuration edit, disk mount, service action or DCL import occurs.
"""
from pathlib import Path
from datetime import datetime, timezone
import ctypes
from ctypes import wintypes
import getpass
import hashlib
import json
import os
import subprocess
import time
import winreg
from INITIALIZE_REVIEW import E, ROOT, RUNTIME, read, save

P=E/'PLATFORM_RAW'

def utc():return datetime.now(timezone.utc).isoformat()
def decode(raw,wsl=False):
    if raw.startswith(b'\xff\xfe'):return raw.decode('utf-16',errors='replace')
    if wsl and b'\x00' in raw:return raw.decode('utf-16-le',errors='replace')
    try:return raw.decode('utf-8-sig',errors='strict')
    except UnicodeDecodeError:return raw.decode('oem',errors='strict')

def main():
    assert os.name=='nt' and not(E/'READ_ONLY_PLATFORM_RESULTS.json').exists()
    P.mkdir(parents=True,exist_ok=True)
    identity={'host':os.environ.get('COMPUTERNAME'),'user':getpass.getuser(),'collector_pid':os.getpid(),
        'host_boot_time':None,'linux_boot_id':None,'linux_execution_identity':None}
    records=[]
    def capture(label,argv,target,timeout=15,wsl=False):
        begin=utc();tick=time.perf_counter()
        try:
            r=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                timeout=timeout,creationflags=subprocess.CREATE_NO_WINDOW)
            code=r.returncode;stdout=r.stdout;stderr=r.stderr;error=None
        except subprocess.TimeoutExpired as exc:
            stdout=exc.stdout or b'';stderr=exc.stderr or b'';code=None;error='READ_QUERY_TIMEOUT'
        except OSError as exc:
            stdout=b'';stderr=str(exc).encode();code=None;error=type(exc).__name__
        assert len(stdout)+len(stderr)<=1048576
        out=P/(label+'.stdout.raw');err=P/(label+'.stderr.raw')
        out.write_bytes(stdout);err.write_bytes(stderr)
        row={'id':label,'kind':'READ_ONLY_COMMAND','argv':argv,'target':target,'identity':dict(identity),
            'linux_boot_id':None,'start_utc':begin,'end_utc':utc(),'elapsed_seconds':time.perf_counter()-tick,
            'exit_code':code,'error':error,'stdout_raw':str(out),'stderr_raw':str(err),
            'stdout_bytes':len(stdout),'stderr_bytes':len(stderr),
            'stdout_sha256':hashlib.sha256(stdout).hexdigest(),'stderr_sha256':hashlib.sha256(stderr).hexdigest(),
            'stdout_text':decode(stdout,wsl),'stderr_text':decode(stderr,wsl)}
        records.append(row);return row
    who=capture('H01_IDENTITY',['whoami.exe','/user','/fo','csv','/nh'],'Windows current token')
    identity['token_identity_raw']=who['stdout_text'].strip()
    powershell=str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe')
    ps_script="""[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$ErrorActionPreference='Stop'
$os=Get-CimInstance -ClassName Win32_OperatingSystem
$token=[Security.Principal.WindowsIdentity]::GetCurrent()
[pscustomobject]@{ComputerName=$env:COMPUTERNAME;User=$token.Name;SID=$token.User.Value;IsElevated=([Security.Principal.WindowsPrincipal]$token).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator);LastBootUpTimeUTC=$os.LastBootUpTime.ToUniversalTime().ToString('o');OSVersion=$os.Version;Build=$os.BuildNumber} | ConvertTo-Json -Compress
"""
    host=capture('H02_HOST_BOOT',[powershell,'-NoLogo','-NoProfile','-NonInteractive','-Command',ps_script],
        'Windows token/OS boot metadata')
    if host['exit_code']==0:
        details=json.loads(host['stdout_text']);identity['host_boot_time']=details['LastBootUpTimeUTC']
        identity['SID']=details['SID'];identity['elevated']=details['IsElevated']
    wsl_exe=str(Path(os.environ['SystemRoot'])/'System32/wsl.exe')
    running=capture('H03_WSL_RUNNING',[wsl_exe,'--list','--running','--quiet'],'already-running WSL distributions',wsl=True)
    all_distros=capture('H04_WSL_REGISTERED',[wsl_exe,'--list','--verbose'],'registered distributions/state/version',wsl=True)
    version=capture('H05_WSL_VERSION',[wsl_exe,'--version'],'installed WSL interface version',wsl=True)
    status=capture('H06_WSL_STATUS',[wsl_exe,'--status'],'WSL default configuration',wsl=True)
    begin=utc();distros=[];registry_error=None
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Lxss',0,winreg.KEY_READ) as base:
            for index in range(winreg.QueryInfoKey(base)[0]):
                key_name=winreg.EnumKey(base,index)
                with winreg.OpenKey(base,key_name,0,winreg.KEY_READ) as sub:
                    values={}
                    for j in range(winreg.QueryInfoKey(sub)[1]):
                        name,value,kind=winreg.EnumValue(sub,j)
                        if name in ('DistributionName','BasePath','Version','DefaultUid','VhdFileName','Flags'):
                            values[name]=value
                    if values.get('DistributionName')=='Ubuntu-24.04':
                        values['registry_key']=key_name;distros.append(values)
    except OSError as exc:registry_error={'type':type(exc).__name__,'winerror':getattr(exc,'winerror',None),'message':str(exc)}
    save('HOST_WSL_REGISTRATION.json',{'API':'winreg KEY_READ HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Lxss',
        'requested_distribution':'Ubuntu-24.04','identity':identity,'start_utc':begin,'end_utc':utc(),
        'exit_code':0 if registry_error is None else None,'error':registry_error,'records':distros,'linux_boot_id':None})
    control=read(RUNTIME/'inputs/batch_identity.json')['host_control']
    target_paths=[{'kind':'host_control','path':control}]
    for distro in distros:
        base=Path(distro['BasePath']);candidate=base/distro.get('VhdFileName','ext4.vhdx')
        target_paths.append({'kind':'registered_VHD_candidate','path':str(candidate),'exists':candidate.is_file(),
            'distro':distro['DistributionName']})
        if candidate.is_file():
            st=candidate.stat();target_paths[-1].update({'file_size':st.st_size,'file_attributes':st.st_file_attributes,
                'sparse_attribute':bool(st.st_file_attributes&0x200),'mtime_ns':st.st_mtime_ns,
                'note':'file metadata only; no VHD attach or contents changed'})
    save('HOST_TARGET_PATHS.json',{'identity':identity,'observed_utc':utc(),'targets':target_paths,
        'VHD_guaranteed_future_host_capacity':None})
    volumes=[];kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.GetVolumeInformationW.argtypes=[wintypes.LPCWSTR,wintypes.LPWSTR,wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),ctypes.POINTER(wintypes.DWORD),ctypes.POINTER(wintypes.DWORD),wintypes.LPWSTR,wintypes.DWORD]
    kernel.GetVolumeInformationW.restype=wintypes.BOOL
    kernel.GetDiskFreeSpaceW.argtypes=[wintypes.LPCWSTR]+[ctypes.POINTER(wintypes.DWORD)]*4
    kernel.GetDiskFreeSpaceW.restype=wintypes.BOOL
    drives=sorted({Path(item['path']).drive.rstrip(':\\').replace('\\?\\','') for item in target_paths})
    # Registry extended paths are normalized lexically; query only normal C:/D: drive roots.
    drives=sorted({letter for item in target_paths for letter in (str(item['path']).replace('\\\\?\\','')[:1].upper(),) if letter.isalpha()})
    for drive in drives:
        root=drive+':\\';label=ctypes.create_unicode_buffer(261);fs=ctypes.create_unicode_buffer(261)
        serial=wintypes.DWORD();max_name=wintypes.DWORD();flags=wintypes.DWORD()
        ok=kernel.GetVolumeInformationW(root,label,261,ctypes.byref(serial),ctypes.byref(max_name),ctypes.byref(flags),fs,261)
        sectors=wintypes.DWORD();bytes_sector=wintypes.DWORD();free=wintypes.DWORD();total=wintypes.DWORD()
        ok2=kernel.GetDiskFreeSpaceW(root,ctypes.byref(sectors),ctypes.byref(bytes_sector),ctypes.byref(free),ctypes.byref(total))
        volumes.append({'drive':drive+':','API':['GetVolumeInformationW','GetDiskFreeSpaceW'],'identity':dict(identity),
            'observed_utc':utc(),'success':bool(ok and ok2),'exit_code':0 if ok and ok2 else ctypes.get_last_error(),
            'filesystem':fs.value,'volume_serial':serial.value,'flags':flags.value,'supports_disk_quotas':bool(flags.value&0x20),
            'supports_sparse_files':bool(flags.value&0x40),'supports_block_refcounting':bool(flags.value&0x08000000),
            'allocation_unit_bytes':sectors.value*bytes_sector.value,'free_clusters_snapshot':free.value,
            'total_clusters':total.value,'snapshot_is_protected_floor':False,'linux_boot_id':None})
        capture('H_QUOTA_'+drive,['fsutil.exe','quota','query',drive+':'],'Windows '+drive+': existing quota settings only')
    save('HOST_FILESYSTEM_METADATA.json',{'records':volumes,'native_API_no_allocation_probe':True})
    drive_filter=','.join("'"+d+":'" for d in drives)
    disk_script="""[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$ErrorActionPreference='Stop'
$rows=@()
foreach($drive in @(%s)){
 $logical=Get-CimInstance -ClassName Win32_LogicalDisk -Filter ("DeviceID='"+$drive+"'")
 foreach($part in @(Get-CimAssociatedInstance -InputObject $logical -Association Win32_LogicalDiskToPartition)){
  foreach($disk in @(Get-CimAssociatedInstance -InputObject $part -Association Win32_DiskDriveToDiskPartition)){
   $rows += [pscustomobject]@{Drive=$drive;Partition=$part.DeviceID;DiskIndex=$disk.Index;Model=$disk.Model;Interface=$disk.InterfaceType;Size=$disk.Size}
  }
 }
}
ConvertTo-Json -InputObject $rows -Compress
"""%drive_filter
    capture('H07_HOST_DISK_MAPPING',[powershell,'-NoLogo','-NoProfile','-NonInteractive','-Command',disk_script],
        'target host-control/VHD drive physical disk association')
    linux_reason='No running distro; WSL --exec would activate a stopped distribution, so Linux queries are excluded.'
    if running['exit_code']!=0:linux_reason='Running-state query failed; fail closed before any Linux execution.'
    elif running['stdout_text'].strip():linux_reason='Running state changed from bootstrap; no Linux execution performed by this host-only collector; a fresh bounded query plan is required.'
    save('READ_ONLY_PLATFORM_RESULTS.json',{'schema':'DCL-TCBQ-READONLY-PLATFORM/1','identity':identity,
        'records':records,'registered_target_distributions':len(distros),'running_distribution_text':running['stdout_text'].strip(),
        'Linux_queries':0,'Linux_boot_id':None,'Linux_query_skip_reason':linux_reason,
        'WSL_distribution_starts':0,'WSL_Linux_exec_calls':0,'DCL_business_runs':0,'allocation_tests':0,
        'filesystem_or_unit_configuration_writes':0,'new_native_platform_evidence':'HOST_METADATA_AND_WSL_STOPPED_STATE',
        'new_provider_qualification_evidence':'NO_NEW_PROVIDER_EVIDENCE','qualified_provider_count':0,
        'provider_decision':'TCB_PROVIDER_NOT_IDENTIFIED','raw_output_files':len(records)*2})
    print(json.dumps({'read_only_commands':len(records),'host_volumes':volumes,'target_distros':distros,
        'running':running['stdout_text'].strip(),'Linux_exec':0,'qualified_providers':0},ensure_ascii=True))

if __name__=='__main__':main()
