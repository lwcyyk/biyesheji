import ctypes,datetime,hashlib,json,os,pathlib,subprocess,time,msvcrt
from ctypes import wintypes as w
HERE=pathlib.Path(__file__).resolve().parent;plan=json.loads((HERE/"plan_v2.json").read_bytes());worker=(HERE/"worker.py.txt").read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(worker)==plan["worker_sha256"] and not (HERE/"launch.slot").exists()
PYTHON=pathlib.Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe");assert sha(PYTHON.read_bytes())=="50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
with (HERE/"launch.slot").open("xb") as h:h.write(b"ONE_NEW_SDK_SECTION_READER_CONCURRENT_CONTROL\n");h.flush()
k=ctypes.WinDLL("kernel32",use_last_error=True);a=ctypes.WinDLL("advapi32",use_last_error=True);nt=ctypes.WinDLL("ntdll",use_last_error=True)
def bind(lib,name,restype,*args):
 f=getattr(lib,name);f.restype=restype;f.argtypes=list(args);return f
create=bind(k,"CreateFileW",w.HANDLE,w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE);info=bind(k,"GetFileInformationByHandleEx",w.BOOL,w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD);pathfn=bind(k,"GetFinalPathNameByHandleW",w.DWORD,w.HANDLE,w.LPWSTR,w.DWORD,w.DWORD);read=bind(k,"ReadFile",w.BOOL,w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p);close=bind(k,"CloseHandle",w.BOOL,w.HANDLE);current=bind(k,"GetCurrentProcess",w.HANDLE);mappingfn=bind(k,"CreateFileMappingW",w.HANDLE,w.HANDLE,ctypes.c_void_p,w.DWORD,w.DWORD,w.DWORD,w.LPCWSTR);mapview=bind(k,"MapViewOfFile",ctypes.c_void_p,w.HANDLE,w.DWORD,w.DWORD,w.DWORD,ctypes.c_size_t);unmap=bind(k,"UnmapViewOfFile",w.BOOL,ctypes.c_void_p);duplicate=bind(k,"DuplicateHandle",w.BOOL,w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD);timesfn=bind(k,"GetProcessTimes",w.BOOL,w.HANDLE,*([ctypes.POINTER(w.FILETIME)]*4));imagefn=bind(k,"QueryFullProcessImageNameW",w.BOOL,w.HANDLE,w.DWORD,w.LPWSTR,ctypes.POINTER(w.DWORD));jobfn=bind(k,"IsProcessInJob",w.BOOL,w.HANDLE,w.HANDLE,ctypes.POINTER(w.BOOL));freefn=bind(k,"LocalFree",ctypes.c_void_p,ctypes.c_void_p)
open_token=bind(a,"OpenProcessToken",w.BOOL,w.HANDLE,w.DWORD,ctypes.POINTER(w.HANDLE));token_info=bind(a,"GetTokenInformation",w.BOOL,w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD));duplicate_token=bind(a,"DuplicateTokenEx",w.BOOL,w.HANDLE,w.DWORD,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.POINTER(w.HANDLE));sid_string=bind(a,"ConvertSidToStringSidW",w.BOOL,ctypes.c_void_p,ctypes.POINTER(ctypes.c_void_p));sid_from=bind(a,"ConvertStringSidToSidW",w.BOOL,w.LPCWSTR,ctypes.POINTER(ctypes.c_void_p));equal_sid=bind(a,"EqualSid",w.BOOL,ctypes.c_void_p,ctypes.c_void_p);getsec=bind(a,"GetKernelObjectSecurity",w.BOOL,w.HANDLE,w.DWORD,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD));secowner=bind(a,"GetSecurityDescriptorOwner",w.BOOL,ctypes.c_void_p,ctypes.POINTER(ctypes.c_void_p),ctypes.POINTER(w.BOOL));seccontrol=bind(a,"GetSecurityDescriptorControl",w.BOOL,ctypes.c_void_p,ctypes.POINTER(ctypes.c_ushort),ctypes.POINTER(w.DWORD))
class Mapping(ctypes.Structure):_fields_=[("read",w.DWORD),("write",w.DWORD),("execute",w.DWORD),("all",w.DWORD)]
accesscheck=bind(a,"AccessCheck",w.BOOL,ctypes.c_void_p,w.HANDLE,w.DWORD,ctypes.POINTER(Mapping),ctypes.c_void_p,ctypes.POINTER(w.DWORD),ctypes.POINTER(w.DWORD),ctypes.POINTER(w.BOOL));queryobj=bind(nt,"NtQueryObject",ctypes.c_long,w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.ULONG,ctypes.POINTER(w.ULONG))
peek=bind(k,"PeekNamedPipe",w.BOOL,w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.c_void_p,ctypes.POINTER(w.DWORD),ctypes.c_void_p)
ps=ctypes.WinDLL("psapi",use_last_error=True)
class PMC(ctypes.Structure):_fields_=[("cb",w.DWORD),("faults",w.DWORD),("peak_working",ctypes.c_size_t),("working",ctypes.c_size_t),("peak_paged",ctypes.c_size_t),("paged",ctypes.c_size_t),("peak_nonpaged",ctypes.c_size_t),("nonpaged",ctypes.c_size_t),("pagefile",ctypes.c_size_t),("peak_pagefile",ctypes.c_size_t),("private",ctypes.c_size_t)]
memfn=bind(ps,"GetProcessMemoryInfo",w.BOOL,w.HANDLE,ctypes.POINTER(PMC),w.DWORD)
class FID(ctypes.Structure):_fields_=[("volume",ctypes.c_uint64),("id",ctypes.c_ubyte*16)]
class STD(ctypes.Structure):_fields_=[("allocation",ctypes.c_int64),("length",ctypes.c_int64),("links",w.DWORD),("pending",ctypes.c_ubyte),("directory",ctypes.c_ubyte)]
class TAG(ctypes.Structure):_fields_=[("attributes",w.DWORD),("tag",w.DWORD)]
class SIDATTR(ctypes.Structure):_fields_=[("sid",ctypes.c_void_p),("attributes",w.DWORD)]
class TOKENUSER(ctypes.Structure):_fields_=[("user",SIDATTR)]
assert (ctypes.sizeof(FID),ctypes.sizeof(STD),ctypes.sizeof(TAG))==(24,24,8)
events=[];owned=[];view=None;ba=ctypes.c_void_p();process=None;active_duplicate=None;children=[]
result={"schema":"r56-sdk-shared-section-scoped/1","at":datetime.datetime.now().astimezone().isoformat(),"state":"UNKNOWN","formal_native_starts":0,"formal_admission_calls":0,"driver_main_calls":0,"credential_reads":0,"SDK_executed":False,"prior_unknown_retried":False,"roles":[],"cleanup":[]}
def charge(op,amount=0):events.append({"operation":op,"requested_bytes":amount})
def must(ok,label):
 if not ok:raise OSError(ctypes.get_last_error(),label)
def own(kind,h):
 if not h or h==ctypes.c_void_p(-1).value:raise OSError(ctypes.get_last_error(),"OPEN_"+kind)
 owned.append((kind,h));return h
def finish(kind,h):
 owned.remove((kind,h));charge("close_"+kind);ok=bool(close(h));result["cleanup"].append({"kind":kind,"returned":ok,"error":None if ok else ctypes.get_last_error()})
 if not ok:raise RuntimeError("CLOSE_UNKNOWN_"+kind)
def token_u32(token,kind):
 value=w.DWORD();n=w.DWORD();charge("token_info_"+str(kind),4);must(token_info(token,kind,ctypes.byref(value),4,ctypes.byref(n)),"TOKEN_INFO");return value.value
def token_sid(token):
 b=ctypes.create_string_buffer(512);n=w.DWORD();charge("token_user",512);must(token_info(token,1,b,512,ctypes.byref(n)),"TOKEN_USER");sid=ctypes.cast(b,ctypes.POINTER(TOKENUSER)).contents.user.sid;s=ctypes.c_void_p();charge("sid_to_string");must(sid_string(sid,ctypes.byref(s)),"SID_STRING")
 try:return ctypes.wstring_at(s)
 finally:charge("sid_string_free");must(freefn(s) is None,"SID_STRING_FREE")
def metadata(handle,expected,directory):
 fid=FID();st=STD();tag=TAG();charge("file_id",24);must(info(handle,18,ctypes.byref(fid),24),"FILE_ID");charge("file_standard",24);must(info(handle,1,ctypes.byref(st),24),"FILE_STANDARD");charge("file_tag",8);must(info(handle,9,ctypes.byref(tag),8),"FILE_TAG");out={"identity":f"{fid.volume:016x}"+bytes(fid.id).hex(),"bytes":st.length,"links":st.links,"pending":bool(st.pending),"directory":bool(st.directory),"attributes":tag.attributes};
 if out["identity"]!=expected["identity"] or out["pending"] or out["directory"]!=directory or tag.attributes&0x400 or (not directory and (st.length!=expected["bytes"] or st.links!=1)):raise RuntimeError("OBJECT_IDENTITY_OR_SHAPE")
 b=ctypes.create_unicode_buffer(512);charge("final_path",1024);n=pathfn(handle,b,512,0)
 if not 0<n<512 or b.value.casefold()!=("\\\\?\\"+expected["path"]).casefold():raise RuntimeError("OBJECT_FINAL_PATH")
 return out
def security(handle,expected,token):
 b=ctypes.create_string_buffer(4096);n=w.DWORD();charge("security_descriptor",4096);must(getsec(handle,7,b,4096,ctypes.byref(n)),"SECURITY");
 if not 20<=n.value<=4096:raise RuntimeError("SECURITY_LENGTH")
 digest=sha(b.raw[:n.value]);owner=ctypes.c_void_p();defaulted=w.BOOL();ctl=ctypes.c_ushort();rev=w.DWORD();charge("security_owner");must(secowner(b,ctypes.byref(owner),ctypes.byref(defaulted)),"OWNER");charge("security_owner_compare");must(equal_sid(owner,ba),"OWNER_MISMATCH");charge("security_control");must(seccontrol(b,ctypes.byref(ctl),ctypes.byref(rev)),"CONTROL")
 mapping=Mapping(0x120089,0x120116,0x1200a0,0x1f01ff);priv=ctypes.create_string_buffer(1024);plen=w.DWORD(1024);granted=w.DWORD();status=w.BOOL();charge("access_check",1024);must(accesscheck(b,token,0x02000000,ctypes.byref(mapping),priv,ctypes.byref(plen),ctypes.byref(granted),ctypes.byref(status)),"ACCESS_CHECK")
 if not ctl.value&0x1000 or not status.value or granted.value!=expected["ordinary_maximum"] or granted.value&0xd0156 or digest!=expected["descriptor_sha256"]:raise RuntimeError("SECURITY_EXPECTATION")
 return {"descriptor_sha256":digest,"descriptor_bytes":n.value,"ordinary_maximum":granted.value,"protected":True}
def times(h):
 c,e,x,y=(w.FILETIME() for _ in range(4));charge("process_times",32);ok=timesfn(int(h),ctypes.byref(c),ctypes.byref(e),ctypes.byref(x),ctypes.byref(y));ft=lambda v:(v.dwHighDateTime<<32)|v.dwLowDateTime;return {"ok":bool(ok),"created":str(ft(c)) if ok else None,"exited":str(ft(e)) if ok else None}
def image(h):
 b=ctypes.create_unicode_buffer(512);n=w.DWORD(512);charge("process_image",1024);return b.value if imagefn(int(h),0,b,ctypes.byref(n)) else None
try:
 primary=w.HANDLE();charge("open_current_token");must(open_token(current(),0x0a,ctypes.byref(primary)),"OPEN_TOKEN");own("primary_token",primary.value)
 tokenfacts={"sid":token_sid(primary),"type":token_u32(primary,8),"elevated":token_u32(primary,20),"appcontainer":token_u32(primary,29)};result["token"]=tokenfacts
 if tokenfacts!={"sid":plan["ordinary_user_sid"],"type":1,"elevated":0,"appcontainer":0}:raise RuntimeError("ORDINARY_TOKEN_REQUIRED")
 imp=w.HANDLE();charge("duplicate_identification_token");must(duplicate_token(primary,8,None,1,2,ctypes.byref(imp)),"DUP_TOKEN");own("ordinary_token",imp.value)
 charge("administrators_sid");must(sid_from("S-1-5-32-544",ctypes.byref(ba)),"ADMIN_SID")
 for key in ("parent","sdk"):
  ref=plan[key];charge("open_"+key);handle=own(key,create(ref["path"],0x120081 if key=="parent" else 0x80020080,3 if key=="parent" else 1,None,3,0x02200000 if key=="parent" else 0x00200000,None));result[key]={"initial_metadata":metadata(handle,ref,key=="parent"),"initial_security":security(handle,ref,imp)}
 parent=next(h for kind,h in owned if kind=="parent");source=next(h for kind,h in owned if kind=="sdk");pieces=[];remaining=plan["sdk"]["bytes"]
 while remaining:
  amount=min(65536,remaining);buf=ctypes.create_string_buffer(amount);got=w.DWORD();charge("sdk_read",amount);must(read(source,buf,amount,ctypes.byref(got),None),"SDK_READ")
  if got.value!=amount:raise RuntimeError("SDK_SHORT_READ")
  pieces.append(buf.raw);remaining-=amount
 eof=ctypes.create_string_buffer(1);got=w.DWORD();charge("sdk_eof",1);must(read(source,eof,1,ctypes.byref(got),None),"SDK_EOF")
 if got.value:raise RuntimeError("SDK_TRAILING_BYTES")
 raw=b"".join(pieces);result["sdk"].update(content_sha256=sha(raw),content_bytes=len(raw),read_requests=187149,eof=True)
 if len(raw)!=plan["sdk"]["bytes"] or sha(raw)!=plan["sdk"]["sha256"]:raise RuntimeError("SDK_DIGEST")
 result["sdk"]["after_read_metadata"]=metadata(source,plan["sdk"],False)
 charge("create_pagefile_section");section=own("writer_section",mappingfn(w.HANDLE(-1),None,4,0,len(raw),None));charge("map_writer");view=mapview(section,2,0,0,len(raw));must(view,"MAP_WRITER");ctypes.memmove(view,raw,len(raw));charge("unmap_writer");must(unmap(view),"UNMAP_WRITER");view=None;result["writer_view_unmapped"]=True
 anchor=w.HANDLE();cur=current();charge("duplicate_readonly_anchor");must(duplicate(cur,section,cur,ctypes.byref(anchor),4,False,0),"DUP_ANCHOR");own("readonly_anchor",anchor.value);finish("writer_section",section);result["writer_section_closed_before_consumers"]=True
 obj=ctypes.create_string_buffer(56);n=w.ULONG();charge("anchor_object_basic",56);status=queryobj(anchor,0,obj,56,ctypes.byref(n));acc=int.from_bytes(obj.raw[4:8],"little");result["anchor_access"]=acc
 if status!=0 or acc!=4:raise RuntimeError("ANCHOR_ACCESS")
 ctypes.set_last_error(0);charge("anchor_write_map_denial");bad=mapview(anchor,2,0,0,len(raw));err=ctypes.get_last_error();result["anchor_write_map_error"]=err
 if bad:unmap(bad);raise RuntimeError("WRITABLE_ANCHOR")
 if err!=5:raise RuntimeError("ANCHOR_ERROR_UNKNOWN")
 for index in range(3):
  dup=w.HANDLE();charge("duplicate_consumer");must(duplicate(cur,anchor,cur,ctypes.byref(dup),4,True,0),"DUP_CONSUMER");active_duplicate=dup.value;own("consumer_duplicate",active_duplicate);si=subprocess.STARTUPINFO();si.dwFlags|=subprocess.STARTF_USESHOWWINDOW;si.wShowWindow=0;si.lpAttributeList={"handle_list":[active_duplicate]}
  charge("consumer_process_start");process=subprocess.Popen([str(PYTHON),"-I","-S","-B","-X","utf8","-c",worker.decode("utf-8"),str(active_duplicate),str(len(raw)),plan["sdk"]["sha256"],plan["abi_dir"],plan["component_path"]],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,startupinfo=si,creationflags=subprocess.CREATE_NO_WINDOW,bufsize=0);row={"index":index,"pid":process.pid,"initial":times(process._handle),"image":image(process._handle),"timeout":False};entry={"process":process,"row":row,"ready":b"","closed":False};children.append(entry);process=None
  finish("consumer_duplicate",active_duplicate);active_duplicate=None;charge("consumer_start_byte");entry["process"].stdin.write(b"G");entry["process"].stdin.flush()
 for entry in children:
  proc=entry["process"];deadline=time.monotonic()+20;buf=bytearray();pipe=msvcrt.get_osfhandle(proc.stdout.fileno())
  while b"\n" not in buf:
   if len(buf)>=4096 or time.monotonic()>=deadline:raise RuntimeError("READY_TIMEOUT_OR_OVERSIZE")
   available=w.DWORD();charge("ready_pipe_peek",4);must(peek(pipe,None,0,None,ctypes.byref(available),None),"READY_PEEK")
   if available.value:
    amount=min(available.value,4096-len(buf));charge("ready_pipe_read",amount);part=os.read(proc.stdout.fileno(),amount)
    if not part:raise RuntimeError("READY_EOF")
    buf.extend(part)
   elif proc.poll() is not None:raise RuntimeError("CONSUMER_EXIT_BEFORE_READY")
   else:time.sleep(0.01)
  if buf.count(b"\n")!=1 or not buf.endswith(b"\n"):raise RuntimeError("READY_FRAMING")
  entry["ready"]=bytes(buf);ready=json.loads(bytes(buf));entry["row"]["ready"]=ready
  if ready.get("phase")!="READY" or ready.get("pid")!=proc.pid or ready.get("sha256")!=plan["sdk"]["sha256"] or ready.get("section_access")!=4 or ready.get("write_map_error")!=5:raise RuntimeError("READY_BINDING")
 if not all(x["process"].poll() is None for x in children):raise RuntimeError("CONCURRENT_LIVENESS")
 def memory(handle):
  value=PMC();value.cb=ctypes.sizeof(PMC);charge("process_memory_snapshot",ctypes.sizeof(PMC));must(memfn(int(handle),ctypes.byref(value),ctypes.sizeof(PMC)),"PROCESS_MEMORY");return {"working":value.working,"peak_working_to_barrier":value.peak_working,"private":value.private,"pagefile":value.pagefile,"peak_pagefile_to_barrier":value.peak_pagefile}
 result["concurrent_barrier"]={"all_three_live":True,"parent":memory(current()),"children":[{"pid":x["process"].pid,**memory(x["process"]._handle)} for x in children]}
 for entry in children:
  proc=entry["process"];row=entry["row"]
  try:tail,stderr=proc.communicate(b"R",timeout=30)
  except subprocess.TimeoutExpired:row["timeout"]=True;proc.terminate();tail,stderr=proc.communicate(timeout=10)
  stdout=entry["ready"]+tail
  for name,data in (("consumer"+str(row["index"])+".stdout.raw",stdout),("consumer"+str(row["index"])+".stderr.raw",stderr)):
   with (HERE/name).open("xb") as h:h.write(data)
  row.update(terminal=times(proc._handle),exit_code=proc.returncode,stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr),both_streams_eof_via_communicate=True)
  lines=stdout.splitlines();row["final"]=json.loads(lines[-1]) if len(lines)==2 else {"phase":"UNKNOWN"};proc._handle.Close();row["original_handle_close_returned"]=True;entry["closed"]=True;x,y=row["initial"],row["terminal"];row["same_original_identity"]=bool(x["ok"] and y["ok"] and x["created"]==y["created"] and x["exited"]=="0" and y["exited"] not in ("0",None));result["roles"].append(row)
  if row["timeout"] or row["exit_code"]!=0 or stderr or not row["same_original_identity"] or not row["image"] or row["image"].casefold()!=str(PYTHON).casefold() or row["final"].get("phase")!="FINAL" or row["final"].get("view_unmapped") is not True or row["final"].get("section_closed") is not True:raise RuntimeError("CONSUMER_INCOMPLETE")
 result["sdk"]["terminal_metadata"]=metadata(source,plan["sdk"],False);result["sdk"]["terminal_security"]=security(source,plan["sdk"],imp);result["parent"]["terminal_metadata"]=metadata(parent,plan["parent"],True);result["parent"]["terminal_security"]=security(parent,plan["parent"],imp)
 if result["sdk"]["initial_metadata"]!=result["sdk"]["terminal_metadata"] or result["sdk"]["initial_security"]!=result["sdk"]["terminal_security"] or result["parent"]["initial_metadata"]!=result["parent"]["terminal_metadata"] or result["parent"]["initial_security"]!=result["parent"]["terminal_security"]:raise RuntimeError("TERMINAL_BINDING_CHANGED")
 result["state"]="PASS_SCOPED_CONCURRENT_READER_SDK_SECTION"
except BaseException as ex:result.update(state="UNKNOWN_OR_FAIL",error_type=type(ex).__name__,error=str(ex)[:500])
finally:
 for entry in children:
  if entry["closed"]:continue
  proc=entry["process"]
  if proc.poll() is None:
   try:proc.terminate()
   except BaseException as ex:result.setdefault("cleanup_child_errors",[]).append(type(ex).__name__)
   while proc.poll() is None:time.sleep(5)
  try:
   tail,err=proc.communicate();stdout=entry["ready"]+tail
   for name,data in (("cleanup_consumer"+str(entry["row"]["index"])+".stdout.raw",stdout),("cleanup_consumer"+str(entry["row"]["index"])+".stderr.raw",err)):
    with (HERE/name).open("xb") as h:h.write(data)
   entry["row"].update(cleanup_exit=proc.returncode,cleanup_terminal=times(proc._handle));proc._handle.Close();entry["closed"]=True;result.setdefault("cleanup_children",[]).append(entry["row"])
  except BaseException as ex:result.setdefault("cleanup_child_errors",[]).append(type(ex).__name__);result["state"]="UNKNOWN_CLEANUP"
 if view:
  charge("cleanup_write_view");ok=bool(unmap(view));result["cleanup"].append({"kind":"write_view","returned":ok});
  if not ok:result["state"]="UNKNOWN_CLEANUP"
 while owned:
  kind,h=owned.pop();charge("cleanup_"+kind);ok=bool(close(h));result["cleanup"].append({"kind":kind,"returned":ok,"error":None if ok else ctypes.get_last_error()})
  if not ok:result["state"]="UNKNOWN_CLEANUP"
 if ba.value:
  charge("free_administrators_sid");ok=freefn(ba) is None;result["cleanup"].append({"kind":"administrators_sid","returned":ok})
  if not ok:result["state"]="UNKNOWN_CLEANUP"
 result["named_native_calls"]=len(events);result["named_native_requested_bytes"]=sum(x["requested_bytes"] for x in events);result["events"]=events;result["limitations"]="nonformal ordinary supervisor, three concurrent copied buffers and readonly handles at barrier; diagnostic reader acknowledges ABI-unmapped views before READY; no SDK execution or formal actors, no issuer or full budget proof"
 with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as h:json.dump(result,h,ensure_ascii=False,indent=2);h.write("\n")
print(json.dumps({k:result.get(k) for k in ("state","error_type","error","named_native_calls","named_native_requested_bytes")},ensure_ascii=True),flush=True)
