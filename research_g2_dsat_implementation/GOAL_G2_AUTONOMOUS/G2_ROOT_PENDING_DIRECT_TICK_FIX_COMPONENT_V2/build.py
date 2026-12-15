from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_PENDING_TAIL_FIX_COMPONENT_V1'
clock=base/'G2_ROOT_PENDING_CLOCK_GUARD_COMPONENT_V1'
config=json.loads((prior/'build.json').read_bytes())


def fresh(path,data):
    with path.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a))
    return s.replace(a,b,1)


core=(prior/'core_tail_guard_v1.c').read_text(encoding='utf8')
core=once(core,'static BOOL g2_entry_clock_guard_enabled;',
          'static BOOL g2_entry_clock_guard_enabled;\nstatic BOOL g2_root_tail_call_inflight;')
core=once(core,'+sizeof(g2_entry_cleanup_extra))',
          '+sizeof(g2_entry_cleanup_extra)+sizeof(g2_root_tail_call_inflight))')
core=once(core,'static BOOL tick(LARGE_INTEGER*q){', '''static BOOL tick(LARGE_INTEGER*q){
 if(C.tail&&g2_entry_clock_guard_enabled){
  uint64_t slots=(uint64_t)C.live+g2_entry_pending_untracked+g2_entry_cleanup_extra;
  uint64_t extra=g2_root_tail_call_inflight?0ULL:1ULL;
  if((uint64_t)C.clocks+C.freq_calls+1ULL+3ULL*slots+3ULL*extra>C.clock_cap ||
     C.tail_calls+slots+extra>C.tail_cap || C.native_tail+1ULL+6ULL*slots+6ULL*extra>C.native_tail_cap){
   C.last_error=ERROR_NOT_ENOUGH_QUOTA;return fail("ROOT_TAIL_TICK_RESERVE",C.last_error);}}
''')
core=once(core,' if(now()>C.deadline){C.last_error=WAIT_TIMEOUT;fail("ADMISSION_DEADLINE",WAIT_TIMEOUT);return NULL;}\n t=&C.trace[C.trace_count++];',
          ' g2_root_tail_call_inflight=C.tail&&g2_entry_clock_guard_enabled;\n'
          ' if(now()>C.deadline){g2_root_tail_call_inflight=FALSE;C.last_error=WAIT_TIMEOUT;fail("ADMISSION_DEADLINE",WAIT_TIMEOUT);return NULL;}\n t=&C.trace[C.trace_count++];')
core=once(core,' if(!tick(&q)){C.uncertain=TRUE;return NULL;}t->before=',
          ' if(!tick(&q)){g2_root_tail_call_inflight=FALSE;C.uncertain=TRUE;return NULL;}t->before=')
core=once(core,'static BOOL primary_charge(void){if(!native_take(2)){C.uncertain=TRUE;return FALSE;}',
          'static BOOL primary_charge(void){if(!native_take(2)){g2_root_tail_call_inflight=FALSE;C.uncertain=TRUE;return FALSE;}')
core=once(core,'if(tick(&q))t->after=(uint64_t)q.QuadPart;else C.uncertain=TRUE;return returned;',
          'if(tick(&q))t->after=(uint64_t)q.QuadPart;else C.uncertain=TRUE;g2_root_tail_call_inflight=FALSE;return returned;')
# Keep one closure operation of slack after any guarded work tick/call.
core=once(core,'if((uint64_t)C.clocks+C.freq_calls+1ULL+3ULL*slots>C.clock_cap ||\n     C.tail_calls+slots>C.tail_cap || C.native_tail+6ULL*slots>C.native_tail_cap){',
          'if((uint64_t)C.clocks+C.freq_calls+4ULL+3ULL*slots>C.clock_cap ||\n     C.tail_calls+1ULL+slots>C.tail_cap || C.native_tail+6ULL+6ULL*slots>C.native_tail_cap){')
core=once(core,'if((uint64_t)C.clocks+C.freq_calls+3ULL+3ULL*slots>C.clock_cap ||\n     C.tail_calls+slots>C.tail_cap || C.native_tail+6ULL*slots>C.native_tail_cap){',
          'if((uint64_t)C.clocks+C.freq_calls+6ULL+3ULL*slots>C.clock_cap ||\n     C.tail_calls+1ULL+slots>C.tail_cap || C.native_tail+6ULL+6ULL*slots>C.native_tail_cap){')
fresh(r/'core_tail_guard_v2.c',core.encode())

sources=[]
direct=(prior/'receiver_direct.c').read_text(encoding='utf8')
direct=once(direct,'#include "core_tail_guard_v1.c"','#include "core_tail_guard_v2.c"')
direct=once(direct,'issued==6&&!closed&&C.live==39?"DIRECT_TICK_GAP":"FAIL"',
            'issued==0&&closed&&C.live==0?"DIRECT_TICK_GUARDED":"FAIL"')
direct=once(direct,'return issued==6&&!closed&&C.live==39?0:4;',
            'return issued==0&&closed&&C.live==0?0:4;')
sources.append(('direct',direct))
tail=(prior/'receiver_tail_fixed.c').read_text(encoding='utf8')
tail=once(tail,'#include "core_tail_guard_v1.c"','#include "core_tail_guard_v2.c"')
sources.append(('tail',tail))
work=(clock/'receiver_guard.c').read_text(encoding='utf8')
work=once(work,'#include "g2_native_supervisor_v29.c"','#include "core_tail_guard_v2.c"')
assert work.count('issued==1&&closed&&C.live==0')==2
work=work.replace('issued==1&&closed&&C.live==0','issued==0&&closed&&C.live==0')
sources.append(('work',work))

compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
results=[]
for name,source in sources:
    sp=r/(name+'.c');obj=r/(name+'.obj');exe=r/(name+'.exe');fresh(sp,source.encode())
    args=[x.replace(str(prior/'receiver_tail_fixed.c'),str(sp))
            .replace(str(prior/'receiver_tail_fixed.obj'),str(obj))
            .replace(str(prior/'receiver_tail_fixed.exe'),str(exe)) for x in config['args']]
    p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    fresh(r/(name+'.compiler.stdout.raw'),p.stdout);fresh(r/(name+'.compiler.stderr.raw'),p.stderr)
    result={'name':name,'exit':p.returncode,'args':args,
            'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None}
    results.append(result)
    if p.returncode:break
res={'builds':results,'core_sha256':hashlib.sha256((r/'core_tail_guard_v2.c').read_bytes()).hexdigest(),
     'source_sha256':hashlib.sha256((prior/'core_tail_guard_v1.c').read_bytes()).hexdigest(),'formal_starts':0}
fresh(r/'builds.json',(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps(res))
