
import ctypes
import json
import msvcrt
import os
import sys
handle=ctypes.WinDLL(r'C:\Windows\System32\kernel32.dll').GetStdHandle
handle.argtypes=[ctypes.c_uint32]
handle.restype=ctypes.c_void_p
for fd in (0,1,2):
    msvcrt.setmode(fd,os.O_BINARY)
from hashlib import sha256
args=[int(value) for value in sys.argv[1:]]
if len(args)!=4:
    raise SystemExit(16)
raw=sys.stdin.buffer.read(16)
if len(raw)!=16:
    raise SystemExit(17)
ack=os.fdopen(msvcrt.open_osfhandle(args[0],os.O_RDONLY|os.O_BINARY),'rb',buffering=0)
ack_raw=ack.read(16)
if len(ack_raw)!=16:
    raise SystemExit(18)
verified_sources=[]
for value in args[1:3]:
    with os.fdopen(msvcrt.open_osfhandle(value,os.O_RDONLY|os.O_BINARY),'rb',buffering=0) as source:
        stat=os.fstat(source.fileno())
        data=source.read(64)
        if source.read(1):
            raise SystemExit(19)
        verified_sources.append({'bytes':len(data),'sha256':sha256(data).hexdigest(),
                                 'volume':str(stat.st_dev),'file_index':str(stat.st_ino)})
pid_api=ctypes.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True).GetProcessId
pid_api.argtypes=[ctypes.c_void_p]
pid_api.restype=ctypes.c_uint32
parent_pid=pid_api(args[-1])
closer=ctypes.WinDLL(r'C:\Windows\System32\kernel32.dll').CloseHandle
closer.argtypes=[ctypes.c_void_p]
parent_copy_closed=bool(closer(args[-1]))
record={'pid':os.getpid(),'stdin':handle(0xfffffff6),'stdout':handle(0xfffffff5),
        'stderr':handle(0xfffffff4),'nonce':raw.hex(),'ack_nonce':ack_raw.hex(),
        'source_facts':verified_sources,'parent_pid_from_copy':parent_pid,'parent_copy_closed':parent_copy_closed}
record['event']='FIXTURE_SEVEN_SLOTS_VERIFIED'
os.write(1,(json.dumps(record,sort_keys=True)+'\n').encode('ascii'))
with ack:
    for index in range(8192):
        if ack.read(1)!=b'Q':
            raise SystemExit(20)
        os.write(2,b'q')
