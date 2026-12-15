"""Targeted archive metadata/stdout reads; no image writes or filesystem attach."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import os
import queue
import subprocess
import threading
import time
from BASELINE_AND_INPUTS import E,read,save,record

def query(key,operation,targets,max_bytes=262144,timeout=20,recursive=False):
    assert operation in ('list','read')
    tool=Path(r'C:\Program Files\7-Zip\7z.exe')
    vhd=Path(read(E/'HOST_VHD_ALLOCATION.json')['VHD']['path'])
    registry=E/'OFFLINE_QUERY_REGISTER.json'
    prior=read(registry)['queries'] if registry.exists() else []
    assert all(r['id']!=key for r in prior)
    argv=[str(tool),'l','-slt'] if operation=='list' else [str(tool),'x','-so','-y']
    if recursive:argv.append('-r')
    argv += [str(vhd)]+targets
    before={'bytes':vhd.stat().st_size,'mtime_ns':vhd.stat().st_mtime_ns}
    start=datetime.now(timezone.utc).isoformat();tick=time.perf_counter()
    p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW)
    q=queue.Queue();output={'stdout':bytearray(),'stderr':bytearray()};done=set();limit=None
    def pump(label,stream):
        while True:
            block=stream.read(4096)
            if not block:break
            q.put((label,block))
        q.put((label,None))
    for label,stream in [('stdout',p.stdout),('stderr',p.stderr)]:
        threading.Thread(target=pump,args=(label,stream),daemon=True).start()
    while len(done)<2:
        if time.perf_counter()-tick>timeout and limit is None:limit='HOST_QUERY_TIME_LIMIT';p.terminate()
        try:label,block=q.get(timeout=.1)
        except queue.Empty:
            if time.perf_counter()-tick>timeout+5:break
            continue
        if block is None:done.add(label);continue
        if sum(map(len,output.values()))+len(block)>max_bytes:
            if limit is None:limit='HOST_QUERY_OUTPUT_LIMIT';p.terminate()
        else:output[label].extend(block)
    try:code=p.wait(timeout=3)
    except subprocess.TimeoutExpired:p.kill();code=p.wait(timeout=3)
    streams={}
    for label,buffer in output.items():
        data=bytes(buffer);path=E/'HOST_RAW'/(key+'.'+label+'.raw');path.write_bytes(data)
        streams[label]={'path':str(path),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    after={'bytes':vhd.stat().st_size,'mtime_ns':vhd.stat().st_mtime_ns}
    row={'id':key,'argv':argv,'operation':operation,'targets':targets,'tool':record(tool),
        'identity':read(E/'HOST_PREFLIGHT_RESULTS.json')['identity'],'start_utc':start,
        'end_utc':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.perf_counter()-tick,
        'exit_code':code,'limit':limit,'streams':streams,'VHD_before':before,'VHD_after':after,
        'VHD_metadata_unchanged':before==after,'Linux_boot_id':None,'source_image_write':False,
        'extract_to_guest_or_host_paths':False,'stdout_only_data_copy_to_research_evidence':operation=='read'}
    prior.append(row);save('OFFLINE_QUERY_REGISTER.json',{'queries':prior})
    assert before==after,'SOURCE_IMAGE_METADATA_CHANGED'
    return row

if __name__=='__main__':
    rows=[query('H10_IMAGE_HEADER','list',[r'etc\wsl.conf']),query('H11_GUEST_WSL_CONF','read',[r'etc\wsl.conf'])]
    for row in rows:
        print(json.dumps({'id':row['id'],'exit_code':row['exit_code'],'limit':row['limit'],
            'stdout':Path(row['streams']['stdout']['path']).read_bytes().decode('utf-8-sig',errors='replace')[:12000],
            'stderr':Path(row['streams']['stderr']['path']).read_bytes().decode('utf-8-sig',errors='replace')[:2000]},ensure_ascii=True))
