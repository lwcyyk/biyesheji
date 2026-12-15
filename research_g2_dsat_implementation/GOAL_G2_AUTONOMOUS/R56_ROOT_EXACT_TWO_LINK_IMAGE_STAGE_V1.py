"""Narrow standard Win32 engineering adapter for one frozen system-image object."""
import ast,difflib,hashlib,json
from pathlib import Path

R=Path(__file__).resolve().parent
D=R/'R56_ROOT_EXACT_TWO_LINK_IMAGE_CANDIDATE_V1'
BASE=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20\root_provider.py')
assert not D.exists()
raw=BASE.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e228e28394291c01f25ebc353f4ffd076c5c9f1d81b70328f0b6eec09c370753'
observed=json.loads((R/'R56_APPHELP_CURRENT_GUARDED_HASH_AUDIT_V1.json').read_bytes())
assert observed['state']=='PASS_SCOPED_CURRENT_OBJECT_TWO_LINKS'
scope={key:observed[key] for key in ('path','identity','bytes','sha256')}
scope['links']=observed['hard_links']
assert scope=={'path':r'C:\Windows\SYSTEM32\apphelp.dll',
 'identity':'5eecea8decea5eb16e422200000001000000000000000000',
 'bytes':678520,'sha256':'055a5f86aae369ab44d0deebac7cc2104b4ab328718f3c028625bd63984cba32','links':2}
source=raw.decode('utf-8')
tree=ast.parse(source)
protection=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Protection')
old_methods={n.name:ast.get_source_segment(source,n) for n in protection.body if isinstance(n,ast.FunctionDef)}
original_protected=old_methods['protected']
changed_protected=original_protected.replace('directory=False):','directory=False, *, require_unique_link=True):',1)
changed_protected=changed_protected.replace('self.api.identity(handle, Path(path), directory=directory)',
 'self.api.identity(handle, Path(path), directory=directory, require_unique_link=require_unique_link)',1)
assert original_protected!=changed_protected
original_pin=old_methods['pin_source']
changed_pin='''def pin_source(self, reference):
        exact = _EXACT_TWO_LINK_IMAGE
        selected = (type(reference.get("path")) is str
                    and reference["path"].casefold() == exact["path"].casefold()
                    and reference.get("bytes") == exact["bytes"]
                    and reference.get("sha256") == exact["sha256"])
        if selected:
            handle, observed = self.sdk.hash_and_pin(
                self.api, Path(reference["path"]), reference["sha256"], require_unique_link=False)
            # Track the returned pin before any subsequent check can fail.
            self.pins.append(handle)
            need(observed.get("identity") == exact["identity"]
                 and observed.get("bytes") == exact["bytes"]
                 and observed.get("sha256") == exact["sha256"], "EXACT_IMAGE_SOURCE_BINDING")
            first = self.api.files._id_and_standard(handle.value)
            need(first == (exact["identity"], exact["bytes"], exact["links"], False, False),
                 "EXACT_IMAGE_LINK_SHAPE")
            self.protected(handle, reference["path"], require_unique_link=False)
            final = self.api.files._id_and_standard(handle.value)
            need(final == first, "EXACT_IMAGE_LINK_CHANGED")
            self.records.append({"path": exact["path"], "identity": exact["identity"],
                                 "bytes": exact["bytes"], "sha256": exact["sha256"],
                                 "links": exact["links"], "scope": "R56_EXACT_SYSTEM_IMAGE_LINKS_V1"})
            return observed
        handle, observed = self.sdk.hash_and_pin(self.api, Path(reference["path"]), reference["sha256"])
        self.pins.append(handle)
        self.protected(handle, reference["path"])
        need(observed["bytes"] == reference["bytes"], "SOURCE_LENGTH")
        return observed'''
assert source.count(original_pin)==source.count(original_protected)==1
source=source.replace(original_pin,changed_pin,1).replace(original_protected,changed_protected,1)
source=source.replace('_DIRECT_COMPONENTS = None','_EXACT_TWO_LINK_IMAGE = '+repr(scope)+'\n_DIRECT_COMPONENTS = None',1)
candidate_tree=ast.parse(source)
# Existing top-level definitions and all other Protection methods remain byte-identical AST.
before=[n for n in tree.body]
after=[n for n in candidate_tree.body if not(isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_EXACT_TWO_LINK_IMAGE' for t in n.targets))]
assert len(before)==len(after)
top_changed=[getattr(a,'name',ast.unparse(a).splitlines()[0][:70]) for a,b in zip(before,after) if ast.dump(a)!=ast.dump(b)]
assert top_changed==['Protection']
new_protection=next(n for n in candidate_tree.body if isinstance(n,ast.ClassDef) and n.name=='Protection')
methods_before={n.name:n for n in protection.body if isinstance(n,ast.FunctionDef)}
methods_after={n.name:n for n in new_protection.body if isinstance(n,ast.FunctionDef)}
assert methods_before.keys()==methods_after.keys()
method_changed=[name for name in methods_before if ast.dump(methods_before[name])!=ast.dump(methods_after[name])]
assert method_changed==['protected','pin_source']
# The default branch is the original pin_source body, with no source-read substitution.
new_pin=methods_after['pin_source']
old_pin=methods_before['pin_source']
assert [ast.dump(n) for n in new_pin.body[-5:]]==[ast.dump(n) for n in old_pin.body]
D.mkdir()
def save(name,data):
    with (D/name).open('xb') as f:f.write(data)
    return {'path':str(D/name),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
items=[save('root_provider.py',source.encode()),save('scope.json',(json.dumps(scope,indent=2)+'\n').encode())]
items.append(save('change.patch',''.join(difflib.unified_diff(raw.decode().splitlines(True),source.splitlines(True),
 fromfile='V20/root_provider.py',tofile='candidate/root_provider.py')).encode()))
plan={'schema':'r56-exact-two-link-image-stage/1','state':'PASS_SCOPED_STATIC_NOT_INTEGRATED',
 'items':items,'baseline_sha256':hashlib.sha256(raw).hexdigest(),'changed_methods':method_changed,
 'exact_scope':scope,'ordinary_source_branch_AST_identical':True,'full_hash_and_eof_preserved':True,
 'default_unique_link':True,'owner_dacl_access_checks_preserved':True,
 'extra_exact_source_queries':4,'extra_metadata_requested_bytes':96,
 'source_body_read_savings':0,'new_native_API_opcodes':0,'formal_source_loops_replaced':False,
 'protected_candidate_published':False,'formal_native_starts':0,'formal_quota_remaining':1,
 'formal_ROOT_gate_changed':False,'whole_R1_R8':'UNKNOWN',
 'mechanism_class':'standard Win32 exact-reference engineering; no new research mechanism'}
save('stage_actual.json',(json.dumps(plan,indent=2)+'\n').encode())
print(json.dumps({'state':plan['state'],'candidate':items[0],'changed_methods':method_changed,'extra_calls':4,'extra_bytes':96}))
