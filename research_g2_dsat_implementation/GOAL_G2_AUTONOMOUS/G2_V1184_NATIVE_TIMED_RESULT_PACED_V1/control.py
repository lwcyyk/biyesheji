"""One in-process source-window and dual-pipe measurement, without role dispatch."""

import _winapi as win
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import queue
import threading
from time import perf_counter_ns
from types import ModuleType


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def require(value, issue):
    if not value:
        raise ValueError(issue)


def pin(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def frozen(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, "SOURCE_DIGEST:" + path.name)
    return pin(path, raw)


def read(row):
    path = Path(row["path"])
    raw = path.read_bytes()
    require(pin(path, raw)["sha256"] == row["sha256"] and len(raw) == row["bytes"], path.name)
    return raw


def module(row, name):
    mod = ModuleType(name)
    mod.__file__ = row["path"]
    exec(compile(read(row), mod.__file__, "exec", dont_inherit=True), mod.__dict__)
    return mod


def frame(label, width):
    empty = {"event": label, "filler": ""}
    length = width - len(json.dumps(empty).encode("ascii")) - 2
    require(length > 0, "FRAME_BUDGET")
    value = dict(empty, filler="x" * length)
    data = json.dumps(value).encode("ascii") + b"\r\n"
    require(len(data) == width, "FRAME_WIDTH")
    return data


def setup():
    ledger = frozen(ROOT / "G2_V1178_PARTIAL_LEDGER_V1.json",
                    "c03681416c35b545f5ebb9b0fa295d8d5439c5ece4bd11149cabcd3a6ae1cb7e")
    binding = frozen(ROOT / "G2_V1183_NATIVE_MANAGER_TIMED_RESULT_WORKTREE_V1/timed.binding.json",
                     "06e3cdba71d370ac96c53f653d59e3f2a88008911a93629d9d45439e5b4d7801")
    revision = json.loads(read(binding))
    read(revision["scope"])
    read(revision["worktree"])
    a = json.loads(read(json.loads(read(ledger))["acceptance"]))
    selection = a["native_V1150_current_console_draft_and_ordinary_source_window"]
    roles = json.loads(read(selection["source_route"]))["current_eight_role_records"]
    draft = json.loads(read(selection["unapproved_base"]))
    require(draft["dispatch_enabled"] is False and not a["formal_dispatch_allowed"], "ORDINARY_ONLY")
    refs = {
        "ledger": ledger, "binding":binding, "reader_source":revision["worktree"], "route": selection["source_route"], "draft": selection["unapproved_base"],
        "helper": a["native_V1107_actual_sources_and_capture_shared_clock"]["checker"],
        "width": frozen(ROOT / "G2_V1025_NATIVE_V971_OBSERVER_EXPLICIT_STDOUT_WIDTH_V1.actual.json",
                        "1fc735426f1a4e302557527c5f6de927426610dc2ce3609aa489ef2c83596c62"),
        "source_preflight": frozen(ROOT / "G2_V1083_NATIVE_V1058_CURRENT_SOURCE_WINDOW_V1/check_current_source_window.py",
                                   "a7ba125d0df3b79e233b61c806911d1985057f0e1b9ba4944a897d162cc7bbe7"),
        "publisher_support": frozen(ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py",
                                    "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df"),
    }
    preflight = module(refs["source_preflight"], "_v1157_preflight")
    for tag, expected in (("V867", "3df30722b9ec6b76cc2b195176af9a9dc078fbfe8c1423f7e8c9c239fc942721"),
                          ("V869", "58eaafc4b1c4e148f69daae18059c029d218f84da95d0315e307ce96ec6019e5")):
        _, accepted = preflight.accepted(tag)
        refs[tag] = accepted["test_source"]
        require(refs[tag]["sha256"] == expected, tag)
        read(refs[tag])
    old = json.loads(read(refs["width"]))
    producer = next(r for r in old["sources"] if Path(r["path"]).name == "observer_driver.positive_v971.py")
    require(producer["sha256"] == roles["PositiveDriver"]["sha256"], "PRODUCER_NOT_CURRENT")
    read(roles["PositiveDriver"])
    widths = old["windows_envelope"]
    stdout = frame("FIXTURE_OFFER", widths["offer_bytes"])
    stdout += frame("FIXTURE_TERMINAL", widths["terminal_bytes_by_state"]["PASS_FORMAL_OBSERVER_ORIGINALS_ONLY"])
    require(len(stdout) == old["conditional_outcomes"]["normal_offer_and_result"]["explicit_stdout_max_bytes"] == 445,
            "STDOUT_ENVELOPE")
    return refs, roles, draft, {"stdout": stdout, "stderr": b"q" * 8192}


def acquire_sources(api, ordinary, held, refs, roles, draft):
    helper = module(refs["V867"], "_v1157_ordinary")
    window = module(refs["V869"], "_v1157_window")
    preflight = module(refs["source_preflight"], "_v1157_intake")
    manager_ref = roles["PositiveManager"]
    manager, facts, body = helper.current_manager(api, held, ordinary, manager_ref)
    source_api = window.source_namespace(body, Path(manager_ref["path"]), helper, api)
    files, parents, guards, observer = source_api["pin_runtime_sources"](held, ordinary, draft, roles["Observer"])
    binder, binder_info = preflight.verify_actual_ref(api, held, ordinary, roles["LateManagerPlan"])
    require(len(files) == 167 and len(guards) == 8 and len(parents) == 27, "SOURCE_WINDOW")

    def recheck():
        source_api["recheck_runtime_sources"](files, parents, guards, ordinary)
        api.source_end_identity(manager, facts)
        api.source_end_identity(binder, binder_info)

    return body, observer, recheck


def exercise(sdk, api, helpers, roles, manager, observer, payloads, result):
    names = {"drain_manager_capture_in_custody","settle_manager_pending_read","require", "OverlappedPacket", "OverlappedByteReader", "bind_manager_capture_kernel",
             "open_manager_capture_pair", "close_manager_pipes", "ERROR_BROKEN_PIPE", "ERROR_IO_PENDING"}
    native = helpers.subset(manager, Path(result["worktree_input"]["path"]), names,
                            {"ctypes": ctypes, "wintypes": wintypes, "os": os, "threading":threading,"sha256":sha256})
    events = helpers.subset(observer, Path(roles["Observer"]["path"]), {"EventCapture", "require"},
                            {"threading": threading, "queue": queue, "json": json})
    kernel = native["bind_manager_capture_kernel"](api)
    descriptor = f"O:{sdk.OWNER_SID}G:{sdk.OWNER_SID}D:P(A;;GA;;;{sdk.OWNER_SID})(A;;GA;;;SY)"
    pipes, adapters, writers, captures, notices = [], [], {}, {}, {}
    for lane, width in (("stdout", 32768), ("stderr", 8192)):
        adapter, writer = native["open_manager_capture_pair"](sdk, api, kernel, pipes, descriptor)
        adapter.work_fence=api.budget.work_until_ns
        adapters.append(adapter)
        writers[lane] = writer
        notices[lane] = queue.Queue(maxsize=1)
        observer_api = helpers.CompletionNotice(adapter, notices[lane])
        captures[lane] = events["EventCapture"](observer_api, adapter.pipe, width, events=lane == "stdout")
        captures[lane].thread=threading.Thread(target=native["drain_manager_capture_in_custody"],args=(captures[lane],adapter))
    result["capture_start"] = api.budget.snapshot()
    begin = perf_counter_ns()
    for cap in captures.values():
        cap.start()
    emitted = {name: 0 for name in writers}
    try:
        for i in range(max(map(len, payloads.values()))):
            for lane, data in payloads.items():
                if i >= len(data):
                    continue
                require(win.WriteFile(writers[lane].value, data[i:i + 1]) == (1, 0), "STIMULUS_WRITE")
                emitted[lane] += 1
                require(notices[lane].get(timeout=3) == 1, "SINGLE_FRAGMENT")
                if emitted[lane] == len(data):
                    writers[lane].close(tail=True)
    finally:
        result["fixture_write_calls_outside_sdk"] = emitted
        for h in writers.values():
            if not h.closed:
                h.close(tail=True)
        for cap in captures.values():
            cap.thread.join(timeout=3)
    result["capture_elapsed_ns"] = perf_counter_ns() - begin
    result["capture_end"] = api.budget.snapshot()
    result["lanes"] = {}
    for lane, cap in captures.items():
        raw = bytes(cap.raw)
        target = HERE / (lane + ".raw")
        helpers.save(target, raw)
        result["lanes"][lane] = {**pin(target, raw), "EOF": cap.eof, "issue": cap.issue,
                                 "thread_joined": not cap.thread.is_alive()}
        require(not cap.thread.is_alive() and cap.eof and not cap.issue and raw == payloads[lane], lane)
    observed = [captures["stdout"].queue.get_nowait()["event"] for _ in range(2)]
    require(observed == ["FIXTURE_OFFER", "FIXTURE_TERMINAL"] and captures["stdout"].queue.empty(), "TWO_EVENTS")
    result["event_order"] = observed
    require(all(adapter.pending is None for adapter in adapters), "PENDING_CAPTURE")
    require(all(a.first_cutoff is None and a.late_error is None for a in adapters),"UNEXPECTED_RECOVERY")
    native["close_manager_pipes"](pipes, adapters)
    result["all_capture_handles_closed"] = all(p.closed for p in pipes)


def main():
    refs, roles, draft, payloads = setup()
    helpers = module(refs["helper"], "_v1157_archived_components")
    support = module(refs["publisher_support"], "_v1157_support")
    sdk, _ = support.sdk_api()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 0
    limits["R2"]["owners"] = {"manager": {"work_calls": 10000, "work_read_bytes": 64 << 20,
                             "tail_calls": 35000, "tail_read_bytes": 8 << 20, "write_bytes": 0, "starts": 0}}
    limits["R3"]["handles"] = 256
    limits["R8"].update(work_seconds=35, tail_seconds=5)
    transport = sdk.Win32(sdk.new_budget(limits))
    shared = dict(zip(("--work-until", "--tail-until"), sdk.deadline_arguments(transport.budget)[1::2], strict=True))
    api = sdk.Win32(sdk.new_budget(limits, role="manager", shared=shared))
    intent = helpers.record(HERE / "fixture.intent.json", {
        "scope": "Ordinary in-process reads. Current runtime and two rechecks. Inert stdout event widths and paced stderr.",
        "source": pin(Path(__file__), Path(__file__).read_bytes()), "evidence": refs,
        "ordinary_pipe_measurements": 1, "process_starts": 0, "automatic_retries": 0,
        "stdout_bytes": len(payloads["stdout"]), "stderr_bytes": len(payloads["stderr"]),
    })
    result = {"schema": "g2-v1184-worktree-timed-result-dual-fragment/1",
              "state": "UNKNOWN_NO_RETRY", "intent": intent, "formal_native_starts": 0,
              "formal_native_remaining": 1, "formal_dispatch_allowed": False,
              "formal_role_starts": 0, "protected_writes": 0, "automatic_retries": 0,
              "scope": "V1183 local reader only, with the V1058 published roster held separately. Two in-process pipes with synthetic width-matched events. Source reads, two full rechecks and capture share a clock. No production issuer, child lifecycle, registration, publication or archive charge included."}
    stage = "source_read"
    try:
        with support.ordinary_actor(sdk, transport) as (actor, ordinary), helpers.Holder() as held:
            result["actor"] = actor
            manager, observer, recheck = acquire_sources(api, ordinary, held, refs, roles, draft)
            result["source_window"] = api.budget.snapshot()
            stage = "work_recheck"
            recheck()
            result["work_recheck"] = api.budget.snapshot()
            stage = "paced_dual_lane"
            result["worktree_input"]=refs["reader_source"]
            with Path(refs["reader_source"]["path"]).open("rb",buffering=0) as local:
                fact=os.fstat(local.fileno())
                current=local.read(refs["reader_source"]["bytes"]+1)
                require(pin(Path(refs["reader_source"]["path"]),current)==refs["reader_source"],"TIMED_MANAGER")
                exercise(sdk,api,helpers,roles,current,observer,payloads,result)
                post=os.fstat(local.fileno())
                require((fact.st_dev,fact.st_ino,fact.st_size,fact.st_mtime_ns)==
                        (post.st_dev,post.st_ino,post.st_size,post.st_mtime_ns),"WORKTREE_CHANGED")
                result["worktree_read_outside_sdk"]=len(current)+1
                result["worktree_handle_stat_stable"]=True
            api.budget.cleanup = True
            stage = "tail_recheck"
            recheck()
            result["tail_recheck"] = api.budget.snapshot()
            stage = "source_close"
        require(not api.budget.live_handles and not transport.budget.live_handles, "ORIGINALS_NOT_CLOSED")
        require(not api.budget.retained and not transport.budget.retained, "UNKNOWN_ORIGINAL")
        result["state"] = "PASS_WORKTREE_TIMED_RESULT_DUAL_FRAGMENT_WITH_PUBLISHED_SOURCE_RECHECK"
    except Exception as error:
        result["issue"] = {"stage": stage, "type": type(error).__name__, "message": str(error)[:240]}
    result["manager"] = api.budget.snapshot()
    result["transport"] = transport.budget.snapshot()
    result["manager_charges"] = api.budget.request_account()
    result["remaining_clock_reads"] = 40000 - result["manager"]["clock_reads"]
    result["ordinary_attempts_remaining"] = 0
    report = helpers.record(HERE / "fixture.actual.json", result)
    print(json.dumps({"receipt": report, "state": result["state"], "issue": result.get("issue"),
                      "manager": result["manager"], "remaining_clock_reads": result["remaining_clock_reads"]}))
    return 0 if result["state"].startswith("PASS") else 2


if __name__ == "__main__":
    raise SystemExit(main())
