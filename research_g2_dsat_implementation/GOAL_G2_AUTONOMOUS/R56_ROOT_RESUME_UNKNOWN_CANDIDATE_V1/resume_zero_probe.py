import ctypes,json,os
from ctypes import wintypes as w
k=ctypes.WinDLL('kernel32',use_last_error=True);k.GetCurrentThread.argtypes=[];k.GetCurrentThread.restype=w.HANDLE;k.GetCurrentThreadId.argtypes=[];k.GetCurrentThreadId.restype=w.DWORD;k.ResumeThread.argtypes=[w.HANDLE];k.ResumeThread.restype=w.DWORD
thread=k.GetCurrentThread();tid=k.GetCurrentThreadId();ctypes.set_last_error(0);previous=k.ResumeThread(thread);error=ctypes.get_last_error();result={'state':'PASS_ALREADY_RUNNING' if previous==0 else 'UNKNOWN','process_id':os.getpid(),'thread_id':tid,'prior_suspend_count':int(previous),'last_error':int(error),'resume_calls':1,'scope':'CURRENT_RUNNING_THREAD_ONLY','formal_starts':0};print(json.dumps(result,separators=(',',':')));raise SystemExit(0 if previous==0 else 2)
