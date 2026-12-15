"""One normal local metadata control on a CreateNamedPipe-origin read server."""
import ast,ctypes,hashlib,json,os,subprocess,time,uuid
from ctypes import wintypes as w
from pathlib import Path
R=Path(__file__).resolve().parent
D=R/'R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V2'
assert not D.exists()
PYTHON=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
ABI=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20\g2_platform_abi.cp312-win_amd64.pyd')
assert hashlib.sha256(PYTHON.read_bytes()).hexdigest()=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
assert hashlib.sha256(ABI.read_bytes()).hexdigest()=='b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f'
CHILD=r'''import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1]);import g2_platform_abi as abi
server=int(sys.argv[2]);expected_pid=int(sys.argv[3]);expected_birth=sys.argv[4]
assert sys.stdin.buffer.read(1)==b'G'
events=[];owned=[server]
def call(op,*args):
    frame=abi.Frame();abi.invoke(frame,op,args);saved=frame.snapshot();events.append(saved);frame.ack();return saved
result={'schema':'r56-named-server-receiver-peer-child/1','state':'UNKNOWN','formal_authority':False}
try:
    flags=bytearray(4);assert call(38,server,flags)['raw_return']==1
    assert int.from_bytes(flags,'little')==1
    basic=bytearray(56);assert call(45,server,basic)['raw_return']==0
    result['server_access']=int.from_bytes(basic[4:8],'little')
    assert result['server_access']==0x120089
    assert call(4,server,1,0)['raw_return']==1
    peer=bytearray(4);query=call(54,server,peer)
    result['peer_query']={'returned':query['raw_return'],'error':query['last_error'],'pid':int.from_bytes(peer,'little')}
    assert query['raw_return']==1 and int.from_bytes(peer,'little')==expected_pid
    process=call(20,0x101000,False,expected_pid)
    assert process['raw_return'] and process['effect']==2
    parent=process['handle0'];owned.append(parent)
    times=[bytearray(8) for _ in range(4)]
    assert call(13,parent,*times)['raw_return']==1
    assert str(int.from_bytes(times[0],'little'))==expected_birth and int.from_bytes(times[1],'little')==0
    assert call(16,parent,0)['raw_return']==258
    raw,count=bytearray(8),bytearray(4)
    read=call(22,server,raw,8,count,None)
    assert read['raw_return']==1 and int.from_bytes(count,'little')==7 and bytes(raw[:7])==b'{"z":0}'
    eof_raw,eof_count=bytearray(1),bytearray(4)
    eof=call(22,server,eof_raw,1,eof_count,None)
    assert eof['raw_return']==0 and eof['last_error']==109 and int.from_bytes(eof_count,'little')==0
    after=bytearray(4);again=call(54,server,after)
    assert again['raw_return']==1 and int.from_bytes(after,'little')==expected_pid
    result.update(state='PASS_SCOPED_SERVER_HANDLE_PEER_AFTER_CLIENT_CLOSE',body_hex=bytes(raw[:7]).hex(),
       eof_error=eof['last_error'],peer_after_eof=int.from_bytes(after,'little'),parent_birth=expected_birth,
       source_handle_origin='CreateNamedPipeW server, inherited',sender_authority='NOT_QUALIFIED_ORDINARY_FIXTURE')
except BaseException as error:result['issue']={'type':type(error).__name__,'message':str(error)[:256]}
finally:
    result['closes']=[]
    while owned:
        h=owned[-1];closed=call(19,h)['raw_return']==1
        result['closes'].append({'handle':str(h),'returned':closed})
        if not closed:break
        owned.pop()
    result['remaining_owned']=len(owned);result['events']=events
print(json.dumps(result,separators=(',',':')),flush=True)
'''
ast.parse(CHILD)
k=ctypes.WinDLL('kernel32',use_last_error=True)
k.CreateNamedPipeW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,w.DWORD,w.DWORD,w.DWORD,w.DWORD,ctypes.c_void_p];k.CreateNamedPipeW.restype=w.HANDLE
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE
k.ConnectNamedPipe.argtypes=[w.HANDLE,ctypes.c_void_p];k.ConnectNamedPipe.restype=w.BOOL
k.WriteFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.WriteFile.restype=w.BOOL
k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
k.GetCurrentProcess.restype=w.HANDLE
k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
class SA(ctypes.Structure):_fields_=[('size',w.DWORD),('descriptor',ctypes.c_void_p),('inherit',w.BOOL)]
def stamps(handle):
    values=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(handle,*map(ctypes.byref,values))
    n=lambda v:str((v.dwHighDateTime<<32)|v.dwLowDateTime)
    return {'created':n(values[0]),'exited':n(values[1])}
D.mkdir()
def save(name,data):
    with (D/name).open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
save('child.py.txt',CHILD.encode());save('slot',b'ONE_NORMAL_SERVER_ORIGIN_METADATA_CONTROL\n')
pipe_name='\\\\.\\pipe\\G2R56ServerOrigin-'+uuid.uuid4().hex
sa=SA(ctypes.sizeof(SA),None,False)
server=k.CreateNamedPipeW(pipe_name,1|0x80000,8,1,0,8192,0,ctypes.byref(sa))
assert server and server!=ctypes.c_void_p(-1).value
client=k.CreateFileW(pipe_name,0x40000000,0,None,3,0,None)
assert client and client!=ctypes.c_void_p(-1).value
connected=bool(k.ConnectNamedPipe(server,None));connect_error=0 if connected else ctypes.get_last_error()
assert connected or connect_error==535
k.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD]
k.DuplicateHandle.restype=w.BOOL
copy=w.HANDLE()
assert k.DuplicateHandle(k.GetCurrentProcess(),server,k.GetCurrentProcess(),ctypes.byref(copy),0x120089,True,0) and copy.value
assert k.CloseHandle(server)
server=copy.value
initial=stamps(k.GetCurrentProcess())
startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':[server]}
p=subprocess.Popen([str(PYTHON),'-I','-S','-B','-u','-X','utf8','-c',CHILD,str(ABI.parent),str(server),str(os.getpid()),initial['created']],
 stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,close_fds=True,
 creationflags=subprocess.CREATE_NO_WINDOW)
result={'schema':'r56-named-server-receiver-peer-control/1','state':'UNKNOWN','pid':p.pid,
 'server_handle_hardening':'inherited FILE_GENERIC_READ duplicate; original creator handle closed',
 'historical_V1':'UNKNOWN_PRESERVED', 'parent_pid':os.getpid(),'parent_initial':initial,'child_initial':stamps(p._handle),
 'formal_native_starts':0,'formal_admission_calls':0,'new_jobs':0,'elevations':0,'management_provider_calls':0,
 'credential_reads':0,'protected_writes':0,'pipe_existing_acl_changes':0,'pipe_security':'default normal-token ephemeral pipe; authority not qualified',
 'server_origin':'CreateNamedPipeW PIPE_ACCESS_INBOUND | FILE_FLAG_FIRST_PIPE_INSTANCE; PIPE_REJECT_REMOTE_CLIENTS',
 'connect_returned':connected,'connect_error':connect_error,'source_body':b'{"z":0}'.hex()}
try:
    body=ctypes.create_string_buffer(b'{"z":0}');count=w.DWORD()
    assert k.WriteFile(client,body,7,ctypes.byref(count),None) and count.value==7
    assert k.CloseHandle(client);client=None
    assert k.CloseHandle(server);server=None
    result['parent_pipe_ends_closed_before_child_query']=True
    out,err=p.communicate(b'G',timeout=15)
    save('stdout.raw',out);save('stderr.raw',err)
    result['child_terminal']=stamps(p._handle);result['exit']=p.returncode
    result['stdout_eof_via_communicate']=result['stderr_eof_via_communicate']=True
    result['stdout']={'bytes':len(out),'sha256':hashlib.sha256(out).hexdigest()}
    result['stderr']={'bytes':len(err),'sha256':hashlib.sha256(err).hexdigest()}
    decoded=json.loads(out);result['child']=decoded
    if (p.returncode==0 and not err and decoded['state']=='PASS_SCOPED_SERVER_HANDLE_PEER_AFTER_CLIENT_CLOSE'
        and decoded['remaining_owned']==0 and all(x['returned'] for x in decoded['closes'])):
        assert result['child_initial']['created']==result['child_terminal']['created'] and result['child_terminal']['exited']!='0'
        result['state']='PASS_SCOPED_DOCUMENTED_SERVER_ORIGIN_AND_EOF'
finally:
    if p.poll() is None:
        print('UNKNOWN_ORIGINAL_PROCESS_RETAINED_NO_RESTART',flush=True)
        p.communicate()
    p._handle.Close();result['original_child_handle_released_after_terminal']=True
    for h in (client,server):
        if h:assert k.CloseHandle(h)
    save('actual.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps({'state':result['state'],'exit':result.get('exit'),'peer':result.get('child',{}).get('peer_query')}))
