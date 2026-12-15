"""Only host metadata reads. This file contains no WSL activation/exec path."""
from pathlib import Path
from datetime import datetime,timezone
import ctypes
from ctypes import wintypes
import getpass
import hashlib
import json
import os
import subprocess
import time
import winreg
from BASELINE_AND_INPUTS import E,PREVIOUS,RUNTIME,read,save

def utc():return datetime.now(timezone.utc).isoformat()
def decode(raw,wsl=False):
    if raw.startswith(b'\xff\xfe'):return raw.decode('utf-16')
    if wsl and b'\0' in raw:return raw.decode('utf-16-le')
    try:return raw.decode('utf-8-sig')
    except UnicodeDecodeError:return raw.decode('oem')

def main():
    assert os.name=='nt' and not(E/'HOST_PREFLIGHT_RESULTS.json').exists()
    folder=E/'HOST_RAW';folder.mkdir(parents=True,exist_ok=True)
    identity={'host':os.environ.get('COMPUTERNAME'),'user':getpass.getuser(),'collector_pid':os.getpid(),
        'Linux_boot_id':None,'host_boot_time':None}
    records=[]
    def capture(key,argv,target,wsl=False):
        start=utc();tick=time.perf_counter()
        try:
            p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                timeout=15,creationflags=subprocess.CREATE_NO_WINDOW)
            code=p.returncode;out=p.stdout;err=p.stderr;error=None
        except subprocess.TimeoutExpired as exc:
            code=None;out=exc.stdout or b'';err=exc.stderr or b'';error='READ_ONLY_QUERY_TIMEOUT'
        except OSError as exc:
            code=None;out=b'';err=str(exc).encode();error=type(exc).__name__
        assert len(out)+len(err)<=1048576
        op=folder/(key+'.stdout.raw');ep=folder/(key+'.stderr.raw');op.write_bytes(out);ep.write_bytes(err)
        row={'id':key,'argv':argv,'target':target,'identity':dict(identity),'start_utc':start,'end_utc':utc(),
            'elapsed_seconds':time.perf_counter()-tick,'exit_code':code,'error':error,'Linux_boot_id':None,
            'stdout_raw':str(op),'stderr_raw':str(ep),'stdout_text':decode(out,wsl),'stderr_text':decode(err,wsl),
            'stdout_bytes':len(out),'stderr_bytes':len(err),'stdout_sha256':hashlib.sha256(out).hexdigest(),
            'stderr_sha256':hashlib.sha256(err).hexdigest()}
        records.append(row);return row
    ps=str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe')
    wsl=str(Path(os.environ['SystemRoot'])/'System32/wsl.exe')
    boot_script="""[Console]::OutputEncoding=New-Object System.Text.UTF8Encoding $false
$ErrorActionPreference='Stop'
$os=Get-CimInstance Win32_OperatingSystem
$i=[Security.Principal.WindowsIdentity]::GetCurrent()
[pscustomobject]@{HostName=$env:COMPUTERNAME;User=$i.Name;SID=$i.User.Value;Elevated=([Security.Principal.WindowsPrincipal]$i).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator);HostBootUTC=$os.LastBootUpTime.ToUniversalTime().ToString('o')} | ConvertTo-Json -Compress
"""
    host=capture('H01_IDENTITY',[ps,'-NoLogo','-NoProfile','-NonInteractive','-Command',boot_script],'host identity/boot read')
    if host['exit_code']==0:
        doc=json.loads(host['stdout_text']);identity.update({'SID':doc['SID'],'elevated':doc['Elevated'],'host_boot_time':doc['HostBootUTC']})
    listing=capture('H02_WSL_LIST',[wsl,'--list','--verbose'],'registered distro state/version',True)
    running=capture('H03_WSL_RUNNING',[wsl,'--list','--running','--quiet'],'running distro metadata only',True)
    capture('H04_WSL_VERSION',[wsl,'--version'],'installed WSL/kernel interface version',True)
    capture('H05_WSL_STATUS',[wsl,'--status'],'default WSL configuration metadata',True)
    start=utc();registration=[];reg_error=None
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Lxss',0,winreg.KEY_READ) as base:
            for i in range(winreg.QueryInfoKey(base)[0]):
                name=winreg.EnumKey(base,i)
                with winreg.OpenKey(base,name,0,winreg.KEY_READ) as sub:
                    values={}
                    for j in range(winreg.QueryInfoKey(sub)[1]):
                        key,value,_=winreg.EnumValue(sub,j)
                        if key in ('DistributionName','Version','BasePath','VhdFileName','DefaultUid','Flags'):values[key]=value
                    if values.get('DistributionName')=='Ubuntu-24.04':registration.append({'registry_key':name,**values})
    except OSError as exc:reg_error={'type':type(exc).__name__,'message':str(exc)}
    old=read(PREVIOUS/'evidence/HOST_WSL_REGISTRATION.json')['records']
    identity_match=len(registration)==len(old)==1 and all(registration[0].get(k)==old[0].get(k)
        for k in ('registry_key','DistributionName','Version','BasePath','VhdFileName'))
    save('DISTRO_IDENTITY.json',{'API':'HKCU Lxss KEY_READ','identity':identity,'start_utc':start,'end_utc':utc(),
        'records':registration,'error':reg_error,'previous_identity_match':identity_match,
        'verdict':'DISTRO_IDENTITY_CONFIRMED' if identity_match else 'DISTRO_IDENTITY_UNRESOLVED','Linux_boot_id':None})
    tools_script="""[Console]::OutputEncoding=New-Object System.Text.UTF8Encoding $false
$names=@('Get-VHD','7z.exe','7zz.exe','7za.exe','qemu-img.exe','tar.exe')
$found=@(foreach($n in $names){Get-Command $n -ErrorAction SilentlyContinue | Select-Object Name,Source,CommandType})
$modules=@(Get-Module -ListAvailable -Name Hyper-V | Select-Object Name,Path)
$candidates=@('C:\\Program Files\\7-Zip\\7z.exe','C:\\Program Files (x86)\\7-Zip\\7z.exe')
$files=@(foreach($p in $candidates){if(Test-Path -LiteralPath $p){Get-Item -LiteralPath $p | Select-Object FullName,Length}})
[pscustomobject]@{Commands=$found;HyperVModules=$modules;Known7ZipFiles=$files}|ConvertTo-Json -Compress -Depth 5
"""
    tools=capture('H06_OFFLINE_TOOL_INVENTORY',[ps,'-NoLogo','-NoProfile','-NonInteractive','-Command',tools_script],
        'already installed read-only VHD tools, no imports/install')
    api_start=utc();vhd=None;vhd_error=None;volume=None
    if identity_match:
        p=Path(registration[0]['BasePath'])/registration[0].get('VhdFileName','ext4.vhdx')
        kernel=ctypes.WinDLL('kernel32',use_last_error=True)
        kernel.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE]
        kernel.CreateFileW.restype=wintypes.HANDLE
        kernel.GetFileInformationByHandleEx.argtypes=[wintypes.HANDLE,ctypes.c_int,ctypes.c_void_p,wintypes.DWORD]
        kernel.GetFileInformationByHandleEx.restype=wintypes.BOOL
        kernel.CloseHandle.argtypes=[wintypes.HANDLE];kernel.CloseHandle.restype=wintypes.BOOL
        class Standard(ctypes.Structure):
            _fields_=[('AllocationSize',ctypes.c_longlong),('EndOfFile',ctypes.c_longlong),
                ('NumberOfLinks',wintypes.DWORD),('DeletePending',wintypes.BOOLEAN),('Directory',wintypes.BOOLEAN)]
        try:
            st=p.stat();handle=kernel.CreateFileW(str(p),0x80,1|2|4,None,3,0,None)
            if handle==ctypes.c_void_p(-1).value:raise ctypes.WinError(ctypes.get_last_error())
            try:
                info=Standard()
                if not kernel.GetFileInformationByHandleEx(handle,1,ctypes.byref(info),ctypes.sizeof(info)):
                    raise ctypes.WinError(ctypes.get_last_error())
                vhd={'path':str(p),'file_size':st.st_size,'allocation_size_host_bytes':info.AllocationSize,
                    'EndOfFile':info.EndOfFile,'links':info.NumberOfLinks,'file_attributes':st.st_file_attributes,
                    'sparse_attribute':bool(st.st_file_attributes&0x200),'mtime_ns':st.st_mtime_ns,
                    'API':'CreateFileW FILE_READ_ATTRIBUTES, shareR/W/delete, OPEN_EXISTING; GetFileInformationByHandleEx FileStandardInfo',
                    'file_content_read':False,'file_write_access_requested':False,'VHD_type':None,'virtual_capacity':None,
                    'future_physical_capacity_reserved':None}
            finally:kernel.CloseHandle(handle)
            label=ctypes.create_unicode_buffer(261);fs=ctypes.create_unicode_buffer(261)
            serial=wintypes.DWORD();max_name=wintypes.DWORD();flags=wintypes.DWORD()
            kernel.GetVolumeInformationW.argtypes=[wintypes.LPCWSTR,wintypes.LPWSTR,wintypes.DWORD,
                ctypes.POINTER(wintypes.DWORD),ctypes.POINTER(wintypes.DWORD),ctypes.POINTER(wintypes.DWORD),wintypes.LPWSTR,wintypes.DWORD]
            kernel.GetVolumeInformationW.restype=wintypes.BOOL
            if not kernel.GetVolumeInformationW('D:\\',label,261,ctypes.byref(serial),ctypes.byref(max_name),ctypes.byref(flags),fs,261):raise ctypes.WinError()
            kernel.GetDiskFreeSpaceW.argtypes=[wintypes.LPCWSTR]+[ctypes.POINTER(wintypes.DWORD)]*4
            sectors=wintypes.DWORD();sector_bytes=wintypes.DWORD();free=wintypes.DWORD();total=wintypes.DWORD()
            if not kernel.GetDiskFreeSpaceW('D:\\',ctypes.byref(sectors),ctypes.byref(sector_bytes),ctypes.byref(free),ctypes.byref(total)):raise ctypes.WinError()
            unit=sectors.value*sector_bytes.value
            volume={'drive':'D:','filesystem':fs.value,'serial':serial.value,'flags':flags.value,
                'allocation_unit':unit,'free_clusters':free.value,'total_clusters':total.value,
                'free_bytes_snapshot':free.value*unit,'supports_quotas':bool(flags.value&0x20),
                'free_snapshot_is_reserved_floor':False,'guest_allocation_unit':None}
        except OSError as exc:vhd_error={'type':type(exc).__name__,'message':str(exc),'winerror':getattr(exc,'winerror',None)}
    save('HOST_VHD_ALLOCATION.json',{'identity':identity,'start_utc':api_start,'end_utc':utc(),
        'VHD':vhd,'volume':volume,'error':vhd_error,'no_attach_or_mount':True,'Linux_boot_id':None})
    host_config=Path(os.environ['USERPROFILE'])/'.wslconfig';cfg=None
    if host_config.is_file():
        raw=host_config.read_bytes();assert len(raw)<=65536
        target=folder/'HOST_DOT_WSLCONFIG.raw';target.write_bytes(raw)
        cfg={'path':str(host_config),'copy':str(target),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
            'scope':'host-only .wslconfig; does not substitute guest /etc/wsl.conf'}
    save('HOST_WSL_CONFIG_REFERENCE.json',{'present':cfg is not None,'file':cfg,'guest_wsl_conf_obtained':False})
    disk_script="""[Console]::OutputEncoding=New-Object System.Text.UTF8Encoding $false
$ErrorActionPreference='Stop'
$d=Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='D:'"
$rows=@(foreach($p in @(Get-CimAssociatedInstance -InputObject $d -Association Win32_LogicalDiskToPartition)){
 foreach($x in @(Get-CimAssociatedInstance -InputObject $p -Association Win32_DiskDriveToDiskPartition)){
  [pscustomobject]@{Drive='D:';Partition=$p.DeviceID;DiskIndex=$x.Index;Model=$x.Model;Size=$x.Size}
 }})
ConvertTo-Json -InputObject $rows -Compress
"""
    capture('H07_DISK_MAPPING',[ps,'-NoLogo','-NoProfile','-NonInteractive','-Command',disk_script],
        'D: VHD and host_control physical partition/disk')
    capture('H08_QUOTA_READ',['fsutil.exe','quota','query','D:'],'D: quota read; no elevation')
    save('HOST_PREFLIGHT_RESULTS.json',{'schema':'DCL-READ1-HOST-PREFLIGHT/1','identity':identity,
        'commands':records,'distro_identity_confirmed':identity_match,
        'WSL_running_text':running['stdout_text'].strip(),'WSL_list_text':listing['stdout_text'],
        'offline_tool_inventory':json.loads(tools['stdout_text']) if tools['exit_code']==0 else None,
        'VHD_allocation_query_succeeded':vhd is not None,'WSL_start_calls':0,'Linux_exec_calls':0,
        'configuration_writes':0,'DCL_service_actions':0,'allocation_tests':0,'source_edits':0})
    print(json.dumps({'host_commands':len(records),'identity_match':identity_match,'running':running['stdout_text'].strip(),
        'VHD':vhd,'volume':volume,'start_calls':0,'Linux_exec':0},ensure_ascii=True))

if __name__=='__main__':main()
