from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_PENDING_INTEGRATION_DIAGNOSTIC_V1'
src=(prior/'root_pending_diagnostic.c').read_text(encoding='utf8')
cfg=json.loads((prior/'build.json').read_bytes())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


wrapper=r'''
typedef struct {
 DWORD work_cap,tail_cap,clock_cap,handle_cap,stdout_cap,stderr_cap;
 uint64_t native_work_cap,native_tail_cap,read_cap,work_read_cap,tail_read_cap,write_cap;
 BOOL custody_reserved;
 wchar_t root[PATH_CAP],s_control[PATH_CAP];
} RootConfigSnapshot;

static void root_config_snapshot(RootConfigSnapshot *s)
{
 ZeroMemory(s,sizeof(*s));
 s->work_cap=C.work_cap;s->tail_cap=C.tail_cap;s->clock_cap=C.clock_cap;s->handle_cap=C.handle_cap;
 s->stdout_cap=C.stdout_cap;s->stderr_cap=C.stderr_cap;
 s->native_work_cap=C.native_work_cap;s->native_tail_cap=C.native_tail_cap;
 s->read_cap=C.read_cap;s->work_read_cap=C.work_read_cap;s->tail_read_cap=C.tail_read_cap;s->write_cap=C.write_cap;
 s->custody_reserved=root_custody_reserved;
 memcpy(s->root,C.root,sizeof(s->root));memcpy(s->s_control,root_S_control,sizeof(s->s_control));
}
static void root_config_restore(const RootConfigSnapshot *s)
{
 C.work_cap=s->work_cap;C.tail_cap=s->tail_cap;C.clock_cap=s->clock_cap;C.handle_cap=s->handle_cap;
 C.stdout_cap=s->stdout_cap;C.stderr_cap=s->stderr_cap;
 C.native_work_cap=s->native_work_cap;C.native_tail_cap=s->native_tail_cap;
 C.read_cap=s->read_cap;C.work_read_cap=s->work_read_cap;C.tail_read_cap=s->tail_read_cap;C.write_cap=s->write_cap;
 root_custody_reserved=s->custody_reserved;
 memcpy(C.root,s->root,sizeof(s->root));memcpy(root_S_control,s->s_control,sizeof(s->s_control));
}
static BOOL root_configure_guarded(void)
{
 RootConfigSnapshot saved;uint64_t slots;BOOL accepted;
 root_config_snapshot(&saved);
 if(C.tail||C.uncertain||!root_pending.verified||!g2_entry_clock_guard_enabled)
    return fail("ROOT_CONFIG_PENDING_PRECONDITION",0);
 accepted=root_configure();
 slots=(uint64_t)C.live+g2_entry_pending_untracked+g2_entry_cleanup_extra;
 if(accepted&&(C.live>C.handle_cap||C.tail_calls+slots+1>C.tail_cap||
    C.native_tail+6ULL*(slots+1)>C.native_tail_cap||
    (uint64_t)C.clocks+C.freq_calls+3ULL*(slots+1)>C.clock_cap||
    C.source_work_read>C.work_read_cap||C.source_tail_read>C.tail_read_cap||
    C.write_requests>C.write_cap||C.raw_reservation>C.write_cap-C.write_requests)) {
    accepted=FALSE;fail("ROOT_CONFIG_CLOSE_RESERVE",0);
 }
 if(!accepted)root_config_restore(&saved);
 return accepted;
}

'''
src=once(src,'/* Metadata only. Provider body hash/custody remains a separate G4 gate. */',
         wrapper+'/* Metadata only. Provider body hash/custody remains a separate G4 gate. */')
src=once(src,'!load_manifest(argv[2],digest)||!root_configure()||!root_prepare(FALSE)',
         '!load_manifest(argv[2],digest)||!(root_binding_check||root_inspect?root_configure():root_configure_guarded())||!root_prepare(FALSE)')

manifest={
 'root_limits':{'R1':{'clock_reads_per_process':4444441},
  'R2':{'read_bytes_metric':'READFILE_INPUT_REQUESTED_BYTES_V1','metadata_cost_dimension':'R2_API_CALLS_AND_R3_BUFFERS',
        'work_calls':600,'tail_calls':4444442,'work_native_calls':5000,'tail_native_calls':4444443,
        'work_read_bytes':0,'tail_read_bytes':0},
  'R3':{'handles':4444444,'named_bytes':16777216},'R6':{'write_bytes':4444445}},
 'root_stdout_cap':0,'root_stderr_cap':0,
 'root_control_root':r'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\fixture_root',
 'control_root':r'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\fixture_s'}
doc=json.dumps(manifest,ensure_ascii=True,separators=(',',':'))
for n in range(4444441,4444446):doc=doc.replace(str(n),'%u')
c_literal=json.dumps(doc,ensure_ascii=True)
fixture=r'''
static int root_config_fixture(int argc,wchar_t **argv)
{
 uint64_t n;uintptr_t standard[3];RootConfigSnapshot before,after;
 BOOL accepted,closed,restored;DWORD clock=1000,tail=100,native_tail=800,handles=64,write=200000;
 char document[4096];int length;const wchar_t *mode;
 if(argc!=60)return 2;mode=argv[2];
 if(!root_decimal(argv[3],&n))return 2;standard[0]=(uintptr_t)n;
 if(!root_decimal(argv[4],&n))return 2;standard[1]=(uintptr_t)n;
 if(!root_decimal(argv[5],&n))return 2;standard[2]=(uintptr_t)n;
 if(!g2_chain_open_meter(0,64)||!g2_root_pending_capture_v2(54,(const wchar_t *const *)(argv+6),standard,&root_pending))return 3;
 g2_root_vector_preheld=TRUE;
 if(!root_arguments(12,argv+6))return 4;
 if(!wcscmp(mode,L"clock"))clock=(DWORD)(C.clocks+C.freq_calls+3ULL*(C.live+g2_entry_cleanup_extra+1)-1);
 else if(!wcscmp(mode,L"tail"))tail=(DWORD)(C.tail_calls+C.live+g2_entry_cleanup_extra+1);
 else if(!wcscmp(mode,L"native"))native_tail=(DWORD)(C.native_tail+6ULL*(C.live+g2_entry_cleanup_extra+1));
 else if(!wcscmp(mode,L"handles"))handles=38;
 else if(!wcscmp(mode,L"malformed"))write=1000;
 else if(wcscmp(mode,L"valid"))return 2;
 length=snprintf(document,sizeof(document),DOC_FORMAT,clock,tail,native_tail,handles,write);
 if(length<=0||(size_t)length>=sizeof(document)||!parse(&C.mj,document,(size_t)length,C.mt))return 5;
 root_config_snapshot(&before);accepted=root_configure_guarded();root_config_snapshot(&after);
 restored=memcmp(&before,&after,sizeof(before))==0;
 C.tail=TRUE;closed=release_all();
 printf("{\"state\":\"%s\",\"accepted\":%s,\"restored\":%s,\"closed\":%s,"
        "\"live\":%zu,\"work_calls\":%llu,\"tail_calls\":%llu,\"issue\":\"%s\",\"formal_starts\":0}\n",
        ((!wcscmp(mode,L"valid")&&accepted&&!restored)||
         (wcscmp(mode,L"valid")&&!accepted&&restored))&&closed&&C.live==0?"PASS":"FAIL",
        accepted?"true":"false",restored?"true":"false",closed?"true":"false",C.live,
        (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,C.issue);
 return ((!wcscmp(mode,L"valid")&&accepted&&!restored)||
         (wcscmp(mode,L"valid")&&!accepted&&restored))&&closed&&C.live==0?0:6;
}
'''.replace('DOC_FORMAT',c_literal)
src=once(src,'int wmain(int argc,wchar_t**argv){',fixture+'\nint wmain(int argc,wchar_t**argv){\n if(argc>=2&&!wcscmp(argv[1],L"--config-component"))return root_config_fixture(argc,argv);')
source=r/'root_config_diagnostic.c';fresh(source,src.encode())
exe=r/'root_config_diagnostic.exe';obj=r/'root_config_diagnostic.obj'
args=[x.replace(str(prior/'root_pending_diagnostic.c'),str(source))
        .replace(str(prior/'root_pending_diagnostic.obj'),str(obj))
        .replace(str(prior/'root_pending_diagnostic.exe'),str(exe)) for x in cfg['args']]
args.insert(0,'/I'+str(prior))
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace'));print(p.stderr.decode(errors='replace'))
