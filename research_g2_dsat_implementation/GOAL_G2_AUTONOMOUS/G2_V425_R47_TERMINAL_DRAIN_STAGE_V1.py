"""Stage a bounded terminal-only tail read for the original 28/54 candidate."""

import ast
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_V425_R47_TERMINAL_DRAIN_V1"
BASE = Path(r"D:\毕业设计\auth-lifecycle\scripts\run_dsat_poison28_supervisor_r51_bounded_read.py")
BASE_SHA = "9d075ce23d211f99c57e1aec6ee867a9692d40aa769ce086b048579c5e622942"
HELPER = '''    def drain_terminal_once(self, child):
        """Attempt one normal metered drain after the owned child is terminal."""
        if (child.process is None or not child.exited or all(self.eof.values())
                or self.stream is None or self.stream.closed or self.poisoned
                or any(state["pending"] is not None for state in self.raw_prefixes.values())
                or any(name + "_read" not in self.handles for name in self.eof)):
            return
        if self.deadline.elapsed(cleanup=True) >= READ_SECONDS:
            return
        self.drain(child)

'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw)}


def write(path, raw):
    with path.open("xb", buffering=0) as f:
        assert f.write(raw) == len(raw)
        os.fsync(f.fileno())


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def main():
    assert not OUT.exists()
    raw = BASE.read_bytes()
    assert sha(raw) == BASE_SHA
    text = raw.decode()
    text = once(text, "    def close_pipes(self):", HELPER + "    def close_pipes(self):")
    old_site = '''        output.close_pipes()
        # Query final Job counters before closing the last owned Job handle.'''
    addition = '''        if primary is not None:
            try:
                output.drain_terminal_once(child)
            except Exception as error:
                cleanup_errors.append(error_record(error, "TERMINAL_STDIO_DRAIN"))
'''
    text = once(text, old_site, addition + old_site)
    output = text.encode()
    assert output.replace(HELPER.encode(), b"", 1).replace(addition.encode(), b"", 1) == raw
    before, after = (ast.parse(body) for body in (raw, output))
    names = lambda syntax: {node.name: ast.dump(node) for node in syntax.body
                            if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    old_nodes, new_nodes = names(before), names(after)
    assert old_nodes.keys() == new_nodes.keys()
    assert {k for k in old_nodes if old_nodes[k] != new_nodes[k]} == {"OutputController", "supervise"}
    for tree in (before, after):
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "OutputController")
        cls.body = [node for node in cls.body if getattr(node, "name", "") != "drain_terminal_once"]
    assert names(before)["OutputController"] == names(after)["OutputController"]
    assert b"DRIVER_SHA = \"d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238\"" in output
    OUT.mkdir()
    trial = OUT / "run_dsat_poison28_supervisor_r51_terminal_drain.py"
    write(trial, output)
    report = {"state": "STRICT_STATIC_TERMINAL_DRAIN_CANDIDATE",
              "baseline": pin(BASE, raw), "candidate": pin(trial, output),
              "calls_in_added_path": "up to one original bounded drain invocation, subject to existing clock and budget",
              "candidate_imports": 0, "R47_formal_runs": 0, "formal_native_starts": 0,
              "R56_formal_runs": 0, "source_authority_or_default_limits_changed": 0}
    write(OUT / "stage.json", (json.dumps(report, indent=2) + "\n").encode())
    print(json.dumps({"state": report["state"], "candidate": report["candidate"]}))


if __name__ == "__main__":
    main()
