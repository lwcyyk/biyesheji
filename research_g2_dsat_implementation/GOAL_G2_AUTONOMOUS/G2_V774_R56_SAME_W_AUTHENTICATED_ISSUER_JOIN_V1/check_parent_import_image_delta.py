"""Measure the direct-parent reader imports in a fresh interpreter, with no grants."""

from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
STAGED=ROOT/"G2_V771_R56_DIRECT_PARENT_SUCCESSOR_BUILD_V1/STAGED"
PY=Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")


def exact(path,length,digest):
    with path.open("rb",buffering=0) as stream:
        raw=stream.read(length+1)
    if len(raw)!=length or sha256(raw).hexdigest()!=digest:
        raise RuntimeError("V774_IMAGE_DIAGNOSTIC_PIN:"+path.name)
    return raw


def census(backend):
    indices={name:index for index,name in enumerate(backend.API_NAMES)}
    def native(name,*args):
        frame=backend.Frame()
        backend.invoke(frame,indices[name],args)
        value=frame.snapshot()
        if value["stage"]!=2 or value["opcode"]!=indices[name]:
            raise RuntimeError("V774_IMAGE_DIAGNOSTIC_NATIVE:"+name)
        frame.ack()
        return value["raw_return"]
    self_handle=native("GetCurrentProcess")
    raw,needed=bytearray(4096),bytearray(4)
    if native("K32EnumProcessModulesEx",self_handle,raw,len(raw),needed,3)!=1:
        raise RuntimeError("V774_IMAGE_DIAGNOSTIC_ENUM")
    extent=int.from_bytes(needed,"little")
    if not 0<extent<=len(raw) or extent%8:
        raise RuntimeError("V774_IMAGE_DIAGNOSTIC_WIDTH")
    result=[]
    for pos in range(0,extent,8):
        name=bytearray(2048)
        count=native("K32GetModuleFileNameExW",self_handle,int.from_bytes(raw[pos:pos+8],"little"),name,1024)
        if not 0<count<1024:
            raise RuntimeError("V774_IMAGE_DIAGNOSTIC_NAME")
        result.append(os.path.normcase(os.path.normpath(bytes(name[:2*count]).decode("utf-16-le"))))
    if len(set(result))!=len(result):
        raise RuntimeError("V774_IMAGE_DIAGNOSTIC_ALIAS")
    return self_handle, sorted(result)


def main():
    out=HERE/"parent_import_image_delta.actual.json"
    if out.exists() or Path(sys.executable)!=PY or sys.version_info[:2]!=(3,12) or "ctypes" in sys.modules:
        raise RuntimeError("V774_IMAGE_DIAGNOSTIC_SCOPE")
    abi_path=STAGED/"g2_platform_abi.cp312-win_amd64.pyd"
    exact(abi_path,34304,"b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f")
    spec=importlib.util.spec_from_file_location("g2_platform_abi",abi_path)
    backend=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(backend)
    self_handle,before=census(backend)
    name=STAGED/"dual_origin_grant.py"
    raw=exact(name,8357,"82e00b01f9562e8462f07f2b07fcc9f9c10df11ddc35897123c00e66e1799540")
    scoped={"__name__":"_v774_driver_guard_image_diagnostic","__file__":str(name)}
    exec(compile(raw,str(name),"exec",dont_inherit=True),scoped)
    _,after_import=census(backend)
    reader=scoped["GrantReader"].__new__(scoped["GrantReader"])
    reader.parent_birth={"pid":os.getppid()}
    charges=[]
    reader.charge=lambda label,width:charges.append([label,width])
    reader.verify_direct_parent(self_handle,os.getpid())
    _,after_query=census(backend)
    gained=sorted(set(after_import)-set(before))
    transient=sorted(set(after_query)-set(after_import))
    if not gained or not any(Path(name).name.casefold().startswith("_ctypes.") for name in gained):
        raise RuntimeError("V774_IMAGE_DIAGNOSTIC_DISTINCTION")
    record={"state":"PASS_DIAGNOSTIC_PARENT_READER_IMPORT_ADDS_IMAGES","baseline_images":before,
            "after_definitions_images":after_import,"after_query_images":after_query,
            "added_by_definitions":gained,"added_by_query":transient,"parent_query_charges":charges,
            "ordinary_diagnostic_only":True,"grant_reads":0,"formal_R56_starts":0,"protected_writes":0,
            "scope":"Exact staged reader import in an independent CP312 process. The previous refused worker's complete image set was not captured."}
    with out.open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(record,stream,ensure_ascii=False,indent=2)
        stream.write("\n")
    print(record["state"])


if __name__=="__main__":
    main()
