"""Observe the V478 source gate inside the guarded R47 runtime component."""
import hashlib
import json
import os
from pathlib import Path
import sys

BASE = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
PROBE = BASE / "G2_V470_R47_PROTECTED_MAPPED_IMAGE_OBSERVATION_V2/observe_known_mapped_images.py"
CANDIDATE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\run_dsat_poison28_supervisor_r478.py")


def read_exact(path, length, digest):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(length + 1)
    if len(raw) != length or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("COMPONENT_SOURCE_CHANGED")
    return raw


probe = read_exact(PROBE, 3774, "59621e0c35f9991ceda7250eec4abef57a9af0364172c4786faa895bbe586f59")
candidate = read_exact(CANDIDATE, 85687, "713ec86a7e3257436f86db772d04731d59a927a1fb9b6d296dbedeb96edfdd29")
exec(compile(probe, str(PROBE), "exec"), {"__name__": "__main__", "__file__": str(PROBE)})

space = {"__name__": "_r478_component_candidate", "__file__": str(CANDIDATE)}
exec(compile(candidate, str(CANDIDATE), "exec"), space)
validator = space["PolicyValidator"]()
limits = {"io_attempts": 3000, "read_requested_bytes": 32 * 1024 * 1024,
          "read_returned_bytes": 32 * 1024 * 1024, "runtime_files": 22,
          "runtime_source_bytes": 32 * 1024 * 1024}
validator.io.configure(limits, {"pre_qpc_" + name: value for name, value in limits.items()})
for path, (identity, length, digest) in space["SYSTEM_RUNTIME_IMAGES"].items():
    validator.verify_source_file(path, digest, length)
    row = validator.source_reads[-1]
    if not (row["file_identity"] == identity and row["state"] == "VERIFIED"
            and row["eof"] and row["close_status"] == "RETURNED_SUCCESS"):
        raise ValueError("COMPONENT_SYSTEM_GATE")
row = {"schema": "r47-guarded-candidate-system-source/1", "pid": os.getpid(), "verified": len(validator.source_reads),
       "source_sha256": hashlib.sha256(candidate).hexdigest(), "meter": validator.io.snapshot(pre_qpc=True)["totals"],
       "formal_main_called": False}
wire = (json.dumps(row, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")
sys.stdout.buffer.write(wire)
sys.stdout.buffer.flush()
exec(compile(probe, str(PROBE), "exec"), {"__name__": "__main__", "__file__": str(PROBE)})
