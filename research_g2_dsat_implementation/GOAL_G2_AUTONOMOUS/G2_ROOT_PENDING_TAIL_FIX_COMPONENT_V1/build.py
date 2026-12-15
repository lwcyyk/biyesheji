from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent
base=r.parent
core=base/'G2_ENTRY_ROOT_S_BINDING_REBUILD_V1'/'entry'/'g2_native_supervisor_v29.c'
prior=base/'G2_ROOT_PENDING_CLOCK_GUARD_COMPONENT_V1'
config=json.loads((prior/'build_tail.json').read_bytes())


def fresh(path,data):
    with path.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b,1)


code=core.read_text(encoding='utf8')
marker=' if(C.issue[0]&&!C.tail){C.last_error=ERROR_OPERATION_ABORTED;return NULL;}'
guard=''' if(C.tail&&g2_entry_clock_guard_enabled){
  uint64_t slots=(uint64_t)C.live+g2_entry_pending_untracked+g2_entry_cleanup_extra;
  uint64_t calls=op==O_CLOSE?1ULL:2ULL;
  if((uint64_t)C.clocks+C.freq_calls+3ULL*calls+3ULL*slots>C.clock_cap ||
     C.tail_calls+calls+slots>C.tail_cap || C.native_tail+6ULL*calls+6ULL*slots>C.native_tail_cap){
   C.last_error=ERROR_NOT_ENOUGH_QUOTA;fail("ROOT_TAIL_CLOSURE_RESERVE",C.last_error);return NULL;}}
'''
code=once(code,marker,marker+'\n'+guard)
fresh(r/'core_tail_guard_v1.c',code.encode())
source=(prior/'receiver_tail.c').read_text(encoding='utf8')
source=once(source,'#include "g2_native_supervisor_v29.c"','#include "core_tail_guard_v1.c"')
source=once(source,'issued==6&&!closed&&C.live==1?"TAIL_GUARD_GAP":"FAIL"',
            'issued==0&&closed&&C.live==0?"TAIL_GUARDED":"FAIL"')
source=once(source,'return issued==6&&!closed&&C.live==1?0:4;',
            'return issued==0&&closed&&C.live==0?0:4;')
fresh(r/'receiver_tail_fixed.c',source.encode())
args=[x.replace(str(prior/'receiver_tail.c'),str(r/'receiver_tail_fixed.c'))
        .replace(str(prior/'receiver_tail.obj'),str(r/'receiver_tail_fixed.obj'))
        .replace(str(prior/'receiver_tail.exe'),str(r/'receiver_tail_fixed.exe')) for x in config['args']]
args.insert(1,'/I'+str(prior))
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
exe=r/'receiver_tail_fixed.exe'
res={'compile_exit':p.returncode,'args':args,'formal_starts':0,'input_core_sha256':hashlib.sha256(core.read_bytes()).hexdigest(),
     'diagnostic_core_sha256':hashlib.sha256((r/'core_tail_guard_v1.c').read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps(res))
