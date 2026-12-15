"""R56 exact V26 protected prepare/runtime observation only."""
import _sha2
import _winapi
import json
import os
from pathlib import Path
import sys
import types

role, manifest_path, expected_hash = sys.argv[1:]
assert role in {"ROOT", "H", "L", "W"}
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
with open(manifest_path, "rb", buffering=0) as f:
    raw=f.read(131073)
assert len(raw)<=131072 and _sha2.sha256(raw).hexdigest()==expected_hash
scope=json.loads(raw)
runtime=Path(scope["interpreter"]["path"]).parent
root=Path(scope["loader"]["path"]).parent
assert Path(sys.executable)==Path(scope["interpreter"]["path"])
assert tuple(map(Path,sys.path))==(runtime/"DLLs",runtime/"Lib",runtime)
expected={str(Path(row["path"])).casefold():row for row in scope["sources"]}
loader_info=scope["loader"]
with open(loader_info["path"],"rb",buffering=0) as f:
    source=f.read(loader_info["bytes"]+1)
assert len(source)==loader_info["bytes"] and _sha2.sha256(source).hexdigest()==loader_info["sha256"]
module=types.ModuleType("_r56_v26_observed_published_loader")
module.__file__=loader_info["path"]
sys.modules[module.__name__]=module
exec(compile(source,module.__file__,"exec",dont_inherit=True),module.__dict__)
assert module._QUALIFIED_LOADER_READY is False and Path(module._ROOT)==root
target,charge=module.prepare(role)
target.runtime()
assert module._QUALIFIED_LOADER_READY is False and "ctypes" not in sys.modules
assert charge==scope["expected_first_layer"][role]
abi=target._DIRECT_COMPONENTS["backend"]
assert Path(abi.__file__).parent==root
index={name:i for i,name in enumerate(abi.API_NAMES)}
native_calls=0
def direct(name,*args):
    global native_calls
    native_calls+=1
    assert native_calls<=1024
    slot=abi.Frame()
    abi.invoke(slot,index[name],args)
    answer=slot.snapshot()
    assert answer["stage"]==2
    slot.ack()
    return answer["raw_return"]
current=direct("GetCurrentProcess")
mods,needed=bytearray(4096),bytearray(4)
assert direct("K32EnumProcessModulesEx",current,mods,len(mods),needed,3)==1
width=int.from_bytes(needed,"little")
assert 0<width<=len(mods) and width%8==0
seen=[]
for offset in range(0,width,8):
    section_base=int.from_bytes(mods[offset:offset+8],"little")
    path_raw=bytearray(2048)
    chars=direct("K32GetModuleFileNameExW",current,section_base,path_raw,1024)
    assert 0<chars<1024
    path=Path(bytes(path_raw[:2*chars]).decode("utf-16-le"))
    row=expected.get(str(path).casefold())
    if row is None:
        seen.append({"path":str(path),"state":"UNKNOWN_UNPINNED"})
        continue
    h=_winapi.CreateFile(str(path),0x80000000,1,0,3,0x00200000,0)
    section=None
    viewed=None
    try:
        file_id=bytearray(24)
        assert direct("GetFileInformationByHandleEx",h,18,file_id,len(file_id))==1
        identity=f"{int.from_bytes(file_id[:8],'little'):016x}"+file_id[8:].hex()
        assert identity==row["identity"]
        section=direct("CreateFileMappingRead",h)
        assert section!=0
        viewed=direct("MapViewOfFileRead",section)
        assert viewed!=0
        status=direct("NtAreMappedFilesTheSame",section_base,viewed)
        seen.append({"path":str(path),"identity":identity,"kind":row["kind"],"status":status,
                     "state":"SAME_MAPPED_OBJECT" if status==0 else "UNKNOWN_COMPARISON"})
    finally:
        if viewed:assert direct("UnmapViewOfFile",viewed)==1
        if section:_winapi.CloseHandle(section)
        _winapi.CloseHandle(h)
optional=sorted(set(sys.modules)&{"shutil","bz2","lzma","_bz2","_lzma","_compression"})
origins={}
for name,mod in sys.modules.copy().items():
    path=getattr(mod,"__file__",None)
    if path:
        origins[name]=str(path)
unknown_origins={name:path for name,path in origins.items() if str(Path(path)).casefold() not in expected}
assert len(origins)<=512
output={"state":"PREPARE_AND_RUNTIME_OBSERVED_NO_MAIN","role":role,"pid":os.getpid(),"exe":sys.executable,
        "target":target.__file__,"abi":abi.__file__,"charge":charge,"images":seen,"optional_at_end":optional,
        "module_origins":origins,"module_origins_unknown":unknown_origins,"comparison_abi_calls":native_calls,
        "formal_loader_ready":False,"formal_starts":0}
wire=(json.dumps(output,ensure_ascii=True,separators=(",",":"))+"\n").encode()
assert len(wire)<=65536
sys.stdout.buffer.write(wire)
sys.stdout.buffer.flush()
