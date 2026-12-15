"""Independent missing-ACK control for the unchanged V534 synthetic binaries."""
import _winapi
import ctypes
from ctypes import wintypes
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import queue
import subprocess
import sys
import types

EVIDENCE = Path(__file__).resolve().parent
BASE = EVIDENCE.parent
HERE = BASE / "G2_V534_GUARDED_PROVIDER_DIRECT_CHAIN_COMPONENT_V1"
ISSUER_IMAGE = HERE / "issuer.exe"
ENTRY_IMAGE = HERE / "entry.exe"
ROOT_IMAGE = HERE / "root.exe"
S_IMAGE = HERE / "s.exe"
PRE_PATH = BASE / "G2_V474_NATIVE_PRE_RESUME_RECEIPT_CONTROL_V1/observe.py"
GUARD_PATH = BASE / "G2_V489_NATIVE_GUARDED_CREATOR_RECEIVER_COMPONENT_V1/observe.py"
EXPECTED = {
    ISSUER_IMAGE: "2ed85901a73f913eeecd2d5ec3f31d965bfa62fd47e54a095fd68932e072011c",
    ENTRY_IMAGE: "e0003e2bc252def94748553d49db406c94b1d890578218e982d9fd2ae42811c1",
    ROOT_IMAGE: "87656718864f5a3c7a0d2a55e11c16b98c3cfc755c5ee4f6f9b96b172fe19e3e",
    S_IMAGE: "50c5a870ff5ee5112f361c34c541996d8b85276c41151b996a01b7e749c4e22f",
    HERE / "control.c": "955ac8c1e9aff22d76150eb269c056f6397feebfb13c92bab24848dc732df0ba",
    HERE / "issuer_fixture.inc": "d986c1636f66e22426cd47896a1057187f504b0638cc84adb696275c7323a576",
    HERE / "issuer_carrier.h": "4e433acb3de0302e3019354e40a81429d9f56171cc5c142005b376a492b944cf",
    HERE / "supervisor_candidate.c": "267bfd8a3a86ea200e66709c9774d5d9ad3d6acedef9e1ab7b38bedb5847c578",
    HERE / "entry_fixture.inc": "ac9a6083cef9058b11bc3069bc50d15686908b948a0131ec61299d1bfea94c56",
    HERE / "root_fixture.inc": "a62f895ddf0c69b91a31d66764a8c383fa398b7a26c11aa9c96c558d8128c56b",
    HERE / "fixture_provider_lifecycle.h": "7afabfdb1e2fc41470bac6f8ca4a288df57f2e4f6971cf461bd477ea7d210014",
    HERE / "providers.json": "a9c155772c8b26628dcb5cdbf1ca95c1e0993275bd4cf9a88ac6cf5d299b9500",
    PRE_PATH: "ce9e4956f4d1662d55331f30b7fec690c2acff631add8d6660f10f5b234a87ed",
    GUARD_PATH: "431bf924d3a8301e9ec0fbcc59a4b15ca25ccb7aad9c38552656e09bc8ebe6c0",
}


def need(value, reason):
    if not value:
        raise ValueError(reason)


def locked(path):
    data = path.read_bytes()
    need(hashlib.sha256(data).hexdigest() == EXPECTED[path], "SOURCE_CHANGED")
    return data


def module(path, name):
    raw = locked(path)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result


def seal(path, body):
    with path.open("xb", buffering=0) as stream:
        need(stream.write(body) == len(body), "SHORT_SEAL")
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}


def json_seal(path, value):
    return seal(path, (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode("ascii"))


def birth(pre, handle):
    times = [wintypes.FILETIME() for _ in range(4)]
    pre.win(pre.times_of(handle, *(ctypes.byref(t) for t in times)))
    pid = pre.pid_of(handle)
    created = str((times[0].dwHighDateTime << 32) | times[0].dwLowDateTime)
    exited = str((times[1].dwHighDateTime << 32) | times[1].dwLowDateTime)
    need(pid and int(created) > 0 and exited == "0" and _winapi.WaitForSingleObject(handle, 0) == 258,
         "LIVE_ORIGINAL")
    return {"pid": pid, "created": created, "exited": exited}


def terminal(pre, handle, initial):
    need(_winapi.WaitForSingleObject(handle, 0) == 0, "ORIGINAL_TERMINAL")
    times = [wintypes.FILETIME() for _ in range(4)]
    pre.win(pre.times_of(handle, *(ctypes.byref(t) for t in times)))
    pid = pre.pid_of(handle)
    created = str((times[0].dwHighDateTime << 32) | times[0].dwLowDateTime)
    exited = str((times[1].dwHighDateTime << 32) | times[1].dwLowDateTime)
    code = wintypes.DWORD()
    pre.win(pre.exit_of(handle, ctypes.byref(code)))
    need(pid == initial["pid"] and created == initial["created"] and int(exited) >= int(created), "TERMINAL_ID")
    return {"pid": pid, "created": created, "exited": exited, "exit": code.value}


def main():
    pre = module(PRE_PATH, "_v526_pre")
    guarded = module(GUARD_PATH, "_v526_guard")
    sdk = guarded.load_sdk()
    pre.HERE, pre.IMAGE = EVIDENCE, ENTRY_IMAGE
    capture_type = sdk.PipeCapture
    sdk.PipeCapture = lambda api, handle, _maximum: capture_type(api, handle, 8192)
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 1
    limits["R2"].update(work_calls=6000, tail_calls=2000, work_read_bytes=33554432, tail_read_bytes=2097152)
    limits["R3"]["handles"] = 96
    api = sdk.Win32(sdk.new_budget(limits))
    actor = types.SimpleNamespace(value=api.GetCurrentProcess())
    need(api.token(actor) == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0,
                              "appcontainer": False, "package_sid": None, "capability_count": 0}, "ACTOR")
    slot = {"schema": "g2-v535-v534-missing-ack-control/1", "formal_starts": 0, "protected_writes": 0,
            "max_issuer": 1, "max_entry": 1, "max_root": 1, "max_s": 1, "automatic_retries": 0,
            "synthetic_authority_claims": True, "test_only_S_qualification_forced": False,
            "planned_stop": "EOF_WITHOUT_ROOT_RELEASE_AFTER_ISSUER_WRITE_AND_CLOSE"}
    json_seal(EVIDENCE / "fixture.slot.json", slot)
    report = {**slot, "state": "UNKNOWN_NO_RETRY"}
    sources, captures, launch, provider_launch = [], {}, [], []
    primary = ordinary = issuer = reader = issuer_query = proc = root = supervisor = None
    root_in = root_out = None

    class RetainingIssuer(guarded.Original):
        def close(self):
            if self.process is not None and not self.terminal:
                marker = EVIDENCE / "issuer.pending.json"
                if not marker.exists():
                    json_seal(marker, {"state": "ORIGINAL_RETAINED", "pid": self.pid, "observer_pid": os.getpid()})
                print("ISSUER_ORIGINAL_RETAINED", flush=True)
                _winapi.WaitForSingleObject(self.process.value, _winapi.INFINITE)
                self.terminal = True
            super().close()

    try:
        for path, expected in EXPECTED.items():
            locked(path)
            handle, facts = sdk.hash_and_pin(api, path, expected)
            sources.append((handle, facts))
        catalog = json.loads(locked(HERE / "providers.json"))
        need(catalog["provider_count"] == len(catalog["providers"]) == 11, "PROVIDER_CATALOG_COUNT")
        provider_facts = []
        for row in catalog["providers"]:
            provider_path = Path(row["path"])
            handle, facts = sdk.hash_and_pin(api, provider_path, row["sha256"], require_unique_link=False)
            sources.append((handle, facts))
            need(facts["identity"] == row["identity"] and facts["bytes"] == row["bytes"], "PROVIDER_IDENTITY")
            provider_facts.append(facts)
        actual_aggregate = hashlib.sha256("".join(f["identity"] + f["sha256"] for f in provider_facts).encode("ascii")).hexdigest()
        need(actual_aggregate == catalog["aggregate"], "PROVIDER_AGGREGATE")
        report["providers"] = provider_facts
        report["provider_aggregate"] = actual_aggregate
        role_images = {role: next(f for _, f in sources if Path(f["path"]) == path)
                       for role, path in (("issuer", ISSUER_IMAGE), ("entry", ENTRY_IMAGE),
                                          ("root", ROOT_IMAGE), ("S", S_IMAGE))}
        need(len({f["identity"] for f in role_images.values()}) == 4, "SOURCE_FILE_ID_ALIAS")
        need(len({f["sha256"] for f in role_images.values()}) == 4, "SOURCE_HASH_ALIAS")
        image_facts = role_images["root"]
        p = wintypes.HANDLE()
        api.budget.charge("open_primary_token_duplicate")
        api.win(api.OpenProcessToken(actor.value, 0x0A, ctypes.byref(p)), "primary")
        primary = sdk.OwnedHandle(api, p.value, "primary")
        q = wintypes.HANDLE()
        api.budget.charge("duplicate_identification_token")
        api.win(api.DuplicateTokenEx(primary.value, 8, None, 1, 2, ctypes.byref(q)), "ordinary")
        ordinary = sdk.OwnedHandle(api, q.value, "ordinary")
        issuer = RetainingIssuer(sdk, api, ISSUER_IMAGE, ("--fixture-issuer",))
        desc = api.descriptor(issuer.process)
        mask = api.allowed_mask(desc["raw"], ordinary, mapping=sdk.GenericMapping(0x20000, 0x20000, 0x20000, 0x1fffff))
        need(desc["protected"] and desc["owner"] == sdk.OWNER_SID and mask == 0x20000, "ISSUER_DESCRIPTOR")
        report["issuer_descriptor"] = {"owner": desc["owner"], "protected": desc["protected"],
                                       "sha256": desc["sha256"], "ordinary_maximum": mask}
        report["issuer_access_before"] = guarded.rejected_opens(api, issuer.pid)
        issuer.resume()
        issuer_ready = issuer.lines(1)[0]
        need(issuer_ready["stage"] == "ISSUER_READY" and issuer_ready["pid"] == issuer.pid and
             issuer_ready["writer_private"] and issuer_ready["self_backing_verified"] and
             issuer_ready["self_file_id"] == role_images["issuer"]["identity"] and
             issuer_ready["self_sha256"] == role_images["issuer"]["sha256"] and
             issuer_ready["entry_file_id"] == role_images["entry"]["identity"] and
             issuer_ready["entry_sha256"] == role_images["entry"]["sha256"] and
             issuer_ready["s_file_id"] == role_images["S"]["identity"] and
             issuer_ready["s_sha256"] == role_images["S"]["sha256"] and
             issuer_ready["provider_count"] == 11 and issuer_ready["provider_digest"] == actual_aggregate and
             issuer_ready["provider_initial_mask"] & (1 << 11) and
             not issuer_ready["formal_issuer_qualified"], "ISSUER_READY")
        duplicate = wintypes.HANDLE()
        api.budget.charge("duplicate_issuer_reader", read=ctypes.sizeof(duplicate))
        api.win(api.DuplicateHandle(issuer.process.value, int(issuer_ready["reader_handle"]), api.GetCurrentProcess(),
                                    ctypes.byref(duplicate), 0, True, 2), "issuer reader")
        reader = sdk.OwnedHandle(api, duplicate.value, "issuer_reader")
        need(len(issuer_ready["provider_handles"]) == 22 and len(set(issuer_ready["provider_handles"])) == 22,
             "PROVIDER_HANDLE_VECTOR")
        for index, value in enumerate(issuer_ready["provider_handles"]):
            forwarded = wintypes.HANDLE()
            api.budget.charge("duplicate_issuer_provider_grant", read=ctypes.sizeof(forwarded))
            api.win(api.DuplicateHandle(issuer.process.value, int(value), api.GetCurrentProcess(),
                                       ctypes.byref(forwarded), 0, True, 2), "issuer provider grant")
            provider_launch.append(sdk.OwnedHandle(api, forwarded.value, "provider_launch_" + str(index)))
        query = wintypes.HANDLE()
        api.budget.charge("duplicate_issuer_query", read=ctypes.sizeof(query))
        api.win(api.DuplicateHandle(api.GetCurrentProcess(), issuer.process.value, api.GetCurrentProcess(),
                                    ctypes.byref(query), 0x101000, True, 0), "issuer query")
        issuer_query = sdk.OwnedHandle(api, query.value, "issuer_query")
        root_notice = queue.Queue(maxsize=1)
        for name in ("S_stdout", "S_stderr", "ROOT_stdout", "ROOT_stderr"):
            rd, wr = _winapi.CreatePipe(None, 4096)
            os.set_handle_inheritable(wr, True)
            launch.append(wr)
            stream = os.fdopen(msvcrt.open_osfhandle(rd, os.O_RDONLY | os.O_BINARY), "rb", buffering=0)
            captures[name] = pre.Capture(stream, root_notice if name == "ROOT_stdout" else None)
        root_in, root_out = _winapi.CreatePipe(None, 4096)
        os.set_handle_inheritable(root_in, True)
        inherited = [reader.value, launch[0], launch[1], root_in, launch[2], launch[3], issuer_query.value,
                     *(handle.value for handle in provider_launch)]
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": inherited})
        report["entry_create_issued"] = True
        proc = subprocess.Popen([str(ENTRY_IMAGE), "--fixture-entry", *map(str, inherited)], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, startupinfo=startup,
                                close_fds=True, bufsize=0, cwd=HERE)
        entry_original = int(proc._handle)
        entry_birth = pre.facts(entry_original)
        need(entry_birth["pid"] == proc.pid and entry_birth["exited"] == "0", "ENTRY_BIRTH")
        entry_notice = queue.Queue(maxsize=1)
        captures["ENTRY_stdout"] = pre.Capture(proc.stdout, entry_notice)
        captures["ENTRY_stderr"] = pre.Capture(proc.stderr)
        reader.close(); reader = None
        issuer_query.close(); issuer_query = None
        for handle in provider_launch:
            handle.close()
        provider_launch.clear()
        _winapi.CloseHandle(root_in); root_in = None
        for handle in launch:
            _winapi.CloseHandle(handle)
        launch.clear()
        root_notice_data = json.loads(entry_notice.get(timeout=8))
        need(root_notice_data["stage"] == "ROOT_SUSPENDED" and root_notice_data["launch_copies_closed"] and root_notice_data["self_backing_verified"] and
             root_notice_data["entry_file_id"] == role_images["entry"]["identity"] and
             root_notice_data["entry_sha256"] == role_images["entry"]["sha256"] and root_notice_data["root_file_id"] == image_facts["identity"] and
             root_notice_data["root_sha256"] == image_facts["sha256"] and
             root_notice_data["provider_initial_mask"] & (1 << 11), "ROOT_NOTICE")
        current = _winapi.GetCurrentProcess()
        root = _winapi.DuplicateHandle(entry_original, int(root_notice_data["owner_process_handle"]), current,
                                       0x101040, False, 0)
        root_birth = birth(pre, root)
        need(root_birth["pid"] == root_notice_data["pid"] and root_birth["created"] == root_notice_data["created"],
             "ROOT_ORIGINAL")
        need(proc.stdin.write(b"R") == 1, "ENTRY_ACK")
        proc.stdin.close()
        s_notice_data = json.loads(root_notice.get(timeout=8))
        need(s_notice_data["stage"] == "S_SUSPENDED" and s_notice_data["launch_copies_closed"] and
             s_notice_data["self_backing_verified"] and s_notice_data["root_file_id"] == image_facts["identity"] and
             s_notice_data["root_sha256"] == image_facts["sha256"] and
             s_notice_data["provider_initial_mask"] & (1 << 11), "S_NOTICE")
        pre.IMAGE = ROOT_IMAGE
        root_live = pre.facts(root)
        need(root_live["pid"] == root_birth["pid"] and root_live["created"] == root_birth["created"] and
             root_live["exited"] == "0", "ROOT_IMAGE")
        supervisor = _winapi.DuplicateHandle(root, int(s_notice_data["owner_process_handle"]), current,
                                             0x101000, False, 0)
        s_birth = birth(pre, supervisor)
        need(s_birth["pid"] == s_notice_data["pid"] and s_birth["created"] == s_notice_data["created"], "S_ORIGINAL")
        remote_root, remote_s = wintypes.HANDLE(), wintypes.HANDLE()
        for source, target, label in ((root, remote_root, "root"), (supervisor, remote_s, "S")):
            api.budget.charge("duplicate_original_" + label + "_to_issuer", read=ctypes.sizeof(target))
            api.win(api.DuplicateHandle(api.GetCurrentProcess(), source, issuer.process.value,
                                       ctypes.byref(target), 0x101000, False, 0), "duplicate to issuer")
        need(remote_root.value and remote_s.value and remote_root.value != remote_s.value, "REMOTE_HANDLE_VALUES")
        command = ("C%d %d\n" % (remote_root.value, remote_s.value)).encode("ascii")
        api.write(issuer.in_write, command)
        sent = issuer.lines(2)[1]
        need(sent["stage"] == "ISSUER_SENT" and sent["writer_closed"] and sent["process_fields_from_handles"] and
             sent["file_fields_from_root_guard"] and sent["guard_held"] and sent["test_only_authority_claims"] and
             not sent["formal_issuer_qualified"], "ISSUER_SEND")
        body = bytes.fromhex(sent["receipt_hex"])
        need(len(body) == sent["bytes"] and hashlib.sha256(body).hexdigest() == sent["sha256"], "ISSUER_BODY")
        packet = json.loads(body)
        need(packet["root_pid"] == root_birth["pid"] and packet["root_created"] == root_birth["created"] and
             packet["supervisor_pid"] == s_birth["pid"] and packet["supervisor_created"] == s_birth["created"] and
             packet["observer_pid"] == issuer.pid and int(packet["observer_created"]) == issuer.birth["created"] and
             packet["root_file_id"] == image_facts["identity"] and packet["root_sha256"] == image_facts["sha256"] and
             packet["manifest_sha256"] == root_notice_data["manifest"] and
             packet["joint_proof_sha256"] == root_notice_data["joint"], "ISSUER_DERIVATION")
        report["receipt"] = seal(EVIDENCE / "receipt.raw", body)
        report["issuer_sent"] = {k: v for k, v in sent.items() if k != "receipt_hex"}
        report["issuer_access_after_writer_close"] = guarded.rejected_opens(api, issuer.pid)
        report["cut"] = {"S_birth": s_birth, "ROOT_notice": s_notice_data,
                         "receipt_sha256": report["receipt"]["sha256"],
                         "release_bytes_written": 0, "release_writer_close_returned": False}
        json_seal(EVIDENCE / "cut.intent.json", report["cut"])
        api.budget.charge("cut_close_without_release_byte", tail=True)
        _winapi.CloseHandle(root_out)
        root_out = None
        report["cut"]["release_writer_close_returned"] = True
        report["entry_exit"] = proc.wait(timeout=15)
        report["ENTRY"] = {"birth": entry_birth, "terminal": terminal(pre, entry_original, entry_birth)}
        report["ROOT"] = {"birth": root_birth, "live_image": root_live, "terminal": terminal(pre, root, root_birth)}
        report["S"] = {"birth": s_birth, "terminal": terminal(pre, supervisor, s_birth)}
        need(_winapi.WaitForSingleObject(issuer.process.value, 0) == 258, "ISSUER_TERMINATED_EARLY")
        api.write(issuer.in_write, b"F")
        issuer.in_write.close()
        report["issuer"] = issuer.finish()
        issuer_lines = [json.loads(line) for line in bytes.fromhex(report["issuer"]["stdout_hex"]).splitlines()]
        report["issuer_final"] = issuer_lines[-1]
        report["streams"] = {name: capture.seal("chain", name) for name, capture in captures.items()}
        need(all(row["EOF"] and row["issue"] is None for row in report["streams"].values()) and
             all(row["EOF"] and row["issue"] is None for row in report["issuer"]["streams"]), "STREAM_EOF")
        entry_lines = [json.loads(line) for line in bytes(captures["ENTRY_stdout"].raw).splitlines()]
        root_lines = [json.loads(line) for line in bytes(captures["ROOT_stdout"].raw).splitlines()]
        s_lines = [json.loads(line) for line in bytes(captures["S_stdout"].raw).splitlines()]
        need(len(entry_lines) == len(root_lines) == 2 and not s_lines and
             not captures["S_stderr"].raw, "NO_S_USER_CODE_OUTPUT")
        entry_final, root_final = entry_lines[1], root_lines[1]
        report["ENTRY_final"], report["ROOT_final"] = entry_final, root_final
        need(entry_final["stage"] == "ENTRY_FINAL" and entry_final["terminal"] and
             entry_final["originals_closed"] and entry_final["resumed"] and not entry_final["stopped"] and
             root_final["stage"] == "ROOT_FINAL" and root_final["created"] and
             root_final["launch_copies_closed"] and not root_final["ack"] and not root_final["resumed"] and
             root_final["terminated"] and root_final["terminal"] and root_final["originals_closed"] and
             root_final["S_exited"] == report["S"]["terminal"]["exited"] and
             root_final["S_exit"] == report["S"]["terminal"]["exit"] == 86 and
             entry_final["root_exit"] == report["ROOT"]["terminal"]["exit"] == 81 and
             report["entry_exit"] == report["ENTRY"]["terminal"]["exit"] == 92, "FAIL_CLOSED_TERMINALS")
        need(report["issuer_final"]["guard_rechecked"] and report["issuer_final"]["provider_count"] == 11 and
             report["issuer_final"]["closed"] and report["issuer"]["exit"] == 0 and
             report["issuer_final"]["provider_final_mask"] == issuer_ready["provider_initial_mask"] and
             entry_final["provider_final_mask"] == root_notice_data["provider_initial_mask"] and
             root_final["provider_final_mask"] == s_notice_data["provider_initial_mask"], "GUARDS_HELD_THROUGH_REFUSAL")
        report["image"] = image_facts
        report["role_images"] = role_images
        for handle, facts in sources:
            api.source_end_identity(handle, facts)
        report["state"] = "PASS_MISSING_ACK_REFUSED"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
    finally:
        # A failing observation can leave the control pipes in scope. EOF gives
        # the unchanged fixture a chance to refuse while ownership stays local.
        if root_out is not None:
            _winapi.CloseHandle(root_out)
            root_out = None
        if proc is not None and proc.stdin is not None and not proc.stdin.closed:
            proc.stdin.close()
        if proc is not None and proc.poll() is None:
            json_seal(EVIDENCE / "entry.pending.json", {"state": "ORIGINAL_RETAINED", "pid": proc.pid,
                                                      "observer_pid": os.getpid()})
            print("ENTRY_ORIGINAL_RETAINED", flush=True)
            proc.wait()
        if proc is not None:
            if captures and "streams" not in report:
                report["streams"] = {}
                for name, capture in captures.items():
                    try:
                        report["streams"][name] = capture.seal("chain", name)
                    except Exception as error:
                        report["streams"][name] = {"state": "UNKNOWN", "error": type(error).__name__}
            proc._handle.Close()
            report["ENTRY_original_closed"] = True
        if supervisor is not None:
            _winapi.CloseHandle(supervisor)
            report["S_query_closed"] = True
        if root is not None:
            _winapi.CloseHandle(root)
            report["ROOT_query_closed"] = True
        for handle in launch:
            _winapi.CloseHandle(handle)
        for handle in (root_in, root_out):
            if handle is not None:
                _winapi.CloseHandle(handle)
        if reader is not None:
            reader.close(tail=True)
        if issuer_query is not None:
            issuer_query.close(tail=True)
        for handle in reversed(provider_launch):
            handle.close(tail=True)
        if issuer is not None:
            issuer.close()
            report["issuer_original_closed"] = issuer.process is None
        if ordinary is not None:
            ordinary.close(tail=True)
        if primary is not None:
            primary.close(tail=True)
        for handle, _ in reversed(sources):
            handle.close(tail=True)
        report["named_sdk_budget"] = api.budget.snapshot()
        if api.budget.live_handles or api.budget.retained:
            report["state"] = "UNKNOWN_CLEANUP"
        json_seal(EVIDENCE / "fixture.actual.json", report)
    print(report["state"], flush=True)
    return 0 if report["state"] == "PASS_MISSING_ACK_REFUSED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
