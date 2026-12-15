"""Candidate H/L fixed Win64 ABI binding; loading authority is external."""
import threading
import time
from r56_direct_memory import _DirectMemory, _Scalar, _U32, _I32, _I64, _struct


def install(module, backend, role):
    """Install on a private, already-loaded R56 module for a named role."""
    if role not in ("H", "L"):
        raise ValueError("DIRECT_NATIVE_ROLE")
    memory = _DirectMemory(backend)
    module.ctypes = memory
    required = module.require
    api_codes = {name: index for index, name in enumerate(backend.API_NAMES)}
    names = {"CreatePipe", "SetHandleInformation", "CreateJobObjectW", "SetInformationJobObject",
             "QueryInformationJobObject", "GetCurrentProcess", "GetProcessId", "GetProcessTimes",
             "QueryFullProcessImageNameW", "InitializeProcThreadAttributeList", "UpdateProcThreadAttribute",
             "DeleteProcThreadAttributeList", "CreateProcessW", "AssignProcessToJobObject", "IsProcessInJob",
             "ResumeThread", "WaitForSingleObject", "GetExitCodeProcess", "TerminateJobObject",
             "TerminateProcess", "CloseHandle", "PeekNamedPipe", "ReadFile", "WriteFile", "GetFileType"}
    producers = {"CreatePipe", "CreateJobObjectW", "CreateProcessW"}
    if role == "L":
        names.update({"CreateFileW", "GetFileInformationByHandleEx", "K32EnumProcessModulesEx",
                      "K32GetModuleFileNameExW", "CreateFileMappingRead", "MapViewOfFileRead",
                      "UnmapViewOfFile", "NtAreMappedFilesTheSame"})
        producers.update({"CreateFileW", "CreateFileMappingRead"})
    required(names <= api_codes.keys(), "DIRECT_NATIVE_API_MISSING")

    def native_init(self, budget, policy):
        required(module.os.name == "nt" and memory.sizeof(memory.c_void_p) == 8, "WINDOWS_AMD64_REQUIRED")
        self.budget, self.policy, self.handles = budget, policy, set()
        self.close_attempted, self.stream_eof, self.stream_requests = set(), {}, {}
        self.cleanup_reserve = policy["_capacity"]["successor_native_cleanup_reserve"]
        required(type(self.cleanup_reserve) is int and self.cleanup_reserve >= (96 if role == "H" else 88),
                 "SUCCESSOR_TAIL_RESERVE")
        self.pending_api, self.pending_args, self.calls = {}, {}, {}
        self.native_return_slots, self.recovery_attempted = {}, set()
        self.direct_views, self.unmap_attempted = set(), set()
        self.ownership_unknown = False
        self.direct_lock = threading.RLock()
        H, D, Q, S, L, B = _Scalar, _U32, _Scalar, _Scalar, _I64, _I32
        SA = _struct("SA", 24, {"length": (0, D), "descriptor": (8, H), "inherit": (16, B)})
        FT = _struct("FT", 8, {"low": (0, D), "high": (4, D)})
        IO = _struct("IO", 48, {"v" + str(i): (8 * i, Q) for i in range(6)})
        BASIC = _struct("BASIC", 64, {"process_time": (0, L), "job_time": (8, L), "flags": (16, D),
                                     "min_ws": (24, S), "max_ws": (32, S), "active": (40, D),
                                     "affinity": (48, S), "priority": (56, D), "scheduling": (60, D)})
        EXT = _struct("EXT", 144, {"basic": (0, BASIC), "io": (64, IO), "process_memory": (112, S),
                                  "job_memory": (120, S), "peak_process": (128, S), "peak_job": (136, S)})
        U16 = type("U16", (_Scalar,), {"_size": 2})
        SI = _struct("SI", 104, {"cb": (0, D), "reserved": (8, H), "desktop": (16, H), "title": (24, H),
                                "x": (32, D), "y": (36, D), "xs": (40, D), "ys": (44, D),
                                "xc": (48, D), "yc": (52, D), "fill": (56, D), "flags": (60, D),
                                "show": (64, U16), "reserved2n": (66, U16), "reserved2": (72, H),
                                "stdin": (80, H), "stdout": (88, H), "stderr": (96, H)})
        SIX = _struct("SIX", 112, {"base": (0, SI), "attributes": (104, H)})
        PI = _struct("PI", 24, {"process": (0, H), "thread": (8, H), "pid": (16, D), "tid": (20, D)})
        self.SA, self.FT, self.EXT, self.SIX, self.PI = SA, FT, EXT, SIX, PI
        if role == "H":
            self.ACCOUNT = _struct("ACCOUNT", 48, {"user": (0, L), "kernel": (8, L),
                "period_user": (16, L), "period_kernel": (24, L), "faults": (32, D),
                "total": (36, D), "active": (40, D), "terminated": (44, D)})
            self.PIDS = _struct("PIDS", 24, {"assigned": (0, D), "listed": (4, D), "ids": (8, S * 2)})
            self.ROOT_PIDS = _struct("ROOT_PIDS", 32, {"assigned": (0, D), "listed": (4, D), "ids": (8, S * 3)})

    def native_call(self, name, *args, cleanup=False):
        required(name in names, "DIRECT_NATIVE_API_SCOPE")
        now = module.tick() if role == "H" else time.monotonic()
        required(now < self.budget.hard_deadline, "NATIVE_HARD_CUTOFF_UNCONFIRMED")
        with self.direct_lock:
            if not cleanup:
                self.budget.admit()
                required(self.budget.used["win32"] + self.cleanup_reserve < self.budget.limits["win32"],
                         "CLEANUP_RESERVE")
            self.budget.take("win32", 1)
            sequence = self.budget.used["win32"]
            self.pending_api[sequence], self.pending_args[sequence] = name, args
            slot = backend.Frame()
            self.native_return_slots[sequence] = {"frame": slot, "name": name}
        try:
            backend.invoke(slot, api_codes[name], memory.arguments(args))
            saved = slot.snapshot()
            required(saved["stage"] == 2, "DIRECT_NATIVE_RETURN_UNKNOWN")
            result, error = slot.result, slot.last_error
            if name in producers:
                if saved["effect"] != 2:
                    self.ownership_unknown = True
            elif name == "MapViewOfFileRead":
                if saved["effect"] != 4 or not result:
                    self.ownership_unknown = True
                else:
                    with self.direct_lock:
                        required(not self.direct_views, "T01_VIEW_ALREADY_OWNED")
                        self.direct_views.add(result)
                        self.unmap_attempted.discard(result)
                        slot.ack()
                        self.native_return_slots.pop(sequence)
            else:
                slot.ack()
                with self.direct_lock:
                    self.native_return_slots.pop(sequence)
            key = name + "/" + str(error) + ("/cleanup" if cleanup else "/work")
            with self.direct_lock:
                self.calls[key] = self.calls.get(key, 0) + 1
                self.pending_api.pop(sequence)
                self.pending_args.pop(sequence)
            return result, error
        except BaseException:
            self.ownership_unknown = True
            raise

    def native_own(self, handle):
        required(handle and handle != memory.c_void_p(-1).value, "INVALID_OWNED_HANDLE")
        value = int(handle)
        try:
            with self.direct_lock:
                required(value not in self.handles, "DUPLICATE_LIVE_OWNERSHIP")
                self.handles.add(value)
                self.close_attempted.discard(value)
                self.stream_eof.pop(value, None)
                self.stream_requests.pop(value, None)
                required(len(self.handles) <= self.budget.limits.get("handles", 16), "OWNED_HANDLE_LIMIT")
                for sequence, record in tuple(self.native_return_slots.items()):
                    saved = record["frame"].snapshot()
                    if saved["stage"] != 2 or saved["effect"] != 2:
                        continue
                    returned = [saved["handle" + str(i)] for i in range(saved["handle_count"])]
                    if returned and all(item in self.handles for item in returned):
                        record["frame"].ack()
                        self.native_return_slots.pop(sequence)
        except BaseException:
            self.ownership_unknown = True
            raise
        return value

    def recover_returned_slots(self):
        """One explicit same-process recovery; original UNKNOWN is retained."""
        recovered = []
        for sequence, record in tuple(self.native_return_slots.items()):
            if sequence in self.recovery_attempted:
                continue
            saved = record["frame"].snapshot()
            self.ownership_unknown = True
            if saved["stage"] != 2 or saved["effect"] != 2:
                recovered.append({"sequence": sequence, "state": "UNKNOWN"})
                continue
            self.recovery_attempted.add(sequence)
            adopted = []
            for index in range(saved["handle_count"]):
                value = saved["handle" + str(index)]
                if value not in self.handles:
                    self.own(value)
                    adopted.append(value)
            recovered.append({"sequence": sequence, "state": "ADOPTED", "handles": adopted})
        return recovered

    def unmap_direct_view(self, view):
        required(view in self.direct_views and view not in self.unmap_attempted,
                 "DIRECT_VIEW_RELEASE_UNCONFIRMED_NO_RETRY")
        self.unmap_attempted.add(view)
        try:
            self.good("UnmapViewOfFile", view, cleanup=True)
            self.direct_views.remove(view)
        except BaseException:
            self.ownership_unknown = True
            raise

    module.Native.unmap_direct_view = unmap_direct_view
    module.Native.__init__ = native_init
    module.Native.call = native_call
    module.Native.own = native_own
    module.Native.recover_returned_slots = recover_returned_slots
    return memory
