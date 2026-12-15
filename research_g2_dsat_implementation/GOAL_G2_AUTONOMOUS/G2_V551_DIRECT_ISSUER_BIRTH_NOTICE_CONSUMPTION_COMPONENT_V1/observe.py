"""Synthetic issuer derives a receipt from process handles and a pinned fixture image."""
import _winapi
import ctypes
from ctypes import wintypes
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import queue
import subprocess
import sys
import struct
import time
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ISSUER_IMAGE = HERE / "issuer.exe"
ENTRY_IMAGE = HERE / "entry.exe"
ROOT_IMAGE = HERE / "root.exe"
S_IMAGE = HERE / "s.exe"
PRE_PATH = BASE / "G2_V474_NATIVE_PRE_RESUME_RECEIPT_CONTROL_V1/observe.py"
GUARD_PATH = BASE / "G2_V489_NATIVE_GUARDED_CREATOR_RECEIVER_COMPONENT_V1/observe.py"
EXPECTED = {
    ISSUER_IMAGE: "08b661524036ea7dccc4a76eaf8a9308aa58589938f8b11007f753da144270dd",
    ENTRY_IMAGE: "20fa17436a278568eb765b398a55e4c2ba85f0f469f236fb916e42e1ac01fbbd",
    ROOT_IMAGE: "f803ad2ab909c02a0175a7ed74531b2704e4c57c53a236f3e0ebec6d74978da1",
    S_IMAGE: "7c33b3c0670c2a3bbe2278deb0b2776c9434a84712a94a430fa0548834c4c7b0",
    HERE / "control.c": "3617091b384c73feb4d52548ca0cd93d3dc0bccca5c987eb085f24e8bc0744e3",
    HERE / "issuer_fixture.inc": "2c9b524d0a71b3917ddc226ad42ab060eb649184b49033a8b4a748bb9f3e7051",
    HERE / "issuer_carrier.h": "4e433acb3de0302e3019354e40a81429d9f56171cc5c142005b376a492b944cf",
    HERE / "supervisor_candidate.c": "267bfd8a3a86ea200e66709c9774d5d9ad3d6acedef9e1ab7b38bedb5847c578",
    HERE / "entry_fixture.inc": "ac9a6083cef9058b11bc3069bc50d15686908b948a0131ec61299d1bfea94c56",
    HERE / "root_fixture.inc": "58b178a0171f9311366420b0abce3e0b38abe7811f3da57c7097852ee69d9d1c",
    HERE / "fixture_provider_lifecycle.h": "7afabfdb1e2fc41470bac6f8ca4a288df57f2e4f6971cf461bd477ea7d210014",
    HERE / "providers.json": "a9c155772c8b26628dcb5cdbf1ca95c1e0993275bd4cf9a88ac6cf5d299b9500",
    HERE / "detached_frame_transport.h": "10ae1d66dbd5d83f6e438f12289f7932a9d245fcde8e922dfd45bff72ef4434c",
    HERE / "g2_root_release_ack_v1.h": "267ead0fc42c876e8e738b43b2c2760969ac7d8b1b11cb7142928a350878ac23",
    HERE / "g2_ack_reader_identity_v1.h": "3b08011598f907aec79610559cd9f464e005f6789203046ecf205db2a8248eb8",
    HERE / "g2_root_release_receive_v1.h": "b55f2ed119bdbb1a68f3e6cfa85bcd8d3c78766feacd80a003b500aa9547a674",
    HERE / "g2_s_birth_prefix_v1.h": "bacfeee5f12e3ed92ced0dace038162af47f4bb67e3c64a7e61a137cc5c1544f",
    PRE_PATH: "ce9e4956f4d1662d55331f30b7fec690c2acff631add8d6660f10f5b234a87ed",
    GUARD_PATH: "431bf924d3a8301e9ec0fbcc59a4b15ca25ccb7aad9c38552656e09bc8ebe6c0",
}


def need(value, reason):
    if not value:
        raise ValueError(reason)


def locked(path):
    data = path.read_bytes()
    need(hashlib.sha256(data).hexdigest() == EXPECTED[path], "SOURCE_CHANGED")
    return data


def module(path, name):
    raw = locked(path)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result


def seal(path, body):
    with path.open("xb", buffering=0) as stream:
        need(stream.write(body) == len(body), "SHORT_SEAL")
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}


def json_seal(path, value):
    return seal(path, (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode("ascii"))


def birth(pre, handle):
    times = [wintypes.FILETIME() for _ in range(4)]
    pre.win(pre.times_of(handle, *(ctypes.byref(t) for t in times)))
    pid = pre.pid_of(handle)
    created = str((times[0].dwHighDateTime << 32) | times[0].dwLowDateTime)
    exited = str((times[1].dwHighDateTime << 32) | times[1].dwLowDateTime)
    need(pid and int(created) > 0 and exited == "0" and _winapi.WaitForSingleObject(handle, 0) == 258,
         "LIVE_ORIGINAL")
    return {"pid": pid, "created": created, "exited": exited}


def terminal(pre, handle, initial):
    need(_winapi.WaitForSingleObject(handle, 0) == 0, "ORIGINAL_TERMINAL")
    times = [wintypes.FILETIME() for _ in range(4)]
    pre.win(pre.times_of(handle, *(ctypes.byref(t) for t in times)))
    pid = pre.pid_of(handle)
    created = str((times[0].dwHighDateTime << 32) | times[0].dwLowDateTime)
    exited = str((times[1].dwHighDateTime << 32) | times[1].dwLowDateTime)
    code = wintypes.DWORD()
    pre.win(pre.exit_of(handle, ctypes.byref(code)))
    need(pid == initial["pid"] and created == initial["created"] and int(exited) >= int(created), "TERMINAL_ID")
    return {"pid": pid, "created": created, "exited": exited, "exit": code.value}


class Overlapped(ctypes.Structure):
    _fields_ = [("internal",ctypes.c_size_t),("internal_high",ctypes.c_size_t),
                ("offset",wintypes.DWORD),("offset_high",wintypes.DWORD),
                ("event",wintypes.HANDLE)]


class RootOutput:
    """One owned raw file with a live reader and a bounded terminal archive."""

    def __init__(self, api, standard_info):
        self.api = api
        self.standard_info = standard_info
        self.path = HERE / "root-stdout.original.raw"
        self.guard = self.writer = self.reader = None
        self.lock = Overlapped()
        self.lock.offset = 8192
        self.locked = False
        self.live_prefix = None
        self.raw = b""
        self.sealed = False
        self.live_polls = 0
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        self.get_lock = k.LockFileEx
        self.get_lock.argtypes = [wintypes.HANDLE,wintypes.DWORD,wintypes.DWORD,
                                  wintypes.DWORD,wintypes.DWORD,ctypes.POINTER(Overlapped)]
        self.get_lock.restype = wintypes.BOOL
        self.unlock = k.UnlockFileEx
        self.unlock.argtypes = [wintypes.HANDLE,wintypes.DWORD,wintypes.DWORD,
                                 wintypes.DWORD,ctypes.POINTER(Overlapped)]
        self.unlock.restype = wintypes.BOOL
        self.rewind = k.SetFilePointerEx
        self.rewind.argtypes = [wintypes.HANDLE,ctypes.c_int64,ctypes.c_void_p,wintypes.DWORD]
        self.rewind.restype = wintypes.BOOL
        try:
            self.guard = api.open(self.path,0xc0020080,share=3,create=True)
            self.facts = api.identity(self.guard,self.path)
            need(self.facts["bytes"] == 0,"RAW_STREAM_INITIAL_EMPTY")
            api.budget.charge("root_raw_capacity_lock")
            api.win(self.get_lock(self.guard.value,3,0,1,0,ctypes.byref(self.lock)),"raw capacity lock")
            self.locked = True
            self.writer = api.open(self.path,0x120084,share=3)
            need(api.identity(self.writer,self.path) == self.facts,"ROOT_RAW_WRITER_SAME_OBJECT")
            api.budget.charge("root_raw_writer_inheritable")
            api.win(api.SetHandleInformation(self.writer.value,1,1),"root raw writer inheritance")
            self.reader = api.open(self.path,0x80020080,share=3)
            need(api.identity(self.reader,self.path) == self.facts,"ROOT_RAW_READER_SAME_OBJECT")
        except Exception:
            self.close()
            raise

    def prefix(self):
        deadline = time.monotonic() + 1.0
        count = self.api.GetFileInformationByHandleEx
        standard = self.standard_info()
        while self.live_polls < 64 and time.monotonic() < deadline:
            self.live_polls += 1
            self.api.budget.charge("root_raw_live_standard_only",read=ctypes.sizeof(standard))
            self.api.win(count(self.reader.value,1,ctypes.byref(standard),ctypes.sizeof(standard)),
                         "root raw live length")
            need(0 <= standard.length <= 128 and standard.links == 1 and
                 not standard.pending_delete and not standard.directory,"ROOT_RAW_LIVE_PREFIX_SCOPE")
            if standard.length == 128:
                found = self.api.identity(self.reader,self.path)
                need(found["identity"] == self.facts["identity"] and found["bytes"] == 128,
                     "ROOT_RAW_FULL_PREFIX_SAME_OBJECT")
                prefix = self.api.read(self.reader,128)
                need(len(prefix) == 128 and prefix[:8] == b"G2SBORN1","ROOT_RAW_LIVE_PREFIX")
                self.api.source_end_identity(self.reader,found)
                raw_file = f"{int.from_bytes(prefix[104:112],'little'):016x}" + prefix[112:128].hex()
                need(raw_file == found["identity"],"ROOT_RAW_PREFIX_FILE_ID")
                root_pid,root_born,s_pid,s_born,owner = struct.unpack("<IQIQQ",prefix[8:40])
                self.live_prefix = prefix
                return {"root_pid":root_pid,"root_created":str(root_born),"pid":s_pid,"created":str(s_born),
                        "owner_process_handle":owner,"manifest_sha256":prefix[40:104].decode("ascii"),
                        "raw_file_id":raw_file,"prefix_sha256":hashlib.sha256(prefix).hexdigest()}
            time.sleep(0.002)
        raise ValueError("ROOT_RAW_LIVE_PREFIX_TIMEOUT")

    def finish(self):
        need(self.live_prefix is not None and self.writer.closed and self.locked,"ROOT_RAW_FINAL_SCOPE")
        after = self.api.identity(self.reader,self.path)
        need(after["identity"] == self.facts["identity"] and 128 < after["bytes"] <= 8192,
             "ROOT_RAW_FINAL_ID_OR_LENGTH")
        self.api.budget.charge("root_raw_terminal_unlock",tail=True)
        self.api.win(self.unlock(self.guard.value,0,1,0,ctypes.byref(self.lock)),"raw terminal unlock")
        self.locked = False
        self.api.flush(self.guard)
        self.api.budget.charge("rewind_original_root_raw",tail=True)
        self.api.win(self.rewind(self.reader.value,0,None,0),"rewind original ROOT stream")
        self.raw=self.api.read(self.reader,after["bytes"],tail=True)
        need(len(self.raw)==after["bytes"] and self.raw[:128]==self.live_prefix and
             not self.api.read(self.reader,1,tail=True),"ROOT_RAW_FINAL_PREFIX_OR_EOF")
        self.api.source_end_identity(self.reader,after)
        row=seal(HERE/"chain.ROOT_stdout.raw",self.raw)
        self.sealed=True
        return {**row,"EOF":True,"issue":None,"calls":2,"requested":after["bytes"]+1,
                "identity":after["identity"],"same_live_prefix":True,"live_polls":self.live_polls}

    def close(self):
        if self.locked:
            self.api.budget.charge("root_raw_cleanup_unlock",tail=True)
            self.api.win(self.unlock(self.guard.value,0,1,0,ctypes.byref(self.lock)),"raw cleanup unlock")
            self.locked=False
        for handle in (self.reader,self.writer,self.guard):
            if handle is not None:
                handle.close(tail=True)


def main():
    pre = module(PRE_PATH, "_v526_pre")
    guarded = module(GUARD_PATH, "_v526_guard")
    sdk = guarded.load_sdk()
    pre.HERE, pre.IMAGE = HERE, ENTRY_IMAGE
    capture_type = sdk.PipeCapture
    sdk.PipeCapture = lambda api, handle, _maximum: capture_type(api, handle, 8192)
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 1
    limits["R2"].update(work_calls=6000, tail_calls=2000, work_read_bytes=33554432, tail_read_bytes=2097152)
    limits["R3"]["handles"] = 96
    api = sdk.Win32(sdk.new_budget(limits))
    actor = types.SimpleNamespace(value=api.GetCurrentProcess())
    need(api.token(actor) == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0,
                              "appcontainer": False, "package_sid": None, "capability_count": 0}, "ACTOR")
    slot = {"schema": "g2-v551-issuer-read-direct-under-root-original/1", "formal_starts": 0, "protected_writes": 0,
            "max_issuer": 1, "max_entry": 1, "max_root": 1, "max_s": 1, "automatic_retries": 0,
            "synthetic_authority_claims": True, "test_only_S_qualification_forced": True}
    slot["issuer_owns_ack_write"] = True
    json_seal(HERE / "fixture.slot.json", slot)
    report = {**slot, "state": "UNKNOWN_NO_RETRY"}
    sources, captures, launch, provider_launch = [], {}, [], []
    primary = ordinary = issuer = reader = issuer_query = proc = root = supervisor = None
    ack_input = None
    root_lane = None

    class RetainingIssuer(guarded.Original):
        def close(self):
            if self.process is not None and not self.terminal:
                marker = HERE / "issuer.pending.json"
                if not marker.exists():
                    json_seal(marker, {"state": "ORIGINAL_RETAINED", "pid": self.pid, "observer_pid": os.getpid()})
                print("ISSUER_ORIGINAL_RETAINED", flush=True)
                _winapi.WaitForSingleObject(self.process.value, _winapi.INFINITE)
                self.terminal = True
            super().close()

    try:
        for path, expected in EXPECTED.items():
            locked(path)
            handle, facts = sdk.hash_and_pin(api, path, expected)
            sources.append((handle, facts))
        catalog = json.loads(locked(HERE / "providers.json"))
        need(catalog["provider_count"] == len(catalog["providers"]) == 11, "PROVIDER_CATALOG_COUNT")
        provider_facts = []
        for row in catalog["providers"]:
            provider_path = Path(row["path"])
            handle, facts = sdk.hash_and_pin(api, provider_path, row["sha256"], require_unique_link=False)
            sources.append((handle, facts))
            need(facts["identity"] == row["identity"] and facts["bytes"] == row["bytes"], "PROVIDER_IDENTITY")
            provider_facts.append(facts)
        actual_aggregate = hashlib.sha256("".join(f["identity"] + f["sha256"] for f in provider_facts).encode("ascii")).hexdigest()
        need(actual_aggregate == catalog["aggregate"], "PROVIDER_AGGREGATE")
        report["providers"] = provider_facts
        report["provider_aggregate"] = actual_aggregate
        role_images = {role: next(f for _, f in sources if Path(f["path"]) == path)
                       for role, path in (("issuer", ISSUER_IMAGE), ("entry", ENTRY_IMAGE),
                                          ("root", ROOT_IMAGE), ("S", S_IMAGE))}
        need(len({f["identity"] for f in role_images.values()}) == 4, "SOURCE_FILE_ID_ALIAS")
        need(len({f["sha256"] for f in role_images.values()}) == 4, "SOURCE_HASH_ALIAS")
        image_facts = role_images["root"]
        p = wintypes.HANDLE()
        api.budget.charge("open_primary_token_duplicate")
        api.win(api.OpenProcessToken(actor.value, 0x0A, ctypes.byref(p)), "primary")
        primary = sdk.OwnedHandle(api, p.value, "primary")
        q = wintypes.HANDLE()
        api.budget.charge("duplicate_identification_token")
        api.win(api.DuplicateTokenEx(primary.value, 8, None, 1, 2, ctypes.byref(q)), "ordinary")
        ordinary = sdk.OwnedHandle(api, q.value, "ordinary")
        issuer = RetainingIssuer(sdk, api, ISSUER_IMAGE, ("--fixture-issuer",))
        desc = api.descriptor(issuer.process)
        mask = api.allowed_mask(desc["raw"], ordinary, mapping=sdk.GenericMapping(0x20000, 0x20000, 0x20000, 0x1fffff))
        need(desc["protected"] and desc["owner"] == sdk.OWNER_SID and mask == 0x20000, "ISSUER_DESCRIPTOR")
        report["issuer_descriptor"] = {"owner": desc["owner"], "protected": desc["protected"],
                                       "sha256": desc["sha256"], "ordinary_maximum": mask}
        report["issuer_access_before"] = guarded.rejected_opens(api, issuer.pid)
        issuer.resume()
        issuer_ready = issuer.lines(1)[0]
        need(issuer_ready["stage"] == "ISSUER_READY" and issuer_ready["pid"] == issuer.pid and
             issuer_ready["writer_private"] and issuer_ready["self_backing_verified"] and
             issuer_ready["self_file_id"] == role_images["issuer"]["identity"] and
             issuer_ready["self_sha256"] == role_images["issuer"]["sha256"] and
             issuer_ready["entry_file_id"] == role_images["entry"]["identity"] and
             issuer_ready["entry_sha256"] == role_images["entry"]["sha256"] and
             issuer_ready["s_file_id"] == role_images["S"]["identity"] and
             issuer_ready["s_sha256"] == role_images["S"]["sha256"] and
             issuer_ready["provider_count"] == 11 and issuer_ready["provider_digest"] == actual_aggregate and
             issuer_ready["provider_initial_mask"] & (1 << 11) and
             not issuer_ready["formal_issuer_qualified"], "ISSUER_READY")
        duplicate = wintypes.HANDLE()
        api.budget.charge("duplicate_issuer_reader", read=ctypes.sizeof(duplicate))
        api.win(api.DuplicateHandle(issuer.process.value, int(issuer_ready["reader_handle"]), api.GetCurrentProcess(),
                                    ctypes.byref(duplicate), 0, True, 2), "issuer reader")
        reader = sdk.OwnedHandle(api, duplicate.value, "issuer_reader")
        need(len(issuer_ready["provider_handles"]) == 22 and len(set(issuer_ready["provider_handles"])) == 22,
             "PROVIDER_HANDLE_VECTOR")
        for index, value in enumerate(issuer_ready["provider_handles"]):
            forwarded = wintypes.HANDLE()
            api.budget.charge("duplicate_issuer_provider_grant", read=ctypes.sizeof(forwarded))
            api.win(api.DuplicateHandle(issuer.process.value, int(value), api.GetCurrentProcess(),
                                       ctypes.byref(forwarded), 0, True, 2), "issuer provider grant")
            provider_launch.append(sdk.OwnedHandle(api, forwarded.value, "provider_launch_" + str(index)))
        query = wintypes.HANDLE()
        api.budget.charge("duplicate_issuer_query", read=ctypes.sizeof(query))
        api.win(api.DuplicateHandle(api.GetCurrentProcess(), issuer.process.value, api.GetCurrentProcess(),
                                    ctypes.byref(query), 0x101000, True, 0), "issuer query")
        issuer_query = sdk.OwnedHandle(api, query.value, "issuer_query")
        root_lane = RootOutput(api,sdk.FileStandardInfo)
        for name in ("S_stdout", "S_stderr", "ROOT_stderr"):
            rd, wr = _winapi.CreatePipe(None, 4096)
            os.set_handle_inheritable(wr, True)
            launch.append(wr)
            stream = os.fdopen(msvcrt.open_osfhandle(rd, os.O_RDONLY | os.O_BINARY), "rb", buffering=0)
            captures[name] = pre.Capture(stream)
        need(issuer_ready["ack_reader_handle"] != issuer_ready["reader_handle"], "DISTINCT_READER_VALUES")
        ack_input = wintypes.HANDLE()
        api.budget.charge("duplicate_issuer_ack_reader", read=ctypes.sizeof(ack_input))
        api.win(api.DuplicateHandle(issuer.process.value, int(issuer_ready["ack_reader_handle"]),
                                    api.GetCurrentProcess(), ctypes.byref(ack_input), 0x120089, True, 0),
                "issuer ACK reader")
        ack_input = sdk.OwnedHandle(api, ack_input.value, "issuer_ACK_reader_launch")
        inherited = [reader.value, launch[0], launch[1], ack_input.value, root_lane.writer.value, launch[2], issuer_query.value,
                     *(handle.value for handle in provider_launch)]
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": inherited})
        report["entry_create_issued"] = True
        proc = subprocess.Popen([str(ENTRY_IMAGE), "--fixture-entry", *map(str, inherited)], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, startupinfo=startup,
                                close_fds=True, bufsize=0, cwd=HERE)
        entry_original = int(proc._handle)
        entry_birth = pre.facts(entry_original)
        need(entry_birth["pid"] == proc.pid and entry_birth["exited"] == "0", "ENTRY_BIRTH")
        entry_notice = queue.Queue(maxsize=1)
        captures["ENTRY_stdout"] = pre.Capture(proc.stdout, entry_notice)
        captures["ENTRY_stderr"] = pre.Capture(proc.stderr)
        reader.close(); reader = None
        issuer_query.close(); issuer_query = None
        for handle in provider_launch:
            handle.close()
        provider_launch.clear()
        ack_input.close(); ack_input = None
        for handle in launch:
            _winapi.CloseHandle(handle)
        launch.clear()
        root_lane.writer.close()
        root_notice_data = json.loads(entry_notice.get(timeout=8))
        need(root_notice_data["stage"] == "ROOT_SUSPENDED" and root_notice_data["launch_copies_closed"] and root_notice_data["self_backing_verified"] and
             root_notice_data["entry_file_id"] == role_images["entry"]["identity"] and
             root_notice_data["entry_sha256"] == role_images["entry"]["sha256"] and root_notice_data["root_file_id"] == image_facts["identity"] and
             root_notice_data["root_sha256"] == image_facts["sha256"] and
             root_notice_data["provider_initial_mask"] & (1 << 11), "ROOT_NOTICE")
        current = _winapi.GetCurrentProcess()
        root = _winapi.DuplicateHandle(entry_original, int(root_notice_data["owner_process_handle"]), current,
                                       0x101040, False, 0)
        root_birth = birth(pre, root)
        need(root_birth["pid"] == root_notice_data["pid"] and root_birth["created"] == root_notice_data["created"],
             "ROOT_ORIGINAL")
        need(proc.stdin.write(b"R") == 1, "ENTRY_ACK")
        proc.stdin.close()
        s_notice_data = root_lane.prefix()
        need(s_notice_data["root_pid"] == root_birth["pid"] and s_notice_data["root_created"] == root_birth["created"] and
             s_notice_data["manifest_sha256"] == root_notice_data["manifest"], "S_NOTICE_CURRENT_ROOT_BINDING")
        report["live_raw_S_notice"] = s_notice_data
        pre.IMAGE = ROOT_IMAGE
        root_live = pre.facts(root)
        need(root_live["pid"] == root_birth["pid"] and root_live["created"] == root_birth["created"] and
             root_live["exited"] == "0", "ROOT_IMAGE")
        supervisor = _winapi.DuplicateHandle(root, int(s_notice_data["owner_process_handle"]), current,
                                             0x101000, False, 0)
        s_birth = birth(pre, supervisor)
        need(s_birth["pid"] == s_notice_data["pid"] and s_birth["created"] == s_notice_data["created"], "S_ORIGINAL")
        pre.IMAGE = S_IMAGE
        s_live = pre.facts(supervisor)
        need(s_live["pid"] == s_birth["pid"] and s_live["created"] == s_birth["created"]
             and s_live["exited"] == "0", "S_SUSPENDED_IMAGE")
        report["S_live_image_before_issuer_signal"] = s_live
        remote_root, remote_raw = wintypes.HANDLE(), wintypes.HANDLE()
        with api.open(root_lane.path,0x80020080,share=3) as notice_reader:
            expect = api.identity(notice_reader,root_lane.path)
            need(expect["identity"] == s_notice_data["raw_file_id"] and expect["bytes"] == 128,
                 "ISSUER_NOTICE_READER_BINDING")
            for source, target, permissions, label in (
                    (root, remote_root, 0x101040, "ROOT"),
                    (notice_reader.value, remote_raw, 0x120089, "raw_notice")):
                api.budget.charge("duplicate_original_" + label + "_to_issuer", read=ctypes.sizeof(target))
                api.win(api.DuplicateHandle(api.GetCurrentProcess(), source, issuer.process.value,
                                            ctypes.byref(target), permissions, False, 0), "duplicate to issuer")
        need(remote_root.value and remote_raw.value and remote_root.value != remote_raw.value,
             "REMOTE_HANDLE_VALUES")
        report["coordinator_S_handle_transfers_to_issuer"] = 0
        command = ("C%d %d %s\n" % (remote_root.value,remote_raw.value,expect["identity"])).encode("ascii")
        api.write(issuer.in_write, command)
        sent = issuer.lines(2)[1]
        need(sent["stage"] == "ISSUER_SENT" and sent["writer_closed"] and sent["process_fields_from_handles"] and
             sent["file_fields_from_root_guard"] and sent["guard_held"] and sent["test_only_authority_claims"] and
             sent["ack_writer_closed"] and sent["ack_bytes"] == 172 and
             sent["S_live_path_matches_guard"] and sent["S_guard_file_id"] == role_images["S"]["identity"] and
             sent["S_guard_sha256"] == role_images["S"]["sha256"] and
             sent["S_query_derived_by_issuer_from_ROOT"] and
             sent["raw_notice_sha256"] == s_notice_data["prefix_sha256"] and
             sent["raw_notice_file_id"] == s_notice_data["raw_file_id"] and
             not sent["formal_issuer_qualified"], "ISSUER_SEND")
        body = bytes.fromhex(sent["receipt_hex"])
        need(len(body) == sent["bytes"] and hashlib.sha256(body).hexdigest() == sent["sha256"], "ISSUER_BODY")
        packet = json.loads(body)
        need(packet["root_pid"] == root_birth["pid"] and packet["root_created"] == root_birth["created"] and
             packet["supervisor_pid"] == s_birth["pid"] and packet["supervisor_created"] == s_birth["created"] and
             packet["observer_pid"] == issuer.pid and int(packet["observer_created"]) == issuer.birth["created"] and
             packet["root_file_id"] == image_facts["identity"] and packet["root_sha256"] == image_facts["sha256"] and
             packet["manifest_sha256"] == root_notice_data["manifest"] and
             packet["joint_proof_sha256"] == root_notice_data["joint"], "ISSUER_DERIVATION")
        report["receipt"] = seal(HERE / "receipt.raw", body)
        report["issuer_sent"] = {k: v for k, v in sent.items() if k != "receipt_hex"}
        report["issuer_access_after_writer_close"] = guarded.rejected_opens(api, issuer.pid)
        # The issuer already wrote and closed the ACK. The coordinator has no ACK writer.
        report["coordinator_ACK_writes"] = 0
        report["entry_exit"] = proc.wait(timeout=15)
        report["ENTRY"] = {"birth": entry_birth, "terminal": terminal(pre, entry_original, entry_birth)}
        report["ROOT"] = {"birth": root_birth, "live_image": root_live, "terminal": terminal(pre, root, root_birth)}
        report["S"] = {"birth": s_birth, "terminal": terminal(pre, supervisor, s_birth)}
        need(_winapi.WaitForSingleObject(issuer.process.value, 0) == 258, "ISSUER_TERMINATED_EARLY")
        api.write(issuer.in_write, b"F")
        issuer.in_write.close()
        report["issuer"] = issuer.finish()
        issuer_lines = [json.loads(line) for line in bytes.fromhex(report["issuer"]["stdout_hex"]).splitlines()]
        report["issuer_final"] = issuer_lines[-1]
        report["streams"] = {name: capture.seal("chain", name) for name, capture in captures.items()}
        report["streams"]["ROOT_stdout"] = root_lane.finish()
        need(all(row["EOF"] and row["issue"] is None for row in report["streams"].values()) and
             all(row["EOF"] and row["issue"] is None for row in report["issuer"]["streams"]), "STREAM_EOF")
        entry_lines = [json.loads(line) for line in bytes(captures["ENTRY_stdout"].raw).splitlines()]
        root_lines = [s_notice_data] + [json.loads(line) for line in root_lane.raw[128:].splitlines()]
        s_lines = [json.loads(line) for line in bytes(captures["S_stdout"].raw).splitlines()]
        need(len(entry_lines) == len(root_lines) == len(s_lines) == 2 and entry_lines[1]["terminal"] and
             entry_lines[1]["originals_closed"] and root_lines[1]["terminal"] and root_lines[1]["originals_closed"] and
             root_lines[1]["birth_notice_written"] and root_lines[1]["birth_notice_sha256"] == s_notice_data["prefix_sha256"] and
             root_lines[1]["ack"] and root_lines[1]["ack_eof"] and not root_lines[1]["ack_issue"] and
             root_lines[1]["ack_sha256"] == sent["ack_sha256"] and root_lines[1]["ack_read_bytes"] == 172 and
             root_lines[1]["receipt_peek_sha256"] == report["receipt"]["sha256"] and root_lines[1]["resumed"] and
             s_lines[0]["self_backing_verified"] and s_lines[0]["provider_initial_mask"] & (1 << 11) and
             s_lines[0]["self_file_id"] == role_images["S"]["identity"] and
             s_lines[0]["self_sha256"] == role_images["S"]["sha256"] and s_lines[1]["accepted"] and s_lines[1]["sender_bound"] and s_lines[1]["observer_closed"] and
             s_lines[1]["test_only_qualification_forced"] and s_lines[1]["receipt_sha"] == report["receipt"]["sha256"] and
             s_lines[1]["receipt_bytes"] == len(body) and report["issuer_final"]["guard_rechecked"] and
             report["issuer_final"]["provider_count"] == 11 and report["issuer_final"]["closed"] and
             report["issuer_final"]["provider_final_mask"] == issuer_ready["provider_initial_mask"] and
             entry_lines[1]["provider_final_mask"] == root_notice_data["provider_initial_mask"] and
             root_lines[1]["provider_final_mask"] == root_lines[1]["provider_initial_mask"] and
             s_lines[1]["provider_final_mask"] == s_lines[0]["provider_initial_mask"] and
             report["issuer"]["exit"] == 0 and report["entry_exit"] == 0 and
             all(report[k]["terminal"]["exit"] == 0 for k in ("ENTRY", "ROOT", "S")), "CHAIN_RESULT")
        report["S_decision"] = s_lines[1]
        report["ROOT_FINAL"] = root_lines[1]
        report["ENTRY_FINAL"] = entry_lines[1]
        report["image"] = image_facts
        report["role_images"] = role_images
        for handle, facts in sources:
            api.source_end_identity(handle, facts)
        report["state"] = "PASS_DIRECT_ISSUER_NOTICE_AND_ORIGINAL_S"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
    finally:
        if proc is not None and proc.poll() is None:
            json_seal(HERE / "entry.pending.json", {"state": "ORIGINAL_RETAINED", "pid": proc.pid,
                                                      "observer_pid": os.getpid()})
            print("ENTRY_ORIGINAL_RETAINED", flush=True)
            proc.wait()
        if proc is not None:
            if captures and "streams" not in report:
                report["streams"] = {}
                for name, capture in captures.items():
                    try:
                        report["streams"][name] = capture.seal("chain", name)
                    except Exception as error:
                        report["streams"][name] = {"state": "UNKNOWN", "error": type(error).__name__}
            proc._handle.Close()
            report["ENTRY_original_closed"] = True
        if supervisor is not None:
            _winapi.CloseHandle(supervisor)
            report["S_query_closed"] = True
        if root is not None:
            _winapi.CloseHandle(root)
            report["ROOT_query_closed"] = True
        for handle in launch:
            _winapi.CloseHandle(handle)
        if root_lane is not None:
            root_lane.close()
        if ack_input is not None:
            ack_input.close(tail=True)
        if reader is not None:
            reader.close(tail=True)
        if issuer_query is not None:
            issuer_query.close(tail=True)
        for handle in reversed(provider_launch):
            handle.close(tail=True)
        if issuer is not None:
            issuer.close()
            report["issuer_original_closed"] = issuer.process is None
        if ordinary is not None:
            ordinary.close(tail=True)
        if primary is not None:
            primary.close(tail=True)
        for handle, _ in reversed(sources):
            handle.close(tail=True)
        report["named_sdk_budget"] = api.budget.snapshot()
        if api.budget.live_handles or api.budget.retained:
            report["state"] = "UNKNOWN_CLEANUP"
        json_seal(HERE / "fixture.actual.json", report)
    print(report["state"], flush=True)
    return 0 if report["state"] == "PASS_DIRECT_ISSUER_NOTICE_AND_ORIGINAL_S" else 2


if __name__ == "__main__":
    raise SystemExit(main())
