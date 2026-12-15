"""Project the fixed R812 model schedule without importing its code."""

import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code")
DRIVER = CODE / "test_dsat_runner_poison_classification_r812.py"
MANIFEST = CODE / "r812_R42_28_TEST_MANIFEST.json"
PINS = {DRIVER: "a22408e1a22562dea7e5aafd373e41f6a49e5d0dc90dd035b42776ecf4a25760",
        MANIFEST: "aaf20e86f733b2eaa7b09254bfaca86b4d23ca69ef4ebf6fc001e11b9db0219d"}


def pinned(path):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == PINS[path], path
    return raw


def named(body, kind, name):
    selected, = (node for node in body if isinstance(node, kind) and node.name == name)
    return selected


def identifier(node, owner, leaf):
    return isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == owner and node.attr == leaf


def marker(node):
    if isinstance(node, ast.Call):
        if identifier(node.func, "a", "arm"):
            action = ast.literal_eval(node.args[1])
            return "callback_arm", node.lineno, action.startswith("clock:")
        if isinstance(node.func, ast.Name) and node.func.id == "IsolatedTargetContext":
            return "nested_fixture", node.lineno, False
    if isinstance(node, ast.Assign) and any(identifier(t, "c", "clock") for t in node.targets):
        return "direct_clock", node.lineno, False
    return None


def marked(node):
    return any(marker(child) is not None for child in ast.walk(node))


def literal(node, variables):
    if isinstance(node, ast.Name):
        return variables[node.id]
    return ast.literal_eval(node)


def condition(node, variables):
    if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.And):
        return all(condition(child, variables) for child in node.values)
    if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
        return any(condition(child, variables) for child in node.values)
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        left, right = literal(node.left, variables), literal(node.comparators[0], variables)
        if isinstance(node.ops[0], ast.Eq):
            return left == right
        if isinstance(node.ops[0], ast.In):
            return left in right
    raise ValueError(f"unreviewed marker condition at {node.lineno}")


def project(statements, variables):
    found = []
    for node in statements:
        if not marked(node):
            continue
        if isinstance(node, ast.If):
            chosen = node.body if condition(node.test, variables) else node.orelse
            found.extend(project(chosen, variables))
            assert not marked(node.test)
        elif isinstance(node, (ast.Assign, ast.Expr)):
            hits = [marker(child) for child in ast.walk(node) if marker(child) is not None]
            assert len(hits) == 1, node.lineno
            found.extend(hits)
        else:
            raise ValueError(f"unreviewed marker statement at {node.lineno}")
    return found


def main():
    manifest = json.loads(pinned(MANIFEST))
    tree = ast.parse(pinned(DRIVER), filename=str(DRIVER))
    suite = named(tree.body, ast.ClassDef, "PoisonClassification28")
    variant = named(suite.body, ast.FunctionDef, "execute_variant")
    run_case = named(suite.body, ast.FunctionDef, "execute")
    context = named(tree.body, ast.ClassDef, "IsolatedTargetContext")
    enter = named(context.body, ast.FunctionDef, "enter")
    close = named(context.body, ast.FunctionDef, "exit")
    init = named(context.body, ast.FunctionDef, "__init__")
    assert sum(isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == context.name
               for node in ast.walk(tree)) == 2
    initializers = [node for node in init.body if isinstance(node, ast.Assign)
                    and any(identifier(t, "self", "clock") for t in node.targets)]
    assert len(initializers) == 1
    namespace_set = next(ast.literal_eval(node.value) for node in enter.body if isinstance(node, ast.Assign)
                         and any(isinstance(t, ast.Name) and t.id == "keys" for t in node.targets))
    installs = [target.attr for node in enter.body if isinstance(node, ast.Assign) for target in node.targets
                if isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name) and target.value.id == "m"]
    assert len(namespace_set) == len(installs) == 8 and set(namespace_set) == set(installs)
    assert any(isinstance(node, ast.For) and ast.unparse(node.iter) == "self.saved.items()" and
               any(isinstance(call, ast.Call) and ast.unparse(call.func) == "setattr" for call in ast.walk(node))
               for node in ast.walk(close))
    callback = named(named(tree.body, ast.ClassDef, "FaultSchedule").body, ast.FunctionDef, "fire")
    fired_clock = [node.lineno for node in ast.walk(callback) if isinstance(node, ast.Assign)
                   and any(identifier(t, "ctx", "clock") for t in node.targets)]
    assert len(fired_clock) == 1
    assert sum(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "assert_consumed"
               for n in ast.walk(run_case)) == 1

    rows = []
    total = Counter()
    expected_sites = {marker(node)[1] for node in ast.walk(variant) if marker(node) is not None}
    actual_sites = set()
    assert len(expected_sites) > 0
    assert [item["test_id"] for item in manifest["rows"]] == manifest["top_level_order"]
    assert len(manifest["rows"]) == 28
    for case in manifest["rows"]:
        number = int(case["test_id"][-2:])
        for item in case["variants"]:
            found = project(variant.body, {"number": number, "tag": item["tag"]})
            counts = Counter(kind for kind, _, _ in found)
            counts["clock_callback"] = sum(clock for _, _, clock in found)
            counts["fixture"] = 1 + counts["nested_fixture"]
            rows.append({"test_id": case["test_id"], "variant": item["tag"], "markers": found, "counts": dict(counts)})
            total.update(counts)
            actual_sites.update(line for _, line, _ in found)
    assert len(rows) == 54 and total["fixture"] == 55
    assert actual_sites == expected_sites, (expected_sites, actual_sites)
    result = {"schema": "g2-v874-r47-driver-r1-fixed-schedule/1", "state": "PASS_STATIC_FIXED_DRIVER_R1_PROJECTION",
              "source_sha256": {str(path): sha for path, sha in PINS.items()},
              "variant_count": len(rows), "test_count": len(manifest["rows"]), "role_starts": 0,
              "selected_bounds": {"fault_callback_arms": total["callback_arm"], "direct_test_clock_assignments": total["direct_clock"],
                      "one_shot_clock_callbacks": total["clock_callback"], "initial_clock_assignments": total["fixture"],
                      "virtual_clock_assignments": total["fixture"] + total["direct_clock"] + total["clock_callback"],
                      "target_namespace_writes_per_fixture": 2 * len(namespace_set),
                      "named_target_namespace_install_and_restore_upper": 2 * len(namespace_set) * total["fixture"],
                      "fixture_and_lock_count_upper_each": total["fixture"]},
              "clock_callback_assignment_line": fired_clock[0], "namespace_members": namespace_set, "variant_rows": rows,
              "configuration_scope": "Only the eight target module attributes installed and restored by IsolatedTargetContext. Other fixture and target object operations are outside this subtotal.",
              "formal_R47_starts": 0, "formal_native_starts": 0}
    with (HERE / "fixed_driver_r1.actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"state": result["state"], **result["selected_bounds"]}))


if __name__ == "__main__":
    main()
