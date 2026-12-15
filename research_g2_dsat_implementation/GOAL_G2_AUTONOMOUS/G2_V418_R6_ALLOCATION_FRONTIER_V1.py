"""Compile the actual Entry allocation gate against the current R6 frontier."""

import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_V418_R6_ALLOCATION_FRONTIER_V1"
V414 = ROOT / "G2_S36_ROOT_ENTRY_REBIND_BUILD_V2"
CL = Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe")

TEST = r'''#include "entry_candidate.c"

typedef struct {
    const char *label;
    unsigned work, tail, write;
    BOOL accepted;
} BoundCase;

static BOOL run_row(const BoundCase *test)
{
    static const DWORD lanes[] = {8192U,8192U,0U,8192U,0U,409600U};
    Json plan={0},certificate={0};
    char raw[1024];
    BOOL accepted, passed;
    int n;
    ZeroMemory(&C,sizeof(C));
    ZeroMemory(&admission,sizeof(admission));
    ZeroMemory(&entry_pending,sizeof(entry_pending));
    memcpy(admission.raw_caps,lanes,sizeof(lanes));
    n=snprintf(raw,sizeof(raw),"{\"entry_limits\":{\"work_calls\":%u,\"tail_calls\":%u,"
        "\"work_native_calls\":4700,\"tail_native_calls\":2600,\"work_read_bytes\":400000,"
        "\"tail_read_bytes\":400000,\"own_write_bytes\":%u,\"clock_reads\":8192,"
        "\"handles\":64,\"named_bytes\":16777216,\"work_seconds\":90,\"deadline_seconds\":120}}",
        test->work,test->tail,test->write);
    if(n<=0 || (size_t)n>=sizeof(raw) || !parse(&plan,raw,(size_t)n,C.mt) ||
       !parse(&certificate,raw,(size_t)n,C.dt)) return FALSE;
    accepted=entry_apply_dispatch_limits(&plan,&certificate);
    passed=accepted==test->accepted && (accepted ?
        (C.raw_reservation==G2_ENTRY_TRACE_BASE_RESERVE+G2_ENTRY_TRACE_ROW_RESERVE*(test->work+test->tail)
         && C.write_cap==test->write+434176U && !C.issue[0]) :
        (strcmp(C.issue,"ENTRY_DISPATCH_TRACE_RESERVATION")==0));
    printf("{\"case\":\"%s\",\"records\":%u,\"own_write\":%u,\"accepted\":%s,\"issue\":\"%s\","
           "\"trace_reserve\":%llu,\"local_write_plus_distinct_raw\":%llu}\n",
           test->label,test->work+test->tail,test->write,accepted?"true":"false",C.issue,
           (unsigned long long)C.raw_reservation,(unsigned long long)C.write_cap);
    return passed;
}

int main(void)
{
    static const BoundCase tests[] = {
        { "max_records_under_fixed_joint_model", 500U,153U,ENTRY_JOINT_SHARE, TRUE },
        { "one_more_record_under_same_share",    501U,153U,ENTRY_JOINT_SHARE, FALSE },
        { "one_byte_below_653_row_local_minimum",500U,153U,ENTRY_653_MIN-1U, FALSE },
        { "653_rows_at_local_minimum",           500U,153U,ENTRY_653_MIN, TRUE },
        { "1000_rows_local_only",                600U,400U,161832U, TRUE },
        { "1000_rows_one_byte_short",            600U,400U,161831U, FALSE }
    };
    size_t i;
    for(i=0;i<_countof(tests);++i) if(!run_row(&tests[i])) return 2;
    return 0;
}
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(path, data):
    if isinstance(data, str):
        data = data.encode()
    with path.open("xb", buffering=0) as f:
        assert f.write(data) == len(data)
        os.fsync(f.fileno())


def verified(path, expected):
    data = path.read_bytes()
    assert sha(data) == expected, path
    return data


def pin(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw)}


def main():
    assert not OUT.exists()
    budget = ROOT / "G2_TIGHT_NATIVE_JOINT_RESOURCE_CANDIDATE_V8.json"
    old = json.loads(verified(budget, "a850c808fec9e30923212a1d32e044528af10387e252561a9deed111605f5ba1"))
    members = old["R6"]
    cap = old["global_evidence"]
    assert type(cap) is int and cap == 2097152 and not members["all_owner_full_failure_bound"]
    configs = json.loads(verified(V414 / "builds.json",
        "86b1247f9fa80df569479b85c98ba0cf1a6dbc03b558b40d0a95139cf30a0ed3"))
    entry_release = next(row for row in configs["entry_builds"] if row["unit"] == "release")
    source = Path(entry_release["source"]["path"])
    code = verified(source, "d56d882e1d5b6209fd0f47b76b30cf383ca40626c74fb00b5c7c590a981e5887")
    assert pin(source) == entry_release["source"]
    for macro in (b"#define G2_ENTRY_TRACE_BASE_RESERVE 8192ULL",
                  b"#define G2_ENTRY_TRACE_ROW_RESERVE 153ULL",
                  b"#define G2_ENTRY_ROOT_STREAM_CAP 8192U"):
        assert macro in code
    root_code = Path(configs["root"]["source"]["path"]).read_bytes()
    assert sha(root_code) == configs["root"]["source"]["sha256"]
    assert b"ROOT_S_STDOUT.raw" in root_code and b"ROOT_S_STDERR.raw" in root_code
    keeper_header = Path(r"D:\毕业设计\auth-lifecycle\native\g2_native_external_raw_keeper_v1.h")
    lanes = keeper_header.read_bytes()
    assert b"ENTRY_ROOT_STDOUT.raw" in lanes and b"ROOT_S_STDOUT.raw" in lanes
    source_old = ROOT / "G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1/supervisor/supervisor_v35_candidate.c"
    source_new = ROOT / "G2_S36_P_TERMINAL_R5_BUILD_V1/supervisor_v36_candidate.c"
    report_only = lambda path: path.read_bytes().split(b"static void report(", 1)[1]
    assert report_only(source_old) == report_only(source_new)

    terms = {k: members[k] for k in ("P_guard_minimum", "H_s", "L_s", "W_named_family_only", "Entry_ROOT_raw",
                                     "optional_unproved_outer_transport_collection_allowance")}
    terms.update(S_delayed_receipt_named_profile=638212, Root_current_named_local_minimum=140288)
    fixed = sum(terms.values())
    entry_room = cap - fixed
    per_row, base, claim = 153, 8192, 640
    n_max = (entry_room - base - claim) // per_row
    required = lambda n: base + claim + per_row * n
    room = lambda n: cap - fixed - required(n)
    assert (n_max, entry_room, room(653), room(654), room(1000)) == (653,108825,84,-69,-53007)
    assert members["Entry_ROOT_raw"] == 16384

    OUT.mkdir()
    harness = OUT / "probe.c"
    test = TEST.replace("ENTRY_JOINT_SHARE", f"{entry_room}U").replace("ENTRY_653_MIN", f"{required(653)}U")
    write(harness, test)
    exe = OUT / "probe.exe"
    cmd = [str(CL), "/I" + str(source.parent)]
    for arg in entry_release["args"]:
        if arg == str(source):
            arg = str(harness)
        elif arg.startswith("/Fo"):
            arg = "/Fo" + str(OUT / "probe.obj")
        elif arg.startswith("/OUT:"):
            arg = "/OUT:" + str(exe)
        cmd.append(arg)
    cmd.append("/ENTRY:mainCRTStartup")
    assert "/DG2_NATIVE_ENTRY_RELEASE=1" in cmd and "/WX" in cmd
    result = subprocess.run(cmd, cwd=OUT, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
    write(OUT / "compiler.stdout.raw", result.stdout)
    write(OUT / "compiler.stderr.raw", result.stderr)
    row = {
        "state": "STRICT_RELEASE_FUNCTION_COMPONENT_BUILT" if result.returncode == 0 else "BUILD_FAILED",
        "compile_exit": result.returncode, "cmd": cmd, "source_inputs": [pin(x) for x in
             (budget, source, Path(configs["root"]["source"]["path"]), keeper_header, source_old, source_new)],
        "probe": pin(harness), "candidate_cap": cap, "terms_conditional_only": terms,
        "shares": {"fixed": fixed, "entry_room": entry_room, "trace_fixed": base, "claim": claim, "per_row": per_row},
        "family": [{"entry_rows": n, "entry_own_min": required(n), "joint_margin_under_old_outer": room(n),
                    "max_outer_if_every_other_named_term_fixed":
                        terms["optional_unproved_outer_transport_collection_allowance"] + room(n)}
                   for n in (653,654,1000)],
        "proof_scope": "fit frontier under existing named projections, no change to full failure domain",
        "formal_budget_applied": False, "formal_native_starts": 0,
    }
    if result.returncode == 0:
        row["binary"] = pin(exe)
    write(OUT / "build_and_frontier.json", json.dumps(row, indent=2) + "\n")
    print(json.dumps({"state": row["state"], "entry_trace_rows_max_under_model": n_max,
                      "entry_own_room": entry_room, "binary": row.get("binary")}))
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
