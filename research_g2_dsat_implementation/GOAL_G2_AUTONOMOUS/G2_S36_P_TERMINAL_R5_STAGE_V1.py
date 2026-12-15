"""Wire the measured P lifetime metrics into the existing formal S gate."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1"
OLD = BASE / "supervisor" / "supervisor_v35_candidate.c"
OUT = ROOT / "G2_S36_P_TERMINAL_R5_BUILD_V1"
OLD_SHA = "19c921a58a92b1f700641203f84f1f773b9aa29273c73122ce9d0ad9fc78b805"
CONTROL = r'''/* Direct tests of the candidate comparison; never invokes the S entry. */
#define wmain frozen_supervisor_main
#include "supervisor_v36_candidate.c"
#undef wmain

static int check(const char *name, BOOL bound, BOOL terminal, BOOL measured,
                 uint64_t ws, uint64_t commit, const char *expected)
{
    BOOL accepted;
    ZeroMemory(&C, sizeof(C));
    C.approved_P_working = bound ? 67108864ULL : 0;
    C.approved_P_commit = bound ? 134217728ULL : 0;
    C.child.terminal = terminal;
    C.P_memory_sampled = measured;
    C.peak_working = ws;
    C.peak_commit = commit;
    accepted = verify_P_terminal_memory();
    if ((accepted != (expected == NULL)) || (expected && strcmp(C.issue, expected))) return 0;
    printf("{\"case\":\"%s\",\"accepted\":%s,\"issue\":\"%s\"}\n",
           name, accepted ? "true" : "false", C.issue);
    return 1;
}

int wmain(void)
{
    if (!check("below",TRUE,TRUE,TRUE,67108863,134217727,NULL) ||
        !check("at",TRUE,TRUE,TRUE,67108864,134217728,NULL) ||
        !check("working_plus_one",TRUE,TRUE,TRUE,67108865,134217728,"P_PEAK_WORKING_SET_OVER_LIMIT") ||
        !check("commit_plus_one",TRUE,TRUE,TRUE,67108864,134217729,"P_PEAK_COMMIT_OVER_LIMIT") ||
        !check("no_policy",FALSE,TRUE,TRUE,1,1,"P_TERMINAL_MEMORY_UNCONFIRMED") ||
        !check("no_terminal",TRUE,FALSE,TRUE,1,1,"P_TERMINAL_MEMORY_UNCONFIRMED") ||
        !check("no_sample",TRUE,TRUE,FALSE,1,1,"P_TERMINAL_MEMORY_UNCONFIRMED") ||
        !check("sample_zero",TRUE,TRUE,TRUE,0,0,"P_TERMINAL_MEMORY_UNCONFIRMED")) return 2;
    return 0;
}
'''


def sha(data):
    return hashlib.sha256(data).hexdigest()


def edit(text, before, after):
    assert text.count(before) == 1, before
    return text.replace(before, after, 1)


def derive():
    raw = OLD.read_bytes()
    assert sha(raw) == OLD_SHA and not OUT.exists()
    text = raw.decode()
    text = edit(text, " SIZE_T peak_working,peak_commit,ws_min,ws_max,commit_process,commit_tree;",
        """ SIZE_T peak_working,peak_commit,ws_min,ws_max,commit_process,commit_tree;
 uint64_t approved_P_working,approved_P_commit;
 BOOL P_memory_sampled;""")
    text = edit(text, "C.peak_working=m.PeakWorkingSetSize;C.peak_commit=m.PeakPagefileUsage;}return TRUE;}",
        "C.peak_working=m.PeakWorkingSetSize;C.peak_commit=m.PeakPagefileUsage;C.P_memory_sampled=TRUE;}return TRUE;}")
    text = edit(text, 'for(i=0;i<4;i++){int role=member(&C.pj,per,roles[i]);if(!number_member(&C.pj,role,"commit_bytes",&n)||n<C.commit_process||!number_member(&C.pj,role,"working_set_bytes",&n)||n<C.ws_max)return fail("GUARD_EXCEEDS_ROLE_MEMORY",0);}',
        '''for(i=0;i<4;i++){
 uint64_t commit_limit,working_limit;int role=member(&C.pj,per,roles[i]);
 if(!number_member(&C.pj,role,"commit_bytes",&commit_limit)||commit_limit<C.commit_process||
    !number_member(&C.pj,role,"working_set_bytes",&working_limit)||working_limit<C.ws_max)
     return fail("GUARD_EXCEEDS_ROLE_MEMORY",0);
 if(i==0){C.approved_P_commit=commit_limit;C.approved_P_working=working_limit;}
 }''')
    text = edit(text, "static BOOL run_subject(BOOL component){", '''static BOOL verify_P_terminal_memory(void)
{
    /* The independently observed peaks have a separate acceptance role. */
    if(!C.child.terminal||!C.P_memory_sampled||!C.approved_P_working||!C.approved_P_commit||
       !C.peak_working||!C.peak_commit)
        return fail("P_TERMINAL_MEMORY_UNCONFIRMED",0);
    if(C.peak_working>C.approved_P_working)return fail("P_PEAK_WORKING_SET_OVER_LIMIT",0);
    if(C.peak_commit>C.approved_P_commit)return fail("P_PEAK_COMMIT_OVER_LIMIT",0);
    return TRUE;
}

static BOOL run_subject(BOOL component){''')
    text = edit(text,
        '}if(!capture_images(!component))return FALSE;C.complete_local=TRUE;return TRUE;',
        '''}if(!capture_images(!component))return FALSE;
 if(!component&&!verify_P_terminal_memory())return FALSE;
 C.complete_local=TRUE;return TRUE;''')
    OUT.mkdir()
    output = {"supervisor_v36_candidate.c": text.encode(),
              "terminal_memory_probe_v1.c": CONTROL.encode()}
    for name, data in output.items():
        with (OUT / name).open("xb") as file:
            file.write(data)
    summary = {
        "state": "SOURCE_STAGED", "baseline_sha256": OLD_SHA,
        "files": {n: {"bytes": len(b), "sha256": sha(b)} for n, b in output.items()},
        "scope": "P formal terminal peaks and local result gating, no additional Windows queries",
        "no_approval_or_role_budget_changes": True, "new_json_fields": 0,
        "source_and_scope_gates_remain_closed": True,
        "candidate_protected_publications": 0, "formal_native_starts": 0,
    }
    with (OUT / "source.json").open("x", encoding="utf-8") as file:
        json.dump(summary,file,indent=2)
        file.write("\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    derive()
