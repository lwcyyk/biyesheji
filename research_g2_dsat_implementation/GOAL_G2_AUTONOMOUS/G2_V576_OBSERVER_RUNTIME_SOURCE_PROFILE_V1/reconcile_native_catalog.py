"""Reuse observed rows; read only required native providers absent from that census."""
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import types

HERE=Path(__file__).resolve().parent;BASE=HERE.parent
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
profile_path=HERE/'runtime_source.actual.json'
profile=json.loads(profile_path.read_text(encoding='utf-8'))
header=BASE/'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1/g2_formal_provider_catalog_v1.h'
rows=[]
for match in re.finditer(r'\{L"((?:\\.|[^"\\])*)", "([0-9a-f]{48})", ([0-9]+), "([0-9a-f]{64})"\}',header.read_text(encoding='utf-8')):
    path,identity,size,digest=match.groups()
    rows.append({'path':json.loads('"'+path+'"'),'identity':identity,'bytes':int(size),'sha256':digest})
assert len(rows)==11
by_path={os.path.normcase(row['path']):row for row in profile['source_rows']}
same=[];missing=[];mismatches=[]
for row in rows:
    prior=by_path.get(os.path.normcase(row['path']))
    if prior is None:missing.append(row);continue
    if all(prior[name]==row[name] for name in ('identity','bytes','sha256')):same.append(row)
    else:mismatches.append({'expected':row,'observed':prior})
sdk_path=Path(r'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py')
raw=sdk_path.read_bytes();assert len(raw)==187148 and sha256(raw).hexdigest()=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'
sdk=types.ModuleType('_v576_catalog_sdk');sdk.__file__=str(sdk_path);sys.modules[sdk.__name__]=sdk
exec(compile(raw,str(sdk_path),'exec'),sdk.__dict__)
api=sdk.Win32(sdk.new_budget(sdk.default_limits()))
fresh=[]
with ExitStack() as held:
    for expected in missing:
        path=Path(expected['path']);pin=held.enter_context(api.open(path,0x80020080,share=1))
        actual=api.identity(pin,path,require_unique_link=False);hasher=sha256();left=actual['bytes']
        while left:
            size=min(left,65536);body=api.read(pin,size);assert len(body)==size;hasher.update(body);left-=size
        assert not api.read(pin,1)
        actual['path']=str(path);actual['sha256']=hasher.hexdigest()
        api.source_end_identity(pin,actual)
        if all(actual[name]==expected[name] for name in ('identity','bytes','sha256')):fresh.append(actual)
        else:mismatches.append({'expected':expected,'observed':actual})
assert api.budget.live_handles==0 and not api.budget.retained
result={'schema':'g2-v576-native-provider-profile-reconciliation/1',
        'state':'PASS_SCOPED_NATIVE_PROVIDER_EQUALITY' if not mismatches else 'FAIL_NATIVE_PROVIDER_MISMATCH',
        'catalog':ref(header),'profile':ref(profile_path),'catalog_count':11,'profile_matched':same,
        'absent_from_profile_freshly_read':fresh,'mismatches':mismatches,
        'native_provider_body_bytes':sum(row['bytes'] for row in rows),
        'observer_profile_ReadFile_requested':profile['ReadFile_requested'],
        'reference_32MiB':33554432,'profile_route_proof_gap_vs_reference':profile['ReadFile_requested']-33554432,
        'fresh_missing_provider_body_bytes':sum(row['bytes'] for row in fresh),
        'counter_snapshot_before_record':api.budget.snapshot(),
        'scope':'catalog equality across separate read-only windows; no active runtime source custody or skipped reads credited',
        'formal_native_starts':0,'role_starts':0,'body_credit_granted':0}
with (HERE/'native_catalog.reconciliation.actual.json').open('x',encoding='utf-8') as out:
    json.dump(result,out,ensure_ascii=True,indent=2)
print(json.dumps({'state':result['state'],'profile_matched':len(same),'fresh_missing':len(fresh),
                  'mismatches':len(mismatches),'reference_proof_gap':result['profile_route_proof_gap_vs_reference']}))
