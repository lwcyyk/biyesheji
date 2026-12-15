from hashlib import sha256
import json
import os
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def ref(path, data):
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": digest(data)}


def checked(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return ref(path, data)


def read(info):
    path = Path(info["path"])
    body = path.read_bytes()
    assert all(info[k] == v for k, v in ref(path, body).items()), path
    return body


def doc(info):
    return json.loads(read(info))


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def create(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data


ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
ledger=checked(ROOT/"G2_V1275_PARTIAL_LEDGER_V1.json","c697b1c2da22980932d80993866713d6c9325175f65317044e9c3f399a2a8069")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1275'
assert prior['acceptance']['sha256']=='253b1ac9b6e5b6e350eae5ce3b0d603f90d7b4b65d33a6e0e7f0bf57c1721aea'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
base_stage=a['r56_V1221_to_V1223_image_profile_and_staged_set']['prepared_only']
prior_stage=doc(base_stage)
boundary=a['r56_V1259_to_V1262_late_parent_mapping']['independent']
initial=a['r56_V1257_V1258_nested_prefix_origins']['audit']
study=doc(boundary)
assert study['prior']==initial and doc(initial)['build']==base_stage
assert study['comparisons']['synchronous_then_thread']['first_seen']=='single_thread_active'
assert not prior_stage['formal_loader_enabled'] and not prior_stage['protected_publication_done']
prior_files={Path(i['path']).name:i for i in prior_stage['files']}
assert len(prior_files)==22
def const(body,key):
    return ast.literal_eval(next(n.value for n in ast.parse(body).body if isinstance(n,ast.Assign)
          and any(getattr(t,'id',None)==key for t in n.targets)))
def all_functions(raw):
    return {node.name:ast.dump(node) for node in ast.parse(raw).body if isinstance(node,ast.FunctionDef)}

import difflib
declaration=checked(ROOT/'G2_V1276_R56_TERMINAL_BACKING_SCOPE_V1'/'SCOPE.md','dbec2760b6e61aa9a9a70a665a5f96cf9b1f3c51c398447ac39e9e5d10de4664')
old={name:read(r) for name,r in prior_files.items()}
text={k:v.decode('utf8') for k,v in old.items() if k.endswith('.py')}
def once(raw,a,b):
    assert raw.count(a)==1,a
    return raw.replace(a,b,1)
catalogue='shared_runtime_catalogue.py';startup='shared_runtime_startup.py'
loader='direct_loader.py';target='targeted_validator.py'
for key in ('root_provider.py','trusted_h.py',target,loader):
    text[key]=once(text[key],'G2_R56_DIRECT_SOURCE_V1223','G2_R56_DIRECT_SOURCE_V1277')
c=text[catalogue]
c=once(c,'observe_originals, verify_live_images):',
       'observe_originals, verify_live_images, verify_terminal_images, required_extensions):')
c=once(c,'        self.state = "CREATED"',"        require(callable(verify_terminal_images) and type(required_extensions) is tuple,\n                \"SHARED_TERMINAL_IMPLEMENTATION\")\n        self.verify_terminal_images = verify_terminal_images\n        self.required_extensions = tuple(dict(row) for row in required_extensions)\n        if self.role == \"W\":\n            require(len(self.required_extensions) == 2 and\n                    {PureWindowsPath(row[\"path\"]).name for row in self.required_extensions} == {\"_bz2.pyd\", \"_lzma.pyd\"},\n                    \"SHARED_WORKER_EXTENSION_SET\")\n        else:\n            require(not self.required_extensions, \"SHARED_PARENT_EXTENSION_SET\")\n        self.terminal_rows = None\n"+'        self.state = "CREATED"')
trigger='        self.check_originals()\n        proof = self.verify_live_images()'
c=once(c,trigger,"        terminal_rows = [dict(path=key, bytes=size, sha256=checksum, identity=identity)\n                         for key,(size,checksum,identity) in sorted(self.shareable.items())]\n        for late in self.required_extensions:\n            key, size, checksum = reference(late)\n            require(key not in self.shareable and key in index and size > 0 and hex_text(late.get(\"identity\"), 48)\n                    and index[key][0].get(\"identity\") == late[\"identity\"]\n                    and index[key][1:] == (size, checksum), \"SHARED_T01_TERMINAL_BINDING\")\n            terminal_rows.append(dict(path=key, bytes=size, sha256=checksum, identity=late[\"identity\"]))\n        require(len({row[\"identity\"] for row in terminal_rows}) == len(terminal_rows) <= 64,\n                \"SHARED_TERMINAL_PHYSICAL_ALIAS\")\n        self.terminal_rows = tuple(terminal_rows)\n"+trigger)
c=c[:c.index('    def before_success_receipt(')]+"    def before_success_receipt(self, native, *, ledger=None, counter=None):\n        require(self.state == \"SHARED_RUNTIME_CATALOGUE_ADMITTED\", \"SHARED_CATALOGUE_SUCCESS_SCOPE\")\n        self.state = \"UNKNOWN_NO_RETRY\"\n        self.check_originals()\n        proof = self.verify_terminal_images(self.terminal_rows, native, ledger, counter)\n        require(type(proof) is dict and proof.get(\"state\") == \"TERMINAL_IMAGES_CONFIRMED\"\n                and proof.get(\"matched\") == len(self.terminal_rows), \"SHARED_TERMINAL_BACKING_REQUIRED\")\n        self.check_originals()\n        self.state = \"ROLE_SUCCESS_CUSTODY_CHECKED\"\n        return dict(proof, role=self.role, attempt=self.attempt, holder=self.instances[\"holder\"].copy(),\n                    recipient=self.instances[\"recipient\"].copy(), source_epoch_rechecked=True)\n"
text[catalogue]=c
s=text[startup]
s=once(s,'import os\n','import os\nimport _winapi\nfrom _sha2 import sha256\n')
s=once(s,'def install(role, binding, backend, catalogue_module, image_module):',"def verify_terminal(backend, image_module, rows, native, ledger, counter):\n    \"\"\"Compare this process to the fixed entry set plus the required worker extensions.\"\"\"\n    budget = native.budget\n    count = len(rows)\n    need(0 < count <= 64 and not native.ownership_unknown and not native.direct_views\n         and not native.pending_api and not native.native_return_slots, \"R56_TERMINAL_CUSTODY\")\n    calls, read = 3 + 13 * count, 6148 + 2200 * count\n    lock = native.direct_lock if ledger is None else ledger._lock\n    with lock:\n        if ledger is not None:\n            need(ledger.native is native and ledger.budget is budget and counter is None,\n                 \"R56_TERMINAL_OWNER\")\n            ledger.admit_native(2)\n            counter = ledger.counter\n        else:\n            need(len(native.handles) + 2 <= budget.limits[\"handles\"], \"R56_TERMINAL_HANDLES\")\n        need(type(counter) is dict and counter[\"calls\"] + calls <= 10000\n             and counter[\"read_bytes\"] + read <= 33554432, \"R56_TERMINAL_IO_RESERVE\")\n        need(budget.used[\"win32\"] + calls + native.cleanup_reserve <= budget.limits[\"win32\"]\n             and budget.used[\"io\"] + calls <= budget.limits[\"io\"], \"R56_TERMINAL_NATIVE_RESERVE\")\n        if \"read_bytes\" in budget.used:\n            need(budget.used[\"read_bytes\"] + read <= budget.limits[\"read_bytes\"], \"R56_TERMINAL_BYTE_RESERVE\")\n        budget.io_admit(\"terminal.mapping\")\n        if ledger is not None:\n            ledger.charge(\"terminal_mapping_reservation\", calls=calls, read=read)\n        else:\n            counter[\"calls\"] += calls\n            counter[\"read_bytes\"] += read\n            budget.take(\"io\", calls)\n            budget.take(\"win32\", calls)\n            if \"read_bytes\" in budget.used:\n                budget.take(\"read_bytes\", read)\n        pending = {}\n        returned = []\n        def acquire(ordinal, row):\n            need(not pending and ordinal == len(returned) + 1, \"R56_TERMINAL_ACQUIRE_ORDER\")\n            budget.io_admit(\"terminal.mapping\")\n            pending[\"ordinal\"] = ordinal\n            try:\n                handle = _winapi.CreateFile(row[\"path\"], 0x80000000, 1, 0, 3, 0x00200000, 0)\n            except OSError:\n                pending.clear()\n                raise\n            pending[\"handle\"] = handle\n            return handle\n        def released(ordinal, row):\n            need(pending.get(\"ordinal\") == ordinal and \"handle\" in pending, \"R56_TERMINAL_RELEASE\")\n            returned.append(row[\"identity\"])\n            pending.clear()\n        try:\n            actual = image_module.verify_serial_images(backend, os.path, [dict(r) for r in rows],\n                                                      acquire, released)\n        finally:\n            if pending:\n                native.ownership_unknown = True\n                native.terminal_mapping_unconfirmed = pending.copy()\n        budget.io_admit(\"terminal.mapping\")\n        expected = {os.path.normcase(os.path.normpath(r[\"path\"])): r[\"identity\"] for r in rows}\n        need(len(expected) == len(set(expected.values())) == count and len(returned) == count\n             and actual[\"all_leases_closed\"] is True and actual[\"acquired_leases\"] == count\n             and actual[\"local_mapped_source_handle_peak\"] == 2\n             and actual[\"explicit_full_body_read_requests\"] == 0\n             and len(actual[\"matched\"]) == count, \"R56_TERMINAL_COMPLETE\")\n        for ix, (key, item) in enumerate(zip(sorted(expected), actual[\"matched\"], strict=True)):\n            need(os.path.normcase(os.path.normpath(item[\"path\"])) == key\n                 and item[\"identity\"] == expected[key] == returned[ix] and item[\"lease_closed\"] is True\n                 and type(item[\"status\"]) is int and item[\"status\"] == 0, \"R56_TERMINAL_WRONG_ROW\")\n        actual_calls = actual[\"named_native_calls\"] + count\n        actual_read = actual[\"named_native_metadata_requests\"]\n        need(actual_calls <= calls and actual_read <= read, \"R56_TERMINAL_UNDERESTIMATE\")\n        return dict(state=\"TERMINAL_IMAGES_CONFIRMED\", matched=count, calls_reserved=calls,\n                    calls_observed=actual_calls, read_reserved=read, read_observed=actual_read,\n                    release_returns=len(returned), peak_local_handles=2,\n                    ordered_identity_sha256=sha256(\"\".join(returned).encode(\"ascii\")).hexdigest())\n\n\n"+
    'def install(role, binding, backend, catalogue_module, image_module, *, extensions):')
s=once(s,'        verify_live_images=verify_images,','''        verify_live_images=verify_images, required_extensions=extensions,
        verify_terminal_images=lambda rows, owner, ledger, counter: verify_terminal(
            backend, image_module, rows, owner, ledger, counter),''')
text[startup]=s
text[loader]=once(text[loader],'role, shared_binding, abi, catalogue, mapper,',
    '''role, shared_binding, abi, catalogue, mapper,
            extensions=(tuple(dict(target.T01_FIXED_SOURCES[k]) for k in ("_bz2", "_lzma"))
                        if role == "W" else ()) ,'''.replace('else ()) ,','else ()),'))
for name in ('root_provider.py','trusted_h.py'):
    text[name]=once(text[name],'            shared.before_success_receipt()',
        '            state["terminal_image_proof"] = shared.before_success_receipt(native, ledger=protection.ledger)')
v=text[target]
assert v.count('            shared.before_success_receipt()')==2
v=v.replace('            shared.before_success_receipt()',
    '            native.terminal_image_proof = shared.before_success_receipt(native, counter=PRE_IO)',1)
v=once(v,'            shared.before_success_receipt()',
    '            state["terminal_image_proof"] = shared.before_success_receipt(native, ledger=protection.ledger)')
v=once(v,'        "driver_source_window": budget.driver_source.receipt(),',
    '''        "driver_source_window": budget.driver_source.receipt(),
        "terminal_image_proof": getattr(native, "terminal_image_proof", None),''')
v=once(v,'        "protection_requests_before_final_close": protection.ledger.events})',
    '''        "terminal_image_proof": state.get("terminal_image_proof"),
        "protection_requests_before_final_close": protection.ledger.events})''')
text[target]=v
text['trusted_h.py']=once(text['trusted_h.py'],digest(old[target]),digest(v.encode()))
prior_specs=const(old[loader],'_SPECS')
new={k:t.encode() for k,t in text.items()}
new.update({k:b for k,b in old.items() if k not in text})
assert len(prior_specs)==21 and all((len(old[name]),digest(old[name]))==(width,h) for name,width,h in prior_specs.values())
specs={k:(leaf,len(new[leaf]),digest(new[leaf])) for k,(leaf,n,h) in prior_specs.items()}
new[loader]=once(text[loader],repr(prior_specs),repr(specs)).encode()
assert const(new[loader],'_SPECS')==specs and not const(new[loader],'_QUALIFIED_LOADER_READY')
assert all_functions(old[loader])['main']==all_functions(new[loader])['main']
assert const(new['trusted_h.py'],'VALIDATOR_SHA')==digest(new[target])
for key in ('T01_FIXED_SOURCES','R52_LOCK_SHA','DRIVER_SHA','CASE_VARIANTS'):
    assert const(new[target],key)==const(old[target],key)
changes={k:len(new[k])-len(v) for k,v in old.items() if v!=new[k]}
assert set(changes)=={catalogue,startup,target,loader,'root_provider.py','trusted_h.py'}
for k in text:compile(new[k],k,'exec')
dest=HERE/'STAGED'
future=Path(prior_files[loader]['future_path']).parent.with_name('G2_R56_DIRECT_SOURCE_V1277')
assert Path(const(new[loader],'_ROOT'))==future
assert [n.name for n in future.glob('*')]==[]
def persist(p,b):
    if p.exists():assert p.read_bytes()==b
    else:create(p,b)
    return ref(p,b)
differences=''.join(''.join(difflib.unified_diff(old[k].decode().splitlines(True),new[k].decode().splitlines(True),
                 'V1223/'+k,'V1277/'+k)) for k in sorted(changes))
role_width={k:prior_stage['candidate_loader_requests'][k]+changes[loader]+changes[startup]+changes[catalogue]+changes[specs[key][0]]
            for k,key in prior_stage['role_source_keys'].items()}
dest.mkdir(exist_ok=True)
objects=[dict(**persist(dest/name,raw),future_path=str(future/name),parent_sha256=digest(old[name])) for name,raw in sorted(new.items())]
assert len(objects)==len(list(dest.iterdir()))==22 and all(Path(v['path']).stat().st_nlink==1 for v in objects)
patch=persist(HERE/'changes.patch',differences.encode('utf8'))
build=dict(schema='g2-v1277-receipt-mapping-closure/1',anchor=ledger,scope=declaration,prior=base_stage,first_counterexample=boundary,
    builder=ref(Path(__file__),Path(__file__).read_bytes()),state='WORKSPACE_ONLY_TERMINAL_GUARD_PENDING_VALIDATION',
    files=objects,changes=changes,patch=patch,candidate_loader_requests=role_width,
    marker='TERMINAL_IMAGES_CONFIRMED',required_extension_names={'W':['_bz2.pyd','_lzma.pyd'],'H':[],'L':[],'ROOT':[]},
    authorised_profile_changes=0,actual_formal_overrun='UNKNOWN',formal_dispatch_allowed=False,formal_loader_enabled=False,
    formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,protected_writes=0,formal_approved_resources=a['formal_approved_resources'])
print(json.dumps([persist(HERE/'candidate.json',encode(build)),changes,role_width]))
