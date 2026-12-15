"""Diagnose the protected H memory initializer before any serial borrow."""

from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from types import ModuleType

HERE=Path(__file__).resolve().parent
FIXTURE={'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V1117_R56_CURRENT_H_L_ACTUAL_LEASE_AND_RELEASE_V1\\check_current_H_L_release.py', 'bytes': 36974, 'sha256': '79ca1cbe15dd842fd7a5f30818d0988cd532cd6e590a84609817afc1799a7805'}
CATALOGUE={'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V942_R56_V941_CURRENT_RUNTIME_SOURCE_WINDOW_V1\\runtime_catalogue.actual.json', 'bytes': 107290, 'sha256': '45be4d407f1f352160b261eda6bb7d27a21628631e7b7ef6ab7ed02d05047f87'}
PYTHON=Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
V941=Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V941\direct_loader.py")
LOADER_SHA="983ed949a6418d9f2b11a8da8cddff75be1750db22433bc21a01b4fe7cae18a4"


def exact(reference):
    raw=Path(reference["path"]).read_bytes()
    assert len(raw)==reference["bytes"] and sha256(raw).hexdigest()==reference["sha256"]
    return raw


def no_borrow(*_):
    raise ValueError("V1119_LIVE_IMAGE_PREFLIGHT_REACHED_BORROW_BOUNDARY")


def main():
    assert Path(sys.executable)==PYTHON and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    exact(FIXTURE)
    import _winapi
    import base64
    import msvcrt
    import time
    assert "_ctypes" not in sys.modules
    body=V941.read_bytes()
    assert len(body)==9449 and sha256(body).hexdigest()==LOADER_SHA
    loader=ModuleType("_v1119_v941_H_prefix_only")
    loader.__file__=str(V941)
    exec(compile(body,str(V941),"exec"),loader.__dict__)
    assert loader._QUALIFIED_LOADER_READY is False
    catalogue=json.loads(exact(CATALOGUE))
    wanted={path.casefold() for path in catalogue["proposed_shared_image_rows"]}
    rows=[{key:row[key] for key in ("path","identity","bytes","sha256")}
          for row in catalogue["source_rows"] if row["path"].casefold() in wanted]
    assert len(rows)==17
    result={"schema":"g2-v1121-r56-H-issuer-only-ctypes-prefix-control/1","fixture_context":FIXTURE,
            "runtime_catalogue":CATALOGUE,"scope":"No H main, serial transfer, role launch or protected write."}
    stage="prepare_H"
    try:
        target,charge=loader.prepare("H")
        stage="initialize_H_runtime"
        target.runtime()
        result["loader_charge"]=charge
        shared=target._DIRECT_COMPONENTS["backend"]
        mapper=sys.modules["serial_image_consumer"]
        stage="pre_lease_image_validation"
        class ObservedFrame:
            def __init__(self, original):
                self.frame=original

            def snapshot(self):
                return self.frame.snapshot()

            def ack(self):
                return self.frame.ack()

        class ObservedBackend:
            API_NAMES=shared.API_NAMES

            def Frame(self):
                return ObservedFrame(shared.Frame())

            def invoke(self, frame, opcode, args):
                shared.invoke(frame.frame,opcode,args)
                if self.API_NAMES[opcode]=="K32GetModuleFileNameExW":
                    used=frame.snapshot()["raw_return"]
                    if type(used) is int and 0<used<1024:
                        result.setdefault("observed_before_first_refusal",[]).append(
                            bytes(args[2][:used*2]).decode("utf-16-le"))

        mapper.verify_serial_images(ObservedBackend(),os.path,rows,no_borrow,no_borrow)
    except Exception as error:
        observed=result.get("observed_before_first_refusal",[])
        result["outside_selected_shared_set"]=[path for path in observed if path.casefold() not in wanted]
        result["unseen_expected_paths"]=sorted(wanted-{path.casefold() for path in observed})
        result["loaded_ctypes_extension"]=("_ctypes" in sys.modules)
        result.update(state="READONLY_H_AUDIT_TERMINAL",stage=stage,
                      issue=type(error).__name__+":"+str(error),formal_R56_starts=0,ordinary_H_main_starts=0)
    else:
        raise AssertionError("V1119_NO_BORROW_SENTINEL_NOT_REACHED")
    with (HERE/"H_pre_lease_audit.actual.json").open("x",encoding="utf-8") as output:
        json.dump(result,output,ensure_ascii=False,indent=2)
        output.write("\n")
        output.flush()
        os.fsync(output.fileno())
    print(json.dumps(result,ensure_ascii=True))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
