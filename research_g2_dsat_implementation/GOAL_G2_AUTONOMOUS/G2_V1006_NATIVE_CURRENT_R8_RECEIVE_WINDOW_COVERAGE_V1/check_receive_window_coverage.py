"""Compare the current plan clock builder with the current issuer poll predicate."""

import ast
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def pinned(path, expected):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == expected, path
    return raw, {"path": str(path), "bytes": len(raw), "sha256": expected}


def write(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


source_path = Path(r"D:\G2-CC02-FormalHostCode-V1\management_host.positive_candidate_v928.py")
source, manager_ref = pinned(source_path, "9754141c5bf7117168e015a109e1e87f61d4b874039ac452855e4ab962d4e6d0")
tree = ast.parse(source, str(source_path))
names = {"require_clock", "clock_json", "manager_clock_window"}
functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
constants = [node for node in tree.body if isinstance(node, ast.Assign) and any(
    isinstance(target, ast.Name) and target.id in ("NANOSECONDS", "ROLE_FIELDS") for target in node.targets)]
assert len(functions) == 3 and len(constants) == 2
scope = {"json": json}
exec(compile(ast.Module(body=constants + functions, type_ignores=[]), str(source_path), "exec"), scope)

window = {
    "supervisor_work_ms": 25000, "supervisor_hard_ms": 30000,
    "root_work_ms": 35000, "root_hard_ms": 40000,
    "entry_work_ms": 45000, "entry_hard_ms": 50000,
    "issuer_work_ms": 55000, "issuer_hard_ms": 60000, "outer_hard_ms": 115000,
    "commit_until_ms": 10000, "commit_poll_cycles": 2, "commit_poll_interval_ms": 1,
    "approval_until_ms": 20000, "approval_poll_cycles": 37, "approval_poll_interval_ms": 250,
}
good = {**window, "commit_poll_cycles": 17, "commit_poll_interval_ms": 250}
clock = SimpleNamespace(limits={"R8":{"work_seconds":90,"tail_seconds":30}},
                        work_until_ns=91_000_000_000, tail_until_ns=121_000_000_000)
records = {key: json.loads(scope["manager_clock_window"](clock, 10_000_000, offsets, 6_000_000_000))
           for key, offsets in (("short_horizon", window),("covers_boundary", good))}
assert records["short_horizon"]["commit_until_qpc"] == records["covers_boundary"]["commit_until_qpc"] == 110_000_000


def coverage(offsets, possible):
    result = {}
    for phase in ("commit", "approval"):
        earliest, latest = possible[phase]
        cutoff = offsets[f"{phase}_until_ms"]
        length = (offsets[f"{phase}_poll_cycles"] - 1) * offsets[f"{phase}_poll_interval_ms"]
        result[phase] = {"candidate_earliest_ms": earliest, "candidate_latest_ms": latest,
                         "cutoff_ms": cutoff, "poll_horizon_ms": length,
                         "covered": cutoff - length <= earliest <= latest < cutoff,
                         "earliest_ready_to_fit_ms": cutoff - length}
    return result


readiness = {"commit": (6000,9500), "approval": (11000,19750)}
reports = {
    "short_horizon": coverage(window, readiness),
    "covers_boundary": coverage(good, readiness),
    "one_ms_too_early": coverage(good, {**readiness,"commit":(5999,9500)}),
    "latest_at_cutoff": coverage(good, {**readiness,"approval":(11000,20000)}),
}
assert not reports["short_horizon"]["commit"]["covered"]
assert all(item["covered"] for item in reports["covers_boundary"].values())
assert not reports["one_ms_too_early"]["commit"]["covered"]
assert not reports["latest_at_cutoff"]["approval"]["covered"]

d = ROOT / "G2_V971_NATIVE_ISSUER_TRACE_AUTHORIZATION_SAME_BUILD_V1"
build, build_ref = pinned(d / "native_same_build.actual.json", "7ca25514671386036260b0488ce88621524c01ed90e050c42502efd979bfde14")
header = d / "CANDIDATE" / "g2_post_commit_poll_v1.h"
_, header_ref = pinned(header, "ed2fe6ed7b05444750a29245afdeeb96de78da4500ed597e12c70e5666b75195")
c = br'''#include <stdio.h>
#include "g2_post_commit_poll_v1.h"

int main(void)
{
    G2StartPollRoom commit, approval;
    if (g2_start_poll_room(2,1,7.0,11.0,&commit)) return 1;
    if (!g2_start_poll_room(17,250,7.0,11.0,&commit)) return 2;
    if (g2_start_poll_room(17,250,6.999,11.0,&commit)) return 3;
    if (!g2_start_poll_room(37,250,12.0,21.0,&approval)) return 4;
    if (g2_start_poll_room(37,250,21.0,21.0,&approval)) return 5;
    if (g2_start_poll_delay(250, 7.0, 11.0) != 250 || g2_start_poll_delay(250, 11.0, 11.0) != 0) return 6;
    printf("{\"commit_selected_calls\":%llu,\"approval_selected_calls\":%llu,"
           "\"commit_source_input_max\":%llu,\"approval_source_input_max\":%llu,"
           "\"commit_meta_requests\":%llu,\"approval_meta_requests\":%llu}\n",
           (unsigned long long)commit.selected_calls,(unsigned long long)approval.selected_calls,
           (unsigned long long)commit.input_read,(unsigned long long)approval.input_read,
           (unsigned long long)commit.metadata_read,(unsigned long long)approval.metadata_read);
    return 0;
}
'''
c_path = HERE / "clock_poller_control_with_sdk.c"
c_ref = write(c_path, c)
binary = HERE / "clock_poller_control_with_sdk.exe"
recipe = json.loads(build)["builds"]["issuer"]
original_args = recipe["args"]
assert Path(original_args[0]).name.lower() == "cl.exe"
split = original_args.index("/link")
args = [item for item in original_args[:split] if item != recipe["source"]["path"] and not item.startswith("/Fo")]
args += ["/I"+str(header.parent), "/Fo"+str(HERE/"clock_poller_control_with_sdk.obj"), str(c_path)]
args += [item for item in original_args[split:] if not item.startswith("/OUT:")]
args.append("/OUT:"+str(binary))
compiled = subprocess.run(args,cwd=HERE,capture_output=True,timeout=30,check=False)
compiler_out = write(HERE / "compiler_with_sdk.stdout.raw",compiled.stdout)
compiler_err = write(HERE / "compiler_with_sdk.stderr.raw",compiled.stderr)
assert compiled.returncode == 0
run = subprocess.run([str(binary)],cwd=HERE,capture_output=True,timeout=10,check=False)
runner_out = write(HERE / "clock_control.stdout.raw",run.stdout)
runner_err = write(HERE / "clock_control.stderr.raw",run.stderr)
assert run.returncode == 0 and run.stderr == b""
tariff = json.loads(run.stdout)
assert tariff == {"commit_selected_calls":102,"approval_selected_calls":222,"commit_source_input_max":4095,
                  "approval_source_input_max":4095,"commit_meta_requests":680,"approval_meta_requests":1480}
receipt = {
    "schema":"g2-v1006-native-current-clock-receive-window-coverage/1",
    "state":"ACTUAL_CURRENT_POLL_PREDICATE_AND_MANAGER_CLOCK_COVERAGE_CROSSED",
    "sources":[manager_ref,build_ref,header_ref,c_ref,compiler_out,compiler_err,runner_out,runner_err],
    "manager_accepts_both_synthetic_clock_shapes":True,"clock_records":records,
    "phase_window_predicates":reports,"compiled_current_issuer_poll_tariffs":tariff,
    "current_gap":"Existing clock creation accepts durations for which the actual issuer receiver rejects a possible admitted ready time.",
    "still_required":"Authenticated and measured receipt-ready ranges and complete work/tail bounds in the same actual origin window.",
    "formal_R8_approved":None,"formal_native_starts":0,"formal_native_remaining":1,
    "actual_validation_roles_started":0,"ordinary_pure_program_runs":1,"protected_writes":0,
}
write(HERE / "receive_window_coverage.actual.json", (json.dumps(receipt,ensure_ascii=False,indent=2)+"\n").encode("utf-8"))
print(json.dumps({"state":receipt["state"],"current_short_coverage":reports["short_horizon"]["commit"]["covered"],
                  "covered_boundary":reports["covers_boundary"]["commit"]["covered"],"tariffs":tariff}))
