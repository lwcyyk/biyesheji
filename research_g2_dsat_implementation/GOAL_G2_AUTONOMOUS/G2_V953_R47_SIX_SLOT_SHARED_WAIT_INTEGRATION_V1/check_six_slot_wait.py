"""Integrate the shared wait reservation with the ordinary six-slot archive reader."""

import _winapi as win
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import ModuleType


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
REPORT_SLOT = "archive.readback.actual.json"


class Reservation:
    def __init__(self, limit, observe):
        self.limit = limit
        self.observe = observe
        self.charges = []
        self.observations = []

    def reserve(self, name):
        if len(self.charges) == self.limit:
            return False
        self.charges.append(name)
        return True

    def wait(self, handle, physical, due, hz):
        receipt = self.observe(handle, counter=physical.counter, wait=win.WaitForSingleObject,
                               reserve=self.reserve, due_qpc=due, frequency_hz=hz)
        self.observations.append(receipt)
        return receipt

    def report(self):
        return {"limit":self.limit,"used":len(self.charges),"charges":self.charges,
                "observations":self.observations}


def read(path, expected):
    raw = path.read_bytes()
    checksum = sha256(raw).hexdigest()
    assert checksum == expected,path
    return raw, {"path":str(path),"bytes":len(raw),"sha256":checksum}


def load(path, expected, name):
    raw, info = read(path,expected)
    module = ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw,str(path),"exec",dont_inherit=True), module.__dict__)
    return module, info


def run_exhaustion(old, physical, hz, make_reader, expected, observer):
    work = Reservation(3, observer)
    tail = Reservation(8, observer)
    reader = make_reader(REPORT_SLOT, expected, work)
    start = physical.counter()
    work_due = start + 2 * hz
    tail_due = start + 5 * hz
    assert reader.issue(0, expected["bytes"], work_due)
    operation = reader.pending
    assert operation is not None and operation.submit_status == win.ERROR_IO_PENDING

    # Spend a real clock query against the owner's already-issued operation.
    assert work.reserve("QueryPerformanceCounter")
    concurrent_clock = physical.counter()
    assert reader.observe(work_due) is None
    assert reader.pending is operation and reader.verify_original() == reader.initial
    assert len(reader.requests) == 1 and len(work.charges) == 3
    assert work.observations[-1]["reason"] == "R47_ARCHIVE_WAIT_CALL_BUDGET"
    first = {"state":"UNKNOWN_NO_RETRY","observation":work.observations[-1],
             "source_identity":expected["identity"],"submitted_qpc":operation.submitted_qpc,
             "observed_before_recovery_qpc":physical.counter(),"same_operation_retained":True,
             "work_charges":work.charges.copy(),"concurrent_clock_qpc":concurrent_clock}
    saved = old.save(HERE/"first_cutoff.actual.json", first)

    reader.wait_at_deadline = tail.wait
    recovered = reader.observe(tail_due)
    assert recovered is not None and recovered[1]
    assert sha256(recovered[0]).hexdigest() == expected["sha256"]
    assert reader.pending is None and len(reader.requests) == 1
    assert reader.requests[0]["submitted_qpc"] == first["submitted_qpc"]
    assert old.exact_read(reader,expected["bytes"],1,tail_due) == b""
    assert len(reader.requests) == 2 and reader.requests[1]["offset"] == expected["bytes"]
    ended = reader.close()
    assert ended < tail_due
    read(Path(saved["path"]),saved["sha256"])
    return {"state":"UNKNOWN_NO_RETRY","first_receipt":saved,"original_released":True,
            "EOF_after_recovery":True,"body_submissions":1,"EOF_submissions":1,
            "work":work.report(),"tail":tail.report(),"clock_start_qpc":start,"work_due_qpc":work_due,
            "tail_due_qpc":tail_due,"close_qpc":ended,"source_identity":expected["identity"]}


def main():
    source = BASE/"G2_V925_R47_BOUNDED_READBACK_REPORT_V1"
    blob, prior = read(source/"bounded_report_controls.actual.json",
                      "ada7f92c0abd1723b4b7176511416856ac9dc30de565d58437fa20c77a8ce4b6")
    complete = json.loads(blob)["cases"]["complete"]
    directory = Path(complete["case_root"])
    assert directory == source/"fixture/V856-complete-report"
    report = complete["report_readback"]
    body, report_ref = read(directory/REPORT_SLOT, report["sha256"])
    catalogue = json.loads(body)["archive"]["file_observations"]
    catalogue[REPORT_SLOT] = report
    names={key:{field:row[field] for field in ("identity","bytes","sha256")} for key,row in catalogue.items()}
    old, original_src = load(BASE/"G2_V932_R47_OVERLAPPED_ARCHIVE_FILE_READBACK_V1/check_overlapped_readback.py",
                             "fa4e5e6ba1ecb86f84391704696f164b29c24424fc9956358c7d74f1347a564b","_v953_archive_reader")
    physical, physical_src = load(BASE/"G2_V924_R47_PHYSICAL_ARCHIVE_ABI_FIX_V1/archive_files.py",
                                  "7972f97ea1fdf63f84e2803fe66b602104a043899afe723db21eff2a414aba1f","_v953_original_queries")
    candidate, wait_src = load(BASE/"G2_V952_R47_SHARED_WAIT_CALL_BUDGET_CONTROL_V1/bounded_wait_candidate.py",
                               "5bcacba27ba975ceb581f391ec2ec59795543ef301a4d530c4eccb63c698b03d","_v953_metered_wait")
    assert set(names)=={*physical.SLOTS,REPORT_SLOT}
    hz=physical.query_counter("QueryPerformanceFrequency")
    api=old.native(physical)

    def make_reader(leaf, expected, budget):
        return old.ArchiveReader(directory/leaf,expected,physical,api,budget.wait,hz)

    common=Reservation(48,candidate.observe_event)
    normal=old.read_six(lambda name, expected:make_reader(name,expected,common),names,physical,hz)
    assert normal["state"]==old.PASS and normal["read_requests"]==4759
    requests=[request for item in normal["file_observations"].values() for request in item["requests"]]
    assert len(requests)==10 and all(row["eof"] for row in normal["file_observations"].values())
    assert sum(rec["wait_calls"] for rec in common.observations)==common.charges.count("WaitForSingleObject")
    failure=run_exhaustion(old,physical,hz,make_reader,names[REPORT_SLOT],candidate.observe_event)
    receipt={"schema":"g2-v953-r47-six-slot-shared-wait/1","state":"SIX_ORDINARY_SLOTS_WITH_ONE_WAIT_RESERVE_AND_STICKY_CUTOFF",
             "source_refs":[prior,report_ref,original_src,physical_src,wait_src],"normal":normal,
             "normal_wait_budget":common.report(),"forced_work_exhaustion":failure,
             "accounting_scope":"Only QPC and WaitForSingleObject calls inside the wait loop, plus the injected real clock read in the negative control.",
             "formal_wait_call_cap":None,"formal_outer_qualified":False,"formal_R47_starts":0,
             "formal_native_starts":0,"new_role_starts":0,"protected_writes":0}
    recorded=old.save(HERE/"six_slot_shared_wait.controls.actual.json",receipt)
    print(json.dumps({"state":receipt["state"],"normal_slots":len(names),"normal_wait_charges":len(common.charges),
                      "ordinary_read_requests":normal["read_requests"],"first_cutoff":failure["state"],
                      "same_original_EOF":failure["EOF_after_recovery"],"receipt":recorded},ensure_ascii=False))


if __name__=="__main__":
    main()
