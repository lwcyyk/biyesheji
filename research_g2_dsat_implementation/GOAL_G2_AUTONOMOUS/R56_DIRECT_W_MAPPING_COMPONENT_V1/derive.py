"""Derive a W-only non-formal mapping fixture from recorded components."""
import ast
import hashlib
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent

def get(relative, digest):
    data = (goal / relative).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    return data.decode("utf-8")

def once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new, 1)

child = get("R56_DIRECT_LOADER_MAPPING_COMPONENT_V1/child_loader.py", "4eccdcb304c972b677ecf7103147e41d3721ba59e45b80919f2b1c78c895277a")
child = once(child, "import _sha2\n", "import _sha2\nimport ast\n")
child = once(child, '"R56_DIRECT_REBIND_COMPONENT_V1/targeted_validator.py", 78027, "57c654d2b9112bf3b5cd997ffafbb90c212c83deb07deabde54f95ce0e993b39"', '"R56_DIRECT_REBIND_COMPONENT_V2/targeted_validator.py", 78208, "249deed5d325acf40d5ea464001c1fdb11e5af03afb88bf7ae910bd864fca64e"')
child = once(child, '\n}\nassert len(sys.argv)', '\n    "driver_guard": ("R56_DRIVER_IMPORT_GUARD_COMPONENT_V1/driver_import_guard.py", 1214, "7d97248e161ecb7eb7f3085571553855fee6d02961b33a44b3c1501fce1461bb"),\n    "DRIVER": (r"D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PROJECT_INPUTS_V1\\tests\\test_dsat_runner_poison_classification.py", 59734, "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238")\n}\nassert len(sys.argv)')
child = once(child, 'sys.argv[1] in ("ROOT", "H", "L")', 'sys.argv[1] == "W"')
child = once(child, '"file_bridge_v2", "direct_sdk", role]', '"file_bridge_v2", "direct_sdk", "driver_guard", "DRIVER", "L"]')
child = once(child, 'sdk = load("direct_sdk", "direct_sdk")\ntarget = load("_r56_probe_" + role, role)', 'sdk = load("direct_sdk", "direct_sdk")\ndriver_guard = load("driver_guard", "driver_guard")\ntarget = load("_r56_probe_" + role, "L")')
child = once(child, '"root": (abi, directory, files, sdk)}', '"root": (abi, directory, files, sdk), "driver_guard": driver_guard}')
child = once(child, 'if role in ("H", "L"):', 'if role == "W":')
child = once(child, 'assert "ctypes" not in sys.modules\n', '''driver = types.ModuleType("_r56_frozen_driver")
driver.__file__ = str(GOAL / specs["DRIVER"][0])
guard = driver_guard.DriverImportGuard(source["DRIVER"])
driver.__dict__["__builtins__"] = guard.make_builtins()
exec(compile(source["DRIVER"], driver.__file__, "exec", dont_inherit=True), driver.__dict__)
driver_tree = ast.parse(source["DRIVER"])
driver_main = next(node for node in driver_tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
imports = [node for node in driver_main.body if isinstance(node, (ast.Import, ast.ImportFrom))]
exec(compile(ast.Module(body=imports, type_ignores=[]), "<driver-main-imports-only>", "exec"),
     {"__builtins__": guard.make_builtins()})
assert guard.hits == 1 and "ctypes" not in sys.modules
probe.update(driver_guard_hits=guard.hits, driver_main_called=False)
''')
child = once(child, 'ordinary unprotected local sources; pre/post hash is not continuous custody or mapped-image proof', 'W import-only fixture; source custody before initialization and formal work remain unproved')
ast.parse(child)
(here / "child_loader.py").write_text(child, encoding="utf-8", newline="\n")

parent = get("R56_DIRECT_LOADER_MAPPING_COMPONENT_V1/parent.py", "c2f1ed491ac686fef67f17f1a4268480353f81d83a41f5d227e5d90d214573d2")
component = get("R56_DIRECT_LOADER_MAPPING_COMPONENT_V1/component.py", "9ea5aeb96c56249b8988612601c985716f40eab3bf9792698b10baf0bf78f7a1")
parent = once(parent, 'for role in ("ROOT", "H", "L"):', 'for role in ("W",):')
parent = once(parent, 'assert len(children) == 3', 'assert len(children) == 1')
parent = once(parent, 'ordinary parent, protected system/runtime files and unprotected ABI candidate; no preexisting-writer exclusion or formal entry', 'ordinary keeper and W import-only fixture; unprotected ABI and no preexisting-writer exclusion or formal entry')
ast.parse(parent)
(here / "parent.py").write_text(parent, encoding="utf-8", newline="\n")

component = once(component, 'len(parent.get("children", {})) == 3', 'set(parent.get("children", {})) == {"W"}')
component = once(component, 'one ordinary keeper and three non-formal probes; loader ABI candidate is not protected', 'one ordinary keeper and W import-only fixture; loader ABI candidate is not protected')
ast.parse(component)
(here / "component.py").write_text(component, encoding="utf-8", newline="\n")
print("DERIVED_STATIC_AST_PASS")
