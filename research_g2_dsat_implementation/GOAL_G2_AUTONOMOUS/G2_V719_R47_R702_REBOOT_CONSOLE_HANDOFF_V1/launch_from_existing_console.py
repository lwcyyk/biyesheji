"""Observe one protected R702 publication from the original elevated console."""
from pathlib import Path as _BootstrapPath
from _sha2 import sha256 as _bootstrap_sha256

_prior = _BootstrapPath(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_V468_R47_APPROVED_PREPARATION_V1\launch_from_existing_console.py")
with _prior.open("rb", buffering=0) as _stream:
    _raw = _stream.read(13402)
if len(_raw) != 13401 or _bootstrap_sha256(_raw).hexdigest() != "19f1d08128682d0fb51b67047e32d06a0a94e5baf76248c7ccfe3867bdd79ba6":
    raise ValueError("R702_PREVIOUS_LAUNCHER_CHANGED")
_marker = b"\ndef publication_matches("
_position = _raw.find(_marker)
if _position < 0 or _raw.find(_marker, _position + 1) >= 0:
    raise ValueError("R702_LAUNCHER_HELPER_BOUNDARY")
exec(compile(_raw[:_position], str(_prior), "exec"), globals())

PARENT = 11848
PARENT_BORN = 134411094075636605

PLAN = HOME / "scope.json"
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\run_dsat_poison28_supervisor_r702.py")
PUBLISHER_SHA = "f4dd28cfb39f75afb074f4304c50befe2dfecaae3d0e3d03334d50b143590a96"
PLAN_SHA = "b1b47acf06ea5cae9645811958b23542389556d9409aced25ddba61b49cae8d1"
CHILD_LOADER = (
    "import sys;from pathlib import Path;from _sha2 import sha256;"
    "p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(9718);f.close();"
    "assert len(b)==9717 and sha256(b).hexdigest()=='" + PUBLISHER_SHA + "';"
    "exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
)


def publication_matches(actual):
    target = actual.get("target", {})
    return (actual.get("state") == "PASS_PROTECTED_R702_PUBLICATION" and
            actual.get("target_path") == str(TARGET) and
            actual.get("source_sha256") == "0139646f9aad7de97bfb311f092311437cfd27e6ac0945ad1414c799d34e1fb4" and
            actual.get("target_sha256") == actual.get("source_sha256") and
            actual.get("target_create_issued") == 1 and actual.get("target_EOF") is True and
            actual.get("same_target_identity") is True and
            actual.get("same_target_original_handle") is True and target.get("bytes") == 96899 and
            target.get("path") == str(TARGET) and len(target.get("identity", "")) == 48 and
            target.get("ordinary_maximum") == 1179817 and
            target.get("descriptor_sha256") == "226a6add4c98313094c94a82945235a9c4a03bf7ba46659b746d5d199ef812b2" and
            actual.get("issue") is None and actual.get("journal_issue") is None and
            actual.get("journal_close_issue") is None and
            actual["named_budget_before_receipt"]["live_handles"] == 0)


def main():
    if (os.getppid() != PARENT or Path(sys.executable) != PYTHON or
            not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode)):
        raise RuntimeError("R702_BOUND_ADMIN_CONSOLE_REQUIRED")
    exact(PYTHON, 106328, PYTHON_SHA)
    exact(PUBLISHER, 9717, PUBLISHER_SHA)
    scope = json.loads(exact(PLAN, 1514, PLAN_SHA))
    if (Path(scope["target"]) != TARGET or scope["objects_to_create"] != 1 or
            scope["create_new_attempts_max"] != 1 or scope["publisher"]["sha256"] != PUBLISHER_SHA or
            scope["console"] != {"pid": PARENT, "created": str(PARENT_BORN), "image": str(PARENT_EXE)}):
        raise ValueError("R702_PUBLICATION_SCOPE")
    if any(path.exists() for path in (HERE / "launch.slot.json", HERE / "launch.pending.json",
            HERE / "launch.actual.json", HERE / "stdout.raw", HERE / "stderr.raw", TARGET,
            PREP_ACTUAL, HERE / "publication.journal.jsonl")):
        raise RuntimeError("R702_PUBLICATION_ALREADY_ATTEMPTED")
    win = Win()
    parent = win.open(0x101000, False, PARENT)
    win.require(parent, "open original console")
    try:
        expected_token = {"owner": OWNER, "type": 1, "elevation": 1, "appcontainer": 0}
        console = win.birth(parent)
        if (console != {"pid": PARENT, "created": str(PARENT_BORN), "exited": "0"} or
                win.wait(parent, 0) != 258 or win.image_path(parent) != PARENT_EXE or
                win.token_kind(parent) != expected_token or win.token_kind(win.current()) != expected_token):
            raise RuntimeError("R702_ORIGINAL_CONSOLE_AUTHORITY")
        slot = save_json(HERE / "launch.slot.json", {"state": "ONE_PUBLICATION_CREATE_INTENT",
            "console_identity": console, "target": str(TARGET), "publisher_sha256": PUBLISHER_SHA,
            "scope_sha256": PLAN_SHA, "create_new_max": 1, "automatic_retries": 0}, 8192)
        args = [str(PYTHON), "-I", "-S", "-B", "-X", "utf8", "-c", CHILD_LOADER, str(PUBLISHER)]
        try:
            child = subprocess.Popen(args, cwd=HOME, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, shell=False, bufsize=0)
        except OSError as error:
            save_json(HERE / "launch.actual.json", {"state": "UNKNOWN_CREATE_RETURN", "slot": slot,
                      "win32": getattr(error, "winerror", None), "automatic_retries": 0})
            return 2
        original = child._handle
        result = {"state": "UNKNOWN_NO_RETRY", "slot": slot, "formal_starts": 0, "automatic_retries": 0}
        drains = {name: {"eof": False, "issue": None} for name in ("stdout", "stderr")}
        threads = [threading.Thread(target=capture, args=(getattr(child, name), row)) for name, row in drains.items()]
        original_closed = False
        born = None
        try:
            for thread in threads:
                thread.start()
            born = win.birth(original)
            waited = win.wait(original, CREATE_TIMEOUT_MS)
            if waited == 258:
                save_json(HERE / "launch.pending.json", {"state": "ORIGINAL_HELD_PENDING_TERMINAL",
                          "slot": slot, "initial": born, "wait_return": waited, "automatic_retries": 0}, 8192)
                waited = win.wait(original, 0xffffffff)
            if waited != 0:
                raise OSError("R702_ORIGINAL_WAIT_UNKNOWN", waited)
            ended = win.birth(original)
            value = w.DWORD()
            win.require(win.exit(original, c.byref(value)), "publication original exit")
            child.returncode = int(value.value)
            result.update(original_birth=born, original_terminal=ended, exit_code=child.returncode,
                original_identity_confirmed=born["pid"] == ended["pid"] == child.pid and
                born["created"] == ended["created"] and int(ended["exited"]) > 0,
                original_console_still_live=win.wait(parent, 0) == 258)
            for thread in threads:
                thread.join(2)
            if any(thread.is_alive() for thread in threads):
                raise OSError("R702_AFTER_TERMINAL_STREAMS_UNKNOWN")
            result["streams"] = {name: {**store(HERE / (name + ".raw"), row["raw"], RAW_CAP),
                                 "EOF": row["eof"], "issue": row["issue"],
                                 "read_requested": row["read_requested"], "read_calls": row["read_calls"]}
                                 for name, row in drains.items()}
            original.Close()
            original_closed = True
            result["original_handle_closed"] = True
            if PREP_ACTUAL.is_file():
                with PREP_ACTUAL.open("rb", buffering=0) as stream:
                    body = stream.read(16385)
                if len(body) <= 16384:
                    part = json.loads(body)
                    result["publication_matched"] = publication_matches(part)
                    result["publication"] = {"bytes": len(body), "sha256": digest(body)}
            if (not (HERE / "launch.pending.json").exists() and child.returncode == 0 and
                    result["original_identity_confirmed"] and result["original_console_still_live"] and
                    result.get("publication_matched") is True and
                    all(row["EOF"] and row["issue"] is None for row in result["streams"].values())):
                result["state"] = "R702_PUBLICATION_PROCESS_TERMINAL_AND_RECEIPT_MATCHED"
        except Exception as error:
            result["issue"] = {"type": type(error).__name__, "detail": str(error)[:384]}
            result["initial_when_observed"] = born
            result["original_handle_closed"] = original_closed
            result["retained_in_operator_process"] = not original_closed
            try:
                save_json(HERE / "launch.actual.json", result)
            finally:
                if not original_closed:
                    threading.Event().wait()
            return 3
        save_json(HERE / "launch.actual.json", result)
        return 0 if result["state"] == "R702_PUBLICATION_PROCESS_TERMINAL_AND_RECEIPT_MATCHED" else 3
    finally:
        win.require(win.close(parent), "close console query reference")


if __name__ == "__main__":
    raise SystemExit(main())
