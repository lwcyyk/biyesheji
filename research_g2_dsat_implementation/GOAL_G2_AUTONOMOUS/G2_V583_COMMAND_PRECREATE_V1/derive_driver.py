"""Prepare a source-only observer revision with the frozen V577 execution body."""
import ast
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1" / "observer_driver.frozen.v4.py"
TARGET = HERE / "observer_driver.source.v5.py"


def replace_one(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"Expected one frozen source anchor: {before[:80]}")
    return source.replace(before, after)


def ref(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def main():
    original = ORIGINAL.read_bytes()
    original_ref = ref(ORIGINAL, original)
    if original_ref["sha256"] != "fae5f81ff71476df6ea79617af1a990c1c6e6eb970cd7280f659203dcbadeb02":
        raise ValueError("V577 driver changed")
    source = original.decode("utf-8")
    component_path = HERE / "command_admission.py"
    component_raw = component_path.read_bytes()
    component = component_raw.decode("utf-8")
    helpers = "\n\n".join(ast.get_source_segment(component, node) for node in ast.parse(component).body
                           if isinstance(node, ast.FunctionDef))
    source = replace_one(source, "class KnownTerminalFailure(Exception):pass",
                         helpers + "\n\n\nclass KnownTerminalFailure(Exception):pass")
    methods = '''class CandidateObserver(observer.LiveIssuerObservation):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._reservation_baseline = self.api.budget.snapshot()['process_starts']
        self._intent_checkpoint_completed = False

    def creation_observation(self):
        return issuer_creation_observation(
            self._intent_checkpoint_completed, self._reservation_baseline,
            self.api.budget.snapshot()['process_starts'], self.process is not None)

    def checkpoint(self, name, extra=None):
        facts = self.creation_observation()
        if name == 'CREATE_INTENT':
            facts['record_kind'] = 'DURABLE_INTENT_BEFORE_ANY_NATIVE_CREATE'
        result = super().checkpoint(name, {**(extra or {}), 'creation_observation': facts,
                                           'creation_issued': facts['native_create_issued']})
        if name == 'CREATE_INTENT':
            self._intent_checkpoint_completed = True
        return result
'''
    source = replace_one(source, "class CandidateObserver(observer.LiveIssuerObservation):\n", methods)
    source = replace_one(source,
        "            if self.created:return self.retain_unknown('start_birth:'+type(error).__name__+':'+str(error)[:128])",
        "            facts = self.creation_observation()\n"
        "            if facts['state'] != 'NATIVE_CREATE_NOT_REACHED' or self.api.budget.retained:\n"
        "                return self.retain_unknown('start_birth:' + type(error).__name__ + ':' + str(error)[:128])")
    source = replace_one(source,
        "        session=CandidateObserver(sdk,api,record,DIRECTORY,CAPSULE['source_records'],CAPSULE['contract_ref'])",
        "        result['command_codec_preflight'] = check_command_codec(CAPSULE['runtime_sources'], _code_open_events)\n"
        "        session=CandidateObserver(sdk,api,record,DIRECTORY,CAPSULE['source_records'],CAPSULE['contract_ref'])")
    source = replace_one(source,
        "        if session is None or not session.created:\n",
        "        if session is not None:\n"
        "            result['creation_observation'] = session.creation_observation()\n"
        "        if (session is None or result['creation_observation']['state'] == 'NATIVE_CREATE_NOT_REACHED'):\n")
    source = replace_one(source,
        "    result['source_open_events']=_code_open_events",
        "    if session is not None:\n"
        "        result['creation_observation'] = session.creation_observation()\n"
        "    else:\n"
        "        result['creation_observation'] = issuer_creation_observation(False, 0, 0, False)\n"
        "    result['source_open_events']=_code_open_events")

    tree = ast.parse(source, filename=str(TARGET))
    prior = ast.parse(original)
    # The source audit hook body and unrelated transport/lifecycle helpers have identical ASTs.
    preserved = {"_source_event", "close_known", "wait_management_ack", "observe_ack_consumed", "validate_control_reads"}
    old = {node.name: ast.dump(node) for node in prior.body if isinstance(node, ast.FunctionDef) and node.name in preserved}
    new = {node.name: ast.dump(node) for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in preserved}
    if old != new or set(old) != preserved:
        raise ValueError("Unexpected changes to frozen audit or transport helpers")
    compile(tree, str(TARGET), "exec")
    body = source.encode("utf-8")
    with TARGET.open("xb") as out:
        out.write(body)
    result = {"schema": "g2-v583-command-precreate-driver-source/1", "state": "SOURCE_ONLY",
              "original": original_ref, "driver": ref(TARGET, body), "component": ref(component_path, component_raw),
              "preserved_helpers": sorted(preserved), "eligible_for_dispatch": False,
              "V577_candidate_remaining": 0, "formal_native_starts": 0, "formal_native_remaining": 1}
    with (HERE / "driver.preparation.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({"state": result["state"], "bytes": len(body), "sha256": result["driver"]["sha256"]}))


if __name__ == "__main__":
    main()
