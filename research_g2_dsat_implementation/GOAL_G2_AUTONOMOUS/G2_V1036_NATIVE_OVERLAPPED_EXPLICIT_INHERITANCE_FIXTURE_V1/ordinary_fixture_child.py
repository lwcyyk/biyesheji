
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
raw=sys.stdin.buffer.read(16)
if len(raw)!=16:
    raise SystemExit(17)
record={'pid':os.getpid(),'stdin':handle(0xfffffff6),'stdout':handle(0xfffffff5),
        'stderr':handle(0xfffffff4),'nonce':raw.hex()}
os.write(1,(json.dumps(record,sort_keys=True)+'\n').encode('ascii'))
os.write(2,b'ordinary fixture stderr\n')
