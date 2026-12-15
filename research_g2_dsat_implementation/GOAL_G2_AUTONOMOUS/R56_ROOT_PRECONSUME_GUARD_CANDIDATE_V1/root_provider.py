"""R56 successor ROOT and shared protection adapter; source draft only.

Standard Win32 engineering under the existing R56 contract. The independent
entry, source closure, continuous RSS guard and whole-budget certificates are
runtime prerequisites. This file issues no approval and changes no baseline.
All elevated Administrators/SYSTEM in the isolated experiment are the explicit
TCB; role strings supply no isolation between processes with the same token.
"""

ROOT = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3"
SELF = ROOT + r"\root_provider.py"
HOST = ROOT + r"\trusted_h.py"
LEAF = ROOT + r"\targeted_validator.py"
PYTHON = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe"
PYTHON_SHA = "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
SDK = r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py"
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
SDK_BYTES = 187148
PROTECTED_SD = "O:BAG:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;RC;;;OW)"
MUTATION = 0x000D0156


def runtime():
    global argparse, ctypes, hashlib, json, os, Path, subprocess, sys, threading, time, types
    import argparse, ctypes, json, os, subprocess, sys, threading, time, types
    from pathlib import Path
    from _sha2 import sha256
    hashlib = types.SimpleNamespace(sha256=sha256)


def need(value, code):
    if not value:
        raise RuntimeError(code)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("utf-8") + b"\n"


def loaded(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


class Bridge:
    """Import every SDK request into the owning H/L/ROOT ledger before dispatch.

    io and win32 intentionally overlap: one is the joint explicit-call account,
    the other the actor's native subset. Payload is charged by requested bytes.
    SDK read requests are conservatively charged even for short/failed reads.
    """
    def __init__(self, budget, counter, native, limits):
        self.budget, self.counter, self.native = budget, counter, native
        self.limits = limits
        self.cleanup = False
        self.pending_remote = 0
        self.live_handles = self.peak_handles = 0
        self.retained, self.events = [], []
        self._lock = threading.RLock()

    def charge(self, operation, *, read=0, write=0, tail=False, calls=1):
        need(type(calls) is int and calls > 0 and read >= 0 and write >= 0, "SDK_CHARGE")
        tail = tail or self.cleanup
        self.budget.io_admit("close.sdk" if tail else "read.sdk")
        self.counter["calls"] += calls
        self.counter["read_bytes"] += read
        need(self.counter["calls"] <= 10000 and self.counter["read_bytes"] <= 33554432,
             "SDK_EXPLICIT_CEILING")
        self.budget.take("io", calls)
        self.budget.take("win32", calls)
        if "read_bytes" in self.budget.used:
            self.budget.take("read_bytes", read)
        if write:
            self.budget.take("payload", write)
        self.events.append({"operation": operation, "calls": calls, "read": read,
                            "write": write, "tail": tail})

    def hold(self):
        with self._lock:
            need(self.live_handles + 1 + self.pending_remote + len(self.native.handles) <= self.limits["handles"],
                 "JOINT_OWNED_HANDLES")
            self.live_handles += 1
            self.peak_handles = max(self.peak_handles, self.live_handles)

    def admit_native(self, count):
        """Caller holds _lock through creation and registration of all slots."""
        need(type(count) is int and count > 0, "ROOT_NATIVE_SLOT_COUNT")
        with self._lock:
            need(self.live_handles + self.pending_remote + len(self.native.handles) + count
                 <= self.limits["handles"], "ROOT_JOINT_NATIVE_SLOTS")

    def released(self):
        with self._lock:
            need(self.live_handles > 0, "SDK_HANDLE_ACCOUNT")
            self.live_handles -= 1

    def creation(self, kind):
        need(kind in ("directories", "files"), "SDK_CREATION_KIND")
        if kind == "directories":
            self.budget.take("directories")

    def start(self):
        raise RuntimeError("SDK_PROCESS_CREATION_OUTSIDE_ROOT_NATIVE")


class Protection:
    def __init__(self, reader, budget, counter, native, admission, recipient=None):
        need(admission.get("authority_mode") == "ELEVATED_ADMIN_TCB"
             and admission.get("trusted_principals") == ["S-1-5-18", "S-1-5-32-544"]
             and type(admission.get("parent_objects")) is dict,
             "R56_AUTHORITY_MODE_REQUIRED")
        raw = reader(SDK, SDK_BYTES)
        need(len(raw) == SDK_BYTES and hashlib.sha256(raw).hexdigest() == SDK_SHA, "SDK_SOURCE")
        self.sdk = loaded(raw, SDK, "_r56_qualified_sdk_" + str(os.getpid()))
        self.ledger = Bridge(budget, counter, native, {"handles": budget.limits.get("handles", 16)})
        self.api = self.sdk.Win32(self.ledger)
        self._guard_sdk_creation_methods()
        self._guard_native_creation_methods(native)
        # Reuse the observed Win32 queries with this contract's exact Py312
        # image; the CC02 convenience guard is fixed to its own Py314 image.
        with self.ledger._lock:
            self.ledger.admit_native(1)
            self.ledger.charge("open_R56_actual_self_query")
            process = self.sdk.OwnedHandle(self.api, self.api.OpenProcess(0x1000, False, os.getpid()), "R56_self")
        try:
            facts = self.api.fingerprint(process, expected_pid=os.getpid())
            token = self.api.token(process)
            need(token["user_sid"] == self.sdk.OWNER_SID and token["type"] == 1
                 and token["elevated"] == 1 and not token["appcontainer"]
                 and Path(facts["image"]) == Path(sys.executable), "R56_ACTUAL_ADMIN_HOST_REQUIRED")
            self.actor = {"process": facts, "token": token}
        finally:
            process.close()
        self.pins, self.records, self.directories = [], [], {}
        self.pending_creations = []
        self.recipient, self.exports = recipient, []
        self.parent_objects = admission["parent_objects"]
        self.ordinary = self.api.linked_ordinary_token()

    def _guard_sdk_creation_methods(self):
        # RLock spans each existing SDK method and all of its handle adoption.
        for name, count in (("open", 1), ("token", 1), ("linked_ordinary_token", 3), ("pipe", 2)):
            original = getattr(self.api, name)
            def guarded(*args, _original=original, _count=count, **kwargs):
                with self.ledger._lock:
                    self.ledger.admit_native(_count)
                    return _original(*args, **kwargs)
            setattr(self.api, name, guarded)

    def _guard_native_creation_methods(self, native):
        # ROOT's initial placeholder has no creators; H/L pass their Native.
        for name, count in (("make_job", 1), ("pipe", 2)):
            original = getattr(native, name, None)
            if original is None:
                continue
            def guarded(*args, _original=original, _count=count, **kwargs):
                with self.ledger._lock:
                    self.ledger.admit_native(_count)
                    try:
                        return _original(*args, **kwargs)
                    except BaseException:
                        native.ownership_unknown = True
                        raise
            setattr(native, name, guarded)

    def pin_directory(self, path):
        if str(path) in self.directories:
            return self.directories[str(path)]
        handle = self.api.open(Path(path), 0x120081, directory=True, share=3)
        self.pins.append(handle)
        facts = self.api.identity(handle, Path(path), directory=True)
        need(self.parent_objects.get(str(path)) == facts["identity"], "R56_PARENT_PHYSICAL_BINDING")
        self.directories[str(path)] = handle, facts
        return handle, facts

    def ancestors(self, path):
        for parent in reversed(Path(path).parents):
            self.pin_directory(parent)

    def protected(self, handle, path, directory=False):
        facts = self.api.identity(handle, Path(path), directory=directory)
        descriptor = self.api.descriptor(handle)
        granted = self.api.allowed_mask(descriptor["raw"], self.ordinary)
        need(descriptor["owner"] in ("S-1-5-18", "S-1-5-32-544", self.sdk.TRUSTED_INSTALLER_SID)
             and descriptor["protected"] and not (granted & MUTATION), "R56_OBJECT_AUTHORITY")
        self.records.append({"path": str(path), "object": facts,
                             "owner": descriptor["owner"], "ordinary_maximum": granted,
                             "descriptor_sha256": hashlib.sha256(descriptor["raw"]).hexdigest()})
        return facts

    def mkdir(self, path):
        # NtCreateFile(FILE_CREATE|FILE_DIRECTORY_FILE) returns the new original
        # handle atomically. This avoids a create-then-reopen gap beneath the
        # historical parents, whose existing ACLs remain preserved.
        handle = self.atomic_directory(Path(path), PROTECTED_SD)
        facts = self.protected(handle, path, True)
        self.directories[str(path)] = handle, facts
        if self.recipient is not None:
            self.export_pin(handle, path, facts)
        return facts

    def atomic_directory(self, path, sddl):
        need(path.name and path.name not in (".", "..") and "\\" not in path.name
             and "/" not in path.name, "DIRECTORY_LEAF")
        parent, _ = self.pin_directory(path.parent)
        class Unicode(ctypes.Structure):
            _fields_ = [("length", ctypes.c_uint16), ("maximum", ctypes.c_uint16), ("buffer", ctypes.c_void_p)]
        class Attributes(ctypes.Structure):
            _fields_ = [("length", ctypes.c_uint32), ("root", ctypes.c_void_p),
                        ("name", ctypes.c_void_p), ("flags", ctypes.c_uint32),
                        ("security", ctypes.c_void_p), ("qos", ctypes.c_void_p)]
        class Status(ctypes.Structure):
            _fields_ = [("status_or_pointer", ctypes.c_void_p), ("information", ctypes.c_size_t)]
        need(ctypes.sizeof(Unicode) == 16 and ctypes.sizeof(Attributes) == 48 and
             ctypes.sizeof(Status) == 16 and Attributes.security.offset == 32, "NT_DIRECTORY_ABI")
        body = ctypes.create_unicode_buffer(path.name)
        width = len(path.name.encode("utf-16-le"))
        need(width <= 65532, "NT_DIRECTORY_NAME_WIDTH")
        name = Unicode(width, width + 2, ctypes.cast(body, ctypes.c_void_p))
        descriptor, returned, status = ctypes.c_void_p(), ctypes.c_void_p(), Status()
        nt = ctypes.WinDLL(r"C:\Windows\System32\ntdll.dll").NtCreateFile
        nt.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_void_p,
                       ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32,
                       ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32]
        nt.restype = ctypes.c_int32
        self.ledger.charge("decode_directory_descriptor_and_release", calls=2)
        self.api.win(self.api.ConvertStringSecurityDescriptorToSecurityDescriptorW(
            sddl, 1, ctypes.byref(descriptor), None), "atomic directory descriptor")
        attributes = Attributes(48, parent.value, ctypes.addressof(name), 0x40 | 0x1000, descriptor, None)
        pending = {"path": str(path), "returned": returned, "io_status": status, "state": "NOT_ISSUED"}
        self.pending_creations.append(pending)
        try:
            with self.ledger._lock:
                self.ledger.admit_native(1)
                self.ledger.creation("directories")
                self.ledger.charge("NtCreateFile_exclusive_directory_original", read=24)
                # After this marker a lost return is conservatively unknown.
                pending["state"] = "CALL_DISPATCHING"
                result = nt(ctypes.byref(returned), 0x120081, ctypes.byref(attributes), ctypes.byref(status),
                            None, 0x10, 3, 2, 0x1 | 0x20 | 0x200000, None, 0)
                pending.update(state="RETURNED", status=int(result))
                if returned.value:
                    handle = self.sdk.OwnedHandle(self.api, returned.value, "atomic_new_directory")
                    self.pins.append(handle)
            need(result >= 0 and returned.value and status.information == 2, "NT_DIRECTORY_CREATE_" + hex(result & 0xffffffff))
            pending["state"] = "OWNED_CONFIRMED"
            return handle
        finally:
            self.api.LocalFree(descriptor)

    def export_pin(self, handle, path, facts):
        """Duplicate the original non-delete-shared directory into live ROOT.

        The ROOT copy exists before the creator starts using the output. A lost
        report leaves an unregistered ROOT handle and UNKNOWN; the independent
        outer process owner must retain ROOT through confirmed termination.
        """
        target = self.recipient
        with self.ledger._lock:
            self.ledger.admit_native(1)
            self.ledger.charge("open_original_ROOT_query_duplicate")
            process = self.sdk.OwnedHandle(self.api, self.api.OpenProcess(0x1040, False, target["pid"]), "ROOT_recipient")
        try:
            actual = self.api.fingerprint(process, expected_pid=target["pid"])
            need(actual["created"] == target["creation_ticks"] and actual["exited"] == 0
                 and Path(actual["image"]) == Path(target["image"]), "OUTPUT_PIN_ROOT_BIRTH")
            duplicate = ctypes.c_void_p()
            self.ledger.charge("DuplicateHandle_directory_to_ROOT")
            self.api.win(self.api.DuplicateHandle(ctypes.c_void_p(-1), handle.value, process.value,
                ctypes.byref(duplicate), 0x120081, False, 0), "directory handoff to original ROOT")
            need(duplicate.value, "OUTPUT_PIN_DUPLICATE_UNKNOWN")
            self.exports.append({"path": str(path), "identity": facts["identity"],
                                 "handle": int(duplicate.value), "ROOT_identity": target})
        finally:
            process.close()

    def adopt_exports(self, rows, identity, allowed):
        need(type(rows) is list and {r["path"] for r in rows} == set(allowed)
             and len(rows) == len(allowed), "ROOT_EXPORTED_PIN_SCOPE")
        for row in rows:
            need(row["ROOT_identity"] == identity and type(row["handle"]) is int
                 and row["handle"] > 0 and self.ledger.pending_remote > 0, "ROOT_EXPORTED_PIN_IDENTITY")
            need(all(row["handle"] != h.value for h in self.pins if not h.closed), "ROOT_DUPLICATE_PIN_ADOPTION")
            self.ledger.pending_remote -= 1
            handle = self.sdk.OwnedHandle(self.api, row["handle"], "ROOT_received_directory")
            self.pins.append(handle)
            facts = self.protected(handle, row["path"], True)
            need(facts["identity"] == row["identity"], "ROOT_EXPORTED_PIN_OBJECT")

    def pin_source(self, reference):
        handle, observed = self.sdk.hash_and_pin(self.api, Path(reference["path"]), reference["sha256"])
        self.pins.append(handle)
        self.protected(handle, reference["path"])
        need(observed["bytes"] == reference["bytes"], "SOURCE_LENGTH")
        return observed

    def pin_manifest_bootstrap(self, path, expected_identity, expected_digest):
        """Retain a separate no-write-sharing read handle through ROOT custody."""
        need(type(expected_identity) is str and len(expected_identity) == 48 and
             all(c in "0123456789abcdef" for c in expected_identity), "ROOT_BOOTSTRAP_ID_FORMAT")
        handle = self.api.open(Path(path), 0x80020080, share=1)
        self.pins.append(handle)
        before = self.protected(handle, path)
        need(before["identity"] == expected_identity and before["bytes"] == 64,
             "ROOT_BOOTSTRAP_GUARD_ID")
        data = self.api.read(handle, 64)
        need(len(data) == 64 and data == expected_digest.encode("ascii") and
             self.api.read(handle, 1) == b"" and self.api.identity(handle, Path(path)) == before,
             "ROOT_BOOTSTRAP_GUARD_READBACK")
        return before

    def publish(self, path, raw):
        need(type(raw) is bytes and len(raw) <= 2097152, "ROOT_PUBLICATION_CAP")
        handle = self.api.open(Path(path), 0xc0020080, create=True, sddl=PROTECTED_SD)
        self.pins.append(handle)
        before = self.protected(handle, path)
        need(before["bytes"] == 0, "ROOT_NEW_RECORD")
        for offset in range(0, len(raw), 4096):
            self.api.write(handle, raw[offset:offset + 4096], tail=self.ledger.cleanup)
        self.api.flush(handle)
        handle.close(tail=self.ledger.cleanup)
        self.api.sync_directory(Path(path).parent)
        facts, returned = self.api.file_bytes(Path(path), len(raw), expected_id=before["identity"])
        need(returned == raw, "ROOT_PUBLICATION_READBACK")
        return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                "identity": facts["identity"]}

    def close(self):
        self.ledger.cleanup = True
        issues = []
        for handle in reversed(self.pins + [self.ordinary]):
            if handle.closed:
                continue
            try:
                handle.close(tail=True)
            except BaseException as error:
                issues.append(type(error).__name__)
        need(not issues and self.ledger.live_handles == 0 and not self.ledger.retained
             and self.ledger.pending_remote == 0,
             "R56_PROTECTION_CLOSE_UNKNOWN")
        need(all(r["state"] == "OWNED_CONFIRMED" or
                 (r["state"] == "NOT_ISSUED" and not r["returned"].value) or
                 (r["state"] == "RETURNED" and r["status"] < 0 and not r["returned"].value)
                 for r in self.pending_creations), "DIRECTORY_RETURN_SLOT_UNKNOWN")


def provider(reference, reader):
    need(reference["path"] == SELF, "ROOT_PROVIDER_PATH")
    raw = reader(reference["path"], reference["bytes"])
    need(len(raw) == reference["bytes"] and hashlib.sha256(raw).hexdigest() == reference["sha256"],
         "ROOT_PROVIDER_SOURCE")
    module = loaded(raw, reference["path"], "_r56_protection_" + str(os.getpid()))
    module.runtime()
    return module


def bootstrap_digest(counter, io):
    """Exactly two unbuffered reads on the inherited readonly regular file.

    No refill/retry. Native file access/identity and exclusive last-writer
    closure are independently established by ROOT before H resumes.
    """
    import msvcrt
    descriptor = 0
    native = io("bootstrap.os_handle", msvcrt.get_osfhandle, descriptor)
    info = io("bootstrap.fstat", os.fstat, descriptor)
    import stat
    need(native > 0 and stat.S_ISREG(info.st_mode) and info.st_size == 64, "ROOT_DIGEST_REGULAR_64")
    counter["read_bytes"] += 64
    first = io("bootstrap.read64", os.read, descriptor, 64)
    need(len(first) == 64 and all(c in b"0123456789abcdef" for c in first), "ROOT_DIGEST_SHORT_OR_HEX")
    counter["read_bytes"] += 1
    tail = io("bootstrap.read1", os.read, descriptor, 1)
    need(tail == b"", "ROOT_DIGEST_TRAILING_BYTES")
    io("bootstrap.close", sys.stdin.close)
    return first.decode("ascii")


def read_manifest_bootstrap(counter, events):
    """Receive one exact digest from the pre-bound readonly regular file.

    An independent qualified entry must establish the inherited object and
    loader/source continuity before Python begins. The root later verifies the
    same physical object under a separately opened no-write-sharing guard.
    """
    import msvcrt
    import stat

    def call(site, operation, *args, requested=0):
        need(counter["calls"] + 1 <= 256 and counter["read_bytes"] + requested <= 4194304,
             "ROOT_BOOTSTRAP_CEILING")
        counter["calls"] += 1
        counter["read_bytes"] += requested
        row = {"operation": site, "calls": 1, "read": requested, "state": "ISSUED"}
        events.append(row)
        value = operation(*args)
        row["state"] = "RETURNED"
        return value

    handle = call("manifest_bootstrap.os_handle", msvcrt.get_osfhandle, 0)
    facts = call("manifest_bootstrap.fstat", os.fstat, 0)
    need(handle > 0 and stat.S_ISREG(facts.st_mode) and facts.st_size == 64,
         "ROOT_MANIFEST_DIGEST_REGULAR64")
    library = call("manifest_bootstrap.ntdll_resolve", lambda: ctypes.WinDLL(
        "ntdll.dll", use_last_error=True, winmode=0x00000800))
    query = library.NtQueryObject
    query.argtypes = [ctypes.c_void_p, ctypes.c_int32, ctypes.c_void_p,
                      ctypes.c_uint32, ctypes.c_void_p]
    query.restype = ctypes.c_int32
    details, returned = ctypes.create_string_buffer(56), ctypes.c_uint32()
    status = call("manifest_bootstrap.NtQueryObject", query, handle, 0, details, 56,
                  ctypes.byref(returned), requested=56)
    granted = int.from_bytes(details.raw[4:8], "little")
    need(status == 0 and returned.value == 56 and granted & 1 and not (granted & 0xD0156),
         "ROOT_MANIFEST_DIGEST_ACCESS")
    first = call("manifest_bootstrap.read64", os.read, 0, 64, requested=64)
    need(len(first) == 64 and all(c in b"0123456789abcdef" for c in first),
         "ROOT_MANIFEST_DIGEST_SHORT_OR_HEX")
    tail = call("manifest_bootstrap.read1", os.read, 0, 1, requested=1)
    need(tail == b"", "ROOT_MANIFEST_DIGEST_TRAILING_BYTES")
    call("manifest_bootstrap.close", sys.stdin.close)
    need(sys.stdin.closed, "ROOT_MANIFEST_DIGEST_CLOSE_UNCONFIRMED")
    return first.decode("ascii"), {"volume": facts.st_dev, "file_id": facts.st_ino,
        "granted_access": granted, "read_requests": 65, "metadata_requests": 56,
        "eof": True, "stdin_close_returned": True}


def create_root_job(native, protection, state):
    state["job_create_state"] = "NOT_ISSUED"
    with protection.ledger._lock:
        protection.ledger.admit_native(1)
        state["job_create_state"] = "DISPATCHING"
        try:
            handle, error = native.call("CreateJobObjectW", None, None)
            state["job_create_winerror"] = int(error)
            if not handle:
                state["job_create_state"] = "RETURNED_FALSE"
                raise OSError(error, "R56_WIN32_CreateJobObjectW")
            state["job_create_state"] = "RETURNED_SUCCESS"
            state["job_raw_handle"] = int(handle)
            state["job"] = native.own(state["job_raw_handle"])
            state["job_create_state"] = "OWNED"
            return state["job"]
        except BaseException:
            native.ownership_unknown = True
            raise


def create_root_pipe(native, protection, state, name, size):
    need(name in ("stdout", "stderr"), "ROOT_PIPE_NAME")
    key = name + "_pipe"
    state[key + "_create_state"] = "NOT_ISSUED"
    with protection.ledger._lock:
        protection.ledger.admit_native(2)
        native.budget.take("pipe_hint", size)
        reader, writer = ctypes.c_void_p(), ctypes.c_void_p()
        security = native.SA(ctypes.sizeof(native.SA), None, 1)
        state[key + "_create_state"] = "DISPATCHING"
        try:
            returned, error = native.call("CreatePipe", ctypes.byref(reader), ctypes.byref(writer),
                                          ctypes.byref(security), size)
            state[key + "_create_winerror"] = int(error)
            if not returned:
                state[key + "_create_state"] = "RETURNED_FALSE"
                raise OSError(error, "R56_WIN32_CreatePipe")
            state[key + "_create_state"] = "RETURNED_SUCCESS"
            state[key + "_raw_read"] = int(reader.value or 0)
            state[key + "_raw_write"] = int(writer.value or 0)
            read_handle = native.own(state[key + "_raw_read"])
            write_handle = native.own(state[key + "_raw_write"])
            state[key + "_create_state"] = "OWNED"
        except BaseException:
            native.ownership_unknown = True
            raise
        state[key + "_inherit_state"] = "DISPATCHING"
        native.good("SetHandleInformation", read_handle, 1, 0)
        state[key + "_inherit_state"] = "RETURNED_SUCCESS"
        return read_handle, write_handle


def create_guarded_child(native, protection, state, process, create_args, role):
    """Retain one return-slot object and never retry a child creation."""
    need(role in ("H", "L", "W"), "R56_CHILD_ROLE")
    with protection.ledger._lock:
        need(getattr(native, "creation_slot", None) is None, "R56_CHILD_CREATE_RETRY_REFUSED")
        slot = {"role": role, "phase": "NOT_ISSUED", "returned": None,
                "winerror": None, "process": process, "process_registered": False,
                "thread_registered": False}
        native.creation_slot = slot
        key = role + "_create_"
        state[key + "state"] = "NOT_ISSUED"
        protection.ledger.admit_native(2)
        slot["phase"] = "DISPATCHING"
        state[key + "state"] = "DISPATCHING"
        try:
            returned, error = native.call("CreateProcessW", *create_args)
            slot["returned"] = bool(returned)
            slot["winerror"] = int(error)
            state[key + "winerror"] = int(error)
            if not returned:
                slot["phase"] = "RETURNED_FALSE"
                state[key + "state"] = "RETURNED_FALSE"
                prefix = "R53_WIN32_" if role == "W" else "R56_WIN32_"
                raise OSError(error, prefix + "CreateProcessW")
            slot["phase"] = "RETURNED_SUCCESS"
            state[key + "state"] = "RETURNED_SUCCESS"
            state.update(created=True, process=int(process.process), thread=int(process.thread), pid=int(process.pid))
            native.own(state["process"])
            slot["process_registered"] = True
            native.own(state["thread"])
            slot["thread_registered"] = True
            slot["phase"] = "OWNED"
            state[key + "state"] = "OWNED"
        except BaseException:
            native.ownership_unknown = True
            raise


def creation_slot_receipt(native):
    """Project slots; failure or lost-return raw values are never treated as handles."""
    slot = getattr(native, "creation_slot", None)
    if slot is None:
        return {"state": "NOT_ALLOCATED"}
    result = {"role": slot["role"], "phase": slot["phase"], "returned": slot["returned"],
              "winerror": slot["winerror"], "process_registered": slot["process_registered"],
              "thread_registered": slot["thread_registered"]}
    # Snapshot only the local PROCESS_INFORMATION bytes. Unknown/false return
    # values remain untrusted and are never adopted as handles from this copy.
    try:
        process = slot["process"]
        need(ctypes.sizeof(process) == 24, "R56_CREATION_SLOT_ABI")
        result["raw_slot_snapshot_hex"] = ctypes.string_at(ctypes.byref(process), 24).hex()
        result["raw_slot_snapshot_status"] = "PROCESS_LOCAL_UNTRUSTED_BYTES"
    except BaseException:
        result["raw_slot_snapshot_hex"] = None
        result["raw_slot_snapshot_status"] = "UNKNOWN"
    if slot["returned"] is True and slot["phase"] in ("RETURNED_SUCCESS", "OWNED"):
        try:
            process = slot["process"]
            result["raw_success_slots"] = {"process": int(process.process or 0),
                "thread": int(process.thread or 0), "pid": int(process.pid), "tid": int(process.tid),
                "independent_identity_bound": False}
        except BaseException:
            result["raw_success_slots"] = "UNKNOWN_UNAVAILABLE"
    else:
        result["raw_success_slots"] = "UNTRUSTED_NOT_INTERPRETED"
    return result


def final_tail(native, state, streams, pairs):
    """One bounded final round, shared by normal and first-failure paths."""
    if state.get("tail_attempted"):
        need(state.get("streams_complete") is True, "PRIOR_TAIL_UNKNOWN")
        return
    state["tail_attempted"] = True
    for name, key in pairs:
        handle = state.get(key)
        if handle is None:
            continue
        for _ in range(17):
            need(time.monotonic() < native.budget.read_deadline, "TAIL_READ_CUTOFF")
            if not native.drain(handle, streams[name], cleanup=True):
                break
        need(native.stream_eof.get(handle) is True, "TAIL_EOF_UNKNOWN")
    state["streams_complete"] = all(state.get(key) is None or native.stream_eof.get(state[key]) is True
                                    for _, key in pairs)


def final_account(role, budget, protection, io):
    need(protection.ledger.live_handles == 0 and not protection.ledger.retained,
         "SDK_FINAL_RELEASE_UNKNOWN")
    raw = canonical({"schema": "r56-successor-final-counters/1", "role": role,
        "usage_before_report": dict(budget.used), "report_io_calls": 2,
        "exported_directory_pins": protection.exports,
        "io_after_report": budget.used["io"] + 2, "protection_close_confirmed": True})
    need(len(raw) <= 4096, "FINAL_ACCOUNT_CAP")
    budget.take("payload", len(raw))
    returned = io("suite.final_stdout.close", sys.stdout.buffer.write, raw)
    need(returned == len(raw), "FINAL_ACCOUNT_SHORT_WRITE")
    io("suite.final_flush.close", sys.stdout.buffer.flush)


class RootBudget:
    def __init__(self, limits, start):
        self.limits = limits
        self.used = {k: 0 for k in ("io", "read_bytes", "win32", "clocks", "control", "payload",
                                   "directories", "pipe_hint")}
        need(set(self.used) <= limits.keys() and all(type(limits[k]) is int and limits[k] > 0
                                                    for k in self.used), "ROOT_LIMITS_REQUIRED")
        need(limits["io"] <= 10000 and limits["read_bytes"] <= 33554432
             and limits["payload"] <= 2097152, "ROOT_FROZEN_CEILINGS")
        self.deadline, self.read_deadline, self.hard_deadline = start + 90, start + 115, start + 120

    def take(self, name, amount=1):
        need(name in self.used and type(amount) is int and amount >= 0, "ROOT_CHARGE")
        self.used[name] += amount
        need(self.used[name] <= self.limits[name], "ROOT_BUDGET")

    def admit(self):
        self.take("clocks")
        need(time.monotonic() < self.deadline, "ROOT_WORK_CUTOFF")

    def io_admit(self, operation):
        self.take("clocks")
        bound = self.hard_deadline if operation.startswith("close") else self.read_deadline
        need(time.monotonic() < bound, "ROOT_IO_CUTOFF")


def independent_artifacts(h, protection, root_identity):
    """Reopen each original artifact; use the unchanged local Oracle as authority.

    External checks establish actual file bytes and the exported control-flow
    assertions. In-memory exception object identity remains the original
    independently pinned local Oracle's obligation.
    """
    base = Path(h.INNER_OUTPUT)
    _, raw = protection.api.file_bytes(base / "CONTROL_FLOW_WITNESS.json", 262144)
    witness = json.loads(raw)
    need(witness.get("infrastructure_failure") is None and
         [v["variant_id"] for v in witness["variants"]] == list(h.EXPECTED_VARIANTS), "ROOT_WITNESS_VARIANTS")
    _, raw = protection.api.file_bytes(base / "LOCAL_RESULTS.json", 32768)
    results = json.loads(raw)
    need(results.get("passed") is True and [v["variant_id"] for v in results["variants"]]
         == list(h.EXPECTED_VARIANTS), "ROOT_RESULTS")
    _, raw = protection.api.file_bytes(Path(h.HOST_OUTPUT) / "H_RECEIPT.json", 65536)
    host_receipt = json.loads(raw)
    need(host_receipt["state"]["execution"] == "LOCAL_EXPECTATIONS_OBSERVED"
         and host_receipt["state"]["CLEANUP_CONFIRMED"] is True
         and host_receipt["state"]["streams_complete"] is True
         and not host_receipt["cleanup_errors"]
         and len(host_receipt["stream_eof"]) == 2 and all(host_receipt["stream_eof"].values()), "ROOT_H_RECEIPT")
    _, raw = protection.api.file_bytes(base / "CLEANUP_STATUS.json", 16384)
    child_cleanup = json.loads(raw)
    need(child_cleanup["confirmed"] is True and child_cleanup["streams_complete"] is True
         and len(child_cleanup["stream_eof"]) == 2 and all(child_cleanup["stream_eof"].values()),
         "ROOT_L_RECEIPT")
    _, raw = protection.api.file_bytes(Path(h.HOST_OUTPUT) / "H_STDOUT.raw", 65536)
    final = json.loads(raw)
    need(final["schema"] == "r56-successor-final-counters/1" and final["role"] == "L"
         and final["protection_close_confirmed"] is True, "ROOT_L_FINAL_ACCOUNT")
    protection.adopt_exports(final["exported_directory_pins"], root_identity,
                             (str(base.parent), str(base)))
    files = []
    all_names = ["STATE_WITNESS.json", "TEST_MANIFEST.json", "SOURCE_LOCK.json", "EARLY_FAILURE.json",
                 "RESOURCE_LEDGER.json", "stdout.log", "stderr.log", "RESULTS.json"]
    caps = dict(zip(all_names, (4096, 2048, 4096, 12288, 4096, 1024, 1024, 8192)))
    for variant, result in zip(witness["variants"], results["variants"]):
        n = int(variant["variant_id"].split("/")[0][-2:])
        suffix = variant["variant_id"].split("/")[1]
        events = variant["events"]
        need([e["seq"] for e in events] == list(range(1, len(events) + 1)), "ROOT_EVENT_SEQUENCE")
        callbacks = [e for e in events if e["event"] == "SYNTHETIC_CALLBACK"]
        need(len(callbacks) == (28 if n == 14 else 2), "ROOT_CALLBACK_COUNT")
        status = "PASS" if n == 14 else "RUNNING" if n == 11 or (n == 3 and suffix == "PRE_STORE") else "ERROR"
        expected_statuses = ["PASS"] * 28 if n == 14 else ["PASS", status] + ["NOT_RUN"] * 26
        need(variant["result_statuses"] == expected_statuses, "ROOT_RESULT_STATUSES")
        known = n not in (11, 14)
        attempts = [e for e in events if e["event"] == "ERROR_RECORD_ATTEMPT"]
        need(len(attempts) == int(known) and result["ERROR_KNOWN"] == known, "ROOT_ERROR_ATTEMPTS")
        if known:
            observed = next(e for e in events if e["event"] == "CALL_EXCEPTION_OBSERVED")
            need(observed["seq"] < attempts[0]["seq"], "ROOT_ERROR_ORDER")
        for event in (e for e in events if e["event"] == "FORMATTER_ENTER" and e["phase"] == "PRIMARY"):
            stored = next(e for e in events if e["event"] == "ERROR_STORE_RETURNED")
            need(attempts[0]["seq"] < stored["seq"] < event["seq"] and
                 event["status"] == "ERROR" and event["status_returned"], "ROOT_FORMAT_ORDER")
        names = ([] if n in (10, 11, 12) else all_names[:4] if n == 8 else
                 [all_names[0]] + all_names[3:] if n == 9 else all_names[:3] + all_names[4:]
                 if n == 14 else all_names[3:] if n in (2, 3, 4, 5, 13) else all_names)
        need(variant["observation_complete"] is True and result["status"] == "PASS"
             and set(variant["output_charges"]) == set(names), "ROOT_VARIANT_ASSERTIONS")
        directory = base / variant["variant_id"].replace("/", "__")
        protection.ledger.charge("ROOT_variant_list", read=4096)
        need({p.name for p in directory.iterdir()} == set(names), "ROOT_VARIANT_FILES")
        for name in names:
            facts, body = protection.api.file_bytes(directory / name, caps[name])
            empty = (n == 6 and name == "RESULTS.json") or (n == 9 and name == "STATE_WITNESS.json")
            need(body == b"" if empty else len(body) == variant["output_charges"][name], "ROOT_ARTIFACT_LENGTH")
            if body:
                decoded = json.loads(body)
                if name == "RESULTS.json":
                    need([r["status"] for r in decoded["cases"]] == expected_statuses
                         and decoded["passed"] == (n == 14), "ROOT_RESULTS_BODY")
                if name == "EARLY_FAILURE.json":
                    need(variant["descriptors"] and decoded == variant["descriptors"][-1], "ROOT_DESCRIPTOR_BODY")
            files.append({"variant": variant["variant_id"], "name": name, "object": facts,
                          "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    need(len(files) == 76, "ROOT_76_ORIGINALS")
    need(sum(e["event"] == "INJECTED_FAILURE" for v in witness["variants"] for e in v["events"]) == 37,
         "ROOT_37_INJECTIONS")
    return files


def root_job_snapshot(native, job):
    class Pids(ctypes.Structure):
        _fields_ = [("assigned", ctypes.c_uint32), ("listed", ctypes.c_uint32),
                    ("ids", ctypes.c_size_t * 3)]
    account, pids, returned = native.ACCOUNT(), Pids(), ctypes.c_uint32()
    native.good("QueryInformationJobObject", job, 1, ctypes.byref(account),
                ctypes.sizeof(account), ctypes.byref(returned), cleanup=True)
    native.good("QueryInformationJobObject", job, 3, ctypes.byref(pids),
                ctypes.sizeof(pids), ctypes.byref(returned), cleanup=True)
    need(pids.listed <= 3 and account.active <= 3, "ROOT_JOB_CENSUS")
    return {"total": account.total, "active": account.active,
            "pids": [int(pids.ids[i]) for i in range(pids.listed)]}


def main(argv=None):
    runtime()
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--manifest", required=True)
    digest_mode = parser.add_mutually_exclusive_group(required=True)
    digest_mode.add_argument("--manifest-sha256")
    digest_mode.add_argument("--manifest-digest-stdin", action="store_true")
    args = parser.parse_args(argv)
    need(os.name == "nt" and sys.executable == PYTHON and sys.flags.isolated and
         sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode, "ROOT_ISOLATED_RUNTIME")
    need(Path(__file__) == Path(SELF) and Path(args.manifest).parent == Path(ROOT), "ROOT_RUNTIME_NAMESPACE")
    # The outer qualified loader must hold the immutable manifest and this exact
    # executing source before initialization. Its receipt is verified below.
    start = time.monotonic()
    counter = {"calls": 0, "read_bytes": 0}
    bootstrap_events = []
    manifest_bootstrap = None
    bootstrap_budget = None
    if args.manifest_digest_stdin:
        args.manifest_sha256, manifest_bootstrap = read_manifest_bootstrap(counter, bootstrap_events)

    def initial_read(path, maximum):
        # Charge open, fstat, read and close up front; read may be refused.
        need(type(maximum) is int and 0 <= maximum <= 2097152, "ROOT_INITIAL_READ_CAP")
        counter["calls"] += 4
        need(counter["calls"] <= 256, "ROOT_BOOTSTRAP_CEILING")
        if bootstrap_budget is not None:
            bootstrap_budget.take("io", 4)
        event = {"path": str(path), "calls": 4, "read": 0,
                 "state": "OPEN_OR_FSTAT_PENDING"}
        bootstrap_events.append(event)
        with open(path, "rb", buffering=0) as stream:
            size = os.fstat(stream.fileno()).st_size
            need(type(size) is int and 0 <= size <= maximum, "ROOT_INITIAL_OVERSIZE")
            requested = size + 1
            need(counter["read_bytes"] + requested <= 4194304, "ROOT_BOOTSTRAP_CEILING")
            if bootstrap_budget is not None:
                bootstrap_budget.take("read_bytes", requested)
            counter["read_bytes"] += requested
            event.update(read=requested, state="READ_ISSUED")
            raw = stream.read(requested)
            need(len(raw) == size, "ROOT_INITIAL_SIZE_CHANGED")
            event["state"] = "READ_RETURNED"
        return raw

    raw = initial_read(args.manifest, 2097152)
    need(hashlib.sha256(raw).hexdigest() == args.manifest_sha256, "ROOT_MANIFEST_SHA")
    manifest = json.loads(raw)
    need(manifest.get("schema") == "r56-qualified-root-manifest/1" and
         manifest.get("max_launches") == 1 and manifest.get("automatic_reruns") == 0, "ROOT_MANIFEST")
    sources = {r["path"]: r for r in manifest["sources"]}
    need(all(path in sources for path in (SELF, HOST, LEAF, SDK, PYTHON))
         and sources[SDK]["sha256"] == SDK_SHA and sources[SDK]["bytes"] == SDK_BYTES
         and sources[PYTHON]["sha256"] == PYTHON_SHA
         and all(sources.get(r["path"]) == r for r in manifest["host_sources"]), "ROOT_SOURCES")
    budget = RootBudget(manifest["root_limits"], start)
    budget.take("io", counter["calls"])
    budget.take("read_bytes", counter["read_bytes"])
    bootstrap_budget = budget
    native = types.SimpleNamespace(handles=set(), calls={})
    protection = Protection(initial_read, budget, counter, native, manifest["authority"])
    protection.ledger.pending_remote = 4
    # The SDK bootstrap read happened after RootBudget creation; import its
    # previously uncharged delta exactly once.
    budget.take("io", counter["calls"] - budget.used["io"])
    budget.take("read_bytes", counter["read_bytes"] - budget.used["read_bytes"])
    state, streams, issues = {}, {"ROOT_STDOUT.raw": bytearray(), "ROOT_STDERR.raw": bytearray()}, []
    if manifest_bootstrap is not None:
        state["manifest_bootstrap"] = manifest_bootstrap
    try:
        protection.ancestors(ROOT)
        handle, _ = protection.pin_directory(ROOT)
        protection.protected(handle, ROOT, True)
        state["namespace_verified"] = True
        for reference in sources.values():
            protection.pin_source(reference)
        manifest_pin = {"path": args.manifest, "bytes": len(raw), "sha256": args.manifest_sha256}
        protection.pin_source(manifest_pin)
        actual_root = protection.actor["process"]
        self_identity = {"pid": actual_root["pid"], "creation_ticks": actual_root["created"], "image": actual_root["image"]}
        entry_ref = manifest["independent_entry_receipt"]
        protection.pin_source(entry_ref)
        _, entry_raw = protection.api.file_bytes(Path(entry_ref["path"]), entry_ref["bytes"])
        entry = json.loads(entry_raw)
        need(entry["ROOT_identity"] == self_identity and entry["ROOT_source"] == sources[SELF]
             and entry["pre_initialization_source_continuity"] is True
             and entry["original_process_handle_retained"] is True, "ROOT_ENTRY_UNPROVEN")
        if manifest_bootstrap is not None:
            binding = entry["ROOT_manifest_bootstrap"]
            expected_path = str(Path(ROOT) / "manifest-bootstrap.sha256")
            expected_identity = binding["identity"]
            need(binding.get("path") == expected_path and binding.get("format") == "SHA256_LOWERHEX_64"
                 and binding.get("preinit_inherited_readonly_identity_verified") is True
                 and type(expected_identity) is str and len(expected_identity) == 48
                 and all(c in "0123456789abcdef" for c in expected_identity)
                 and manifest_bootstrap["volume"] == int(expected_identity[:16], 16)
                 and manifest_bootstrap["file_id"] == int.from_bytes(bytes.fromhex(expected_identity)[8:], "little"),
                 "ROOT_MANIFEST_BOOTSTRAP_ENTRY_BINDING")
            guard = protection.pin_manifest_bootstrap(expected_path, expected_identity, args.manifest_sha256)
            manifest_bootstrap["guard_identity"] = guard["identity"]
            manifest_bootstrap["no_write_sharing_guard_held"] = True
        proofs_ref = manifest["runtime_and_resource_proof"]
        protection.pin_source(proofs_ref)
        _, proof_raw = protection.api.file_bytes(Path(proofs_ref["path"]), proofs_ref["bytes"])
        proof = json.loads(proof_raw)
        need(proof["sources"] == manifest["sources"] and proof["root_limits"] == manifest["root_limits"]
             and all(proof.get(k) is True for k in ("joint_R1_R8_complete", "pre_H_origin_approved",
                 "pre_H_clock_approved", "H_bootstrap_bound_proved", "rss_guard_verified",
                 "ROOT_tail_observation_approved", "clock_mapping_approved")), "ROOT_PROOFS_PENDING")
        # A polling peak sample supplies observations. It supplies no continuous
        # RSS bound. Require a separately qualified live enforcement provider.
        need(proof["rss_guard"]["kind"] == "INDEPENDENT_ENFORCEMENT"
             and proof["rss_guard"]["ROOT_identity"] == self_identity, "CONTINUOUS_RSS_GUARD_REQUIRED")
        for reference in proof["runtime_files"]:
            protection.pin_source(reference)
        # Exact runtime closure is bound by the independent entry receipt,
        # including modules loaded before this Python body and shutdown.
        need(entry["runtime_and_resource_proof"] == proofs_ref, "ROOT_ENTRY_PROOF_BINDING")
        # Execute the H module only after the fixed-SHA SDK has established
        # actual authority, protected manifest/source pins and the independent
        # entry. A supplied source digest alone never reaches exec().
        _, hraw = protection.api.file_bytes(Path(HOST), sources[HOST]["bytes"])
        need(hashlib.sha256(hraw).hexdigest() == sources[HOST]["sha256"], "ROOT_H_SOURCE")
        h = loaded(hraw, HOST, "_r56_trusted_h_root")
        h.runtime()
        h.IO_STATE.update(calls=0, read_bytes=0, budget=budget)
        manifest["_capacity"] = {"successor_native_cleanup_reserve": manifest["root_native_cleanup_reserve"]}
        native = h.Native(budget, manifest)
        protection.ledger.native = native
        master_ref = manifest["master"]
        protection.pin_source(master_ref)
        _, master_raw = protection.api.file_bytes(Path(master_ref["path"]), master_ref["bytes"])
        master = json.loads(master_raw)
        need(master["ROOT_provider"] == sources[SELF] and master["sources"] == manifest["host_sources"],
             "ROOT_MASTER_BINDING")
        master_body = {k: v for k, v in master.items() if k != "approval_record"}
        need(master.get("approved") is True and master.get("execution_authorized") is True, "ROOT_MASTER_APPROVAL")
        need(proof["master_body_sha256"] == hashlib.sha256(canonical(master_body)).hexdigest()
             and proof["host_resource_rows"] == master["resources"]
             and proof["authority"] == manifest["authority"]
             and master.get("selector") == h.SELECTOR and master.get("max_launches") == 1
             and master.get("automatic_reruns") == 0, "ROOT_MASTER_PROOF_SCOPE")
        approval_ref = master["approval_record"]
        protection.pin_source(approval_ref)
        _, approval_raw = protection.api.file_bytes(Path(approval_ref["path"]), approval_ref["bytes"])
        approval = json.loads(approval_raw)
        need(approval.get("approved") is True and approval.get("master_body_sha256") ==
             hashlib.sha256(canonical(master_body)).hexdigest() and approval.get("max_launches") == 1
             and approval.get("action") == "RUN_ONE_R55_MAIN_SUITE_VIA_TRUSTED_H",
             "ROOT_ACTUAL_APPROVAL")
        # Check the named Job, digest, pipe and H-return slots before consuming.
        # Subsequent creators still perform their own checks; this is not a reservation.
        with protection.ledger._lock:
            protection.ledger.admit_native(9)
        protection.publish(Path(ROOT) / "consumed.json", canonical({"manifest_sha256": args.manifest_sha256,
                            "ROOT_identity": self_identity, "state": "CONSUMED_BEFORE_CREATE"}))
        create_root_job(native, protection, state)
        limits = native.EXT()
        limits.basic.flags, limits.basic.active = 0x2000 | 0x8 | 0x100 | 0x200, 3
        limits.process_memory = budget.limits["process_commit_bytes"]
        limits.job_memory = budget.limits["tree_commit_bytes"]
        native.good("SetInformationJobObject", state["job"], 9, ctypes.byref(limits), ctypes.sizeof(limits))
        digest_path = Path(ROOT) / "bootstrap.sha256"
        digest_writer = protection.api.open(digest_path, 0xc0020080, create=True, sddl=PROTECTED_SD)
        protection.pins.append(digest_writer)
        digest_identity = protection.protected(digest_writer, digest_path)
        duplicate = ctypes.c_void_p()
        with protection.ledger._lock:
            protection.ledger.admit_native(1)
            protection.ledger.charge("DuplicateHandle_readonly_digest")
            current = protection.api.GetCurrentProcess()
            protection.api.win(protection.api.DuplicateHandle(current, digest_writer.value, current,
                ctypes.byref(duplicate), 0x120089, True, 0), "readonly bootstrap duplicate")
            digest_reader = protection.sdk.OwnedHandle(protection.api, duplicate.value, "digest_readonly")
            protection.pins.append(digest_reader)
        stdout_r, stdout_w = create_root_pipe(native, protection, state, "stdout", 32768)
        stderr_r, stderr_w = create_root_pipe(native, protection, state, "stderr", 32768)
        state.update(stdout_r=stdout_r, stderr_r=stderr_r)
        inherited = (ctypes.c_void_p * 3)(digest_reader.value, stdout_w, stderr_w)
        jobs, amount = (ctypes.c_void_p * 1)(state["job"]), ctypes.c_size_t()
        ok, error = native.call("InitializeProcThreadAttributeList", None, 2, 0, ctypes.byref(amount))
        need(not ok and error == 122 and 0 < amount.value <= 65536, "ROOT_ATTRIBUTE_SIZE")
        attributes = ctypes.create_string_buffer(amount.value)
        initialized = False
        try:
            native.good("InitializeProcThreadAttributeList", attributes, 2, 0, ctypes.byref(amount)); initialized = True
            native.good("UpdateProcThreadAttribute", attributes, 0, 0x20002, inherited, ctypes.sizeof(inherited), None, None)
            native.good("UpdateProcThreadAttribute", attributes, 0, 0x2000D, jobs, ctypes.sizeof(jobs), None, None)
            startup, process = native.SIX(), native.PI()
            startup.base.cb, startup.base.flags = ctypes.sizeof(startup), 0x100
            startup.base.stdin, startup.base.stdout, startup.base.stderr = digest_reader.value, stdout_w, stderr_w
            startup.attributes = ctypes.cast(attributes, ctypes.c_void_p)
            ticket_path = Path(ROOT) / "root-ticket.json"
            argv = [h.PYTHON, "-I", "-S", "-B", "-X", "utf8", HOST,
                    "--master-policy", master_ref["path"], "--root-ticket", str(ticket_path), "--root-digest-stdin"]
            command = ctypes.create_unicode_buffer(subprocess.list2cmdline(argv))
            environment = ctypes.create_unicode_buffer("SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0\0")
            create_guarded_child(native, protection, state, process,
                (h.PYTHON, command, None, None, True, 0x4 | 0x80000 | 0x400 | 0x8,
                 environment, h.PROJECT, ctypes.byref(startup), ctypes.byref(process)), "H")
            native.in_job(state["process"], state["job"])
            child = native.identity(state["process"])
        finally:
            if initialized:
                native.call("DeleteProcThreadAttributeList", attributes, cleanup=True)
        ticket = {k: proof[k] for k in ("pre_H_origin_approved", "pre_H_clock_approved", "H_bootstrap_bound_proved",
                  "rss_guard_verified", "ROOT_tail_observation_approved", "clock_mapping_approved")}
        ticket.update(approved=master["approved"], scope="R56_TRUSTED_H_ONLY", H_containment_verified=True,
            master_body_sha256=hashlib.sha256(canonical(master_body)).hexdigest(), host_sha256=sources[HOST]["sha256"],
            ROOT_provider=sources[SELF], ROOT_pid=os.getpid(), ROOT_identity=self_identity,
            H_identity=child, run_nonce=os.urandom(32).hex(),
            outer_start_monotonic=start, outer_deadline_monotonic=start + 120,
            approved_memory_policy=master["resources"][4]["approved_limit"], authority=manifest["authority"],
            bootstrap_file_identity=digest_identity["identity"], windows_directory=r"C:\Windows")
        ticket_raw = canonical(ticket)
        protection.publish(ticket_path, ticket_raw)
        digest = hashlib.sha256(ticket_raw).hexdigest().encode("ascii")
        protection.api.write(digest_writer, digest)
        protection.api.flush(digest_writer)
        need(protection.api.identity(digest_writer, digest_path)["bytes"] == 64, "ROOT_DIGEST_LENGTH")
        seek = ctypes.WinDLL("kernel32.dll", use_last_error=True).SetFilePointerEx
        seek.argtypes, seek.restype = [ctypes.c_void_p, ctypes.c_int64, ctypes.c_void_p, ctypes.c_uint32], ctypes.c_int32
        protection.ledger.charge("SetFilePointerEx_shared_digest_zero")
        protection.api.win(seek(digest_writer.value, 0, None, 0), "shared digest seek")
        digest_writer.close()
        need(digest_writer.closed, "LAST_DIGEST_WRITER_CLOSE_UNKNOWN")
        digest_reader.close()
        native.close(stdout_w); native.close(stderr_w)
        # After this marker, an interrupted call may already have resumed H.
        state["resume_invocation_started"] = True
        resumed, _ = native.call("ResumeThread", state["thread"])
        state["resume_returned"] = True
        state["resume_previous_count"] = int(resumed)
        need(resumed == 1, "ROOT_RESUME_COUNT")
        state["resumed"] = True
        native.close(state["thread"])
        for _ in range(budget.limits["polls"]):
            budget.admit()
            native.drain(stdout_r, streams["ROOT_STDOUT.raw"])
            native.drain(stderr_r, streams["ROOT_STDERR.raw"])
            waited, _ = native.call("WaitForSingleObject", state["process"], 25)
            need(waited in (0, 258), "ROOT_WAIT")
            if waited == 0:
                h.observe_exit(native, state)
                break
        need(state.get("EXIT_CONFIRMED") is True and state["launcher_exit"] == 0, "ROOT_H_EXIT")
        state["root_job"] = root_job_snapshot(native, state["job"])
        need(state["root_job"]["total"] == 3 and state["root_job"]["active"] == 0, "ROOT_HLW_TERMINAL")
        final_tail(native, state, streams, (("ROOT_STDOUT.raw", "stdout_r"), ("ROOT_STDERR.raw", "stderr_r")))
        final = json.loads(bytes(streams["ROOT_STDOUT.raw"]))
        need(final["schema"] == "r56-successor-final-counters/1" and final["role"] == "H"
             and final["protection_close_confirmed"] is True, "ROOT_H_FINAL_ACCOUNT")
        state["H_final_account"] = final
        protection.adopt_exports(final["exported_directory_pins"], self_identity,
                                 (str(Path(h.HOST_OUTPUT).parent), h.HOST_OUTPUT))
        state["independent_artifacts"] = independent_artifacts(h, protection, self_identity)
    except BaseException as error:
        issues.append({"type": type(error).__name__, "state": "INCOMPLETE", "stage": "ROOT"})
    finally:
        # ROOT's R contains H,L,W; use the full three-member accounting shape.
        if state.get("process") and not state.get("EXIT_CONFIRMED"):
            try:
                native.good("TerminateJobObject", state["job"], 1, cleanup=True)
                remaining = max(0, int((budget.hard_deadline - time.monotonic()) * 1000))
                waited, _ = native.call("WaitForSingleObject", state["process"], min(5000, remaining), cleanup=True)
                need(waited == 0, "ROOT_H_TERMINATION_UNKNOWN")
                h.observe_exit(native, state, cleanup=True)
            except BaseException as error:
                issues.append({"type": type(error).__name__, "stage": "ROOT_TERMINATION", "state": "UNKNOWN"})
        try:
            final_tail(native, state, streams, (("ROOT_STDOUT.raw", "stdout_r"), ("ROOT_STDERR.raw", "stderr_r")))
        except BaseException as error:
            issues.append({"type": type(error).__name__, "stage": "ROOT_TAIL", "state": "UNKNOWN"})
        if state.get("job"):
            try:
                state["root_job"] = root_job_snapshot(native, state["job"])
                if state["root_job"]["active"]:
                    native.good("TerminateJobObject", state["job"], 1, cleanup=True)
                    state["root_job"] = root_job_snapshot(native, state["job"])
                need(state["root_job"]["active"] == 0, "ROOT_TREE_TERMINATION_UNKNOWN")
            except BaseException as error:
                issues.append({"type": type(error).__name__, "stage": "ROOT_JOB", "state": "UNKNOWN"})
        for handle in tuple(native.handles):
            try:
                native.close(handle)
            except BaseException as error:
                issues.append({"type": type(error).__name__, "stage": "ROOT_CLOSE", "state": "UNKNOWN"})
    create_unconfirmed = (state.get("H_create_state") in
                          ("DISPATCHING", "RETURNED_FALSE", "RETURNED_SUCCESS") or
                          getattr(native, "ownership_unknown", False))
    if create_unconfirmed:
        issues.append({"type": "ROOT_H_CREATION_OWNERSHIP_UNCONFIRMED",
                       "stage": "ROOT_H_CREATION", "state": "UNKNOWN"})
    if not state.get("resume_invocation_started") and not create_unconfirmed:
        protection.ledger.pending_remote = 0
    elif not state.get("resumed") and protection.ledger.pending_remote:
        issues.append({"type": "ROOT_RESUME_OR_REMOTE_PIN_UNCONFIRMED",
                       "stage": "ROOT_REMOTE_DIRECTORY_PINS", "state": "UNKNOWN"})
    protection.ledger.cleanup = True
    if not state.get("namespace_verified"):
        protection.close()
        return 1
    for name, stream in streams.items():
        protection.publish(Path(ROOT) / name, bytes(stream))
    protection.publish(Path(ROOT) / "ROOT_RECEIPT.json", canonical({"state": state, "issues": issues,
        "root_identity": protection.actor, "budget_before_finalization": budget.used,
        "bootstrap_events": bootstrap_events, "native_calls": native.calls,
        "native_pending_api": dict(getattr(native, "pending_api", {})),
        "native_ownership_unknown": bool(getattr(native, "ownership_unknown", False)),
        "native_creation_slot": creation_slot_receipt(native),
        "sdk_requests": protection.ledger.events, "own_close_status": "EXTERNAL_ENTRY_RECEIPT_REQUIRED",
        "unregistered_remote_directory_slots": protection.ledger.pending_remote,
        "G2_completed": False, "original28_and54": "NOT_RUN"}))
    protection.close()
    def final_io(operation, action, *args):
        budget.io_admit(operation)
        counter["calls"] += 1
        budget.take("io")
        return action(*args)
    final_account("ROOT", budget, protection, final_io)
    return 0 if not issues and not native.handles and state.get("streams_complete") else 1


if __name__ == "__main__":
    raise SystemExit(main())
