"""Independent Windows supervisor for the source-bound ordinary Native run.

Standard SDK wiring. No import-time effects. A complete protected manifest and
actual resource/source proofs are required before an attempt is consumed.
"""
BASE = r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS"
SELF = r"D:\G2-CC02-FormalHostCode-V1\run_g2_native_platform_qualification_single_sink_v1.py"
PROGRAM = r"D:\G2-CC02-FormalHostCode-V1\g2_native_job_supervised_v1.py"
PYTHON = r"D:\G2-CC02-FormalHostCode-V1\G2_PY312_FROZEN_V1\python.exe"
CACHE = r"D:\G2-CC02-FormalHostCode-V1\R62_FROZEN_EMPTY_CACHE_V1"
SDK = r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py"
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
PROJECT = r"D:\毕业设计\auth-lifecycle"
SCENARIO = "R58-NQ-ONE-BARRIER-ANCESTOR-TERMINATE"
FILES = ("SOURCE_AND_PLATFORM_LOCK.json", "NATIVE_CALL_WITNESS.jsonl",
         "PROCESS_AND_JOB_IDENTITIES.json", "OWNERSHIP_LEDGER.json", "EXIT_AND_CLEANUP.json",
         "PROBE_RECEIPT.json", "stdout.raw", "stderr.raw")


def runtime():
    global argparse, copy, ctypes, hashlib, json, os, Path, subprocess, sys, threading, time, types, traceback
    import argparse, copy, ctypes, json, os, subprocess, sys, threading, time, types, traceback
    from pathlib import Path
    import _sha2
    hashlib = _sha2


def need(value, code):
    if not value:
        raise RuntimeError(code)


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode() + b"\n"


def reference(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load_sdk():
    with Path(SDK).open("rb", buffering=0) as stream:
        raw = stream.read(187149)
    need(len(raw) == 187148 and hashlib.sha256(raw).hexdigest() == SDK_SHA, "QUALIFIED_SDK_SOURCE")
    module = types.ModuleType("_g2_native_supervisor_sdk")
    module.__file__ = SDK
    sys.modules[module.__name__] = module
    exec(compile(raw, SDK, "exec"), module.__dict__)
    return module


class Inputs:
    def __init__(self, module, api):
        self.module, self.api, self.pins = module, api, []

    def pin(self, ref):
        need(type(ref) is dict and {"path", "bytes", "sha256"} <= ref.keys(), "SOURCE_REFERENCE")
        path = Path(ref["path"])
        need(path.is_absolute() and type(ref["bytes"]) is int and 0 <= ref["bytes"] <= 33554432,
             "SOURCE_REFERENCE_BOUND")
        handle, actual = self.module.hash_and_pin(self.api, path, ref["sha256"], require_unique_link=False)
        self.pins.append(handle)
        need(actual["bytes"] == ref["bytes"], "SOURCE_LENGTH")
        return actual

    def document(self, ref):
        observed = self.pin(ref)
        path = Path(ref["path"])
        descriptor = self.api.descriptor(self.pins[-1])
        need(descriptor["owner"] in ("S-1-5-18", "S-1-5-32-544") and descriptor["protected"],
             "PROTECTED_CONTROL_AUTHORITY")
        facts, raw = self.api.file_bytes(path, ref["bytes"], expected_id=observed["identity"])
        need(hashlib.sha256(raw).hexdigest() == ref["sha256"], "DOCUMENT_DIGEST")
        return json.loads(raw)

    def close(self):
        for handle in reversed(self.pins):
            if not handle.closed:
                handle.close(tail=True)


def publish(api, path, raw, sd):
    need(type(raw) is bytes and len(raw) <= 2097152, "PUBLICATION_BOUND")
    with api.open(path, 0xc0020080, create=True, sddl=sd, share=1) as handle:
        initial = api.identity(handle, path)
        need(initial["bytes"] == 0, "NEW_CONTROL_EMPTY")
        for start in range(0, len(raw), 8192):
            api.write(handle, raw[start:start + 8192], tail=api.budget.cleanup)
        api.flush(handle)
    facts, returned = api.file_bytes(path, len(raw), expected_id=initial["identity"])
    need(returned == raw, "SAME_CONTROL_READBACK")
    return dict(reference(path, raw), identity=facts["identity"])


def validate_bundle(bundle, proof, authorization):
    need(bundle.get("schema") == "g2-supervised-native-attempt/1" and bundle.get("runs") == 1
         and bundle.get("automatic_reruns") == 0, "ONE_ATTEMPT_BUNDLE")
    need(authorization.get("approved") is True and authorization.get("action") == SCENARIO
         and authorization.get("runs") == 1 and authorization.get("automatic_reruns") == 0,
         "REAL_AUTHORIZATION_REQUIRED")
    need(proof.get("source_sha256") == bundle["program"]["sha256"]
         and proof.get("supervisor_sha256") == bundle["supervisor"]["sha256"]
         and proof.get("policy_template_sha256") == bundle["policy_template"]["sha256"]
         and authorization.get("approved_scope_sha256") == proof.get("approved_scope_sha256"),
         "SOURCE_AND_AUTHORITY_BINDING")
    for name in ("G4_bootstrap_to_shutdown", "ordinary_role_and_peer_access", "full_B_H_capacity",
                 "R1_R8_all_reachable_paths", "precise_R5_contract", "outer_terminal_and_tail",
                 "source_namespace_authority", "remaining_one_attempt", "all_external_costs_charged", "external_guardian_scope_approved"):
        need(proof.get(name) is True, "PREDISPATCH_PROOF_" + name)
    need(proof["external_limits"] == bundle["external_limits"]
         and proof["reserved_from_P"] == bundle["reserved_from_P"], "EXTERNAL_COST_BINDING")
    streams = proof.get("outer_streams", {})
    need(streams.get("layout") == "DIRECT_APPEND_SINGLE_RAW_OBJECT_V1"
         and streams.get("complete_normal_failure_implicit_output_demand_proved") is True
         and streams.get("single_object_authority_and_writer_lifetime_proved") is True
         and streams.get("accepted_bytes_are_R6_unit") is True, "RAW_STREAM_FULL_DEMAND_PROOF")
    need(streams.get("stdout_cap") == bundle["outer_stdout_cap"]
         and streams.get("stderr_cap") == bundle["outer_stderr_cap"], "RAW_STREAM_BOUND_BINDING")
    budget = bundle["external_limits"]
    reserve = bundle["reserved_from_P"]
    need(budget["R2"]["work_calls"] + budget["R2"]["tail_calls"] <= reserve["io"]
         and budget["R2"]["work_calls"] + budget["R2"]["tail_calls"] <= reserve["native"]
         and budget["R2"]["work_read_bytes"] + budget["R2"]["tail_read_bytes"] <= reserve["read_bytes"]
         and budget["R6"]["write_bytes"] <= reserve["payload"]
         and budget["R3"]["handles"] <= proof["external_R3"]["handles"], "EXTERNAL_RESERVATION")
    need(bundle["working_set_min_bytes"] > 0 and bundle["working_set_max_bytes"] >= bundle["working_set_min_bytes"],
         "JOB_WORKING_SET_DOMAIN")
    need(type(bundle["working_set_min_bytes"]) is int and type(bundle["working_set_max_bytes"]) is int
         and bundle["working_set_max_bytes"] < 1 << 64, "WORKING_SET_NATIVE_WIDTH")
    need(proof["external_R3"]["jobs"] == 1 and proof["joint_R3"]["jobs"] == 4
         and proof["external_R3"]["processes"] == 1 and proof["joint_R3"]["processes"] == 5,
         "EXPLICIT_JOINT_OBJECT_SCOPE")


class QuotaPrivilege:
    def __init__(self, module, api):
        self.module, self.api, self.token, self.previous = module, api, None, None
        advapi = ctypes.WinDLL(r"C:\Windows\System32\advapi32.dll", use_last_error=True)
        self.adjust = advapi.AdjustTokenPrivileges
        self.adjust.argtypes = [ctypes.c_void_p, ctypes.c_int32, ctypes.c_void_p, ctypes.c_uint32,
                               ctypes.c_void_p, ctypes.c_void_p]
        self.adjust.restype = ctypes.c_int32

    def enable(self):
        value, luid = ctypes.c_void_p(), ctypes.c_uint64()
        self.api.budget.charge("OpenProcessToken_own_quota")
        self.api.win(self.api.OpenProcessToken(ctypes.c_void_p(-1), 0x28, ctypes.byref(value)), "quota token")
        self.token = self.module.OwnedHandle(self.api, value.value, "own_quota_privilege")
        self.api.budget.charge("LookupPrivilegeValueW_own_quota", read=8)
        self.api.win(self.api.LookupPrivilegeValueW(None, "SeIncreaseBasePriorityPrivilege", ctypes.byref(luid)), "quota LUID")
        raw, count = ctypes.create_string_buffer(4096), ctypes.c_uint32()
        self.api.budget.charge("GetTokenInformation_own_privileges", read=4096)
        self.api.win(self.api.GetTokenInformation(self.token.value, 3, raw, 4096, ctypes.byref(count)), "privileges")
        n = int.from_bytes(raw.raw[:4], "little")
        need(n <= 128 and count.value >= 4 + 12*n, "PRIVILEGE_ABI")
        attrs = next((int.from_bytes(raw.raw[12+i*12:16+i*12], "little") for i in range(n)
                      if int.from_bytes(raw.raw[4+i*12:12+i*12], "little") == luid.value), None)
        need(attrs is not None, "QUOTA_PRIVILEGE_MISSING")
        state = ctypes.create_string_buffer(16)
        state[0:4] = (1).to_bytes(4, "little")
        state[4:12] = luid.value.to_bytes(8, "little")
        state[12:16] = (attrs | 2).to_bytes(4, "little")
        self.previous = (luid.value, attrs)
        self.api.budget.charge("AdjustTokenPrivileges_own_enable")
        ctypes.set_last_error(0)
        need(self.adjust(self.token.value, False, state, 0, None, None) and ctypes.get_last_error() == 0,
             "QUOTA_PRIVILEGE_ENABLE")

    def close(self):
        if self.previous is not None:
            luid, attrs = self.previous
            state = ctypes.create_string_buffer(16)
            state[0:4], state[4:12], state[12:16] = (1).to_bytes(4, "little"), luid.to_bytes(8, "little"), attrs.to_bytes(4, "little")
            self.api.budget.charge("AdjustTokenPrivileges_own_restore", tail=True)
            ctypes.set_last_error(0)
            need(self.adjust(self.token.value, False, state, 0, None, None) and ctypes.get_last_error() == 0,
                 "QUOTA_PRIVILEGE_RESTORE")
        if self.token is not None and not self.token.closed:
            self.token.close(tail=True)


def create_guardian(module, api, bundle, template):
    """One explicitly priced outer guardian, separate from synthetic R/O/I."""
    need(bundle["external_guardian_jobs"] == 1 and bundle["joint_jobs_including_guardian"] == 4,
         "EXPLICIT_EXTERNAL_GUARDIAN_SCOPE")
    memory = template["resources"][4]["approved_limit"]
    commits = [v["commit_bytes"] for v in memory["per_role"].values()]
    need(bundle["guard_process_commit_bytes"] <= min(commits) and
         bundle["guard_job_commit_bytes"] <= memory["tree_commit_bytes"] and
         bundle["working_set_max_bytes"] <= min(v["working_set_bytes"] for v in memory["per_role"].values()),
         "GUARD_WITHIN_APPROVED_MEMORY")
    kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
    create, query, change = kernel.CreateJobObjectW, kernel.QueryInformationJobObject, kernel.SetInformationJobObject
    create.argtypes, create.restype = [ctypes.c_void_p,ctypes.c_wchar_p],ctypes.c_void_p
    query.argtypes, query.restype = [ctypes.c_void_p,ctypes.c_int32,ctypes.c_void_p,ctypes.c_uint32,ctypes.c_void_p],ctypes.c_int32
    change.argtypes, change.restype = [ctypes.c_void_p,ctypes.c_int32,ctypes.c_void_p,ctypes.c_uint32],ctypes.c_int32
    api.budget.charge("CreateJobObjectW_external_guardian")
    job = module.OwnedHandle(api, create(None,None), "external_G_before_P")
    before, after, size = ctypes.create_string_buffer(144),ctypes.create_string_buffer(144),ctypes.c_uint32()
    before[16:20],before[40:44] = (0x2309).to_bytes(4,"little"),(4).to_bytes(4,"little")
    before[24:32] = bundle["working_set_min_bytes"].to_bytes(8,"little")
    before[32:40] = bundle["working_set_max_bytes"].to_bytes(8,"little")
    before[112:120] = bundle["guard_process_commit_bytes"].to_bytes(8,"little")
    before[120:128] = bundle["guard_job_commit_bytes"].to_bytes(8,"little")
    privilege = QuotaPrivilege(module,api)
    try:
        privilege.enable()
        api.budget.charge("SetInformationJobObject_external_G")
        api.win(change(job.value,9,before,144),"G exact limits")
        api.budget.charge("QueryInformationJobObject_external_G",read=144)
        api.win(query(job.value,9,after,144,ctypes.byref(size)),"G actual limits")
        expected_fields = {"flags":0x2309,"active":4,
            "minimum":bundle["working_set_min_bytes"],"maximum":bundle["working_set_max_bytes"],
            "process_memory":bundle["guard_process_commit_bytes"],"job_memory":bundle["guard_job_commit_bytes"]}
        actual_fields = {"flags":int.from_bytes(after.raw[16:20],"little"),
            "active":int.from_bytes(after.raw[40:44],"little"),
            "minimum":int.from_bytes(after.raw[24:32],"little"),
            "maximum":int.from_bytes(after.raw[32:40],"little"),
            "process_memory":int.from_bytes(after.raw[112:120],"little"),
            "job_memory":int.from_bytes(after.raw[120:128],"little")}
        need(size.value == 144 and actual_fields == expected_fields,
             ("G_EXACT_ENABLED_LIMIT_READBACK",expected_fields,actual_fields,size.value,after.raw.hex()))
    except BaseException:
        job.close(tail=True)
        raise
    finally:
        privilege.close()
    return job, {"flags":0x2309,"active_process_limit":4,
        "process_commit_bytes":bundle["guard_process_commit_bytes"],
        "job_commit_bytes":bundle["guard_job_commit_bytes"],
        "working_set_min_bytes":bundle["working_set_min_bytes"],
        "working_set_max_bytes":bundle["working_set_max_bytes"],
        "native_limit_bytes_hex":after.raw.hex(),"submitted_limit_bytes_hex":before.raw.hex(),
        "verified_enabled_fields":actual_fields,"temporary_privilege_restoration_returned":True}


def guardian_snapshot(api, job):
    kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True)
    query = kernel.QueryInformationJobObject
    query.argtypes,query.restype=[ctypes.c_void_p,ctypes.c_int32,ctypes.c_void_p,ctypes.c_uint32,ctypes.c_void_p],ctypes.c_int32
    account,size=ctypes.create_string_buffer(48),ctypes.c_uint32()
    api.budget.charge("QueryInformationJobObject_G_terminal",read=48,tail=True)
    api.win(query(job.value,1,account,48,ctypes.byref(size)),"G terminal")
    need(size.value == 48,"G_ACCOUNT_WIDTH")
    return {"total":int.from_bytes(account.raw[36:40],"little"),
            "active":int.from_bytes(account.raw[40:44],"little"),
            "terminated":int.from_bytes(account.raw[44:48],"little")}


def create_ordinary(module, api, program, arguments, inherited, stdin, stdout, stderr, guardian):
    token = api.caller_lua_primary()
    amount = ctypes.c_size_t()
    api.budget.charge("attribute_size", read=8)
    ok = api.InitializeProcThreadAttributeList(None, 2, 0, ctypes.byref(amount))
    need(not ok and ctypes.get_last_error() == 122 and 0 < amount.value <= 65536, "ATTRIBUTE_SIZE")
    storage = ctypes.create_string_buffer(amount.value)
    initialized, process, thread, created = False, None, None, False
    pi = module.ProcessInfo()
    try:
        api.budget.charge("initialize_attributes")
        api.win(api.InitializeProcThreadAttributeList(storage, 2, 0, ctypes.byref(amount)), "attributes")
        initialized = True
        values = (ctypes.c_void_p * len(inherited))(*(h.value for h in inherited))
        api.budget.charge("exact_inherited_handle_list")
        api.win(api.UpdateProcThreadAttribute(storage, 0, 0x20002, values, ctypes.sizeof(values), None, None), "inherit")
        jobs = (ctypes.c_void_p*1)(guardian.value)
        api.budget.charge("P_guardian_membership_at_birth")
        api.win(api.UpdateProcThreadAttribute(storage,0,0x2000D,jobs,ctypes.sizeof(jobs),None,None),"G at P birth")
        startup = module.StartupInfoEx()
        startup.base.size, startup.base.flags = ctypes.sizeof(startup), 0x100
        startup.base.stdin, startup.base.stdout, startup.base.stderr = stdin.value, stdout.value, stderr.value
        startup.attributes = ctypes.cast(storage, ctypes.c_void_p)
        command = ctypes.create_unicode_buffer(subprocess.list2cmdline([PYTHON] + list(arguments)))
        environment = ctypes.create_unicode_buffer("SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0\0")
        api.budget.charge("CreateProcessAsUserW_suspended_ordinary"); api.budget.start()
        created = bool(api.CreateProcessAsUserW(token.value, PYTHON, command, None, None, True, 0x8040c,
            environment, PROJECT, ctypes.byref(startup), ctypes.byref(pi)))
        error = ctypes.get_last_error()
        if not created:
            if pi.process or pi.thread:
                api.budget.retained.append({"partial_creation_process": pi.process,
                    "partial_creation_thread": pi.thread, "pid": pi.pid,
                    "return": False, "error": error, "ownership": "UNKNOWN"})
            raise ctypes.WinError(error, "ordinary creation")
        process = module.OwnedHandle(api, pi.process, "ordinary_P_original")
        thread = module.OwnedHandle(api, pi.thread, "ordinary_P_thread")
        return process, thread, int(pi.pid), api.creator_restriction_evidence
    except BaseException:
        if created and pi.process and process is None:
            process = module.OwnedHandle(api, pi.process, "partial_P_original")
        if created and pi.thread and thread is None:
            thread = module.OwnedHandle(api, pi.thread, "partial_P_thread")
        if process is not None:
            api.budget.charge("stop_owned_pre_resume_P", tail=True)
            api.win(api.TerminateProcess(process.value, 125), "partial P stop")
            need(api.wait(process, 5000, tail=True), "PARTIAL_P_TERMINAL_UNKNOWN")
            if thread is not None: thread.close(tail=True)
            process.close(tail=True)
        raise
    finally:
        token.close(tail=True)
        if initialized:
            api.budget.charge("delete_creation_attributes", tail=process is None)
            api.DeleteProcThreadAttributeList(storage)



class RawFileSink:
    """One original append object; finalize only after every writer is terminal.

    Management handles belong to trusted elevated S. Ordinary pathname access
    is read-only. The cap applies to accepted append bytes while the guard is
    held, under the independently required writer/authority/lifetime proof.
    """
    def __init__(self, module, api, path, maximum, sddl):
        self.module, self.api, self.path, self.maximum = module, api, Path(path), maximum
        self.guard = self.writer = None
        self.locked = False
        self.final = None
        self.overlapped = ctypes.create_string_buffer(32)
        self.overlapped[16:20] = (maximum & 0xffffffff).to_bytes(4, 'little')
        self.overlapped[20:24] = (maximum >> 32).to_bytes(4, 'little')
        need(type(maximum) is int and 0 <= maximum <= 2097152, 'RAW_SINK_BOUND')
        kernel = ctypes.WinDLL(r'C:\Windows\System32\kernel32.dll', use_last_error=True)
        self.lock = kernel.LockFileEx
        self.unlock = kernel.UnlockFileEx
        self.information = kernel.GetHandleInformation
        signature = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32,
                     ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
        self.lock.argtypes, self.lock.restype = signature, ctypes.c_int32
        self.unlock.argtypes, self.unlock.restype = [ctypes.c_void_p, ctypes.c_uint32,
            ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p], ctypes.c_int32
        self.information.argtypes, self.information.restype = [ctypes.c_void_p,ctypes.c_void_p],ctypes.c_int32
        try:
            self.guard = api.open(self.path, 0xc0020080, create=True, sddl=sddl, share=3)
            self.initial = api.identity(self.guard, self.path)
            need(self.initial['bytes'] == 0, 'RAW_SINK_NEW_EMPTY')
            descriptor = api.descriptor(self.guard)
            need(descriptor['protected'] and descriptor['owner'] == 'S-1-5-32-544', 'RAW_SINK_OWNER')
            ordinary = api.linked_ordinary_token()
            try:
                access = api.allowed_mask(descriptor['raw'], ordinary)
                need(access & 0xd0156 == 0 and access & 1, 'RAW_SINK_PATH_WRITE_EXCLUSION')
            finally:
                ordinary.close()
            self.authority = {'owner':descriptor['owner'], 'protected':True,
                'descriptor_sha256':descriptor['sha256'], 'descriptor_raw_hex':descriptor['raw'].hex(),
                'ordinary_path_access_mask':access,
                'trusted_management_writers':'SYSTEM and elevated Administrators; no peer-admin isolation claim'}
            api.budget.charge('LockFileEx_raw_cap')
            api.win(self.lock(self.guard.value, 3, 0, 1, 0, self.overlapped), 'raw append boundary')
            self.locked = True
            # Only FILE_APPEND_DATA, SYNCHRONIZE, READ_CONTROL and READ_ATTRIBUTES.
            self.writer = api.open(self.path, 0x120084, sddl=sddl, inherit=True, share=3)
            need(api.identity(self.writer, self.path) == self.initial, 'RAW_SINK_SAME_WRITER_OBJECT')
            flags = ctypes.c_uint32()
            api.budget.charge('GetHandleInformation_raw_append', read=4)
            api.win(self.information(self.writer.value, ctypes.byref(flags)), 'raw inherit flag')
            need(flags.value & 1, 'RAW_SINK_INHERIT_FLAG')
            self.writer_access = 0x120084
            # A conservative payload reservation, separately identified from
            # actual native calls and from terminal accepted-byte observations.
            api.budget.charge('accounting_control:reserve_raw_accepted_bytes', write=maximum)
        except BaseException:
            # No child has received this instance yet. Partial objects remain
            # recorded by the caller's pre-registered sink instance.
            raise

    def parent_writer_close(self):
        if self.writer is not None and not self.writer.closed:
            self.writer.close(tail=self.api.budget.cleanup)

    def finalize(self, all_writers_terminal):
        need(all_writers_terminal is True, 'RAW_SINK_WRITER_TERMINAL_UNKNOWN')
        self.parent_writer_close()
        if self.guard is None:
            return {'state':'NO_OBJECT_CREATED'}
        need(self.locked and not self.guard.closed, 'RAW_SINK_GUARD_UNKNOWN')
        final_locked = self.api.identity(self.guard, self.path)
        need(final_locked['identity'] == self.initial['identity'] and
             0 <= final_locked['bytes'] <= self.maximum, 'RAW_SINK_ID_OR_ACCEPTANCE_UNKNOWN')
        self.api.budget.charge('UnlockFileEx_after_all_writers_terminal', tail=True)
        self.api.win(self.unlock(self.guard.value, 0, 1, 0, self.overlapped), 'raw unlock after writers')
        self.locked = False
        self.api.flush(self.guard)
        self.guard.close(tail=True)
        # The new reader denies sharing with every future write open. The
        # protected ACL excludes ordinary writers throughout the transition.
        with self.api.open(self.path, 0x80020080, share=1) as reader:
            observed = self.api.identity(reader, self.path)
            need(observed == final_locked, 'RAW_SINK_INDEPENDENT_SAME_OBJECT')
            digest = hashlib.sha256()
            remaining = observed['bytes']
            while remaining:
                size = min(8192, remaining)
                raw = self.api.read(reader, size, tail=True)
                need(len(raw) == size, 'RAW_SINK_SHORT_READ')
                digest.update(raw)
                remaining -= size
            need(self.api.read(reader, 1, tail=True) == b'', 'RAW_SINK_FILE_EOF_UNKNOWN')
            self.api.source_end_identity(reader, observed)
        self.final = {'path':str(self.path), 'bytes':observed['bytes'], 'sha256':digest.hexdigest(),
            'identity':observed['identity'], 'initial':self.initial, 'authority':self.authority,
            'writer_access':self.writer_access, 'reserved_accepted_bytes':self.maximum,
            'actual_accepted_bytes':observed['bytes'], 'physical_raw_objects':1,
            'terminal_writers_confirmed':True, 'stream_kind':'REGULAR_FILE',
            'eof_basis':'REGULAR_FILE_EOF_AFTER_WRITER_TERMINAL', 'eof':True,
            'guard_release_after_writers':True, 'management_flush_returned':True,
            'same_object_readback':True, 'guard_and_reader_close_returned':True,
            'complete_payload_demand':'REQUIRES_SOURCE_BOUND_NORMAL_AND_FAILURE_PROOF'}
        return self.final

    def retain(self, reason):
        handles = [h for h in (self.writer,self.guard) if h is not None and not h.closed]
        for handle in handles:
            if handle not in self.api.budget.retained:
                self.api.budget.retained.append(handle)
        return {'path':str(self.path), 'state':'UNKNOWN', 'reason':reason,
            'locked_in_current_process':self.locked, 'retained_handles':[h.name for h in handles],
            'post_supervisor_exit_custody':'UNKNOWN_REQUIRES_EXTERNAL_CUSTODIAN',
            'complete_payload':False}


def new_raw_sink(sinks, module, api, path, maximum, sd):
    # Register partial construction before the first native effect.
    sink = RawFileSink.__new__(RawFileSink)
    sinks.append(sink)
    RawFileSink.__init__(sink,module,api,path,maximum,sd)
    return sink


def run(bundle, api, module, inputs, proof, template):
    root = Path(bundle["control_root"])
    need(root.is_relative_to(Path(BASE)) and root.is_dir(), "PREPARED_CONTROL_ROOT")
    nonce = os.urandom(32).hex()
    sd = "O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FR;;;"+module.OWNER_SID+")"
    anchors, owned, sinks, issues = [], [], [], []
    process = thread = guardian = None
    deadline_stop = threading.Event()
    watcher = None
    stop_lock = threading.Lock()
    stop_issued = False
    def stop_guardian():
        nonlocal stop_issued
        with stop_lock:
            if stop_issued or guardian is None:
                return
            stop_issued = True
        kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
        stop = kernel.TerminateJobObject
        stop.argtypes, stop.restype = [ctypes.c_void_p,ctypes.c_uint32],ctypes.c_int32
        api.budget.charge("TerminateJobObject_exact_external_G_once",tail=True)
        state["G_stop_returned"] = bool(stop(guardian.value,125))
        state["G_stop_last_error"] = ctypes.get_last_error()
    state = {"formal_P_create_issued":False,"resumed":False,"execution":"NOT_RUN"}
    try:
        root_handle = api.open(root,0x120081,directory=True,share=3);anchors.append(root_handle)
        descriptor = api.descriptor(root_handle)
        need(descriptor["protected"] and descriptor["owner"] == "S-1-5-32-544", "CONTROL_ROOT_AUTHORITY")
        ordinary = api.linked_ordinary_token()
        try:need(api.allowed_mask(descriptor["raw"],ordinary)&0xd0156 == 0,"CONTROL_WRITE_EXCLUSION")
        finally:ordinary.close()
        # Existing output ancestors are held; new output directories are made
        # by the ordinary program with the fixed mode0700 implementation.
        ancestor = Path(bundle["output"]).parent.parent
        for directory in reversed((ancestor,*ancestor.parents)):
            anchor = api.open(directory,0x120081,directory=True,share=3)
            anchors.append(anchor);api.identity(anchor,directory,directory=True)
        stdin_r,stdin_w=api.pipe(child_reads=True)
        owned += [stdin_r,stdin_w]
        stdout_sink = new_raw_sink(sinks,module,api,root/"outer_stdout.raw",bundle["outer_stdout_cap"],sd)
        stderr_sink = new_raw_sink(sinks,module,api,root/"outer_stderr.raw",bundle["outer_stderr_cap"],sd)
        stdout_w,stderr_w = stdout_sink.writer,stderr_sink.writer
        policy = copy.deepcopy(template)
        need(policy["source"] == bundle["program"] and policy["python"]["path"] == PYTHON
             and policy["output"] == bundle["output"] and policy["platform"]["elevation"] is False,
             "EXACT_NATIVE_TEMPLATE")
        guardian,guard = create_guardian(module,api,bundle,template)
        state["guardian_before_P"] = guard
        start = time.monotonic()
        policy["external_start_monotonic"] = start
        policy["supervision"]={"nonce":nonce,"reserved_from_P":bundle["reserved_from_P"],
            "working_set_min_bytes":bundle["working_set_min_bytes"],
            "working_set_max_bytes":bundle["working_set_max_bytes"],
            "supervisor_pid":os.getpid(),"supervisor_source_sha256":bundle["supervisor"]["sha256"],
            "external_guardian_jobs":1,"joint_jobs_including_guardian":4,
            "guard_process_commit_bytes":bundle["guard_process_commit_bytes"],
            "guard_job_commit_bytes":bundle["guard_job_commit_bytes"]}
        policy_raw=canonical(policy)
        policy_ref=publish(api,root/"policy.json",policy_raw,sd)
        approval={"approved":True,"action":SCENARIO,"policy_sha256":policy_ref["sha256"],
            "runs":1,"automatic_reruns":0,"authorization_record":bundle["authorization_record"],"source_nonce":nonce}
        approval_ref=publish(api,root/"approval.json",canonical(approval),sd)
        need(len(policy_raw)+approval_ref["bytes"] <= 128000,"CC01_INPUT_DOMAIN")
        args=["-I","-S","-B","-u","-X","utf8","-X","pycache_prefix="+CACHE,PROGRAM,
              "--role","P","--policy",policy_ref["path"],"--approval",approval_ref["path"],
              "--approval-sha256",approval_ref["sha256"]]
        publish(api,root/"attempt_consumed.json",canonical({"nonce":nonce,"source_sha256":bundle["program"]["sha256"],
            "state":"CONSUMED_BEFORE_CREATE","automatic_reruns":0}),sd)
        state["formal_P_create_issued"]=True
        process,thread,pid,restriction=create_ordinary(module,api,PROGRAM,args,
            [stdin_r,stdout_w,stderr_w],stdin_r,stdout_w,stderr_w,guardian)
        identity,token=api.fingerprint(process,expected_pid=pid),api.token(process)
        need(token["type"] == 1 and token["elevated"] == 0 and not token["appcontainer"]
             and token["user_sid"] == module.OWNER_SID and Path(identity["image"]) == Path(PYTHON),"REAL_ORDINARY_P")
        state.update(P_identity=identity,P_token=token,token_source=restriction,argv=args)
        state["P_bootstrap_memory"]=api.peak(process)
        for handle in (stdin_r,stdin_w):handle.close()
        for sink in sinks:sink.parent_writer_close()
        def hard_stop():
            if not deadline_stop.wait(max(0,start+120-time.monotonic())):
                state["outer_hard_stop_issued"]=True
                try:stop_guardian()
                except BaseException as error:
                    state["outer_hard_stop_issue"] = type(error).__name__
        watcher=threading.Thread(target=hard_stop,name="g2-P-independent-deadline",daemon=True);watcher.start()
        api.budget.charge("ResumeThread_original_P")
        need(api.ResumeThread(thread.value) == 1,"P_RESUME_ONCE")
        thread.close();thread=None;state["resumed"]=True
        held_output=False
        while not api.wait(process,25,tail=True):
            need(time.monotonic() < start+115,"OUTER_COLLECTION_CUTOFF")
            if not held_output and api.exists(Path(bundle["output"])):
                for directory in (Path(bundle["output"]).parent,Path(bundle["output"])):
                    anchor=api.open(directory,0x120081,directory=True,share=3);anchors.append(anchor)
                    access=api.descriptor(anchor)
                    need(access["protected"] and access["owner"] == module.OWNER_SID,"OUTPUT_NAMESPACE_OWNER")
                    api.identity(anchor,directory,directory=True)
                held_output=True
        state["actual_P_exit"]=api.exit_code(process)
        state["P_terminal"]=api.terminal_fingerprint(process,identity)
        state["P_lifetime_memory"]=api.peak(process)
        bounds=policy["resources"][4]["approved_limit"]["per_role"]["P"]
        need(state["P_lifetime_memory"]["working_set"] <= bounds["working_set_bytes"] and
             state["P_lifetime_memory"]["private_commit"] <= bounds["commit_bytes"],"ACTUAL_P_LIFETIME_MEMORY")
        state["G_terminal"]=guardian_snapshot(api,guardian)
        need(state["actual_P_exit"] == 0 and state["G_terminal"]["total"] == 4 and
             state["G_terminal"]["active"] == 0,"NATIVE_WHOLE_TREE_TERMINAL")
        artifacts=[]
        for name in FILES:
            path=Path(bundle["output"])/name
            facts,raw=api.file_bytes(path,bundle["artifact_caps"][name])
            artifacts.append(dict(reference(path,raw),identity=facts["identity"]))
            if name == "EXIT_AND_CLEANUP.json":
                value=json.loads(raw)
                need(value["local_observations_ok"] is True and value["exit"]["CLEANUP_CONFIRMED"] is True
                     and value["exit"]["JOB_EMPTY_CONFIRMED"] is True,"ACTUAL_NATIVE_CLEANUP")
        state["artifacts"]=artifacts;state["execution"]="NATIVE_P_LOCAL_EXPECTATIONS_COLLECTED"
    except BaseException as error:
        state["execution"]="INCOMPLETE"
        issues.append({"type":type(error).__name__,"message":str(error),"diagnostic":traceback.format_exc()})
    finally:
        api.budget.cleanup=True
        deadline_stop.set()
        if watcher is not None:
            watcher.join(1)
            if watcher.is_alive():issues.append({"type":"UNKNOWN","message":"OUTER_WATCHDOG_UNKNOWN"})
        terminal_safe = process is None and not state["formal_P_create_issued"]
        if process is not None:
            try:
                if not api.wait(process,0,tail=True):
                    stop_guardian()
                    need(api.wait(process,5000,tail=True),"ORIGINAL_P_TERMINAL_UNKNOWN")
                state["final_P_exit"] = api.exit_code(process)
                state["final_P_terminal"] = api.terminal_fingerprint(process,state["P_identity"])
                # On failures the guarded descendants must also be observed
                # empty before an inherited raw-file lock is released.
                snap = guardian_snapshot(api,guardian)
                if snap["active"]:
                    stop_guardian()
                    until = time.monotonic()+5
                    while snap["active"] and time.monotonic()<until:
                        time.sleep(0.025)
                        snap = guardian_snapshot(api,guardian)
                state["G_before_sink_finalize"] = snap
                need(snap["active"] == 0,"GUARDIAN_WRITERS_TERMINAL_UNKNOWN")
                terminal_safe = True
            except BaseException as error:
                issues.append({"type":type(error).__name__,"message":str(error)})
        state["outer_streams"] = []
        for sink in sinks:
            try:
                state["outer_streams"].append(sink.finalize(terminal_safe))
            except BaseException as error:
                issues.append({"type":type(error).__name__,"message":str(error)})
                state["outer_streams"].append(sink.retain("TERMINAL_OR_FILE_FINALIZATION_UNKNOWN"))
        for handle in (thread,process,guardian):
            if handle is not None and not handle.closed:
                try:handle.close(tail=True)
                except BaseException as error:issues.append({"type":type(error).__name__,"message":str(error)})
        for handle in reversed(owned+anchors):
            if not handle.closed:
                try:handle.close(tail=True)
                except BaseException as error:issues.append({"type":type(error).__name__,"message":str(error)})
        inputs.close()
    if issues:state["execution"] = "INCOMPLETE"
    state["issues"]=issues;state["counter_before_final_record"]=api.budget.snapshot()
    state["final_record_own_close"]="REQUIRES_ORIGINAL_SUPERVISOR_TERMINAL_RECEIPT"
    publish(api,root/"supervisor_receipt.json",canonical(state),sd)
    need(api.budget.live_handles == 0 and not api.budget.retained,"SUPERVISOR_KNOWN_HANDLES")
    return 0 if state["execution"] == "NATIVE_P_LOCAL_EXPECTATIONS_COLLECTED" and not issues else 1


def main(argv=None):
    runtime()
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args(argv)
    need(Path(__file__).absolute() == Path(SELF), "PUBLISHED_SUPERVISOR_REQUIRED")
    with Path(args.manifest).open("rb", buffering=0) as stream:
        raw = stream.read(262145)
    need(len(raw) <= 262144 and hashlib.sha256(raw).hexdigest() == args.manifest_sha256, "MANIFEST_DIGEST")
    bundle = json.loads(raw)
    module = load_sdk()
    api = module.Win32(module.new_budget(bundle["external_limits"]))
    # Fixed bounded initial reads precede the selected ledger. Their complete
    # requests are imported once, including sentinels and failed short paths.
    api.budget.charge("initial_manifest_and_fixed_SDK_input", calls=6, read=262145+187149)
    operator = module.verified_admin(api, job_free=False)
    inputs = Inputs(module, api)
    manifest_ref = reference(args.manifest, raw)
    inputs.document(manifest_ref)
    need(bundle["supervisor"]["path"] == SELF and bundle["program"]["path"] == PROGRAM, "EXACT_PROGRAM_INPUTS")
    inputs.pin(bundle["supervisor"]); inputs.pin(bundle["program"])
    need(hashlib.sha256(Path(SELF).read_bytes()).hexdigest() == bundle["supervisor"]["sha256"], "EXECUTING_SUPERVISOR_SOURCE")
    proof = inputs.document(bundle["joint_proof"])
    authorization = inputs.document(bundle["authorization_record"])
    validate_bundle(bundle, proof, authorization)
    for ref in proof["physical_source_refs"]: inputs.pin(ref)
    template = inputs.document(bundle["policy_template"])
    need(proof["approved_limits"] == [r["approved_limit"] for r in template["resources"]]
         and template["approved"] is True and template["execution_authorized"] is True,
         "EXACT_RESOURCE_APPROVAL")
    bundle["actual_operator"] = operator
    return run(bundle, api, module, inputs, proof, template)


if __name__ == "__main__":
    raise SystemExit(main())
