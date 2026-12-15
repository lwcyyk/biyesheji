"""Bounded listing through an existing archive tool; no extraction or activation."""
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

def main():
    assert not(E/'OFFLINE_ARCHIVE_LIST_RESULT.json').exists()
    tool=Path(r'C:\Program Files\7-Zip\7z.exe')
    vhd=Path(read(E/'HOST_VHD_ALLOCATION.json')['VHD']['path'])
    argv=[str(tool),'l','-slt','-ba',str(vhd)]
    start=datetime.now(timezone.utc).isoformat();tick=time.perf_counter()
    p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW)
    q=queue.Queue();streams={'stdout':bytearray(),'stderr':bytearray()};finished=set();limit=None
    def pump(label,stream):
        while True:
            block=stream.read(4096)
            if not block:break
            q.put((label,block))
        q.put((label,None))
    for label,stream in [('stdout',p.stdout),('stderr',p.stderr)]:
        threading.Thread(target=pump,args=(label,stream),daemon=True).start()
    while len(finished)<2:
        if time.perf_counter()-tick>20 and limit is None:limit='HOST_QUERY_TIME_LIMIT';p.terminate()
        try:label,block=q.get(timeout=.1)
        except queue.Empty:
            if time.perf_counter()-tick>25:break
            continue
        if block is None:finished.add(label);continue
        if sum(len(v) for v in streams.values())+len(block)>2097152:
            if limit is None:limit='HOST_QUERY_OUTPUT_LIMIT';p.terminate()
        else:streams[label].extend(block)
    try:code=p.wait(timeout=3)
    except subprocess.TimeoutExpired:p.kill();code=p.wait(timeout=3)
    output={}
    for name,buffer in streams.items():
        raw=bytes(buffer);path=E/'HOST_RAW'/('H09_OFFLINE_LIST.'+name+'.raw');path.write_bytes(raw)
        try:text=raw.decode('utf-8-sig')
        except UnicodeDecodeError:text=raw.decode('oem')
        output[name]={'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'text':text}
    save('OFFLINE_ARCHIVE_LIST_RESULT.json',{'argv':argv,'target':str(vhd),'tool':record(tool),
        'identity':read(E/'HOST_PREFLIGHT_RESULTS.json')['identity'],'start_utc':start,
        'end_utc':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.perf_counter()-tick,
        'Linux_boot_id':None,'exit_code':code,'limit':limit,'output':output,
        'operation':'list only; no extraction, attach, mount, install or WSL execution',
        'start_calls':0,'Linux_exec':0})
    print(json.dumps({'exit_code':code,'limit':limit,'stdout':output['stdout']['text'],
        'stderr':output['stderr']['text']},ensure_ascii=True))

if __name__=='__main__':main()
