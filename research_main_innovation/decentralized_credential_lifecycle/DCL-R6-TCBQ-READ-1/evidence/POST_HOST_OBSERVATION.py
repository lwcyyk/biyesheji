"""Read host state/log availability after the single guest session; no WSL exec."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import os
import subprocess
import time
from BASELINE_AND_INPUTS import E,read,save

def main():
    assert not(E/'POST_HOST_OBSERVATION.json').exists()
    identity=read(E/'HOST_PREFLIGHT_RESULTS.json')['identity'];records=[]
    wsl=str(Path(os.environ['SystemRoot'])/'System32/wsl.exe')
    ps=str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe')
    script="""[Console]::OutputEncoding=New-Object System.Text.UTF8Encoding $false
$ErrorActionPreference='Stop'
$service=Get-Service -Name EventLog
if($service.Status -ne 'Running'){[pscustomobject]@{Status='SKIPPED_EVENTLOG_NOT_RUNNING';ServiceAction='NONE'}|ConvertTo-Json -Compress;exit 0}
$rows=@();$errors=@()
foreach($pattern in @('Microsoft-Windows-Lxss*','Microsoft-Windows-Subsystem-Linux*','Microsoft-Windows-Hyper-V-Compute*')){
 try{
  foreach($log in @(Get-WinEvent -ListLog $pattern -ErrorAction Stop)){
   $rows += [pscustomobject]@{Pattern=$pattern;LogName=$log.LogName;Enabled=$log.IsEnabled;RecordCount=$log.RecordCount;FileSize=$log.FileSize;LogFilePath=$log.LogFilePath}
  }
 }catch{$errors += [pscustomobject]@{Pattern=$pattern;Error=$_.Exception.Message;Type=$_.Exception.GetType().Name}}
}
[pscustomobject]@{EventLogService='Running';Logs=$rows;Errors=$errors;ReceiverSpecificChannelQualified=$false;ServiceActions='NONE'}|ConvertTo-Json -Compress -Depth 5
"""
    queries=[('H26_POST_WSL_STATE',[wsl,'--list','--verbose'],'post-query distro metadata; no shutdown'),
        ('H27_HOST_LOG_CAPABILITY',[ps,'-NoLogo','-NoProfile','-NonInteractive','-Command',script],'existing WSL/VM host log metadata only')]
    for key,argv,target in queries:
        start=datetime.now(timezone.utc).isoformat();tick=time.perf_counter()
        try:
            p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                timeout=10,creationflags=subprocess.CREATE_NO_WINDOW)
            code=p.returncode;out=p.stdout;err=p.stderr;error=None
        except subprocess.TimeoutExpired as exc:code=None;out=exc.stdout or b'';err=exc.stderr or b'';error='READ_QUERY_TIMEOUT'
        streams={}
        for name,raw in [('stdout',out),('stderr',err)]:
            path=E/'HOST_RAW'/(key+'.'+name+'.raw');path.write_bytes(raw)
            if raw.startswith(b'\xff\xfe'):text=raw.decode('utf-16')
            elif key=='H26_POST_WSL_STATE' and b'\0' in raw:text=raw.decode('utf-16-le')
            else:
                try:text=raw.decode('utf-8-sig')
                except UnicodeDecodeError:text=raw.decode('oem')
            streams[name]={'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'text':text}
        records.append({'id':key,'argv':argv,'target':target,'identity':identity,'start_utc':start,
            'end_utc':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.perf_counter()-tick,
            'exit_code':code,'error':error,'streams':streams,'Linux_boot_id':'a12376c0-ed20-4bb0-ab51-54dfb244c59c (reference to completed session only)'})
    raw=(E/'GUEST_SESSION.stderr.raw').read_bytes()
    session=read(E/'GUEST_SESSION_EXIT.json')
    session['host_stderr_text']=raw.decode('utf-16-le') if b'\0' in raw else raw.decode('utf-8-sig')
    session['host_stderr_encoding']='UTF-16LE' if b'\0' in raw else 'UTF-8'
    save('GUEST_SESSION_EXIT.json',session)
    save('POST_HOST_OBSERVATION.json',{'commands':records,'WSL_shutdown_restart_calls':0,
        'WSL_Linux_exec_calls_added':0,'service_or_log_configuration_actions':0})
    print(json.dumps({'post_queries':len(records),'WSL_state':records[0]['streams']['stdout']['text'],
        'host_log_metadata':records[1]['streams']['stdout']['text'],'additional_Linux_exec':0},ensure_ascii=True))

if __name__=='__main__':main()
