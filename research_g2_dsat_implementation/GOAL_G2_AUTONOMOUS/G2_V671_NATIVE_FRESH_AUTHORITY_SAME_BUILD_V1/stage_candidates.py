"""Build and audit the fresh-authority manager and observer from pinned predecessors."""

import ast
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V654 = BASE / "G2_V654_NATIVE_POSITIVE_CLOCK_SAME_BUILD_V1"
V670 = BASE / "G2_V670_NATIVE_OBSERVER_AUTHORITY_CONNECT_V1"
MANAGER = V654 / "management_host.positive_candidate_v654.py"
DRIVER = V654 / "observer_driver.positive_v654.py"
ENDPOINT = V670 / "fresh_authority_endpoint.py"

PINNED = {
    MANAGER: "c45b731df3c5f0d908aa639ff7b252bd6c9222ff670b65a79a35f45829c448a6",
    DRIVER: "3ae2da659b12a65d901e4c21d716d491356577a309febc2124c48e7596896131",
    ENDPOINT: "ad393606a9afb9b5dd5123005b73ec21ce91f32b05ae38694fc532f038578add",
}

NAME_CHECK = '''def valid_authority_endpoint(name):
    prefix = r"\\\\.\\pipe\\g2-native-authority-v670-"
    return (type(name) is str and name.startswith(prefix) and len(name) == len(prefix) + 32
            and all(character in "0123456789abcdef" for character in name[len(prefix):]))'''


def require(test, issue):
    if not test:
        raise ValueError(issue)


def bound_ref(path, data):
    return {"path": str(path), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def edit(body, before, after):
    require(body.count(before) == 1, "PINNED_PATCH_SITE:" + before.splitlines()[0][:76])
    return body.replace(before, after, 1)


def replace_definition(body, name, replacement):
    tree = ast.parse(body)
    node = next(node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name == name)
    return edit(body, ast.get_source_segment(body, node), replacement)


def capsule(body):
    policy = '"authority_birth", "authority_limits", "terminal_timeout_ms"'
    body = edit(body, policy, policy + ', "authority_endpoint"')
    body = edit(body, 'handoff = ("authority_pipe_handle", "authority_process_handle", "control_directory_reference")',
                'handoff = ("authority_process_handle", "control_directory_reference")')
    body = edit(body, 'and formal["schema"] == "g2-native-positive-observer-capsule/1",',
                'and formal["schema"] == "g2-native-positive-observer-capsule/2"\n'
                '            and valid_authority_endpoint(formal["authority_endpoint"]),')
    body = edit(body, 'handles = (dynamic["ack_read_handle"], live["authority_pipe_handle"], live["authority_process_handle"])',
                'handles = (dynamic["ack_read_handle"], live["authority_process_handle"])')
    body = edit(body, 'and len(set(handles)) == 3, "POSITIVE_RECIPE_HANDOFF_HANDLES")',
                'and len(set(handles)) == 2, "POSITIVE_RECIPE_HANDOFF_HANDLES")')
    return NAME_CHECK + "\n\n\n" + body


def candidate_driver(source, component):
    tree = ast.parse(component)
    primitives = ["verify_original_peer", "ObserverAuthorityEndpoint"]
    nodes = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in primitives]
    require([node.name for node in nodes] == primitives, "MEASURED_COMPONENT_SHAPE")
    base_code = "\n\n\n".join(ast.get_source_segment(component, node) for node in nodes)
    base_code = edit(base_code, 'isinstance(endpoint, str) and LOCAL_ENDPOINT.fullmatch(endpoint)',
                     'valid_authority_endpoint(endpoint)')
    ident = next(node for node in tree.body if isinstance(node, ast.Assign) and
                 any(isinstance(t, ast.Name) and t.id == "IDENTIFICATION_ONLY" for t in node.targets))
    code = NAME_CHECK + "\n\n\n" + ast.get_source_segment(component, ident) + "\n\n\n" + base_code
    source = edit(source, "\ndef positive_parameters(", "\n\n" + code + "\n\n\ndef positive_parameters(")
    source = edit(source, 'g2-native-positive-observer-capsule/1', 'g2-native-positive-observer-capsule/2')
    source = edit(source, '    values = tuple(formal.get(key) for key in ("authority_pipe_handle","authority_process_handle"))\n'
                          '    adopt = capsule.get("ack_read_handle")\n'
                          '    require(all(type(handle) is int and handle > 0 for handle in (*values, adopt))\n'
                          '            and len(set((*values, adopt))) == 3, "POSITIVE_INHERITED_HANDLES")',
                  '    require(valid_authority_endpoint(formal.get("authority_endpoint")), "AUTHORITY_ENDPOINT_NAME_SCOPE")\n'
                  '    handles = (formal.get("authority_process_handle"), capsule.get("ack_read_handle"))\n'
                  '    require(all(type(handle) is int and 0 < handle < 2**64 for handle in handles)\n'
                  '            and len(set(handles)) == 2, "POSITIVE_INHERITED_HANDLES")')
    return replace_definition(source, "positive_authority_intake", '''def positive_authority_intake(session, formal):
    original = session.held.enter_context(sdk.OwnedHandle(
        api, formal['authority_process_handle'], 'positive_authority_original'))
    token = api.token(original)
    require(token['user_sid'] == sdk.OWNER_SID and token['type'] == 1 and token['elevated'] == 1
            and not token['appcontainer'], 'POSITIVE_ACTUAL_AUTHORITY_TOKEN')
    birth = formal['authority_birth']
    require(birth['exited'] == 0 and not birth['in_job'], 'AUTHORITY_REFERENCE_QUALIFIED_BIRTH_REQUIRED')
    endpoint = ObserverAuthorityEndpoint(sdk, api, formal['authority_endpoint'])
    pipe = endpoint.connect(session.held, original, birth, api.budget.work_until_ns)
    channel = AuthorityReferenceChannel(sdk, api, pipe, original, birth, **formal['authority_limits'])
    channel.verify_endpoint()
    return ProtectedDocumentIntake(session, channel, formal['control_directory_reference'])''')


def candidate_manager(source, driver_digest):
    manager_ast = ast.parse(source)
    bootstrap_node = next(n for n in manager_ast.body if isinstance(n, ast.Assign) and
                          any(isinstance(t, ast.Name) and t.id == "BOOT_RECIPE_LOADER" for t in n.targets))
    original_bootstrap = ast.literal_eval(bootstrap_node.value)
    bootstrap = capsule(original_bootstrap)
    bootstrap = edit(bootstrap, "g2-v650-observer-positive-bootstrap-recipe/1",
                     "g2-v671-observer-positive-bootstrap-recipe/1")
    source = edit(source, ast.get_source_segment(source, bootstrap_node), "BOOT_RECIPE_LOADER=" + repr(bootstrap))
    # Apply the same transformation to the parent adapter, leaving the embedded
    # Python string alone.
    parent_ast = ast.parse(source)
    parent_capsule = next(node for node in parent_ast.body if isinstance(node, ast.FunctionDef) and node.name=="positive_capsule")
    original_capsule = ast.get_source_segment(source, parent_capsule)
    source = edit(source, original_capsule, capsule(original_capsule))
    source = edit(source, 'native-formal-positive-v654', 'native-formal-positive-v671')
    source = edit(source, '"schema": "g2-v650-observer-positive-bootstrap-recipe/1"',
                  '"schema": "g2-v671-observer-positive-bootstrap-recipe/1"')
    source = edit(source, PINNED[DRIVER], driver_digest)
    source = edit(source, "and set(formal)=={'schema','observer_limits','authority_birth','authority_limits','terminal_timeout_ms'}",
                  "and set(formal)=={'schema','observer_limits','authority_birth','authority_limits','terminal_timeout_ms',"
                  "'authority_endpoint'}")
    source = edit(source, "and formal['schema']=='g2-native-positive-observer-capsule/1'",
                  "and formal['schema']=='g2-native-positive-observer-capsule/2'\n"
                  "            and valid_authority_endpoint(formal['authority_endpoint'])")
    source = replace_definition(source, "positive_launch_handles", '''def positive_launch_handles(launch_copies, boot_originals, authority_process_copy, dynamic):
    """Stdio/ACK, two protected source originals, and the original authority-process copy."""
    require(len(launch_copies) == 4 and len(boot_originals) == 2, "POSITIVE_LAUNCH_VECTOR_WIDTH")
    handles = [*launch_copies, *boot_originals, authority_process_copy]
    values = [handle.value for handle in handles]
    require(all(not handle.closed and type(handle.value) is int and handle.value > 0 for handle in handles)
            and len(set(values)) == len(values), "POSITIVE_LAUNCH_VECTOR_DISTINCT_OR_LIVE")
    require(values[3] == dynamic["ack_read_handle"]
            and values[-1] == dynamic["positive_handoff"]["authority_process_handle"],
            "POSITIVE_LAUNCH_VECTOR_HANDOFF_JOIN")
    return handles''')
    m_tree = ast.parse(source)
    copy_old = next(node for node in m_tree.body if isinstance(node, ast.FunctionDef) and node.name=="copy_original_authority")
    old_copy = ast.get_source_segment(source, copy_old)
    evidence_prefix, marker, _ = old_copy.partition("    own=api.GetCurrentProcess()\n")
    require(marker, "ORIGINAL_AUTHORITY_CHECK_BOUNDARY")
    evidence_prefix = edit(evidence_prefix, "def copy_original_authority(held, process, pipe, expected):",
                           "def verify_original_authority(process, pipe, expected):").rstrip()
    new_authority = evidence_prefix + '''


def copy_authority_process(held, process):
    own = api.GetCurrentProcess()
    linked = wintypes.HANDLE()
    api.budget.charge('DuplicateHandle_authority_process_launch_copy')
    api.win(api.DuplicateHandle(own, process.value, own, ctypes.byref(linked), 0x101000, True, 0),
            'authority original query/wait copy')
    return held.enter_context(sdk.OwnedHandle(api, linked.value, 'authority_process_launch_copy'))


def register_original_observer(registrar, authority_original, authority_control, observer_original, birth, formal):
    """Ask the qualified launcher to transfer this original to the independent listener."""
    deadline = api.budget.work_until_ns
    require(sdk.moment_ns() < deadline, 'AUTHORITY_OBSERVER_REGISTRATION_DEADLINE')
    registration = registrar(authority_original=authority_original, authority_control=authority_control,
                             observer_original=observer_original, observer_birth=birth.copy(),
                             endpoint=formal['authority_endpoint'], deadline_ns=deadline)
    require(registration == {'state':'AUTHORITY_OBSERVER_ORIGINAL_BOUND',
                             'observer_birth':birth,'authority_birth':formal['authority_birth'],
                             'endpoint':formal['authority_endpoint']},
            'AUTHORITY_OBSERVER_REGISTRATION_NOT_CONFIRMED')
    require(sdk.moment_ns() < deadline, 'AUTHORITY_OBSERVER_REGISTRATION_DEADLINE')
    verify_original_authority(authority_original, authority_control, formal['authority_birth'])'''
    source = edit(source, old_copy, new_authority)
    source = edit(source, "def run_positive_manager(protected_plan,authority_original,authority_pipe):",
                  "def run_positive_manager(protected_plan,authority_original,authority_pipe,authority_registrar):")
    source = edit(source, "    configure_positive_manager(protected_plan)",
                  "    require(callable(authority_registrar),'POSITIVE_MANAGER_AUTHORITY_REGISTRAR_REQUIRED')\n"
                  "    configure_positive_manager(protected_plan)")
    source = edit(source, "        authority_copies=copy_original_authority(held,authority_original,authority_pipe,\n"
                          "                                                  plan['native_positive']['authority_birth'])",
                  "        formal=plan['native_positive']\n"
                  "        verify_original_authority(authority_original,authority_pipe,formal['authority_birth'])\n"
                  "        authority_process_copy=copy_authority_process(held,authority_original)")
    source = edit(source, "                 'positive_handoff':{'authority_pipe_handle':authority_copies[0].value,\n"
                          "                     'authority_process_handle':authority_copies[1].value,",
                  "                 'positive_handoff':{'authority_process_handle':authority_process_copy.value,")
    source = edit(source, "inherited=positive_launch_handles(launch_copies,boot_originals,authority_copies,dynamic)",
                  "inherited=positive_launch_handles(launch_copies,boot_originals,authority_process_copy,dynamic)")
    source = edit(source, "launch_copies.extend(authority_copies)", "launch_copies.append(authority_process_copy)")
    old_resume = "        for capture in captures:capture.start()\n        api.budget.charge('ResumeThread_private_observer_once')"
    new_resume = ("        result['authority_observer_registration']='UNKNOWN'\n"
                  "        register_original_observer(authority_registrar,authority_original,authority_pipe,p,birth,formal)\n"
                  "        result['authority_observer_registration']='AUTHORITY_OBSERVER_ORIGINAL_BOUND'\n"
                  + old_resume)
    return edit(source, old_resume, new_resume)


def selected(text, names, symbols=None):
    tree = ast.parse(text)
    chosen = [node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in names]
    require({node.name for node in chosen} == set(names), "STATIC_TEST_DEFINITIONS")
    env = dict(symbols or {})
    exec(compile(ast.Module(body=chosen,type_ignores=[]), "<selected-v671-definitions>", "exec"), env)
    return env


def rejected(callback, issue):
    try:
        callback()
    except ValueError as error:
        require(str(error) == issue, "UNEXPECTED_REJECTION:" + str(error))
    else:
        raise ValueError("INVALID_INPUT_ACCEPTED:" + issue)


def controls(manager, observer):
    parent_ast = ast.parse(manager)
    embedded = next(ast.literal_eval(node.value) for node in parent_ast.body if isinstance(node,ast.Assign) and
                    any(isinstance(t,ast.Name) and t.id=="BOOT_RECIPE_LOADER" for t in node.targets))
    # The controls execute only the pure recipe/shape functions, never the top
    # level, I/O, process creation or authorization paths.
    targets = {"positive_hex", "valid_authority_endpoint", "positive_capsule"}
    parent = selected(manager, targets | {"positive_launch_handles"}, {"require":require})
    child = selected(embedded, targets, {"require":require})
    name = r"\\.\pipe\g2-native-authority-v670-" + "c"*32
    formal={"schema":"g2-native-positive-observer-capsule/2","observer_limits":{},
            "authority_birth":{},"authority_limits":{},"terminal_timeout_ms":100,"authority_endpoint":name}
    plan={"native_positive":formal,"observer_source_records":[],"runtime_sources":[]}
    dynamic={"directory":"LOCAL_FIXTURE","private_sddl":"","contract_ref":{},"ack_read_handle":14,"shared_deadline":{},
             "positive_handoff":{"authority_process_handle":17,
                                 "control_directory_reference":{"path":"LOCAL_FIXTURE","identity":"1"*48,
                                    "descriptor_sha256":"1"*64,"ordinary_maximum":0}}}
    require(parent["positive_capsule"](plan,dynamic)==child["positive_capsule"](plan,dynamic),"CAPSULE_DIVERGENCE")
    require(not parent["valid_authority_endpoint"](name.replace(r"\\.",r"\\remote",1)),"REMOTE_ENDPOINT_ACCEPTED")
    handles=[SimpleNamespace(value=number,closed=False) for number in range(11,18)]
    vector=parent["positive_launch_handles"](handles[:4],handles[4:6],handles[6],dynamic)
    require(vector==handles,"SEVEN_HANDLE_VECTOR")
    old=dynamic | {"positive_handoff":dynamic["positive_handoff"] | {"authority_pipe_handle":18}}
    for capsule_side in (parent,child):
        rejected(lambda: capsule_side["positive_capsule"](plan,old),"POSITIVE_RECIPE_HANDOFF_SHAPE")
        stale_plan=plan | {"native_positive":formal | {"schema":"g2-native-positive-observer-capsule/1"}}
        rejected(lambda: capsule_side["positive_capsule"](stale_plan,dynamic),"POSITIVE_RECIPE_PINNED_POLICY_REQUIRED")
    rejected(lambda: parent["positive_launch_handles"](handles[:4],handles[4:6],handles[3],dynamic),
             "POSITIVE_LAUNCH_VECTOR_DISTINCT_OR_LIVE")
    verified = []
    auth, control, observer_handle = object(), object(), object()
    birth = {"pid": 25, "created": 120}
    registration = selected(manager, {"register_original_observer"},
                            {"require": require, "api": SimpleNamespace(budget=SimpleNamespace(work_until_ns=20)),
                             "sdk": SimpleNamespace(moment_ns=lambda: 10),
                             "verify_original_authority": lambda *args: verified.append(args)})
    enlist = registration["register_original_observer"]
    confirmed = {"state": "AUTHORITY_OBSERVER_ORIGINAL_BOUND", "authority_birth": formal["authority_birth"],
                 "observer_birth": birth, "endpoint": name}
    rejected(lambda: enlist(lambda **_: confirmed | {"observer_birth": {"pid": 25, "created": 119}},
                             auth, control, observer_handle, birth, formal),
             "AUTHORITY_OBSERVER_REGISTRATION_NOT_CONFIRMED")
    require(not verified, "AUTHORITY_RECHECK_AFTER_REFUSED_RECEIPT")

    def synthetic_shape(**received):
        require(received["authority_original"] is auth and received["authority_control"] is control
                and received["observer_original"] is observer_handle and received["observer_birth"] == birth
                and received["deadline_ns"] == 20 and received["endpoint"] == name,
                "REGISTRATION_ORIGINAL_ARGUMENTS")
        return confirmed

    enlist(synthetic_shape, auth, control, observer_handle, birth, formal)
    require(verified == [(auth, control, formal["authority_birth"])], "AUTHORITY_RECHECK_AFTER_REGISTRATION")
    run_text=ast.get_source_segment(manager,next(n for n in parent_ast.body if isinstance(n,ast.FunctionDef) and
                                                n.name=="run_positive_manager"))
    require(run_text.index("api.create_process(PYTHON")<run_text.index("register_original_observer(authority_registrar")
            <run_text.index("api.ResumeThread(thread.value)")<run_text.index("ack_writer,b'A'"),"MGR_REGISTRATION_ORDER")
    observer_ast=ast.parse(observer)
    observer_main=ast.get_source_segment(observer,next(n for n in observer_ast.body if isinstance(n,ast.FunctionDef) and n.name=="main"))
    require(observer_main.index("positive_authority_intake(session,FORMAL)")<observer_main.index("session.start_birth()")
            <observer_main.index("continue_positive(session"),"OBS_BEFORE_ISSUER_ORDER")
    require("formal['authority_pipe_handle']" not in observer,"CONNECTED_CLIENT_STILL_INHERITED")
    require("DuplicateHandle_authority_process_launch_copy" in manager and
            "authority_pipe_launch_copy" not in manager,"CONTROL_PIPE_COPY_STILL_PRESENT")
    return {"exact_parent_and_child_capsule":True,"explicit_launch_vector":[h.value for h in vector],
            "old_pipe_handle_rejected_by_both":True,"old_schema_rejected_by_both":True,
            "nonlocal_endpoint_rejected":True,"duplicate_inherited_handle_rejected":True,
            "stale_registration_receipt_rejected":True,"registration_uses_retained_original_and_rechecks":True,
            "stage_after_birth_before_resume":True,"client_before_issuer_birth":True}


def main():
    original = {path:path.read_bytes() for path in PINNED}
    for path, digest in PINNED.items():
        require(sha256(original[path]).hexdigest()==digest, "FROZEN_INPUT_CHANGED:" + path.name)
    observer = candidate_driver(original[DRIVER].decode("utf-8").replace("\r\n", "\n"),
                                original[ENDPOINT].decode("utf-8").replace("\r\n", "\n"))
    observer_data=observer.encode("utf-8")
    manager = candidate_manager(original[MANAGER].decode("utf-8").replace("\r\n", "\n"), sha256(observer_data).hexdigest())
    manager_data=manager.encode("utf-8")
    check=controls(manager,observer)
    for path,text in (("manager_v671",manager),("driver_v671",observer)):
        compile(text,path,"exec")
    outputs = {HERE/"management_host.positive_candidate_v671.py":manager_data,
               HERE/"observer_driver.positive_v671.py":observer_data}
    result_path=HERE/"candidate_build.actual.json"
    for path in (*outputs,result_path):
        require(not path.exists(),"CANDIDATE_SLOT_ALREADY_EXISTS:" + path.name)
    for path,data in outputs.items():
        with path.open("xb") as file:
            require(file.write(data)==len(data),"CANDIDATE_SHORT_WRITE")
    result={"state":"SAME_BUILD_OBSERVER_CONNECT_AND_REGISTRATION_JOINED_STATIC",
            "inputs":[bound_ref(path, data) for path,data in original.items()],
            "outputs":[bound_ref(path, data) for path,data in outputs.items()],
            "controls":check,"formal_dispatch_allowed":False,
            "open_formal_dependencies":["independently qualified registrar and its retained handle acknowledgement",
                "actual listener and control-pipe birth/authentication", "physical protected publication",
                "all-owner work/failure budgets and approved plan"],
            "formal_native_starts":0,"formal_native_remaining":1}
    with result_path.open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(result,stream,ensure_ascii=False,indent=2)
        stream.write("\n")
    print(json.dumps({"state":result["state"],"checks":len(check),"native_remaining":1}))


if __name__=="__main__":
    main()
