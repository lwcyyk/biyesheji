"""Bound the R845 final witness record for the fixed R849 draft shape."""

import ast
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SOURCE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\run_dsat_poison28_supervisor_r845.py")
R849 = BASE.parent / "2026-12-08_r849/supervisor.policy.unapproved.json"
U128 = (1 << 128) - 1
U64 = (1 << 64) - 1
PIPE_NAMES = ("stdin", "stdout_read", "stdout_write", "stderr_read", "stderr_write")


def pin(path, checksum, width=None):
    with path.open("rb", buffering=0) as source:
        raw = source.read(262145)
    assert len(raw) <= 262144 and (width is None or len(raw) == width)
    assert sha256(raw).hexdigest() == checksum, path
    return raw, {"path":str(path),"bytes":len(raw),"sha256":checksum}


def encode(row):
    return json.dumps(row,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")


def find(tree, kind, name):
    return next(node for node in tree.body if isinstance(node,kind) and node.name == name)


def assignment(tree, name):
    return next(node.value for node in tree.body if isinstance(node,ast.Assign)
                and any(isinstance(x,ast.Name) and x.id == name for x in node.targets))


def method(tree, owner, name):
    return find(find(tree,ast.ClassDef,owner),ast.FunctionDef,name)


def text(source, node):
    return ast.get_source_segment(source,node)


def keys(node):
    return {key.value for key in node.keys}


def widen(value):
    if type(value) is int:
        return U128
    if type(value) is bool:
        return False
    if type(value) is dict:
        return {key:widen(child) for key,child in value.items()}
    if type(value) is list:
        return [widen(item) for item in value]
    return value


def error_shape():
    return {"operation":"A"*32,"type":"\U0010ffff"*32,"message":"\U0010ffff"*128,
            "message_source":"SINGLE_STRING_ARG","filename":"\U0010ffff"*48,"filename2":"\U0010ffff"*48,
            "errno":-(1<<31),"winerror":-(1<<31),
            "limited_fields":["operation","type","message","filename","filename2","errno","winerror"]}


def audited_source(raw, observed):
    source, tree = raw.decode("utf-8"), ast.parse(raw)
    supervise = find(tree,ast.FunctionDef,"supervise")
    function = text(source,supervise)
    receipt = next(node.value for node in ast.walk(supervise) if isinstance(node,ast.Assign)
                   and isinstance(node.value,ast.Dict) and any(isinstance(x,ast.Name) and x.id=="receipt" for x in node.targets))
    accounting = next(node.value for node in ast.walk(supervise) if isinstance(node,ast.Assign)
                      and any(isinstance(x,ast.Subscript) and isinstance(x.value,ast.Name) and x.value.id=="receipt"
                              and isinstance(x.slice,ast.Constant) and x.slice.value=="accounting" for x in node.targets))
    assert keys(receipt)|{"accounting"} == observed.keys() and keys(accounting) == observed["accounting"].keys()
    assert function.index('"TERMINAL_MEMORY_INCOMPLETE"') < function.index("t20_meter=T20ReadbackBudget(")
    sample_source = text(source,method(tree,"ResourceObserver","sample"))
    assert 'require(after_exit, "MEMORY_OBSERVATION_INCOMPLETE")' in sample_source
    pre_receipt = function.split('receipt = {"supervisor_pid"',1)[0]
    assert pre_receipt.count("cleanup_errors.append(error_record(error,") == 5
    assert "cleanup_errors.extend(child.cleanup_errors + output.close_errors)" in pre_receipt
    child_create = text(source,method(tree,"ChildProcessController","create"))
    child_close = text(source,method(tree,"ChildProcessController","close"))
    assert child_create.count("self.cleanup_errors.append(") == 1 and 'for name in ("thread", "process"):' in child_close
    output = find(tree,ast.ClassDef,"OutputController")
    assert 'self.handles["stdin"]' in text(source,find(output,ast.FunctionDef,"open"))
    assert 'for name in ("stdout", "stderr"):' in text(source,find(output,ast.FunctionDef,"open"))
    assert "name in self.close_attempted" in text(source,find(output,ast.FunctionDef,"close_handle"))

    calls = assignment(method(tree,"WindowsApi","__init__"),"signatures")
    api_names = {item.value for item in calls.keys}
    assert set(observed["parent_overhead"]["api_calls"]) <= api_names
    checked = find(tree,ast.FunctionDef,"checked_path")
    path_sites = {node.args[0].value for node in ast.walk(checked) if isinstance(node,ast.Call)
                  and isinstance(node.func,ast.Name) and node.func.id == "metadata"}
    sites = {node.args[0].value for node in ast.walk(output) if isinstance(node,ast.Call)
             and isinstance(node.func,ast.Attribute) and node.func.attr == "call"
             and isinstance(node.func.value,ast.Attribute) and node.func.value.attr == "io"}
    t20_file = find(tree,ast.FunctionDef,"t20_readback_file")
    t20_sites = {node.args[0].value for node in ast.walk(t20_file) if isinstance(node,ast.Call)
                 and isinstance(node.func,ast.Attribute) and node.func.attr == "call"}
    t20_sites |= {"file.open","file.close"}
    all_sites = sites | path_sites | {"t20."+name for name in t20_sites | path_sites}
    scoped = {"QPC_SCOPED_COST/"+name for name in all_sites}
    assert set(observed["accounting"]["explicit_io"]["callsites"]) <= scoped
    fields = ast.literal_eval(assignment(find(tree,ast.ClassDef,"ExplicitIO"),"FIELDS"))
    return api_names, scoped, fields, 5+3+len(PIPE_NAMES)


def final_bound(sample, policy, api_names, sites, io_fields, max_errors, *, t20_possible):
    value = widen(deepcopy(sample["value"]))
    value.update(argv=policy["child_argv"],executable_path=policy["python_path"],elapsed_time=0,
                 exit_status="TERMINATION_PENDING",owned_api_cleanup_status="CLEANUP_UNCONFIRMED",
                 primary_error=error_shape(),cleanup_errors=[error_shape() for _ in range(max_errors)])
    value["parent_overhead"]["api_calls"] = dict.fromkeys(api_names,U128)
    owned = value["owned_handle_cleanup"]
    owned["remaining_pipe_handles"] = list(PIPE_NAMES)
    file_id = {"device":str(U64),"file_index":str(U128)}
    if t20_possible:
        owned["t20_reader"] = {"close_returns":9,"pending":{"leaf":"T20_V01_RECOVERY.json","identity":file_id,"close_issued":False}}
    else:
        owned.pop("t20_reader",None)
        sites = {name for name in sites if not name.startswith("QPC_SCOPED_COST/t20.")}
        for key in ("process_io_before", "process_io_after"):
            for lane in ("CHILD_PROCESS_IO","SUPERVISOR_PROCESS_IO"):
                value[key][lane]["memory"] = "UNKNOWN"
                value[key][lane]["memory_error"] = error_shape()

    accounting = value["accounting"]
    accounting["witness_file"]["opened_file_identity"] = file_id
    accounting["receipt_id"] = "0"*64 + "/FINAL_RECEIPT/" + str(U128)
    accounting["handle_close_attempted"]["child"] = ["process","thread"]
    accounting["handle_close_attempted"]["stdio"] = list(PIPE_NAMES)
    snapshot = accounting["explicit_io"]
    snapshot["callsites"] = {site:dict.fromkeys(io_fields,U128) for site in sites}
    snapshot["totals"] = dict.fromkeys(io_fields,U128)
    pending = {"start":U128,"end":U128,"global_seq":U128,"stream_seq":U128,
               "stage":"POST_COMMIT_ACCOUNTING_UNCONFIRMED","write":"WRITE_RETURNED",
               "write_accepted_serialized_bytes":U128,"serialized_bytes":U128,
               "flush":"RETURNED_SUCCESS","fsync":"RETURNED_SUCCESS"}
    for lane in ("stdout","stderr"):
        row = accounting["raw_prefixes"][lane]
        row["pending"] = pending
        row["last_confirmation_phase"] = "AFTER_FSYNC_AND_PREFIX_PUBLICATION"
    frame = {**sample,"value":value,"seq":U128}
    # The source emits a JSON number for a finite binary64 QPC ratio.
    # Allow 32 bytes for it, inclusive of sign and exponent.
    return len(encode(frame)) + 1 + 31


def main():
    source, source_ref = pin(SOURCE,"b154a69b7d104f9c2e216106ac5ea5e26f038a39342882c87b3bf548b2c95931")
    draft, draft_ref = pin(R849,"7c319682a647cb67eb079a725ae60945fb6662ade3308c4fe079e81a2fb7a63c",4422)
    policy = json.loads(draft)
    assert policy["approved"] is policy["execution_authorized"] is False
    v856, v856_ref = pin(BASE/"G2_V856_PARTIAL_ACCEPTANCE_V1.json","f1bcc73018480f336354e357c0098dea2d8c8e69da1b74c934a51c8eb99f5e0a")
    refs = json.loads(v856)["evidence"]["supervisor_witness"]
    body, witness = pin(Path(refs["path"]),refs["sha256"],refs["bytes"])
    last = body.splitlines(keepends=True)[-1]
    sample = json.loads(last)
    assert sample["stage"] == "FINAL_RECEIPT" and encode(sample)+b"\n" == last and len(last) == 18051
    api_names, sites, fields, max_errors = audited_source(source,sample["value"])
    branches = {"T20_possible_with_confirmed_memory": final_bound(sample,policy,api_names,sites,fields,max_errors,t20_possible=True),
                "memory_error_or_no_T20": final_bound(sample,policy,api_names,sites,fields,max_errors,t20_possible=False)}
    upper = max(branches.values())
    r916, cap_ref = pin(BASE/"G2_V916_R47_LOOP_AND_TERMINAL_WITNESS_ENVELOPE_V1/loop_terminal_envelope.unapproved.json",
                        "35add50f4f2ff80eaff7729d9b68fe9c6efcd31fc825062adb5016d613f03ca6")
    r918, admitted_ref = pin(BASE/"G2_V918_R47_ADMITTED_RECORD_ENVELOPE_V1/admitted_envelope.unapproved.json",
                             "b49171028ca5f13dd1c44b19ff3e812f2fe845d0194e541fe0c9fa1659470f28")
    r917, auxiliary_ref = pin(BASE/"G2_V917_R47_T20_PATH_AND_TERMINAL_RECORD_BOUNDS_V1/t20_and_terminal_bounds.unapproved.json",
                               "9892390b24f28a3f4e4696b74f371c213d60b5c429819109abbc7fe8191b5a49")
    shapes, admitted, auxiliary = json.loads(r916), json.loads(r918), json.loads(r917)
    admitted_cap = admitted["conditional_unique_runtime_paths"]["admitted_record_upper_bytes"]
    nonfinal = shapes["nonfinal_fixture_cap"] - auxiliary["conditional_ADMITTED_room_min"] + admitted_cap
    reserve = 98304
    assert len(last) <= upper <= reserve and nonfinal == 420995
    result = {"schema":"g2-v919-r47-final-receipt-envelope-unapproved/1",
              "state":"R47_SELECTED_INNER_WITNESS_ENVELOPE_FITS_WITH_FINAL_RECEIPT",
              "sources":{"supervisor":source_ref,"draft":draft_ref,"V856":v856_ref,"sample":witness,
                         "V916":cap_ref,"V917":auxiliary_ref,"V918":admitted_ref},
              "source_api_name_count_upper":len(api_names),"qpc_scoped_io_sites_upper":len(sites),
              "cleanup_error_count_before_final_record_upper":max_errors,"sample_final_record_bytes":len(last),
              "branch_upper_bytes":branches,"conditional_final_record_upper_bytes":upper,"conditional_final_reserve_bytes":reserve,
              "conditional_nonfinal_upper_bytes":nonfinal,"conditional_inner_witness_upper_bytes":nonfinal+upper,
              "formal_outer_archive_upper_bytes":None,"formal_R7_upper_bytes":None,"new_role_starts":0,
              "scope":"R849 draft command and V918 unique-source fixture conditions. Finite binary64 numbers and Windows identifier widths. No formal authorization, actual formal write or outer archive bound."}
    with (HERE/"final_receipt_envelope.unapproved.json").open("x",encoding="utf-8",newline="\n") as output:
        json.dump(result,output,ensure_ascii=False,indent=2)
        output.write("\n")
    print(json.dumps({key:result[key] for key in ("state","conditional_final_record_upper_bytes",
                                                "conditional_nonfinal_upper_bytes","conditional_inner_witness_upper_bytes")}))


if __name__ == "__main__":
    main()
