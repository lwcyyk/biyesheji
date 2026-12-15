from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_CAPTURE_PATH_BOUND_COMPONENT_V3'
cfg=json.loads((prior/'result.json').read_bytes())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


core=(prior/'core_root_pending_diagnostic.c').read_text(encoding='utf8')
core=once(core,'static Context C;', '''static Context C;
#define G2_ROOT_PRE_REPORT_TRACE_CAP 704U
#define G2_ROOT_PRE_REPORT_BACKING_CAP 18U
static BOOL g2_root_report_snapshot_done,g2_root_trace_refused,g2_root_refusal_overflow;
static DWORD g2_root_backing_trace_count,g2_root_first_refused_op,g2_root_first_refused_phase,
             g2_root_first_refused_reason,g2_root_refusal_count;''')
core=once(core,'+sizeof(g2_entry_work_deadline)+sizeof(g2_entry_cutoff_qpc))',
          '+sizeof(g2_entry_work_deadline)+sizeof(g2_entry_cutoff_qpc)+sizeof(g2_root_report_snapshot_done)'
          '+sizeof(g2_root_trace_refused)+sizeof(g2_root_backing_trace_count)+sizeof(g2_root_refusal_overflow)'
          '+sizeof(g2_root_first_refused_op)+sizeof(g2_root_first_refused_phase)+sizeof(g2_root_first_refused_reason)+sizeof(g2_root_refusal_count))')
core=once(core,'static Trace *start_call(Op op,DWORD read,DWORD write){', '''static void g2_root_note_refusal(Op op,DWORD reason){
 if(!g2_root_trace_refused){g2_root_first_refused_op=(DWORD)(uint16_t)op;g2_root_first_refused_phase=C.tail?1U:0U;g2_root_first_refused_reason=reason;}
 if(g2_root_refusal_count==MAXDWORD){g2_root_refusal_overflow=TRUE;C.uncertain=TRUE;}else ++g2_root_refusal_count;
 g2_root_trace_refused=TRUE;
}
static Trace *start_call(Op op,DWORD read,DWORD write){''')
marker=' if(C.issue[0]&&!C.tail){C.last_error=ERROR_OPERATION_ABORTED;return NULL;}'
guard=r'''
 if(!g2_root_report_snapshot_done){
  uint64_t slots=g2_entry_clock_guard_enabled?(uint64_t)C.live+g2_entry_pending_untracked+g2_entry_cleanup_extra:0;
  uint64_t need=(g2_entry_clock_guard_enabled&&op==O_CLOSE&&slots)?slots:slots+1;
  if(C.trace_count>G2_ROOT_PRE_REPORT_TRACE_CAP||need>G2_ROOT_PRE_REPORT_TRACE_CAP-C.trace_count){
   g2_root_note_refusal(op,1);C.last_error=ERROR_NOT_ENOUGH_QUOTA;fail("ROOT_PRE_REPORT_TRACE_RESERVE",C.last_error);return NULL;}
  if((op==(Op)(O_LAST+3)||op==(Op)(O_LAST+114))&&g2_root_backing_trace_count>=G2_ROOT_PRE_REPORT_BACKING_CAP){
   g2_root_note_refusal(op,2);C.last_error=ERROR_NOT_ENOUGH_QUOTA;fail("ROOT_PRE_REPORT_BACKING_LIMIT",C.last_error);return NULL;}
 }
'''
core=once(core,marker,marker+'\n'+guard)
core=once(core,' t=&C.trace[C.trace_count++];ZeroMemory(t,sizeof(*t));t->op=(uint16_t)op;',
          ' t=&C.trace[C.trace_count++];if(!g2_root_report_snapshot_done&&(op==(Op)(O_LAST+3)||op==(Op)(O_LAST+114)))++g2_root_backing_trace_count;ZeroMemory(t,sizeof(*t));t->op=(uint16_t)op;')
fresh(r/'core_trace_guard_diagnostic.c',core.encode())

src=(prior/'root_capture_bound_diagnostic.c').read_text(encoding='utf8')
src=once(src,'#include "core_root_pending_diagnostic.c"','#include "core_trace_guard_diagnostic.c"')
src=once(src,'#define ROOT_STD_HANDLE ((Op)(O_LAST+116))',
         '#define ROOT_STD_HANDLE ((Op)(O_LAST+116))\n'
         '_Static_assert(G2_OP_SAME_BACKING==O_LAST+3 && G2_PARENT_SAME_BACKING==O_LAST+114,"backing op binding");')
old=' appendf("]},\\\"handle_ledger\\\":[");'
new=r''' appendf("]},\"trace_guard\":{\"limit\":%u,\"backing_limit\":%u,\"backing_count\":%lu,\"refused\":%s,\"first_op\":%lu,\"phase\":%lu,\"reason\":%lu,\"count\":%lu,\"overflow\":%s},\"handle_ledger\":[",
        G2_ROOT_PRE_REPORT_TRACE_CAP,G2_ROOT_PRE_REPORT_BACKING_CAP,g2_root_backing_trace_count,g2_root_trace_refused?"true":"false",
        g2_root_first_refused_op,g2_root_first_refused_phase,g2_root_first_refused_reason,g2_root_refusal_count,g2_root_refusal_overflow?"true":"false");'''
old=' appendf("]},\\"handle_ledger\\":[");'
new=new.replace('\\\\\\"','\\"')
src=once(src,old,new)
old=''' {size_t predicted=0;unsigned iteration;for(iteration=0;iteration<8;iteration++){root_report(predicted);if(C.report_used==predicted)break;predicted=C.report_used;}if(iteration==8)fail("ROOT_REPORT_FIXED_POINT",0);}
 if(C.report_used>ROOT_RECEIPT_CAP)'''
new=''' {size_t predicted=0;unsigned iteration;for(iteration=0;iteration<8;iteration++){root_report(predicted);if(C.report_used==predicted)break;predicted=C.report_used;}if(iteration==8)fail("ROOT_REPORT_FIXED_POINT",0);}
 g2_root_report_snapshot_done=TRUE;
 if(C.report_used>ROOT_RECEIPT_CAP)'''
src=once(src,old,new)
for name in ('root_pending_custody_v2.h','root_inherited_vector_v1.h','g2_parent_source_transfer_candidate_v2.h','g2_formal_provider_root_v3.h'):
    fresh(r/name,(prior/name).read_bytes())
candidate=r/'root_trace_guard_diagnostic.c';fresh(candidate,src.encode())

fixture=(prior/'report_failure_bound.c').read_text(encoding='utf8')
fixture=once(fixture,'#include "root_capture_bound_diagnostic.c"','#include "root_trace_guard_diagnostic.c"')
fixture=once(fixture,' root_image_capture_failed=TRUE;root_failed_metadata_known=TRUE;',
             ' g2_root_backing_trace_count=18;g2_root_trace_refused=FALSE;g2_root_first_refused_op=65535;g2_root_first_refused_phase=1;g2_root_first_refused_reason=2;g2_root_refusal_count=UINT32_MAX;g2_root_refusal_overflow=FALSE;\n root_image_capture_failed=TRUE;root_failed_metadata_known=TRUE;')
source=r/'report_trace_bound.c';fresh(source,fixture.encode())
exe=r/'report_trace_bound.exe';obj=r/'report_trace_bound.obj'
args=[x.replace(str(prior/'report_failure_bound.c'),str(source))
        .replace(str(prior/'report_failure_bound.obj'),str(obj))
        .replace(str(prior/'report_failure_bound.exe'),str(exe)) for x in cfg['args']]
args.insert(0,'/I'+str(r))
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
if p.returncode==0:
    q=subprocess.run([str(exe)],cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
    fresh(r/'stdout.raw',q.stdout);fresh(r/'stderr.raw',q.stderr)
    res.update({'exit':q.returncode,'rows':[json.loads(x) for x in q.stdout.splitlines()]})
fresh(r/'result.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stderr.decode(errors='replace'))
