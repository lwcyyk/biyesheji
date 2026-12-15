"""Witness current R56 ROOT-prefix source custody and its real readonly digest carrier."""

import _winapi as win
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import ctypes
from ctypes import wintypes as wt
from threading import Event
from types import SimpleNamespace as Box


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V885 = ROOT / "G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1"
CURRENT = Path('D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V942_R56_V941_CURRENT_RUNTIME_SOURCE_WINDOW_V1\\runtime_catalogue.actual.json')
CURRENT_SHA = '45be4d407f1f352160b261eda6bb7d27a21628631e7b7ef6ab7ed02d05047f87'
R5_HELPER = Path('D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V657_NATIVE_R5_LIVE_JOB_CONTROLS_V1\\run_r5_probe.py')
R5_HELPER_SHA = '55663d9d8389e63ad738592f48a4ea73a35bbb5152f08740401502ee07e0b36d'


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def digest(raw):
    return sha256(raw).hexdigest()


def pinned(path, sha):
    raw = path.read_bytes()
    need(digest(raw) == sha, "V1098_PIN:" + path.name)
    return raw


def definitions(path, sha):
    result = {"__name__": "_v1098_exact_support", "__file__": str(path)}
    exec(compile(pinned(path, sha), str(path), "exec", dont_inherit=True), result)
    return result


def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": digest(raw)}


def save(path, obj):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())


def replace(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def child_source(prefix):
    images_path = ROOT / "G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1/held_image_consumer.py"
    images = pinned(images_path, "6f100e13acede1446f735fad510270344037ac9283126affeda4dd51e0cf4c3a").decode()
    child = replace(prefix, "role, loader_path, size, digest = sys.argv[1:]",
                    "role, loader_path, size, digest, control, release_handle = sys.argv[1:]")
    marker = "payload = {'phase':'PREFIX_READY'"
    insert = r"""
if len(control) > 16384 or role != 'ROOT':
    raise RuntimeError('V1098_CHILD_SCOPE')
rows = target.json.loads(control)
counter, events = {'calls': 0, 'read_bytes': 0}, []
carrier, read_receipt = target.read_manifest_bootstrap(counter, events)
proof = observe_shared_images(target._DIRECT_COMPONENTS['backend'], target.os.path, rows)
for record in rows:
    globals_for_loader['_winapi'].CloseHandle(record['handle'])
"""
    child = replace(child, marker, images + "\n" + insert + marker)
    child = replace(child, "'named_loader_charge':charge", "'named_loader_charge':charge, 'carrier':carrier, 'bootstrap':read_receipt,"
                    "'bootstrap_counter':counter, 'bootstrap_events':events, 'shared_images':proof, 'shared_copies_closed':len(rows)")
    child = replace(child, "if sys.stdin.buffer.read(1) != b'X':\n    raise RuntimeError('PREFIX_RELEASE')",
                    "release = int(release_handle)\n"
                    "try:\n    if globals_for_loader['_winapi'].ReadFile(release, 1) != (b'X', 0):\n"
                    "        raise RuntimeError('V1098_PREFIX_RELEASE')\n"
                    "finally:\n    globals_for_loader['_winapi'].CloseHandle(release)")
    compile(child, "<current-r56-root-prefix-carrier>", "exec", dont_inherit=True)
    return child


def retain_all(api, sdk, held, rows, ordinary, link_count, owners):
    originals = {}
    for row in rows:
        path = Path(row["path"])
        handle, observed = sdk.hash_and_pin(api, path, row["sha256"], require_unique_link=False)
        held.enter_context(handle)
        need(all(observed[key] == row[key] for key in ("identity", "bytes", "sha256")), "V1098_PRECREATE_FILE_ORIGINAL")
        descriptor = api.descriptor(handle)
        mask = api.allowed_mask(descriptor["raw"], ordinary)
        need(descriptor["owner"] in owners and not mask & 0xD0156 and link_count(sdk, api, handle) == row["links"],
             "V1098_PRECREATE_FILE_ACCESS_OR_LINKS")
        originals[row["identity"]] = (handle, row)
    need(len(originals) == len(rows) == 106, "V1098_ORIGINAL_COUNT")
    return originals


def verify_ws(actual):
    need(actual["minimum"] == 204800 and actual["maximum"] == 67108864 and actual["flags"] & 4
         and not actual["flags"] & 8, "V1098_HARD_WORKING_SET_READBACK")


def main():
    current = json.loads(pinned(CURRENT, CURRENT_SHA))
    rows = current["source_rows"]
    need(current["state"] == "PASS_V941_CURRENT_ORDINARY_RUNTIME_SOURCES"
         and current["formal_loader_enabled"] is False and len(rows) == 106, "V1098_CURRENT_ROSTER")
    image_paths = {name.casefold() for name in current["proposed_shared_image_rows"]}
    shared_images = [row for row in rows if row["path"].casefold() in image_paths]
    image_set = {(row["path"].casefold(), row["identity"]) for row in shared_images}
    need(len(image_set) == len(image_paths) == 17, "V1098_SHARED_IMAGE_SCOPE")
    prefix_module = ROOT / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1/observe_role_prefix.py"
    prior = definitions(prefix_module, "c06ab14fb2bc6c7e2cf3b006b07aa343f4cb510d4e4f24376156d9f0f7cdfdba")
    source = child_source(prior["PREFIX"])
    api_source = ROOT / "G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py"
    v885accept = json.loads((ROOT / "G2_V885_PARTIAL_ACCEPTANCE_V1.json").read_bytes())
    need(ref(api_source) == v885accept["R56"]["checker"] and
         ref(V885 / "rebased_r56_custody.actual.json") == v885accept["R56"]["actual"], "V1098_V885_SOURCES")
    precheck = definitions(api_source, v885accept["R56"]["checker"]["sha256"])
    support, sdk, api = precheck["api_for_reading"]()
    loader = next(row for row in rows if Path(row["path"]).name == "direct_loader.py")
    python = next(row for row in rows if Path(row["path"]).name == "python.exe")
    digest_bytes = digest(b"standalone R56 fixture carrier V1098, unsigned synthetic input").encode("ascii")
    carrier = HERE / "ordinary-bootstrap.sha256"
    save(HERE / "fixture.intent.json", {"selected_prefix_starts_max": 1, "formal_R56_starts": 0,
         "current_roster": ref(CURRENT), "loader": loader, "carrier_role": "synthetic ordinary fixture",
         "owned_nested_job": True, "fixture_working_set_max_bytes": 67108864})
    with carrier.open("xb", buffering=0) as staging:
        need(staging.write(digest_bytes) == 64, "V1098_CARRIER_WRITE")
        os.fsync(staging.fileno())
    p = None
    stdout_body = stderr_body = None
    with support.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
        originals = retain_all(api, sdk, held, rows, ordinary, precheck["links"], precheck["OWNERS"])
        input_handle = held.enter_context(api.open(carrier, 0x80020080, share=1))
        carrier_fact = api.identity(input_handle, carrier, require_unique_link=True)
        need(carrier_fact["bytes"] == 64, "V1098_CARRIER_LENGTH")
        r5 = definitions(R5_HELPER, R5_HELPER_SHA)
        kernel = r5["kernel_calls"]()
        raw_kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
        set_ws = raw_kernel.SetProcessWorkingSetSizeEx
        set_ws.argtypes, set_ws.restype = [wt.HANDLE, ctypes.c_size_t, ctypes.c_size_t, wt.DWORD], wt.BOOL
        resume = raw_kernel.ResumeThread
        resume.argtypes, resume.restype = [wt.HANDLE], wt.DWORD
        api.budget.charge("root_prefix_fixture_create_empty_job")
        job = held.enter_context(sdk.OwnedHandle(api, kernel.CreateJobObjectW(None, None), "root_prefix_R5_fixture_job"))
        limits = r5["Extended"]()
        limits.basic.flags = 0x2300
        limits.process_limit = 128 * 1024 * 1024
        limits.job_limit = 256 * 1024 * 1024
        api.budget.charge("root_prefix_fixture_configure_job")
        api.win(kernel.SetInformationJobObject(job.value, 9, ctypes.byref(limits), ctypes.sizeof(limits)),
                "root prefix fixture Job settings")
        before_launch = api.budget.snapshot()
        process_settings = {"fixture_job_limits": r5["observed_limits"](kernel, api, job)}
        real_create = win.CreateProcess

        def controlled_create(*create_args):
            api.budget.start()
            process, thread, pid, tid = real_create(*create_args)
            resume_issued = False
            retained = False
            try:
                api.budget.charge("root_prefix_fixture_assign_original")
                api.win(kernel.AssignProcessToJobObject(job.value, process), "root prefix fixture assign")
                member = wt.BOOL()
                api.budget.charge("root_prefix_fixture_original_membership", read=4)
                api.win(kernel.IsProcessInJob(process, job.value, ctypes.byref(member)), "root prefix fixture membership")
                need(member.value, "V1098_CHILD_NOT_IN_OWNED_JOB")
                process_settings["member_before_resume"] = True
                api.budget.charge("root_prefix_fixture_set_hard_working_set")
                ctypes.set_last_error(0)
                settings_returned = bool(set_ws(process, 204800, 67108864, 6))
                process_settings["set_hard_working_set"] = {"returned": settings_returned,
                    "winerror": 0 if settings_returned else ctypes.get_last_error()}
                need(settings_returned, "V1098_HARD_WORKING_SET_REJECTED")
                process_settings["before_resume"] = r5["working_set"](kernel, api, Box(value=process))
                verify_ws(process_settings["before_resume"])
                api.budget.charge("root_prefix_fixture_resume_owned_thread")
                resume_issued = True
                need(resume(thread) == 1, "V1098_RESUME_RETURN_UNKNOWN")
                return process, thread, pid, tid
            except BaseException as error:
                process_settings["stop_issue"] = str(error)[:160]
                if not resume_issued:
                    try:
                        api.budget.charge("root_prefix_fixture_stop_own_never_resumed", tail=True)
                        win.TerminateProcess(process, 72)
                        need(win.WaitForSingleObject(process, 2000) == 0, "V1098_SUSPENDED_EXIT_UNKNOWN")
                        process_settings["suspended_terminal"] = {"birth_and_exit": prior["birth"](process),
                                                                 "exit_code": win.GetExitCodeProcess(process)}
                        win.CloseHandle(thread)
                        win.CloseHandle(process)
                        process_settings["suspended_originals_closed"] = True
                    except Exception:
                        retained = True
                else:
                    retained = True
                if retained:
                    save(HERE/"fixture.custody.actual.json", {"state":"UNKNOWN_NO_RETRY","pid":pid,
                        "original_handles_preserved":True,"settings":process_settings,"formal_R56_starts":0})
                    Event().wait()
                raise

        pipe_read, pipe_write = win.CreatePipe(None, 0)
        try:
            with ExitStack() as copies, carrier.open("rb", buffering=0) as stdin:
                owner = win.GetCurrentProcess()
                child_end = win.DuplicateHandle(owner, pipe_read, owner, 0x120089, True, 0)
                copies.callback(win.CloseHandle, child_end)
                offered = []
                for row in shared_images:
                    original, recorded = originals[row["identity"]]
                    child_handle = win.DuplicateHandle(owner, original.value, owner, 0x120089, True, 0)
                    copies.callback(win.CloseHandle, child_handle)
                    offered.append({k: recorded[k] for k in ("path","identity","bytes","sha256")} | {"handle":child_handle})
                control = json.dumps(offered,ensure_ascii=True,separators=(",", ":"))
                need(len(control) <= 16384, "V1098_INHERITANCE_CONTROL_WIDTH")
                args = [python["path"],"-I","-S","-B","-u","-X","utf8","-c",source,"ROOT",loader["path"],
                        str(loader["bytes"]),loader["sha256"],control,str(child_end)]
                need(len(subprocess.list2cmdline(args)) < 32000, "V1098_COMMAND_WIDTH")
                only = subprocess.STARTUPINFO(lpAttributeList={"handle_list":[child_end, *(x["handle"] for x in offered)]})
                win.CreateProcess = controlled_create
                try:
                    p = subprocess.Popen(args, stdin=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                        close_fds=True,startupinfo=only,creationflags=12,cwd=str(Path(python["path"]).parent))
                finally:
                    win.CreateProcess = real_create
            original = int(p._handle)
            birth = prior["birth"](original)
            live_stats = None
            readers = ThreadPoolExecutor(max_workers=2)
            ready = readers.submit(p.stdout.readline, 65537)
            stderr = readers.submit(prior["peek_read"], p.stderr)
            first = b""
            live_before_release = False
            prefix_issue = None
            try:
                first = ready.result(timeout=12)
                need(first.endswith(b"\n") and 0 < len(first) <= 65536, "V1098_READY_FRAME")
                preliminary = json.loads(first)
                need(preliminary["phase"] == "PREFIX_READY" and preliminary["role"] == "ROOT"
                     and preliminary["formal_loader_enabled"] is False, "V1098_READY_SCOPE")
                live_before_release = prior["birth"](original) == birth and prior["wait"](original, 0) == 258
                need(live_before_release, "V1098_LIVE_AFTER_BOOTSTRAP")
                process_settings["live_before_release"] = r5["working_set"](kernel, api, Box(value=original))
                verify_ws(process_settings["live_before_release"])
                member = wt.BOOL()
                api.budget.charge("root_prefix_fixture_live_membership", read=4)
                api.win(kernel.IsProcessInJob(original, job.value, ctypes.byref(member)), "root prefix fixture live membership")
                need(member.value, "V1098_LIVE_MEMBERSHIP_LOST")
                process_settings["live_member"] = True
                try:
                    live_stats = api.peak(Box(value=original))
                except (OSError, ValueError):
                    pass
                need(win.WriteFile(pipe_write, b"X") == (1, 0), "V1098_RELEASE_PIPE")
            except Exception as error:
                prefix_issue = error
            finally:
                win.CloseHandle(pipe_write)
                pipe_write = None
            try:
                p.wait(timeout=20)
                if not first:
                    first = ready.result(timeout=5)
                stdout_body = first + prior["peek_read"](p.stdout)
                stderr_body = stderr.result(timeout=5)
            finally:
                readers.shutdown(wait=False)
            terminal = prior["birth"](original)
            need(birth["pid"]==terminal["pid"] and birth["created"]==terminal["created"] and terminal["exited"]!="0"
                 and prior["wait"](original,0)==0, "V1098_TERMINAL_ORIGINAL")
            try:final_stats=api.peak(Box(value=original))
            except (OSError,ValueError):final_stats=None
            p.stdout.close();p.stderr.close();p._handle.Close()
            for original_handle,row in originals.values():
                api.source_end_identity(original_handle,{"identity":row["identity"],"bytes":row["bytes"],"directory":False})
            api.source_end_identity(input_handle,carrier_fact)
            if prefix_issue is not None:
                raise prefix_issue
            proof=json.loads(stdout_body)
            restored=proof["bootstrap"]
            need(p.returncode==0 and not stderr_body and proof["phase"]=="PREFIX_READY" and proof["formal_loader_enabled"] is False,
                 "V1098_PREFIX_TERMINAL")
            need(proof["carrier"]==digest_bytes.decode() and restored["eof"] and restored["stdin_close_returned"]
                 and restored["volume"]==int(carrier_fact["identity"][:16],16)
                 and restored["file_id"]==int.from_bytes(bytes.fromhex(carrier_fact["identity"])[8:],"little"),
                 "V1098_SAME_CARRIER_ORIGINAL")
            mapping=proof["shared_images"]
            need({(row["path"].casefold(),row["identity"]) for row in mapping["matched"]}==image_set
                 and all(row["status"]==0 for row in mapping["matched"]) and proof["shared_copies_closed"]==17,
                 "V1098_LIVE_MAPPING_JOIN")
            stable={"state":"PASS_CURRENT_V941_ROOT_PREFIX_HARD_WS_AND_ORIGINALS_ONLY","actor":actor,
                    "R5_settings":process_settings,"current_runtime_and_loader":ref(CURRENT),
                    "holder_precreate_meter":before_launch,"physical_original_count_before_create":len(originals),
                    "carrier_original":carrier_fact,"carrier_ref":ref(carrier),"carrier_receipt":restored,
                    "carrier_reads":proof["bootstrap_counter"],"mapping":mapping,"birth":birth,"terminal":terminal,
                    "exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"original_close_returned":True,
                    "live_after_bootstrap_before_release":live_before_release,"live_sample_before_release":live_stats,
                    "terminal_kernel_peak_observation":final_stats,
                    "stdout_base64":b64encode(stdout_body).decode(),"stderr_base64":b64encode(stderr_body).decode(),
                    "formal_R56_starts":0,"formal_native_starts":0,"protected_writes":0,"ordinary_fixture_remaining":0}
        except Exception as error:
            stable={"state":"UNKNOWN_NO_RETRY","issue":type(error).__name__+":"+str(error)[:220],
                    "pid":p.pid if p else None,"R5_settings":process_settings,"ordinary_fixture_remaining":0,"formal_R56_starts":0,"protected_writes":0}
            if p is not None and p.poll() is None:
                save(HERE/"fixture.custody.actual.json",stable|{"original_source_custody_retained":True})
                Event().wait()
            if stdout_body is not None and stderr_body is not None:
                stable.update(stdout_base64=b64encode(stdout_body).decode(), stderr_base64=b64encode(stderr_body).decode())
        finally:
            win.CloseHandle(pipe_read)
            if pipe_write is not None:
                win.CloseHandle(pipe_write)
    stable["holder_terminal_meter"]=api.budget.snapshot()
    stable["ordinary_fixture_remaining"]=0
    if stdout_body is not None and stderr_body is not None:
        for lane,body in (("stdout",stdout_body),("stderr",stderr_body)):
            with (HERE/f"root_prefix.{lane}.raw").open("xb",buffering=0) as raw_output:
                need(raw_output.write(body)==len(body),"V1098_RAW_RECORD_SHORT")
                os.fsync(raw_output.fileno())
    stable["formal_R56_scope"]="Ordinary suspended-ROOT prefix only. No formal loader, issuer or ROOT main executed."
    save(HERE/"fixture.actual.json",stable)
    print(json.dumps({k:v for k,v in stable.items() if k in ("state","issue","carrier_reads","physical_original_count_before_create",
                                                               "terminal_kernel_peak_observation","exit_code")}))
    return 0 if stable["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
