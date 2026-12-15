"""Minimal successor for terminal-before-EOF and authenticated tail refresh."""
from pathlib import Path
from hashlib import sha256
import ast
import json
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
old=HERE/'FROZEN_V3'
source=(old/'ISSUER/live_issuer.c').read_text(encoding='utf-8')
source=source.replace('static char trace_export_id[49];',
    'static char trace_export_id[49],trace_export_sha[65];\nstatic BOOL raw_finalize_issued,raw_finalized;')
source=source.replace('    for(unsigned i=0;i<2;++i) {\n        if(!live_streams[i].eof',
    '    if(raw_finalize_issued)return raw_finalized;\n    raw_finalize_issued=TRUE;\n'
    '    for(unsigned i=0;i<2;++i) {\n        if(!live_streams[i].eof')
source=source.replace('!CALL(O_FLUSH,0,0,FlushFileBuffers(live_streams[i].raw)))return FALSE;',
    '!CALL(O_FLUSH,0,0,FlushFileBuffers(live_streams[i].raw))){C.uncertain=TRUE;return FALSE;}')
source=source.replace('        identity_text(final_id.id,live_raw_ids[i]);\n    }\n    return TRUE;',
    '        identity_text(final_id.id,live_raw_ids[i]);\n    }\n    raw_finalized=TRUE;\n    return TRUE;')
source=source.replace('if(entry_live.resumes && !entry_live.terminal && issuer_end_deadline>0)',
    'if(entry_live.resumes && (!entry_live.terminal || !live_streams[0].eof || !live_streams[1].eof) && issuer_end_deadline>0)')
anchor='    if(entry_live.create_returned && !entry_live.terminal && !entry_live.resumes && !entry_live.stops &&'
assert source.count(anchor)==1
refresh='''    /* Refresh only authenticated original grants. Missing grants keep the
       existing UNKNOWN gate; tail recovery never turns the first failure into success. */
    if(entry_live.resumes && entry_live.terminal && live_streams[0].eof && live_streams[1].eof) {
        if(root_live.root && notice.root_pid && notice.root_created)
            root_terminal=issuer_same_instance(root_live.root,notice.root_pid,notice.root_created,TRUE);
        if(supervisor_original && notice.child_pid && notice.child_created)
            supervisor_terminal=issuer_same_instance(supervisor_original,notice.child_pid,notice.child_created,TRUE);
        if(root_terminal && supervisor_terminal && !raw_finalize_issued)issuer_raw_end();
    }
'''
source=source.replace(anchor,refresh+anchor)
source=source.replace('        trace_export_prefix=C.trace_count;',
    '        trace_export_prefix=C.trace_count;\n'
    '        hash_memory(C.trace,trace_export_prefix*sizeof(Trace),trace_export_sha);')
source=source.replace('"\\\"trace_file_id\\\":\\\"%s\\\",\\\"trace_export_actual_suffix_calls\\\":%zu,',
    '"\\\"trace_file_id\\\":\\\"%s\\\",\\\"trace_sha256\\\":\\\"%s\\\",\\\"trace_export_actual_suffix_calls\\\":%zu,')
source=source.replace('trace_export_id,trace_export_suffix);','trace_export_id,trace_export_sha,trace_export_suffix);')
assert 'trace_sha256' in source
path=HERE/'ISSUER/live_issuer_tail_fix.c'
with path.open('x',encoding='utf-8',newline='\n') as out:out.write(source)
prior=json.loads((HERE/'ISSUER/build.observer_fix.actual.json').read_text(encoding='utf-8'))
args=[arg for arg in prior['args'] if not (arg.endswith('.c') or arg.startswith(('/Fo','/OUT:')))]
point=args.index('/link');args[point:point]=['/Fo'+str(HERE/'ISSUER/tail_fix.obj'),str(path)]
image=HERE/'ISSUER/g2_native_source_issuer_v572_tail_fix.exe'
args.append('/OUT:'+str(image))
run=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
(HERE/'ISSUER/compiler.tail_fix.stdout.raw').write_bytes(run.stdout)
(HERE/'ISSUER/compiler.tail_fix.stderr.raw').write_bytes(run.stderr)
def ref(path):
    data=path.read_bytes();return {'path':str(path),'bytes':len(data),'sha256':sha256(data).hexdigest()}
def dump(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as out:json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')
build={'exit':run.returncode,'args':args,'source':ref(path),'scope':'tail EOF and authenticated terminal refresh; sticky raw finalize; trace SHA'}
if run.returncode:
    dump(HERE/'ISSUER/build.tail_fix.actual.json',build)
    print('\n'.join(line for line in run.stdout.decode('utf-8',errors='replace').splitlines()
                    if 'error ' in line or 'warning ' in line));raise SystemExit(run.returncode)
build['binary']=ref(image);dump(HERE/'ISSUER/build.tail_fix.actual.json',build)
observer=(old/'independent_observer.py').read_text(encoding='utf-8')
anchor="        self.api.source_end_identity(pin,actual)\n        result['trace_prefix']=actual"
assert observer.count(anchor)==1
observer=observer.replace(anchor,"""        digest=sha256();left=actual['bytes']
        while left:
            chunk=min(left,65536);raw=self.api.read(pin,chunk)
            require(len(raw)==chunk,'TRACE_PREFIX_SHORT_READ');digest.update(raw);left-=chunk
        require(not self.api.read(pin,1) and digest.hexdigest()==native['trace_sha256'],'TRACE_PREFIX_COMPLETE_SHA')
        self.api.source_end_identity(pin,actual)
        result['trace_prefix']={**actual,'sha256':digest.hexdigest()}
""".rstrip())
ast.parse(observer)
with (HERE/'independent_observer_tail_v3.py').open('x',encoding='utf-8',newline='\n') as out:out.write(observer)
target=HERE/'FROZEN_V4';shutil.copytree(old,target)
(target/'ISSUER/live_issuer.c').write_text(source,encoding='utf-8',newline='\n')
(target/'independent_observer.py').write_text(observer,encoding='utf-8',newline='\n')
shutil.copyfile(image,target/'ISSUER/g2_native_source_issuer_v572.exe')
shutil.copyfile(HERE/'ISSUER/build.tail_fix.actual.json',target/'ISSUER/build.tail_fix.actual.json')
manifest={'schema':'g2-v574-fixed-source-snapshot/4','previous_manifest':ref(HERE/'frozen.v3.manifest.json'),
          'files':[ref(path) for path in sorted(target.rglob('*')) if path.is_file()],
          'current_build':ref(HERE/'ISSUER/build.tail_fix.actual.json'),'formal_native_starts':0,'formal_native_remaining':1,
          'new_privileged_role_runs':0,'new_protected_publications':0,
          'incremental_costs':{'trace_hash_native_APIs':0,'trace_hash_buffer_bytes':65,
              'trace_readback_read_calls_max':5,'trace_readback_body_request_bytes_max':229376,
              'trace_readback_EOF_request_bytes':1,
              'tail_refresh_selected_calls_max':6,
              'raw_finalize':'one attempted pass only; <=10 selected calls; failure sticky UNKNOWN',
              'R2_full_bound':'OPEN; tail observations are charged in actual trace and approved contract'}}
dump(HERE/'frozen.v4.manifest.json',manifest)
print(json.dumps({'build':build['binary'],'snapshot':ref(HERE/'frozen.v4.manifest.json')},ensure_ascii=True))
