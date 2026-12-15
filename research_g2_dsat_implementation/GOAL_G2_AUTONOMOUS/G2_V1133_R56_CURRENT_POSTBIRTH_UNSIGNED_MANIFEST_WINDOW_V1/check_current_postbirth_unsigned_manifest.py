"""Bind a current ordinary ROOT birth to a synthetic manifest before first resume."""

import _winapi as win
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from hashlib import sha256
import json
import msvcrt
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
    need(digest(raw) == sha, "V1133_PIN:" + path.name)
    return raw


def definitions(path, sha):
    result = {"__name__": "_v1133_exact_support", "__file__": str(path)}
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
                    "role, loader_path, size, digest, control, release_handle, manifest_path = sys.argv[1:]")
    marker = "payload = {'phase':'PREFIX_READY'"
    insert = r"""
if len(control) > 16384 or role != 'ROOT':
    raise RuntimeError('V1133_CHILD_SCOPE')
rows = target.json.loads(control)
counter, events = {'calls': 0, 'read_bytes': 0}, []
carrier, read_receipt = target.read_manifest_bootstrap(counter, events)
from hashlib import sha256
from pathlib import Path
actual_manifest=Path(manifest_path)
with actual_manifest.open("rb",buffering=0) as stream:
    manifest_stat=target.os.fstat(stream.fileno())
    manifest_body=stream.read(manifest_stat.st_size+1)
    manifest_eof=stream.read(1)==b""
if len(manifest_body)!=manifest_stat.st_size or not manifest_eof or sha256(manifest_body).hexdigest()!=carrier:
    raise RuntimeError("V1133_POSTBIRTH_MANIFEST_DIGEST")
manifest=target.json.loads(manifest_body)
native_backend=target._DIRECT_COMPONENTS["backend"]
def probe_call(name,*args):
    frame=native_backend.Frame()
    native_backend.invoke(frame,native_backend.API_NAMES.index(name),args)
    state=frame.snapshot()
    if state["stage"]!=2 or not state["raw_return"]:
        raise RuntimeError("V1133_ORIGINAL_ROOT_QUERY")
    frame.ack()
    return state["raw_return"]
own=probe_call("GetCurrentProcess")
times=[bytearray(8) for i in range(4)]
probe_call("GetProcessTimes",own,*times)
identity={"pid":probe_call("GetProcessId",own),"created":str(int.from_bytes(times[0],"little"))}
if manifest["schema"]!="g2-r56-postbirth-unsigned-manifest-fixture/1" or manifest["approved"] is not False \
   or manifest["execution_authorized"] is not False or manifest["role_birth"]!=identity \
   or manifest["ordinary_issuer_pid"]!=target.os.getppid():
    raise RuntimeError("V1133_POSTBIRTH_ROLE_BINDING")
observed_manifest={"role_birth":identity,"approved":manifest["approved"],"path":str(actual_manifest),
                   "volume":manifest_stat.st_dev,"file_id":manifest_stat.st_ino,"bytes":len(manifest_body),
                   "digest":carrier,"eof":manifest_eof,"read_requests":manifest_stat.st_size+2}
proof = observe_shared_images(target._DIRECT_COMPONENTS['backend'], target.os.path, rows)
for record in rows:
    globals_for_loader['_winapi'].CloseHandle(record['handle'])
"""
    child = replace(child, marker, images + "\n" + insert + marker)
    child = replace(child, "'named_loader_charge':charge", "'named_loader_charge':charge, 'carrier':carrier, 'bootstrap':read_receipt,"
                    "'bootstrap_counter':counter, 'bootstrap_events':events, 'shared_images':proof, 'shared_copies_closed':len(rows), 'manifest':observed_manifest")
    child = replace(child, "if sys.stdin.buffer.read(1) != b'X':\n    raise RuntimeError('PREFIX_RELEASE')",
                    "release = int(release_handle)\n"
                    "try:\n    if globals_for_loader['_winapi'].ReadFile(release, 1) != (b'X', 0):\n"
                    "        raise RuntimeError('V1133_PREFIX_RELEASE')\n"
                    "finally:\n    globals_for_loader['_winapi'].CloseHandle(release)")
    compile(child, "<current-r56-root-prefix-carrier>", "exec", dont_inherit=True)
    return child


def retain_all(api, sdk, held, rows, ordinary, link_count, owners):
    originals = {}
    for row in rows:
        path = Path(row["path"])
        handle, observed = sdk.hash_and_pin(api, path, row["sha256"], require_unique_link=False)
        held.enter_context(handle)
        need(all(observed[key] == row[key] for key in ("identity", "bytes", "sha256")), "V1133_PRECREATE_FILE_ORIGINAL")
        descriptor = api.descriptor(handle)
        mask = api.allowed_mask(descriptor["raw"], ordinary)
        need(descriptor["owner"] in owners and not mask & 0xD0156 and link_count(sdk, api, handle) == row["links"],
             "V1133_PRECREATE_FILE_ACCESS_OR_LINKS")
        originals[row["identity"]] = (handle, row)
    need(len(originals) == len(rows) == 106, "V1133_ORIGINAL_COUNT")
    return originals


def verify_ws(actual):
    need(actual["minimum"] == 204800 and actual["maximum"] == 67108864 and actual["flags"] & 4
         and not actual["flags"] & 8, "V1133_HARD_WORKING_SET_READBACK")


def main():
    current = json.loads(pinned(CURRENT, CURRENT_SHA))
    rows = current["source_rows"]
    need(current["state"] == "PASS_V941_CURRENT_ORDINARY_RUNTIME_SOURCES"
         and current["formal_loader_enabled"] is False and len(rows) == 106, "V1133_CURRENT_ROSTER")
    image_paths = {name.casefold() for name in current["proposed_shared_image_rows"]}
    shared_images = [row for row in rows if row["path"].casefold() in image_paths]
    image_set = {(row["path"].casefold(), row["identity"]) for row in shared_images}
    need(len(image_set) == len(image_paths) == 17, "V1133_SHARED_IMAGE_SCOPE")
    prefix_module = ROOT / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1/observe_role_prefix.py"
    prior = definitions(prefix_module, "c06ab14fb2bc6c7e2cf3b006b07aa343f4cb510d4e4f24376156d9f0f7cdfdba")
    source = child_source(prior["PREFIX"])
    api_source = ROOT / "G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py"
    v885accept = json.loads((ROOT / "G2_V885_PARTIAL_ACCEPTANCE_V1.json").read_bytes())
    need(ref(api_source) == v885accept["R56"]["checker"] and
         ref(V885 / "rebased_r56_custody.actual.json") == v885accept["R56"]["actual"], "V1133_V885_SOURCES")
    precheck = definitions(api_source, v885accept["R56"]["checker"]["sha256"])
    support, sdk, api = precheck["api_for_reading"]()
    loader = next(row for row in rows if Path(row["path"]).name == "direct_loader.py")
    python = next(row for row in rows if Path(row["path"]).name == "python.exe")
    carrier = HERE / "ordinary-postbirth-bootstrap.sha256"
    manifest_file = HERE / "ordinary-postbirth-manifest.json"
    binding = {}
    save(HERE / "fixture.intent.json", {"selected_prefix_starts_max": 1, "formal_R56_starts": 0,
         "current_roster": ref(CURRENT), "loader": loader, "carrier_role": "synthetic ordinary fixture",
         "owned_nested_job": True, "fixture_working_set_max_bytes": 67108864})
    p = None
    stdout_body = stderr_body = None
    with support.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
        originals = retain_all(api, sdk, held, rows, ordinary, precheck["links"], precheck["OWNERS"])
        writer = held.enter_context(api.open(carrier, 0xc0020080, create=True, share=3))
        empty_carrier=api.identity(writer,carrier,require_unique_link=True)
        need(empty_carrier["bytes"]==0 and not manifest_file.exists(),"V1133_BOOTSTRAP_EMPTY_BEFORE_BIRTH")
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
                need(member.value, "V1133_CHILD_NOT_IN_OWNED_JOB")
                process_settings["member_before_resume"] = True
                api.budget.charge("root_prefix_fixture_set_hard_working_set")
                ctypes.set_last_error(0)
                settings_returned = bool(set_ws(process, 204800, 67108864, 6))
                process_settings["set_hard_working_set"] = {"returned": settings_returned,
                    "winerror": 0 if settings_returned else ctypes.get_last_error()}
                need(settings_returned, "V1133_HARD_WORKING_SET_REJECTED")
                process_settings["before_resume"] = r5["working_set"](kernel, api, Box(value=process))
                verify_ws(process_settings["before_resume"])
                child_birth=prior["birth"](process)
                need(child_birth["pid"]==pid and child_birth["exited"]=="0","V1133_ACTUAL_SUSPENDED_CHILD_BIRTH")
                payload={"schema":"g2-r56-postbirth-unsigned-manifest-fixture/1","approved":False,
                         "execution_authorized":False,"role_birth":{"pid":pid,"created":child_birth["created"]},
                         "ordinary_issuer_pid":actor["pid"],"loader_source":loader["sha256"]}
                manifest_body=(json.dumps(payload,ensure_ascii=True,separators=(",",":"),sort_keys=True)+"\n").encode("ascii")
                need(0<len(manifest_body)<=4096,"V1133_MANIFEST_WIDTH")
                with api.open(manifest_file,0xc0020080,create=True,share=1) as output:
                    api.write(output,manifest_body)
                    api.flush(output)
                    first_manifest=api.identity(output,manifest_file,require_unique_link=True)
                digest_value=digest(manifest_body).encode("ascii")
                api.write(writer,digest_value)
                api.flush(writer)
                writer.close()
                carrier_guard=held.enter_context(api.open(carrier,0x80020080,share=1))
                manifest_guard=held.enter_context(api.open(manifest_file,0x80020080,share=1))
                carrier_fact=api.identity(carrier_guard,carrier,require_unique_link=True)
                manifest_fact=api.identity(manifest_guard,manifest_file,require_unique_link=True)
                need(carrier_fact["bytes"]==64 and carrier_fact["identity"]==empty_carrier["identity"]
                     and manifest_fact==first_manifest,"V1133_LAST_WRITE_AND_READONLY_GUARD_ID")
                need(api.read(carrier_guard,65)==digest_value and not api.read(carrier_guard,1)
                     and api.read(manifest_guard,len(manifest_body)+1)==manifest_body and not api.read(manifest_guard,1),
                     "V1133_PRE_RESUME_CARRIER_AND_MANIFEST_EOF")
                api.budget.charge("verify_postbirth_carrier_deny_write_sharing")
                test_write=api.CreateFileW(str(carrier),0x40000000,3,None,3,0,None)
                error=ctypes.get_last_error()
                if test_write not in (None,0,sdk.INVALID_HANDLE):
                    sdk.OwnedHandle(api,test_write,"unexpected_fixture_writer").close()
                    raise ValueError("V1133_NEW_WRITE_UNEXPECTEDLY_GRANTED")
                need(error==32,"V1133_NO_WRITE_SHARING_WITNESS")
                need(prior["birth"](process)==child_birth,"V1133_ORIGINAL_BEFORE_RESUME")
                binding.update(birth=child_birth,digest=digest_value.decode("ascii"),
                    carrier_guard=carrier_guard,carrier_fact=carrier_fact,
                    manifest_guard=manifest_guard,manifest_fact=manifest_fact,
                    manifest_sha256=digest(manifest_body),new_write_winerror=error)
                api.budget.charge("root_prefix_fixture_resume_owned_thread")
                resume_issued = True
                need(resume(thread) == 1, "V1133_RESUME_RETURN_UNKNOWN")
                return process, thread, pid, tid
            except BaseException as error:
                process_settings["stop_issue"] = str(error)[:160]
                if not resume_issued:
                    try:
                        api.budget.charge("root_prefix_fixture_stop_own_never_resumed", tail=True)
                        win.TerminateProcess(process, 72)
                        need(win.WaitForSingleObject(process, 2000) == 0, "V1133_SUSPENDED_EXIT_UNKNOWN")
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
            carrier_reader=win.CreateFile(str(carrier),0x80000000,3,0,3,0x00200000,0)
            try:
                carrier_fd=msvcrt.open_osfhandle(carrier_reader,os.O_RDONLY|os.O_BINARY|os.O_NOINHERIT)
            except OSError:
                win.CloseHandle(carrier_reader)
                raise
            with ExitStack() as copies, os.fdopen(carrier_fd,"rb",buffering=0) as stdin:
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
                need(len(control) <= 16384, "V1133_INHERITANCE_CONTROL_WIDTH")
                args = [python["path"],"-I","-S","-B","-u","-X","utf8","-c",source,"ROOT",loader["path"],
                        str(loader["bytes"]),loader["sha256"],control,str(child_end),str(manifest_file)]
                need(len(subprocess.list2cmdline(args)) < 32000, "V1133_COMMAND_WIDTH")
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
                need(first.endswith(b"\n") and 0 < len(first) <= 65536, "V1133_READY_FRAME")
                preliminary = json.loads(first)
                need(preliminary["phase"] == "PREFIX_READY" and preliminary["role"] == "ROOT"
                     and preliminary["formal_loader_enabled"] is False, "V1133_READY_SCOPE")
                live_before_release = prior["birth"](original) == birth and prior["wait"](original, 0) == 258
                need(live_before_release, "V1133_LIVE_AFTER_BOOTSTRAP")
                process_settings["live_before_release"] = r5["working_set"](kernel, api, Box(value=original))
                verify_ws(process_settings["live_before_release"])
                member = wt.BOOL()
                api.budget.charge("root_prefix_fixture_live_membership", read=4)
                api.win(kernel.IsProcessInJob(original, job.value, ctypes.byref(member)), "root prefix fixture live membership")
                need(member.value, "V1133_LIVE_MEMBERSHIP_LOST")
                process_settings["live_member"] = True
                try:
                    live_stats = api.peak(Box(value=original))
                except (OSError, ValueError):
                    pass
                need(win.WriteFile(pipe_write, b"X") == (1, 0), "V1133_RELEASE_PIPE")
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
                 and prior["wait"](original,0)==0, "V1133_TERMINAL_ORIGINAL")
            try:final_stats=api.peak(Box(value=original))
            except (OSError,ValueError):final_stats=None
            p.stdout.close();p.stderr.close();p._handle.Close()
            for original_handle,row in originals.values():
                api.source_end_identity(original_handle,{"identity":row["identity"],"bytes":row["bytes"],"directory":False})
            carrier_fact=binding["carrier_fact"]
            api.source_end_identity(binding["carrier_guard"],carrier_fact)
            api.source_end_identity(binding["manifest_guard"],binding["manifest_fact"])
            need(birth==binding["birth"],"V1133_CONTROLLED_CREATE_BIRTH_JOIN")
            if prefix_issue is not None:
                raise prefix_issue
            proof=json.loads(stdout_body)
            restored=proof["bootstrap"]
            need(p.returncode==0 and not stderr_body and proof["phase"]=="PREFIX_READY" and proof["formal_loader_enabled"] is False,
                 "V1133_PREFIX_TERMINAL")
            need(proof["carrier"]==binding["digest"] and restored["eof"] and restored["stdin_close_returned"]
                 and restored["volume"]==int(carrier_fact["identity"][:16],16)
                 and restored["file_id"]==int.from_bytes(bytes.fromhex(carrier_fact["identity"])[8:],"little"),
                 "V1133_SAME_CARRIER_ORIGINAL")
            readback=proof["manifest"]
            manifest_id=binding["manifest_fact"]["identity"]
            need(readback["role_birth"]=={"pid":birth["pid"],"created":birth["created"]}
                 and readback["approved"] is False and readback["digest"]==binding["manifest_sha256"]
                 and readback["volume"]==int(manifest_id[:16],16)
                 and readback["file_id"]==int.from_bytes(bytes.fromhex(manifest_id)[8:],"little")
                 and readback["eof"],"V1133_SAME_POSTBIRTH_MANIFEST_ID_AND_CONTENT")
            mapping=proof["shared_images"]
            need({(row["path"].casefold(),row["identity"]) for row in mapping["matched"]}==image_set
                 and all(row["status"]==0 for row in mapping["matched"]) and proof["shared_copies_closed"]==17,
                 "V1133_LIVE_MAPPING_JOIN")
            stable={"state":"PASS_CURRENT_POSTBIRTH_UNSIGNED_MANIFEST_BEFORE_ORIGINAL_ROOT_RESUME","actor":actor,
                    "R5_settings":process_settings,"current_runtime_and_loader":ref(CURRENT),
                    "holder_precreate_meter":before_launch,"physical_original_count_before_create":len(originals),
                    "carrier_original":carrier_fact,"carrier_ref":ref(carrier),"carrier_receipt":restored,
                    "manifest_original":binding["manifest_fact"],"manifest_ref":ref(manifest_file),
                    "postbirth_manifest_observed":readback,"new_writer_refusal":binding["new_write_winerror"],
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
                need(raw_output.write(body)==len(body),"V1133_RAW_RECORD_SHORT")
                os.fsync(raw_output.fileno())
    stable["formal_R56_scope"]="Ordinary ROOT prefix and postbirth unsigned manifest. Formal issuer, authorized manifest, formal ROOT and later roles are outside its scope."
    save(HERE/"fixture.actual.json",stable)
    print(json.dumps({k:v for k,v in stable.items() if k in ("state","issue","carrier_reads","physical_original_count_before_create",
                                                               "terminal_kernel_peak_observation","exit_code")}))
    return 0 if stable["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
