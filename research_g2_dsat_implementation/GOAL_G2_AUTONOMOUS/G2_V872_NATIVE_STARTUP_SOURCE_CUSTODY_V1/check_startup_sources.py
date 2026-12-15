"""Hold the selected Native bootstrap source originals without executing role code."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from types import ModuleType


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PHYSICAL = ("path", "identity", "bytes", "sha256", "owner", "ordinary_maximum", "descriptor_sha256")
OWNERS = {"S-1-5-32-544", "S-1-5-18", "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464"}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def exact(row):
    raw = Path(row["path"]).read_bytes()
    need(len(raw) == row["bytes"] and digest(raw) == row["sha256"], "PREDECESSOR_SOURCE_PIN")
    return json.loads(raw)


def roster():
    raw = (ROOT / "G2_V871_PARTIAL_LEDGER_V1.json").read_bytes()
    need(digest(raw) == "dd068c489b2967d9cac5cf5c6c547c65f44fd07b599773a4cf2fff57a6deebcb", "V871_LEDGER")
    basis = json.loads(raw)["acceptance"]
    selected = exact(exact(basis)["native"]["protected_source_route"])
    prior = exact(exact(selected["predecessor"])["original_route"])
    route = prior["native_route"]
    roles = route["source_roles"] | selected["native_route"]["source_roles"]
    need(len(roles) == 24 and selected["dispatch_enabled"] is False, "V872_ROLE_SET")
    need(all(roles[key][field] == row[field] for key, row in route["authority_code"]["selected"].items()
             for field in PHYSICAL), "V872_AUTHORITY_PHYSICAL_ROWS")
    need(all(val is None for val in selected["formal_approved_resources"].values()), "V872_FORMAL_VALUES")
    bootstrap = selected["catalogue"]["positive_bootstrap_originals"]
    need(all(roles[key] == bootstrap[key] for key in ("PositiveManager", "PositiveDriver")), "V872_BOOTSTRAP_ROWS")
    runtime = {Path(row["path"]).name: row for row in prior["catalogue"]["runtime_sources"]}
    roles.update(Observer=selected["catalogue"]["retained_observer"], PythonInterpreter=runtime["python.exe"],
                 WindowsHostSDK=runtime["cc02_windows_host_1a8397bec67994ad.py"])
    need(len({row["path"].casefold() for row in roles.values()}) == len({row["identity"] for row in roles.values()}) == 27,
         "V872_SOURCE_ALIAS")
    return basis, roles, route["authority_code"]["parent_ref"], route["source_roles"]["PositiveManager"]["identity"]


def support_api():
    path = ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
    raw = path.read_bytes()
    need(len(raw) == 15435 and digest(raw) == "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df",
         "V872_READONLY_SDK_SUPPORT")
    support = ModuleType("_g2_v872_startup_source_sdk")
    support.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True), support.__dict__)
    sdk, _ = support.sdk_api()
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=2048, work_read_bytes=4 * 1024 * 1024)
    limits["R3"]["handles"] = 64
    return support, sdk, sdk.Win32(sdk.new_budget(limits))


def require_identity(api, handle, path, row):
    actual = api.identity(handle, path, require_unique_link=True)
    need((actual["identity"], actual["bytes"]) == (row["identity"], row["bytes"]), "V872_FILE_ID_LENGTH")
    return actual


def permission(api, handle, token, row):
    desc = api.descriptor(handle)
    mask = api.allowed_mask(desc["raw"], token)
    need(desc["owner"] in OWNERS and not mask & 0xD0156, "V872_ORDINARY_ACCESS")
    observed = {"owner": desc["owner"], "ordinary_maximum": mask, "descriptor_sha256": desc["sha256"]}
    if "descriptor_sha256" in row:
        need(desc["protected"] and all(row[k] == v for k, v in observed.items()), "V872_PREBOUND_DESCRIPTOR")
    return observed | {"descriptor_protected": desc["protected"]}


def difference(before, after):
    return {key: after[key] - before[key] for key in ("calls", "read_requests", "write_requests")}


def main():
    basis, roles, parent_ref, stale_identity = roster()
    support, sdk, api = support_api()
    files, held, parents = [], [], []
    result = {"schema": "g2-v872-native-startup-source-custody/1", "state": "UNKNOWN_NO_RETRY",
              "predecessor": basis, "formal_native_starts": 0, "protected_writes": 0, "credential_reads": 0}
    pending = None
    requests = 0
    try:
        with support.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as scope:
            result["actor"] = actor
            manager = roles["PositiveManager"]
            path = Path(manager["path"])
            control_before = api.budget.snapshot()
            with api.open(path, 0x80020080, share=1) as handle:
                try:
                    require_identity(api, handle, path, manager | {"identity": stale_identity})
                except ValueError as error:
                    need(str(error) == "V872_FILE_ID_LENGTH", "V872_CONTROL_ISSUE")
                else:
                    raise ValueError("V872_STALE_ID_ACCEPTED")
            result["stale_manager_control"] = {"body_requests": 0, "state": "REFUSED_BEFORE_BODY_READ",
                                               "meter": difference(control_before, api.budget.snapshot())}
            before = api.budget.snapshot()
            for parent in sorted({Path(row["path"]).parent for row in roles.values()}):
                pending = str(parent)
                handle = scope.enter_context(api.open(parent, 0x120081, directory=True, share=3))
                identity = api.identity(handle, parent, directory=True)
                reference = parent_ref if parent == Path(parent_ref["path"]) else {}
                need(not reference or identity["identity"] == reference["identity"], "V872_PREBOUND_PARENT")
                parents.append((handle, parent, identity, permission(api, handle, ordinary, reference)))
            for role, row in roles.items():
                path = Path(row["path"])
                pending = str(path)
                handle = scope.enter_context(api.open(path, 0x80020080, share=1))
                identity = require_identity(api, handle, path, row)
                protection = permission(api, handle, ordinary, row)
                need(0 < row["bytes"] <= 262144, "V872_SOURCE_WIDTH")
                body = api.read(handle, row["bytes"])
                requests += row["bytes"]
                eof = api.read(handle, 1)
                requests += 1
                need(len(body) == row["bytes"] and eof == b"" and digest(body) == row["sha256"], "V872_SOURCE_EOF_SHA")
                api.source_end_identity(handle, identity)
                if path.suffix == ".py":
                    compile(body, str(path), "exec", dont_inherit=True)
                del body
                held.append((handle, identity))
                files.append({"role": role, "path": str(path), **identity, **protection, "sha256": row["sha256"], "eof": True})
            pending = None
            need(len(held) == 27 and all(not handle.closed for handle, _ in held), "V872_SAME_SOURCE_WINDOW")
            result["simultaneous_handles"] = api.budget.live_handles
            for handle, identity in held:
                api.source_end_identity(handle, identity)
            for handle, path, identity, desc in parents:
                need(api.identity(handle, path, directory=True)["identity"] == identity["identity"], "V872_PARENT_CHANGED")
                need(permission(api, handle, ordinary, {}) == desc, "V872_PARENT_PROTECTION_CHANGED")
            result["selected_window_meter"] = difference(before, api.budget.snapshot())
        need(api.budget.live_handles == 0 and not api.budget.retained, "V872_CLOSE_STATE")
        result["state"] = "PASS_NATIVE_27_PROTECTED_STARTUP_SOURCES_CURRENT_WINDOW"
    except (ValueError, OSError, SyntaxError) as error:
        result.update(issue=str(error)[:240], pending=pending)
    result.update(files=files, body_eof_requested_bytes=requests, meter=api.budget.snapshot(),
                  named_parents=len(parents), bootstrap_note="Diagnostic SDK boot read and implicit mapped runtime are outside the selected window meter.")
    with (HERE / "startup_source_custody.actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k in ("state", "issue", "pending", "simultaneous_handles",
                                                            "selected_window_meter", "body_eof_requested_bytes", "meter")},
                     ensure_ascii=False))
    return 0 if result["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
