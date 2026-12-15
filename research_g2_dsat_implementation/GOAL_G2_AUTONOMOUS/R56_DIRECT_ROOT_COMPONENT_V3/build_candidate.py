"""Derive a default-unbound direct-SDK ROOT candidate from the V2 bytes."""
import ast
import difflib
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "R56_DIRECT_ROOT_COMPONENT_V2" / "root_provider_direct_candidate.py"
raw = BASE.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "4c7fdc7634ea95c2f9b95f4ab61ab6ce6953ad2237ea0e63748e7eb445662067"
source = raw.decode("utf-8").replace("\r\n", "\n")
original = source


def replace_once(old, new):
    global source
    assert source.count(old) == 1, (old, source.count(old))
    source = source.replace(old, new, 1)


replace_once(
    '        need(type(direct_components) is tuple and len(direct_components) == 3, "DIRECT_COMPONENTS_UNBOUND")\n'
    '        self._direct_backend, self._direct_directory, self._direct_files = direct_components',
    '        need(type(direct_components) is tuple and len(direct_components) == 4, "DIRECT_COMPONENTS_UNBOUND")\n'
    '        self._direct_backend, self._direct_directory, self._direct_files, self.sdk = direct_components')
replace_once(
    '        self.sdk = loaded(raw, SDK, "_r56_qualified_sdk_" + str(os.getpid()))\n'
    '        self.ledger = Bridge(budget, counter, native, {"handles": budget.limits.get("handles", 16)})\n'
    '        self.api = self.sdk.Win32(self.ledger)',
    '        # The original SDK bytes remain a source pin; direct SDK loading is an external prerequisite.\n'
    '        self.ledger = Bridge(budget, counter, native, {"handles": budget.limits.get("handles", 16)})\n'
    '        self.api = self.sdk.Win32(self.ledger, self._direct_backend)')
replace_once(
    '            self.ledger.charge("open_R56_actual_self_query")\n'
    '            process = self.sdk.OwnedHandle(self.api, self.api.OpenProcess(0x1000, False, os.getpid()), "R56_self")',
    '            process = self.api.open_process(0x1000, os.getpid(), operation="open_R56_actual_self_query")')
replace_once('        self.ordinary = self.api.linked_ordinary_token()',
             '        self.ordinary = self.api.linked_ordinary_token(self.actor)')
replace_once('        granted = self.api.allowed_mask(descriptor["raw"], self.ordinary)',
             '        granted = self.api.allowed_mask(handle, descriptor["raw"], self.ordinary)')
replace_once(
    '            self.ledger.charge("open_original_ROOT_query_duplicate")\n'
    '            process = self.sdk.OwnedHandle(self.api, self.api.OpenProcess(0x1040, False, target["pid"]), "ROOT_recipient")',
    '            process = self.api.open_process(0x1040, target["pid"], operation="open_original_ROOT_query_duplicate")')
replace_once(
    '            duplicate = ctypes.c_void_p()\n'
    '            self.ledger.charge("DuplicateHandle_directory_to_ROOT")\n'
    '            self.api.win(self.api.DuplicateHandle(ctypes.c_void_p(-1), handle.value, process.value,\n'
    '                ctypes.byref(duplicate), 0x120081, False, 0), "directory handoff to original ROOT")\n'
    '            need(duplicate.value, "OUTPUT_PIN_DUPLICATE_UNKNOWN")\n'
    '            self.exports.append({"path": str(path), "identity": facts["identity"],\n'
    '                                 "handle": int(duplicate.value), "ROOT_identity": target})',
    '            duplicate, remote_record = self.api.duplicate_remote(handle, process, 0x120081)\n'
    '            need(duplicate and remote_record["state"] == "REMOTE_ISSUED_UNCONFIRMED", "OUTPUT_PIN_DUPLICATE_UNKNOWN")\n'
    '            self.exports.append({"path": str(path), "identity": facts["identity"],\n'
    '                                 "handle": int(duplicate), "ROOT_identity": target})')
replace_once('        self._direct_files.check_file_states(self)',
             '        self._direct_files.check_file_states(self)\n'
             '        self.direct_local_resolution = self.api.local_resolution(self.exports)')
replace_once('        "io_after_report": budget.used["io"] + 2, "protection_close_confirmed": True})',
             '        "io_after_report": budget.used["io"] + 2, "protection_close_confirmed": True,\n'
             '        "direct_local_resolution": protection.direct_local_resolution})')
replace_once(
    '    protection.adopt_exports(final["exported_directory_pins"], root_identity,\n'
    '                             (str(base.parent), str(base)))',
    '    validate_direct_final(final)\n'
    '    protection.adopt_exports(final["exported_directory_pins"], root_identity,\n'
    '                             (str(base.parent), str(base)))')
replace_once('        state["H_final_account"] = final\n'
             '        protection.adopt_exports(final["exported_directory_pins"], self_identity,',
             '        validate_direct_final(final)\n'
             '        state["H_final_account"] = final\n'
             '        protection.adopt_exports(final["exported_directory_pins"], self_identity,')
replace_once('class RootBudget:',
             'def validate_direct_final(final):\n'
             '    status = final.get("direct_local_resolution")\n'
             '    exports = final.get("exported_directory_pins")\n'
             '    need(type(status) is dict and type(exports) is list and status.get("local") == "RELEASED"\n'
             '         and status.get("remote_count") == len(exports)\n'
             '         and status.get("remote") == ("ROOT_CONFIRMATION_PENDING" if exports else "NONE"),\n'
             '         "DIRECT_FINAL_PENDING")\n\n\n'
             'class RootBudget:')
replace_once('    protection = Protection(initial_read, budget, counter, native, manifest["authority"], direct_components=_DIRECT_COMPONENTS)',
             '    protection = Protection(initial_read, budget, counter, native, manifest["authority"], direct_components=_DIRECT_COMPONENTS["root"])')
replace_once('        h = loaded(hraw, HOST, "_r56_trusted_h_root")\n        h.runtime()',
             '        h = loaded(hraw, HOST, "_r56_trusted_h_root")\n'
             '        h._DIRECT_COMPONENTS = _DIRECT_COMPONENTS\n        h.runtime()')
replace_once(
    '        duplicate = ctypes.c_void_p()\n'
    '        with protection.ledger._lock:\n'
    '            protection.ledger.admit_native(1)\n'
    '            protection.ledger.charge("DuplicateHandle_readonly_digest")\n'
    '            current = protection.api.GetCurrentProcess()\n'
    '            protection.api.win(protection.api.DuplicateHandle(current, digest_writer.value, current,\n'
    '                ctypes.byref(duplicate), 0x120089, True, 0), "readonly bootstrap duplicate")\n'
    '            digest_reader = protection.sdk.OwnedHandle(protection.api, duplicate.value, "digest_readonly")',
    '        with protection.ledger._lock:\n'
    '            protection.ledger.admit_native(1)\n'
    '            digest_reader = protection.api.duplicate_local(digest_writer, 0x120089, inherit=True)')
replace_once(
    '        seek = ctypes.WinDLL("kernel32.dll", use_last_error=True).SetFilePointerEx\n'
    '        seek.argtypes, seek.restype = [ctypes.c_void_p, ctypes.c_int64, ctypes.c_void_p, ctypes.c_uint32], ctypes.c_int32\n'
    '        protection.ledger.charge("SetFilePointerEx_shared_digest_zero")\n'
    '        protection.api.win(seek(digest_writer.value, 0, None, 0), "shared digest seek")',
    '        protection.api.seek_zero(digest_writer)')
ast.parse(source)
target = HERE / "root_provider_direct_candidate.py"
with target.open("xb") as fp:
    fp.write(source.replace("\n", "\r\n").encode("utf-8"))
diff = "".join(difflib.unified_diff(original.splitlines(keepends=True), source.splitlines(keepends=True),
                                    fromfile="candidate_v2/root_provider.py", tofile="candidate_v3/root_provider.py"))
with (HERE / "candidate.diff").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(diff)
result = target.read_bytes()
print(len(result), hashlib.sha256(result).hexdigest())
