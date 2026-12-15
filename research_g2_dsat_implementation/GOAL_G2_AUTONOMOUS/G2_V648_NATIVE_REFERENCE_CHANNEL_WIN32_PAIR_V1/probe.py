"""Exercise both reference endpoints on an ordinary self-owned named pipe."""

from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import threading
from types import SimpleNamespace as N


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V645 = BASE / "G2_V645_NATIVE_AUTHORITY_REFERENCE_CHANNEL_V1" / "authority_reference_channel.py"
V646 = BASE / "G2_V646_NATIVE_AUTHORITY_PIPE_WINDOWS_CONTROL_V1" / "probe.py"
V647 = BASE / "G2_V647_NATIVE_AUTHORITY_REFERENCE_SERVER_V1" / "authority_reference_server.py"
SDK_HELPER = BASE / "G2_V637_NATIVE_CONTROL_PIPE_READ_ACCESS_V1" / "probe.py"


def require(value, issue):
    if not value:
        raise ValueError(issue)


def ref(path, body):
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}


def load(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, "FIXTURE_SOURCE_CHANGED")
    env = {"__file__": str(path), "__name__": "_v648_owned_pipe_fixture"}
    exec(compile(raw, str(path), "exec"), env)
    return env, ref(path, raw)


class MeasuredPipe:
    def __init__(self, api):
        self.api = api
        self.reads, self.writes = [], []

    def __getattr__(self, name):
        return getattr(self.api, name)

    def read(self, handle, width):
        result = self.api.read(handle, width)
        self.reads.append({"requested": width, "returned": len(result)})
        return result

    def write(self, handle, body):
        self.api.write(handle, body)
        self.writes.append({"bytes": len(body), "sha256": sha256(body).hexdigest()})


def fixture_transport(kind, sdk, api, pipe, owner, birth, check_mode, *, server_end):
    """Borrow only the framing methods for the self-owned ordinary test endpoints."""
    transport = N(sdk=sdk, api=api, pipe=pipe, authority=owner, birth=birth,
                  maximum_request=2048, maximum_response=2048, maximum_polls=512,
                  interval_ns=500_000, phase="manifest_ref", sequence=0)
    for name in ("check_time", "read_exact", "exchange", "manifest_ref", "commit_refs", "start_decision"):
        setattr(transport, name, getattr(kind, name).__get__(transport))

    def verify_ordinary_endpoint():
        peer = wintypes.DWORD()
        query = api.GetNamedPipeClientProcessId if server_end else api.GetNamedPipeServerProcessId
        api.budget.charge("fixture_reference_peer_pid", read=4)
        api.win(query(pipe.value, ctypes.byref(peer)), "ordinary fixture peer")
        require(peer.value == os.getpid() == birth["pid"], "FIXTURE_PEER_NOT_SELF")
        current = api.fingerprint(owner, expected_pid=peer.value)
        require(current == birth and not current["exited"] and check_mode(api, pipe) & 3 == 1,
                "FIXTURE_PEER_OR_MODE_CHANGED")

    transport.verify_endpoint = verify_ordinary_endpoint
    return transport


def case(sdk, api, helpers, client_type, server_type, owner, birth, wrong_challenge):
    directory = HERE / "MEMORY_ONLY"
    require(not directory.exists(), "UNEXPECTED_FIXTURE_DOCUMENTS")
    issuer = {"pid": 81, "created": 33001}
    entry = {"pid": 82, "created": 33002}

    def reference(leaf, identity, digest):
        return {"path": str(directory / leaf), "identity": identity * 48, "sha256": digest * 64, "bytes": 512}

    manifest = reference("manifest.json", "1", "a")
    receipt = reference("issuer_birth_receipt.json", "2", "b")
    plan = reference("execution_plan.json", "3", "c")
    commit = reference("issuer_commit.json", "4", "d")
    approval = reference("independent_start_approval.json", "5", "e")
    event = {"event": "COMMIT_OBSERVED", "entry_resumes": 0, "commit_sha256": commit["sha256"], "challenge": "f" * 64}
    stages, provided, failed = [], [], []
    release = threading.Event()

    def manifest_ref(deadline):
        provided.append("manifest")
        return manifest

    def commit_refs(current_manifest, current_receipt, deadline):
        require(current_manifest == manifest and current_receipt == receipt, "FIXTURE_REFERENCE_JOIN")
        provided.append("commit")
        return plan, commit

    def observed_commit(deadline):
        provided.append("observed_commit")
        return event

    def start_decision(actual, deadline):
        require(actual == event, "FIXTURE_STALE_EVENT_PASSED")
        provided.append("start_decision")
        return approval, {"schema": "g2-live-issuer-independent-start/1", "decision": "APPROVE",
                          "post_commit_challenge": actual["challenge"], "commit_sha256": actual["commit_sha256"]}

    with ExitStack() as held:
        server_pipe, client_pipe = helpers["own_pipe"](held, sdk, api)
        helpers["set_nowait"](api, client_pipe)
        c_api, s_api = MeasuredPipe(api), MeasuredPipe(api)
        mode = helpers["pipe_mode"]
        if birth["in_job"]:
            try:
                client_type(sdk, c_api, client_pipe, owner, birth, maximum_request=2048,
                            maximum_response=2048, maximum_polls=512, interval_ns=500_000)
            except ValueError as error:
                require(str(error) == "AUTHORITY_REFERENCE_QUALIFIED_BIRTH_REQUIRED", "FORMAL_GATE_ISSUE")
            else:
                raise ValueError("ORDINARY_JOB_MUST_NOT_QUALIFY")
        client = fixture_transport(client_type, sdk, c_api, client_pipe, owner, birth, mode, server_end=False)
        transport = fixture_transport(client_type, sdk, s_api, server_pipe, owner, birth, mode, server_end=True)
        records = N(manifest_ref=manifest_ref, commit_refs=commit_refs,
                    observed_commit=observed_commit, start_decision=start_decision)
        server = server_type(transport, records, directory, issuer, entry)
        server.verify_observer = transport.verify_endpoint
        deadline = min(api.budget.work_until_ns, sdk.moment_ns() + 2_000_000_000)

        def serve():
            try:
                for _ in range(3):
                    server.serve_next(deadline)
                require(release.wait(2.0), "FIXTURE_CLIENT_DID_NOT_RELEASE")
            except Exception as error:
                failed.append(str(error))
            finally:
                server_pipe.close(tail=True)

        worker = threading.Thread(target=serve)
        worker.start()
        client_issue = None
        try:
            require(client.manifest_ref(issuer, entry, deadline) == manifest, "FIXTURE_MANIFEST_REFERENCE")
            stages.append("manifest")
            require(client.commit_refs(manifest, receipt, deadline) == (plan, commit), "FIXTURE_COMMIT_REFERENCES")
            stages.append("commit")
            offered = dict(event, challenge="9" * 64) if wrong_challenge else event
            ref_, body = client.start_decision(offered, deadline)
            require(ref_ == approval and body["decision"] == "APPROVE", "FIXTURE_DECISION_REFERENCE")
            stages.append("start")
        except Exception as error:
            client_issue = {"type": type(error).__name__, "win32": getattr(error, "winerror", None), "issue": str(error)}
        finally:
            release.set()
            worker.join()
        available = wintypes.DWORD()
        api.budget.charge("fixture_reference_eof", read=4, tail=True)
        still_open = api.PeekNamedPipe(client_pipe.value, None, 0, None, ctypes.byref(available), None)
        end_error = 0 if still_open else ctypes.get_last_error()
        require(end_error == 109 and available.value == 0, "FIXTURE_REFERENCE_EOF")
        if wrong_challenge:
            require(stages == ["manifest", "commit"] and client_issue is not None
                    and failed == ["REFERENCE_SERVER_INDEPENDENT_COMMIT_REQUIRED"]
                    and "start_decision" not in provided and len(s_api.writes) == 2, "FIXTURE_WRONG_CHALLENGE")
        else:
            require(stages == ["manifest", "commit", "start"] and not failed and not client_issue,
                    "FIXTURE_BILATERAL_SUCCESS")
    require(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_PIPE_HANDLES_REMAIN")
    return {"delivered": stages, "provider_calls": provided, "client_issue": client_issue,
            "server_issues": failed, "client_reads": c_api.reads, "client_writes": c_api.writes,
            "server_reads": s_api.reads, "server_writes": s_api.writes, "EOF_win32": end_error,
            "open_owned_handles_after": 0}


def main():
    output = HERE / "bilateral_windows.actual.json"
    require(not output.exists(), "FIXTURE_RECEIPT_ALREADY_PRESENT")
    c, c_ref = load(V645, "287b4cd319582076d7b7ec1bc166f31362602334b9a1f0698748d7912c317ebe")
    helpers, p_ref = load(V646, "381f40362fe6307cf0c546a4b4d91f6f9d813a62afc8d429eb815cbbacdac37d")
    s, s_ref = load(V647, "9b5ef02e88d92c6109369405d3a9719fe510f15c509603826134a8740fa3eb6e")
    h, _ = load(SDK_HELPER, "3ce1c9dc000a74fb8ea2f5940623e4c13deff6b70eb9ecd91cb71d64269bbf60")
    sdk, sdk_ref = h["actual_sdk"]()
    api = sdk.Win32(sdk.new_budget(sdk.default_limits()))
    owner = N(value=api.GetCurrentProcess())
    token = api.token(owner)
    require(token["type"] == 1 and token["elevated"] == 0, "ORDINARY_FIXTURE_PRIMARY")
    birth = api.fingerprint(owner, expected_pid=os.getpid())
    args = (sdk, api, helpers, c["AuthorityReferenceChannel"], s["AuthorityReferenceServer"], owner, birth)
    normal, negative = case(*args, False), case(*args, True)
    receipt = {
        "schema": "g2-v648-win32-bilateral-reference-exchange-fixture/1",
        "state": "WIN32_BILATERAL_REFERENCE_PHASES_AND_STALE_CHALLENGE_OBSERVED",
        "client": c_ref, "server": s_ref, "pipe_fixture_helper": p_ref, "SDK": sdk_ref,
        "fixture": ref(Path(__file__), Path(__file__).read_bytes()), "ordinary_actual_birth": birth,
        "positive": normal, "wrong_challenge": negative, "meter_before_report": api.budget.snapshot(),
        "actual_formal_authority_bound": False, "protected_writes": 0,
        "formal_native_starts": 0, "formal_native_remaining": 1, "qualified_for_dispatch": False,
    }
    record = (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with output.open("xb") as stream:
        require(stream.write(record) == len(record), "FIXTURE_SHORT_WRITE_RECEIPT")
    print(json.dumps(ref(output, record), ensure_ascii=False))


if __name__ == "__main__":
    main()
