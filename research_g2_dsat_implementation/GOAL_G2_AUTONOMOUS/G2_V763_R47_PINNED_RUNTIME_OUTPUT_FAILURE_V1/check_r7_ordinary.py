"""Measure only the pending physical R7 cases using the ordinary interpreter."""

from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "G2_V758_R47_T20_DESCRIPTOR_CUSTODY_V1/descriptor_custody.controls.actual.json"


def main():
    report = HERE / "r7_output_failure.actual.json"
    candidate = HERE.parent / "G2_V758_R47_T20_DESCRIPTOR_CUSTODY_V1/run_dsat_poison28_supervisor_r758.py"
    fixture = runpy.run_path(str(HERE / "check_r47_output_failure.py"))
    require = fixture["need"]
    require(not report.exists() and not (HERE / "normal.witness.jsonl").exists(), "V763_R7_ALREADY_EXECUTED")
    fixture["locked"](candidate, "c2a1d5c4388988dfcf98638d2c3e19bc13d6527868f215db2b1338acfe40d590", 98469)
    prior = fixture["locked"](PRIOR, "2ed2eef254b9b6e5635239ba8adb8044ad95aa196d08eb33a99516b9a8602ec7", 9306)
    data = json.loads(prior)
    require(data["state"] == "PASS_T20_DESCRIPTOR_CUSTODY_AND_FINAL_RECEIPT_CONTROLS",
                 "V763_R7_T20_INPUT")
    normal = next(row for row in data["controls"] if row["mode"] == "normal")
    cases = [fixture["output_control"](normal["normal_summary"], mode)
             for mode in ("normal", "short_write", "fsync_refused")]
    output = {
        "state":"PASS_ORDINARY_R7_WITNESS_OUTPUT_CONTROLS",
        "interpreter":sys.executable,"version":sys.version.split()[0],
        "prior_summary_basis":{"path":str(PRIOR),"bytes":len(prior),"sha256":sha256(prior).hexdigest()},
        "cases":cases,"formal_28_54_starts":0,"formal_native_starts":0,"protected_writes":0,
        "scope":"Current V758 writer with the existing bounded T20 summary and new workspace writes. "
                "Fsync refusal is injected before its call; post-close structural bytes do not certify sync."
    }
    with report.open("x",encoding="utf-8",newline="\n") as out:
        json.dump(output,out,indent=2)
        out.write("\n")
    print(output["state"])


if __name__ == "__main__":
    main()
