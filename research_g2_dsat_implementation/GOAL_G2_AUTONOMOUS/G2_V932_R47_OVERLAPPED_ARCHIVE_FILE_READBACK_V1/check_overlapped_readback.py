"""Bound ordinary archive body and EOF observations on original overlapped file handles."""

import _winapi as win
import ctypes as ct
from ctypes import wintypes as wt
from dataclasses import dataclass
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import stat
import time
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PASS = "SAME_ORIGINAL_CLOSED_BEFORE_CUTOFF"
UNKNOWN = "UNKNOWN_NO_RETRY"
HANDLE_EOF = 38
OVERLAPPED_FLAG = 0x40000000
OPEN_REPARSE_POINT = 0x00200000
FILE_REPORT = "archive.readback.actual.json"


class Packet(ct.Structure):
    _fields_ = (("Internal",ct.c_size_t),("InternalHigh",ct.c_size_t),
                ("Offset",wt.DWORD),("OffsetHigh",wt.DWORD),("hEvent",wt.HANDLE))


@dataclass
class PendingRead:
    packet: Packet
    buffer: object
    offset: int
    width: int
    submitted_qpc: int
    submit_status: int | None = None


def native(physical):
    lib = physical.KERNEL
    functions = {
        "CreateEventW":(wt.HANDLE,(ct.c_void_p,wt.BOOL,wt.BOOL,wt.LPCWSTR)),
        "ReadFile":(wt.BOOL,(wt.HANDLE,ct.c_void_p,wt.DWORD,ct.POINTER(wt.DWORD),ct.POINTER(Packet))),
        "GetOverlappedResult":(wt.BOOL,(wt.HANDLE,ct.POINTER(Packet),ct.POINTER(wt.DWORD),wt.BOOL)),
    }
    out = {}
    for name, (result,args) in functions.items():
        call = getattr(lib,name)
        call.restype,call.argtypes = result,args
        out[name] = call
    assert ct.sizeof(Packet) == 32
    return SimpleNamespace(**out)


def pinned(path, expected):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == expected, path
    return raw, {"path":str(path),"bytes":len(raw),"sha256":expected}


def definitions(path, checksum):
    raw,ref = pinned(path,checksum)
    ns = {"__name__":"_v932_frozen_readback_support", "__file__":str(path)}
    exec(compile(raw,str(path),"exec",dont_inherit=True),ns)
    return SimpleNamespace(**ns),ref


def save(path, value):
    raw = (json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()
    with path.open("xb",buffering=0) as out:
        assert out.write(raw)==len(raw)
        os.fsync(out.fileno())
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


class ArchiveReader:
    def __init__(self, path, expected, physical, api, deadline_control, hz):
        self.physical, self.api = physical, api
        self.wait_at_deadline, self.hz = deadline_control, hz
        handle = win.CreateFile(str(path),win.GENERIC_READ,1,0,win.OPEN_EXISTING,OVERLAPPED_FLAG|OPEN_REPARSE_POINT,0)
        try:
            fd = msvcrt.open_osfhandle(handle,os.O_RDONLY|os.O_BINARY|os.O_NOINHERIT)
        except BaseException:
            win.CloseHandle(handle)
            raise
        try:
            self.file = os.fdopen(fd,"rb",buffering=0)
        except BaseException:
            os.close(fd)
            raise
        self.handle,self.expected,self.pending = handle,expected,None
        self.requests = []
        self.initial = self.verify_original()

    def verify_original(self):
        observed = os.fstat(self.file.fileno())
        assert stat.S_ISREG(observed.st_mode) and observed.st_nlink == 1
        assert observed.st_size == self.expected["bytes"] and not observed.st_file_attributes & 0x400
        assert self.physical.file_id(self.file) == self.expected["identity"]
        return self.physical.stamp(observed)

    def issue(self, offset, width, due):
        assert self.pending is None and 0 <= offset <= self.expected["bytes"] and 0 < width <= 65536
        if self.physical.counter() >= due:
            return False
        event = self.api.CreateEventW(None,True,False,None)
        if not event:
            raise ct.WinError(ct.get_last_error())
        packet = Packet(Offset=offset & 0xffffffff, OffsetHigh=offset >> 32, hEvent=event)
        pending = PendingRead(packet,ct.create_string_buffer(width),offset,width,self.physical.counter())
        if pending.submitted_qpc >= due:
            win.CloseHandle(event)
            return False
        self.pending = pending
        ok = self.api.ReadFile(self.handle,pending.buffer,width,None,ct.byref(pending.packet))
        status = 0 if ok else ct.get_last_error()
        pending.submit_status = status
        self.requests.append({"offset":offset,"requested":width,"submit_status":status,"submitted_qpc":pending.submitted_qpc})
        if status not in (0,HANDLE_EOF,win.ERROR_IO_PENDING):
            win.CloseHandle(event)
            self.pending = None
            raise ct.WinError(status)
        return True

    def observe(self, due):
        pending = self.pending
        assert pending is not None
        if self.physical.counter() >= due:
            return None
        waited = None
        if pending.submit_status == win.ERROR_IO_PENDING:
            waited = self.wait_at_deadline(pending.packet.hEvent,self.physical,due,self.hz)
            if not waited["signaled_before_due"]:
                return None
        width = wt.DWORD()
        if pending.submit_status == HANDLE_EOF:
            status = HANDLE_EOF
        else:
            ok = self.api.GetOverlappedResult(self.handle,ct.byref(pending.packet),ct.byref(width),False)
            status = 0 if ok else ct.get_last_error()
            if status == 996:
                return None
        observed = self.physical.counter()
        body = pending.buffer.raw[:width.value]
        win.CloseHandle(pending.packet.hEvent)
        self.pending = None
        assert status in (0,HANDLE_EOF) and (status != HANDLE_EOF or width.value == 0)
        self.requests[-1].update(returned=width.value,terminal_status=status,observed_qpc=observed,wait=waited)
        return body, observed<due

    def close(self):
        assert self.pending is None, "R47_ARCHIVE_IO_RETAINED"
        assert self.verify_original() == self.initial
        self.file.close()
        return self.physical.counter()


def exact_read(reader, offset, width, due):
    assert reader.issue(offset,width,due)
    value = reader.observe(due)
    assert value is not None and value[1], "R47_ARCHIVE_COMPLETION_UNCONFIRMED_AT_CUTOFF"
    return value[0]


def read_six(factory, names, physical, hz):
    start = physical.counter()
    due = start + 2*hz
    results = {}
    for name, expected in names.items():
        reader = factory(name,expected)
        size = expected["bytes"]
        body = exact_read(reader,0,size,due) if size else b""
        assert len(body) == size and sha256(body).hexdigest() == expected["sha256"]
        assert exact_read(reader,size,1,due) == b""
        closed = reader.close()
        assert closed < due
        results[name] = {**expected,"eof":True,"closed_qpc":closed,"requests":reader.requests}
    return {"state":PASS,"start_qpc":start,"due_qpc":due,"file_observations":results,
            "read_requests":sum(row["requested"] for file in results.values() for row in file["requests"])}


def deadline_controls(factory, expected, physical, hz):
    reader = factory(FILE_REPORT,expected)
    historical_due = physical.counter()
    assert not reader.issue(0,expected["bytes"],historical_due)
    assert reader.pending is None and not reader.requests
    assert reader.close() >= historical_due

    reader = factory(FILE_REPORT,expected)
    start = physical.counter()
    due = start + hz//20
    recovery_due = start + 3*hz
    assert reader.issue(0,expected["bytes"],due)
    while physical.counter()<due:
        time.sleep(0.003)
    assert reader.observe(due) is None and reader.pending is not None
    assert reader.verify_original() == reader.initial
    assert reader.pending.packet.hEvent and reader.pending.offset == 0
    unknown = {"state":UNKNOWN,"issued":len(reader.requests),"due_qpc":due,"recorded_qpc":physical.counter(),
               "file_id":expected["identity"],"native_submit_status":reader.pending.submit_status,
               "same_open_file_kept":True,"old_status_replaced":False}
    first = save(HERE/"first_late_disk_observation.actual.json",unknown)
    recovered = reader.observe(recovery_due)
    assert recovered is not None and recovered[1]
    body = recovered[0]
    assert len(body)==expected["bytes"] and sha256(body).hexdigest()==expected["sha256"]
    assert exact_read(reader,expected["bytes"],1,recovery_due)==b""
    closed = reader.close()
    assert due <= unknown["recorded_qpc"] < closed < recovery_due
    assert pinned(Path(first["path"]),first["sha256"])[1] == first
    return {"expired_before_issue":{"state":UNKNOWN,"native_read_issued":0},
            "after_cutoff":{"state":UNKNOWN,"first_receipt":first,"eof_confirmed_in_recovery":True,
                           "closed_qpc":closed,"read_requests":reader.requests,"recovery_due_qpc":recovery_due}}


def main():
    old = BASE/"G2_V925_R47_BOUNDED_READBACK_REPORT_V1"
    raw,old_ref = pinned(old/"bounded_report_controls.actual.json",
                         "ada7f92c0abd1723b4b7176511416856ac9dc30de565d58437fa20c77a8ce4b6")
    complete = json.loads(raw)["cases"]["complete"]
    directory = Path(complete["case_root"])
    assert directory == old/"fixture/V856-complete-report"
    report_ref = complete["report_readback"]
    plan,report_source = pinned(directory/FILE_REPORT,report_ref["sha256"])
    observations = json.loads(plan)["archive"]["file_observations"]
    observations[FILE_REPORT] = report_ref
    names = {key:{name:item[name] for name in ("identity","bytes","sha256")} for key,item in observations.items()}

    physical,physical_ref = definitions(BASE/"G2_V924_R47_PHYSICAL_ARCHIVE_ABI_FIX_V1/archive_files.py",
                                        "7972f97ea1fdf63f84e2803fe66b602104a043899afe723db21eff2a414aba1f")
    cutoff,cutoff_ref = definitions(BASE/"G2_V931_R47_PENDING_READ_CUSTODY_V1/check_pending_read.py",
                                    "fea2a794d0c7bd31d13592a65678a5267009598864d8d1ec56ce0cb63ebfc7fb")
    assert set(names) == {*physical.SLOTS,FILE_REPORT}
    assert all(0 <= obj["bytes"] <= physical.SLOTS.get(key,65536) for key,obj in names.items())
    hz = physical.query_counter("QueryPerformanceFrequency")
    api = native(physical)
    factory = lambda name,expected: ArchiveReader(directory/name,expected,physical,api,cutoff.wait_at_deadline,hz)
    complete_read = read_six(factory,names,physical,hz)
    assert complete_read["read_requests"] == complete["archive_and_report_read_request_bytes"] == 4759
    failure = deadline_controls(factory,names[FILE_REPORT],physical,hz)
    result = {"schema":"g2-v932-r47-overlapped-archive-readback-controls/1","state":"REAL_SIX_SLOT_OVERLAPPED_READBACK_AND_CUTOFF_PASS",
              "sources":[old_ref,report_source,physical_ref,cutoff_ref],"complete":complete_read,**failure,
              "native_read_submission_count":sum(len(item["requests"]) for item in complete_read["file_observations"].values()),
              "controlled_observation_delay":True,"actual_disk_pending_timeout_proven":False,
              "pre_read_open_deadline_enforced":False,"historical_clock_credited":False,
              "formal_R47_starts":0,"new_role_starts":0,"protected_writes":0}
    save(HERE/"overlapped_readback.controls.actual.json",result)
    print(json.dumps({"state":result["state"],"read_requests":complete_read["read_requests"],
                      "native_submissions":result["native_read_submission_count"],"late":failure["after_cutoff"]["state"]}))


if __name__ == "__main__":
    main()
