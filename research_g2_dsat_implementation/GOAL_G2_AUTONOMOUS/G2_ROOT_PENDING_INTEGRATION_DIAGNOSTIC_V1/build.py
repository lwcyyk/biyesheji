from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
native=Path('D:/毕业设计/auth-lifecycle/native')
report=base/'G2_ROOT_PARENT_REPORT_FIXTURE_BUILD_V1'/'root_report_diagnostic.c'
guard=base/'G2_ROOT_PENDING_DIRECT_TICK_FIX_COMPONENT_V2'/'core_tail_guard_v2.c'
root_build=base/'G2_ENTRY_ROOT_S_BINDING_REBUILD_V1'/'root'/'root.build.json'


def fresh(path,data):
    with path.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


core=(native/'g2_native_supervisor_v17.c').read_text(encoding='utf8')
meter=guard.read_text(encoding='utf8')
meter=meter[meter.index('static BOOL tick('):meter.index('#define CALL(')]
begin=core.index('static BOOL tick(');end=core.index('#define CALL(',begin)
core=core[:begin]+meter+core[end:]
globals='''static BOOL g2_entry_clock_guard_enabled,g2_root_tail_call_inflight,g2_root_vector_preheld;
static DWORD g2_entry_pending_untracked,g2_entry_cleanup_extra=4;
static BOOL g2_entry_work_window_enabled,g2_entry_work_window_expired;
static double g2_entry_work_deadline;
static uint64_t g2_entry_cutoff_qpc;'''
core=once(core,'static Context C;','static Context C;\n'+globals)
core=once(core,'+sizeof(policy_monotonic_epoch)+sizeof(policy_clock_captured))',
          '+sizeof(policy_monotonic_epoch)+sizeof(policy_clock_captured)+sizeof(g2_entry_clock_guard_enabled)'
          '+sizeof(g2_root_tail_call_inflight)+sizeof(g2_root_vector_preheld)+sizeof(g2_entry_pending_untracked)'
          '+sizeof(g2_entry_cleanup_extra)+sizeof(g2_entry_work_window_enabled)+sizeof(g2_entry_work_window_expired)'
          '+sizeof(g2_entry_work_deadline)+sizeof(g2_entry_cutoff_qpc))')
needle='if(!C.held[i].closed&&C.held[i].value==h){fail("DUPLICATE_LIVE_HANDLE",0);'
replacement='''if(!C.held[i].closed&&C.held[i].value==h){
 if(g2_root_vector_preheld&&C.held[i].kind&&kind&&strcmp(kind,"root_inherited_pending")&&
    !strcmp(C.held[i].kind,"root_inherited_pending")){C.held[i].kind=kind;return h;}
 fail("DUPLICATE_LIVE_HANDLE",0);'''
core=once(core,needle,replacement)
fresh(r/'core_root_pending_diagnostic.c',core.encode())

src=report.read_text(encoding='utf8')
src=once(src,'#include "g2_native_supervisor_v17.c"','#include "core_root_pending_diagnostic.c"')
src=once(src,'#include "g2_root_source_grant_v2.h"', '''#include "g2_root_source_grant_v2.h"
#include "root_pending_custody_v2.h"
#include "g2_parent_source_transfer_candidate_v2.h"
static G2RootPendingV2 root_pending;
static G2ParentSourceTransfer root_parent_source;
static BOOL root_parent_issuer_qualified,root_parent_memory_qualified;
static uint64_t root_parent_image_extent;
#define ROOT_STD_HANDLE ((Op)(O_LAST+116))''')
src=once(src,'O_LAST + 115 <= UINT16_MAX','O_LAST + 116 <= UINT16_MAX')
src=once(src,'sizeof(g2_formal_providers))',
         'sizeof(g2_formal_providers)+sizeof(root_pending)+sizeof(root_parent_source)'
         '+sizeof(root_parent_issuer_qualified)+sizeof(root_parent_memory_qualified)+sizeof(root_parent_image_extent))')
start=src.index('static BOOL root_bind_native_parent_source(void)');end=src.index('static BOOL root_sources_and_proofs(void)',start)
src=src[:start]+'''static BOOL root_bind_native_parent_source(void)
{
    wchar_t path[PATH_CAP];char id[49],sha[65];uint64_t bytes;
    int entry=member(&C.mj,0,"native_entry");
    if(!root_parent_issuer_qualified||!root_parent_memory_qualified||!root_parent_image_extent)
        return fail("ROOT_PARENT_SOURCE_QUALIFICATION_PENDING",0);
    if(!wide_string(&C.mj,member(&C.mj,entry,"path"),path,PATH_CAP)||
       _wcsicmp(path,G2_NATIVE_ENTRY_PATH)||_wcsicmp(path,RB.original.image)||
       !ascii(&C.mj,member(&C.mj,entry,"identity"),id,sizeof(id))||
       !ascii(&C.mj,member(&C.mj,entry,"sha256"),sha,sizeof(sha))||
       !number_member(&C.mj,entry,"bytes",&bytes)) return fail("ROOT_NATIVE_ISSUER_REFERENCE",0);
    root_parent_source.metadata=(HANDLE)root_pending.vector.handles[37];
    root_parent_source.section=(HANDLE)root_pending.vector.handles[38];
    return g2_parent_source_accept(&root_parent_source,path,id,sha,bytes,
        root_parent_image_extent,root_parent_image_extent,root_parent_issuer_qualified,
        root_parent_memory_qualified,TRUE);
}

'''+src[end:]
src=once(src,'    return "UNKNOWN";\n}\nstatic void root_report',
         '    if(op==O_LAST+116)return "ParentStdHandle";\n    return "UNKNOWN";\n}\nstatic void root_report')
src=once(src,'for(i=1;i<=ROOT_STOP+6;i++){unsigned report_op=parent_report_op(i);',
         'for(i=1;i<=ROOT_STOP+7;i++){unsigned report_op=parent_report_op(i);')
marker='int wmain(int argc,wchar_t**argv){'
component='''static int root_pending_fixture(int argc,wchar_t **argv)
{
 uint64_t n;uintptr_t standard[3];BOOL ok,closed;size_t before;
 if(argc!=60||wcscmp(argv[2],L"good"))return 2;
 if(!root_decimal(argv[3],&n))return 2;standard[0]=(uintptr_t)n;
 if(!root_decimal(argv[4],&n))return 2;standard[1]=(uintptr_t)n;
 if(!root_decimal(argv[5],&n))return 2;standard[2]=(uintptr_t)n;
 if(!g2_chain_open_meter(0,64))return 2;
 ok=g2_root_pending_capture_v2(54,(const wchar_t *const *)(argv+6),standard,&root_pending);
 before=C.live;
 if(ok){g2_root_vector_preheld=TRUE;ok=root_arguments(12,argv+6)&&C.live==before&&C.held_count==39;}
 C.tail=TRUE;closed=release_all();
 printf("{\\"state\\":\\"%s\\",\\"before\\":%zu,\\"slots\\":%zu,\\"live\\":%zu,"
        "\\"work_calls\\":%llu,\\"tail_calls\\":%llu,\\"formal_starts\\":0}\\n",
        ok&&closed&&C.live==0?"PASS":"FAIL",before,C.held_count,C.live,
        (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls);
 return ok&&closed&&C.live==0?0:3;
}

int wmain(int argc,wchar_t**argv){
 if(argc>=2&&!wcscmp(argv[1],L"--pending-component"))return root_pending_fixture(argc,argv);'''
src=once(src,marker,component)
src=once(src,'(argc==51&&!wcscmp(argv[1],L"--observe"))','(argc==54&&!wcscmp(argv[1],L"--observe"))')
old=''' if(!root_arguments(12,argv))return 2;
 if(wcslen(argv[3])!=64)return 2;for(i=0;i<64;i++){if(argv[3][i]>127)return 2;digest[i]=(char)argv[3][i];}digest[64]=0;
 if(!native_take(1))return 2;C.freq_calls=1;if(!QueryPerformanceFrequency(&C.frequency)||C.frequency.QuadPart<=0)return 2;C.epoch=now();C.start_qpc=C.last_qpc;C.deadline=C.epoch+120;
 if(!root_adopt_birth_guard())goto finish;'''
new=''' if(!native_take(1))return 2;C.freq_calls=1;if(!QueryPerformanceFrequency(&C.frequency)||C.frequency.QuadPart<=0)return 2;C.epoch=now();C.start_qpc=C.last_qpc;C.deadline=C.epoch+120;
 if(!root_binding_check&&!root_inspect){uintptr_t standard[3];
  standard[0]=(uintptr_t)CALL(ROOT_STD_HANDLE,0,0,GetStdHandle(STD_INPUT_HANDLE));
  standard[1]=(uintptr_t)CALL(ROOT_STD_HANDLE,0,0,GetStdHandle(STD_OUTPUT_HANDLE));
  standard[2]=(uintptr_t)CALL(ROOT_STD_HANDLE,0,0,GetStdHandle(STD_ERROR_HANDLE));
  if(!g2_root_pending_capture_v2(argc,(const wchar_t *const *)argv,standard,&root_pending))goto finish;
  g2_root_vector_preheld=TRUE;
 }
 if(!root_arguments(12,argv))goto finish;
 if(wcslen(argv[3])!=64){fail("ROOT_DIGEST_WIDTH",0);goto finish;}for(i=0;i<64;i++){if(argv[3][i]>127){fail("ROOT_DIGEST_ASCII",0);goto finish;}digest[i]=(char)argv[3][i];}digest[64]=0;
 if(!root_binding_check&&!root_inspect){fail("ROOT_PENDING_INTEGRATION_QUALIFICATION_PENDING",0);goto finish;}
 if(!root_adopt_birth_guard())goto finish;'''
src=once(src,old,new)
fresh(r/'root_pending_diagnostic.c',src.encode())

cfg=json.loads(root_build.read_text(encoding='utf8'))
oldroot=base/'G2_ENTRY_ROOT_S_BINDING_REBUILD_V1'/'root'
args=[x.replace(str(oldroot/'root_v30_candidate.c'),str(r/'root_pending_diagnostic.c'))
        .replace(str(oldroot/'root_v30.obj'),str(r/'root_pending_diagnostic.obj'))
        .replace(str(oldroot/'root_v30.exe'),str(r/'root_pending_diagnostic.exe')) for x in cfg['args']]
for d in [base/'G2_ROOT_PENDING_CLOCK_GUARD_COMPONENT_V1',base/'G2_ROOT_INHERITED_VECTOR_COMPONENT_V1',
          base/'G2_PARENT_SOURCE_TRANSFER_HELPER_BUILD_V2']:
    args.insert(0,'/I'+str(d))
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
exe=r/'root_pending_diagnostic.exe'
res={'compile_exit':p.returncode,'args':args,'formal_starts':0,
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace'));print(p.stderr.decode(errors='replace'))
