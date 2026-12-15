"""Observe a genuinely pending read and preserve the archive original across its cutoff."""

import _winapi as win
from hashlib import sha256
import json
from multiprocessing.connection import Pipe
import os
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
LEAF = "archive.readback.actual.json"
FIXTURES = HERE / "fixture"
PASS = "CLOSED_AND_READ_BACK_BEFORE_CUTOFF"
UNKNOWN = "UNKNOWN_NO_RETRY"
INCOMPLETE = 996
SHARING_VIOLATION = 32


def pin(path, expected):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == expected, path
    return raw, {"path":str(path),"bytes":len(raw),"sha256":expected}


def save(path, body):
    raw = (json.dumps(body,sort_keys=True,separators=(",",":"))+"\n").encode("utf-8")
    with path.open("xb",buffering=0) as stream:
        assert stream.write(raw) == len(raw)
        os.fsync(stream.fileno())
    return sha256(raw).hexdigest()


def available_exclusively(path):
    try:
        handle = win.CreateFile(str(path),win.GENERIC_READ,0,0,win.OPEN_EXISTING,0x00200000,0)
    except OSError as error:
        assert error.winerror == SHARING_VIOLATION, error
        return False
    win.CloseHandle(handle)
    return True


def wait_at_deadline(handle, physical, due, hz):
    count = 0
    while True:
        sampled = physical.counter()
        if sampled >= due:
            return {"signaled_before_due":False,"observed_qpc":sampled,"wait_calls":count}
        remaining_ms = (due-sampled)*1000//hz
        code = win.WaitForSingleObject(handle,min(remaining_ms,1000))
        count += 1
        sampled = physical.counter()
        if code == win.WAIT_OBJECT_0 or sampled >= due:
            return {"signaled_before_due":code==win.WAIT_OBJECT_0 and sampled<due,
                    "observed_qpc":sampled,"wait_calls":count}
        assert code == win.WAIT_TIMEOUT


def run_case(case, raw, physical, *, defer_until_cutoff):
    directory = FIXTURES / case
    directory.mkdir()
    path = directory / LEAF
    with path.open("xb",buffering=0) as output:
        expected = {"identity":physical.file_id(output),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}
        assert output.write(raw) == len(raw)
        os.fsync(output.fileno())
    reader,writer = Pipe(duplex=False)
    first_receipt = None
    first_path = directory / "first_cutoff.actual.json"
    with reader,writer,physical.open_read(directory,LEAF) as archive:
        assert physical.file_id(archive) == expected["identity"]
        hz = physical.query_counter("QueryPerformanceFrequency")
        start = physical.counter()
        due = start + hz*(250 if defer_until_cutoff else 1000)//1000
        recovery_due = start + 3*hz
        operation, status = win.ReadFile(reader.fileno(),1,overlapped=True)
        assert status == win.ERROR_IO_PENDING
        if not defer_until_cutoff:
            writer.send_bytes(b"x")
        first = wait_at_deadline(operation.event,physical,due,hz)
        if defer_until_cutoff:
            assert not first["signaled_before_due"] and first["observed_qpc"] >= due
            assert win.WaitForSingleObject(operation.event,0) == win.WAIT_TIMEOUT
            count,error = operation.GetOverlappedResult(False)
            assert count == 0 and error == INCOMPLETE
            assert physical.file_id(archive) == expected["identity"] and not available_exclusively(path)
            first_receipt = {"state":UNKNOWN,"start_qpc":start,"due_qpc":due,"source_file_id":expected["identity"],
                             "observed_qpc":first["observed_qpc"],"entered_read_status":status,
                             "overlapped_not_complete_status":error,"source_incompatible_open_refused":True,
                             "release_issued_before_cutoff_receipt":False}
            first_digest = save(first_path,first_receipt)
            writer.send_bytes(b"x")
            recovery = wait_at_deadline(operation.event,physical,recovery_due,hz)
            assert recovery["signaled_before_due"]
        else:
            assert first["signaled_before_due"]
            recovery = None
        count,error = operation.GetOverlappedResult(False)
        assert error == 0 and count == 1 and operation.getbuffer() == b"x"
        terminal_qpc = physical.counter()
        obtained, observation = physical.read_original(archive,LEAF,expected)
        assert obtained == raw
    closed_qpc = physical.counter()
    assert available_exclusively(path)
    if defer_until_cutoff:
        assert first_receipt and pin(first_path,first_digest)[0] == first_path.read_bytes()
        assert due <= first["observed_qpc"] <= terminal_qpc < closed_qpc < recovery_due
        state = UNKNOWN
    else:
        assert start <= first["observed_qpc"] <= terminal_qpc < closed_qpc < due
        state = PASS
    return {"state":state,"start_qpc":start,"frequency_hz":hz,"due_qpc":due,"recovery_due_qpc":recovery_due,
            "first_wait":first,"later_wait":recovery,"entered_read_status":status,"delivered_read_bytes":count,
            "same_original_readback":observation,"original_closed_qpc":closed_qpc,
            "receipt_at_cutoff":None if first_receipt is None else {"path":str(first_path),"sha256":first_digest},
            "retry_count":0}


def main():
    original = BASE/"G2_V925_R47_BOUNDED_READBACK_REPORT_V1/fixture/V856-complete-report"/LEAF
    raw,source = pin(original,"f8ea4ca334b3ec99f589358daacb1b381afcfafa03267f75cedcd4af6949510a")
    code_path = BASE/"G2_V924_R47_PHYSICAL_ARCHIVE_ABI_FIX_V1/archive_files.py"
    body,source_code = pin(code_path,"7972f97ea1fdf63f84e2803fe66b602104a043899afe723db21eff2a414aba1f")
    ns = {"__name__":"_v931_ordinary_readback","__file__":str(code_path)}
    exec(compile(body,str(code_path),"exec",dont_inherit=True),ns)
    physical = SimpleNamespace(**ns)
    assert LEAF not in physical.SLOTS and len(raw) == 1615
    physical.SLOTS[LEAF] = 65536
    FIXTURES.mkdir()
    controls = {"before_cutoff":run_case("before-cutoff",raw,physical,defer_until_cutoff=False),
                "pending_at_cutoff":run_case("pending-at-cutoff",raw,physical,defer_until_cutoff=True)}
    assert controls["before_cutoff"]["same_original_readback"]["identity"] != controls["pending_at_cutoff"]["same_original_readback"]["identity"]
    result = {"schema":"g2-v931-r47-pending-read-custody/1","state":"PENDING_READ_CUTOFF_CUSTODY_CONTROLS_PASS",
              "source_archive_bytes":source,"source_physical_reader":source_code,"controls":controls,
              "same_original_held_across_actual_IO_pending":True,"selected_deadline_compared_after_wait":True,
              "real_disk_blocking_cutoff_enforced":False,"historical_clock_credited":False,
              "protected_writes":0,"new_role_starts":0,"formal_R47_starts":0}
    save(HERE/"pending_read.controls.actual.json",result)
    print(json.dumps({"state":result["state"],"cases":{name:item["state"] for name,item in controls.items()}}))


if __name__ == "__main__":
    main()
