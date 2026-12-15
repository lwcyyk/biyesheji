"""Adopt the real R56 prefix read as a continuously held metadata-only original."""

import _winapi
from contextlib import ExitStack
import ctypes as ct
from ctypes import wintypes as wt
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
METADATA_ACCESS = 0x120080
LOADER = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V776\direct_loader.py")


def definitions(path, expected):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == expected, path
    scope = {"__file__": str(path), "__name__": "_v902_readonly_component"}
    exec(compile(raw, str(path), "exec", dont_inherit=True), scope)
    return scope


def compare_object(api, left, right):
    compare = ct.WinDLL(r"C:\Windows\System32\KernelBase.dll", use_last_error=True).CompareObjectHandles
    compare.argtypes = wt.HANDLE, wt.HANDLE
    compare.restype = wt.BOOL
    api.budget.charge("V902_CompareObjectHandles")
    ct.set_last_error(0)
    result = bool(compare(left, right))
    return result, ct.get_last_error()


def granted_access(api, handle):
    query = ct.WinDLL(r"C:\Windows\System32\ntdll.dll", use_last_error=True).NtQueryObject
    query.argtypes = wt.HANDLE, wt.DWORD, ct.c_void_p, wt.DWORD, ct.POINTER(wt.DWORD)
    query.restype = ct.c_long
    buffer = (wt.DWORD * 14)()
    used = wt.DWORD()
    api.budget.charge("V902_NtQueryObject", read=ct.sizeof(buffer))
    assert query(handle.value, 0, ct.byref(buffer), ct.sizeof(buffer), ct.byref(used)) == 0 and used.value >= 8
    return buffer[1]


def main():
    v901 = definitions(BASE / "G2_V901_R56_ROOT_PIN_REUSE_V1/check_root_pin_reuse.py",
                       "93132123232d5082f535c63f195ade70f98f03abf753d75a446d9270ab01481a")
    _, input_bytes = v901["pin"]("G2_V871_R56_SELECTED_STARTUP_AND_T01_SOURCE_WINDOW_V1/selected_source_window.actual.json",
                                "b6d6a83eec8d40cf9bbda21e59e94650a065a9cd556091f21efe7038e1f66761")
    expected = next(row for row in json.loads(input_bytes)["files"] if Path(row["path"]).name == "root_provider.py")
    helpers = definitions(BASE / "G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py",
                          "21f566cfcf36b08ccb55b6cf969342690a4704166ec7b6e2f781412af90c82e7")
    loader = definitions(LOADER, "9690f906d2921a284b5fcd7e8f278a026901018836b39636193888272d089f0c")
    support, sdk, api = helpers["api_for_reading"]()
    prefix = {"io": 0, "win32": 0, "read_bytes": 0}

    with support.ordinary_actor(sdk, api) as (_, ordinary), ExitStack() as kept:
        fd, data, source_name = loader["_read_open"]("ROOT", prefix)
        source = Path(source_name)
        try:
            assert source_name == expected["path"] and len(data) == expected["bytes"]
            identified = msvcrt.get_osfhandle(fd)
            api.budget.charge("V902_DuplicateHandle_same_process", calls=2)
            current = _winapi.GetCurrentProcess()
            copy_raw = _winapi.DuplicateHandle(current, identified, current, METADATA_ACCESS, False, 0)
            adopted = kept.enter_context(sdk.OwnedHandle(api, copy_raw, "V902_root_metadata_adoption"))
            mask = granted_access(api, adopted)
            assert mask == METADATA_ACCESS
            matched, _ = compare_object(api, identified, adopted.value)
            assert matched
            adopted_facts = api.identity(adopted, source, require_unique_link=True)
            assert adopted_facts["identity"] == expected["identity"] and adopted_facts["bytes"] == len(data)
            with api.open(source, METADATA_ACCESS, share=1) as reopened:
                reopened_facts = api.identity(reopened, source, require_unique_link=True)
                assert adopted_facts == reopened_facts
                absent, comparison_error = compare_object(api, identified, reopened.value)
                assert not absent and comparison_error == 1656
            receipt = {"path": source_name, "bytes": len(data), "sha256": sha256(data).hexdigest(),
                       "identity": adopted_facts["identity"]}
            del data
        finally:
            os.close(fd)
        start, mark = api.budget.snapshot(), len(api.budget.events)
        after = v901["require_original"](api, ordinary, adopted, receipt, expected)
        recheck = v901["meter"](api, start, mark)
        assert after["identity"] == adopted_facts["identity"] and recheck["file_read_calls"] == 0
    assert adopted.closed and api.budget.live_handles == 0 and not api.budget.retained
    report = {"schema":"g2-v902-r56-loader-metadata-original-adoption/1",
              "state":"PASS_LOADER_ORIGINAL_ADOPTED_WITHOUT_BODY_REREAD", "source":after,
              "prefix_loader_charge":prefix, "metadata_granted_access":mask,
              "same_object_before_loader_close":matched, "loader_descriptor_close_returned":True,
              "reopened_same_file_identity":True, "reopened_same_open_object":False,
              "reopened_comparison_winerror":comparison_error, "after_loader_close_recheck":recheck,
              "metadata_close_returned":adopted.closed, "final_live_handles":api.budget.live_handles,
              "formal_R56_starts":0, "formal_native_starts":0, "protected_writes":0,
              "scope":"Real _read_open only, one source object, ordinary same-process metadata adoption. Other roles and caps are open."}
    with (HERE / "loader_original_adoption.actual.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(report, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({key: report[key] for key in ("state", "prefix_loader_charge", "after_loader_close_recheck")}))


if __name__ == "__main__":
    main()
