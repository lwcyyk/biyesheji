"""Preserve FROZEN; bind the independent Python314 observer separately from P."""
from pathlib import Path
from hashlib import sha256
import json
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
old=HERE/'FROZEN'
source=(old/'ISSUER/live_issuer.c').read_text(encoding='utf-8')
assert source.count('_wcsicmp(image,PYTHON_PATH)')==1
source=source.replace('#define LIVE_PARENT_QUERY ((Op)(O_LAST+152))',
    '#define G2_LIVE_OBSERVER_PYTHON L"C:\\\\Program Files\\\\Python314\\\\python.exe"\n'
    '#define LIVE_PARENT_QUERY ((Op)(O_LAST+152))')
source=source.replace('_wcsicmp(image,PYTHON_PATH)','_wcsicmp(image,G2_LIVE_OBSERVER_PYTHON)')
new_source=HERE/'ISSUER/live_issuer_observer_fix.c'
with new_source.open('x',encoding='utf-8',newline='\n') as out:out.write(source)
build=json.loads((HERE/'ISSUER/build.10.actual.json').read_text(encoding='utf-8'))
args=[arg for arg in build['args'] if not (arg.endswith('.c') or arg.startswith(('/Fo','/OUT:')))]
index=args.index('/link')
args[index:index]=['/Fo'+str(HERE/'ISSUER/observer_fix.obj'),str(new_source)]
image=HERE/'ISSUER/g2_native_source_issuer_v572_observer_fix.exe'
args.append('/OUT:'+str(image))
run=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
(HERE/'ISSUER/compiler.observer_fix.stdout.raw').write_bytes(run.stdout)
(HERE/'ISSUER/compiler.observer_fix.stderr.raw').write_bytes(run.stderr)
def ref(path):
    data=path.read_bytes();return {'path':str(path),'bytes':len(data),'sha256':sha256(data).hexdigest()}
def dump(path,body):
    with path.open('x',encoding='utf-8',newline='\n') as out:json.dump(body,out,ensure_ascii=False,indent=2);out.write('\n')
result={'exit':run.returncode,'args':args,'source':ref(new_source),'prior_source':ref(old/'ISSUER/live_issuer.c'),
        'scope':'Separate observer host constant; P Python source retained','added_native_calls':0}
if run.returncode:
    dump(HERE/'ISSUER/build.observer_fix.actual.json',result)
    print('\n'.join(line for line in run.stdout.decode('utf-8',errors='replace').splitlines()
                    if 'warning ' in line or 'error ' in line));raise SystemExit(run.returncode)
result['binary']=ref(image)
dump(HERE/'ISSUER/build.observer_fix.actual.json',result)
target=HERE/'FROZEN_V2'
shutil.copytree(old,target)
# The predecessor snapshot remains byte-identical. These are distinct copies.
(target/'ISSUER/live_issuer.c').write_text(source,encoding='utf-8',newline='\n')
shutil.copyfile(image,target/'ISSUER/g2_native_source_issuer_v572.exe')
shutil.copyfile(HERE/'ISSUER/build.observer_fix.actual.json',target/'ISSUER/build.observer_fix.actual.json')
manifest={'schema':'g2-v574-fixed-source-snapshot/2','previous_manifest':ref(HERE/'frozen.manifest.json'),
          'files':[ref(path) for path in sorted(target.rglob('*')) if path.is_file()],
          'current_build':ref(HERE/'ISSUER/build.observer_fix.actual.json'),
          'historical_build10_scope':'Predecessor only; current source and executable use build.observer_fix.',
          'formal_native_starts':0,'formal_native_remaining':1,'new_privileged_role_runs':0}
dump(HERE/'frozen.v2.manifest.json',manifest)
print(json.dumps({'build':result['binary'],'snapshot':ref(HERE/'frozen.v2.manifest.json')},ensure_ascii=True))
