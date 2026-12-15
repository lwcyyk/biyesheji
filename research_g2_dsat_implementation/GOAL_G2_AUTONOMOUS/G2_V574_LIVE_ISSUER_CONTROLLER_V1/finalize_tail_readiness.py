from pathlib import Path
from hashlib import sha256
import ast
import json
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
old=HERE/'FROZEN_V4'
source=(old/'ISSUER/live_issuer.c').read_text(encoding='utf-8')
source=source.replace('static BOOL raw_finalize_issued,raw_finalized;',
                      'static BOOL raw_finalize_issued,raw_finalized,normal_tail_pending;')
source=source.replace('    if(raw_finalize_issued)return raw_finalized;',
    '    if(!live_streams[0].eof || !live_streams[1].eof)return FALSE;\n'
    '    if(raw_finalize_issued)return raw_finalized;')
anchor='''    if(!entry_live.terminal || entry_live.exit_code || !root_terminal || !supervisor_terminal || !source_final ||
       !issuer_raw_end() ||
       !g2_live_release(&entry_live,live_streams[0].eof,live_streams[1].eof,root_terminal&&supervisor_terminal))goto finish;'''
assert source.count(anchor)==1
source=source.replace(anchor,'''    if(!entry_live.terminal || entry_live.exit_code || !root_terminal || !supervisor_terminal || !source_final)goto finish;
    if(!live_streams[0].eof || !live_streams[1].eof) {
        /* A normal work->tail boundary, distinct from a recorded first failure. */
        normal_tail_pending=!C.issue[0] && !C.uncertain;
        goto finish;
    }
    if(!issuer_raw_end() ||
       !g2_live_release(&entry_live,live_streams[0].eof,live_streams[1].eof,root_terminal&&supervisor_terminal))goto finish;''')
anchor='''        if(root_terminal && supervisor_terminal && !raw_finalize_issued)issuer_raw_end();
    }
'''
assert source.count(anchor)==1
source=source.replace(anchor,'''        if(root_terminal && supervisor_terminal && !raw_finalize_issued)issuer_raw_end();
        if(normal_tail_pending && !C.issue[0] && !C.uncertain && !entry_live.exit_code &&
           root_terminal && supervisor_terminal && raw_finalized && issuer_sources_end() &&
           same_file_end(issuer_contract_pin->handle,&issuer_contract_pin->identity) &&
           g2_live_release(&entry_live,TRUE,TRUE,TRUE))ok=TRUE;
        /* Every recorded first failure keeps ok=false and its original issue. */
    }
''')
path=HERE/'ISSUER/live_issuer_final.c'
with path.open('x',encoding='utf-8',newline='\n') as out:out.write(source)
prior=json.loads((HERE/'ISSUER/build.tail_fix.actual.json').read_text(encoding='utf-8'))
args=[arg for arg in prior['args'] if not (arg.endswith('.c') or arg.startswith(('/Fo','/OUT:')))]
point=args.index('/link');args[point:point]=['/Fo'+str(HERE/'ISSUER/final.obj'),str(path)]
image=HERE/'ISSUER/g2_native_source_issuer_v572_final.exe';args.append('/OUT:'+str(image))
run=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
(HERE/'ISSUER/compiler.final.stdout.raw').write_bytes(run.stdout)
(HERE/'ISSUER/compiler.final.stderr.raw').write_bytes(run.stderr)
def ref(path):
    data=path.read_bytes();return {'path':str(path),'bytes':len(data),'sha256':sha256(data).hexdigest()}
def dump(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as out:json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')
build={'exit':run.returncode,'args':args,'source':ref(path),'scope':'EOF readiness before sticky seal; preserve first failures; recognize standard Windows namespace owner'}
if run.returncode:
    dump(HERE/'ISSUER/build.final.actual.json',build)
    print('\n'.join(line for line in run.stdout.decode('utf-8',errors='replace').splitlines()
                    if 'error ' in line or 'warning ' in line));raise SystemExit(run.returncode)
build['binary']=ref(image);dump(HERE/'ISSUER/build.final.actual.json',build)
observer=(old/'independent_observer.py').read_text(encoding='utf-8')
old_owner="descriptor['owner'] in ('S-1-5-18','S-1-5-32-544') and"
assert observer.count(old_owner)==1
observer=observer.replace(old_owner,"descriptor['owner'] in ('S-1-5-18','S-1-5-32-544',"
    "'S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464') and")
ast.parse(observer)
target=HERE/'FROZEN_V5';shutil.copytree(old,target)
(target/'ISSUER/live_issuer.c').write_text(source,encoding='utf-8',newline='\n')
(target/'independent_observer.py').write_text(observer,encoding='utf-8',newline='\n')
shutil.copyfile(image,target/'ISSUER/g2_native_source_issuer_v572.exe')
shutil.copyfile(HERE/'ISSUER/build.final.actual.json',target/'ISSUER/build.final.actual.json')
manifest={'schema':'g2-v574-fixed-source-snapshot/5','previous_manifest':ref(HERE/'frozen.v4.manifest.json'),
          'files':[ref(path) for path in sorted(target.rglob('*')) if path.is_file()],
          'current_build':ref(HERE/'ISSUER/build.final.actual.json'),
          'scoped_system_python_readback':ref(HERE/'system_python_source.v2.actual.json'),
          'formal_native_starts':0,'formal_native_remaining':1,'new_privileged_role_runs':0,'new_protected_publications':0,
          'incremental_costs':{'EOF_readiness_gate_native_calls':0,'normal_tail_pending_flag_bytes':4,
              'TrustedInstaller_owner_comparison_native_calls':0,
              'normal_tail_completion':'same release calls move into tail; source-final recheck adds its actual named calls; all must be priced',
              'all_owner_joint_R1_R8':'OPEN'}}
dump(HERE/'frozen.v5.manifest.json',manifest)
print(json.dumps({'build':build['binary'],'snapshot':ref(HERE/'frozen.v5.manifest.json')},ensure_ascii=True))
