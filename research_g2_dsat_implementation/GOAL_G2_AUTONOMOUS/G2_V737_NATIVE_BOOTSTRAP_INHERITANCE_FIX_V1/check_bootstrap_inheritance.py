"""Replay the changed calls and leave the formal manager entry unexecuted."""

import ast
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
CANDIDATE = HERE / "management_host.positive_candidate_v737.py"
OLDER = Path(r"D:\G2-CC02-FormalHostCode-V1\management_host.positive_candidate_v729.py")


def require(value, issue):
    if not value:
        raise ValueError(issue)


def changed_block(raw):
    tree = ast.parse(raw)
    manager = next(fn for fn in tree.body if isinstance(fn, ast.FunctionDef) and fn.name == "run_positive_manager")
    outer = next(block for block in manager.body if isinstance(block, ast.Try))
    start = next(i for i, statement in enumerate(outer.body)
                 if isinstance(statement, ast.Assign)
                 and any(isinstance(name, ast.Name) and name.id == "attempted_bootstrap_inheritance"
                         for name in statement.targets))
    statements = outer.body[start:start + 2]
    require(isinstance(statements[1], ast.Try) and bool(statements[1].finalbody), "FIXTURE_INHERITANCE_BLOCK")
    return compile(ast.Module(body=statements, type_ignores=[]), str(CANDIDATE), "exec")


class ApiModel:
    def __init__(self, failure):
        self.failure = failure
        self.events = []
        self.flags = {10: 0, 20: 0}
        self.budget = SimpleNamespace(charge=self.charge, retained=[])

    def charge(self, name, **kwargs):
        self.events.append([name, kwargs])

    def win(self, ok, issue):
        if not ok:
            raise ValueError(issue)

    def inherited(self, handle):
        self.events.append(["arm", handle.value])
        if self.failure == "second_arm" and handle.value == 20:
            raise ValueError("MODEL_SECOND_ARM")
        self.flags[handle.value] = 1

    def GetHandleInformation(self, handle, result):
        self.events.append(["readback", handle])
        result._obj.value = self.flags[handle] if self.failure != "second_readback" or handle != 20 else 0
        return True

    def SetHandleInformation(self, handle, mask, flags):
        self.events.append(["clear", handle])
        require(mask == 1 and flags == 0, "FIXTURE_INHERITANCE_RESET")
        if self.failure == "first_clear" and handle == 10:
            return False
        self.flags[handle] = 0
        return True

    def create_process(self, image, args, inherited, stdin, stdout, stderr, *, appcontainer):
        self.events.append(["create", [item.value for item in inherited]])
        require(not appcontainer and all(self.flags[handle] == 1 for handle in self.flags), "FIXTURE_CREATE_ARMED")
        if self.failure == "create":
            raise ValueError("MODEL_CREATION_FAILED")
        return "process", "thread", 9000


def run(block, mode):
    api = ApiModel(mode)
    pair = [SimpleNamespace(value=10), SimpleNamespace(value=20)]
    scope = {"api": api, "kernel": api, "boot_originals": pair, "inherited": pair, "ctypes": ctypes,
             "wintypes": wintypes, "require": require, "created": False, "launch_copies": [],
             "authority_process_copy": "authority", "PYTHON": "model", "arguments": (),
             "stdin": None, "stdout_writer": None, "stderr_writer": None}
    issue = None
    try:
        exec(block, scope)
    except ValueError as error:
        issue = str(error)
    return {"created": scope["created"], "issue": issue, "events": api.events,
            "retained": [item.value for item in api.budget.retained], "final_flags": api.flags}


if __name__ == "__main__":
    raw = CANDIDATE.read_bytes()
    ancestor = OLDER.read_bytes()
    assert sha256(ancestor).hexdigest() == "bd91fb6ccb8d86f54ce68f4a7636f33482677054eac392f1149d67acd50eb151"
    block = changed_block(raw)
    outcomes = {key: run(block, key) for key in ("normal", "second_arm", "second_readback", "create", "first_clear")}
    expected = {"normal": None, "second_arm": "MODEL_SECOND_ARM",
                "second_readback": "MANAGEMENT_BOOTSTRAP_ORIGINAL_INHERITANCE",
                "create": "MODEL_CREATION_FAILED", "first_clear": "MANAGEMENT_BOOTSTRAP_INHERITANCE_CLEAR_UNKNOWN"}
    for key, result in outcomes.items():
        assert result["issue"] == expected[key]
        assert result["created"] == (key in {"normal", "first_clear"})
        assert [event[1] for event in result["events"] if event[0] == "clear"] == [10, 20]
        assert result["retained"] == ([10] if key == "first_clear" else [])
        assert result["final_flags"] == {10: (1 if key == "first_clear" else 0), 20: 0}
        assert sum(event[0] == "create" for event in result["events"]) == (key not in {"second_arm", "second_readback"})
    print(json.dumps({"state": "PASS_CHANGED_BLOCK_MODELS_ONLY", "outcomes": outcomes}, indent=2))
