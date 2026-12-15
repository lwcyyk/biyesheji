"""Stage the bounded descendant handoff beside V743's three suspended creates."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "G2_V743_R56_SHARED_ADMISSION_SUCCESSOR_BUILD_V1"
OLD_LEAF = "G2_R56_DIRECT_SOURCE_V743"
NEW_LEAF = "G2_R56_DIRECT_SOURCE_V746"
IMAGE_CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")


def need(ok, label):
    if not ok:
        raise ValueError(label)


def digest(body):
    return sha256(body).hexdigest()


def swap(text, before, after):
    need(text.count(before) == 1, "V746_WIRING_ANCHOR")
    return text.replace(before, after, 1)


def patch_role(text, parent, child, stdio):
    opening_indent = "        " if parent == "ROOT" else "    "
    if parent == "ROOT":
        original = f"{opening_indent}inherited = (ctypes.c_void_p * 3)({stdio})\n"
        identity = '            state["launcher_identity"] = child\n'
        close_at = '        native.close(stdout_w); native.close(stderr_w)\n'
        identity_key = 'state["launcher_identity"]'
    elif parent == "H":
        original = f"{opening_indent}inherited = (ctypes.c_void_p * 3)({stdio})\n"
        identity = '        state["launcher_identity"] = native.identity(state["process"])\n'
        close_at = '        for handle in (stdin_r, stdin_w, stdout_w, stderr_w):\n'
        identity_key = 'state["launcher_identity"]'
    else:
        original = f"{opening_indent}inherited = (ctypes.c_void_p * 3)({stdio})\n"
        identity = '        native.in_job(state["process"], job)\n'
        close_at = '        for handle in (stdin_r, stdout_w, stderr_w):\n'
        identity_key = 'state["child"]'
    check = "need" if parent == "ROOT" else "require"
    start = f'''control = _DIRECT_COMPONENTS.get("descendant_control")
{check}(control is not None or "shared_runtime_catalogue" not in _DIRECT_COMPONENTS,
        "R56_DESCENDANT_CONTROL_REQUIRED")
original_stdio = ({stdio})
edge = None
if control is not None:
    edge = _DIRECT_COMPONENTS["descendant_startup"].PreparedDescendant(control, native, "{parent}", "{child}", original_stdio)
    state["unused_child_ends"] = (*state.get("unused_child_ends", ()), *edge.readers)
handle_vector = original_stdio if edge is None else edge.inherited
inherited = (ctypes.c_void_p * len(handle_vector))(*handle_vector)
'''
    text = swap(text, original, "".join(opening_indent + row + "\n" for row in start.splitlines()))
    command = 'command = ctypes.create_unicode_buffer(subprocess.list2cmdline(argv))\n'
    indent = "            " if parent == "ROOT" else "        "
    text = swap(text, indent + command, indent + "if edge is not None:\n" + indent + "    argv = edge.add_role_arguments(argv)\n" + indent + command)
    bind_indent = "            " if parent == "ROOT" else "        "
    binding = bind_indent + f'if edge is not None:\n{bind_indent}    state["descendant_grant"] = edge.bind_suspended_original(state["process"], {identity_key})\n'
    text = swap(text, identity, identity + binding)
    # Keep normal parent closes separate from the trusted remote offer.
    text = swap(text, close_at, '        if edge is not None:\n            for reader in edge.readers:\n                native.close(reader)\n' + close_at)
    return text


def specs(text):
    tree = ast.parse(text)
    node = next(x for x in tree.body if isinstance(x, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "_SPECS" for t in x.targets))
    return ast.literal_eval(node.value)


def patch_loader(text, assets):
    existing = specs(text)
    book = {key: (leaf, len(assets[leaf]), digest(assets[leaf])) for key, (leaf, _, _) in existing.items()}
    leaf = "descendant_startup.py"
    book["descendant_startup"] = (leaf, len(assets[leaf]), digest(assets[leaf]))
    text, matches = re.subn(r"^_SPECS = .*$", "_SPECS = " + repr(book), text, flags=re.M)
    need(matches == 1, "V746_SPEC_REWIRING")
    text = swap(text, 'def prepare(role, *, shared_binding=None):\n',
                'def prepare(role, *, shared_binding=None, descendant_control=None, role_arguments=None, resolve_shared_edge=None):\n')
    at = '    target = _load_code("_r56_target_" + role, _ROLE_SOURCE[role], charge)\n'
    text = swap(text, at, '''    descendant = _load_code("descendant_startup", "descendant_startup", charge)
    if role_arguments is not None:
        window, role_arguments = descendant.split_child_arguments(role_arguments)
        if window is not None:
            if shared_binding is not None or descendant_control is not None or not callable(resolve_shared_edge):
                raise RuntimeError("R56_DESCENDANT_RESOLVER_REQUIRED")
            shared_binding, descendant_control = resolve_shared_edge(role, window, abi)
''' + at)
    at = '    if shared_binding is not None:\n'
    text = swap(text, at, '''    target._prepared_role_arguments = role_arguments
    target._DIRECT_COMPONENTS["descendant_startup"] = descendant
    if descendant_control is not None:
        target._DIRECT_COMPONENTS["descendant_control"] = descendant_control
''' + at)
    text = swap(text, 'def main(argv, *, shared_binding=None):\n',
                'def main(argv, *, shared_binding=None, descendant_control=None, resolve_shared_edge=None):\n')
    return swap(text, '''    if shared_binding is None:
        raise RuntimeError("R56_PROTECTED_SHARED_STARTUP_REQUIRED")
    target, _charge = prepare(argv[1], shared_binding=shared_binding)
    return target.main(argv[2:])
''', '''    target, _charge = prepare(argv[1], shared_binding=shared_binding, descendant_control=descendant_control,
                              role_arguments=argv[2:], resolve_shared_edge=resolve_shared_edge)
    if "shared_runtime_catalogue" not in target._DIRECT_COMPONENTS:
        raise RuntimeError("R56_PROTECTED_SHARED_STARTUP_REQUIRED")
    if argv[1] != "W" and "descendant_control" not in target._DIRECT_COMPONENTS:
        raise RuntimeError("R56_DESCENDANT_CONTROL_REQUIRED")
    return target.main(target._prepared_role_arguments)
''')


def build():
    source_set = json.loads((BASE / "candidate_source_set.json").read_bytes())
    need(source_set["state"] == "V743_EXACT_CANDIDATE_SOURCE_SET_ONLY" and not source_set["formal_loader_enabled"],
         "V746_V743_CANDIDATE_SCOPE")
    assets = {}
    for row in source_set["leaves"]:
        file = Path(row["path"])
        raw = file.read_bytes()
        need(len(raw) == row["bytes"] and digest(raw) == row["sha256"], "V746_V743_EXACT_FILE")
        assets[file.name] = raw
    parents = {"root_provider.py": ("ROOT", "H", "digest_reader.value, stdout_w, stderr_w"),
               "trusted_h.py": ("H", "L", "stdin_r, stdout_w, stderr_w"),
               "targeted_validator.py": ("L", "W", "stdin_r, stdout_w, stderr_w")}
    prior_validator = digest(assets["targeted_validator.py"])
    for leaf, (parent, child, stdio) in parents.items():
        text = patch_role(assets[leaf].decode("utf-8").replace(OLD_LEAF, NEW_LEAF), parent, child, stdio)
        if parent != "ROOT":
            line = re.search(r"^DIRECT_COMPONENT_PATHS = .+", text, re.M)
            need(line is not None, "V746_COMPONENT_PATH_DISPATCH")
            text = text[:line.end()] + " | {R56_ROOT + '\\\\descendant_startup.py'}" + text[line.end():]
        assets[leaf] = text.encode("utf-8")
    assets["trusted_h.py"] = swap(assets["trusted_h.py"].decode("utf-8"), prior_validator,
                                  digest(assets["targeted_validator.py"])).encode("utf-8")
    assets["descendant_startup.py"] = (HERE / "descendant_startup.py").read_bytes()
    original_loader = assets["direct_loader.py"].decode("utf-8").replace(OLD_LEAF, NEW_LEAF)
    assets["direct_loader.py"] = patch_loader(original_loader, assets).encode("utf-8")
    need(b"_QUALIFIED_LOADER_READY = False" in assets["direct_loader.py"], "V746_FORMAL_GATE_CHANGED")
    out = HERE / "STAGED"
    out.mkdir()
    rows = []
    for leaf, content in sorted(assets.items()):
        path = out / leaf
        if leaf.endswith(".py"):
            compile(content, str(path), "exec")
            need(OLD_LEAF.encode("ascii") not in content, "V746_OLD_PROTECTED_PATH")
        with path.open("xb") as stream:
            need(stream.write(content) == len(content), "V746_CANDIDATE_SHORT_WRITE")
        rows.append({"path": str(path), "future_path": str(IMAGE_CODE / NEW_LEAF / leaf),
                     "bytes": len(content), "sha256": digest(content)})
    with (HERE / "candidate_source_set.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump({"state": "V746_SUSPENDED_DESCENDANT_STAGED_ONLY", "protected_writes": 0, "formal_R56_starts": 0,
                   "formal_loader_enabled": False, "files": rows}, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"files": len(rows), "bytes": sum(row["bytes"] for row in rows)}))


if __name__ == "__main__":
    build()
