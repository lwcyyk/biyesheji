"""Run the staged serial adapter on actual prefix roles under a fixture grant."""

from contextlib import ExitStack
from hashlib import sha256
import inspect
import json
from pathlib import Path
import runpy
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STAGED = HERE / "STAGED"
V739 = ROOT / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1"
V740 = ROOT / "G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1"
V748 = ROOT / "G2_V748_R56_SERIAL_IMAGE_FIXED_ACCESS_ABI_V1"


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def pinned(path, sha):
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == sha, "V749_FIXTURE_SOURCE_DIGEST")
    return raw


def fixture_transport():
    path = V748 / "check_serial_image_window.py"
    pinned(path, "54b781330a7a9da17e4f13170144c9a0bc61c885f7c3773d0d23ac5a9d55d852")
    fn = runpy.run_path(str(path))["role_window"]
    prefix = inspect.getsource(fn)
    one = '        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list":[role_in, role_out]})'
    two = 'json.dumps(records, ensure_ascii=True, separators=(",", ":"))]'
    three = '        meter = {"reads":0,"writes":0,"peeks":0}'
    assert all(prefix.count(block) == 1 for block in (one, two, three))
    prefix = prefix.replace(one, '''        witness = win.DuplicateHandle(holder, holder, holder, 0x101000, True, 0)
        launch.callback(win.CloseHandle, witness)
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list":[role_in, role_out, witness]})''')
    prefix = prefix.replace(two, two[:-1] + ', str(witness)]')
    prefix = prefix.replace(three, '''        holder_identity = backend["birth"](holder)
        header = json.dumps({"holder":holder_identity,"recipient":before}, separators=(",", ":")).encode("ascii")
        need(len(header) <= 512 and win.WriteFile(offer_w, header) == (len(header), 0), "V749_FIXTURE_HEADER")
        meter = {"reads":0,"writes":len(header),"peeks":0}''')
    namespace = fn.__globals__
    exec(compile(prefix, "<V749 exact role-window test wiring>", "exec"), namespace)
    return namespace["role_window"]


def child_script(prior):
    code = prior["PREFIX"]
    code = code.replace("role, loader_path, size, digest = sys.argv[1:]", "role, loader_path, size, digest = sys.argv[1:5]")
    begin = "target, charge = globals_for_loader['prepare'](role)"
    need(code.count(begin) == 1, "V749_PREFIX_SCOPE")
    binding = r"""
globals_for_loader['_ROOT'] = loader_path.rsplit('\\', 1)[0]
offer_pipe, ack_pipe = map(int, sys.argv[5:7])
io = globals_for_loader['_winapi']
import json
records = json.loads(sys.argv[7])
witness = int(sys.argv[8])
body, status = io.ReadFile(offer_pipe, 512)
if status != 0 or not body:
    raise RuntimeError('V749_FIXTURE_HEADER_READ')
header = json.loads(body)
live = {n:{k:r[k] for k in ('pid','created')} for n,r in header.items()}
epoch = '7' * 64
certificate = {'path':globals_for_loader['_ROOT']+'\\INERT_V749_FIXTURE_CERT.json','sha256':'8'*64,'bytes':512}
offer = {'schema':'r56-shared-runtime-images/1','role':role,'attempt':epoch,'holder':live['holder'],
         'recipient':live['recipient'],'files':records,'certificate':certificate}
wire = json.dumps(offer,ensure_ascii=True,separators=(',',':')).encode('ascii')
received, sent, reservation = 512, 0, []

def native(name,*args):
    backend=target._DIRECT_COMPONENTS['backend']
    frame=backend.Frame()
    backend.invoke(frame, backend.API_NAMES.index(name), args)
    r=frame.snapshot()
    if r['stage'] != 2: raise RuntimeError('V749_FIXTURE_NATIVE_RETURN')
    frame.ack()
    return r['raw_return']

def birth(handle):
    slot=[bytearray(8) for _ in range(4)]
    if native('GetProcessTimes',handle,*slot) != 1 or any(slot[1]) or native('WaitForSingleObject',handle,0) != 258:
        raise RuntimeError('V749_FIXTURE_ORIGINAL_LIVE')
    return {'pid':native('GetProcessId',handle),'created':str(int.from_bytes(slot[0],'little'))}

def observe():
    return {'holder':birth(witness),'recipient':birth(native('GetCurrentProcess'))}

def reserve(item):
    reservation.append(item)
    return item == {'native_calls':207,'native_metadata_read_bytes':43548,
                    'simultaneous_source_handles':2,'source_transfers':17}

def signal(kind,ordinal):
    global sent
    packet=kind+ordinal.to_bytes(4,'little')
    if io.WriteFile(ack_pipe,packet) != (len(packet),0):
        raise RuntimeError('V749_FIXTURE_SERIAL_WRITE')
    sent+=len(packet)

def acquire(ordinal,row):
    global received
    signal(b'N',ordinal)
    block=bytearray()
    while len(block)<12:
        need_bytes=12-len(block)
        piece,status=io.ReadFile(offer_pipe,need_bytes)
        received+=need_bytes
        if status != 0 or not piece:
            raise RuntimeError('V749_FIXTURE_SERIAL_READ')
        block.extend(piece)
    if int.from_bytes(block[:4],'little') != ordinal:
        raise RuntimeError('V749_FIXTURE_SERIAL_SEQUENCE')
    return int.from_bytes(block[4:],'little')

binding={'attempt':epoch,'role':role,'offer_bytes':wire,'approved_offer_sha256':sha256(wire).hexdigest(),
         'observe_originals':observe,'reserve_serial_window':reserve,'acquire_source':acquire,
         'release_source':lambda ordinal,row:signal(b'C',ordinal)}
target, charge = globals_for_loader['prepare'](role,shared_binding=binding)
"""
    code = code.replace(begin, binding)
    marker = "payload = {'phase':'PREFIX_READY'"
    confirmed = r"""
mapper=sys.modules['serial_image_consumer']
original_verify=mapper.verify_serial_images
actuals=[]
def log_actual(*args):
    result=original_verify(*args)
    actuals.append(target.json.loads(target.json.dumps(result)))
    return result
def unexpected_read(row):
    raise RuntimeError('V749_FIXTURE_SHARED_BODY_REREAD')
mapper.verify_serial_images=log_actual
try:
    admitted=target._DIRECT_COMPONENTS['shared_runtime_catalogue']
    admitted.read_catalogue(role,certificate,records,unexpected_read)
    admitted.before_success_receipt()
finally:
    mapper.verify_serial_images=original_verify
    for original in (offer_pipe,ack_pipe,witness): io.CloseHandle(original)
if len(actuals)!=1 or len(reservation)!=1 or admitted.state!='ROLE_SUCCESS_CUSTODY_CHECKED':
    raise RuntimeError('V749_FIXTURE_ADMISSION')
serial=actuals[0]
serial.update(wire_reads=received, wire_writes=sent, independent_readers_closed=True,
              adapter_state=admitted.state, predebit=reservation[0])
"""
    need(code.count(marker) == 1, "V749_PREFIX_MARKER")
    code = code.replace(marker, confirmed + marker)
    return code.replace("'named_loader_charge':charge", "'serial':serial, 'named_loader_charge':charge", 1)


def denial_control():
    startup = runpy.run_path(str(STAGED / "shared_runtime_startup.py"))
    catalogue = runpy.run_path(str(STAGED / "shared_runtime_catalogue.py"))
    path = r"D:\synthetic-proof\image.dll"
    marker = {"path": path, "identity": "a"*48, "bytes": 20, "sha256": "b"*64}
    cert = {"path": path+".ref", "bytes": 31, "sha256": "c"*64}
    current = {"holder":{"pid":120,"created":"12345"},"recipient":{"pid":124,"created":"12346"}}
    epoch = "d"*64
    offer = {"schema":"r56-shared-runtime-images/1","role":"W","attempt":epoch,"certificate":cert,
             "holder":current["holder"],"recipient":current["recipient"],"files":[marker]}
    wire = json.dumps(offer).encode("ascii")
    observed = []

    def deny(resource_request):
        observed.append(resource_request)
        return resource_request["simultaneous_source_handles"] <= 1

    def unexpected(*_):
        raise AssertionError("Denied budget reached source or mapping path")

    binding = {"attempt":epoch,"role":"W","offer_bytes":wire,"approved_offer_sha256":sha256(wire).hexdigest(),
               "observe_originals":lambda:current,"reserve_serial_window":deny,"acquire_source":unexpected,
               "release_source":unexpected}
    staged = startup["install"]("W", binding, None, SimpleNamespace(**catalogue),
                                SimpleNamespace(verify_serial_images=unexpected))
    try:
        staged.read_catalogue("W", cert, [marker], unexpected)
    except ValueError as fault:
        need(str(fault) == "R56_SERIAL_STARTUP_BUDGET", "V749_WRONG_RESOURCE_REFUSAL")
    else:
        raise AssertionError("One handle unexpectedly authorized a two-handle window")
    need(len(observed) == 1 and staged.state == "UNKNOWN_NO_RETRY", "V749_DENIAL_STATE")
    return {"one_available_handle":"REFUSED_BEFORE_ACQUISITION", "reserve":observed[0],"source_acquires":0}


def main():
    vp = pinned(V739/"observe_role_prefix.py", "c06ab14fb2bc6c7e2cf3b006b07aa343f4cb510d4e4f24376156d9f0f7cdfdba")
    need(bool(vp), "V749_PREFIX_PIN")
    pinned(V740/"check_shared_image_custody.py", "a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c")
    role_window = fixture_transport()
    prior = runpy.run_path(str(V739/"observe_role_prefix.py"))
    holder_api = runpy.run_path(str(V740/"check_shared_image_custody.py"))
    old = json.loads(pinned(V740/"shared_image_custody.actual.json", "2b424c47b4b533ac543c0f9a635bd4ee0f08209207ef150d3c5f5f33d5a7f659"))
    plan = json.loads((HERE/"candidate_source_set.json").read_bytes())
    need(not plan["formal_loader_enabled"] and len(plan["files"]) == 20, "V749_STAGE_SCOPE")
    for row in plan["files"]:
        need(len(pinned(Path(row["path"]),row["sha256"])) == row["bytes"], "V749_STAGE_LENGTH")
    loader = next(row for row in plan["files"] if Path(row["path"]).name == "direct_loader.py")
    prior.update(LOADER=Path(loader["path"]),LOADER_BYTES=loader["bytes"],LOADER_SHA=loader["sha256"])
    script = child_script(prior)
    compile(script,"<V749 ordinary fixture>","exec")
    result_path = HERE/"candidate_serial_binding.actual.json"
    need(not result_path.exists(), "V749_APPROVED_FIXTURE_ALREADY_EXECUTED")
    denied = denial_control()
    with (HERE/"fixture.intent.json").open("x", encoding="utf-8") as out:
        json.dump({"scope":"V749 ordinary serial binding","formal_R56_starts":0,"automatic_retries":0},out)
    records, raw_handles, measured, paths = [], {}, 0, []
    with ExitStack() as holder:
        for ref in old["holders"]:
            path = Path(ref["path"])
            expected = ref
            if path.suffix == ".pyd" and path.name == "g2_platform_abi.cp312-win_amd64.pyd":
                path = STAGED / path.name
                expected = None
            fd, handle = holder_api["original_source"](holder,path)
            seen,meter = holder_api["check_body"](fd,handle,expected)
            need(seen["bytes"] == ref["bytes"] and seen["sha256"] == ref["sha256"], "V749_HOLDER_BODY_REBIND")
            raw_handles[seen["identity"]] = handle
            records.append({"path":str(path),**seen})
            paths.append(seen["identity"])
            measured += meter["body_and_EOF_requested"]
        records.sort(key=lambda row:row["path"].casefold())
        need(len(records)==len(raw_handles)==17,"V749_FIXTURE_ORIGINAL_COUNT")
        outcomes=[role_window(prior,role,script,records,raw_handles) for role in ("ROOT","H","L","W")]
        need(all(holder_api["file_id"](raw_handles[key])==key for key in paths), "V749_HOLDER_TERMINAL")
    passed=all(r["state"]=="PASS_SERIAL_ROLE_PREFIX_ONLY" and r["serial"]["adapter_state"]=="ROLE_SUCCESS_CUSTODY_CHECKED"
               for r in outcomes)
    result={"state":"PASS_STAGED_BINDING_ACTUAL_SERIAL_ROLES_ONLY" if passed else "UNKNOWN_NO_RETRY", "roles":outcomes,
            "holder_originals_closed":True,"held_source_read_bytes":measured,
            "denial_model":denied,"scope":"Current staged V749 prepare and serial R56 catalogue route. The holder sends a synthetic fixture digest; no qualified issuer or role main.",
            "ordinary_fixture_starts":len(outcomes),"formal_R56_starts":0,"protected_writes":0,"automatic_retries":0}
    with result_path.open("x",encoding="utf-8",newline="\n") as out:
        json.dump(result,out,ensure_ascii=False,indent=2)
        out.write("\n")
    print(json.dumps({"state":result["state"],"roles": {r["role"]:r["state"] for r in outcomes}}))
    if not passed:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
