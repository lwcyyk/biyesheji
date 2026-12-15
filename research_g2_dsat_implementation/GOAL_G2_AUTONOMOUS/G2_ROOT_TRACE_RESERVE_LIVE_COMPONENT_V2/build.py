from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_TRACE_RESERVE_COMPONENT_V2'
src=(prior/'root_trace_guard_diagnostic.c').read_text(encoding='utf8')
cfg=json.loads((prior/'result.json').read_bytes())


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


fixture=r'''
static int root_trace_reserve_fixture(int argc,wchar_t **argv)
{
 uint64_t n;uintptr_t standard[3];BOOL ok=FALSE,closed=FALSE;size_t i,before,after;unsigned issued=0;
 char hash_before[65],hash_after[65];const wchar_t *mode;
 if(argc!=60)return 2;mode=argv[2];
 if(!root_decimal(argv[3],&n))return 2;standard[0]=(uintptr_t)n;
 if(!root_decimal(argv[4],&n))return 2;standard[1]=(uintptr_t)n;
 if(!root_decimal(argv[5],&n))return 2;standard[2]=(uintptr_t)n;
 if(!g2_chain_open_meter(0,64)||!g2_root_pending_capture_v2(54,(const wchar_t *const *)(argv+6),standard,&root_pending))return 3;
 if(!wcscmp(mode,L"budget")){
  for(i=C.trace_count;i<660;++i){ZeroMemory(&C.trace[i],sizeof(C.trace[i]));C.trace[i].op=O_PID;C.trace[i].stage=2;C.trace[i].returned=1;}
  C.trace_count=660;C.work_calls=660;C.native_work=3960;C.clocks=1980;
  if(CALL(O_SLEEP,0,0,(Sleep(0),1)))++issued;
  if(CALL(O_SLEEP,0,0,(Sleep(0),1)))++issued;
  ok=issued==1&&g2_root_trace_refused&&g2_root_first_refused_op==(DWORD)O_SLEEP&&g2_root_first_refused_phase==0&&g2_root_first_refused_reason==1&&g2_root_refusal_count==1&&!g2_root_refusal_overflow&&!strcmp(C.issue,"ROOT_PRE_REPORT_TRACE_RESERVE");
  C.tail=TRUE;closed=release_all();before=C.trace_count;root_report(0);g2_root_report_snapshot_done=TRUE;after=C.trace_count;
  ok=ok&&closed&&C.live==0&&before==700&&after==700&&!C.report_overflow;
 }else if(!wcscmp(mode,L"backing")){
  for(i=0;i<19;++i){size_t old=C.trace_count;CALL((Op)(O_LAST+114),0,0,0);if(C.trace_count==old+1)++issued;}
  ok=issued==18&&g2_root_backing_trace_count==18&&g2_root_trace_refused&&g2_root_first_refused_op==(DWORD)(O_LAST+114)&&g2_root_first_refused_phase==0&&g2_root_first_refused_reason==2&&g2_root_refusal_count==1&&!g2_root_refusal_overflow&&!strcmp(C.issue,"ROOT_PRE_REPORT_BACKING_LIMIT");
  C.tail=TRUE;closed=release_all();before=C.trace_count;root_report(0);g2_root_report_snapshot_done=TRUE;after=C.trace_count;
  ok=ok&&closed&&C.live==0&&before<=704&&after==before&&!C.report_overflow;
 }else if(!wcscmp(mode,L"post")){
  for(i=C.trace_count;i<704;++i){ZeroMemory(&C.trace[i],sizeof(C.trace[i]));C.trace[i].op=O_PID;C.trace[i].stage=2;C.trace[i].returned=1;}
  C.trace_count=704;C.tail=TRUE;root_report(0);before=C.trace_count;hash_memory(C.report,C.report_used,hash_before);
  g2_root_report_snapshot_done=TRUE;closed=release_all();after=C.trace_count;hash_memory(C.report,C.report_used,hash_after);
  ok=closed&&C.live==0&&before==704&&after==743&&!strcmp(hash_before,hash_after)&&!g2_root_trace_refused&&!g2_root_refusal_count&&!C.report_overflow;
 }else return 2;
 printf("{\"state\":\"%s\",\"issued\":%u,\"before\":%zu,\"after\":%zu,"
        "\"backing_count\":%lu,\"refused\":%s,\"closed\":%s,\"live\":%zu,"
        "\"report_bytes\":%zu,\"issue\":\"%s\",\"formal_starts\":0}\n",
        ok?"PASS":"FAIL",issued,before,after,g2_root_backing_trace_count,g2_root_trace_refused?"true":"false",
        closed?"true":"false",C.live,C.report_used,C.issue);
 return ok?0:4;
}
'''
marker='int wmain(int argc,wchar_t**argv){'
assert src.count(marker)==1
src=src.replace(marker,fixture+'\nint wmain(int argc,wchar_t**argv){\n if(argc>=2&&!wcscmp(argv[1],L"--trace-component"))return root_trace_reserve_fixture(argc,argv);',1)
for name in ('core_trace_guard_diagnostic.c','root_pending_custody_v2.h','root_inherited_vector_v1.h',
             'g2_parent_source_transfer_candidate_v2.h','g2_formal_provider_root_v3.h'):
    fresh(r/name,(prior/name).read_bytes())
source=r/'root_trace_live_diagnostic.c';fresh(source,src.encode())
exe=r/'root_trace_live_diagnostic.exe';obj=r/'root_trace_live_diagnostic.obj'
args=[x.replace(str(prior/'report_trace_bound.c'),str(source))
        .replace(str(prior/'report_trace_bound.obj'),str(obj))
        .replace(str(prior/'report_trace_bound.exe'),str(exe)) for x in cfg['args']]
args=[x for x in args if x!='/ENTRY:mainCRTStartup'];args.insert(0,'/I'+str(r))
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stderr.decode(errors='replace'))
