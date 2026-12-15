"""Non-elevated Windows access checks on new synthetic CC02 fixtures."""

import ctypes as ct
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from ctypes import wintypes as wt


ROOT = Path(__file__).with_name("CC02_ACCESS_QUALIFICATION")
POLICY = b'{"z":0}'
RESTRICTED_CODE = "S-1-5-12"
BUILTIN_USERS = "S-1-5-32-545"
ACCESS_DENIED = 5
PROTECTED_DACL = 0x80000000
TOKEN_QUERY = 8
TOKEN_DUPLICATE = 2
TOKEN_ASSIGN_PRIMARY = 1
FILE_OPEN_FLAGS = 0x02200000
INVALID_HANDLE = ct.c_void_p(-1).value


class SidAndAttributes(ct.Structure):
    _fields_ = [("sid", wt.LPVOID), ("attributes", wt.DWORD)]


class TokenGroupsHeader(ct.Structure):
    _fields_ = [("count", wt.DWORD), ("groups", SidAndAttributes * 1)]


class FileIdInfo(ct.Structure):
    _fields_ = [("volume", ct.c_uint64), ("id", ct.c_ubyte * 16)]


class SecurityAttributes(ct.Structure):
    _fields_ = [("length", wt.DWORD), ("descriptor", wt.LPVOID), ("inherit", wt.BOOL)]


class StartupInfo(ct.Structure):
    _fields_ = [
        ("cb", wt.DWORD), ("reserved", wt.LPWSTR), ("desktop", wt.LPWSTR),
        ("title", wt.LPWSTR), ("x", wt.DWORD), ("y", wt.DWORD),
        ("xs", wt.DWORD), ("ys", wt.DWORD), ("xc", wt.DWORD),
        ("yc", wt.DWORD), ("fill", wt.DWORD), ("flags", wt.DWORD),
        ("show", wt.WORD), ("reserved2", wt.WORD), ("byteptr", wt.LPVOID),
        ("stdin", wt.HANDLE), ("stdout", wt.HANDLE), ("stderr", wt.HANDLE),
    ]


class ProcessInformation(ct.Structure):
    _fields_ = [
        ("process", wt.HANDLE), ("thread", wt.HANDLE),
        ("pid", wt.DWORD), ("tid", wt.DWORD),
    ]


class SecurityCapabilities(ct.Structure):
    _fields_ = [
        ("app_container_sid", wt.LPVOID), ("capabilities", wt.LPVOID),
        ("capability_count", wt.DWORD), ("reserved", wt.DWORD),
    ]


class StartupInfoEx(ct.Structure):
    _fields_ = [("base", StartupInfo), ("attribute_list", wt.LPVOID)]


def bind(dll, name, result, *arguments):
    function = getattr(dll, name)
    function.argtypes = arguments
    function.restype = result
    return function


k32 = ct.WinDLL("kernel32", use_last_error=True)
advapi = ct.WinDLL("advapi32", use_last_error=True)
get_process = bind(k32, "GetCurrentProcess", wt.HANDLE)
close = bind(k32, "CloseHandle", wt.BOOL, wt.HANDLE)
free = bind(k32, "LocalFree", wt.LPVOID, wt.LPVOID)
attributes = bind(k32, "GetFileAttributesW", wt.DWORD, wt.LPCWSTR)
open_file = bind(k32, "CreateFileW", wt.HANDLE, wt.LPCWSTR, wt.DWORD,
                 wt.DWORD, wt.LPVOID, wt.DWORD, wt.DWORD, wt.HANDLE)
read_file = bind(k32, "ReadFile", wt.BOOL, wt.HANDLE, wt.LPVOID,
                 wt.DWORD, ct.POINTER(wt.DWORD), wt.LPVOID)
get_file_info = bind(k32, "GetFileInformationByHandleEx", wt.BOOL,
                     wt.HANDLE, wt.DWORD, wt.LPVOID, wt.DWORD)
open_token = bind(advapi, "OpenProcessToken", wt.BOOL, wt.HANDLE, wt.DWORD,
                  ct.POINTER(wt.HANDLE))
token_info = bind(advapi, "GetTokenInformation", wt.BOOL, wt.HANDLE, wt.DWORD,
                  wt.LPVOID, wt.DWORD, ct.POINTER(wt.DWORD))
sid_from_text = bind(advapi, "ConvertStringSidToSidW", wt.BOOL, wt.LPCWSTR,
                     ct.POINTER(wt.LPVOID))
sid_to_text = bind(advapi, "ConvertSidToStringSidW", wt.BOOL, wt.LPVOID,
                   ct.POINTER(wt.LPWSTR))
create_restricted = bind(advapi, "CreateRestrictedToken", wt.BOOL,
                         wt.HANDLE, wt.DWORD, wt.DWORD, wt.LPVOID, wt.DWORD,
                         wt.LPVOID, wt.DWORD, ct.POINTER(SidAndAttributes),
                         ct.POINTER(wt.HANDLE))
is_restricted = bind(advapi, "IsTokenRestricted", wt.BOOL, wt.HANDLE)
impersonate = bind(advapi, "ImpersonateLoggedOnUser", wt.BOOL, wt.HANDLE)
revert = bind(advapi, "RevertToSelf", wt.BOOL)
sd_from_text = bind(advapi, "ConvertStringSecurityDescriptorToSecurityDescriptorW",
                    wt.BOOL, wt.LPCWSTR, wt.DWORD, ct.POINTER(wt.LPVOID),
                    ct.POINTER(wt.DWORD))
get_dacl = bind(advapi, "GetSecurityDescriptorDacl", wt.BOOL, wt.LPVOID,
                ct.POINTER(wt.BOOL), ct.POINTER(wt.LPVOID), ct.POINTER(wt.BOOL))
set_security = bind(advapi, "SetNamedSecurityInfoW", wt.DWORD, wt.LPWSTR,
                    wt.DWORD, wt.DWORD, wt.LPVOID, wt.LPVOID, wt.LPVOID, wt.LPVOID)
create_process = bind(advapi, "CreateProcessAsUserW", wt.BOOL, wt.HANDLE, wt.LPCWSTR,
                      wt.LPWSTR, wt.LPVOID, wt.LPVOID, wt.BOOL, wt.DWORD, wt.LPVOID,
                      wt.LPCWSTR, ct.POINTER(StartupInfo), ct.POINTER(ProcessInformation))
resume_thread = bind(k32, "ResumeThread", wt.DWORD, wt.HANDLE)
wait = bind(k32, "WaitForSingleObject", wt.DWORD, wt.HANDLE, wt.DWORD)
exit_code = bind(k32, "GetExitCodeProcess", wt.BOOL, wt.HANDLE, ct.POINTER(wt.DWORD))
terminate = bind(k32, "TerminateProcess", wt.BOOL, wt.HANDLE, wt.UINT)


def check(value, stage):
    if not value:
        raise OSError(ct.get_last_error(), stage)


def sid_text(sid):
    output = wt.LPWSTR()
    check(sid_to_text(sid, ct.byref(output)), "ConvertSidToStringSidW")
    try:
        return output.value
    finally:
        free(ct.cast(output, wt.LPVOID))


def token_buffer(token, kind):
    n = wt.DWORD()
    token_info(token, kind, None, 0, ct.byref(n))
    if not n.value:
        raise OSError(ct.get_last_error(), "GetTokenInformation size")
    buf = ct.create_string_buffer(n.value)
    check(token_info(token, kind, buf, n.value, ct.byref(n)), "GetTokenInformation")
    return buf


def user_sid(token):
    buf = token_buffer(token, 1)
    return sid_text(ct.cast(buf, ct.POINTER(SidAndAttributes)).contents.sid)


def token_group_rows(token, kind):
    buf = token_buffer(token, kind)
    count = ct.cast(buf, ct.POINTER(wt.DWORD)).contents.value
    groups = (SidAndAttributes * count).from_buffer(buf, TokenGroupsHeader.groups.offset)
    return [(sid_text(row.sid), row.attributes) for row in groups]


def restricting_sids(token):
    return sorted(sid for sid, _ in token_group_rows(token, 11))


def restricted_token(token, sids, write_only=False):
    pointers = []
    try:
        for sid in sids:
            pointer = wt.LPVOID()
            check(sid_from_text(sid, ct.byref(pointer)), "ConvertStringSidToSidW")
            pointers.append(pointer)
        groups = (SidAndAttributes * len(pointers))(
            *(SidAndAttributes(p, 0) for p in pointers)
        )
        result = wt.HANDLE()
        flags = 1 | (8 if write_only else 0)
        check(create_restricted(token, flags, 0, None, 0, None, len(groups), groups,
                                ct.byref(result)), "CreateRestrictedToken")
        return result
    finally:
        for ptr in pointers:
            free(ptr)


def install_acl(path, owner, extra):
    # Owner Rights (OW) removes the implicit owner's WRITE_DAC access. The
    # explicit account ACE still lets the unrestricted custodian manage fixtures.
    sddl = f"D:P(A;;FA;;;SY)(A;;FA;;;{owner})(A;;RC;;;OW){extra}"
    sd = wt.LPVOID()
    check(sd_from_text(sddl, 1, ct.byref(sd), None), "ConvertSecurityDescriptor")
    try:
        present, fallback, dacl = wt.BOOL(), wt.BOOL(), wt.LPVOID()
        check(get_dacl(sd, ct.byref(present), ct.byref(dacl), ct.byref(fallback)),
              "GetSecurityDescriptorDacl")
        if not present or not dacl:
            raise RuntimeError("missing explicit DACL")
        result = set_security(str(path), 1, PROTECTED_DACL | 4, None, None, dacl, None)
        if result:
            raise OSError(result, "SetNamedSecurityInfoW")
        return sddl
    finally:
        free(sd)


def open_path(path, desired):
    return open_file(str(path), desired, 7, None, 3, FILE_OPEN_FLAGS, None)


def physical_identity(path):
    h = open_path(path, 0x80)
    if h == INVALID_HANDLE:
        raise OSError(ct.get_last_error(), "open for FileIdInfo")
    try:
        info = FileIdInfo()
        check(get_file_info(h, 18, ct.byref(info), ct.sizeof(info)), "FileIdInfo")
        return {"volume_serial": f"{info.volume:016x}", "file_id": bytes(info.id).hex()}
    finally:
        close(h)


def access_probe(path, desired, read=False):
    handle = open_path(path, desired)
    if handle == INVALID_HANDLE:
        error = ct.get_last_error()
        return {"status": "DENIED" if error == ACCESS_DENIED else "UNKNOWN", "winerror": error}
    try:
        result = {"status": "ALLOWED"}
        if read:
            buf, n = ct.create_string_buffer(64), wt.DWORD()
            check(read_file(handle, buf, len(buf), ct.byref(n), None), "ReadFile")
            result["raw_matches"] = buf.raw[:n.value] == POLICY
        return result
    finally:
        close(handle)


def verify_access(token, policy, staging, staging_payload, ancestors, *, root=ROOT):
    check(impersonate(token), "ImpersonateLoggedOnUser")
    try:
        root_rights = {
            "add_file": 2, "add_directory": 4, "delete_child": 0x40,
            "write_attributes": 0x100, "delete_or_rename": 0x10000,
            "write_dacl": 0x40000, "write_owner": 0x80000,
        }
        file_rights = {
            "write_data": 2, "append": 4, "write_attributes": 0x100,
            "delete_or_rename": 0x10000, "write_dacl": 0x40000, "write_owner": 0x80000,
        }
        ancestor_rights = {
            "delete_or_rename": 0x10000, "delete_child": 0x40,
            "write_attributes": 0x100, "write_dacl": 0x40000, "write_owner": 0x80000,
        }
        return {
            "sealed_read": access_probe(policy, 0x80000000, read=True),
            "staging_list": access_probe(staging, 1),
            "staging_read": access_probe(staging_payload, 1),
            "root_rights": {key: access_probe(root, v) for key, v in root_rights.items()},
            "sealed_rights": {key: access_probe(policy, v) for key, v in file_rights.items()},
            "ancestors": {str(path): {key: access_probe(path, v) for key, v in ancestor_rights.items()}
                          for path in ancestors},
        }
    finally:
        check(revert(), "RevertToSelf")


def verify_child_start(token, source_sid, policy, staged_payload, expect_stage_denied,
                       *, desktop=None, system_control=False, expect_restricted=True):
    si, pi = StartupInfo(), ProcessInformation()
    si.cb = ct.sizeof(si)
    si.desktop = desktop
    if system_control:
        image = str(Path(r"C:\Windows\System32\cmd.exe"))
        argv = [image, "/D", "/Q", "/C", "exit", "37"]
    else:
        image = sys.executable
        code = (
            "from pathlib import Path\n"
            f"if Path({str(policy)!r}).read_bytes() != {POLICY!r}: raise SystemExit(38)\n"
            "stage_denied = False\n"
            f"try: Path({str(staged_payload)!r}).read_bytes()\n"
            "except PermissionError: stage_denied = True\n"
            f"if stage_denied != {expect_stage_denied!r}: raise SystemExit(39)\n"
            f"try: Path({str(policy)!r}).open('r+b').close()\n"
            "except PermissionError: raise SystemExit(37)\n"
            "raise SystemExit(40)\n"
        )
        argv = [image, "-I", "-S", "-B", "-X", "utf8", "-c", code]
    cmd = ct.create_unicode_buffer(subprocess.list2cmdline(argv))
    if not create_process(token, image, cmd, None, None, False, 0x08000004,
                          None, None, ct.byref(si), ct.byref(pi)):
        return {"status": "CREATE_FAILED", "winerror": ct.get_last_error()}
    child_token = wt.HANDLE()
    ended = False
    try:
        check(open_token(pi.process, TOKEN_QUERY, ct.byref(child_token)), "child OpenProcessToken")
        child_restricted = bool(is_restricted(child_token))
        child_sid = user_sid(child_token)
        child_sids = restricting_sids(child_token) if child_restricted else []
        expected_sids = restricting_sids(token) if expect_restricted else []
        if child_restricted != expect_restricted or child_sid != source_sid or child_sids != expected_sids:
            return {"status": "PRIMARY_TOKEN_MISMATCH", "pid": pi.pid}
        if resume_thread(pi.thread) != 1:
            return {"status": "RESUME_UNCONFIRMED", "pid": pi.pid}
        if wait(pi.process, 5000) != 0:
            return {"status": "EXIT_UNCONFIRMED", "pid": pi.pid}
        ended = True
        code = wt.DWORD()
        check(exit_code(pi.process, ct.byref(code)), "GetExitCodeProcess")
        return {
            "status": "VERIFIED" if code.value == 37 else "CHILD_EXIT_UNEXPECTED",
            "pid": pi.pid, "exit_code": code.value, "exit_hex": f"0x{code.value:08x}",
            "primary_token_restricted": child_restricted,
            "primary_token_sid": child_sid, "primary_restricting_sids": child_sids,
            "sealed_raw_byte_match": None if system_control else code.value == 37,
            "staging_access_matches_expected": None if system_control else code.value == 37,
            "sealed_write_denied": None if system_control else code.value == 37,
        }
    finally:
        if not ended:
            terminate(pi.process, 254)
            wait(pi.process, 5000)
        for handle in (child_token, pi.thread, pi.process):
            if handle:
                close(handle)


def diagnose_launch():
    # A volatile window station and desktop owned by this audit process only.
    # Never change the security descriptor of the existing OS desktop.
    user32 = ct.WinDLL("user32", use_last_error=True)
    current_station = bind(user32, "GetProcessWindowStation", wt.HANDLE)
    set_station = bind(user32, "SetProcessWindowStation", wt.BOOL, wt.HANDLE)
    make_station = bind(user32, "CreateWindowStationW", wt.HANDLE, wt.LPWSTR,
                         wt.DWORD, wt.DWORD, ct.POINTER(SecurityAttributes))
    close_station = bind(user32, "CloseWindowStation", wt.BOOL, wt.HANDLE)
    make_desktop = bind(user32, "CreateDesktopW", wt.HANDLE, wt.LPCWSTR, wt.LPCWSTR,
                         wt.LPVOID, wt.DWORD, wt.DWORD, ct.POINTER(SecurityAttributes))
    close_desktop = bind(user32, "CloseDesktop", wt.BOOL, wt.HANDLE)
    base, token = wt.HANDLE(), None
    sd = wt.LPVOID()
    station = desktop = None
    original_station = current_station()
    station_name = f"G2_CC02_Probe_{os.getpid()}"
    selected_desktop = station_name + "\\Worker"
    attempts = {}
    policy = ROOT / "SYNTHETIC_POLICY_ONLY.json"
    pending = ROOT / "staging" / "SYNTHETIC_UNCOMMITTED_ONLY.dat"
    if policy.read_bytes() != POLICY or pending.read_bytes() != b"fixture only":
        raise RuntimeError("fixture mismatch")
    try:
        check(open_token(get_process(), TOKEN_QUERY | TOKEN_DUPLICATE | TOKEN_ASSIGN_PRIMARY,
                         ct.byref(base)), "OpenProcessToken")
        owner = user_sid(base)
        token = restricted_token(base, (RESTRICTED_CODE, BUILTIN_USERS))
        attempts["ordinary_primary_system_control"] = verify_child_start(
            base, owner, policy, pending, False, system_control=True, expect_restricted=False)
        attempts["restricted_default_desktop_system_control"] = verify_child_start(
            token, owner, policy, pending, True, system_control=True)
        sddl = f"D:P(A;;GA;;;{owner})(A;;GA;;;{RESTRICTED_CODE})(A;;GA;;;SY)"
        check(sd_from_text(sddl, 1, ct.byref(sd), None), "desktop security descriptor")
        sa = SecurityAttributes(ct.sizeof(SecurityAttributes), sd, False)
        try:
            station = make_station(station_name, 0, 0xF037F, ct.byref(sa))
            check(station, "CreateWindowStationW")
            check(set_station(station), "SetProcessWindowStation")
            try:
                desktop = make_desktop("Worker", None, None, 0, 0xF01FF, ct.byref(sa))
                check(desktop, "CreateDesktopW")
            finally:
                check(set_station(original_station), "restore original station")
        except OSError as error:
            attempts["isolated_desktop_create"] = {"winerror": error.errno, "stage": error.strerror}
        else:
            attempts["restricted_isolated_desktop_system_control"] = verify_child_start(
                token, owner, policy, pending, True, desktop=selected_desktop, system_control=True)
            attempts["restricted_isolated_desktop_python"] = verify_child_start(
                token, owner, policy, pending, True, desktop=selected_desktop)
        print(json.dumps({
            "scope": "synthetic ordinary subprocess launcher model; no G2 driver or Job",
            "user_sid": owner, "fixture": physical_identity(policy), "attempts": attempts,
            "changed_default_desktop_acl": False, "target_driver_imported_or_run": False,
        }, ensure_ascii=False, indent=2))
    finally:
        if desktop:
            close_desktop(desktop)
        if station:
            close_station(station)
        if sd:
            free(sd)
        if token:
            close(token)
        if base:
            close(base)


def verify_session_token():
    # Retain the caller's existing logon-session identity in the restricting
    # list. This does not grant the account SID as a restricting SID or change
    # the shared desktop security descriptor.
    base = wt.HANDLE()
    token = None
    policy = ROOT / "SYNTHETIC_POLICY_ONLY.json"
    staging = ROOT / "staging"
    pending = staging / "SYNTHETIC_UNCOMMITTED_ONLY.dat"
    if policy.read_bytes() != POLICY or pending.read_bytes() != b"fixture only":
        raise RuntimeError("fixture mismatch")
    try:
        check(open_token(get_process(), TOKEN_QUERY | TOKEN_DUPLICATE | TOKEN_ASSIGN_PRIMARY,
                         ct.byref(base)), "OpenProcessToken")
        owner = user_sid(base)
        logon = [sid for sid, flags in token_group_rows(base, 2) if flags & 0xC0000000 == 0xC0000000]
        if len(logon) != 1:
            raise RuntimeError("unique logon SID unavailable")
        token = restricted_token(base, (RESTRICTED_CODE, BUILTIN_USERS, logon[0]))
        access = verify_access(token, policy, staging, pending, list(ROOT.parents))
        mutation_rights = [*access["root_rights"].values(), *access["sealed_rights"].values()]
        mutation_rights.extend(v for path in access["ancestors"].values() for v in path.values())
        file_gate = (access["sealed_read"].get("raw_matches") is True
                     and access["staging_read"]["status"] == access["staging_list"]["status"] == "DENIED"
                     and all(x["status"] == "DENIED" for x in mutation_rights))
        attempts = {}
        if file_gate:
            attempts["restricted_logon_system_control"] = verify_child_start(
                token, owner, policy, pending, True, system_control=True)
            attempts["restricted_logon_python"] = verify_child_start(token, owner, policy, pending, True)
        print(json.dumps({
            "scope": "separate non-elevated synthetic token capability; no target Job or driver",
            "user_sid": owner, "logon_sid": logon[0], "restricting_sids": restricting_sids(token),
            "fixture": physical_identity(policy), "access": access, "file_gate": file_gate,
            "attempts": attempts, "changed_default_desktop_acl": False,
            "target_driver_imported_or_run": False,
        }, ensure_ascii=False, indent=2))
    finally:
        if token:
            close(token)
        if base:
            close(base)


def prepare_appcontainer_fixture(container_sid, owner):
    root = ROOT.with_name("CC02_APPCONTAINER_FIXTURE")
    for ancestor in root.parents:
        observed = attributes(str(ancestor))
        if observed == 0xFFFFFFFF or observed & 0x400:
            raise RuntimeError(f"unverified fixture ancestor: {ancestor}")
    root.mkdir(exist_ok=False)
    install_acl(root, owner, f"(A;;0x1200a0;;;{container_sid})")
    runtime = root / "runtime"
    lib = runtime / "Lib"
    encodings = lib / "encodings"
    vault = root / "vault"
    staging = vault / "staging"
    for path in (runtime, lib, encodings, vault, staging):
        path.mkdir(exist_ok=False)
        rights = "0x1200a9" if path in (runtime, lib, encodings) else "0x1200a0"
        read_acl = "" if path == staging else f"(A;;{rights};;;{container_sid})"
        install_acl(path, owner, read_acl)
    source = Path(sys.executable).parent
    relative = [Path(name) for name in ("python.exe", "python312.dll", "python3.dll",
                                           "vcruntime140.dll", "vcruntime140_1.dll")]
    relative.extend([Path("Lib/os.py"), Path("Lib/codecs.py")])
    relative.extend(p.relative_to(source) for p in sorted((source / "Lib" / "encodings").glob("*.py")))
    entries, size = [], 0
    for rel in relative:
        orig = source / rel
        dst = runtime / rel
        observed = attributes(str(orig))
        if observed == 0xFFFFFFFF or observed & 0x400:
            raise RuntimeError(f"unverified runtime source: {orig}")
        raw = orig.read_bytes()
        size += len(raw)
        if size > 10 * 1024 * 1024:
            raise RuntimeError("fixture runtime byte cap exceeded")
        expected = hashlib.sha256(raw).hexdigest()
        with dst.open("xb") as stream:
            stream.write(raw)
        acl = install_acl(dst, owner, f"(A;;0x1200a9;;;{container_sid})")
        if hashlib.sha256(dst.read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"runtime fixture digest mismatch: {rel}")
        entries.append({"relative": rel.as_posix(), "bytes": len(raw), "sha256": expected, "dacl": acl})
    expected_exe = "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
    if entries[0]["sha256"] != expected_exe:
        raise RuntimeError("frozen interpreter digest mismatch")
    policy = vault / "SYNTHETIC_POLICY_ONLY.json"
    pending = staging / "SYNTHETIC_UNCOMMITTED_ONLY.dat"
    with policy.open("xb") as stream:
        stream.write(POLICY)
    with pending.open("xb") as stream:
        stream.write(b"fixture only")
    install_acl(policy, owner, f"(A;;FR;;;{container_sid})")
    install_acl(pending, owner, "")
    identities = {str(path): physical_identity(path) for path in (root, vault, policy, staging, pending)}
    return runtime / "python.exe", vault, policy, staging, pending, {
        "root": str(root), "identities": identities, "runtime_only_bytes": size,
        "runtime_entries": entries, "same_executable_bytes_at_new_path": True,
    }


def reuse_appcontainer_fixture(previous):
    root = ROOT.with_name("CC02_APPCONTAINER_FIXTURE")
    detail = previous["fixture"]
    if Path(detail["root"]) != root or previous["delete_owned_profile_hresult"] != "0x00000000":
        raise RuntimeError("prior owned fixture and profile cleanup not verified")
    for name, identity in detail["identities"].items():
        path = Path(name)
        if (path != root and root not in path.parents) or physical_identity(path) != identity:
            raise RuntimeError(f"fixture identity changed: {path}")
    runtime = root / "runtime"
    for entry in detail["runtime_entries"]:
        rel = Path(entry["relative"])
        if rel.is_absolute() or ".." in rel.parts:
            raise RuntimeError("unexpected prior runtime entry")
        raw = (runtime / rel).read_bytes()
        if len(raw) != entry["bytes"] or hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            raise RuntimeError(f"runtime fixture changed: {rel}")
    vault = root / "vault"
    staging = vault / "staging"
    policy = vault / "SYNTHETIC_POLICY_ONLY.json"
    pending = staging / "SYNTHETIC_UNCOMMITTED_ONLY.dat"
    if policy.read_bytes() != POLICY or pending.read_bytes() != b"fixture only":
        raise RuntimeError("synthetic fixture changed")
    return runtime / "python.exe", vault, policy, staging, pending, detail


def appcontainer_control(with_fixture=False, *, capture_existing=False, runtime_listing=False):
    # A new, uniquely named user-level profile for this capability check.
    # Do not reuse or delete a preexisting profile.
    userenv = ct.WinDLL("userenv", use_last_error=True)
    profile_new = bind(userenv, "CreateAppContainerProfile", ct.c_long, wt.LPCWSTR, wt.LPCWSTR,
                       wt.LPCWSTR, wt.LPVOID, wt.DWORD, ct.POINTER(wt.LPVOID))
    profile_remove = bind(userenv, "DeleteAppContainerProfile", ct.c_long, wt.LPCWSTR)
    free_sid = bind(advapi, "FreeSid", wt.LPVOID, wt.LPVOID)
    init_list = bind(k32, "InitializeProcThreadAttributeList", wt.BOOL, wt.LPVOID,
                     wt.DWORD, wt.DWORD, ct.POINTER(ct.c_size_t))
    update_attr = bind(k32, "UpdateProcThreadAttribute", wt.BOOL, wt.LPVOID, wt.DWORD,
                       ct.c_size_t, wt.LPVOID, ct.c_size_t, wt.LPVOID, wt.LPVOID)
    delete_list = bind(k32, "DeleteProcThreadAttributeList", None, wt.LPVOID)
    make_pipe = bind(k32, "CreatePipe", wt.BOOL, ct.POINTER(wt.HANDLE),
                     ct.POINTER(wt.HANDLE), ct.POINTER(SecurityAttributes), wt.DWORD)
    handle_flags = bind(k32, "SetHandleInformation", wt.BOOL, wt.HANDLE, wt.DWORD, wt.DWORD)
    create = bind(k32, "CreateProcessW", wt.BOOL, wt.LPCWSTR, wt.LPWSTR, wt.LPVOID,
                  wt.LPVOID, wt.BOOL, wt.DWORD, wt.LPVOID, wt.LPCWSTR,
                  ct.POINTER(StartupInfoEx), ct.POINTER(ProcessInformation))
    previous = None
    if capture_existing:
        previous = json.loads(ROOT.with_name("OBSERVED_CC02_APPCONTAINER_FIXTURE.json").read_text(encoding="utf-8"))
        profile_name = previous["profile_name"]
        prefix = "G2.CC02.IsolationProbe."
        if not profile_name.startswith(prefix) or not profile_name[len(prefix):].isdigit():
            raise RuntimeError("unexpected prior fixture profile")
    else:
        profile_name = f"G2.CC02.IsolationProbe.{os.getpid()}"
    sid = wt.LPVOID()
    result = {
        "scope": "temporary non-elevated AppContainer startup controls only",
        "profile_name": profile_name,
        "target_driver_imported_or_run": False,
        "network_capabilities_granted": 0,
        "attempts": {},
    }
    hr = profile_new(profile_name, profile_name, "G2 synthetic launch qualification",
                     None, 0, ct.byref(sid))
    result["create_profile_hresult"] = f"0x{hr & 0xffffffff:08x}"
    if hr != 0:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    initialized = False
    out_r, out_w, in_r, in_w = (wt.HANDLE() for _ in range(4))
    try:
        name_sid = sid_text(sid)
        if previous and name_sid != previous["profile_sid"]:
            raise RuntimeError("recreated profile SID mismatch")
        result["profile_sid"] = name_sid
        cfg = SecurityCapabilities(sid, None, 0, 0)
        size = ct.c_size_t()
        attribute_count = 2 if capture_existing else 1
        init_list(None, attribute_count, 0, ct.byref(size))
        if not 0 < size.value <= 65536:
            raise RuntimeError("unverified AppContainer attribute size")
        buf = ct.create_string_buffer(size.value)
        check(init_list(buf, attribute_count, 0, ct.byref(size)), "InitializeProcThreadAttributeList")
        initialized = True
        check(update_attr(buf, 0, 0x20009, ct.byref(cfg), ct.sizeof(cfg), None, None),
              "UpdateProcThreadAttribute SecurityCapabilities")
        if capture_existing:
            sa = SecurityAttributes(ct.sizeof(SecurityAttributes), None, True)
            check(make_pipe(ct.byref(out_r), ct.byref(out_w), ct.byref(sa), 16384), "CreatePipe output")
            check(make_pipe(ct.byref(in_r), ct.byref(in_w), ct.byref(sa), 256), "CreatePipe input")
            check(handle_flags(out_r, 1, 0), "SetHandleInformation output reader")
            check(handle_flags(in_w, 1, 0), "SetHandleInformation input writer")
            inherited = (wt.HANDLE * 2)(in_r, out_w)
            check(update_attr(buf, 0, 0x20002, inherited, ct.sizeof(inherited), None, None),
                  "UpdateProcThreadAttribute scoped handles")
        if with_fixture:
            base = wt.HANDLE()
            check(open_token(get_process(), TOKEN_QUERY, ct.byref(base)), "OpenProcessToken")
            try:
                owner = user_sid(base)
            finally:
                close(base)
            if previous:
                image_path, vault, policy, staging, pending, detail = reuse_appcontainer_fixture(previous)
                result["fixture_identity_and_bytes_unchanged"] = True
                if runtime_listing:
                    runtime = image_path.parent
                    result["runtime_listing_only_acl_changes"] = {
                        str(path): install_acl(path, owner, f"(A;;0x1200a9;;;{name_sid})")
                        for path in (runtime, runtime / "Lib", runtime / "Lib" / "encodings")
                    }
                else:
                    result["unchanged_fixture_reused"] = True
            else:
                image_path, vault, policy, staging, pending, detail = prepare_appcontainer_fixture(name_sid, owner)
            result["fixture"] = detail
            result["scope"] = "temporary AppContainer with separately copied synthetic runtime and ACL fixtures"
            image = str(image_path)
            check_raw = (
                f"if open({str(policy)!r}, 'rb').read() != {POLICY!r}: raise SystemExit(38)\n"
                f"try: open({str(pending)!r}, 'rb').close()\n"
                "except PermissionError: pass\n"
                "else: raise SystemExit(39)\n"
                f"try: open({str(policy)!r}, 'r+b').close()\n"
                "except PermissionError: raise SystemExit(37)\n"
                "raise SystemExit(40)\n"
            )
            specs = [("staged_python_acl_fixture", image,
                      [image, "-I", "-S", "-B", "-X", "utf8", "-c", check_raw])]
        else:
            cmd = str(Path(r"C:\Windows\System32\cmd.exe"))
            specs = [
                ("system_control", cmd, [cmd, "/D", "/Q", "/C", "exit", "37"]),
                ("locked_python", sys.executable, [sys.executable, "-I", "-S", "-B", "-X",
                                                   "utf8", "-c", "raise SystemExit(37)"]),
            ]
        for label, image, argv in specs:
            si, pi = StartupInfoEx(), ProcessInformation()
            si.base.cb = ct.sizeof(si)
            si.attribute_list = ct.cast(buf, wt.LPVOID)
            if capture_existing:
                si.base.flags = 0x100
                si.base.stdin, si.base.stdout, si.base.stderr = in_r, out_w, out_w
            command = ct.create_unicode_buffer(subprocess.list2cmdline(argv))
            cwd = str(Path(image).parent) if with_fixture else None
            if not create(image, command, None, None, capture_existing, 0x08080004, None, cwd,
                          ct.byref(si), ct.byref(pi)):
                result["attempts"][label] = {"status": "CREATE_FAILED", "winerror": ct.get_last_error()}
                continue
            if capture_existing:
                close(out_w)
                out_w = wt.HANDLE()
                close(in_w)
                in_w = wt.HANDLE()
            token = wt.HANDLE()
            ended = False
            try:
                token_rights = TOKEN_QUERY | TOKEN_DUPLICATE if with_fixture else TOKEN_QUERY
                check(open_token(pi.process, token_rights, ct.byref(token)), "OpenProcessToken")
                flag = ct.cast(token_buffer(token, 29), ct.POINTER(wt.DWORD)).contents.value
                app_sid_buffer = token_buffer(token, 31)
                actual = ct.cast(app_sid_buffer, ct.POINTER(wt.LPVOID)).contents.value
                if flag != 1 or sid_text(actual) != name_sid:
                    raise RuntimeError("AppContainer SID mismatch")
                if with_fixture:
                    access = verify_access(token, policy, staging, pending, list(vault.parents), root=vault)
                    result["appcontainer_access"] = access
                    deny = [*access["root_rights"].values(), *access["sealed_rights"].values()]
                    deny.extend(v for row in access["ancestors"].values() for v in row.values())
                    secure = (access["sealed_read"].get("raw_matches") is True
                              and access["staging_list"]["status"] == access["staging_read"]["status"] == "DENIED"
                              and all(x["status"] == "DENIED" for x in deny))
                    result["physical_file_gate"] = secure
                    if not secure:
                        raise RuntimeError("fixture access proof did not pass")
                if resume_thread(pi.thread) != 1 or wait(pi.process, 5000) != 0:
                    raise RuntimeError("AppContainer control exit unconfirmed")
                ended = True
                code = wt.DWORD()
                check(exit_code(pi.process, ct.byref(code)), "GetExitCodeProcess")
                result["attempts"][label] = {
                    "status": "VERIFIED" if code.value == 37 else "CHILD_EXIT_UNEXPECTED",
                    "pid": pi.pid, "exit_hex": f"0x{code.value:08x}", "exit_code": code.value,
                    "primary_appcontainer_sid": name_sid,
                }
                if capture_existing:
                    output, n = ct.create_string_buffer(16384), wt.DWORD()
                    if read_file(out_r, output, len(output), ct.byref(n), None):
                        raw = output.raw[:n.value]
                        result["attempts"][label]["diagnostic_output"] = raw.decode("utf-8", errors="replace")
                        result["attempts"][label]["diagnostic_output_bytes"] = n.value
                    else:
                        result["attempts"][label]["diagnostic_pipe_read_winerror"] = ct.get_last_error()
            except (OSError, RuntimeError) as error:
                result["attempts"][label] = {"status": "UNCONFIRMED", "error": str(error)}
            finally:
                if not ended:
                    terminate(pi.process, 254)
                    wait(pi.process, 5000)
                for handle in (token, pi.thread, pi.process):
                    if handle:
                        close(handle)
    except (OSError, RuntimeError) as error:
        result["setup_error"] = str(error)
    finally:
        if initialized:
            delete_list(buf)
        for handle in (out_r, out_w, in_r, in_w):
            if handle:
                close(handle)
        if sid:
            free_sid(sid)
        removed = profile_remove(profile_name)
        result["delete_owned_profile_hresult"] = f"0x{removed & 0xffffffff:08x}"
    print(json.dumps(result, ensure_ascii=False, indent=2))


def main():
    reuse = sys.argv[1:] == ["--verify-existing"]
    if not reuse and sys.argv[1:]:
        raise RuntimeError("use --verify-existing only for the existing synthetic fixtures")
    ancestors = list(ROOT.parents)
    for part in [*ancestors, *([ROOT, ROOT / "staging"] if reuse else [])]:
        observed = attributes(str(part))
        if observed == 0xFFFFFFFF or observed & 0x400:
            raise RuntimeError(f"unverified or reparse ancestor: {part}")
    staging = ROOT / "staging"
    policy = ROOT / "SYNTHETIC_POLICY_ONLY.json"
    pending = staging / "SYNTHETIC_UNCOMMITTED_ONLY.dat"
    if reuse:
        for part in (policy, pending):
            observed = attributes(str(part))
            if observed == 0xFFFFFFFF or observed & 0x400:
                raise RuntimeError(f"unverified or reparse fixture: {part}")
        if policy.read_bytes() != POLICY or pending.read_bytes() != b"fixture only":
            raise RuntimeError("fixture content mismatch")
    else:
        ROOT.mkdir(exist_ok=False)
        staging.mkdir()
        with policy.open("xb") as stream:
            stream.write(POLICY)
        with pending.open("xb") as stream:
            stream.write(b"fixture only")
    base_token = wt.HANDLE()
    check(open_token(get_process(), TOKEN_QUERY | TOKEN_DUPLICATE | TOKEN_ASSIGN_PRIMARY, ct.byref(base_token)),
          "OpenProcessToken")
    try:
        owner = user_sid(base_token)
        acl = {} if reuse else {
            "root": install_acl(ROOT, owner, f"(A;;0x1200a0;;;{RESTRICTED_CODE})"),
            "sealed": install_acl(policy, owner, f"(A;;FR;;;{RESTRICTED_CODE})"),
            "staging": install_acl(staging, owner, ""),
            "staging_payload": install_acl(pending, owner, ""),
        }
        identities = {str(p): physical_identity(p) for p in [ROOT, policy, staging, pending, *ancestors]}
        variants = {}
        for tag, sids, write_only in (
            ("full_restricted", (RESTRICTED_CODE, BUILTIN_USERS), False),
            ("write_restricted", (RESTRICTED_CODE,), True),
        ):
            token = restricted_token(base_token, sids, write_only)
            try:
                if not is_restricted(token):
                    raise RuntimeError("restricted token not confirmed")
                variants[tag] = {
                    "restricting_sids": sids,
                    "access": verify_access(token, policy, staging, pending, ancestors),
                    "child": verify_child_start(token, owner, policy, pending, not write_only),
                }
            finally:
                close(token)
        print(json.dumps({
            "scope": "new synthetic ACL fixtures and inert Python child capability checks only",
            "user_sid": owner, "root": str(ROOT), "protected_dacl_requests": acl,
            "reused_existing_fixtures_without_acl_changes": reuse,
            "base_token_handle_requested_assign_primary": True,
            "identities": identities, "variants": variants, "target_driver_imported_or_run": False,
            "target_jobs_created": 0, "approval_body_read": False,
        }, ensure_ascii=False, indent=2))
    finally:
        close(base_token)


if __name__ == "__main__":
    if sys.argv[1:] == ["--diagnose-launch"]:
        diagnose_launch()
    elif sys.argv[1:] == ["--verify-session-token"]:
        verify_session_token()
    elif sys.argv[1:] == ["--appcontainer-control"]:
        appcontainer_control()
    elif sys.argv[1:] == ["--appcontainer-fixture"]:
        appcontainer_control(with_fixture=True)
    elif sys.argv[1:] == ["--appcontainer-fixture-diagnostic"]:
        appcontainer_control(with_fixture=True, capture_existing=True)
    elif sys.argv[1:] == ["--appcontainer-fixture-runtime-listing"]:
        appcontainer_control(with_fixture=True, capture_existing=True, runtime_listing=True)
    else:
        main()
