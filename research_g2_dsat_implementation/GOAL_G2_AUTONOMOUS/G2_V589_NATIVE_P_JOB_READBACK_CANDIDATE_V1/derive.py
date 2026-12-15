"""Create an unpublished P successor with exact inner Job limit readback."""
import ast
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OLD = Path(r'D:\G2-CC02-FormalHostCode-V1\g2_native_job_zip_control_v13.py')
OLD_SHA = 'bf3c8a8e4526ac73984fec5f70c7889f800e8bbddd24adacfc19b7fa4b449958'
OUT = HERE / 'g2_native_job_zip_control_v14.py'
METHODS = '''    def inner_job_limits(self, active):
        memory = self.policy["resources"][4]["approved_limit"]
        limits = [row["commit_bytes"] for row in memory["per_role"].values()]
        tree_commit = memory["tree_commit_bytes"]
        size_t_max = (1 << 64) - 1  # The admitted Windows ABI uses eight-byte SIZE_T fields.
        need(type(active) is int and active in (1, 2, 3) and bool(limits) and
             all(type(value) is int and 0 < value <= size_t_max for value in (*limits, tree_commit)),
             "INNER_JOB_LIMIT_APPROVAL_WIDTH")
        flags = 0x2000 | 0x8 | 0x100 | 0x200
        return flags, active, max(limits), tree_commit

    def job(self, label, active):
        flags, process_limit, process_commit, tree_commit = self.inner_job_limits(active)
        handle = self.good("CreateJobObjectW", None, None,
                           capture=lambda h: self.adopt(h, label, "Job"))
        info = self.EXT()
        info.basic.flags, info.basic.active = flags, process_limit
        info.process_memory = process_commit
        info.job_memory = tree_commit
        self.good("SetInformationJobObject", handle, 9, ctypes.byref(info), ctypes.sizeof(info))
        return handle

    def verify_job(self, handle, active):
        flags, process_limit, process_commit, tree_commit = self.inner_job_limits(active)
        info, returned = self.EXT(), ctypes.c_uint32()
        width = ctypes.sizeof(info)
        self.good("QueryInformationJobObject", handle, 9, ctypes.byref(info), width, ctypes.byref(returned))
        need(returned.value == width and info.basic.flags == flags and info.basic.active == process_limit and
             info.process_memory == process_commit and info.job_memory == tree_commit, "JOB_LIMITS_CHANGED")
'''


def check(condition, label):
    if not condition:
        raise ValueError(label)


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def stable_tree(tree):
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id == 'SELF':
            node.value = ast.Constant(None)
        if isinstance(node, ast.ClassDef) and node.name == 'Native':
            node.body = [member for member in node.body if not (isinstance(member, ast.FunctionDef) and member.name in
                         {'job', 'verify_job', 'inner_job_limits'})]
    return ast.dump(tree)


def main():
    original = OLD.read_bytes()
    check(len(original) == 99552 and sha256(original).hexdigest() == OLD_SHA, 'FROZEN_P_V13_CHANGED')
    prior = ast.parse(original)
    native = next(node for node in prior.body if isinstance(node, ast.ClassDef) and node.name == 'Native')
    methods = {node.name: node for node in native.body if isinstance(node, ast.FunctionDef)}
    begin = methods['job'].lineno - 1
    end = methods['verify_job'].end_lineno
    lines = original.decode('utf-8').splitlines(keepends=True)
    successor = ''.join(lines[:begin]) + METHODS + ''.join(lines[end:])
    check(successor.count(OLD.name) == 1, 'P_SELF_PATH_ANCHOR')
    successor = successor.replace(OLD.name, OUT.name)
    tree = ast.parse(successor)
    check(stable_tree(prior) == stable_tree(tree), 'UNRELATED_P_CODE_CHANGED')
    compile(successor, str(OUT), 'exec')
    body = successor.encode('utf-8')
    with OUT.open('xb') as target:
        target.write(body)

    s = BASE / 'G2_V572_ROOT_S_ISSUER_BINDING_V1/S/supervisor_candidate.c'
    root_ref = BASE / 'G2_V572_ROOT_S_ISSUER_BINDING_V1/ROOT/g2_s36_reference_v1.h'
    entry = BASE / 'G2_V573_AUDIT_CORRECTIONS_V1/ENTRY/entry_candidate.c'
    issuer = BASE / 'G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/ISSUER/issuer_role_images_v1.inc'
    text = s.read_text(encoding='utf-8')
    check(text.count(OLD_SHA) == 2 and text.count(OLD.name) == 1, 'S_P_SOURCE_PINS')
    check('G2_FIXED_S_SHA' in root_ref.read_text(encoding='utf-8'), 'ROOT_S_PIN')
    check('G2_ROOT_SHA' in entry.read_text(encoding='utf-8'), 'ENTRY_ROOT_PIN')
    check(all(fragment in issuer.read_text(encoding='utf-8') for fragment in
          ('g2_native_outer_entry_v572.exe', 'g2_native_supervisor_v572.exe', 'g2_native_entry_authority_v572.exe')),
          'ISSUER_CHILD_ROLE_PINS')
    result = {'schema': 'g2-v589-P-job-readback-source-successor/1', 'state': 'UNPUBLISHED_SOURCE_ONLY',
              'frozen_predecessor': ref(OLD, original), 'candidate': ref(OUT, body),
              'future_protected_path': str(OLD.with_name(OUT.name)),
              'intended_AST_changes': ['SELF', 'Native.inner_job_limits', 'Native.job', 'Native.verify_job'],
              'rebinding_order': [
                  {'edge': 'S -> P', 'source': ref(s, s.read_bytes()), 'pins': ['PROGRAM_PATH', 'P digest in component gate',
                                                                            'P digest in formal gate']},
                  {'edge': 'ROOT -> S', 'source': ref(root_ref, root_ref.read_bytes()), 'pins': ['S path, width and SHA-256']},
                  {'edge': 'Entry -> ROOT', 'source': ref(entry, entry.read_bytes()), 'pins': ['ROOT path, width and SHA-256']},
                  {'edge': 'issuer -> Entry, ROOT, S', 'source': ref(issuer, issuer.read_bytes()),
                   'pins': ['role catalog path, width and SHA-256 for each new protected original']},
              ],
              'other_bindings_before_dispatch': ['formal policy and source lock bound to actual P successor',
                    'S reverse ROOT path and Entry reverse issuer path selected together before rebuilding',
                    'new actual independent protected publication/readback and same-build source/authority/budgets'],
              'protected_writes': 0, 'formal_native_starts': 0, 'formal_native_remaining': 1,
              'qualified_for_dispatch': False}
    with (HERE / 'source_and_rebinding.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'state': result['state'], 'bytes': len(body), 'sha256': result['candidate']['sha256']}))


if __name__ == '__main__':
    main()
