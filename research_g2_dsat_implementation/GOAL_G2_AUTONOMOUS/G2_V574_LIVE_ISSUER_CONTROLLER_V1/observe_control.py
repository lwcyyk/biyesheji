"""Independent ordinary-fixture observer. Each frozen input is attempted once.

An unresolved original, stream or close remains held by this process. This
observer never terminates a resumed controller or restarts an attempt.
"""
from pathlib import Path
from hashlib import sha256
import ctypes as ct
from ctypes import wintypes as wt
import json
import os
import queue
import subprocess
import sys
import threading
import time

HERE=Path(__file__).resolve().parent
DIRECTORY=HERE/'CONTROL'
kernel=ct.WinDLL('kernel32',use_last_error=True)
kernel.GetCurrentProcess.restype=wt.HANDLE
kernel.DuplicateHandle.argtypes=[wt.HANDLE,wt.HANDLE,wt.HANDLE,ct.POINTER(wt.HANDLE),wt.DWORD,wt.BOOL,wt.DWORD]
kernel.DuplicateHandle.restype=wt.BOOL
kernel.GetProcessId.argtypes=[wt.HANDLE]
kernel.GetProcessId.restype=wt.DWORD
kernel.GetProcessTimes.argtypes=[wt.HANDLE,*([ct.POINTER(wt.FILETIME)]*4)]
kernel.GetProcessTimes.restype=wt.BOOL
kernel.QueryFullProcessImageNameW.argtypes=[wt.HANDLE,wt.DWORD,wt.LPWSTR,ct.POINTER(wt.DWORD)]
kernel.QueryFullProcessImageNameW.restype=wt.BOOL
kernel.WaitForSingleObject.argtypes=[wt.HANDLE,wt.DWORD]
kernel.WaitForSingleObject.restype=wt.DWORD
kernel.CloseHandle.argtypes=[wt.HANDLE]
kernel.CloseHandle.restype=wt.BOOL

class Meter:
    def __init__(self):self.calls={};self.held=[];self.files=0;self.writes=0;self.reads=0
    def call(self,name,fn,*args,**kwargs):
        self.calls[name]=self.calls.get(name,0)+1
        return fn(*args,**kwargs)
    def record(self,path,body):
        self.call('record_create_reservation',lambda:None)
        self.files+=1
        with path.open('xb',buffering=0) as out:
            self.call('record_write',lambda:None);self.writes+=len(body)
            if out.write(body)!=len(body):raise OSError('SHORT_EVIDENCE_WRITE')
            self.call('record_flush',os.fsync,out.fileno())
            self.call('record_close',lambda:None)
        return {'path':str(path),'bytes':len(body),'sha256':sha256(body).hexdigest()}
    def json(self,path,value):
        return self.record(path,(json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii'))

def require(value,label):
    if not value:raise RuntimeError(label)

def ft(value):return value.dwHighDateTime<<32|value.dwLowDateTime

def fingerprint(meter,handle):
    times=[wt.FILETIME() for _ in range(4)]
    require(meter.call('GetProcessTimes',kernel.GetProcessTimes,handle,*map(ct.byref,times)),'OBSERVER_TIMES')
    path=ct.create_unicode_buffer(4096);length=wt.DWORD(len(path))
    require(meter.call('QueryFullProcessImageNameW',kernel.QueryFullProcessImageNameW,
                       handle,0,path,ct.byref(length)),'OBSERVER_IMAGE')
    return {'pid':meter.call('GetProcessId',kernel.GetProcessId,handle),
            'created':str(ft(times[0])),'exited':str(ft(times[1])),'image':path.value,
            'wait':meter.call('WaitForSingleObject',kernel.WaitForSingleObject,handle,0)}

class Capture:
    def __init__(self,pipe,cap,meter,lines=None):
        self.pipe=pipe;self.cap=cap;self.meter=meter;self.lines=lines
        self.raw=bytearray();self.requests=0;self.eof=False;self.issue=None
        self.done=threading.Event();self.thread=threading.Thread(target=self.run,daemon=False)
    def run(self):
        pending=bytearray()
        try:
            while True:
                self.requests+=4096
                self.meter.call('outer_stream_read',lambda:None)
                data=self.pipe.read(4096)
                if not data:self.eof=True;break
                require(len(self.raw)+len(data)<=self.cap,'OBSERVER_STREAM_CAP')
                self.raw.extend(data)
                if self.lines is not None:
                    pending.extend(data)
                    while b'\n' in pending:
                        line,_,pending=pending.partition(b'\n')
                        self.lines.put(line)
            require(not pending,'OBSERVER_TRUNCATED_CONTROL_LINE')
        except Exception as error:self.issue={'type':type(error).__name__,'message':str(error)[:160]}
        finally:self.done.set()

def main(case):
    require(case in ('normal','refusal'),'FROZEN_INPUT_REQUIRED')
    meter=Meter();directory=DIRECTORY/case
    build=json.loads((DIRECTORY/'build.2.actual.json').read_text(encoding='utf-8'))
    executable=DIRECTORY/'control.exe'
    image=executable.open('rb',buffering=0)
    source=image.read(245761);meter.reads+=len(source)
    require(len(source)==build['binary']['bytes'] and sha256(source).hexdigest()==build['binary']['sha256'],
            'ACTUAL_BUILD_BINDING')
    slot=directory/'observer.slot.json'
    meter.json(slot,{'schema':'g2-v574-fixture-attempt/1','input':case,'build':build['binary'],
                     'formal_native_starts':0,'create_limit':1,'automatic_retries':0})
    result={'schema':'g2-v574-independent-fixture/1','input':case,'state':'UNKNOWN_NO_RETRY',
            'formal_native_starts':0,'automatic_retries':0,'build':build['binary']}
    original=None;query=None;captures=[];terminal=False;lines=queue.Queue()
    try:
        args=[str(executable),'--send-'+case]
        original=meter.call('CreateProcess_via_Popen',subprocess.Popen,args,stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0)
        captures=[Capture(original.stdout,8192,meter,lines),Capture(original.stderr,8192,meter)]
        for stream in captures:stream.thread.start()
        line=lines.get(timeout=12)
        birth=json.loads(line)
        require(birth['event']=='ENTRY_BORN_SUSPENDED','ORIGINAL_BIRTH_BANNER')
        result['controller_pid']=original.pid
        result['birth_event']=birth
        query=wt.HANDLE()
        current=meter.call('GetCurrentProcess',kernel.GetCurrentProcess)
        require(meter.call('DuplicateHandle_original_Entry',kernel.DuplicateHandle,wt.HANDLE(int(original._handle)),
                           wt.HANDLE(int(birth['original_handle'])),current,ct.byref(query),0x101000,False,0),
                'OBSERVER_ORIGINAL_DUPLICATE')
        meter.held.append(query)
        observed=fingerprint(meter,query)
        require(observed['pid']==birth['pid'] and observed['created']==birth['created'] and
                observed['exited']=='0' and observed['wait']==258 and
                Path(observed['image'])==executable,'INDEPENDENT_SAME_LIVE_ENTRY')
        result['independent_original_before_ack']=observed
        acknowledgement=f"ACK {observed['pid']} {observed['created']}\n".encode('ascii')
        meter.call('observer_ack_write',lambda:None)
        require(original.stdin.write(acknowledgement)==len(acknowledgement),'ACK_WRITE_RETURN')
        meter.writes+=len(acknowledgement)
        meter.call('observer_ack_close',original.stdin.close)
        original.wait(timeout=30);terminal=True
        for stream in captures:require(stream.done.wait(5) and stream.eof and not stream.issue,'OUTER_DUAL_EOF')
        result['original_exit']=original.returncode
        result['independent_original_terminal']=fingerprint(meter,query)
        child=result['independent_original_terminal']
        require(child['pid']==observed['pid'] and child['created']==observed['created'] and
                int(child['exited'])>=int(child['created']) and child['wait']==0,'ORIGINAL_TERMINAL_BINDING')
        records=[json.loads(row) for row in bytes(captures[0].raw).splitlines()]
        result['controller_result']=records[-1]
        report=records[-1]
        expected='PASS_SHARED_SOURCE_FIRST_REFUSAL' if case=='refusal' else 'PASS_SHARED_LIVE_ENTRY_JOIN'
        require(original.returncode==0 and report['state']==expected and report['observer_bound'] and
                all(report[key] for key in ('original_terminal','originals_released','stdout_eof','stderr_eof',
                                            'root_terminal','sources_final','known_handles_closed')),'CONTROLLER_FINAL')
        for key,filename in (('stdout','entry.status.raw'),('stderr','entry.stderr.raw')):
            raw=(directory/filename).read_bytes();meter.reads+=len(raw)
            require(len(raw)==report[key+'_bytes'] and sha256(raw).hexdigest()==report[key+'_sha256'],
                    'INNER_RAW_RECORD_BINDING')
            result[key]={'path':str(directory/filename),'bytes':len(raw),'sha256':sha256(raw).hexdigest(),'EOF':True}
        require(meter.call('CloseHandle_independent_Entry',kernel.CloseHandle,query),'INDEPENDENT_CLOSE')
        meter.held.remove(query);query=None
        result['state']='PASS_ORDINARY_SHARED_CONTROLLER_'+case.upper()
    except Exception as error:
        result['issue']={'type':type(error).__name__,'message':str(error)[:256]}
        if original is not None and not terminal:
            meter.json(directory/'observer.pending.json',result)
            # Preserve original launcher/query handles and live stream readers.
            threading.Event().wait()
    for index,stream in enumerate(captures):
        result[('outer_stdout','outer_stderr')[index]]={**meter.record(
            directory/('controller.stdout.raw' if index==0 else 'controller.stderr.raw'),bytes(stream.raw)),
            'EOF':stream.eof,'read_requested':stream.requests,'issue':stream.issue}
        require(meter.call('outer_pipe_close',stream.pipe.close) is None,'OUTER_CLOSE')
    if query is not None:
        require(meter.call('CloseHandle_after_terminal_failure',kernel.CloseHandle,query),'CLOSE_AFTER_FAILURE')
        meter.held.remove(query)
    if original is not None:
        require(terminal,'RELEASE_REQUIRES_REAL_TERMINAL')
        meter.call('CloseHandle_controller_original',original._handle.Close)
    meter.call('source_pin_close',image.close)
    result['observer_snapshot_before_final_record']={'calls':meter.calls,'known_files':meter.files,
        'requested_write_bytes':meter.writes,'input_read_bytes':meter.reads,'live_query_handles':len(meter.held)}
    result['final_record_suffix']={'file_creations':1,'open_write_flush_close_calls':4,
        'write_bytes':'actual final record length; independently count after seal'}
    meter.json(directory/'observer.actual.json',result)
    print(json.dumps({'state':result['state'],'input':case,'path':str(directory/'observer.actual.json')},ensure_ascii=True))
    return 0 if result['state'].startswith('PASS_') else 2

if __name__=='__main__':raise SystemExit(main(sys.argv[1]))
